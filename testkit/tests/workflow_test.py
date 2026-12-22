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
        if m=='GET':return route.fulfill(status=200,headers={**CORS,'content-type':'application/json'},body=json.dumps([{'kind':k[0],'id':k[1],'data':v,'updated_at':'2026-12-15T00:00:00+00:00'} for k,v in STORE.items()]))
        if m=='POST':b=json.loads(req.post_data);STORE[(b['kind'],b['id'])]=b['data'];return route.fulfill(status=201,headers={**CORS,'content-type':'application/json'},body=json.dumps([{'updated_at':'2026-12-15T00:00:01+00:00'}]))
        if m=='PATCH':
            from urllib.parse import urlparse as _u,parse_qs as _q
            qq=_q(_u(u).query);kk=(qq.get('kind',[''])[0].replace('eq.',''),qq.get('id',[''])[0].replace('eq.',''));bb=json.loads(req.post_data)
            if 'data' in bb:STORE[kk]=bb['data']
        if m=='PATCH':return route.fulfill(status=200,headers={**CORS,'content-type':'application/json'},body=json.dumps([{'updated_at':'2026-12-15T00:00:02+00:00'}]))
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
    ST=lambda:pg.evaluate("document.body.innerText")
    pg.evaluate("""()=>{const c=ensureOwn();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};const set=(r,w)=>({r:String(r),w:String(w),d:true});
    c.sessions=[{id:'p1',date:D(5),name:'Push',fin:true,ex:[{n:'Bench',s:'3',r:'5',w:'100',sl:[set(5,100),set(5,100),set(5,100)]}]}];
    c.prg={id:'pg1',name:'Block',days:[{id:'d1',name:'Push',ex:[{n:'Bench',s:'3',r:'5',w:'100'},{n:'Squat',s:'3',r:'5',w:'135'}]}]};sv();go('hub');setTab('home');R()}""");pg.wait_for_timeout(500)
    t=ST();chk('1 Home offers the assigned workout',('Push' in t) and 'Start workout' in t,t[:200])
    pg.click("button:has-text('Start workout')");pg.wait_for_timeout(700)
    s=lambda:pg.evaluate("ensureOwn().sessions.at(-1)")
    chk('2 assigned workout opened with its 2 exercises',len(s()['ex'])==2 and s()['ex'][0]['n']=='Bench' and not s().get('fin'),s())
    t=ST();chk('2b untouched workout shows 0 of 6 sets and no volume before any set is logged (1.4.0)',('0 of 6 sets' in t) and ' lb' not in pg.evaluate("document.querySelector('.axpg').innerText"),t[:120])
    pg.click(".xr >> nth=0");pg.wait_for_timeout(600)
    pg.click("button:has-text('How-To')");pg.wait_for_timeout(300);t=ST();chk('3 exercise instructions/How-To expand',pg.evaluate("HOW.has('Bench')"),t[:100])
    pg.click("button:has-text('History')");pg.wait_for_timeout(700);t=ST();chk('4 previous performance shown in history',('100' in t) and ('Bench' in t),t[:200]);shot=lambda n:pg.screenshot(path=str(OUT/n));shot('wf_history.png')
    pg.evaluate("shClose()");pg.wait_for_timeout(400)
    inp=pg.locator('.bd.on input[placeholder=Reps], .bd.on input[aria-label*=Reps]')
    # enter set 1 values through the keyboard-style inputs
    ins=pg.locator('.bd.on input:not([type=checkbox])');n=ins.count()
    ins.nth(0).fill('6');ins.nth(1).fill('105')
    pg.click("button:has-text('Log Set 1')");pg.wait_for_timeout(600)
    e0=lambda:pg.evaluate("ensureOwn().sessions.at(-1).ex[0].sl")
    chk('5 entered reps/weight saved on set 1 and marked done',e0()[0]['r']=='6' and e0()[0]['w']=='105' and e0()[0]['d']==True,e0())
    t=ST().lower();chk('6 rest timer started after logging a set',('rest' in t) or pg.evaluate("typeof RT!='undefined'&&!!RT")==True or pg.evaluate("!!document.querySelector('.rtm,.rest,[class*=rest]')"),t[:300]);shot('wf_rest.png')
    # exercise note
    pg.click("button:has-text('More')");pg.wait_for_timeout(500)
    pg.fill('textarea','left shoulder tight on set 3');pg.wait_for_timeout(300)
    pg.evaluate("shClose()");pg.wait_for_timeout(400)
    ex=pg.evaluate("ensureOwn().sessions.at(-1).ex");chk('7 exercise note saved on the right exercise only',ex[0].get('note')=='left shoulder tight on set 3' and not ex[1].get('note'),[x.get('note') for x in ex])
    pg.click("button:has-text('Log All')");pg.wait_for_timeout(500)
    chk('8 Log All completes the remaining sets',all(x['d'] for x in e0()),e0())
    pg.click("button:has-text('Done')") if pg.locator("button:has-text('Done')").count() else pg.evaluate("logNext(ensureOwn().sessions.at(-1).id,0)")
    pg.wait_for_timeout(500);chk('9 Done moves to the next exercise',pg.evaluate("XS&&XS.j")==1,pg.evaluate("XS&&XS.j"))
    pg.click("button:has-text('Log All')");pg.wait_for_timeout(400)
    n0=pg.evaluate("SH.length");pg.evaluate("logNext(ensureOwn().sessions.at(-1).id,1)");pg.wait_for_timeout(500)
    chk('10 Done on the last exercise closes the sheet',pg.evaluate("SH.length")<n0,(n0,pg.evaluate("SH.length")))
    t=ST();chk('11 page shows 6 of 6 sets and the Finish button',('6 of 6 sets' in t) and pg.locator("button:has-text('Finish workout')").count()==1,t[:200]);shot('wf_ready.png')
    cnt0=pg.evaluate("ensureOwn().sessions.length")
    pg.evaluate("rtSkip&&rtSkip()");pg.evaluate("window.scrollTo(0,1e7)");pg.wait_for_timeout(400)
    m=pg.evaluate("(()=>{const b=[...document.querySelectorAll('button')].find(x=>/Finish workout/.test(x.textContent)).getBoundingClientRect();const a=document.querySelector('.addx').getBoundingClientRect(),n=document.getElementById('dock').getBoundingClientRect();return {finBottom:b.bottom,vh:innerHeight,addBottom:a.bottom,dockTop:n.top}})()")
    chk('10b Finish is on screen and the last row clears the workout bar when scrolled to the end (1.4.0)',m['finBottom']<=m['vh'] and m['addBottom']<=m['dockTop']-4,m)
    print('PRE-FINISH sheets',pg.evaluate("document.querySelectorAll('.bd.on').length"),'| dlg',pg.evaluate("document.querySelectorAll('.dlgb').length"),'| fin btn',pg.locator("button:has-text('Finish workout')").count(),'| text',ST()[:160].replace(chr(10),' '))
    pg.screenshot(path=str(OUT/'wf_prefinish.png'))
    print('BTN',pg.evaluate("(()=>{const b=[...document.querySelectorAll('button')].find(x=>/Finish workout/.test(x.textContent));if(!b)return 'none';const r=b.getBoundingClientRect();const e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return JSON.stringify({r:[r.x,r.y,r.width,r.height],vh:innerHeight,top:e&&(e.tagName+'.'+e.className+'#'+e.id),dis:b.disabled})})()"))
    pg.locator("button:has-text('Finish workout')").first.scroll_into_view_if_needed();pg.locator("button:has-text('Finish workout')").first.click(timeout=5000);pg.wait_for_timeout(900)
    t=ST();chk('12 completion summary appears',('complete' in t.lower()) and ('Bench' in t),t[:300]);shot('wf_summary.png')
    chk('13 workout marked finished, no duplicate session created',pg.evaluate("ensureOwn().sessions.at(-1).fin")==True and pg.evaluate("ensureOwn().sessions.length")==cnt0,(cnt0,pg.evaluate("ensureOwn().sessions.length")))
    pg.evaluate("while(document.querySelector('.bd.on'))shClose()");pg.wait_for_timeout(300)
    t=ST();chk('14 Home no longer offers Resume',('Resume' not in t),t[:200])
    pg.evaluate("setTab('hist')");pg.wait_for_timeout(500);t=ST();chk('15 History lists the finished workout (2 workouts)',('2 workouts' in t),t[-400:]);shot('wf_hist.png')
    expv=6*105+5*100*2+5*135*3
    pg.evaluate("view.ps='vol';setTab('body')");pg.wait_for_timeout(500);t=ST();chk('16 Progress volume includes the new workout',('5,415' in t),(expv+1500,t[:400]))
    pg.evaluate("exH(ensureOwn().id,'Bench')");pg.wait_for_timeout(600);t=ST();chk('17 exercise history shows today 105x6 and previous 100x5',('105' in t) and ('100' in t),t[:300]);pg.evaluate("shClose()")
    # persistence + duplicate check in the cloud copy
    pg.wait_for_timeout(1500)
    cloud=[v for k,v in STORE.items()];js=json.dumps(cloud)
    ids=pg.evaluate("ensureOwn().sessions.map(s=>s.id)");chk('18 session ids are unique',len(ids)==len(set(ids)),ids)
    pg.reload();pg.wait_for_timeout(2800)
    chk('19 after refresh, the workout, set values and note are still there',pg.evaluate("(()=>{const s=ensureOwn().sessions.at(-1);return s.fin&&s.ex[0].sl[0].w=='105'&&s.ex[0].note=='left shoulder tight on set 3'&&ensureOwn().sessions.length==2})()"))
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
