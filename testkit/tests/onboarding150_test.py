"""1.5.0 first steps: who counts as a new user, starting defaults (rest timer and effort question off), the question after the first logged set, and the guided
tour, in both apps. Chromium, invented data, a pretend cloud with several accounts. Not covered: a real iPhone, a screen reader, a real account."""
import netguard
netguard.ESTABLISHED=False  # these tests are about new users; see netguard.py
from p20_common import *
from urllib.parse import urlparse,parse_qs
import subprocess
APP=os.environ.get('TL_APP')
if not APP:  # the two apps are tested side by side, each in its own process
    R_=[subprocess.Popen([sys.executable,__file__],env={**os.environ,'TL_APP':w},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for w in('coach','client')];n=bad=0
    for r in R_:
        out=r.communicate()[0];print('\n'.join(l for l in out.splitlines() if l not in('ALL PASS','SOME FAILED') and ' checks, ' not in l));n+=out.count('\nPASS ')+out.startswith('PASS ');k=out.count('\nFAIL ')+out.startswith('FAIL ');n+=k;bad+=k or r.returncode!=0
    print('%d checks, %d failed'%(n,bad));print('SOME FAILED' if bad else 'ALL PASS');sys.exit(1 if bad else 0)
chk=Checks();srv,B=serve();SB='https://clcgjcjitukirxtwhpay.supabase.co/**'
class Cloud:
    """tl_docs of several accounts; delay in ms, down = no connection"""
    def __init__(s):s.st={};s.n=0;s.down=False;s.hold=False;s.gets=0
    def docs(s,u):return s.st.setdefault(u,{})
    def pref(s,u):r=s.docs(u).get(('prefs','prefs'));return json.loads(r[0]['s']) if r else None
    def put(s,u,kind,id,d):s.n+=1;s.docs(u)[(kind,id)]=({'v':1,'s':json.dumps(d)},'t%d'%s.n)
    def __call__(s,route,req):
        u=urlparse(req.url);q=parse_qs(u.query);J=lambda c,o:route.fulfill(status=c,headers={**CORS,'content-type':'application/json'},body=json.dumps(o))
        if req.method=='OPTIONS':return route.fulfill(status=204,headers=CORS)
        if s.down:return route.abort()
        if not u.path.endswith('/tl_docs'):return J(200,[])
        a=req.headers.get('authorization','').split('.')[1];uid=json.loads(base64.urlsafe_b64decode(a+'='*(-len(a)%4)))['sub'];D=s.docs(uid);rep=lambda r:J(200,r)
        if req.method=='GET':
            s.gets+=1
            if s.hold:return  # never answered
            return J(200,[{'kind':k[0],'id':k[1],'data':v[0],'updated_at':v[1]} for k,v in D.items()])
        if req.method=='POST':
            b=json.loads(req.post_data);k=(b['kind'],b['id'])
            if k in D:return J(201,[])
            s.n+=1;D[k]=(b['data'],b['updated_at']);return J(201,[{'updated_at':b['updated_at']}])
        k=(q['kind'][0][3:],q['id'][0][3:]);ex=(q.get('updated_at') or ['eq.'])[0][3:]
        if k not in D or (ex and ex!=D[k][1]):return rep([])
        if req.method=='DELETE':D.pop(k);return rep([{'updated_at':'x'}])
        b=json.loads(req.post_data);D[k]=(b['data'],b['updated_at']);return rep([{'updated_at':b['updated_at']}])
def tok(u):return 'h.'+b64({'sub':u,'email':u+'@x.com','exp':int(time.time())+3600})+'.s'
OLDC={'id':'c1','name':'Ann Test','own':True,'bw':[],'ap':[],'sessions':[{'id':'o1','date':'2026-11-02','name':'Old','fin':1,'ex':[{'n':'Squat','s':'1','r':'5','w':'200','rpe':'2','rest':'150','sl':[{'r':'5','w':'200','d':True,'rir':'2'}]}]}]}
OLDP={'s':'name','v':'list','rest':{'Squat':{'w':150,'u':45}},'fav':['Squat']}
# a workout of today with two plain exercises, and a planned one for next week
WORK="""()=>{const c=window.PMODE?ensureOwn():(db.clients.find(x=>!x.own)||(db.clients.push({id:'k1',name:'Kim Test',sessions:[],bw:[],ap:[]}),db.clients.at(-1))),X=n=>({n,s:'3',r:'5',w:'100',rpe:'',note:''}),d=new Date();d.setDate(d.getDate()+7);
 c.sessions=c.sessions.filter(s=>!['now','plan'].includes(s.id));c.sessions.push({id:'now',date:td(),name:'Push',ex:[X('Bench Press'),X('Squat')]},{id:'plan',date:ymd(d),name:'Plan',ex:[X('Bench Press')]});sv();while(SH.length)SH.pop().remove();document.body.classList.remove('lk','shw');view={t:'client',id:c.id,tab:window.PMODE?'train':'workout'};R();return c.id}"""
OFF="[pref.rtNo,pref.rpeOff,rtIsOff()]"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    def dev(who,cloud=None,uid='',local=None,w=390,h=844,wait=1500):
        """a device: who = coach or client; uid = signed in as; local = (db, pref) already stored on it"""
        ctx=b.new_context(viewport={'width':w,'height':h});errs=[];cloud=cloud or Cloud();ctx.route(SB,cloud);P=who=='client';k='tlc_' if P else 'tl_'
        put={}
        if uid:put[k+'sb']=json.dumps({'at':tok(uid),'rt':'r','exp':int(time.time()*1000)+3600000,'uid':uid,'email':uid+'@x.com'})
        if P:put['tlc_link']=json.dumps({'id':'L'+uid,'coach':False,'name':'Sam'})
        if local:put['tlcapp1' if P else 'trainerlog1']=json.dumps(local[0]);put['tlcp' if P else 'tlp']=json.dumps(local[1])
        if local and uid:put[k+'owner']=json.dumps({'u':uid,'e':uid+'@x.com'})
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(B+'testkit/tests/fixtures/search150_cases.json')
        pg.evaluate('o=>{for(const k in o)localStorage.setItem(k,o[k])}',put);pg.goto(B+('client/app.html' if P else 'index.html'));pg.wait_for_timeout(wait);pg.errs=errs;return pg
    sign=lambda pg,u:(pg.evaluate("([a,u])=>{while(SH.length)SH.pop().remove();document.querySelectorAll('.dlgb').forEach(x=>x.remove());localStorage.setItem('tl_sb',JSON.stringify({at:a,rt:'r',exp:Date.now()+36e5,uid:u,email:u+'@x.com'}));sbIn()}",[tok(u),u]),pg.wait_for_timeout(1500))
    tour=lambda pg:pg.evaluate("!!OB");pop=lambda pg:pg.evaluate("!!document.querySelector('.obq')")
    def skip(pg):
        if tour(pg):pg.click('.obk button');pg.wait_for_timeout(150)
    LOG=lambda pg,i=0:(pg.evaluate("document.querySelectorAll('.toast').forEach(e=>e.remove())"),pg.locator('.axk[aria-pressed=false]').nth(i).click(),pg.wait_for_timeout(650))
    for who in[APP]:
        K=who+' ';P=who=='client';T,S_=('obTP','obSP') if P else ('obTC','obSC');uid='new1' if P else '';cl=Cloud()
        # ---------- a new user
        A=dev(who,cl,uid);ev=A.evaluate
        chk(K+'A1 a new user starts with the rest timer and the effort question off, and is offered the tour',ev(OFF)==[1,1,True] and ev('pref.obK')==1 and tour(A),ev('pref'))
        d0=ev("JSON.stringify([db,view.t,view.id||0,curTab()])");sz=ev("OB.S.length");heads=[];bad=[]
        for i in range(sz):
            z=ev("""()=>{const r=g('obc').getBoundingClientRect(),h=g('obh'),q=h.getBoundingClientRect(),up=g('obc').classList.contains('up'),on=h.style.display=='block',a=document.activeElement,B=[...g('obc').querySelectorAll('button')].map(b=>b.getBoundingClientRect());
              return{t:g('obt').innerText,x:g('obx').innerText.length,el:!OB.S[OB.i][2].el||on,over:on&&(up?q.top<r.bottom:q.bottom>r.top+2),inside:r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth&&(!on||(q.top>=0&&q.bottom<=innerHeight+1&&q.left>=0&&q.right<=innerWidth)),small:B.some(b=>b.height<44||b.bottom>innerHeight),f:a.id,wide:document.documentElement.scrollWidth>innerWidth}}""")
            heads.append(z['t'])
            if not z['el'] or z['over'] or not z['inside'] or z['small'] or z['f']!='obt' or z['wide'] or z['x']<30:bad.append(z)
            if i==2:A.click('.obb button:not(.p)');bad+=[] if ev("g('obt').innerText")==heads[1] else ['Back'];A.click('#obn')
            if i<sz-1:A.click('#obn');A.wait_for_timeout(60)
        want=['Welcome','Today','Getting around','Create a workout','Programs','Smart exercise search','Add several','Log each set','Supersets','Progress','Personal records','Recovery Heat Map','Settings','You are ready']+([] if P else ['Your clients','Import a program'])
        chk(K+'A2 the tour covers every feature of this app; each step highlights something visible beside its card',bad==[] and all(any(h.startswith(w) for h in heads) for w in want) and sz==len(want) and (not P or not any('client' in h.lower() or 'Import' in h for h in heads)),[bad[:3],heads])
        A.click('#obn');A.wait_for_timeout(150);chk(K+'A3 finishing leaves the data and the screen exactly as they were; stored as completed',ev("JSON.stringify([db,view.t,view.id||0,curTab()])")==d0 and not tour(A) and ev('pref.'+T)=='d' and not ev("[...document.body.children].some(x=>x.inert)"),ev('pref'))
        A.wait_for_timeout(900);A.reload();A.wait_for_timeout(1900);chk(K+'A4 after a restart the tour does not come back; the defaults are still off',not tour(A) and ev('pref.'+T)=='d' and ev(OFF)==[1,1,True])
        # ---------- resume and restart in Settings
        ev("openSet()");A.wait_for_timeout(350);A.click('#obset button');A.wait_for_timeout(200);chk(K+'R1 Settings starts the tour again',tour(A) and ev('OB.i')==0 and ev('SH.length')==0)
        ev("delete pref.%s;obTo(4)"%T);A.keyboard.press('Escape');A.wait_for_timeout(200);chk(K+'R2 Escape skips and keeps the step',not tour(A) and ev('pref.'+T)=='s4',ev('pref'))
        A.wait_for_timeout(900);A.reload();A.wait_for_timeout(1900);n=tour(A);ev("openSet()");A.wait_for_timeout(350);t=ev("g('obset').innerText");A.click('#obset button:has-text("Resume tour")');A.wait_for_timeout(200)
        chk(K+'R3 skipped: not offered again after a restart; Settings resumes at the same step or starts over',not n and 'step 5 of %d'%sz in t and 'Start over' in t and ev('OB.i')==4,t);skip(A)
        chk(K+'R4 the background cannot be used during the tour and can afterwards',ev("(()=>{obStart(1);const a=[g('app'),g('dock')].every(x=>x.closest('[inert]'))&&g('obc').getAttribute('role')=='dialog'&&!!g(g('obc').getAttribute('aria-labelledby'))&&!!g(g('obc').getAttribute('aria-describedby'));obEnd('s');return a&&!g('app').closest('[inert]')})()"))
        A.wait_for_timeout(200);ev("obStart(1)");A.wait_for_timeout(200);A.go_back();A.wait_for_timeout(300);chk(K+'R5 the Back button of the phone closes the tour, not the app',not tour(A) and ev("typeof obStart")=='function' and ev('pref.'+T)=='s1',ev('pref'))
        # ---------- running workouts come first
        ev(WORK);A.wait_for_timeout(200);ev("openSet()");A.wait_for_timeout(300);A.click('#obset button');A.wait_for_timeout(200);z=[tour(A),A.locator('.toast').inner_text()]
        ev("while(SH.length)shClose()");ev("delete pref.%s"%T);ev("go('hub')");A.wait_for_timeout(900);z.append(tour(A));chk(K+'W1 no tour while a workout is in progress, neither by itself nor from Settings',z[0]==False and 'in progress' in z[1] and z[2]==False,z)
        z=ev("(()=>{const s=db.clients.flatMap(c=>c.sessions).find(s=>s.id=='now');s.fin=1;obStart(2);delete s.fin;return!!OB})()");A.wait_for_timeout(500);chk(K+'W2 a workout that starts meanwhile (sync) closes the tour and keeps the step',z and not tour(A) and ev('pref.'+T)=='n2',ev('pref'));ev("pref.%s='d'"%T)
        # ---------- not a logged set
        ev(WORK);ev("()=>{exS('now',0);shClose();sessS&&0}");A.wait_for_timeout(300);z=[pop(A)];ev("()=>{exS('plan',0);tgd('plan',0,0)}");A.wait_for_timeout(300);z+=[pop(A)];ev("()=>{tgd('plan',0,0);while(SH.length)shClose()}")
        ev("d=>{mergeInto(db,{clients:[{...d,id:'imp',own:false,name:'Imported'}],tpl:[]},pref);sv();R()}",OLDC);A.wait_for_timeout(300);z+=[pop(A),ev('pref.'+S_+'||0')];ev("()=>{db.clients=db.clients.filter(c=>c.id!='imp');sv()}")
        chk(K+'F1 opening a workout, a planned workout and imported history never ask',z==[False,False,False,0],z)
        # ---------- storage failure: a set that was not stored is not a logged set
        ev(WORK);A.wait_for_timeout(200);ev("()=>{const o=window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(k){if(/trainerlog1|tlcapp1/.test(k))throw new Error('full');return o.apply(this,arguments)}}");LOG(A);z=[pop(A),ev('pref.'+S_+'||0')]
        ev("()=>{document.querySelectorAll('.dlgb').forEach(x=>x.remove());Storage.prototype.setItem=window._si;sv()}");LOG(A);z+=[pop(A),ev('pref.'+S_)];chk(K+'E1 storage full: not asked for a set that could not be saved, asked with the next one that is',z==[False,0,True,1],z)
        z=ev("""()=>{const q=[...document.querySelectorAll('.obq [role=switch]')];return[document.querySelector('.sh .hd2 b').innerText,q.map(x=>x.getAttribute('aria-checked')),q.length,document.querySelector('.obq').innerText,!!RT,!!RP,!!(g('rb')&&g('rb').classList.contains('on')),q.concat(g('obq-go')).every(x=>x.getBoundingClientRect().height>=44)]}""")
        chk(K+'F2 the question: both switches off, wording, Settings hint, no timer or rating over it',z[0]=='First set logged!' and z[1]==['false','false'] and 'Would you like to enable these optional workout features?' in z[3] and 'Settings' in z[3] and z[4:]==[False,False,False,True],z)
        A.wait_for_timeout(700);A.reload();A.wait_for_timeout(1900);z=[pop(A),ev(OFF)];ev("()=>{const c=db.clients.find(c=>c.sessions.some(s=>s.id=='now'));go('client',c.id);axResume(c.id)}");A.wait_for_timeout(300);LOG(A);z+=[pop(A)];chk(K+'F3 reloading with the question open: not repeated, both stay off',z==[False,[1,1,True],False],z);chk(K+'Z1 no page errors',not A.errs,A.errs)
        # ---------- the four answers, on the page and in the full logger
        for rt_,rir in[(0,0),(1,0),(0,1),(1,1)]:
            c2=Cloud();D=dev(who,c2,'u%d%d'%(rt_,rir) if P else '');skip(D);dv=D.evaluate;dv(WORK);D.wait_for_timeout(200);full=rt_!=rir
            if full:dv("exS('now',0)");D.wait_for_timeout(350);dv("logNext('now',0)");D.wait_for_timeout(500)
            else:LOG(D)
            a=pop(D);old=dv("JSON.stringify(S_('now').ex[0].sl[0])")
            if rt_:D.click('#obq-rt')
            if rir:D.focus('#obq-rir');D.keyboard.press('Space')
            sw=dv("[...document.querySelectorAll('.obq [role=switch]')].map(x=>x.getAttribute('aria-checked')=='true')");D.click('#obq-go');D.wait_for_timeout(350)
            z=[a,sw,dv('[!!RT,!!RP]'),dv('[!rtIsOff(),!pref.rpeOff]'),dv("JSON.stringify(S_('now').ex[0].sl[0])")==old]
            if full:dv("logNext('now',0)");D.wait_for_timeout(400)
            else:LOG(D)
            z+=[pop(D),dv('[!!RT,!!RP]')];D.wait_for_timeout(900);D.reload();D.wait_for_timeout(1800);z+=[dv('[!rtIsOff(),!pref.rpeOff]'),pop(D),tour(D)];w=[bool(rt_),bool(rir)]
            chk(K+'C%d%d timer %s, effort %s: nothing starts for the first set, applies from the next, kept after a restart, no second question'%(rt_,rir,'on' if rt_ else 'off','on' if rir else 'off'),z==[True,w,[False,False],w,True,False,w,w,False,False] and not D.errs,[z,D.errs]);D.context.close()
        # ---------- other ways to log, closing without an answer
        D=dev(who,Cloud(),'v1' if P else '');skip(D);dv=D.evaluate;dv(WORK);dv("()=>{const s=S_('now');s.ex[0].gp=s.ex[1].gp='g';sv();R()}");dv("exS('now',0)");D.wait_for_timeout(350);dv("logNext('now',0)");D.wait_for_timeout(750);z=[pop(D)];D.locator('.bd').last.locator('.x').click();D.wait_for_timeout(500)
        z+=[pop(D),dv(OFF),dv('XS.j'),dv("SH.length"),dv("SH.at(-1).querySelector('.fxt').innerText")];chk(K+'F4 superset in the full logger: asked at once, X means neither, the logger goes on with the next exercise',z==[True,False,[1,1,True],1,1,'Squat'],z);D.context.close()
        D=dev(who,Cloud(),'v2' if P else '');skip(D);dv=D.evaluate;dv(WORK);dv("()=>{rtSet(0);exS('now',0);logAll('now',0)}");D.wait_for_timeout(500);z=[pop(D),dv('pref.'+S_)];chk(K+'F5 someone who already switched one of them on in Settings is not asked, and keeps it',z==[False,1] and dv('rtIsOff()')==False,z);D.context.close()
        # ---------- review finding 2: only a set that goes from open to done, and was saved
        D=dev(who,Cloud(),'v3' if P else '');skip(D);dv=D.evaluate;dv(WORK);dv("()=>{const s=S_('now');s.ex.forEach(e=>{exInit(e);e.sl.forEach(x=>x.d=true)});sv();R();logAll('now',0)}");D.wait_for_timeout(300);z=[pop(D),dv('pref.%s||0'%S_)]
        dv("logNext('now',0)");D.wait_for_timeout(300);z+=[pop(D)];dv("()=>{while(SH.length)shClose();tgd('now',0,0)}");D.wait_for_timeout(300);z+=[pop(D),dv('pref.%s||0'%S_)]
        dv("()=>{window._t=svTry;svTry=()=>false;logAll('now',0);svTry=window._t;document.querySelectorAll('.dlgb').forEach(x=>x.remove())}");D.wait_for_timeout(300);z+=[pop(D)];dv("logAll('now',0)");D.wait_for_timeout(300);z+=[pop(D),dv('pref.%s||0'%S_)]
        chk(K+'L1 "log all" on finished sets, undoing a set, and "log all" that could not be saved never ask',z==[False,0,False,False,0,False,False,0],z)
        dv("()=>{tgd('now',0,2);logAll('now',0)}");D.wait_for_timeout(500);z=[pop(D),dv('pref.%s'%S_),dv("S_('now').ex[0].sl.every(x=>x.d)")];chk(K+'L2 "log all" that completes at least one open set asks, once',z==[True,1,True] and not D.errs,[z,D.errs]);D.context.close()
        # ---------- established users
        for nm,cloud,u,loc in[('history on this device',None,'',({'clients':[OLDC],'tpl':[]},OLDP)),('no history, but settings were changed',None,'',({'clients':[],'tpl':[]},{**OLDP,'swipeOff':1})),('signed in on a new device',1,'old1',None),('signed in, device already used',1,'old1',({'clients':[OLDC],'tpl':[]},OLDP))]:
            if P and not u:u='old2'
            c3=Cloud()
            if cloud:c3.put(u,'client','c1',OLDC);c3.put(u,'prefs','prefs',OLDP)
            D=dev(who,c3,u,loc,wait=2300);dv=D.evaluate;z=[tour(D),dv("Object.keys(pref).filter(k=>/^ob|rtNo|rpeOff/.test(k))"),dv("[rtIsOff(),pref.rest,pref.fav]"),dv("(db.clients.find(c=>c.id=='c1')||{sessions:[]}).sessions.map(s=>[s.ex[0].rpe,s.ex[0].rest,s.ex[0].sl[0].rir])")]
            dv(WORK);D.wait_for_timeout(200);LOG(D);z+=[pop(D),dv('[!!RT,!!RP]')]
            chk(K+'U1 established user, '+nm+': nothing changed, no tour, no question, timer and effort still on; ratings and rest times kept',z[:3]==[False,[],[False,OLDP['rest'],OLDP['fav']]] and z[3] in([],[['2','150','2']]) and (z[3]!=[] or 'no history' in nm) and z[4:]==[False,[True,True]] and not D.errs,[z,D.errs]);D.context.close()
        # ---------- nothing is decided before the cloud has answered
        c4=Cloud();c4.put('old3','client','c1',OLDC);c4.put('old3','prefs','prefs',OLDP);c4.down=True;D=dev(who,c4,'old3',wait=2000);dv=D.evaluate;z=[tour(D),dv("Object.keys(pref).some(k=>/^ob|rtNo|rpeOff/.test(k))")];c4.down=False;dv("initSync()");D.wait_for_timeout(1500);z+=[tour(D),dv("[rtIsOff(),!!pref.rpeOff,'obK' in pref]"),dv("db.clients.some(c=>c.sessions.length==1)")]
        chk(K+'N1 no connection at the first start: undecided; once the cloud answers, the established account keeps its settings',z==[False,False,False,[False,False,False],True],z);D.context.close()
        c4=Cloud();c4.hold=True;D=dev(who,c4,'new3',wait=2500);z=[tour(D),D.evaluate("'obK' in pref")];D.context.close();c4.hold=False;D=dev(who,c4,'new3',wait=2300);z+=[tour(D),D.evaluate(OFF)];chk(K+'N2 a slow cloud: no tour and no defaults until it answered; then a new account gets both',z==[False,False,True,[1,1,True]],z);D.context.close()
        # ---------- one new account, two devices
        c5=Cloud();D=dev(who,c5,'two',wait=2300);skip(D);D.evaluate(WORK);LOG(D);D.click('#obq-rt');D.click('#obq-go');D.wait_for_timeout(1600);E_=dev(who,c5,'two',wait=2300);e2=E_.evaluate;z=[tour(E_),e2('[rtIsOff(),!!pref.rpeOff]'),e2("[pref.%s,pref.%s]"%(T,S_)),c5.pref('two').get('rtNo')]
        chk(K+'M1 second device of the same account: no tour, no question, the answers are there',z==[False,[False,True],['s0',1],0],z)
        D.evaluate("rpeSet(0)");D.wait_for_timeout(1500);e2("sbNow(true)");E_.wait_for_timeout(1500);z=e2("[pref.rpeOff,rtIsOff()]");chk(K+'M2 switching on again reaches a device that still had it off',z==[0,False],z)
        D.context.close();E_.context.close()
        # ---------- review finding 1: "the question was shown" is not a choice. Two real devices of one new account, both opened before anything was answered
        SY=lambda x:(x.evaluate("sbNow(true)"),x.wait_for_timeout(1300));ST='[!rtIsOff(),!pref.rpeOff]'
        def pair(u):
            c=Cloud();r=[dev(who,c,u,wait=2300)];skip(r[0]);r[0].wait_for_timeout(1000);r.append(dev(who,c,u,wait=2300));skip(r[1]);r[1].wait_for_timeout(300);return[c]+r
        def shown(x):x.evaluate(WORK);LOG(x);a=pop(x);x.locator('.bd').last.locator('.x').click();x.wait_for_timeout(400);return a
        for order in['choice first','question first']:
            c,D,E_=pair('j'+order[0]);offl=lambda x,on:(x.context.set_offline(on),x.evaluate("on=>{if(on){ready=false;col=null;syncing=false;SYG++;clearTimeout(tid)}}",on))
            if order=='choice first':D.evaluate("rtSet(0);rpeSet(0)");D.wait_for_timeout(1500);offl(E_,True);a=shown(E_)
            else:offl(D,True);D.evaluate("rtSet(0);rpeSet(0)");a=shown(E_);E_.wait_for_timeout(1500)
            z=[a,E_.evaluate(ST)]
            for x in[E_,D]:offl(x,False)
            for x in([E_,D,E_] if order=='choice first' else[D,E_,D]):SY(x)
            q=c.pref('j'+order[0]);z+=[D.evaluate(ST),E_.evaluate(ST),[q.get('rtNo'),q.get('rpeOff')]];chk(K+'J1 '+order+': timer and effort switched on in Settings on one device survive a question that was only shown and closed on the other',z==[True,[False,False],[True,True],[True,True],[0,0]] and not D.errs+E_.errs,[z,D.errs,E_.errs]);D.context.close();E_.context.close()
        c,D,E_=pair('k1');D.evaluate("rtSet(0)");D.wait_for_timeout(1500);offl(E_,True);E_.evaluate(WORK);LOG(E_);E_.click('#obq-rir');E_.click('#obq-go');E_.wait_for_timeout(300);offl(E_,False);[SY(x) for x in[E_,D]];z=[D.evaluate(ST),E_.evaluate(ST)]
        chk(K+'J2 timer chosen on one device, effort in the question on the other (timer left alone there): both choices stand on both',z==[[True,True]]*2,z)
        D.evaluate("rtSet(1)");D.wait_for_timeout(1500);offl(E_,True);E_.evaluate("rtSet(0);rtSet(1);rtSet(0);rpeSet(1)");offl(E_,False);[SY(x) for x in[E_,D]];z=[D.evaluate(ST),E_.evaluate(ST)]
        offl(E_,True);E_.evaluate("rpeSet(0)");D.wait_for_timeout(30);D.evaluate("rpeSet(1);rtSet(1)");D.wait_for_timeout(1500);offl(E_,False);[SY(x) for x in[E_,D]];z+=[D.evaluate(ST),E_.evaluate(ST)];chk(K+'J3 both devices changed it: the later choice wins on both, whichever synced first, also when it is "off"',z==[[True,False]]*2+[[False,False]]*2,z);D.context.close();E_.context.close()
        z=ev("""(()=>{const o=pref,J=(l,s,m)=>{pref={...m};obJoin(l,s);return[pref.rtNo,pref.rpeOff,pref.rtAt||0]};const S='%s',r=[J({rtNo:1,rpeOff:1},{[S]:1,rtNo:1,rpeOff:1},{rtNo:1,rpeOff:1}),J({rtNo:0,rtAt:5,rpeOff:1},{[S]:1,rtNo:1,rpeOff:1},{rtNo:1,rpeOff:1}),J({[S]:1,rtNo:1,rpeOff:1},{rtNo:0,rtAt:5,rpeOff:1},{rtNo:1,rpeOff:1}),J({rtNo:1,rtAt:9},{rtNo:0,rtAt:5},{rtNo:0,rtAt:5}),J({rtNo:1},{},{rtNo:1})];pref=o;return r})()"""%S_);chk(K+'J4 rules: shown is never a choice, a choice beats a default from either side, the later choice wins, without choices nothing is touched',z==[[1,1,0],[0,1,5],[0,1,5],[1,None,9],[1,None,0]],z)
        # ---------- small screens and landscape
        for w,h in[(320,568),(667,375)]:
            D=dev(who,Cloud(),'s%d'%w if P else '',w=w,h=h,wait=2300);dv=D.evaluate;bad=[]
            for i in range(dv("OB?OB.S.length:0")):
                z=dv("(()=>{const r=g('obc').getBoundingClientRect(),h=g('obh').getBoundingClientRect(),on=g('obh').style.display=='block',m=document.querySelector('.obm');return[OB.i,r.top>=0&&r.bottom<=innerHeight&&r.right<=innerWidth,!OB.S[OB.i][2].el||(on&&h.height>=24&&h.bottom<=innerHeight+1),[...g('obc').querySelectorAll('button')].every(b=>b.getBoundingClientRect().bottom<=innerHeight&&b.getBoundingClientRect().height>=44),m.clientHeight>=44,document.documentElement.scrollWidth<=innerWidth]})()")
                if not all(z[1:]):bad.append(z)
                D.click('#obn');D.wait_for_timeout(40)
            dv(WORK);D.wait_for_timeout(200);dv("axT('now',0,0)");D.wait_for_timeout(600);z=dv("(()=>{const e=g('obq-go');if(!e)return 0;e.scrollIntoView();const r=e.getBoundingClientRect();return r.bottom<=innerHeight&&r.right<=innerWidth})()");chk(K+'V%d every step, its buttons and the question fit on %d x %d'%(w,w,h),bad==[] and z is True and not tour(D) and not D.errs,[bad,z,D.errs]);D.context.close()
        # ---------- backup of a new user merged into an established account
        z=ev("(()=>{const bp={s:'name'};mergeInto({clients:[],tpl:[]},{clients:[],tpl:[],pref:{obK:1,obTC:'d',obSC:1,rtNo:1,rpeOff:1,fav:['A']}},bp);const q={s:'name'};mergeInto({clients:[],tpl:[]},{clients:[],tpl:[],pref:{rtNo:1}},q);return[Object.keys(bp).sort(),q.rtNo]})()");chk(K+'B1 merging a backup does not bring in the first steps or starting defaults of another account; a chosen "off" still comes along',z==[['fav','s'],1],z)
        z=ev("(()=>{const J=x=>JSON.parse(JSON.stringify(x)),o=J(pref),d=()=>J(db),st=()=>[pref.%s||0,pref.%s||0,rtIsOff()];Object.assign(pref,{obK:1,rtNo:0,rpeOff:0,%s:'d',%s:1});applyDb(d(),{s:'name',v:'list',obK:1,rtNo:1,rpeOff:1,%s:'n0'},'x');const a=st();applyDb(d(),{s:'name',v:'list',fav:['B']},'x');const b=[...st(),Object.keys(pref).some(k=>/^ob/.test(k))];applyDb(d(),o,'x');return[a,b]})()"%(T,S_,T,S_,T))
        chk(K+'B2 replacing everything with an own older backup does not repeat tour or question; a backup of an established account brings its settings',z==[['d',1,True],[0,0,False,False]],z)
        z=ev("(()=>{const o=JSON.parse(JSON.stringify(pref));Object.assign(pref,{obK:1,rtNo:1,rpeOff:1,%s:'d'});delete pref.%s;localStorage.setItem('%s',JSON.stringify({...pref,%s:1}));view={...view,t:'client',id:db.clients.find(c=>c.sessions.some(x=>x.date<=td())).id};obSet1((C().sessions.find(x=>x.date<=td())||{}).id,true);const r=[!!OBQ,pref.%s];pref=o;prefSave();return r})()"%(T,S_,'tlcp' if P else 'tlp',S_,S_));chk(K+'F6 already asked in another tab: not asked again',z==[False,1],z)
        A.context.close()
    if APP=='coach':
        # ---------- coach app: a device without an account that signs in; switching accounts
        c6=Cloud();c6.put('est','client','c1',OLDC);c6.put('est','prefs','prefs',OLDP)
        D=dev('coach',c6);dv=D.evaluate;z=[tour(D),dv('pref.obL')];D.click('.oblk');D.wait_for_timeout(400);z+=[tour(D),dv("SH.length")];sign(D,'est');z+=[tour(D),dv("Object.keys(pref).filter(k=>/^ob|rtNo|rpeOff/.test(k))"),dv("[rtIsOff(),pref.rest]"),dv("db.clients.length")];D.wait_for_timeout(1200)
        chk('coach S1 new device, then signing in to an established account: what the device assumed is dropped, the account keeps its settings',z==[True,1,False,1,False,[],[False,OLDP['rest']],1] and not any(k in c6.pref('est') for k in['obK','rtNo','rpeOff']),[z,c6.pref('est')])
        dv("sbOut()");D.wait_for_timeout(300);sign(D,'fresh');dv("()=>{const b=[...document.querySelectorAll('.bd button')].find(b=>b.innerText.includes('Keep them separate'));b&&b.click()}");D.wait_for_timeout(2600);z=[dv(OFF),dv('[pref.obK,pref.obL]'),tour(D),dv('db.clients.length'),dv('pref.fav||0')];skip(D);D.wait_for_timeout(300)
        chk('coach S2 switching to a brand new account on the same device: its own defaults and tour',z==[[1,1,True],[1,None],True,0,0],z)
        dv("sbOut()");D.wait_for_timeout(300);sign(D,'est');D.wait_for_timeout(600);dv("()=>{const b=[...document.querySelectorAll('.bd button')].find(b=>b.innerText.includes('Keep them separate'));b&&b.click()}");D.wait_for_timeout(1800);z=[dv("Object.keys(pref).filter(k=>/^ob|rtNo|rpeOff/.test(k))"),dv("rtIsOff()"),tour(D),dv("db.clients.length"),dv('pref.fav')]
        chk('coach S3 and back: nothing of the new account sticks to the established one',z==[[],False,False,1,['Squat']],z);chk('coach Z2 no page errors',not D.errs,D.errs);D.context.close()
        D=dev('coach',c6);skip(D);dv=D.evaluate;dv(WORK);LOG(D);D.click('#obq-go');D.wait_for_timeout(300);dv("go('hub')");sign(D,'est');dv("acctGo('move')");D.wait_for_timeout(300);D.click('#mo');D.wait_for_timeout(2300);z=[dv("Object.keys(pref).filter(k=>/^ob|rtNo|rpeOff/.test(k))"),sorted(dv("db.clients.map(c=>c.id)")),dv('pref.rest')]
        chk('coach S4 workouts logged before signing in are added to the established account; its timer and effort settings win',z==[[],['c1','k1'],OLDP['rest']],z);D.context.close()
        # ---------- the example data never leaves memory
        D=dev('coach');dv=D.evaluate;z=dv("""()=>{let w=0;const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(/Example|"demo"/.test(v))w++;return o.apply(this,arguments)};const a=JSON.stringify([db,view]);for(let i=0;i<OB.S.length;i++)obTo(i);const r=obDraw(1,()=>{sv();prefSave();return db.clients[0].id});Storage.prototype.setItem=o;let t=0;try{obDraw(1,()=>{throw 1})}catch(e){t=1}obEnd('s');return[w,r,JSON.stringify([db,view])==a,t,OBDM,localStorage.getItem('trainerlog1')]}""")
        chk('coach X1 the examples are never stored, also after an error while drawing',z[0]==0 and z[1]=='demo' and z[2] and z[3]==1 and z[4]==0 and 'demo' not in (z[5] or ''),z);D.context.close()
    b.close()
srv.shutdown();sys.exit(chk.done())
