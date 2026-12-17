"""Library 1.2.7: exact (microsecond) revisions, integer-revision acknowledgement with fallback, recovery of Library 1.2.5
"check again" entries (tl_clgver), rest wheels that only save on a real touch (mocked Supabase).
Can also be pointed at an older app (TL_ROOT=<folder>) to show which of these behaviours that version gets wrong."""
import sys,json,datetime
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
today=datetime.date.today();start=(today-datetime.timedelta(days=7)).isoformat()
D=lambda n:(today-datetime.timedelta(days=n)).isoformat()
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
DB={'clients':[{'id':'c1','name':'Qian Li','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],
  'prg':{'id':'pg1','src':'','name':'Block','start':start,'days':[{'id':'d1','name':'Push','ex':[{'id':'e1','n':'Bench Press','s':'3','r':'5','w':'100'}]}]}}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1}
BASE=datetime.datetime.now(datetime.UTC).replace(microsecond=0)-datetime.timedelta(minutes=30)
def ts(sec,us=0,z='+00:00'):
    """server-style text: microseconds, trailing zeros trimmed, '+00:00' (what PostgREST sends)"""
    t=BASE+datetime.timedelta(seconds=sec,microseconds=us);s=t.strftime('%Y-%m-%dT%H:%M:%S')
    if t.microsecond:s+=('.%06d'%t.microsecond).rstrip('0')
    return s+z
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    M.pws['coach@x.com']='coachpass1';sc=sess('coach@x.com');M.coach.add('uid-1')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':None,'status':'invited'};M.toks['ct']='L1'
    init='([d,s,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}))}'
    A=newpage(B+'index.html',init,[DB,sc,PREF]);ev=A.evaluate
    IS127=ev("typeof imUs=='function'")
    print('App under test:',ROOT,'(Library 1.2.7 code present)' if IS127 else '(older than 1.2.7)',flush=True)
    def X(n,w,r):return {'n':n,'s':'3','r':str(r),'w':str(w),'note':'','sl':[{'w':str(w),'r':str(r),'d':True} for _ in range(3)]}
    def put(lid,w,ua,rev=None,imported_at=None,imported_rev=None):
        r={'client_id':'L1','id':lid,'status':'finished','log_date':D(3),'source':'client','prescription_key':None,'data':{'v':2,'s':{'id':lid,'date':D(3),'name':'W','fin':True,'ex':[X('Bench Press',w,5)]}},'imported_at':imported_at,'finished_at':ua,'updated_at':ua}
        if rev is not None:r['rev']=rev;r['imported_rev']=imported_rev
        M.logs[('L1',lid)]=r;return r
    def clean():
        M.logs.clear();del M.marks[:];M.failmark=0;M.race={};M.rrfail=0;M.cas=1;M.legacy=0;M.bodies=[];M.revdb=0;M.norevfn=0;M.revcalls=0
        ev("()=>{localStorage.removeItem('tl_clgdone');localStorage.removeItem('tl_clgver');CLG.list=[];CLG.norev=0;CLG.norevfn=0;CLG.nofn=0;CLG.nfAt=0;CLG.unAt=0;const c=db.clients[0];c.sessions=[];c.imc=[];c.imh=[];c.imu={};c.imd={};sv()}")
    def fetch():ev("clgFetch()");A.wait_for_timeout(2300)
    S=lambda lid:ev("db.clients[0].sessions.find(x=>x.id=='cl_%s')||null"%lid)
    W=lambda lid:(S(lid) or {'ex':[{'sl':[{'w':None}]}]})['ex'][0]['sl'][0]['w']
    nS=lambda lid:ev("(l)=>db.clients[0].sessions.filter(x=>x.id=='cl_'+l).length",lid)
    pend=lambda:ev("CLG.list.map(r=>r.id)")
    row=lambda lid:M.logs[('L1',lid)]
    LS=lambda k:ev("(k)=>localStorage.getItem(k)",k)
    IMC=lambda:ev("(db.clients[0].imc||[]).filter(x=>!x.res).map(x=>[x.sid,x.ua])")
    # ======== P. exact revision times (item 3) ========
    clean()
    if IS127:
        cases=[('2026-12-17T10:00:00.12345+00:00',None),('2026-12-17T10:00:00.123456Z',None),('2026-12-17 10:00:00.1+00',None),('2026-12-17T10:00:00+00:00',None),('2026-12-17T02:00:00.000001-08:00',None),('2026-12-17T10:00:00.123Z',None)]
        exp=[int(datetime.datetime.fromisoformat(c.replace(' ','T').replace('Z','+00:00').replace('+00','+00:00') if c.endswith('+00') else c.replace('Z','+00:00')).timestamp()*1_000_000+0.5) for c,_ in cases]
        got=ev("(a)=>a.map(v=>imUs(v))",[c for c,_ in cases])
        chk('P1 imUs reads every server time format exactly to the microsecond (trimmed zeros, Z, +00, +00:00, -08:00, old millisecond strings)',got==exp,list(zip(got,exp)))
    else:chk('P1 imUs reads every server time format exactly (not present before 1.2.7)',False,'no imUs')
    a,b_=ts(0,345100),ts(0,345900)
    o=ev("([a,b])=>({lt:imTs(a)<imTs(b),eq:imTs(a)===imTs(b)})",[a,b_])
    chk('P2 two revisions saved in the same millisecond (…345100 vs …345900) are ordered correctly, not treated as equal',o['lt'] and not o['eq'],o)
    o=ev("([a,b])=>{const c={imu:{s:a}};return imAcc(c,'s',{cl:{ua:b}})}",[a,b_])
    chk('P3 imAcc returns the newer ORIGINAL server text unchanged (no millisecond rebuild)',o==b_,o)
    if IS127:
        o=ev("([a,b])=>[clgPend({updated_at:b,imported_at:a}),clgPend({updated_at:a,imported_at:b}),clgPend({updated_at:a,imported_at:a}),clgPend({updated_at:a,imported_at:b,rev:3,imported_rev:2}),clgPend({updated_at:b,imported_at:a,rev:2,imported_rev:2})]",[a,b_])
        chk('P4 the coach list rule: newer-by-microseconds is waiting, older/equal is not; with revision numbers the numbers decide',o==[True,False,False,True,False],o)
    else:chk('P4 the coach list rule (clgPend) (not present before 1.2.7)',False,'no clgPend')
    # an OLDER revision from the same millisecond must not replace the newer one already accepted
    clean();put('p5',120,b_);fetch();w1=W('p5')
    put('p5',100,a);M.logs[('L1','p5')]['imported_at']=None;r=dict(row('p5'))
    o=ev("(r)=>{const x=clgDo2(r);sv();return x.m&&x.m.k}",r)
    chk('P5 an older revision from the same millisecond is held for review ("older"), the newer 120 lb workout is kept',w1=='120' and W('p5')=='120' and o=='conflict',(w1,W('p5'),o))
    # ======== R. integer revision acknowledgement (items 1, 2) ========
    clean();put('r1',100,ts(10));fetch()
    chk('R1 database NOT upgraded: the app notices the missing revision columns, reads the list without them and acknowledges with the 1.2.6 seen-updated_at function; legacy never called',nS('r1')==1 and row('r1')['imported_at'] and M.legacy==0 and (not IS127 or (ev("CLG.norev")==1 and M.revcalls==0)) and any('p_seen_updated_at' in x for x in M.bodies),(ev("CLG.norev"),M.bodies))
    clean();M.revdb=1;put('r2',100,ts(20),rev=1);fetch()
    chk('R2 database upgraded: acknowledged with mark_log_imported_rev naming exactly the revision imported (p_seen_rev=1); no timestamp or legacy call',nS('r2')==1 and row('r2').get('imported_rev')==1 and M.revcalls==1 and M.bodies==[{'p_client_id':'L1','p_log_id':'r2','p_seen_rev':1}] and M.legacy==0,M.bodies)
    def bump(lid,w):
        def f(r):r['data']={'v':2,'s':{'id':lid,'date':D(3),'name':'W','fin':True,'ex':[X('Bench Press',w,6)]}};r['rev']=r.get('rev',1)+1;r['updated_at']=ts(60+r['rev'])
        return f
    clean();M.revdb=1;put('r3',100,ts(30),rev=1);M.race['r3']=bump('r3',125);fetch()
    chk('R3 RACE: the client saves revision 2 while revision 1 is being acknowledged: the server refuses rev 1, the app reads rev 2, imports it (125 lb) and acknowledges rev 2; one copy',nS('r3')==1 and W('r3')=='125' and row('r3').get('imported_rev')==2 and not pend(),(W('r3'),row('r3').get('imported_rev'),M.bodies))
    clean();M.revdb=1;M.norevfn=1;put('r4',100,ts(40),rev=1);fetch()
    chk('R4 revision columns present but the new function missing (partial install): falls back to the 1.2.6 function, acknowledged once, no legacy call',nS('r4')==1 and row('r4')['imported_at'] and M.legacy==0 and (not IS127 or ev("CLG.norevfn")==1),M.bodies)
    clean();M.revdb=1;M.failmark=1;put('r5',100,ts(50),rev=1);fetch()
    k1=(nS('r5'),row('r5').get('imported_rev'),pend())
    M.failmark=0;fetch()
    chk('R5 FAILED acknowledgement: saved on the device once, nothing marked, kept in the list; acknowledged on the next sync, still one copy',k1[0]==1 and k1[1] is None and 'r5' in k1[2] and nS('r5')==1 and row('r5').get('imported_rev')==1 and not pend(),(k1,pend()))
    put('r5',140,ts(55),rev=2,imported_at=row('r5')['imported_at'],imported_rev=1);fetch()
    chk('R6 a client edit after acknowledgement (rev 2 > acknowledged 1) is listed, imported (140 lb) and acknowledged',W('r5')=='140' and row('r5').get('imported_rev')==2 and nS('r5')==1,(W('r5'),row('r5')))
    clean();M.revdb=1;put('r7a',100,ts(70),rev=1,imported_at=ts(71));put('r7b',100,ts(72),rev=1,imported_at=ts(71));fetch()
    chk('R7 rows acknowledged before the upgrade (no imported_rev yet) are not offered again; a row edited after its old acknowledgement is',nS('r7a')==0 and nS('r7b')==1,(nS('r7a'),nS('r7b')))
    # ======== V. Library 1.2.5 "check again" entries (item 6) ========
    def ver(q):ev("(q)=>localStorage.setItem('tl_clgver',JSON.stringify(q))",q)
    # V1: the device had revision A; a legacy acknowledgement later hid revision B (acknowledged without being seen)
    clean();put('v1',100,ts(100));fetch();seen=row('v1')['updated_at']
    put('v1',130,ts(101),imported_at=ts(102));ver({'L1/v1':seen});fetch()
    chk('V1 UPGRADE RECOVERY: a 1.2.5 entry whose newer revision had been hidden is checked: the newer workout (130 lb) is imported, acknowledged again, and the entry is removed',W('v1')=='130' and nS('v1')==1 and LS('tl_clgver') is None and M.legacy==0,(W('v1'),LS('tl_clgver')))
    clean();put('v2',100,ts(110));fetch();seen=row('v2')['updated_at'];s0=json.dumps(S('v2'),sort_keys=True);del M.bodies[:]
    ver({'L1/v2':seen});fetch()
    chk('V2 an entry for the revision the device already has is simply removed (nothing re-imported or re-acknowledged)',json.dumps(S('v2'),sort_keys=True)==s0 and LS('tl_clgver') is None and not M.bodies,(LS('tl_clgver'),M.bodies))
    clean();ver({'L1/gone':ts(5)});fetch()
    chk('V3 an entry for a workout that no longer exists in the cloud is removed',LS('tl_clgver') is None,LS('tl_clgver'))
    clean();put('v4',100,ts(120));fetch();seen=row('v4')['updated_at'];put('v4',135,ts(121),imported_at=ts(122));ver({'L1/v4':seen});M.rrfail=1;fetch()
    k1=(W('v4'),LS('tl_clgver'))
    M.rrfail=0;fetch()
    chk('V4 when the cloud cannot be read the entry is KEPT (nothing lost); it is processed on the next sync (135 lb imported, entry removed)',k1[0]=='100' and k1[1] and 'L1/v4' in k1[1] and W('v4')=='135' and LS('tl_clgver') is None,(k1,W('v4'),LS('tl_clgver')))
    clean();M.revdb=1;put('v5',100,ts(130),rev=1);fetch();seen=row('v5')['updated_at'];put('v5',140,ts(131),rev=2,imported_at=ts(132),imported_rev=2);ver({'L1/v5':seen});fetch()
    chk('V5 the same recovery works on the upgraded database (acknowledged by revision number)',W('v5')=='140' and LS('tl_clgver') is None and row('v5').get('imported_rev')==2,(W('v5'),LS('tl_clgver')))
    M.links['k2']={'id':'L9','coach':'uid-1','local':'c9','name':'Gone','auth':None,'status':'active'}
    clean();M.logs[('L9','x')]={**put('tmp',100,ts(140)),'client_id':'L9','id':'x','updated_at':ts(141)};del M.logs[('L1','tmp')];ver({'L9/x':ts(140)});fetch()
    chk('V6 an entry for a client that is not in this app is kept, not silently dropped',LS('tl_clgver') and 'L9/x' in LS('tl_clgver'),LS('tl_clgver'))
    del M.links['k2']
    # ======== T. rest wheels (item 7) ========
    clean();ev("()=>{pref.rest={'Bench Press':{w:120,u:45}};delete pref.rtOff;delete pref.rpeOff;localStorage.setItem('tlp',JSON.stringify(pref));sv()}")
    ev("go('client','c1')");A.wait_for_timeout(300);ev("mkS(td(),'blank')");A.wait_for_timeout(400)
    sid=ev("db.clients[0].sessions.at(-1).id");ev("pickS('%s')"%sid);A.wait_for_timeout(300)
    ev("(sid)=>{S_(sid).ex.push({n:'Bench Press',s:'3',r:'8',w:'135',rpe:'',note:'',rest:'150'},{n:'Row',s:'3',r:'10',w:'100',rpe:'',note:''});sv()}",sid)
    ev("while(SH.length)shClose()");A.wait_for_timeout(500);ev("exS('%s',0)"%sid);A.wait_for_timeout(500)
    ST=lambda:ev("(sid)=>({rest:pref.rest,off:pref.rtOff||null,ov:S_(sid).ex[0].rest,saved:JSON.parse(localStorage.getItem('tlp')).rest})",sid)
    s0=ST()
    ev("()=>{window.__whn=0;const o=whS;window.whS=function(w){window.__whn++;return o(w)}}")
    ev("restBtn('%s',0)"%sid);A.wait_for_timeout(700)
    s1=ST();print('   (programmatic scroll events reaching whS while opening the window: %s, XS set: %s)'%(ev("window.__whn"),ev("!!XS")),flush=True)
    chk('T1 opening the Rest timer window during a workout changes nothing: saved times 2:00/0:45 kept and the prescribed 2:30 rest for this exercise is NOT removed',s1==s0 and s1['ov']=='150' and s1['rest']=={'Bench Press':{'w':120,'u':45}},(s0,s1))
    A.click('#rtoff');A.wait_for_timeout(700);s2=ST()
    chk('T2 turning the timer off (the app re-scrolls the wheels) changes no saved time and keeps the prescribed rest',s2['off']=={'Bench Press':1} and s2['rest']==s0['rest'] and s2['saved']==s0['saved'] and s2['ov']=='150',s2)
    A.click('#rtoff');A.wait_for_timeout(700);s3=ST()
    chk('T3 turning it back on changes nothing either',not s3['off'] and s3['rest']==s0['rest'] and s3['saved']==s0['saved'] and s3['ov']=='150',s3)
    ev("shClose()");A.wait_for_timeout(300);ev("rtTog('Bench Press')");A.wait_for_timeout(200);ev("restBtn('%s',0)"%sid);A.wait_for_timeout(700);ev("shClose()");ev("rtTog('Bench Press')");A.wait_for_timeout(700);s4=ST()
    chk('T4 opening and closing the window while the timer is off, then turning it on from elsewhere: nothing changed',s4['rest']==s0['rest'] and s4['ov']=='150' and not s4['off'],s4)
    ev("restBtn('%s',0)"%sid);A.wait_for_timeout(600)
    ev("()=>{const w=document.querySelector('.wh[data-k=w]');w.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));w.scrollTop=12*44;w.dispatchEvent(new Event('scroll'))}");A.wait_for_timeout(700);s5=ST()
    chk('T5 the person moving the wheel still works as before: working rest saved as 3:00 for every client, and (as before) the prescribed override for this workout gives way to it',s5['rest']['Bench Press']=={'w':180,'u':45} and s5['saved']['Bench Press']['w']==180 and s5['ov'] is None,s5)
    ev("shClose()");ev("(sid)=>{S_(sid).ex[0].rest='150';sv()}",sid);ev("rtTog('Bench Press')");ev("restBtn('%s',0)"%sid);A.wait_for_timeout(500)
    ev("()=>{const w=document.querySelector('.wh[data-k=u]');w.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));w.scrollTop=2*44;w.dispatchEvent(new Event('scroll'))}");A.wait_for_timeout(700);s6=ST()
    chk('T6 while the timer is off even a wheel event cannot change the saved times',s6['rest']['Bench Press']=={'w':180,'u':45} and s6['ov']=='150',s6)
    ev("shClose()");ev("rtTog('Bench Press')");ev("()=>{pref.rest={'Bench Press':{w:100,u:45}};localStorage.setItem('tlp',JSON.stringify(pref))}");ev("restBtn('%s',0)"%sid);A.wait_for_timeout(700);ev("shClose()");s7=ST()
    chk('T7 a saved time that is not on the wheel (1:40) survives opening the window',s7['rest']['Bench Press']=={'w':100,'u':45},s7)
    rh=ev("db.clients[0].sessions.filter(x=>x.id!='%s').length"%sid)
    # client application carries the same code
    C=newpage(B+'client/app.html',"([s])=>{localStorage.clear();localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:'uid-1',email:'coach@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc]);C.goto(B+'client/app.html');C.wait_for_timeout(2500);cf=C.evaluate("({w:typeof whU=='function',s:String(whS).includes('_ug'),p:typeof clgPend=='function'})")
    chk('T8 the client application is built from the same code (same rest-wheel rule)',cf=={'w':True,'s':True,'p':True},cf)
    C.context.close()
    chk('Z1 the legacy two-argument function was never called in any scenario of this suite',M.legacy==0,M.legacy)
    chk('Z0 no page errors',not errs,errs[:3])
    clean();b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
