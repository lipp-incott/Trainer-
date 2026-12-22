from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,sys
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8776),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8776/'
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
    pg.evaluate("setTab('overview')");pg.wait_for_timeout(300);t=T();chk('shows personal greeting for Sam',('Sam' in t) and 'good' in t.lower(),t[:300])
    chk('no coach words on home',all(x not in t for x in ['Client profile','Clients','Add client','Client app','Active']),t[:400])
    pg.screenshot(path=str(OUT/'pe_home.png'))
    nav=pg.evaluate("document.getElementById('nv').innerText").lower();pass
    pg.click("#nv a:has-text('Today')");pg.wait_for_timeout(500);pg.screenshot(path=str(OUT/'pe_workout.png'));t=T();chk('workout tab renders',len(t)>50,t[:200])
    pg.click("#nv a:has-text('Progress')");pg.wait_for_timeout(500);pg.screenshot(path=str(OUT/'pe_progress.png'))
    pg.evaluate("go('cal')");pg.wait_for_timeout(500);pg.screenshot(path=str(OUT/'pe_cal.png'))
    pg.evaluate("go('hub');cMenu()");pg.wait_for_timeout(500);t=T();chk('more sheet lists personal items',all(x in t for x in ['Exercise library','Programs and templates','Settings']),t[-400:])
    pg.screenshot(path=str(OUT/'pe_more.png'))
    pg.evaluate("shClose();openSet()");pg.wait_for_timeout(500);t=T();chk('settings has no client section',('Add client' not in t) and 'Import from Notes' not in t,t[:500]);pg.screenshot(path=str(OUT/'pe_settings.png'))
    pg.evaluate("shClose();startW()");pg.wait_for_timeout(600);pg.screenshot(path=str(OUT/'pe_start.png'))
    chk('uses its own storage keys',pg.evaluate("localStorage.getItem('trainerlog1')")is None and pg.evaluate("localStorage.getItem('tlcapp1')") is not None)
    chk('one own profile saved to cloud store',any(k[0]=='client' for k in STORE),list(STORE))
    chk('no page errors',not errs,errs[:3])
    b.close()
srv.shutdown();print('\n'.join(res));print('ALL PASS' if ok else 'SOME FAIL')
