from paths import ROOT,OUT
import http.server,functools,threading
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8783),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8783/'
res=[];ok=True
def chk(n,c,i=''):
    global ok;ok&=bool(c);res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:300]))
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':800});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B+'index.html');pg.wait_for_timeout(1500)
    ST=lambda:pg.evaluate("document.body.innerText")
    nv=lambda:pg.evaluate("document.getElementById('nv').innerText.replace(/\\s+/g,' ').toLowerCase()")
    pg.evaluate("""()=>{const c=ownC();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};const set=(r,w)=>({r:String(r),w:String(w),d:true});
    c.prg={id:'pg1',name:'Strength Block',days:[{id:'d1',name:'Push Day',ex:[{n:'Bench',s:'3',r:'5',w:'100'}]},{id:'d2',name:'Pull Day',ex:[{n:'Barbell Row',s:'3',r:'8',w:'80'}]}]};
    c.sessions=[{id:'a1',date:D(9),name:'Push Day',fin:true,ex:[{n:'Bench',s:'3',r:'5',w:'100',sl:[set(5,100),set(5,100),set(5,100)]}]},{id:'a2',date:D(2),name:'Push Day',fin:true,ex:[{n:'Bench',s:'3',r:'5',w:'105',sl:[set(5,105),set(5,105),set(5,105)]}]}];
    sv();go('client',c.id)}""");pg.wait_for_timeout(700)
    chk('My Training bottom bar',nv().split()==['today','training','history','progress','profile'],nv())
    t=ST();chk('Home: greeting, up next, week, recent, program',('good' in t.lower()) and 'up next' in t.lower() and 'this week' in t.lower() and 'Strength Block' in t and 'My Training,' not in t,t[:400]);pg.screenshot(path=str(OUT/'cn_home.png'))
    pg.evaluate("pStart('p1')");pg.wait_for_timeout(600);t=ST();chk('start opens logging in Training',('Pull Day' in t) and 'Finish' in t and pg.evaluate("!!axFocus()") and pg.evaluate("curTab(C())")=='train',t[:200])
    pg.evaluate("setTab('home')");pg.wait_for_timeout(300);t=ST();chk('Home shows Resume',('Resume workout' in t))
    pg.evaluate("()=>{const s=ownC().sessions.at(-1);s.ex[0].sl[0].d=true;s.fin=true;sv();R()}");pg.wait_for_timeout(400);t=ST();chk('after finishing no Resume',('Resume' not in t) and 'complete' in t.lower())
    pg.evaluate("setTab('train')");pg.wait_for_timeout(400);t=ST();chk('Training: program, library',('Strength Block' in t) and 'Exercise library' in t);pg.screenshot(path=str(OUT/'cn_train.png'))
    for sub,need in [('sum',['Progress report']),('str',['Strength progression']),('vol',['Training volume']),('tgt',['Weekly'])]:
        pg.evaluate("view.ps='%s';setTab('body')"%sub);pg.wait_for_timeout(400);tt=ST().lower();chk('Progress/%s'%sub,all(x.lower() in tt for x in need),tt[:150])
    pg.evaluate("setTab('log')");pg.wait_for_timeout(400);t=ST();chk('History: calendar + repeat',('Calendar' in t) and 'Repeat this workout' in t);chk('History: personal records (moved from Progress in 1.2.9)','Personal records' in t and 'Timeline' in t);pg.screenshot(path=str(OUT/'cn_hist.png'))
    pg.evaluate("setTab('home');cMenu()");pg.wait_for_timeout(400);t=pg.evaluate("document.querySelector('.sheet,.sh,[class*=sheet]').innerText")
    chk('menu: personal, no archive/delete',('Edit my details' in t) and 'Weekly goal' in t and all(x not in t for x in ['Archive','Delete','Status']),t[:300]);pg.evaluate("shClose()")
    # a real client has the client workspace
    pg.evaluate("()=>{const c={id:'zz',name:'Alex',goal:'',inj:'',bw:[],sessions:[]};db.clients.push(c);sv();go('client','zz')}");pg.wait_for_timeout(500)
    chk('other clients have the client tabs (1.4.0)',nv().split()==['overview','training','log','progress','details'],nv())
    t=ST();chk('other client: name in the bottom bar, profile block on Overview (1.4.0)',pg.evaluate("document.getElementById('axx').innerText.includes('Alex')&&!!document.querySelector('.pfh')"))
    pg.evaluate("setTab('body')");pg.wait_for_timeout(400);t=ST();chk('other client Progress unchanged (has consistency + bodyweight)',('onsistency' in t) and 'Bodyweight' in t)
    chk('no page errors',not errs,errs)
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
