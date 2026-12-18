from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,sys
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8781),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8781/'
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
    # seed real-looking logged data through the app's own data model (test data only)
    pg.evaluate("""()=>{const c=ensureOwn();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};
    const mk=(id,n,name,ex)=>({id,date:D(n),name,fin:true,ex});
    const set=(r,w)=>({r:String(r),w:String(w),d:true});
    c.sessions=[
     mk('v1',30,'Push',[{n:'Bench',s:'3',r:'5',w:'100',sl:[set(5,100),set(5,100),set(5,100)]}]),
     mk('v2',16,'Push',[{n:'Bench',s:'3',r:'5',w:'105',sl:[set(5,105),set(5,105),set(5,105)]}]),
     mk('v3',9,'Push',[{n:'Bench',s:'3',r:'5',w:'110',sl:[set(5,110),set(5,110),set(4,110)]},{n:'Plank',s:'1',r:'60',w:'',sl:[{r:'60',w:'',d:true}]}]),
     mk('v4',2,'Push',[{n:'Bench',s:'3',r:'5',w:'115',sl:[set(5,115),set(5,115),set(5,115)]}]),
     {id:'v5',date:D(1),name:'Unfinished',ex:[{n:'Bench',s:'1',r:'5',w:'500',sl:[{r:'5',w:'500',d:false}]}]}];
    view={t:'client',id:c.id,tab:'body',ps:'vol'};sv();R()}""");pg.wait_for_timeout(600)
    t=ST()
    exp_total=5*100*3+5*105*3+(5*110*2+4*110)+5*115*3
    chk('Training volume card present',('Training volume' in t),t[:200])
    chk('total volume = sum of completed sets only (incomplete 500 lb set excluded)',('{:,}'.format(exp_total) in t),(exp_total,t[:600]))
    # weekly / monthly views
    chk('weekly view default',pg.evaluate("(view.vm||'w')")=='w')
    pg.click("button:has-text('Monthly')");pg.wait_for_timeout(300);t=ST();chk('monthly toggle works',('per month' in t.lower()),t[:200])
    pg.click("button:has-text('Weekly')");pg.wait_for_timeout(300)
    # unfinished workout excluded from completed counts
    t=ST();chk('report counts 4 completed sessions',pg.evaluate("doneS(ensureOwn(),()=>true).length")==4)
    # this-week / this-month volume computed by date
    wk=pg.evaluate("(()=>{const c=ensureOwn(),now=new Date(),s0=new Date(now.getFullYear(),now.getMonth(),now.getDate()-now.getDay()),A=ymd(s0);return doneS(c,d=>d>=A).reduce((t,x)=>t+sVol(x),0)})()")
    chk('week volume matches recorded sets (JS check vs formula)',wk in (0,5*115*3),wk)
    shot('q_prog_dash.png')
    # editing a workout updates the dashboard
    pg.evaluate("()=>{const c=ensureOwn();c.sessions.find(s=>s.id=='v4').ex[0].sl[0].w='200';sv();R()}");pg.wait_for_timeout(400)
    t=ST();new_total=exp_total+5*(200-115);chk('editing a log updates total',('{:,}'.format(new_total) in t),(new_total,t[:500]))
    # exercise history opens with previous performances
    pg.evaluate("exH(ensureOwn().id,'Bench')");pg.wait_for_timeout(700);t=ST();chk('exercise history opens for Bench and ignores the unfinished 500 lb set',('Bench' in t) and '500×5' not in t and '500 × 5' not in t and '200 × 5' in t,t[:400]);shot('q_exhist.png')
    pg.evaluate("shClose();shClose()");pg.wait_for_timeout(300)
    # persistence: reload keeps data (cloud store mocked)
    pg.reload();pg.wait_for_timeout(2500);pg.evaluate("go('hub');view.ps='vol';setTab('body')");pg.wait_for_timeout(500);t=ST();chk('data persists after refresh',('Training volume' in t) and ('{:,}'.format(new_total) in t),t[:300])
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
