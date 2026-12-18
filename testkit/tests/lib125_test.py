"""Library 1.2.5: dismissed revisions keep ordering; unacknowledged items are retained; a newer revision that lands between fetch and acknowledgement is never lost (mocked Supabase)."""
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
        ev(HEAL124);ev('()=>{CLG.pfAt=0;CLG.pf=0}');M.logs.clear();del M.marks[:];M.failmark=0;M.race={};M.rrfail=0;ev("()=>{localStorage.removeItem('tl_clgver');CLG.cas=undefined}")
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
    # ======== 1. an older compatible revision after a newer conflicting one was DISMISSED ========
    for path in ['auto','one','all']:
        ref=base('o1'+path);rev('o1'+path,CONFL());e=ev("db.clients[0].imc[0].id");ua2=ev("db.clients[0].imc[0].ua")
        r=ev("([c,i])=>imResolve(c,i,'keep')",['c1',e])
        chk('O1[%s] setup: the newer conflicting revision is dismissed with "Keep my version"'%path,r.get('ok') and json.dumps(S('o1'+path),sort_keys=True)==ref and IMC()==0,r)
        old_rev('o1'+path,COMPAT(),mid('o1'+path,ua2))
        if path=='auto':fetch()
        else:inject(row('o1'+path),'one' if path=='one' else 'all');A.wait_for_timeout(800)
        a=S('o1'+path);L=ids()
        chk('O2[%s] an OLDER revision that would merge cleanly is NOT accepted: the workout is byte-identical, the older update is held as an "older" conflict'%path,json.dumps(a,sort_keys=True)==ref and len(L)==1 and L[0][2]=='older',(a['ex'][0]['sl'][0]['w'],L))
    # survives resolution-history trimming and a restart
    ref=base('o2');rev('o2',CONFL());e=ev("db.clients[0].imc[0].id");ua2=ev("db.clients[0].imc[0].ua");ev("([c,i])=>imResolve(c,i,'keep')",['c1',e])
    ev("()=>{const c=db.clients[0];c.imh=[];sv()}");restart();ev('loading=false')
    old_rev('o2',COMPAT(),mid('o2',ua2));fetch();L=ids()
    chk('O3 the ordering survives an empty resolution history (trimmed) AND an app restart: the older revision is still held, not accepted',json.dumps(S('o2'),sort_keys=True)==ref and len(L)==1 and L[0][2]=='older',(L,))
    ev("db.clients[0].imc=[];sv()")
    ref=base('o4');rev('o4',CONFL());e=ev("db.clients[0].imc[0].id");ua2=ev("db.clients[0].imc[0].ua");ev("([c,i])=>imResolve(c,i,'keep')",['c1',e])
    for i in range(130):ev("(i)=>{const c=db.clients[0];c.imh=[...(c.imh||[]),{id:'x'+i,sid:'cl_zz'+i,res:'kept',rat:'2026-01-01'}].slice(-100);sv()}",i)
    old_rev('o4',COMPAT(),mid('o4',ua2));fetch();L=ids()
    chk('O4 after the history has been trimmed by 130 later decisions the dismissed revision is still remembered: older revision held',json.dumps(S('o4'),sort_keys=True)==ref and len(L)==1 and L[0][2]=='older',(L,))
    # the same dismissed revision delivered again is not turned back into a conflict
    ref=base('o5');rev('o5',CONFL());e=ev("db.clients[0].imc[0].id");rr=row('o5');ev("([c,i])=>imResolve(c,i,'keep')",['c1',e]);m0=len(M.marks)
    inject(rr,'one');A.wait_for_timeout(1500)
    chk('O5 re-delivery of the revision you already dismissed (for example after a failed acknowledgement) does not reopen it: no new conflict, workout unchanged, acknowledged',IMC()==0 and json.dumps(S('o5'),sort_keys=True)==ref and len(M.marks)>m0,(IMC(),len(M.marks)-m0))
    # a newer revision accepted later than a dismissed one still works normally
    ref=base('o6');rev('o6',CONFL());e=ev("db.clients[0].imc[0].id");ev("([c,i])=>imResolve(c,i,'keep')",['c1',e]);rev('o6',COMPAT(160));a=S('o6')
    chk('O6 a genuinely NEWER compatible revision after the dismissal is still accepted and merged (160 lb, tag kept)',a['ex'][0]['sl'][0]['w']=='160' and a['ex'][0].get('v')=='low-bar' and a['ex'][0].get('tg') and IMC()==0,a['ex'][0])
    # ======== 2. unacknowledged items stay pending ========
    clean();M.failmark=1;newlog('p1',[X('Bench Press',100,5)]);r1=row('p1')
    L=inject(r1,'one');t=TOASTS()
    chk('P1 clgOne with a failed cloud acknowledgement: the workout IS saved (once) but the item stays in the pending list',nS('p1')==1 and 'p1' in L and imp('p1') is None and not doneM(),(nS('p1'),L,doneM()))
    chk('P2 ... and the message is accurate: saved on this device, NOT confirmed to the cloud, kept for retry (no "Imported into")',('not confirmed' in t.lower() or 'could not be confirmed' in t.lower()) and 'Imported into' not in t,t)
    M.failmark=0;L=inject(row('p1'),'one');t=TOASTS()
    chk('P3 retry once the cloud works: acknowledged, removed, no duplicate workout, no second "Imported" claim',nS('p1')==1 and not L and imp('p1') and len(doneM())==1,(nS('p1'),L,doneM()))
    clean();M.failmark=1;newlog('p2',[X('Bench Press',100,5)]);newlog('p3',[X('Bench Press',105,5)]);rs=[row('p2'),row('p3')]
    L=ev("async(rs)=>{CLG.list=rs.map(r=>({...r,again:false}));await clgAll();return CLG.list.map(x=>x.id)}",rs);t=TOASTS()
    chk('P4 import-all with the cloud acknowledgement failing: both saved once, BOTH kept pending, the message discloses that 2 were not confirmed (does not claim success)',nS('p2')==1 and nS('p3')==1 and sorted(L)==['p2','p3'] and ('2' in t and 'not confirmed' in t.lower()) and 'Imported 2' not in t,(L,t))
    M.failmark=0;L=ev("async(rs)=>{CLG.list=rs.map(r=>({...r,again:false}));await clgAll();return CLG.list.map(x=>x.id)}",[row('p2'),row('p3')])
    chk('P5 retry: both acknowledged and removed, still exactly one copy of each',not L and nS('p2')==1 and nS('p3')==1 and imp('p2') and imp('p3'))
    # automatic path: unacknowledged items are retried quietly, not re-announced
    clean();M.failmark=1;newlog('p4',[X('Bench Press',100,5)]);fetch();t1=TOASTS();ev("document.querySelectorAll('.toast').forEach(e=>e.remove())")
    fetch();fetch();t2=TOASTS()
    chk('P6 automatic path: kept for retry, saved once; later retries do not announce it again as a new workout',nS('p4')==1 and 'p4' in pend() and 'new workout' not in t2.lower(),(t1,t2))
    M.failmark=0;fetch();chk('P7 acknowledged on recovery, still one copy',nS('p4')==1 and imp('p4') and 'p4' not in pend())
    # ======== 3. a newer revision between fetch and acknowledgement ========
    def late(lid,w,chain=None):
        def f(r):
            r['data']={'v':2,'s':{'id':lid,'date':D(3),'name':'W','fin':True,'ex':[X('Bench Press',w,6)]}};TICK[0]+=1;r['updated_at']=iso(TICK[0]+2)
            if chain:M.race[lid]=chain
        return f
    for cas in [1]:
        M.cas=cas;tag='cas' if cas else 'legacy'
        clean();newlog('r1',[X('Bench Press',100,5)]);M.race['r1']=late('r1',120);fetch();w=S('r1')['ex'][0]['sl'][0]['w'] if S('r1') else None
        chk('R1[%s] automatic: a client revision that lands between the trainer\'s fetch and the acknowledgement is imported, not lost (120 lb)'%tag,nS('r1')==1 and w=='120',w)
        fetch();chk('R2[%s] ... acknowledged, nothing pending, a further sync changes nothing'%tag,imp('r1') and not pend() and nS('r1')==1 and S('r1')['ex'][0]['sl'][0]['w']=='120')
        clean();newlog('r2',[X('Bench Press',100,5)]);M.race['r2']=late('r2',125);inject(row('r2'),'one');A.wait_for_timeout(1200)
        chk('R3[%s] individual import: same protection (125 lb)'%tag,nS('r2')==1 and S('r2')['ex'][0]['sl'][0]['w']=='125' and not pend(),(S('r2') or {}).get('ex'))
        clean();newlog('r3',[X('Bench Press',100,5)]);newlog('r4',[X('Bench Press',101,5)]);M.race['r3']=late('r3',130);rs=[row('r3'),row('r4')]
        ev("async(rs)=>{CLG.list=rs.map(r=>({...r,again:false}));await clgAll()}",rs);A.wait_for_timeout(1200)
        chk('R4[%s] bulk import: the raced workout ends with the newer revision (130 lb), the other is unaffected, none pending'%tag,S('r3')['ex'][0]['sl'][0]['w']=='130' and S('r4')['ex'][0]['sl'][0]['w']=='101' and nS('r3')==1 and not pend())
        clean();newlog('r5',[X('Bench Press',100,5)]);M.race['r5']=late('r5',140,chain=late('r5',150));fetch()
        chk('R5[%s] two further revisions land during successive acknowledgements: the final one (150 lb) wins'%tag,nS('r5')==1 and S('r5')['ex'][0]['sl'][0]['w']=='150',(S('r5') or {}).get('ex'))
    M.cas=1
    # a race on a workout whose update conflicts: held, not lost
    ref=base('r7');M.race['r7']=late('r7',170);rev('r7',CONFL());
    chk('R8 a conflicting revision is also protected: the later revision is imported (merged or held), never skipped',S('r7') is not None and (ev("db.clients[0].imc.length")>=1 or S('r7')['ex'][0]['sl'][0]['w']=='170') and imp('r7'),(IMC(),))
    chk('Z0 no page errors',not errs,errs[:3])
    clean();b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
