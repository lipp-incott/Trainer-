#!/usr/bin/env python3
"""Library 1.2.8 pre-production smoke test against REAL Supabase, using the TEST coach and TEST client accounts only.

The release-candidate apps are served from this checkout on 127.0.0.1 and run in Chromium; they talk to the Supabase
project hard-coded in the app (live). Nothing else is touched: no SQL, no schema change, no admin key.
What it writes: one or two small workouts in the TEST client's own account, imported by the TEST coach (that coach's
own cloud copy). SAFETY STOP before any write: every client the coach account holds must have "test" in its name,
otherwise the run stops (so a real coach account can never be used by mistake).

Credentials come from environment variables only (never the command line, never printed):
  TL_SMOKE_COACH_EMAIL  TL_SMOKE_COACH_PASSWORD  TL_SMOKE_CLIENT_EMAIL  TL_SMOKE_CLIENT_PASSWORD
Usage (from the repository root):  python3 testkit/smoke/live_smoke.py   [--out results.txt]
The local dry run of this same script (sql/e2e127/smoke_dryrun.py) uses the real PostgREST stand-in instead."""
import os,sys,json,time,threading,functools,http.server,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SUPA_DEFAULT='https://clcgjcjitukirxtwhpay.supabase.co'

def serve(root):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(root)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    return 'http://127.0.0.1:%d/'%srv.server_address[1]

