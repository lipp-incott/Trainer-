"""Phase 22 test scaffolding (mobile UX). Runs the REAL app with mocked Supabase and the network guard, like the other suites.

Two kinds of checks:
  INV  invariants that must pass on Library 1.2.7 today AND after every Phase 22 slice
       (no page errors, sync code byte-identical to the pinned 1.2.7 fingerprint, stored data after a scripted workout
        identical to the pinned 1.2.7 result).
  ACC  Phase 22 acceptance checks (prototype/phase22/IMPLEMENTATION-PLAN.md). Before a package is built they are
       reported as PENDING and do not fail the run. Set TL_P22=A,B,C (the tracks that are built) to make them binding.

  python tests/phase22/phase22_test.py                  (TL_ROOT = folder with index.html, client/index.html, client/app.html)
  python tests/phase22/phase22_test.py --pin            re-pin the INV fixtures from the app under test (only on a reviewed 1.2.7/1.2.8 build)
Options: TL_P22_BUILD=coach|client (default coach), TL_CHROMIUM=<path to chromium> if Playwright's own browser is missing."""
import sys,os,json,re,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
PIN='--pin' in sys.argv;sys.argv=sys.argv[:1]
from p121_backend import *          # mocked Supabase (handler), local server (B), sync_playwright, ROOT; imports the network guard
import p121_backend as H
from datetime import date
FIX=HERE/'fixtures';FIX.mkdir(exist_ok=True)
BUILT=set(x.strip().upper() for x in os.environ.get('TL_P22','').split(',') if x.strip())
APP='client/app.html' if os.environ.get('TL_P22_BUILD')=='client' else 'index.html'
res=[];bad=0;pend=0
def chk(kind,track,name,cond,info=''):
    global bad,pend
    binding=kind=='INV' or track in BUILT
    st='PASS' if cond else ('FAIL' if binding else 'PENDING')
    if st=='FAIL':bad+=1
    if st=='PENDING':pend+=1
    line='%s %s%s %s'%(st,kind,('/'+track if track else ''),name)+('' if cond else '  -> '+str(info)[:500])
    res.append(line);print(line,flush=True)
T=date.today().isoformat()
EX=[('Barbell Bench Press - Medium Grip','135'),('Pendlay Row','115'),('Dumbbell Romanian Deadlift','50')]
def seed(nsets=3):
    return {'clients':[{'id':'c1','name':'Maya Chen','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[
     {'id':'s1','date':T,'name':'Push','fin':False,'ex':[{'n':n,'s':str(nsets),'r':'8','w':w,'sl':[{'r':'8','w':w,'d':False} for _ in range(nsets)]} for n,w in EX]}]}],'tpl':[]}
# ---------- sync fingerprint: every clg*/im*/sb* definition, hashed as text ----------
SYNC=re.compile(r'^(?:async\s+)?(?:function\s+((?:clg|im|sb)[A-Za-z0-9_]*)\s*\(|(?:const|let)\s+((?:clg|im|sb|CLG)[A-Za-z0-9_]*)\s*=)',re.M)
def sync_fp(src):
    starts=[m.start() for m in re.finditer(r'^(?:async\s+function|function|const|let|/\*)',src,re.M)]+[len(src)]
    out={}
    for m in SYNC.finditer(src):
        n=m.group(1) or m.group(2);i=m.start();j=next(x for x in starts if x>i)
        out.setdefault(n,[]).append(hashlib.sha256(src[i:j].encode()).hexdigest()[:16])
    return out
