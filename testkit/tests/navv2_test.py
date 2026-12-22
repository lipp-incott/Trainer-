from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,sys
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8782),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8782/'
def b64(d):return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
tok='h.'+b64({'sub':'uid-2','email':'sam@x.com','exp':int(time.time())+3600})+'.s'
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
STORE={}
def handler(route,req):
    u=req.url;m=req.method
    if m=='OPTIONS':return route.fulfill(status=204,headers=CORS)
    if '/rest/v1/tl_docs' in u:
        if m=='GET':return route.fulfill(status=200,headers={**CORS,'content-type':'application/json'},body=json.dumps([{'kind':k[0],'id':k[1],'data':v} for k,v in STORE.items()]))
        if m=='POST':b=json.loads(req.post_data);STORE[(b['kind'],b['id'])]=b['data'];return route.fulfill(status=201,headers=CORS,body='')
        return route.fulfill(status=204,headers=CORS)
    return route.fulfill(status=404,headers={**CORS,'content-type':'application/json'},body='{}')
res=[];ok=True
def chk(n,c,i=''):
    global ok;ok&=bool(c);res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)))
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B+'client/app.html');pg.wait_for_timeout(800)
    chk('not signed in goes to gate',pg.url.endswith('/client/index.html') or pg.url.endswith('/client/'),pg.url)
    pg.evaluate("([t])=>{localStorage.setItem('tlc_sb',JSON.stringify({at:t,rt:'rt',exp:Date.now()+3600000,uid:'uid-2',email:'sam@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[tok])
    pg.goto(B+'client/app.html');pg.wait_for_timeout(2500)
    T=lambda:pg.evaluate("document.body.innerText")
    ST=lambda:pg.evaluate("document.body.innerText")
    def shot(n):pg.screenshot(path=str(OUT/n))
    pg.wait_for_timeout(500)
    nv=lambda:pg.evaluate("document.getElementById('nv').innerText.replace(/\\s+/g,' ').toLowerCase()")
    chk('bottom bar is Today Training History Progress Profile (1.4.0)',nv().split()==['today','training','history','progress','profile'],nv())
    pg.evaluate("""()=>{const c=ensureOwn();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};const set=(r,w)=>({r:String(r),w:String(w),d:true});
    c.prg={id:'pg1',name:'Strength Block',days:[{id:'d1',name:'Push Day',ex:[{n:'Bench',s:'3',r:'5',w:'100'}]},{id:'d2',name:'Pull Day',ex:[{n:'Barbell Row',s:'3',r:'8',w:'80'}]}]};
    c.sessions=[{id:'a1',date:D(9),name:'Push Day',fin:true,pid:'pg1',pdi:'d1',ex:[{n:'Bench',s:'3',r:'5',w:'100',sl:[set(5,100),set(5,100),set(5,100)]}]},{id:'a2',date:D(2),name:'Push Day',fin:true,pid:'pg1',pdi:'d1',ex:[{n:'Bench',s:'3',r:'5',w:'105',sl:[set(5,105),set(5,105),set(5,105)]}]}];
    view={t:'client',id:c.id,tab:'home'};sv();R()}""");pg.wait_for_timeout(600)
    t=ST();tl=t.lower();chk('Home: greeting, assigned workout with its program, recovery, week (1.2.9)',('Sam' in t) and ('up next' in tl) and ('Pull Day' in t) and 'this week' in tl and 'muscle recovery' in tl and 'Strength Block' in t,t[:500]);shot('n_home.png')
    # start the program workout from Home -> lands in Training with logging page
    pg.evaluate("pStart('p1')");pg.wait_for_timeout(600);t=ST();chk('start from Home opens logging in Training',('Pull Day' in t or 'Barbell Row' in t) and 'Finish' in t and pg.evaluate("!!axFocus()") and pg.evaluate("curTab(C())")=='train',t[:300]);shot('n_logging.png')
    pg.evaluate("setTab('home')");pg.wait_for_timeout(400);t=ST();chk('Home shows In progress + Resume',('Resume workout' in t) and 'in progress' in t.lower(),t[:300])
    pg.evaluate("()=>{const s=ensureOwn().sessions.at(-1);s.ex[0].sl[0].d=true;s.fin=true;sv();R()}");pg.wait_for_timeout(400);t=ST();chk('after finishing, Home says complete and no Resume',('Workout complete' in t) and 'Resume' not in t,t[:300])
    pg.evaluate("setTab('train')");pg.wait_for_timeout(500);t=ST();chk('Training: program, workouts, library',('Strength Block' in t) and ('Push Day' in t) and ('Exercise library' in t) and 'Start workout' in t,t[:500]);shot('n_train.png')
    # progress sub-sections
    for sub,need in [('sum',['Progress report','Training consistency']),('str',['Strength progression']),('vol',['Training volume']),('tgt',['Weekly'])]:
        pg.evaluate("view.ps='%s';setTab('body')"%sub);pg.wait_for_timeout(450);tt=ST().lower()
        chk('Progress/%s shows content'%sub,all(x.lower() in tt for x in need),tt[:200]);shot('n_prog_%s.png'%sub)
    pg.evaluate("setTab('targets')");pg.wait_for_timeout(400);chk('setTab(targets) lands on Progress Targets',pg.evaluate("view.ps")=='tgt' and pg.evaluate("curTab(C())")=='body')
    # history: calendar + day review
    pg.evaluate("setTab('log')");pg.wait_for_timeout(500);t=ST();chk('History: calendar, workouts, repeat',('Calendar' in t) and ('Repeat this workout' in t) and 'MILESTONES' not in t.upper(),t[:400]);chk('History shows Records with its timeline (moved from Progress in 1.2.9)','Personal records' in t and 'Timeline' in t,t[-400:]);shot('n_hist.png')
    pg.evaluate("cPick(ymd((()=>{const d=new Date();d.setDate(d.getDate()-9);return d})()))");pg.wait_for_timeout(400);t=ST();chk('picking a past date shows that workout',('Push Day' in t),t[:300])
    # menu still reaches everything
    pg.evaluate("setTab('home');cMenu()");pg.wait_for_timeout(400);t=ST();chk('menu: details, goal, calendar, library, programs, settings',all(x in t for x in ['Edit my details','Weekly goal','Calendar','Exercise library','Programs and templates','Settings']),t[-300:]);pg.evaluate("shClose()")
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
