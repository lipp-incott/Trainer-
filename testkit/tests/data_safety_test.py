"""Personal profile and cloud-sync safety (PR 34). Real coach and client apps in Chromium against a mocked cloud that enforces
revision checks (updated_at) and account separation like the live table. Synthetic data only; nothing leaves this computer."""
from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,os,sys
from datetime import date,timedelta
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
PORT=int(os.environ.get('TL_PORT','8791'))
srv=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:%d/'%PORT
D=lambda n:(date.today()+timedelta(days=n)).isoformat()
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
def b64(d):return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
class Cloud:
    def __init__(s):s.docs={};s.offline=False;s.hold=set();s.held=[];s.log=[];s.n=0
    def put(s,uid,kind,id,d):s.n+=1;s.docs.setdefault(uid,{})[(kind,id)]={'data':{'v':1,'s':json.dumps(d,separators=(',',':'),ensure_ascii=False)},'ts':'2026-01-01T00:00:00.%06d+00:00'%s.n}
    def get(s,uid,id,kind='client'):r=s.docs.get(uid,{}).get((kind,id));return r and json.loads(r['data']['s'])
    def ids(s,uid):return sorted(k[1] for k in s.docs.get(uid,{}) if k[0]=='client')
def sess(uid,exp=3600):return {'at':'h.'+b64({'sub':uid,'email':uid+'@example.test','exp':int(time.time())+exp})+'.s','rt':'rt-'+uid,'exp':int((time.time()+exp)*1000),'uid':uid,'email':uid+'@example.test'}
def handler(C):
    def answer(route,req):
        u=urlparse(req.url);m=req.method;q=parse_qs(u.query)
        J=lambda st,o:route.fulfill(status=st,headers={**CORS,'content-type':'application/json'},body=json.dumps(o))
        if u.path=='/auth/v1/token':
            uid=json.loads(req.post_data)['refresh_token'][3:].split('+')[0];s=sess(uid);return J(200,{'access_token':s['at'],'refresh_token':'rt-'+uid+'+2','expires_in':3600})
        a=req.headers.get('authorization','')
        if not a.startswith('Bearer h.'):return J(401,{'message':'no session'})
        p=a[7:].split('.')[1];me=json.loads(base64.urlsafe_b64decode(p+'='*(-len(p)%4)))['sub']
        if u.path=='/rest/v1/client_links':return J(200,[{'id':'L-'+me,'status':'active','coach_id':None,'display_name':'there'}])
        if u.path!='/rest/v1/tl_docs':return J(200,[])
        st=C.docs.setdefault(me,{});C.log.append((me,m,(q.get('id') or [''])[0][3:]))
        if m=='GET':return J(200,[{'kind':k[0],'id':k[1],'data':v['data'],'updated_at':v['ts']} for k,v in st.items()])
        C.n+=1
        if m=='POST':
            b=json.loads(req.post_data);k=(b['kind'],b['id'])
            if k in st:return J(201,[])
            st[k]={'data':b['data'],'ts':b['updated_at']+'#%d'%C.n};return J(201,[{'updated_at':st[k]['ts']}])
        k=(q['kind'][0][3:],q['id'][0][3:]);exp=(q.get('updated_at') or [None])[0]
        if k not in st or (exp and exp[3:]!=st[k]['ts']):return J(200,[])
        if m=='PATCH':
            b=json.loads(req.post_data);st[k]={'data':b['data'],'ts':b['updated_at']+'#%d'%C.n};return J(200,[{'updated_at':st[k]['ts']}])
        st.pop(k);return J(200,[{'updated_at':'x'}])
    def h(route,req):
        if req.method=='OPTIONS':return route.fulfill(status=204,headers=CORS)
        if C.offline:return route.abort()
        u=urlparse(req.url);key='token' if 'auth/v1/token' in u.path else req.method if u.path=='/rest/v1/tl_docs' else ''
        if key in C.hold:C.hold.discard(key);C.held.append((route,req));return
        return answer(route,req)
    h.answer=answer;return h
