from paths import ROOT,OUT
import os
VW=int(os.environ.get('VW','390'));VH=int(os.environ.get('VH','844'))
import json,threading,http.server,functools,base64,time,sys
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8785),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8785/'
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
    ctx=b.new_context(viewport={'width':VW,'height':VH},device_scale_factor=2,has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B+'client/app.html');pg.wait_for_timeout(800)
    chk('not signed in goes to gate',pg.url.endswith('/client/index.html') or pg.url.endswith('/client/'),pg.url)
    pg.evaluate("([t])=>{localStorage.setItem('tlc_sb',JSON.stringify({at:t,rt:'rt',exp:Date.now()+3600000,uid:'uid-2',email:'sam@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[tok])
    pg.goto(B+'client/app.html');pg.wait_for_timeout(2500)
    T=lambda:pg.evaluate("document.body.innerText")
    ST=lambda:pg.evaluate("document.body.innerText")
    def shot(n):pg.screenshot(path=str(OUT/n))
    pg.wait_for_timeout(600)
    pg.evaluate("""()=>{const c=ensureOwn();c.sessions=[];c.prg=null;sv();go('hub');setTab('train');R()}""");pg.wait_for_timeout(400)
    pg.evaluate("pStart('blank')");pg.wait_for_timeout(500)
    for t in pg.locator("button:has-text('Start')").all()[:0]:pass
    pg.evaluate("(()=>{const s=ensureOwn().sessions.at(-1)||(mkS(td(),'blank'),ensureOwn().sessions.at(-1));pickS(s.id)})()");pg.wait_for_timeout(600)
    pg.fill('#pq','Zzz Cable Fly');pg.wait_for_timeout(300)
    first=pg.evaluate("document.querySelector('#pl .xr')&&document.querySelector('#pl .xr').innerText")
    chk('P1 new-exercise row is the first thing in the results',first and 'Zzz Cable Fly' in first and 'new exercise' in first,first)
    d=pg.evaluate("[getComputedStyle(document.getElementById('pfc')).display,document.getElementById('pkft').firstChild?getComputedStyle(document.getElementById('pkft').firstChild).display:'none',document.getElementById('pkft').offsetHeight]");chk('P2 no filter row without active filters; the Add button stays, disabled, with nothing selected (1.4.9)',d[0]=='none' and d[2]>0 and pg.locator('#pkft button').is_disabled(),d)
    pg.screenshot(path=str(OUT/'ed_picker.png'))
    h=pg.evaluate("(()=>{const r=document.querySelector('.sh.tall').getBoundingClientRect();return [r.top,r.height,innerHeight]})()");chk('P2c picker sheet is near full height',h[1]>=h[2]-20,h)
    pg.fill('#pq','Cable Chest Press');pg.wait_for_timeout(300);pg.set_viewport_size({'width':390,'height':440});pg.wait_for_timeout(300);pg.screenshot(path=str(OUT/'ed_picker_kbd.png'));vis=pg.evaluate("(()=>{const r=document.querySelector('#pl .pkr').getBoundingClientRect();return [r.top,r.bottom,innerHeight]})()");chk('P2b with keyboard-sized screen (440px) the first match is fully visible',vis[1]<vis[2],vis);pg.set_viewport_size({'width':390,'height':844});pg.fill('#pq','Zzz Cable Fly');pg.wait_for_timeout(300)
    pg.click('#pl .pkadd');pg.click('#pkft button.p');pg.wait_for_timeout(500)
    s=pg.evaluate("ensureOwn().sessions.at(-1).ex.map(e=>e.n)");chk('P3 tapping it, then Add, adds the exercise (1.4.0: it joins the selection)',s==['Zzz Cable Fly'],s)
    pg.evaluate("exS(ensureOwn().sessions.at(-1).id,0)");pg.wait_for_timeout(500)
    n0=pg.evaluate("ensureOwn().sessions.at(-1).ex[0].sl.length")
    pg.evaluate("document.querySelectorAll('.fsb')[1].dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,isPrimary:true,pointerId:1,button:0}))");pg.wait_for_timeout(700)
    chk('S1 long-press on a set number opens the set menu',pg.evaluate("!!document.getElementById('cxo')"))
    pg.evaluate("document.querySelectorAll('.fsb')[1].dispatchEvent(new PointerEvent('pointerup',{bubbles:true}));document.querySelectorAll('.fsb')[1].click()");pg.wait_for_timeout(200)
    chk('S2 the release click does not instantly re-toggle/close it',pg.evaluate("!!document.getElementById('cxo')"))
    pg.screenshot(path=str(OUT/'ed_setmenu.png'))
    pg.click("#cxo button:has-text('Delete set')");pg.wait_for_timeout(400)
    n1=pg.evaluate("ensureOwn().sessions.at(-1).ex[0].sl.length");t=pg.evaluate("document.querySelector('.toast')&&document.querySelector('.toast').innerText")
    chk('S3 set removed, menu closed, toast shown',n1==n0-1 and not pg.evaluate("!!document.getElementById('cxo')") and t and 'Set 2 removed' in t,(n0,n1,t))
    pg.evaluate("moreX(XS.id,XS.j)");pg.wait_for_timeout(400);pg.click("button:has-text('Remove last set')");pg.wait_for_timeout(400)
    t=pg.evaluate("document.querySelector('.toast')&&document.querySelector('.toast').innerText");chk('S4 More > Remove last set closes menu and shows a toast',t and 'removed' in t and pg.evaluate("ensureOwn().sessions.at(-1).ex[0].sl.length")==n1-1,t)
    pg.screenshot(path=str(OUT/'ed_after.png'))
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
