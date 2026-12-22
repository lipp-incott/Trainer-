"""Real WebKit engine (WebKitGTK 2.52, not iOS Safari): import, save, assign, recalculate at phone width."""
import json,subprocess,sys,time,urllib.request,threading,http.server,functools,base64,os,tempfile
R='.';sys.path.insert(0,R+'/testkit/tests')
from program_import_book import build
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8899),functools.partial(Q,directory=R)).serve_forever,daemon=True).start()
subprocess.Popen(['WebKitWebDriver','--port=4455'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(2)
def rq(m,p,b=None):
    r=urllib.request.Request('http://127.0.0.1:4455'+p,method=m,data=None if b is None else json.dumps(b).encode(),headers={'content-type':'application/json'})
    try:return json.load(urllib.request.urlopen(r,timeout=60))['value']
    except urllib.error.HTTPError as e:raise SystemExit(e.read().decode()[:600])
s=rq('POST','/session',{'capabilities':{'alwaysMatch':{'webkitgtk:browserOptions':{'binary':'/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser','args':['--automation']}}}});S='/session/'+s['sessionId'];print(s['capabilities'].get('browserName'),s['capabilities'].get('browserVersion'))
E=lambda j:rq('POST',S+'/execute/sync',{'script':j,'args':[]})
def shot(n):open('/tmp/w/'+n,'wb').write(base64.b64decode(rq('GET',S+'/screenshot')))
def el(c):return list(rq('POST',S+'/element',{'using':'css selector','value':c}).values())[0]
ok=True
def chk(n,c,i=''):
    global ok;ok&=bool(c);print('PASS' if c else 'FAIL',n,'' if c else i)
rq('POST',S+'/window/rect',{'width':430,'height':900})
rq('POST',S+'/url',{'url':'http://127.0.0.1:8899/index.html'});time.sleep(2)
E("localStorage.clear();localStorage.setItem('trainerlog1',JSON.stringify({clients:[{id:'c1',name:'Ana Test',sessions:[],bw:[]}],tpl:[]}));location.reload()");time.sleep(2)
E("window.__e=[];addEventListener('error',e=>__e.push(e.message));addEventListener('unhandledrejection',e=>__e.push(String(e.reason)));go('prg')");time.sleep(.5)
def tap(js):E(js+".click()");time.sleep(.5)
tap("[...document.querySelectorAll('a')].find(a=>a.textContent=='Import')")
f=tempfile.mkdtemp()+'/plan.xlsx';open(f,'wb').write(build()[0]);rq('POST',S+'/element/'+el('.sh input[type=file]')+'/value',{'text':f});time.sleep(3)
chk('real .xlsx opened with WebKit decompression and XML parser',E("return PI&&PI.D?PI.D.weeks.length:JSON.stringify(PI)")==16,E("return JSON.stringify(PI&&PI.err)"));shot('wk1.png')
E("PI.names.forEach(x=>{if(!x.to)x.to=x.sug[0]?{t:'use',n:x.sug[0].n,v:x.sug[0].v}:{t:'use',n:'Deadlift',v:''}});shR()");time.sleep(.3)
chk('no sideways overflow',E("const a=SH.at(-1).querySelector('.sb');return a.scrollWidth<=a.clientWidth"))
tap("document.getElementById('pisv')");chk('saved with 16 exact weeks',E("return Object.keys(JSON.parse(localStorage.getItem('trainerlog1')).tpl[0].blk.wd).length")==16)
E("pgAssign(0,'c1')");time.sleep(.5);tap("[...document.querySelectorAll('.sh button')].find(b=>b.textContent=='Assign program')")
chk('assigned with start date',E("return db.clients[0].prg.start===td()&&pubBuild(db.clients[0]).items.length===48"))
E("go('client','c1');pgRefS('c1',-1)");time.sleep(1.5);E("const i=document.querySelector('input[aria-label=\"New Squat in lb\"]');i.value='340';i.dispatchEvent(new Event('change'))");time.sleep(.6);shot('wk2.png')
E("pgRefGo()");time.sleep(.4);tap("[...document.querySelectorAll('.dlgb button')].find(b=>b.textContent.includes('Recalculate'))")
chk('recalculated and stored',E("const p=JSON.parse(localStorage.getItem('trainerlog1')).clients[0].prg;return p.blk.imp.refs[0].value===340&&p.blk.wd[1][p.days[0].id].ex[0].imp.ld.rv===340"))
chk('no script errors',E("return __e.length")==0,E("return __e"))
rq('DELETE',S);print('ALL PASSED' if ok else 'FAILED')