# ---------- stored-data normaliser (drops clock values only) ----------
def norm(o):
    if isinstance(o,dict):return {k:('<t>' if (isinstance(v,(int,float)) and v>1e12) or (isinstance(v,str) and re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d',v)) else norm(v)) for k,v in o.items()}
    if isinstance(o,list):return [norm(x) for x in o]
    return o
WL_INIT="""(()=>{window.__wl=[];window.__vis='visible';Object.defineProperty(document,'visibilityState',{get:()=>window.__vis,configurable:true});
 const mk=()=>{const l=new EventTarget();l.released=false;l.release=async()=>{if(!l.released){l.released=true;window.__wl.push('release');l.dispatchEvent(new Event('release'))}};return l};
 try{Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:async()=>{window.__wl.push('request');const l=mk();window.__cur=l;return l}}})}catch(e){}})()"""
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM')
    b=p.chromium.launch(**({'executable_path':exe} if exe else {}));errs=[]
    def page(w=390,h=844,db=None,pref=None):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);ctx.add_init_script(WL_INIT)
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+APP)
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[db or seed(),pref or {'mig1':1}]);pg.reload();pg.wait_for_timeout(900)
        pg.evaluate("go('client','c1');setTab('workout')");pg.wait_for_timeout(300);return pg
    vis=lambda pg,sel:pg.evaluate("""s=>{const e=document.querySelector(s);if(!e)return false;const a=e.getBoundingClientRect();return a.width>0&&a.top>=0&&a.bottom<=innerHeight}""",sel)
    # ================= INV: scripted workout, stored data, sync fingerprint =================
    A=page()
    src=(ROOT/APP).read_text(encoding='utf-8');fp=sync_fp(src);ff=FIX/'sync_fingerprint.json'
    if PIN:ff.write_text(json.dumps(fp,indent=1,sort_keys=True),encoding='utf-8')
    pinned=json.loads(ff.read_text(encoding='utf-8')) if ff.exists() else None
    diff=None if pinned is None else {k:(pinned.get(k),fp.get(k)) for k in set(pinned)|set(fp) if pinned.get(k)!=fp.get(k)}
    chk('INV','','sync code (%d clg*/im*/sb* definitions) is byte-identical to the pinned 1.2.7 fingerprint'%len(fp),pinned is not None and not diff,diff if pinned else 'no fixture; run with --pin on the reviewed release')
    for j in range(3):
        A.evaluate("j=>xTap('s1',j)",j);A.wait_for_timeout(400)
        for k in range(3):
            ins=A.locator('.sh.full .fsets .fs').nth(k).locator('input')
            ins.nth(0).fill(str(8+k));ins.nth(1).fill(str(int(EX[j][1])+5*k))
            A.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();A.wait_for_timeout(250)
            rir=A.locator('#rb .rir button')
            if rir.count():rir.nth(k%5).click();A.wait_for_timeout(150)
        A.evaluate("shClose()");A.wait_for_timeout(250)
    A.evaluate("while(SH.length)shClose();rtHide()");A.wait_for_timeout(300)
    A.locator('button',has_text='Finish workout').first.click();A.wait_for_timeout(500)
    for t in ['Finish anyway']:                       # Phase 22 A2 sheet never appears here: every set is done
        if A.locator('button',has_text=t).count():A.locator('button',has_text=t).first.click()
    A.evaluate("while(SH.length)shClose()");A.wait_for_timeout(300)
    st=norm(A.evaluate("JSON.parse(localStorage.getItem('trainerlog1'))"))
    sf=FIX/'scripted_workout_store.json'
    if PIN:sf.write_text(json.dumps(st,indent=1,sort_keys=True),encoding='utf-8')
    exp=json.loads(sf.read_text(encoding='utf-8')) if sf.exists() else None
    chk('INV','','stored data after the scripted workout (3 exercises x 3 sets, edits, RIR) equals the pinned 1.2.7 result',exp is not None and st==exp,'differs' if exp else 'no fixture; run with --pin')
    s1=st['clients'][0]['sessions'][0]
    chk('INV','','the scripted workout really happened (9 sets done, finished)',s1.get('fin') is True and sum(x.get('d') is True for e in s1['ex'] for x in e['sl'])==9,s1)
    # ================= ACC Track A =================
    P=page()
    P.evaluate("xTap('s1',0)");P.wait_for_timeout(400)
    P.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();P.wait_for_timeout(400)
    rb_in_sheet=P.evaluate("(()=>{const r=document.getElementById('rb');return !!(r&&r.closest('.sh.full')&&getComputedStyle(r).position!=='fixed')})()")
    chk('ACC','A','A1 rest bar is docked inside the logging sheet (not a fixed overlay)',rb_in_sheet)
    nxt=P.locator('.sh.full .fsets .fs').nth(1).locator('input')
    chk('ACC','A','A1 during rest the next set reps+weight are visible and not covered',vis(P,'.sh.full .fsets .fs:nth-child(2) input') and P.evaluate("""(()=>{const i=document.querySelectorAll('.sh.full .fsets .fs')[1].querySelector('input').getBoundingClientRect();const t=document.elementFromPoint(i.left+i.width/2,i.top+i.height/2);return !!(t&&t.tagName==='INPUT')})()"""))
    txt=P.evaluate("(document.getElementById('rb')||{}).innerText||''")
    chk('ACC','A','A3 the per-set prompt says RIR and has no off switch',('RIR' in txt) and not re.search(r'turn off|RPE',txt,re.I),txt[:200])
    nxt.nth(0).fill('7');P.wait_for_timeout(100)
    P.locator('.sh.full .fsets .fs').nth(0).locator('input').nth(0).fill('11');P.wait_for_timeout(100)
    chk('ACC','A','review fix 1: editing a logged set saves it (stored value updated)',P.evaluate("S_('s1').ex[0].sl[0].r")=='11')
    P.locator('.sh.full .fsets .fs').nth(1).locator('input').nth(0).focus()   # focus, not click: on 1.2.7 the rest card covers this row (M1)
    P.evaluate("window.__el=document.activeElement");P.evaluate("toast('Background message','err');R()");P.wait_for_timeout(300)
    chk('ACC','A','review fix 3: a background render does not take focus from the set being typed',P.evaluate("document.activeElement===window.__el"))
    P.evaluate("while(SH.length)shClose();rtHide()");P.wait_for_timeout(300)
    wt=P.evaluate("(document.getElementById('app')||document.body).innerText")
    chk('ACC','A','A4 workout progress shows exercises and sets separately',bool(re.search(r'\d+ of 3 exercises',wt)),re.findall(r'.{0,30}\d+/\d+.{0,30}',wt)[:3])
    P.locator('button',has_text='Finish workout').first.click();P.wait_for_timeout(500)
    btns=P.evaluate("[...document.querySelectorAll('.sh button')].map(b=>b.innerText.trim())")
    chk('ACC','A','A2 Finish with unfinished exercises offers Keep logging / Remove empty exercises / Finish anyway',all(any(t in x for x in btns) for t in ['Keep logging','Remove empty exercises','Finish anyway']),btns[:8])
    chk('ACC','A','A2 the workout is not finished until a choice is made',P.evaluate("!S_('s1').fin"))
    W=page();W.evaluate("window.__wl=[]");W.evaluate("setTab('workout')");W.wait_for_timeout(400)
    held=lambda pg:pg.evaluate("!!(window.__cur&&!window.__cur.released)")
    chk('ACC','A','A5 keep-screen-on is held on the live Workout tab',held(W),W.evaluate("window.__wl"))
    W.evaluate("setTab('progress')");W.wait_for_timeout(300)
    chk('ACC','A','A5 released on another tab',not held(W) and 'request' in W.evaluate("window.__wl"),W.evaluate("window.__wl"))
    # ================= ACC Track B =================
    meta=[re.search(r'<meta name="viewport"[^>]*>',(ROOT/f).read_text(encoding='utf-8')).group(0) for f in ['index.html','client/index.html','client/app.html']]
    chk('ACC','B','B3 pinch zoom allowed (no maximum-scale) in all 3 files',not any('maximum-scale' in m for m in meta),meta)
    G=page()
    top=G.evaluate("(()=>{const h=[...document.querySelectorAll('#app h2')][0];return h?h.getBoundingClientRect().top/innerHeight:1})()")
    chk('ACC','B','B1 Workout tab content starts in the top 25%% of the screen at 390x844 (now %.0f%%)'%(top*100),top<=0.25)
    nav=G.evaluate("[...document.querySelectorAll('#nv > *')].map(e=>[e.tagName,e.getAttribute('aria-current')])")
    chk('ACC','B','B5 bottom tabs are buttons and the active one has aria-current',nav and all(t=='BUTTON' for t,_ in nav) and any(a=='page' for _,a in nav),nav)
    G.evaluate("xTap('s1',0)");G.wait_for_timeout(400)
    lab=G.evaluate("[...document.querySelectorAll('.sh.full .fsets input')].slice(0,4).map(i=>i.getAttribute('aria-label')||(i.labels&&i.labels[0]&&i.labels[0].textContent)||'')")
    chk('ACC','B','B5 set inputs are named like "Set 2 reps"',all(re.match(r'Set \d+ (reps|weight)',x or '') for x in lab),lab)
    dlg=G.evaluate("(()=>{const s=document.querySelector('.sh.full');return s&&[s.getAttribute('role'),s.getAttribute('aria-modal'),!!s.contains(document.activeElement)]})()")
    chk('ACC','B','B6 sheets are modal dialogs and take focus',dlg==['dialog','true',True],dlg)
    small=G.evaluate("""[...document.querySelectorAll('body *')].filter(e=>e.offsetParent&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12).length""")
    chk('ACC','B','B4 no visible text under 12 px (logging sheet; now %d elements)'%small,small==0)
    G.evaluate("toast('Couldn\\'t sync','err')");G.wait_for_timeout(5000)
    chk('ACC','B','B8 error toasts stay until dismissed (still visible after 5 s)',G.evaluate("!!document.querySelector('.toast.err')"))
    # ================= ACC Track C (gestures OFF by default, D-010.3) =================
    C=page()
    chk('ACC','C','C0 swipe gestures are off by default (no gesture setting on in pref)',C.evaluate("!pref.swipeOn"))
    C.evaluate("xTap('s1',0)");C.wait_for_timeout(300)
    n0=C.evaluate("SH.length")
    C.evaluate("history.back()");C.wait_for_timeout(600)
    try:n1=C.evaluate("typeof SH==='undefined'?null:SH.length")
    except Exception as e:n1=None
    chk('ACC','C','C6 phone Back closes the top sheet and stays in the app',n1==n0-1 and C.url.startswith(B+APP),[n0,n1,C.url])
    chk('INV','','no page errors in any run',not errs,errs[:5])
    b.close()
print('%d checks: %d failed, %d pending (tracks built: %s; app: %s)'%(len(res),bad,pend,','.join(sorted(BUILT)) or 'none',APP))
(HERE/'results.txt').write_text('\n'.join(res)+'\n',encoding='utf-8')
sys.exit(1 if bad else 0)