def S(id,d,w='100',n='Squat',name='Push'):return{'id':id,'date':d,'name':name,'fin':True,'ex':[{'n':n,'s':'1','r':'5','w':w,'rpe':'','note':'','sl':[{'r':'5','w':w,'d':True}]}]}
def P(id,ss,**k):return{'id':id,'name':'My Training','own':True,'goal':'','inj':'','bw':[],'sessions':ss,**k}
def Cl(id,ss,**k):return{'id':id,'name':'Client '+id,'goal':'','inj':'','bw':[],'sessions':ss,**k}
res=[]
def chk(n,c,i=''):
    l=('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:400]);res.append(bool(c));print(l,flush=True)
with sync_playwright() as pw:
    exe=os.environ.get('TL_CHROMIUM');b=pw.chromium.launch(**({'executable_path':exe} if exe else {}));errs=[]
    class Dev:
        """one browser profile = one device; app 'c' coach, 'p' client"""
        def __init__(s,C,app='c',uid='A',db=None,ls=None,wait=1500):
            s.C=C;s.app=app;s.x='tl' if app=='c' else 'tlc';s.K='trainerlog1' if app=='c' else 'tlcapp1';s.PF='tlp' if app=='c' else 'tlcp'
            s.ctx=b.new_context(viewport={'width':390,'height':800});s.h=handler(C);s.ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',s.h)
            pg=s.ctx.new_page();pg.goto(U+'client/index.html' if app=='p' else U+'README.md');pg.evaluate('localStorage.clear()')
            v={s.PF:json.dumps({'s':'name','v':'list','mig1':1})}
            if uid:v[s.x+'_sb']=json.dumps(sess(uid));v[s.x+'_owner']=json.dumps({'u':uid,'e':uid+'@example.test'})
            if app=='p':v['tlc_link']=json.dumps({'id':'L-'+uid,'coach':False,'name':'there'})
            if db is not None:v[s.K]=json.dumps(db)
            v.update(ls or {});pg.evaluate('v=>Object.entries(v).forEach(([k,x])=>localStorage.setItem(k,x))',v);s.pg=pg;s.open(wait)
        def open(s,wait=1500):
            if s.pg.is_closed():s.pg=s.ctx.new_page()
            s.pg.on('pageerror',lambda e:errs.append(s.app+': '+str(e)));s.pg.goto(U+('index.html' if s.app=='c' else 'client/app.html'));s.pg.wait_for_timeout(wait);return s
        def tab(s):
            t=object.__new__(Dev);t.__dict__.update(s.__dict__);t.pg=s.ctx.new_page();return t.open()
        def ev(s,js,a=None):return s.pg.evaluate(js,a)
        def ls(s,k):return s.ev('k=>localStorage.getItem(k)',s.x+'_'+k)
        def wait(s,ms=1300):s.pg.wait_for_timeout(ms);return s
        def crash(s):
            """the phone kills the app: no pagehide save, no pending timer"""
            s.pg.close(run_before_unload=False);return s
        def add(s,cid,x):s.ev("([c,x])=>{const k=db.clients.find(z=>z.id==c);k.sessions.push(x);k.sessions.sort((a,b)=>a.date<b.date?-1:1);return sv()}",[cid,x])
        def sids(s):return s.ev("Object.fromEntries(db.clients.map(c=>[c.id,c.sessions.map(x=>x.id).sort()]))")
        def sync(s,ms=1800):s.ev("sbNow(true)");return s.wait(ms)
        def close(s):s.ctx.close()
    sid=lambda C,uid,id:sorted(x['id'] for x in (C.get(uid,id) or {'sessions':[]})['sessions'])
    PART=[a for a in sys.argv[1:] if a in('coach','client','more','review')] or ['coach','client','more','review']   # optional: only some parts
    for app,nm in [x for x in (('c','coach'),('p','client')) if x[1] in PART]:
        t=lambda x:'%s app: %s'%(nm,x)
        # ---- which personal profile
        C=Cloud();C.put('A','client','old',P('old',[S('o1',D(-90)),S('o2',D(60))]));C.put('A','client','new',P('new',[S('n1',D(-3)),S('n2',D(-2))]))
        d=Dev(C,app);d.wait()
        chk(t('two profiles: the one with the newest past workout is shown, a planned future workout does not count'),d.ev("ownPick().id")=='new')
        chk(t('two profiles: independent of the order'),d.ev("(()=>{db.clients.reverse();const r=ownPick().id;db.clients.reverse();return r})()")=='new')
        chk(t('two profiles: opening the app joins and removes nothing'),C.ids('A')==['new','old'] and sid(C,'A','old')==['o1','o2'] and sid(C,'A','new')==['n1','n2'],(C.ids('A'),d.sids()))
        d.ev("ownReview()");d.wait(400);txt=d.ev("document.querySelector('.sh').innerText")
        chk(t('review lists both copies and says nothing was deleted'),'Nothing was deleted' in txt and txt.count('exercises')==4,txt)
        d.pg.click('.sh button:has-text("Show this one")');d.wait(1500)
        chk(t('the chosen profile is shown and the choice reaches the cloud'),d.ev("ownPick().id")=='old' and (C.get('A','prefs','prefs') or {}).get('ownId')=='old')
        d2=Dev(C,app);chk(t('a second device shows the same choice'),d2.ev("ownPick().id")=='old');d2.close();d.close()
        # ---- creating a profile
        C=Cloud();a=Dev(C,app);z=Dev(C,app)
        for q in (a,z):q.ev("ownC()&&sv()")
        a.wait();z.wait();a.add('own_A',S('a1',D(-1)));a.wait();z.add('own_A',S('z1',D(-1)));z.wait(3000)
        chk(t('two new devices of one account share one profile and keep both workouts'),C.ids('A')==['own_A'] and sid(C,'A','own_A')==['a1','z1'],(C.ids('A'),sid(C,'A','own_A')));a.close();z.close()
        C=Cloud();C.put('A','client','leg',P('leg',[S('l1',D(-9))],bw=[{'d':D(-9),'w':'180'}],goal='Strong'));C.offline=True
        d=Dev(C,app);d.ev("ownC()&&sv()");d.add('own_A',S('n1',D(0)));C.offline=False;d.sync()
        chk(t('workout logged before the first load joins the existing profile instead of splitting it'),C.ids('A')==['leg'] and sid(C,'A','leg')==['l1','n1'],(C.ids('A'),d.sids()))
        chk(t('existing goal and bodyweight are untouched by that'),(lambda c:c['goal']=='Strong' and len(c['bw'])==1)(C.get('A','leg')));d.close()
        C=Cloud();C.put('A','client','leg',P('leg',[S('l1',D(0))]));C.offline=True
        d=Dev(C,app);d.ev("ownC()&&sv()");d.add('own_A',S('n1',D(0),'105'));C.offline=False;d.sync()
        chk(t('same day in both: nothing is joined or dropped, both profiles stay'),C.ids('A')==['leg','own_A'] and sid(C,'A','leg')==['l1'] and sid(C,'A','own_A')==['n1'],C.ids('A'));d.close()
        C=Cloud();C.put('A','client','own_A',P('own_A',[S('l1',D(-5))],bw=[{'d':D(-5),'w':'180'}],goal='Strong',name='Sam'));C.offline=True
        d=Dev(C,app);d.ev("ownC()&&sv()");d.ev("d=>{ownPick().bw.push({d,w:'181'});sv()}",D(0));C.offline=False;d.sync();c=C.get('A','own_A')
        chk(t('an empty new profile never blanks the cloud one (goal, name, weigh-ins, workouts)'),c['goal']=='Strong' and c['name']=='Sam' and [x['w'] for x in c['bw']]==['180','181'] and len(c['sessions'])==1,c);d.close()
        # ---- pending changes
        C=Cloud();C.put('A','client','p',P('p',[S('s1',D(-5))]))
        d=Dev(C,app);d.wait();chk(t('after a complete sync nothing is pending'),d.ls('dirty') is None,d.ls('dirty'))
        d.add('p',S('s2',D(-1)));d.crash();chk(t('app killed right after saving: not uploaded yet'),sid(C,'A','p')==['s1'])
        d.open(2500);chk(t('...and it is kept and uploaded at the next start'),sid(C,'A','p')==['s1','s2'],(sid(C,'A','p'),d.sids()))
        K='tl_dirty' if app=='c' else 'tlc_dirty'
        d.ev("()=>{push=()=>{}}");d.add('p',S('s3',D(0)));d.ev('k=>localStorage.removeItem(k)',K);d.crash();d.open(2500)
        chk(t('unsent workout left by an older version without the pending mark is kept'),sid(C,'A','p')==['s1','s2','s3'],sid(C,'A','p'))
        C.hold.add('PATCH');d.add('p',S('s4',D(0)));d.wait(1000);d.add('p',S('s5',D(0)));d.wait(900)
        chk(t('slow upload: still pending while a newer change waits'),d.ls('dirty')=='1' and len(C.held)==1)
        r,q=C.held.pop();d.h.answer(r,q);d.wait(2200)
        chk(t('...then both workouts are uploaded and pending clears'),sid(C,'A','p')==['s1','s2','s3','s4','s5'] and d.ls('dirty') is None,(sid(C,'A','p'),d.ls('dirty')))
        # ---- a missing local record is not a deletion
        d.crash();pg=d.ctx.new_page();pg.goto(U+'README.md')
        pg.evaluate("([k,q])=>{const v=JSON.parse(localStorage.getItem(k));v.clients[0].sessions.length=1;localStorage.setItem(k,JSON.stringify(v));localStorage.setItem(q,'1')}",[d.K,K]);pg.close();d.open(2500)
        chk(t('older local copy with newer fingerprints: no cloud workout is deleted'),len(sid(C,'A','p'))==5 and len(d.sids()['p'])==5,sid(C,'A','p'))
        # ---- deletions made on purpose
        C.offline=True;d.ev("()=>{const c=db.clients[0];c.sessions=c.sessions.filter(x=>x.id!='s2');sv()}");d.crash();C.offline=False;d.open(2500)
        chk(t('workout deleted offline, app closed: the deletion is carried out'),sid(C,'A','p')==['s1','s3','s4','s5'] and d.ls('del') is None,(sid(C,'A','p'),d.ls('del')))
        d3=Dev(C,app);C.offline=True;d.ev("()=>{const c=db.clients[0];c.sessions=c.sessions.filter(x=>x.id!='s3');sv()}");d.wait(1000);C.offline=False
        d3.ev("()=>{db.clients[0].sessions.find(x=>x.id=='s3').note='edited there';sv()}");d3.wait();d.sync(2500)
        chk(t('deleted here, edited on another device: the edited workout is kept'),'s3' in sid(C,'A','p') and 's3' in d.sids()['p'])
        d3.sync();C.offline=True;d.ev("()=>{db.clients[0].sessions.find(x=>x.id=='s4').note='edited here';sv()}");d.wait(1000);C.offline=False
        d3.ev("()=>{const c=db.clients[0];c.sessions=c.sessions.filter(x=>x.id!='s4');sv()}");d3.wait();d.sync(2500)
        chk(t('edited here, deleted on another device: the edit is kept'),'s4' in sid(C,'A','p'),sid(C,'A','p'));d3.close()
        # ---- storage full
        d.ev("()=>{window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==K)throw new DOMException('full','QuotaExceededError');return window._si.call(this,k,v)}}")
        d.add('p',S('full1',D(0)));d.wait(1600)
        chk(t('storage full: the workout still reaches the cloud, and stays marked as pending here'),'full1' in sid(C,'A','p') and d.ls('dirty')=='1',(sid(C,'A','p'),d.ls('dirty')))
        d.crash();d.open(2500);chk(t('...and it is there after a restart'),'full1' in d.sids()['p'] and 'full1' in sid(C,'A','p'));d.close()
        # ---- account separation
        C=Cloud();C.put('A','client','own_A',P('own_A',[S('a1',D(-1))]));C.put('B','client','own_B',P('own_B',[S('b1',D(-1))]));C.hold.add('GET')
        d=Dev(C,app);d.ev("([k,o,s,w])=>{SYG;localStorage.setItem(k,s);ready=false;syncing=false;localStorage.setItem(o,w);DBU='B';initSync()}",[d.x+'_sb',d.x+'_owner',json.dumps(sess('B')),json.dumps({'u':'B','e':''})]);d.wait()
        r,q=C.held.pop();d.h.answer(r,q);d.wait(2200)
        chk(t('a load for account A that ends after switching to B is ignored'),list(d.sids())==['own_B'] and C.ids('B')==['own_B'] and C.ids('A')==['own_A'],(d.sids(),C.ids('B')));d.close()
        C=Cloud();C.put('A','client','own_A',P('own_A',[S('a1',D(-1))]));d=Dev(C,app);d.wait()
        d.ev("([k,s])=>localStorage.setItem(k,s)",[d.x+'_sb',json.dumps(sess('A',10))]);C.hold.add('token');d.ev("()=>{sbTok().catch(()=>{})}");d.wait(400)
        d.ev("([k,s])=>localStorage.setItem(k,s)",[d.x+'_sb',json.dumps(sess('B'))]);r,q=C.held.pop();d.h.answer(r,q);d.wait(500)
        chk(t('a late token answer for A does not replace the sign-in of B'),json.loads(d.ls('sb'))['uid']=='B',d.ls('sb'))
        d.ev("([k,s])=>localStorage.setItem(k,s)",[d.x+'_owner',json.dumps({'u':'B','e':''})]);before=d.ev('k=>localStorage.getItem(k)',d.K);C.log.clear()
        d.add('own_A',S('a2',D(0)));d.wait(1500);d.ev("()=>{ready=false;syncing=false;initSync()}");d.wait()
        chk(t('account changed in another tab: this tab saves and uploads nothing into it'),d.ev('k=>localStorage.getItem(k)',d.K)==before and not C.docs.get('B') and not [x for x in C.log if x[1]!='GET'],(C.docs.get('B'),C.log))
        chk(t('...and says so'),'changed in another tab' in d.ev("document.body.innerText"));d.close()
        # ---- two tabs
        C=Cloud();C.put('A','client','p',P('p',[S('s1',D(-5))]));d=Dev(C,app);d.wait();e=d.tab();e.wait();C.offline=True
        e.add('p',S('t2',D(0)));e.wait(300);e.crash();C.offline=False;d.sync(2500)
        chk(t('a workout saved in another tab survives the sync of the older tab'),sid(C,'A','p')==['s1','t2'] and d.sids()['p']==['s1','t2'],(sid(C,'A','p'),d.sids()));d.close()
    def more():
        # ================= coach app only =================
        C=Cloud();C.put('A','client','c1',Cl('c1',[S('s1',D(-5))]));C.put('A','client','c2',Cl('c2',[S('s2',D(-5))]));C.put('A','tpl','tpl',{'list':[{'name':'T1','ex':[]},{'name':'T2','ex':[]}]})
        d=Dev(C);d.wait();C.offline=True;d.ev("()=>{db.clients=db.clients.filter(c=>c.id!='c2');db.tpl.splice(0,1);sv()}");d.crash();C.offline=False;d.open(2500)
        chk('client and template deleted offline are deleted after a restart',C.ids('A')==['c1'] and [x['name'] for x in C.get('A','tpl','tpl')['list']]==['T2'],(C.ids('A'),C.get('A','tpl','tpl')))
        d.ev("()=>{window._h=db.clients;db.clients=[];svRaw();sent={...sent};push()}");d.wait()
        chk('a client missing without a deletion is never deleted in the cloud',C.ids('A')==['c1']);d.crash();d.open(2500);chk('...and comes back',list(d.sids())==['c1'],d.sids())
        # restore made offline
        C.offline=True;d.ev("x=>{const n=cl_(db);n.clients[0].sessions.push(x);applyDb(n,null,'Backup restored')}",S('r1',D(-2)));d.crash();C.offline=False;d.open(2500)
        chk('a backup restored offline is not replaced by the cloud copy',sid(C,'A','c1')==['r1','s1'],sid(C,'A','c1'))
        # damaged storage
        d.crash();pg=d.ctx.new_page();pg.goto(U+'README.md');pg.evaluate("localStorage.setItem('trainerlog1','{\"clients\":[{')");pg.close();C.hold.add('GET');d.open(900)
        d.ev("()=>{db.clients.push({id:'nw',name:'New',goal:'',inj:'',bw:[],sessions:[]});sv()}");r,q=C.held.pop();d.h.answer(r,q);d.wait(2500)
        chk('damaged local data: cloud clients and templates stay, the new client is added',C.ids('A')==['c1','nw'] and len(C.get('A','tpl','tpl')['list'])==1 and sid(C,'A','c1')==['r1','s1'],(C.ids('A'),C.get('A','tpl','tpl')))
        chk('damaged local data is kept for download',d.ls('corrupt')=='{"clients":[{')
        # conflicts
        e=Dev(C);C.offline=True;d.ev("()=>{db.clients.find(c=>c.id=='c1').goal='here';db.clients.find(c=>c.id=='c1').bw.push({d:'2026-01-02',w:'2'});sv()}");d.wait(1000);C.offline=False
        e.ev("()=>{db.clients.find(c=>c.id=='c1').goal='there';db.clients.find(c=>c.id=='c1').bw.push({d:'2026-01-01',w:'1'});sv()}");e.wait()
        d.ev("()=>{window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k=='tl_cf')throw new DOMException('full','QuotaExceededError');return window._si.call(this,k,v)}}");d.sync()
        chk('no room for the other device’s version: nothing is overwritten anywhere',C.get('A','c1')['goal']=='there' and d.ev("db.clients.find(c=>c.id=='c1').goal")=='here' and 'no room' in d.ev('SBERR'),d.ev('SBERR'))
        d.ev("()=>{Storage.prototype.setItem=window._si}");d.sync(2500);c=C.get('A','c1')
        chk('with room: this version wins, the other is in Sync conflicts, both weigh-ins stay',c['goal']=='here' and [x['w'] for x in c['bw']]==['1','2'] and [x['v']['goal'] for x in d.ev('cfList()')]==['there'],(c['bw'],d.ev('cfList()')))
        e.close()
        # stuck upload then another account
        C.put('B','client','b1',Cl('b1',[]));C.hold.add('PATCH');d.add('c1',S('x1',D(0)));d.wait(1100);held=C.held.pop()
        d.ev("()=>{sbOut()}");d.wait(300);d.ev("s=>{localStorage.setItem('tl_sb',s);initSync()}",json.dumps(sess('B')));d.wait(900)
        d.ev("acctGo('keep')");d.wait(1800);d.add('b1',S('y1',D(0)));d.wait(1000);r,q=held;d.h.answer(r,q);d.wait(2000)
        chk('upload of A still open while B signs in: B saves normally, no mixing',sid(C,'B','b1')==['y1'] and C.ids('B')==['b1'] and 'b1' not in C.ids('A'),(C.docs.get('B',{}).keys(),d.sids()))
        chk('recovery copies are kept per account',all('b1' not in [c['id'] for c in json.loads(x['d'])['clients']] for x in json.loads(d.ls('snaps_A') or '[]')) and all('c1' not in [c['id'] for c in json.loads(x['d'])['clients']] for x in json.loads(d.ls('snaps_B') or '[]')))
        chk('A waits on the device with its data and pending mark',(lambda s:s['d']=='1' and any(c['id']=='c1' for c in json.loads(s['db'])['clients']))(json.loads(d.ls('stash_A'))));d.close()
        # switching accounts while the device cannot store the new state
        C=Cloud();C.put('A','client','c1',Cl('c1',[S('s1',D(-5))]));C.put('B','client','b1',Cl('b1',[]));d=Dev(C);d.wait();before=d.ev('localStorage.getItem(K)')
        d.ev("()=>{sbOut()}");d.wait(300);d.ev("s=>{localStorage.setItem('tl_sb',s);initSync()}",json.dumps(sess('B')));d.wait(900)
        d.ev("()=>{window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==K)throw new DOMException('full','QuotaExceededError');return window._si.call(this,k,v)}}");d.ev("acctGo('keep')");d.wait(500)
        chk('account switch without room: the device stays with account A, complete and unmixed',json.loads(d.ls('owner'))['u']=='A' and d.ev('localStorage.getItem(K)')==before and d.ev("db.clients[0].id")=='c1' and 'Nothing was changed' in d.ev('document.body.innerText'),(d.ls('owner'),d.sids()))
        d.crash();d.open(2000);chk('...and nothing of A reaches B',C.ids('B')==['b1'] and C.ids('A')==['c1'],(C.ids('B'),C.ids('A')));d.close()
        # daily copy
        C=Cloud();d=Dev(C,db={'clients':[Cl('c1',[])],'tpl':[]});d.wait();d.ev("()=>{localStorage.removeItem(snapKey());SNA={k:'',t:0,x:0};sv()}")
        chk('saving makes the daily recovery copy when it is due',d.ev("snaps().filter(x=>x.k=='au').length")==1)
        d.ev("()=>{localStorage.removeItem(snapKey());SNA={k:'',t:0,x:0};window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(/snaps/.test(k))throw new DOMException('full','QuotaExceededError');return window._si.call(this,k,v)};sv();openSet()}");d.wait(500)
        chk('a failed daily copy is reported in Settings','Automatic backup failed' in d.ev("document.body.innerText"));d.close()
    if 'more' in PART:more()
    # ================= ChatGPT's final review of PR 34: findings 1 to 3, both apps =================
    def review(app,nm):
        t=lambda x:'%s app: %s'%(nm,x)
        FAIL="""([re,rm])=>{const p=Storage.prototype;window._si=window._si||p.setItem;window._ri=window._ri||p.removeItem;const x=re&&new RegExp(re),y=rm&&new RegExp(rm);
          p.setItem=function(k,v){if(x&&x.test(k))throw new DOMException('full','QuotaExceededError');return window._si.call(this,k,v)};p.removeItem=function(k){if(y&&y.test(k))throw new DOMException('blocked','SecurityError');return window._ri.call(this,k)}}"""
        full=lambda d,keys='',rm='':d.ev(FAIL,[keys,rm])
        pill=lambda d:d.ev("document.getElementById('sy').textContent.trim()")
        raw=lambda d:json.loads(d.ev('k=>localStorage.getItem(k)',d.K));rs=lambda d:sorted(x['id'] for x in raw(d)['clients'][0]['sessions'])
        def until(d,f,ms=6000):
            """tabs learn of each other's writes with a small delay: wait for the settled state, then report it"""
            for _ in range(ms//100):
                if f():return True
                d.wait(100)
            return f()
        note=lambda d,i:next((x.get('note') for x in raw(d)['clients'][0]['sessions'] if x['id']==i),None)
        def two(ss):
            C=Cloud();C.put('A','client','p',P('p',ss));d=Dev(C,app);d.wait();e=d.tab();e.wait();C.offline=True;return C,d,e
        # ---- finding 1
        C,d,e=two([S('s1',D(-5)),S('s2',D(-4)),S('s3',D(-3))])
        for i in range(1,4):e.add('p',S('e%d'%i,D(0)));d.add('p',S('d%d'%i,D(0)))
        want=['d1','d2','d3','e1','e2','e3','s1','s2','s3']
        chk(t('F1 two tabs save in turn, six times in a row: every workout is stored'),until(d,lambda:rs(d)==want),rs(d))
        e.ev("()=>{db.clients[0].sessions.find(x=>x.id=='s1').note='tab two';sv()}");d.ev("()=>{db.clients[0].sessions.find(x=>x.id=='s2').note='tab one';sv()}")
        until(d,lambda:note(d,'s1')=='tab two' and note(d,'s2')=='tab one');n={x['id']:x.get('note') for x in raw(d)['clients'][0]['sessions']};chk(t('F1 different workouts edited in two tabs: both edits are stored'),n['s1']=='tab two' and n['s2']=='tab one',n)
        e.ev("()=>{db.clients[0].sessions.find(x=>x.id=='e1').note='newer unsynced edit';sv()}");d.ev("()=>{db.clients[0].sessions.find(x=>x.id=='d1').note='z';sv()}")
        until(d,lambda:note(d,'e1')=='newer unsynced edit');n={x['id']:x.get('note') for x in raw(d)['clients'][0]['sessions']};chk(t('F1 a newer edit of a workout that was never synced is taken over, not replaced'),n['e1']=='newer unsynced edit' and not d.ev('cfList().length'),(n,d.ev('cfList()')))
        e.ev("()=>{const x=db.clients[0].sessions.find(x=>x.id=='s3');x.note='from two';sv()}");d.ev("()=>{const x=db.clients[0].sessions.find(x=>x.id=='s3');x.note='from one';sv()}")
        until(d,lambda:d.ev('cfList().length')==1);cf=d.ev('cfList()');n={x['id']:x.get('note') for x in raw(d)['clients'][0]['sessions']}
        chk(t('F1 same workout edited in both tabs: one is stored, the other is in Sync conflicts'),sorted([n['s3'],*(x['v'].get('note') for x in cf)])==['from one','from two'],(n['s3'],cf))
        e.ev("()=>{const c=db.clients[0];c.sessions=c.sessions.filter(x=>x.id!='s2');sv()}");d.add('p',S('d4',D(0)))
        chk(t('F1 a workout deleted in the other tab is not brought back'),until(d,lambda:'s2' not in rs(d) and 'd4' in rs(d)),rs(d))
        d.ev("()=>{window._keep=db.clients[0];window._ks=_keep.sessions}");e.add('p',S('e4',D(0)));d.add('p',S('d5',D(0)))
        chk(t('F1 the open client stays the same object while the other tab is taken in'),until(d,lambda:d.ev("_keep===db.clients[0]&&_ks===db.clients[0].sessions&&_ks.some(x=>x.id=='e4')")))
        e.add('p',S('e5',D(0)));d.ev("x=>{db.clients[0].sessions.push(x);flushSv()}",S('typed',D(0)))
        chk(t('F1 leaving the older tab keeps its last change and the other tab’s'),until(d,lambda:{'typed','e5'}<=set(rs(d))),rs(d))
        d.crash();e.crash();C.offline=False;d.open(3000);want=sorted(set(want+['d4','d5','e4','e5','typed'])-{'s2'})
        chk(t('F1 after both tabs are gone everything reaches the cloud'),sid(C,'A','p')==want,sid(C,'A','p'));d.close()
        # the same, with the delay between tabs made visible: this tab saves without having seen the other one's save
        C,d,e=two([S('s1',D(-5)),S('s2',D(-4))])
        d.ev("()=>{window._tm=tabMerge;tabMerge=()=>{delScan();return{}};window._evs=[];window._rec=x=>_evs.push(x);window.addEventListener('storage',_rec)}")
        e.ev("x=>{const c=db.clients[0];c.sessions.find(x=>x.id=='s1').note='two';c.sessions=c.sessions.filter(x=>x.id!='s2');c.sessions.push(x);sv()}",S('e1',D(0)));d.wait(400);d.add('p',S('d1',D(0)));lost='e1' not in rs(d)
        e.crash();d.ev("()=>{tabMerge=window._tm;window.removeEventListener('storage',_rec)}")
        d.ev("()=>_evs.forEach(x=>window.dispatchEvent(new StorageEvent('storage',{key:x.key,newValue:x.newValue,oldValue:x.oldValue,storageArea:localStorage})))");d.wait(400)
        chk(t('F1 written over before it was visible: taken in again when it arrives, edit and deletion included'),lost and rs(d)==['d1','e1','s1'] and note(d,'s1')=='two',(lost,rs(d),note(d,'s1')));d.close()
        # ---- review of PR 36: the record about the stored state (tl_tab) cannot be written, the workout data can
        W="([i,w])=>{const x=db.clients[0].sessions.find(x=>x.id==i);x.ex[0].sl[0].w=w;x.ex[0].w=w;return sv()}"
        wt=lambda d,i:next(x['ex'][0]['sl'][0]['w'] for x in raw(d)['clients'][0]['sessions'] if x['id']==i)
        kept=lambda d,i,w:wt(d,i)==w or w in [x['v']['ex'][0]['sl'][0]['w'] for x in d.ev('cfList()') if x.get('s')==i]
        C,d,e=two([S('s1',D(-5),'100'),S('s2',D(-4),'200')]);e.add('p',S('e0',D(0)));until(d,lambda:'e0' in rs(d));d.add('p',S('d0',D(0)));until(e,lambda:'d0' in rs(e));e.ev('sv()');until(d,lambda:d.ev("localStorage.getItem(TWK)")==e.ev("localStorage.getItem(TWK)"));d.ev('sv()');until(e,lambda:d.ev("localStorage.getItem(TWK)")==e.ev("localStorage.getItem(TWK)"))
        n0=len(d.ev('k=>localStorage.getItem(k)',d.K));full(e,'_tab$');ok=e.ev(W,['s1','105']);until(d,lambda:wt(d,'s1')=='105');n1=len(d.ev('k=>localStorage.getItem(k)',d.K))
        chk(t('P36 record not stored, data stored: same length, and the old record is gone'),ok is True and n0==n1 and d.ls('tab') is None,(ok,n0,n1,d.ls('tab')))
        d.ev(W,['s2','205']);d.wait(300);chk(t('P36 ...the other tab does not write over the new weight unseen: both weights are kept'),wt(d,'s2')=='205' and kept(d,'s1','105'),(wt(d,'s1'),wt(d,'s2'),d.ev('cfList()')))
        d.crash();e.crash();C.offline=False;d.open(3000);g={x['id']:x['ex'][0]['sl'][0]['w'] for x in C.get('A','p')['sessions']}
        chk(t('P36 ...also after a restart and sync'),g['s2']=='205' and (g['s1']=='105' or kept(d,'s1','105')) and len(g)==4,(g,d.ev('cfList()')));d.close()
        C,d,e=two([S('s1',D(-5),'100'),S('s2',D(-4),'200')]);d.ev('sv()');until(e,lambda:e.ls('tab') is not None);e.ev('sv()');until(d,lambda:d.ls('tab')==e.ls('tab'));d.ev('sv()');until(e,lambda:d.ls('tab')==e.ls('tab'))
        before=d.ev('k=>localStorage.getItem(k)',d.K);full(e,'_tab$','_tab$');ok=e.ev(W,['s1','105']);e.wait(300)
        chk(t('P36 old record can be neither replaced nor removed: the save is refused and said so'),ok is False and d.ev('k=>localStorage.getItem(k)',d.K)==before and pill(e)=='Not saved' and 'could not be saved' in e.ev('document.body.innerText'),(ok,pill(e)))
        d.ev(W,['s2','205']);until(e,lambda:wt(e,'s2')=='205');full(e);ok=e.ev('sv()');until(d,lambda:wt(d,'s1')=='105')
        chk(t('P36 ...and both weights are stored once it works again'),ok is True and wt(d,'s1')=='105' and wt(d,'s2')=='205',(ok,wt(d,'s1'),wt(d,'s2')))
        chk(t('P36 a record is accepted only for its own content, not for other content of the same length'),d.ev("(()=>{const r=localStorage.getItem(K),x=r.replace('105','106');return !!tabMeta(r)&&x.length===r.length&&x!==r&&tabMeta(x)===null})()"));d.close()
        C,d,e=two([S('s1',D(-5),'100'),S('s2',D(-4),'200')]);d.ev('sv()');until(e,lambda:e.ls('tab') is not None);e.ev('sv()');until(d,lambda:d.ls('tab')==e.ls('tab'));full(e,'_tab$')
        d.ev("()=>{window._tm=tabMerge;tabMerge=()=>{delScan();return{}};window._evs=[];window._rec=x=>_evs.push(x);window.addEventListener('storage',_rec)}")
        e.ev(W,['s1','105']);d.wait(400);d.ev(W,['s2','205']);lost=wt(d,'s1')=='100';e.crash();d.ev("()=>{tabMerge=window._tm;window.removeEventListener('storage',_rec)}")
        d.ev("()=>_evs.forEach(x=>window.dispatchEvent(new StorageEvent('storage',{key:x.key,newValue:x.newValue,oldValue:x.oldValue,storageArea:localStorage})))");d.wait(400)
        chk(t('P36 written over before it was visible, without a record: taken in when it arrives'),lost and wt(d,'s2')=='205' and kept(d,'s1','105'),(lost,wt(d,'s1'),d.ev('cfList()')));d.close()
        # ---- finding 2
        C,d,e=two([S('s1',D(-5))]);full(d,'_cf$');e.ev("()=>{db.clients[0].sessions[0].note='from two';sv()}");until(d,lambda:note(d,'s1')=='from two');before=d.ev('k=>localStorage.getItem(k)',d.K)
        ok=d.ev("()=>{db.clients[0].sessions[0].note='from one';return sv()}");d.wait(300)
        chk(t('F2 no room to keep the other version: the save is refused and the stored one is untouched'),ok is False and d.ev('k=>localStorage.getItem(k)',d.K)==before)
        chk(t('F2 ...and the person is told, with this change still open here'),'no room to keep both' in d.ev("document.body.innerText") and pill(d)=='Not saved' and d.ev("db.clients[0].sessions[0].note")=='from one',pill(d))
        C.offline=False;d.sync();chk(t('F2 ...the sync does not overwrite it either'),d.ev('k=>localStorage.getItem(k)',d.K)==before and pill(d)!='Synced',(pill(d),d.ev('window.SBERR')));C.offline=True
        full(d);ok=d.ev("sv()");chk(t('F2 with room again both versions are kept'),ok is True and raw(d)['clients'][0]['sessions'][0]['note']=='from one' and [x['v']['note'] for x in d.ev('cfList()')]==['from two'],d.ev('cfList()'))
        e.add('p',S('e1',D(0)));until(d,lambda:'e1' in rs(d));full(d,'^'+d.K+'$');before=d.ev('k=>localStorage.getItem(k)',d.K);d.add('p',S('d1',D(0)))
        chk(t('F2 no room for the combined data: the other tab’s workout stays stored, this one stays open'),d.ev('k=>localStorage.getItem(k)',d.K)==before and d.ev("db.clients[0].sessions.some(x=>x.id=='d1')"))
        full(d);d.ev("sv()");chk(t('F2 ...and both are stored when there is room, without a false deletion'),rs(d)==['d1','e1','s1'] and d.ls('del') is None,(rs(d),d.ls('del')))
        full(d,'_snaps');before=d.ev('k=>localStorage.getItem(k)',d.K);r=d.ev("()=>applyDb({clients:[{id:'p',name:'X',own:true,goal:'',inj:'',bw:[],sessions:[]}],tpl:[]},null,'Backup restored')")
        chk(t('F2 restoring over unsynced workouts needs a stored recovery copy, otherwise nothing changes'),r is False and d.ev('k=>localStorage.getItem(k)',d.K)==before and len(d.ev("db.clients[0].sessions"))==3)
        full(d);e.add('p',S('e2',D(0)));until(d,lambda:'e2' in rs(d));r=d.ev("()=>{const u=acctStash('ZZ');return u&&JSON.parse(JSON.parse(localStorage.getItem(STK+'ZZ')).db).clients[0].sessions.map(x=>x.id).sort()}")
        chk(t('F2 parking an account includes what another tab stored'),r==['d1','e1','e2','s1'],r);d.close()
        # ---- finding 3
        C=Cloud();C.put('A','client','p',P('p',[S('s1',D(-5))]));d=Dev(C,app);d.wait();chk(t('F3 normal: Synced'),pill(d)=='Synced' and not d.ev('syncPending()'),pill(d))
        for what,keys,rm in (('the workout cannot be stored here','^'+d.K+'$',''),('the fingerprints cannot be stored','_bh$',''),('the pending mark cannot be cleared','','_dirty$')):
            i=len(sid(C,'A','p'));full(d,keys,rm);d.add('p',S('f%d'%i,D(0)));seen=[]
            for _ in range(12):d.wait(150);seen.append(pill(d))
            chk(t('F3 %s: uploaded, but never shown as Synced'%what),len(sid(C,'A','p'))==i+1 and 'Synced' not in seen and seen[-1] in('Not saved','Not synced'),seen)
            chk(t('F3 ...Settings says waiting too'),d.ev('syncPending()') and 'waiting to sync' in d.ev('sbSub()'),d.ev('sbSub()'))
            full(d);d.ev('push()');d.wait(1200);chk(t('F3 ...and Synced once it is stored'),pill(d)=='Synced' and d.ls('dirty') is None,(pill(d),d.ls('dirty')))
        d.crash();d.ctx.add_init_script("Storage.prototype.setItem=(f=>function(k,v){if(/_bh$/.test(k))throw new DOMException('full','QuotaExceededError');return f.call(this,k,v)})(Storage.prototype.setItem)");d.open(2500)
        chk(t('F3 a load that cannot be recorded is not shown as Synced'),pill(d)!='Synced' and d.ev('syncPending()'),pill(d));d.close()
    if 'review' in PART:
        for app,nm in [x for x in (('c','coach'),('p','client')) if not os.environ.get('DS_APP') or os.environ['DS_APP']==x[0]]:review(app,nm)
    chk('no page errors',not errs,errs[:4]);b.close()
print('%d passed, %d failed'%(sum(res),len(res)-sum(res)));print('ALL PASS' if all(res) else 'FAILURES')
raise SystemExit(0 if all(res) else 1)
