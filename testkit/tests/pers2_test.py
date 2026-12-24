from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,sys
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8778),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8778/'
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
    t=ST();chk('new Home: start workout, week, bodyweight',('Start workout' in t) and 'this week' in t.lower() and 'my profile' not in t.lower(),t[:300]);shot('q_home.png')
    # exercise picker has the built-in catalogue
    pg.evaluate("()=>{const c=ensureOwn();const s={id:'pk1',date:td(),name:'Test',ex:[]};c.sessions.push(s);view={t:'client',id:c.id,tab:'workout'};sv();R();pickS('pk1')}");pg.wait_for_timeout(700)
    pg.fill('#pq','Deadlift') if pg.locator('#pq').count() else pg.fill('input[type=search], .pkhd input','Deadlift')
    pg.wait_for_timeout(600);t=ST();chk('picker finds Deadlift in a brand-new account',('Deadlift' in t) and 'Nothing here yet' not in t,t[:300]);shot('q_picker.png')
    pg.evaluate("shClose()");pg.evaluate("()=>{const c=ensureOwn();c.sessions=[];sv();R()}");pg.wait_for_timeout(300)
    # library shows catalogue
    pg.evaluate("go('lib')");pg.wait_for_timeout(700);t=ST();chk('library lists built-in exercises',len(t)>400 and 'Nothing' not in t[:200],t[:300]);shot('q_lib.png')
    pg.evaluate("go('hub')");pg.wait_for_timeout(300)
    # profile menu has no archive/delete/status
    pg.evaluate("setTab('overview')");pg.wait_for_timeout(300);pg.evaluate("cMenu()");pg.wait_for_timeout(400);t=pg.evaluate("(document.querySelector('.sheet,.sh,[class*=sheet]')||document.body).innerText")
    chk('profile menu is personal',('Edit my details' in t) and 'Weekly goal' in t and all(x not in t for x in ['Archive','Delete','Status','lient']),t[-300:]);shot('q_menu.png')
    pg.evaluate("shClose();cEdit()");pg.wait_for_timeout(400);t=ST();chk('edit sheet personal wording',('My details' in t) and 'Status' not in t and 'lient' not in t,t[:400]);pg.evaluate("shClose()")
    # finish a workout: home must stop saying resume
    pg.evaluate("""()=>{const c=ensureOwn();const s={id:uid(),date:td(),name:'Legs',ex:[{n:'Barbell Squat',s:'3',r:'5',w:'100',rpe:'',note:'',sl:[{r:'5',w:'100',d:true},{r:'5',w:'100',d:true}]}]};sy(s.ex[0]);c.sessions.push(s);view={t:'client',id:c.id,tab:'overview'};sv();R()}""");pg.wait_for_timeout(500)
    t=ST();chk('open workout shows Resume on home',('Resume workout' in t),t[:300]);shot('q_resume.png')
    pg.evaluate("()=>{const c=ensureOwn();c.sessions.at(-1).fin=true;sv();R()}");pg.wait_for_timeout(500)
    t=ST();chk('finished workout no longer says Resume',('Resume' not in t) and 'complete' in t.lower(),t[:400]);shot('q_done.png')
    pg.evaluate("go('hub')");pg.wait_for_timeout(300);chk('workout tab after finishing',pg.evaluate("curTab(C())")=='home')
    # no coach wording anywhere on main screens
    bad=[]
    for name,js in [('home',"go('hub');setTab('overview')"),('workout',"go('hub');setTab('workout')"),('progress',"go('hub');setTab('body')"),('targets',"go('hub');setTab('targets')"),('log',"go('hub');setTab('log')"),('cal',"go('cal')"),('prg',"go('prg')"),('lib',"go('lib')"),('more',"moreS()"),('settings',"openSet()"),('start',"startW()")]:
        pg.evaluate("shClose();shClose();shClose()");pg.evaluate(js);pg.wait_for_timeout(500);tt=ST()
        for w in ['client','Client']:
            if w in tt:bad.append((name,tt[max(0,tt.index(w)-30):tt.index(w)+30]))
    chk('no client wording on any main screen',not bad,bad)
    # nav matches coach My Training
    pg.evaluate("go('hub');setTab('home')");pg.wait_for_timeout(400)
    nv=pg.evaluate("document.getElementById('nv').innerText.replace(/\\s+/g,' ').toLowerCase()")
    chk('bottom bar: Today Training History Progress Profile (1.4.0)',nv.split()==['today','training','history','progress','profile'],nv)
    t=ST();chk('overview has no duplicate tile grid',('Completed sessions' not in t),t[:200]);shot('q_home2.png')
    # picker puts own names first
    pg.evaluate("()=>{const c=ensureOwn();c.sessions=[{id:'pk2',date:td(),name:'T',ex:[]}];view={t:'client',id:c.id,tab:'workout'};sv();R();pickS('pk2')}");pg.wait_for_timeout(700)
    names=pg.evaluate("[...document.querySelectorAll('.pkr')].slice(0,6).map(e=>e.dataset.n)")
    chk('picker lists Bench Press (Bench until 1.4.4) among the first',any(n=='Bench Press' for n in names[:6]),names);shot('q_picker2.png');pg.evaluate("shClose()")
    # Done on the last exercise closes the sheet
    pg.evaluate("()=>{const c=ensureOwn();const mk=n=>({n,s:'1',r:'5',w:'50',sl:[{r:'5',w:'50',d:true}]});c.sessions=[{id:'dn1',date:td(),name:'T',ex:[mk('Bench'),mk('Squat')]}];view={t:'client',id:c.id,tab:'workout'};sv();R();exS('dn1',0)}") if pg.evaluate("typeof exS")=='function' else None
    pg.wait_for_timeout(500)
    if pg.evaluate("typeof exS")=='function':
        pg.evaluate("logNext('dn1',0)");pg.wait_for_timeout(300);chk('Done moves to next exercise',pg.evaluate("XS&&XS.j")==1,pg.evaluate("XS&&XS.j"))
        n0=pg.evaluate("SH.length");pg.evaluate("logNext('dn1',1)");pg.wait_for_timeout(500);chk('Done on last exercise closes sheet',pg.evaluate("SH.length")==n0-1,(n0,pg.evaluate("SH.length")))
    pg.evaluate("()=>{const c=ensureOwn();c.sessions=[{id:'fx1',date:td(),name:'Push',fin:true,ex:[{n:'Bench',s:'1',r:'5',w:'50',sl:[{r:'5',w:'50',d:true}]}]}];view={t:'client',id:c.id,tab:'workout'};sv();R()}");pg.wait_for_timeout(500)
    t=ST();chk('workout tab after finishing is not the old page',('Workout complete' in t),t[-500:]);shot('q_wdone.png')
    pg.evaluate("()=>{const c=ensureOwn();c.sessions=[{id:'r1',date:'2026-12-01',name:'Pull',fin:true,ex:[{n:'Bench',s:'1',r:'5',w:'50',sl:[{r:'5',w:'50',d:true}]}]}];view={t:'client',id:c.id,tab:'log',cd:'2026-12-01'};sv();R()}");pg.wait_for_timeout(500)
    t=ST();chk('log has Repeat button, no milestones',('Repeat this workout' in t) and 'MILESTONES' not in t.upper(),t[:300])
    pg.evaluate("rptS('r1')");pg.wait_for_timeout(500);chk('repeat starts a fresh workout today',pg.evaluate("curTab(C())")=='home' and pg.evaluate("ensureOwn().sessions.length")==2 and pg.evaluate("ensureOwn().sessions.at(-1).ex[0].n")=='Bench')
    for tab,need,no in [('body',['Progress'],[]),('targets',[],[])]:
        pg.evaluate("go('hub');setTab('%s')"%tab);pg.wait_for_timeout(450);tt=ST()
        chk('tab %s content'%tab,all(x in tt for x in need) and all(x not in tt for x in no),tt[:200])
    pg.evaluate("go('hub');setTab('targets')");pg.wait_for_timeout(450);tt=ST();chk('targets has muscle comparison',('uscle' in tt),tt[:300]);shot('q_targets.png')
    pg.evaluate("go('hub');setTab('body')");pg.wait_for_timeout(450);shot('q_progress.png')
    pg.evaluate("go('hub');setTab('overview')");pg.wait_for_timeout(450);shot('q_overview.png')
    chk('no page errors',not errs,errs[:3])
    b.close()
srv.shutdown();print('\n'.join(res));print('ALL PASS' if ok else 'SOME FAIL')
