"""Shared harness for the Phase 20 / 20.1 tests.
Needs: python3, playwright (pip install playwright; playwright install chromium).
Paths are relative to this file: the project is the folder holding index.html and client/app.html
(looked up as $TL_ROOT, ../app, ../tl or ..). Baseline fixture: fixtures/coach-before-phase20.html (the app before Phase 20)."""
import os,sys,json,time,base64,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
import netguard  # blocks every network request that is not to this computer; see netguard.py
HERE=Path(__file__).resolve().parent
def find_root():
    for c in [os.environ.get('TL_ROOT'),HERE.parent/'app',HERE.parent/'tl',HERE.parent,HERE/'tl',HERE.parent.parent]:
        if c and (Path(c)/'index.html').exists() and (Path(c)/'client'/'app.html').exists():return Path(c).resolve()
    sys.exit('Project not found. Set TL_ROOT to the folder with index.html and client/app.html')
ROOT=find_root();FIX=HERE/'fixtures';OUT=HERE/'out';OUT.mkdir(exist_ok=True)
for need in [FIX/'coach-before-phase20.html']:
    if not need.exists():sys.exit('Missing fixture '+str(need))
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
        def translate_path(self,path):
            p=path.split('?')[0].lstrip('/')
            if p.startswith('__fixtures__/'):return str(FIX/p[len('__fixtures__/'):])
            return str(ROOT/p)
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
    return srv,'http://127.0.0.1:%d/'%srv.server_address[1]
def b64(d):return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
class Checks:
    def __init__(s):s.res=[];s.ok=True
    def __call__(s,n,c,i=''):
        s.ok&=bool(c);line=('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:500]);s.res.append(line);print(line,flush=True)
    def done(s):
        print('%d checks, %d failed'%(len(s.res),sum(r.startswith('FAIL') for r in s.res)));print('ALL PASS' if s.ok else 'SOME FAILED');return 0 if s.ok else 1
OWN_JS="window.OWN=()=>typeof ensureOwn=='function'?ensureOwn():ownC();"
# 1.6.0: in a page, leaves only the Deadlift in correct form in the table of approved 3D demonstrations: the checks of what an unapproved movement shows need one, whatever is approved today
D3ONE="()=>{for(const n of Object.keys(D3T))if(n!='Deadlift')delete D3T[n];const d=D3T.Deadlift,a=d.v[''];d.v={'':{m:a.m,mu:a.mu}};D3I.delete(D3T);D3L.delete(D3T)}"
def open_app(browser,base,kind,w=390,h=844):
    """kind 'coach' = trainer app, 'client' = solo personal app, 'coached' = client app linked to a coach (both signed in through a mocked Supabase)."""
    ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1)
    errs=[]
    if kind in('client','coached'):
        tok='h.'+b64({'sub':'uid-2','email':'sam@x.com','exp':int(time.time())+3600})+'.s';store={}
        def handler(route,req):
            u=req.url;m=req.method
            if m=='OPTIONS':return route.fulfill(status=204,headers=CORS)
            if '/rest/v1/tl_docs' in u:
                if m=='GET':return route.fulfill(status=200,headers={**CORS,'content-type':'application/json'},body=json.dumps([{'kind':k[0],'id':k[1],'data':v} for k,v in store.items()]))
                if m=='POST':b=json.loads(req.post_data);store[(b['kind'],b['id'])]=b['data'];return route.fulfill(status=201,headers=CORS,body='')
                return route.fulfill(status=204,headers=CORS)
            return route.fulfill(status=404,headers={**CORS,'content-type':'application/json'},body='{}')
        ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(base+'client/app.html');pg.wait_for_timeout(600)
        pg.evaluate("([t])=>{localStorage.setItem('tlc_sb',JSON.stringify({at:t,rt:'rt',exp:Date.now()+3600000,uid:'uid-2',email:'sam@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:"+('true' if kind=='coached' else 'false')+",name:'Sam'}))}",[tok])
        pg.goto(base+'client/app.html');pg.wait_for_timeout(2200)
    else:
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(base+'index.html');pg.wait_for_timeout(1500)
    pg.evaluate("()=>{"+OWN_JS+"}")
    return ctx,pg,errs
# a block with logged workouts in weeks 1-3. Sessions 's1' has no phase label (as in data from before the label existed).
SEED="""()=>{const c=OWN();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};
c.prg={id:'pg1',name:'Strength Block',start:D(15),days:[{id:'d1',name:'Push',ex:[{id:'e1',n:'Bench',s:'4',r:'5',w:'100',pr:{m:'w',a:5,ev:1,ok:true}},{id:'e2',n:'Row',s:'3',r:'8',w:'80'}]},{id:'d2',name:'Pull',ex:[{id:'e3',n:'Squat',s:'3',r:'5',w:'140',pr:{m:'w',a:10,ev:2,ok:false}}]}],
 blk:{weeks:8,rnd:2.5,ov:{},wo:0,goal:'Build strength',wn:{'2':'Moderate week'},phases:[{id:'p1',t:'hyp',name:'Hypertrophy',from:1,to:3,goal:'',vp:100,ip:100,rp:'8-12',rir:'2',rest:90},{id:'p2',t:'str',name:'Strength',from:4,to:7,goal:'',vp:100,ip:100,rp:'3-6',rir:'2',rest:180},{id:'p3',t:'dl',name:'Deload',from:8,to:8,goal:'',vp:60,ip:90,rp:'',rir:'4',rest:''}]}};
const set=(r,w)=>({r:String(r),w:String(w),d:true});
c.sessions=[1,2,3].map(k=>{const s={id:'s'+k,date:D(15-(k-1)*7),name:'Push',fin:true,pid:'pg1',pdi:'d1',pwk:k,ex:[{n:'Bench',s:'4',r:'5',w:String(100+5*(k-1)),sl:[set(5,100+5*(k-1)),set(5,100+5*(k-1))]}]};if(k>1){s.pph='hyp';s.pphn='Hypertrophy'}return s});
c.sessions.push({id:'old',date:D(60),name:'Old',fin:true,ex:[{n:'Curl',s:'3',r:'10',w:'20',sl:[set(10,20)]}]});
c.pgh=[];sv();view={t:'client',id:c.id,tab:'train'};R()}"""
SHT_JS="(document.querySelector('.sh')||{innerText:''}).innerText"
