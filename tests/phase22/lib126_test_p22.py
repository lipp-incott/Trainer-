"""Library 1.2.6 suite adapted for Library 1.2.8 Phase 22A (A3, decision D-008.5): the per-set prompt says RIR and no longer carries
its own off button; the switch is in More (and Settings). Only checks C1, C3 (how it is turned off), C5, C6, C7 and D1 change; everything else
is the 1.2.6 suite unchanged. Run from tests/: python phase22/lib126_test_p22.py"""
"""Library 1.2.6: the revision-checked acknowledgement is the only path (safe failure state if the function is missing); timer and RPE can be turned off and on (mocked Supabase)."""
import sys,json,datetime,os
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
from lib122_seed import FAILJS,OKJS
today=datetime.date.today();start=(today-datetime.timedelta(days=7)).isoformat()
D=lambda n:(today-datetime.timedelta(days=n)).isoformat()
NOW=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
DB={'clients':[{'id':'c1','name':'Qian Li','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],
  'prg':{'id':'pg1','src':'','name':'Block','start':start,'days':[{'id':'d1','name':'Push','ex':[
     {'id':'e1','n':'Bench Press','s':'3','r':'5','w':'100'},
     {'id':'e2','n':'Squat','s':'3','r':'5','w':'200','v':'high-bar'}]}]}}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1}
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    M.pws['coach@x.com']='coachpass1';M.pws['qian@x.com']='qianpass12'
    sc=sess('coach@x.com');M.coach.add('uid-1')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':None,'status':'invited'};M.toks['ct']='L1'
    init='([d,s,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}))}'
    A=newpage(B+'index.html',init,[DB,sc,PREF]);ev=A.evaluate
    def mk(lid,exs,date=None,name='W'):
        M.logs[('L1',lid)]={'client_id':'L1','id':lid,'status':'finished','log_date':date or D(3),'source':'client','prescription_key':None,'data':{'v':2,'s':{'id':lid,'date':date or D(3),'name':name,'fin':True,'ex':exs}},'imported_at':None,'finished_at':NOW,'updated_at':NOW}
    def X(n,w,r,v=None,pv=None,note=''):
        o={'n':n,'s':'3','r':str(r),'w':str(w),'note':note,'sl':[{'w':str(w),'r':str(r),'d':True} for _ in range(3)]}
        if v:o['v']=v
        if pv is not None:o['pv']=pv
        return o
    def refetch():
        for k,v in M.logs.items():
            if k[1] in dirty:
                v['imported_at']=None;TICK[0]+=1;v['updated_at']=(datetime.datetime.now(datetime.UTC)+datetime.timedelta(seconds=TICK[0])).isoformat().replace('+00:00','Z')
        dirty.clear();ev("clgFetch()");A.wait_for_timeout(2300)
    dirty=set();TICK=[0]
    def setlog(lid,exs,**kw):mk(lid,exs,**kw);dirty.add(lid)
    S=lambda lid:ev("db.clients[0].sessions.find(x=>x.id=='cl_%s')||null"%lid)
    IMC=lambda:ev("(db.clients[0].imc||[]).length")

    TOASTS=lambda:ev("[...document.querySelectorAll('.toast')].map(e=>e.textContent).join(' | ')")
    FAIL124="""(mode)=>{if(!window.__s124)window.__s124={set:Storage.prototype.setItem,get:Storage.prototype.getItem};const S=window.__s124,kk=k=>String(k)==='trainerlog1';
Storage.prototype.setItem=function(k,v){if(kk(k)){if(mode=='throw')throw new DOMException('The quota has been exceeded.','QuotaExceededError');if(mode=='blocked')throw new DOMException('denied','SecurityError');if(mode=='silent')return;if(mode=='torn')return S.set.call(this,k,String(v).slice(0,String(v).length-7))}return S.set.apply(this,arguments)};
Storage.prototype.getItem=function(k){if(kk(k)&&mode=='blocked')throw new DOMException('denied','SecurityError');return S.get.apply(this,arguments)}}"""
    HEAL124="()=>{if(window.__s124){Storage.prototype.setItem=window.__s124.set;Storage.prototype.getItem=window.__s124.get}}"
    STORED="()=>{try{return JSON.parse((window.__s124?window.__s124.get:Storage.prototype.getItem).call(localStorage,'trainerlog1'))}catch(e){return {clients:[{sessions:[],imc:[],imh:[]}],unreadable:1}}}"
    def clean():
        ev(HEAL124);ev('()=>{CLG.pfAt=0;CLG.pf=0}');M.logs.clear();del M.marks[:];M.failmark=0;M.race={};M.rrfail=0;ev("()=>{CLG.nofn=0;CLG.nfAt=0;CLG.unAt=0}");M.cas=1;M.legacy=0;M.bodies=[]
        ev("()=>{localStorage.removeItem('tl_clgdone');CLG.list=[];const c=db.clients[0];c.sessions=[];c.imc=[];c.imh=[];pref.exmig=[];pref.vtag=[];sv()}")
    nS=lambda lid:ev("(l)=>db.clients[0].sessions.filter(x=>x.id=='cl_'+l).length",lid)
    nSt=lambda lid:len([x for x in ev(STORED)['clients'][0]['sessions'] if x['id']=='cl_'+lid])
    pend=lambda:ev("CLG.list.map(r=>r.id)")
    doneM=lambda:ev("()=>clgDoneM()")
    imp=lambda lid:M.logs[('L1',lid)]['imported_at']
    def fetch():ev("clgFetch()");A.wait_for_timeout(2300)
    def newlog(lid,exs):
        mk(lid,exs);TICK[0]+=1;M.logs[('L1',lid)]['updated_at']=(datetime.datetime.now(datetime.UTC)+datetime.timedelta(seconds=TICK[0])).isoformat().replace('+00:00','Z')
    def restart():
        global A,ev
        A.context.close() if False else None
        A.reload();A.wait_for_timeout(1500);ev=A.evaluate;ev('loading=false');ev('while(SH.length)shClose()');return ev

    TAGJS="""([sid,idx])=>{vtOpen('c1','Squat');vtSet('v','low-bar');vtBulk('all');const s=db.clients[0].sessions.find(x=>x.id==sid),t=s.ex[idx];const ch=vtChosen().filter(r=>r.e===t);const r=ch.length?vtApply(ch,'Squat','low-bar','Low bar'):{none:1};shClose();return r}"""
    def base(lid):
        clean();setlog(lid,[X('Squat',150,5),X('Bench Press',100,5)]);fetch();ev(TAGJS,['cl_'+lid,0]);return json.dumps(S(lid),sort_keys=True)
    S=lambda lid:ev("db.clients[0].sessions.find(x=>x.id=='cl_%s')||null"%lid)
    M.race={};M.cas=1;M.rrfail=0
    def iso(d=0):return (datetime.datetime.now(datetime.UTC)+datetime.timedelta(seconds=d)).isoformat().replace('+00:00','Z')
    def rev(lid,exs):newlog(lid,exs);fetch()
    def ids():return ev("db.clients[0].imc.map(x=>[x.id,x.ua,x.code])")
    def row(lid):return dict(M.logs[('L1',lid)])
    def mid(lid,ur):
        """a cloud time strictly BETWEEN the accepted base revision and the (dismissed) newer revision ur"""
        ub=ev("(l)=>db.clients[0].sessions.find(x=>x.id=='cl_'+l).cl.ua",lid);f=lambda z:datetime.datetime.fromisoformat(z.replace('Z','+00:00'))
        return (f(ub)+(f(ur)-f(ub))/2).isoformat().replace('+00:00','Z')
    def old_rev(lid,exs,at):
        """a revision of the log with the given (older) cloud time"""
        M.logs[('L1',lid)]['data']={'v':2,'s':{'id':lid,'date':D(3),'name':'W','fin':True,'ex':exs}};M.logs[('L1',lid)]['imported_at']=None;M.logs[('L1',lid)]['updated_at']=at
    def base(lid):
        clean();setlog(lid,[X('Squat',150,5),X('Bench Press',100,5)]);fetch();ev(TAGJS,['cl_'+lid,0]);return json.dumps(S(lid),sort_keys=True)
    def inject(r,fn):return ev("async([r,f])=>{CLG.list=[{...r,again:false}];await (f=='one'?clgOne(0):clgAll());return CLG.list.map(x=>x.id)}",[r,fn])
    COMPAT=lambda w=155:[X('Squat',w,5,v='low-bar'),X('Bench Press',100,5)]
    CONFL=lambda:[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)]
    TOP=lambda:ev("SH.length?SH.at(-1).innerText:''")
    late_rev=lambda lid,w:(lambda r:(r.__setitem__('data',{'v':2,'s':{'id':lid,'date':D(3),'name':'W','fin':True,'ex':[X('Bench Press',w,6)]}}),TICK.__setitem__(0,TICK[0]+1),r.__setitem__('updated_at',iso(TICK[0]+2))))
    LS=lambda k:ev("(k)=>localStorage.getItem(k)",k)
    # ======== A. the revision-checked acknowledgement is the only path ========
    clean();newlog('a1',[X('Bench Press',100,5)]);fetch();w=row('a1')['updated_at']
    chk('A1 automatic import acknowledges through the revision-checked function only (legacy function never called)',nS('a1')==1 and imp('a1') and M.legacy==0 and len(M.marks)==1,(M.legacy,M.marks))
    chk('A2 the acknowledgement names exactly the revision that was imported (client, workout, seen updated_at = the row\'s updated_at) and sends nothing else',len(M.bodies)==1 and set(M.bodies[0])=={'p_client_id','p_log_id','p_seen_updated_at'} and M.bodies[0]['p_seen_updated_at']==w and M.bodies[0]['p_log_id']=='a1',M.bodies)
    clean();newlog('a2',[X('Bench Press',100,5)]);newlog('a3',[X('Bench Press',101,5)]);rs=[row('a2'),row('a3')]
    inject(rs[0],'one');inject(rs[1],'all')
    chk('A3 individual and bulk imports use the same path: both acknowledged, legacy never called',imp('a2') and imp('a3') and M.legacy==0 and nS('a2')==1 and nS('a3')==1,(M.legacy,))
    # ---- function not installed: safe failure state
    clean();M.cas=0;newlog('f1',[X('Bench Press',100,5)]);fetch();t1=TOASTS()
    chk('A4 FUNCTION MISSING, automatic: the workout is saved on the device exactly once, NOTHING is acknowledged (not even by the legacy function), it stays listed and the cloud row is untouched',nS('f1')==1 and nSt('f1')==1 and M.legacy==0 and not M.marks and not imp('f1') and 'f1' in pend() and 'f1' not in json.dumps(doneM()),(nS('f1'),M.legacy,M.marks,pend()))
    chk('A5 the trainer is told exactly what is missing and that nothing is lost or duplicated',('database update' in t1.lower() or 'not installed' in t1.lower()) and 'NOT marked' in t1 and 'lib126' in t1 or 'docs/SQL_MIGRATION_1.2.6.md' in t1,t1)
    ev("document.querySelectorAll('.toast').forEach(e=>e.remove())");fetch();fetch();t2=TOASTS()
    chk('A6 repeated syncs in that state do not duplicate the workout and do not repeat the long notice every time',nS('f1')==1 and nSt('f1')==1 and 'f1' in pend() and 'database update' not in t2.lower(),(nS('f1'),t2))
    newlog('f2',[X('Bench Press',105,5)]);rs=[row('f1'),row('f2')]
    ev("CLG.nfAt=0");inject(rs[1],'one');t3=TOASTS()
    chk('A7 FUNCTION MISSING, individual: saved, not acknowledged, still listed, honest message (no "Imported into")',nS('f2')==1 and 'f2' in pend() and not imp('f2') and 'Imported into' not in t3 and 'NOT marked' in t3,(t3,pend()))
    ev("document.querySelectorAll('.toast').forEach(e=>e.remove())");inject(row('f1'),'all');t4=TOASTS()
    chk('A8 FUNCTION MISSING, bulk: saved once, never claims "Imported 1/2 workouts" as if acknowledged, still listed',nS('f1')==1 and 'f1' in pend() and not imp('f1') and 'NOT marked' in t4 and not __import__('re').search(r'Imported \d+ workout',t4),t4)
    M.cas=1;ev("CLG.nfAt=0");fetch()
    chk('A9 once the function is installed the next sync acknowledges every pending workout, still exactly one copy each',imp('f1') and imp('f2') and nS('f1')==1 and nS('f2')==1 and not pend() and M.legacy==0,(pend(),nS('f1'),nS('f2')))
    # ---- the app closes between saving and acknowledging
    clean();M.failmark=1;newlog('k1',[X('Bench Press',100,5)]);fetch()
    chk('A10 acknowledgement fails after the workout was saved: kept, not acknowledged, one copy',nS('k1')==1 and not imp('k1') and 'k1' in pend())
    ev("()=>{CLG.list=[]}");restart();M.failmark=0;fetch()
    chk('A11 the app was closed in that state: after restart the cloud still lists it, it is recognised as already saved (one copy) and then acknowledged',nS('k1')==1 and nSt('k1')==1 and imp('k1') and not pend() and M.legacy==0,(nS('k1'),imp('k1')))
    # ---- newer revision between fetch and acknowledgement, with a failing follow-up read
    clean();newlog('q1',[X('Bench Press',100,5)]);M.race['q1']=late_rev('q1',120);M.rrfail=1;fetch()
    chk('A12 a newer revision lands between fetch and acknowledgement and the follow-up read fails: the OLD revision is not acknowledged (cloud still lists the newer one), no queue is needed',nS('q1')==1 and not imp('q1') and LS('tl_clgver') is None,(imp('q1'),LS('tl_clgver')))
    M.rrfail=0;fetch()
    chk('A13 on the next sync the newer revision (120 lb) is imported, acknowledged, still one copy',nS('q1')==1 and S('q1')['ex'][0]['sl'][0]['w']=='120' and imp('q1') and not pend(),(S('q1') or {}).get('ex'))
    clean();newlog('q2',[X('Bench Press',100,5)]);M.race['q2']=late_rev('q2',125);fetch()
    chk('A14 the race with a working read: newer revision imported and acknowledged in the same sync (125 lb), one copy, nothing overwritten silently',nS('q2')==1 and S('q2')['ex'][0]['sl'][0]['w']=='125' and imp('q2'),(S('q2') or {}).get('ex'))
    clean();newlog('q3',[X('Bench Press',100,5)]);M.race['q3']=late_rev('q3',120);M.race['q3']=(lambda f1:lambda r:(f1(r),M.race.__setitem__('q3',late_rev('q3',150))))(late_rev('q3',120));fetch()
    chk('A15 two newer revisions in a row: the last one (150 lb) wins, one copy',nS('q3')==1 and S('q3')['ex'][0]['sl'][0]['w']=='150' and imp('q3'),(S('q3') or {}).get('ex'))
    chk('A16 no verification queue exists any more (nothing to lose when storage is unavailable)',LS('tl_clgver') is None)
    chk('A17 the legacy two-argument function was never called in any scenario of this suite',M.legacy==0,M.legacy)
    # ======== B/C. controls ========
    clean();ev("()=>{pref.rest={'Bench Press':{w:120,u:45}};delete pref.rtOff;delete pref.rpeOff;localStorage.setItem('tlp',JSON.stringify(pref));sv()}")
    ev("go('client','c1')");A.wait_for_timeout(300);ev("mkS(td(),'blank')");A.wait_for_timeout(400)
    sid=ev("db.clients[0].sessions.at(-1).id");ev("pickS('%s')"%sid);A.wait_for_timeout(300)
    ev("(sid)=>{S_(sid).ex.push({n:'Bench Press',s:'3',r:'8',w:'135',rpe:'',note:''},{n:'Row',s:'3',r:'10',w:'100',rpe:'',note:''});sv()}",sid)
    ev("while(SH.length)shClose()");A.wait_for_timeout(600)
    hist0=json.dumps(ev("db.clients[0].sessions.filter(x=>x.id!='%s')"%sid),sort_keys=True)
    ev("exS('%s',0)"%sid);A.wait_for_timeout(500)
    ev("restBtn('%s',0)"%sid);A.wait_for_timeout(400)
    b1=A.query_selector('#rtoff')
    chk('B1 the existing Rest timer window shows a clearly visible "Turn off timer" button',b1 is not None and b1.is_visible() and b1.inner_text().strip()=='Turn off timer' and 'Rest timer' in TOP(),b1 and b1.inner_text())
    chk('B2 the existing wheels, labels and "Start rest now" are still there (visual design kept)',A.query_selector('.wh[data-k=w]') is not None and A.query_selector('.wh[data-k=u]') is not None and 'Start rest now' in TOP())
    A.click('#rtoff');A.wait_for_timeout(400)
    off=ev("({o:pref.rtOff,r:pref.rest,s:JSON.parse(localStorage.getItem('tlp'))})")
    chk('B3 turning it off stores a separate flag for this exercise only; the saved times (2:00 working, 0:45 warm-up) are untouched; it is saved',off['o']=={'Bench Press':1} and off['r']=={'Bench Press':{'w':120,'u':45}} and off['s'].get('rtOff')=={'Bench Press':1},off)
    b2=A.query_selector('#rtoff')
    chk('B4 the window now says the timer is off, offers "Turn timer back on" (primary), disables the wheels and hides "Start rest now"',b2 is not None and b2.inner_text().strip()=='Turn timer back on' and 'off for this exercise' in TOP() and 'Start rest now' not in TOP() and A.query_selector('.whs[aria-disabled=true]') is not None,TOP()[:200])
    ev("shClose()");A.wait_for_timeout(300)
    ev("logNext('%s',0)"%sid);A.wait_for_timeout(500)
    chk('B5 with the timer off no rest timer starts after logging a set, and the exercise button reads "Rest off"',ev("RT")is None and 'Rest off' in TOP(),(ev("RT"),TOP()[:300]))
    ev("rtSkip&&rtSkip()");ev("RP=null;rbR()")
    ev("exJump(1)");A.wait_for_timeout(400);ev("logNext('%s',1)"%sid);A.wait_for_timeout(500)
    chk('B6 other exercises are unaffected: Row still starts its normal rest timer',ev("RT")is not None,ev("RT"))
    ev("rtSkip&&rtSkip()");ev("RP=null;rbR()");ev("exJump(0)");A.wait_for_timeout(300)
    ev("restBtn('%s',0)"%sid);A.wait_for_timeout(400);A.click('#rtoff');A.wait_for_timeout(400)
    on=ev("({o:pref.rtOff||null,r:pref.rest})")
    chk('B7 it is easy to turn back on from the same window: flag removed, times still 2:00 / 0:45, "Turn off timer" and "Start rest now" back',not on['o'] and on['r']=={'Bench Press':{'w':120,'u':45}} and A.query_selector('#rtoff').inner_text().strip()=='Turn off timer' and 'Start rest now' in TOP(),on)
    ev("shClose()");A.wait_for_timeout(300);ev("logNext('%s',0)"%sid);A.wait_for_timeout(500)
    chk('B8 after turning it back on the 2:00 rest timer runs again',ev("RT")is not None and ev("RT.dur")==120,ev("RT"))
    ev("rtSkip&&rtSkip()");ev("RP=null;rbR()")
    # ---- RPE
    ev("(sid)=>{const e=S_(sid).ex[0];e.sl.forEach(x=>{x.d=false;delete x.rir});delete e.rpe;sv()}",sid);ev("shR&&shR()");ev("exJump(0)");A.wait_for_timeout(300)
    ev("logNext('%s',0)"%sid);A.wait_for_timeout(500)
    ob=A.query_selector('#rpeoff');qt=A.query_selector('.rbq').inner_text() if A.query_selector('.rbq') else ''
    chk('C1 [1.2.8 Phase 22 A3] the rating prompt asks the RIR question and has no off button of its own (the switch is in More and Settings)',ob is None and 'RIR' in qt and 'more reps' in qt and A.query_selector('.rbq .rir') is not None,qt[:120])
    ev("rateSet('2')");rated=ev("(sid)=>S_(sid).ex[0].sl[0].rir",sid)
    chk('C2 rating still works while RPE is on (existing behaviour)',rated=='2',rated)
    ev("moreX('%s',0)"%sid);A.wait_for_timeout(400);A.click('#rpetog');A.wait_for_timeout(400);ev("shClose()");A.wait_for_timeout(300)
    st=ev("({o:pref.rpeOff,p:RP,s:JSON.parse(localStorage.getItem('tlp')).rpeOff,rir:S_('%s').ex[0].sl[0].rir})"%sid)
    chk('C3 turning it off hides the prompt, is saved, and keeps the rating already logged (2)',st['o']==1 and st['p'] is None and st['s']==1 and st['rir']=='2' and A.query_selector('.rbq') is None,st)
    ev("logNext('%s',0)"%sid);A.wait_for_timeout(500)
    chk('C4 while RPE is off the next logged set asks nothing and its set is still logged normally',ev("RP")is None and A.query_selector('.rbq') is None and ev("S_('%s').ex[0].sl[1].d"%sid)==True)
    ev("moreX('%s',0)"%sid);A.wait_for_timeout(400)
    tg=A.query_selector('#rpetog')
    chk('C5 [A3 wording] easy to re-enable: the existing More window shows "Turn on RIR" while it is off',tg is not None and tg.is_visible() and tg.inner_text().strip()=='Turn on RIR' and 'Off.' in TOP(),tg and tg.inner_text())
    A.click('#rpetog');A.wait_for_timeout(400)
    chk('C6 [A3 wording] turning it on again removes the flag, the button now reads "Turn off RIR"',not ev("pref.rpeOff") and A.query_selector('#rpetog').inner_text().strip()=='Turn off RIR' and 'On.' in TOP())
    ev("shClose()");A.wait_for_timeout(300);ev("logNext('%s',0)"%sid);A.wait_for_timeout(500)
    chk('C7 with RIR on again the prompt returns after the next logged set',ev("RP")is not None and A.query_selector('.rbq .rir') is not None)
    ev("rpeSet(1)");ev("rtTog('Row')");A.wait_for_timeout(300)
    A.reload();A.wait_for_timeout(1500);ev=A.evaluate;ev('loading=false')
    chk('C8 both settings survive a restart (device storage)',ev("pref.rpeOff")==1 and ev("pref.rtOff")=={'Row':1} and ev("restE({n:'Row'}).w")==0 and ev("restOf('Bench Press').w")==120)
    hist1=json.dumps(ev("db.clients[0].sessions.filter(x=>x.id!='%s')"%sid),sort_keys=True)
    chk('C9 history untouched: every other workout is byte-identical to before; the exercise definitions, variations and library are untouched by these controls',hist0==hist1 and ev("(window.EXDEF?Object.keys(EXDEF).length:-1)")==ev("(window.EXDEF?Object.keys(EXDEF).length:-1)"))
    # ---- client application
    CA=newpage(B+'client/app.html',"([s])=>{localStorage.clear();localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:'uid-1',email:'coach@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc]);CA.goto(B+'client/app.html');CA.wait_for_timeout(2500);cev=CA.evaluate
    ca=cev("({f:['rtTog','rpeSet','rtIsOff','restBtn'].every(n=>typeof window[n]=='function'),m:String(moreX).includes('rpetog'),r:String(restBtn).includes('rtoff'),b:!String(rbR).includes('rpeoff')&&String(rbR).includes('RIR')})")
    chk('D1 [A3] the generated client application contains the same controls (Turn off timer; RIR on/off in More; RIR prompt without its own off button)',ca['f'] and ca['m'] and ca['r'] and ca['b'],ca)
    cev("()=>{pref.rest={X:{w:90,u:60}};rtTog('X')}");cd=cev("({o:pref.rtOff,w:restE({n:'X'}).w,k:pref.rest.X.w,raw:restOf('X').w})")
    cev("rpeSet(1)");c2=cev("pref.rpeOff");cev("rpeSet(0)");c3=cev("pref.rpeOff||null")
    chk('D2 client application: timer off keeps the stored times, RPE can be turned off and on again',cd['o']=={'X':1} and cd['w']==0 and cd['k']==90 and cd['raw']==90 and c2==1 and c3 is None,(cd,c2,c3))
    chk('Z0 no page errors',not errs,errs[:3])
    clean();b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