def run(br,W,coach,client,supa=SUPA_DEFAULT,route=None,marker=None,log=print):
    """Returns (results, stopped_reason). results = [(name, ok, info)]."""
    R=[];ERRS=[];HOSTS=set()
    def chk(n,c,i=''):
        R.append((n,bool(c),'' if c else str(i)[:600]));log(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]))
        return bool(c)
    def ctx():
        c=br.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        if route:c.route(supa+'/**',route)
        return c
    def page(c,path,tag):
        pg=c.new_page();pg.on('pageerror',lambda e:ERRS.append(tag+': '+str(e)));pg.on('dialog',lambda d:d.accept())
        pg.on('request',lambda r:HOSTS.add(re.sub(r'^(https?://[^/]+).*$',r'\1',r.url)))
        pg.goto(W+path);pg.wait_for_timeout(1500);return pg
    mk=marker or time.strftime('%H%M')
    w1,w2=str(100+int(mk[-2:])%50),str(150+int(mk[-2:])%50)   # recognisable weights for this run
    # ---------- coach signs in on a fresh device ----------
    cdev=ctx();A=page(cdev,'index.html','coach')
    A.evaluate("sbS()");A.wait_for_timeout(400);A.fill('#sbe',coach[0]);A.fill('#sbpw',coach[1]);A.evaluate("sbPw('in')");A.wait_for_timeout(4000)
    if not chk('S1 test coach signs in to real Supabase through the app sign-in sheet',A.evaluate("!!sbSes()"),A.evaluate("document.body.innerText.slice(0,300)")):return R,'coach sign-in failed'
    A.wait_for_timeout(3000);A.reload();A.wait_for_timeout(4000)
    names=A.evaluate("(db.clients||[]).map(c=>c.name)")
    if not chk('S2 SAFETY: the coach account holds only test clients (names contain "test"); otherwise stop before any write',len(names)>0 and all('test' in (n or '').lower() for n in names),names):
        return R,'safety stop: coach account is not a test-only account'
    # ---------- client signs in ----------
    kdev=ctx();C=page(kdev,'client/index.html','client')
    C.fill('#em',client[0]);C.fill('#pw',client[1]);C.click('button.pr');C.wait_for_timeout(5000)
    if not chk('S3 test client signs in and lands in the client app',C.url.endswith('/client/app.html'),C.url):return R,'client sign-in failed'
    C.evaluate("setTab('train')");C.wait_for_timeout(2500)
    def finish(pg,w):
        ids0=pg.evaluate("db.clients[0].sessions.map(x=>x.id)")
        pg.evaluate("setTab('train')");pg.wait_for_timeout(1200);pg.evaluate("startW()");pg.wait_for_timeout(500)
        pg.click(".stw button.stc[onclick=\"stGo('b')\"]");pg.wait_for_timeout(1000)
        new=[x for x in pg.evaluate("db.clients[0].sessions.map(x=>x.id)") if x not in ids0]
        if len(new)!=1:return None
        sid=new[0]
        pg.evaluate("""([id,w])=>{const s=db.clients[0].sessions.find(x=>x.id==id);s.name='Smoke test '+w;
          if(!s.ex.length)s.ex.push({n:'Bench Press',s:'2',r:'5',w:w,rpe:'',note:'smoke test',sl:[{w:w,r:'5',d:false},{w:w,r:'5',d:false}]});
          s.ex.forEach(e=>{e.sl.forEach(x=>{x.d=true;x.w=w;x.r='5'});sy(e)});s.fin=true;sv()}""",[sid,w]);pg.wait_for_timeout(5000)
        return sid
    def coach_has(sid):
        return A.evaluate("(id)=>db.clients.flatMap(c=>c.sessions.filter(x=>x.id=='cl_'+id).map(x=>x.ex[0].sl.map(s=>s.w)))",sid)
    def fetch():A.evaluate("clgFetch(),0");A.wait_for_timeout(6000)
    s1=finish(C,w1)
    chk('S4 client logs and finishes a workout (2 sets, %s lb) in the 1.2.8 client app'%w1,s1 is not None)
    up=C.evaluate("(id)=>(async()=>{try{const r=await sbReq('workout_logs?select=id&id=eq.'+encodeURIComponent(id));const j=await r.json();return j.length}catch(e){return 'err '+e}})()",s1) if s1 else None
    chk('S5 the finished workout reached real Supabase (workout_logs has it)',up==1,up)
    fetch();got=coach_has(s1) if s1 else []
    chk('S6 coach app imports it exactly once with the logged values (trainer/client sync)',got==[[w1,w1]],got)
    fetch();got2=coach_has(s1) if s1 else []
    chk('S7 a second sync does not import it again (no duplicate)',got2==[[w1,w1]],got2)
    # ---------- reconnect ----------
    kdev.set_offline(True);s2=finish(C,w2)
    chk('S8 offline: the client can still log and finish a workout (kept on the phone)',s2 is not None and C.evaluate("(id)=>!!db.clients[0].sessions.find(x=>x.id==id&&x.fin)",s2))
    kdev.set_offline(False);C.reload();C.wait_for_timeout(7000)
    up2=C.evaluate("(id)=>(async()=>{try{const r=await sbReq('workout_logs?select=id&id=eq.'+encodeURIComponent(id));const j=await r.json();return j.length}catch(e){return 'err '+e}})()",s2) if s2 else None
    chk('S9 back online: the offline workout is uploaded after reconnect',up2==1,up2)
    fetch();got3=coach_has(s2) if s2 else []
    chk('S10 coach imports the reconnected workout exactly once',got3==[[w2,w2]],got3)
    # ---------- persistence ----------
    C.reload();C.wait_for_timeout(4000);A.reload();A.wait_for_timeout(5000)
    chk('S11 after reopening both apps, both workouts are still there on the client and on the coach',
        C.evaluate("(ids)=>ids.every(id=>db.clients[0].sessions.some(x=>x.id==id))",[s1,s2]) and coach_has(s1)==[[w1,w1]] and coach_has(s2)==[[w2,w2]])
    chk('S12 no JavaScript errors in either app',not ERRS,ERRS[:5])
    ext=sorted(h for h in HOSTS if not h.startswith(W.rstrip('/')) and h!=supa and not h.startswith('data:') and not h.startswith('blob:'))
    chk('S13 the apps talked only to this computer and the Supabase project (no other host)',not [h for h in ext if 'fonts.g' not in h],ext)
    cdev.close();kdev.close()
    return R,None

if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    need=['TL_SMOKE_COACH_EMAIL','TL_SMOKE_COACH_PASSWORD','TL_SMOKE_CLIENT_EMAIL','TL_SMOKE_CLIENT_PASSWORD']
    miss=[k for k in need if not os.environ.get(k)]
    if miss:sys.exit('Missing environment variables: '+', '.join(miss))
    out=sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else None
    lines=[]
    def log(t):print(t,flush=True);lines.append(t)
    W=serve(ROOT)
    import hashlib
    for f in ('index.html','client/app.html','client/index.html'):log('app %s sha256 %s'%(f,hashlib.sha256((ROOT/f).read_bytes()).hexdigest()))
    with sync_playwright() as p:
        br=p.chromium.launch()
        R,stop=run(br,W,(os.environ['TL_SMOKE_COACH_EMAIL'],os.environ['TL_SMOKE_COACH_PASSWORD']),(os.environ['TL_SMOKE_CLIENT_EMAIL'],os.environ['TL_SMOKE_CLIENT_PASSWORD']),log=log)
        br.close()
    bad=sum(1 for r in R if not r[1])
    log('SMOKE (real Supabase): %d passed, %d failed%s'%(len(R)-bad,bad,(' — STOPPED: '+stop) if stop else ''))
    if out:Path(out).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    sys.exit(0 if not bad and not stop else 1)
