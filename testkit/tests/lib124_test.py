"""Library 1.2.4: an incoming workout is acknowledged in the cloud only after it is verified saved on this device; revision order for held conflicts (mocked Supabase)."""
import sys,json,datetime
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
        ev(HEAL124);ev('()=>{CLG.pfAt=0;CLG.pf=0}');M.logs.clear();del M.marks[:];M.failmark=0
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
    # ======== A. automatic import: storage fails ========
    for mode in ['throw','quota','blocked','silent','torn']:
        clean();m0=len(M.marks);ev(FAIL124,'throw' if mode=='quota' else mode);newlog('a1',[X('Bench Press',100,5)]);fetch()
        t=TOASTS();ev(HEAL124)
        chk('A1[%s] storage fails during automatic import: nothing is marked as received in the cloud, nothing is suppressed, the workout stays pending'%mode,len(M.marks)==m0 and imp('a1') is None and 'a1' in pend() and not doneM(),(len(M.marks),imp('a1'),pend(),doneM()))
        chk('A2[%s] ... and it is not reported as imported (message says it could not be saved)'%mode,'Could not save' in t and 'new workout' not in t.lower(),t)
        chk('A3[%s] nothing was written to storage for it (stored copy has no such workout)'%mode,nSt('a1')==0)
        fetch()
        chk('A4[%s] storage works again: the next sync imports it exactly once, marks it, removes it from pending, records the dedupe'%mode,nS('a1')==1 and nSt('a1')==1 and imp('a1') and 'a1' not in pend() and len(doneM())==1 and len(M.marks)==m0+1,(nS('a1'),nSt('a1'),imp('a1'),pend(),doneM(),len(M.marks)))
        fetch();chk('A5[%s] a further sync changes nothing and does not duplicate'%mode,nS('a1')==1 and len(M.marks)==m0+1)
    # restart while storage is failing, then recover
    clean();ev(FAIL124,'quota' if False else 'throw');newlog('a2',[X('Bench Press',110,5)]);fetch()
    chk('A6 before the restart: held, unmarked',imp('a2') is None and 'a2' in pend())
    restart();ev(HEAL124);fetch()
    chk('A7 after an app restart (the unsaved in-memory copy is gone) the cloud still has it unacknowledged, so it is imported once, saved and marked',nS('a2')==1 and nSt('a2')==1 and imp('a2') and len(M.marks)==1,(nS('a2'),imp('a2'),len(M.marks)))
    restart();fetch();chk('A8 a second restart and sync: still exactly one copy',nS('a2')==1 and nSt('a2')==1 and len(M.marks)==1)
    # cloud acknowledgement itself fails while storage is fine
    clean();M.failmark=1;newlog('a3',[X('Bench Press',120,5)]);fetch()
    chk('A9 the cloud acknowledgement fails (server error) but the workout IS saved on the device: kept once, NOT recorded as done, so the acknowledgement is retried',nS('a3')==1 and nSt('a3')==1 and imp('a3') is None and not doneM() and 'a3' in pend(),(nS('a3'),imp('a3'),doneM(),pend()))
    n0=len(M.marks);M.failmark=0;fetch();t=TOASTS()
    chk('A10 when the cloud works again the retry acknowledges it with no duplicate workout and no second "new workout" notice',nS('a3')==1 and imp('a3') and len(M.marks)>n0 and t.lower().count('new workout')<=1 and 'a3' not in pend(),(nS('a3'),imp('a3'),t))
    # ======== B. individual and bulk import while storage fails ========
    clean();ev(FAIL124,'throw');newlog('b1',[X('Bench Press',100,5)]);newlog('b2',[X('Bench Press',105,5)]);newlog('b3',[X('Bench Press',110,5)]);fetch();m0=len(M.marks)
    r=ev("async()=>{const i=CLG.list.findIndex(r=>r.id=='b1');await clgOne(i);return CLG.list.map(r=>r.id)}")
    t=TOASTS()
    chk('B1 individual import while storage fails: refused with a clear message, not marked, still pending',len(M.marks)==m0 and imp('b1') is None and 'b1' in r and 'Could not save' in t and 'Imported' not in t,(r,t))
    ev("clgAll()");A.wait_for_timeout(800);t=TOASTS()
    chk('B2 import-all while storage fails: none marked, none removed, message says they were NOT marked as received',len(M.marks)==m0 and sorted(pend())==['b1','b2','b3'] and 'NOT marked as received' in t,(pend(),t))
    ev(HEAL124);ev("clgOne(CLG.list.findIndex(r=>r.id=='b1'))");A.wait_for_timeout(900)
    chk('B3 storage recovers: the individual import now succeeds, marks only that workout, once',nS('b1')==1 and imp('b1') and imp('b2') is None and len(M.marks)==m0+1)
    ev("clgAll()");A.wait_for_timeout(1500)
    chk('B4 import-all after recovery imports the remaining two exactly once each',nS('b2')==1 and nS('b3')==1 and nS('b1')==1 and imp('b2') and imp('b3') and not pend() and len(M.marks)==m0+3,(nS('b2'),nS('b3'),pend(),len(M.marks)))
    # storage fails part-way through a bulk import
    clean();ev(FAIL124,'throw');newlog('b4',[X('Bench Press',100,5)]);newlog('b5',[X('Bench Press',105,5)]);fetch();ev(HEAL124);m0=len(M.marks)
    ev("""()=>{const S=Storage.prototype.setItem;let n=0;Storage.prototype.setItem=function(k,v){if(k==='trainerlog1'&&++n>=2)throw new DOMException('q','QuotaExceededError');return S.apply(this,arguments)}}""")
    ev("clgAll()");A.wait_for_timeout(1500);t=TOASTS();ev(HEAL124)
    cnt=len(M.marks)-m0
    chk('B5 storage fails after the first of two workouts in a bulk import: exactly the saved one is marked, the other stays pending and unmarked',cnt==1 and len(pend())==1 and 'could not be saved' in t,(cnt,pend(),t))
    ev("clgAll()");A.wait_for_timeout(1500)
    chk('B6 the second bulk run finishes the job with no duplicates',nS('b4')==1 and nS('b5')==1 and imp('b4') and imp('b5') and not pend())
    # ======== C. held conflicts while storage fails ========
    TAGJS="""([sid,idx])=>{vtOpen('c1','Squat');vtSet('v','low-bar');vtBulk('all');const s=db.clients[0].sessions.find(x=>x.id==sid),t=s.ex[idx];const ch=vtChosen().filter(r=>r.e===t);const r=ch.length?vtApply(ch,'Squat','low-bar','Low bar'):{none:1};shClose();return r}"""
    def base(lid):
        clean();setlog(lid,[X('Squat',150,5),X('Bench Press',100,5)]);fetch();ev(TAGJS,['cl_'+lid,0]);return json.dumps(S(lid),sort_keys=True)
    S=lambda lid:ev("db.clients[0].sessions.find(x=>x.id=='cl_%s')||null"%lid)
    ref=base('c1x');m0=len(M.marks);d0=doneM();ev(FAIL124,'throw');newlog('c1x',[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)]);fetch();t=TOASTS();ev(HEAL124)
    chk('C1 a conflicting update arrives while storage fails: not acknowledged, not suppressed, not reported as imported or as saved',len(M.marks)==m0 and doneM()==d0 and 'c1x' in pend() and 'Could not save' in t,(len(M.marks)-m0,doneM(),pend(),t))
    fetch()
    chk('C2 after recovery the conflict is stored once (no duplicate entry), acknowledged once, the tagged workout is unchanged',IMC()==1 and len(ev(STORED)['clients'][0].get('imc',[]))==1 and len(M.marks)==m0+1 and json.dumps(S('c1x'),sort_keys=True)==ref,(IMC(),len(M.marks)-m0))
    clean()
    ref=base('c2x');ev(FAIL124,'blocked');newlog('c2x',[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)]);fetch();ev(HEAL124);restart();fetch()
    chk('C3 conflict held during blocked storage, then an app restart, then recovery: exactly one conflict entry, acknowledged, tagged workout intact',IMC()==1 and len(ev(STORED)['clients'][0].get('imc',[]))==1 and imp('c2x') and json.dumps(S('c2x'),sort_keys=True)==ref,(IMC(),imp('c2x')))
    # ======== D. resolving a conflict must itself be durably saved ========
    cid=ev("db.clients[0].imc[0].id");ref=json.dumps(S('c2x'),sort_keys=True)
    for mode in ['throw','blocked','silent','torn']:
        ev(FAIL124,mode);r=ev("([c,i])=>imResolve(c,i,'client')",['c1',cid]);ev(HEAL124)
        chk('D1[%s] resolving while storage fails: refused with ok:false, the workout is exactly as before, the conflict is still waiting, nothing is recorded as resolved'%mode,r.get('ok')==False and r.get('code')=='persist' and json.dumps(S('c2x'),sort_keys=True)==ref and IMC()==1 and not ev("(db.clients[0].imh||[]).length"),r)
        st=ev(STORED);chk('D2[%s] the stored copy never shows the choice as made (it still shows the conflict as waiting%s)'%(mode,'; a simulated torn write may leave it unreadable' if mode=='torn' else ''),len(st['clients'][0].get('imc',[]))==1 or (mode=='torn' and st.get('unreadable')),st)
    ev(FAIL124,'throw');ev("imAsk('client','c1','%s')"%cid);A.wait_for_timeout(400);A.click('.dlgb #mo');A.wait_for_timeout(600);t=TOASTS();ev(HEAL124)
    chk('D3 through the screen: the failure is announced ("nothing was changed") and success is NOT announced',('nothing was changed' in t) and 'Replaced with' not in t and IMC()==1,t)
    r=ev("([c,i])=>imResolve(c,i,'client')",['c1',cid]);st=ev(STORED)['clients'][0]
    chk('D4 once storage works the same choice succeeds and is verified in storage (conflict gone, decision recorded, workout replaced)',r.get('ok') and not st.get('imc') and len(st.get('imh',[]))==1 and any(e.get('v')=='high-bar' for s in st['sessions'] for e in s['ex'] if s['id']=='cl_c2x'),r)
    # ======== E. several pending revisions of one workout ========
    def rev(lid,exs):newlog(lid,exs);fetch()
    def ids():return ev("db.clients[0].imc.map(x=>[x.id,x.ua])")
    # E1: older conflict held, newer revision accepted, then the older one is resolved
    ref=base('e1');rev('e1',[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)])
    chk('E0 setup: revision 1 conflicts with the tag and is held',IMC()==1 and S('e1')['ex'][0].get('v')=='low-bar',IMC())
    e1=ev("db.clients[0].imc[0].id");rev('e1',[X('Squat',155,5,v='low-bar'),X('Bench Press',100,5)]);a=S('e1')
    chk('E1 revision 2 (the client agrees with the tag, weight 155) is accepted and merged; the tag stays',a['ex'][0]['sl'][0]['w']=='155' and a['ex'][0].get('v')=='low-bar' and a['ex'][0].get('tg') and IMC()==1,a['ex'][0])
    before=json.dumps(S('e1'),sort_keys=True)
    r=ev("([c,i])=>imResolve(c,i,'client')",['c1',e1])
    chk('E2 resolving the OLDER update with "use the client\'s version" is refused: the newer accepted update (155 lb, tag) is not overwritten, the older one stays listed',r.get('ok')==False and r.get('code')=='older' and json.dumps(S('e1'),sort_keys=True)==before and IMC()==1,(r,))
    ev("imS('c1')");A.wait_for_timeout(500)
    sec=A.query_selector_all('section.imc');tx=sec[0].inner_text() if sec else ''
    bl=[b.inner_text() for b in sec[0].query_selector_all('button')] if sec else []
    chk('E3 on screen the older update says it is older and offers only "Dismiss older update" (no replace button)',len(sec)==1 and 'Older update' in tx and len(bl)==1 and 'Dismiss older update' in bl[0],(tx[:200],bl))
    ev("while(SH.length)shClose()")
    r=ev("([c,i])=>imResolve(c,i,'keep')",['c1',e1])
    chk('E4 dismissing the older update works and leaves the newer accepted data untouched',r.get('ok') and json.dumps(S('e1'),sort_keys=True)==before and IMC()==0)
    # E5: two conflicts pending, newer resolved first
    clean();base('e2');rev('e2',[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)]);rev('e2',[X('Squat',150,6,v='high-bar'),X('Bench Press',100,5)])
    L=ids();chk('E5 two revisions of the same workout are both held as separate, ordered conflicts',len(L)==2 and L[0][1]<L[1][1],L)
    ea,eb=L[0][0],L[1][0]
    r=ev("([c,i])=>imResolve(c,i,'client')",['c1',eb]);a=S('e2')
    chk('E6 the newer update is resolved first (use the client\'s version): applied (6 reps)',r.get('ok') and a['ex'][0]['sl'][0]['r']=='6',(r,))
    r=ev("([c,i])=>imResolve(c,i,'client')",['c1',ea]);a=S('e2')
    chk('E7 then the older update cannot replace it: refused, still 6 reps',r.get('ok')==False and r.get('code')=='older' and a['ex'][0]['sl'][0]['r']=='6',(r,a['ex'][0]['sl'][0]['r']))
    # E8: older resolved first is fine, then the newer
    clean();base('e3');rev('e3',[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)]);rev('e3',[X('Squat',150,6,v='high-bar'),X('Bench Press',100,5)]);L=ids();ea,eb=L[0][0],L[1][0]
    r1=ev("([c,i])=>imResolve(c,i,'client')",['c1',ea]);r2=ev("([c,i])=>imResolve(c,i,'client')",['c1',eb]);a=S('e3')
    chk('E8 resolving in order (older, then newer) works and ends with the newest content (6 reps)',r1.get('ok') and r2.get('ok') and a['ex'][0]['sl'][0]['r']=='6' and IMC()==0,(r1,r2))
    # E9: newer decided "keep", older cannot then replace
    clean();base('e4');rev('e4',[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)]);rev('e4',[X('Squat',150,6,v='high-bar'),X('Bench Press',100,5)]);L=ids();ea,eb=L[0][0],L[1][0]
    ref=json.dumps(S('e4'),sort_keys=True);ev("([c,i])=>imResolve(c,i,'keep')",['c1',eb]);r=ev("([c,i])=>imResolve(c,i,'client')",['c1',ea])
    chk('E9 after the newer update was dismissed, the older one cannot replace the trainer\'s version either',r.get('ok')==False and r.get('code')=='older' and json.dumps(S('e4'),sort_keys=True)==ref,(r,))
    # E10: an older revision delivered after a newer one was accepted
    clean();base('e5');rev('e5',[X('Squat',155,5,v='low-bar'),X('Bench Press',100,5)]);ref=json.dumps(S('e5'),sort_keys=True)
    M.logs[('L1','e5')]['data']['s']['ex']=[X('Squat',120,5,v='low-bar'),X('Bench Press',100,5)];M.logs[('L1','e5')]['imported_at']=None;M.logs[('L1','e5')]['updated_at']='2020-01-01T00:00:00Z';fetch()
    chk('E10 an OLDER revision (timestamp earlier than the accepted one) delivered later is held as an "older" conflict and never replaces the newer data',json.dumps(S('e5'),sort_keys=True)==ref and IMC()==1 and ev("db.clients[0].imc[0].code")=='older',(IMC(),))
    # E10b: a newer revision that is IDENTICAL to what is stored is still "newer", and leaves the workout byte-identical
    clean();base('e6');rev('e6',[X('Squat',150,5,v='high-bar'),X('Bench Press',100,5)]);e6=ev("db.clients[0].imc[0].id");ref=json.dumps(S('e6'),sort_keys=True)
    rev('e6',[X('Squat',150,5),X('Bench Press',100,5)]);r=ev("([c,i])=>imResolve(c,i,'client')",['c1',e6])
    chk('E10b the client re-sends the original content (identical to what is stored): the workout stays byte-identical, yet the earlier held update is now known to be older and cannot replace it',json.dumps(S('e6'),sort_keys=True)==ref and r.get('ok')==False and r.get('code')=='older' and ev("Object.keys(db.clients[0].imu||{}).length")>=1,(r,))
    # E11: all of it survives a restart
    restart();chk('E11 held revisions and resolution history survive an app restart',IMC()==1 and len(ev(STORED)['clients'][0]['imc'])==1)
    chk('E12 no page errors',not errs,errs[:3])
    clean();b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
