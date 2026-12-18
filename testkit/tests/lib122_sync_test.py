"""Library 1.2.2: prescription vs performance through the real trainer -> client -> trainer path (mocked Supabase),
and what a re-imported client workout may and may not overwrite on the trainer's side."""
import sys,json,datetime
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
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
    # ======== 1. a client-created workout: prescribed vs performed, end to end ========
    ev("(id)=>{shClose();view={t:'client',id,tab:'train'};R();invS()}",'c1');A.wait_for_timeout(1000)
    A.click("button:has-text('Share program with client'),button:has-text('Share latest changes')");A.wait_for_timeout(300);A.click("button:has-text('Share now')");A.wait_for_timeout(1200)
    pub={e['n']:e for e in M.calls[-1]['p_items'][0]['exercises']}
    chk('E1 the published program says Bench Press has no variation (no v key) and Squat High bar',('v' not in pub['Bench Press']) and pub['Squat'].get('v')=='high-bar',pub)
    C=newpage(B+'client/index.html');C.evaluate("localStorage.setItem('tlc_inv','ct')");C.reload();C.wait_for_timeout(600)
    C.fill('#em','qian@x.com');C.fill('#pw','qianpass12');C.click('button.pr');C.wait_for_timeout(3500);C.evaluate("setTab('train')");C.wait_for_timeout(1500)
    C.click("button.stc:has-text('Push')");C.wait_for_timeout(900)
    s0=C.evaluate("db.clients[0].sessions.at(-1)");got={e['n']:(e.get('v'),e.get('pv')) for e in s0['ex']}
    chk('E2 client-created workout: Bench Press records an explicit empty prescription (pv empty), Squat pv = v = high-bar',got=={'Bench Press':(None,''),'Squat':('high-bar','high-bar')},got)
    C.evaluate("""(id)=>{const c=db.clients[0],s=c.sessions.find(x=>x.id==id);s.ex.forEach(e=>{e.sl.forEach(x=>{if(!x.wu){x.d=true}})});
      s.ex.find(e=>e.n=='Bench Press').v='paused';delete s.ex.find(e=>e.n=='Squat').v;s.ex.forEach(sy);s.fin=true;sv()}""",s0['id']);C.wait_for_timeout(3800)
    lg=list(M.logs.values())
    d=lg[0]['data']['s']['ex'];sx={e['n']:(e.get('v'),e.get('pv')) for e in d}
    chk('E3 the upload keeps both fields independently: Bench (paused performed, none prescribed), Squat (unspecified performed, high-bar prescribed)',sx=={'Bench Press':('paused',''),'Squat':(None,'high-bar')},sx)
    ev("clgFetch()");A.wait_for_timeout(2800)
    s=ev("db.clients[0].sessions.find(x=>x.id=='cl_%s')"%lg[0]['id'])
    chk('E4 the trainer\'s copy has the same pair for every exercise (nothing lost or swapped in the import)',s and {e['n']:(e.get('v'),e.get('pv')) for e in s['ex']}==sx,s and [(e['n'],e.get('v'),e.get('pv')) for e in s['ex']])
    tg=ev("(()=>{const c=db.clients[0],s=c.sessions.find(x=>x.id=='cl_%s');return s.ex.map(e=>{const t=pfTgt(c,s,e);return[e.n,t&&t.diff,t&&t.pv,t&&t.w]})})()"%lg[0]['id'])
    chk('E5 trainer view: both are flagged as "different from the prescription" with the ORIGINAL prescription kept (Bench none/100 lb, Squat high-bar/200 lb); no weight comparison is made',sorted(tg)==sorted([['Bench Press',True,'',100],['Squat',True,'high-bar',200]]),tg)
    ev("(()=>{const c=db.clients[0],s=c.sessions.find(x=>x.id=='cl_%s');s.ex[0].sl.forEach(x=>{x.w='115';x.r='5'});s.ex[1].sl.forEach(x=>{x.w='90';x.r='5'});sv()})()"%lg[0]['id'])
    st=ev("(()=>{const c=db.clients[0];return[pfExs(c,'Bench Press','paused').sess.length,pfExs(c,'Bench Press','').sess.length,pfExs(c,'Squat','').sess.length,pfExs(c,'Squat','high-bar').sess.length]})()")
    chk('E6 performance lives in the stream actually performed (Bench·Paused 1, Bench·none 0, Squat·unspecified 1, Squat·High bar 0) so nothing is compared against the prescription\'s stream',st==[1,0,1,0],st)
    # a workout the trainer creates for the client in the trainer's app
    ev("(()=>{view={t:'client',id:'c1',tab:'train'};R();startP(0)})()");A.wait_for_timeout(400)
    ts=ev("db.clients[0].sessions.at(-1)");tgot={e['n']:(e.get('v'),e.get('pv')) for e in ts['ex']}
    chk('E7 trainer-created workout for the client: same rules (Bench pv empty, Squat high-bar / high-bar)',tgot=={'Bench Press':(None,''),'Squat':('high-bar','high-bar')},tgot)
    ev("(()=>{vSet('%s',0,'paused');vSet('%s',1,'paused')})()"%(ts['id'],ts['id']));ts=ev("db.clients[0].sessions.at(-1)")
    chk('E8 switching performed variations in the trainer\'s app leaves the prescription alone',{e['n']:(e.get('v'),e.get('pv')) for e in ts['ex']}=={'Bench Press':('paused',''),'Squat':('paused','high-bar')})
    ev("(()=>{const c=db.clients[0];c.sessions=c.sessions.filter(s=>s.id.startsWith('cl_')===false);sv()})()")
    # ======== 2. re-importing a client workout ========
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
    ev("(()=>{const c=db.clients[0];c.sessions=[];c.imc=[];pref.exmig=[];pref.vtag=[];sv()})()")
    # --- trainer tag survives
    setlog('g1',[X('Squat',150,5),X('Bench Press',100,5)]);refetch();s=S('g1')
    chk('S0 first import: the workout arrives and remembers what the client sent (import fingerprint)',s and s['ex'][0]['w']=='150' and s['cl'].get('ih'),s and s.get('cl'))
    ev("vtOpen('c1','Squat');vtSet('v','low-bar');vtBulk('all');vtApply(vtChosen(),'Squat','low-bar','Low bar')");before=S('g1')
    chk('S1 the trainer tags the Squat record as Low bar',before['ex'][0].get('v')=='low-bar' and before['ex'][0].get('tg'))
    refetch();aft=S('g1');chk('S2 re-importing the identical workout changes nothing (tag, stamp, everything identical)',aft==before and IMC()==0,aft)
    setlog('g1',[X('Squat',155,5),X('Bench Press',105,5)]);refetch();aft=S('g1')
    chk('S3 the client corrects the weights: new sets are applied AND the trainer\'s tag is kept (record identity is certain)',aft['ex'][0]['w']=='155' and aft['ex'][0].get('v')=='low-bar' and aft['ex'][0].get('tg')==before['ex'][0]['tg'] and aft['ex'][1]['w']=='105' and IMC()==0,aft['ex'][0])
    setlog('g1',[X('Squat',160,5,v='paused'),X('Bench Press',105,5)]);refetch();aft2=S('g1')
    chk('S4 the client now says Squat was Paused although the trainer tagged it Low bar: ambiguous, so NOTHING is overwritten, it is reported and the client\'s version is kept for review',aft2==aft and IMC()==1 and 'tagged' in ev("db.clients[0].imc[0].why") and ev("db.clients[0].imc[0].s.ex[0].v")=='paused' and ev("db.clients[0].imc[0].s.ex[0].w")=='160',(IMC(),ev("db.clients[0].imc")))
    ev("db.clients[0].imc=[]");ev("vtUndo(pref.vtag.at(-1).id)")
    # --- trainer's own edit survives
    setlog('g2',[X('Pullup',0,8),X('Bench Press',100,5)]);refetch();ev("db.clients[0].sessions.find(x=>x.id=='cl_g2').ex[1].sl.forEach(x=>x.w='999');sv()");e0=S('g2')
    refetch();chk('S6 identical re-import after the trainer edited a set: the edit is kept (999 lb)',S('g2')['ex'][1]['sl'][0]['w']=='999' and IMC()==0)
    setlog('g2',[X('Pullup',0,9),X('Bench Press',100,5)]);refetch()
    chk('S7 the client changed the workout AND the trainer had edited it: not overwritten, reported (999 lb still there, 9 reps only in the kept copy)',S('g2')['ex'][1]['sl'][0]['w']=='999' and S('g2')['ex'][0]['sl'][0]['r']=='8' and IMC()==1 and 'changed this workout' in ev("db.clients[0].imc[0].why") and ev("db.clients[0].imc[0].s.ex[0].sl[0].r")=='9',ev("db.clients[0].imc"))
    ev("db.clients[0].imc=[]")
    # --- library update (migration) metadata survives
    setlog('g3',[X('Hb Squat',150,5),X('Pullup',0,8)]);refetch();ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");m0=S('g3')
    chk('S8 setup: the library update renamed Hb Squat to Squat, stamped it, and gave it the High bar label',m0['ex'][0]['n']=='Squat' and m0['ex'][0].get('mg') and m0['ex'][0].get('v')=='high-bar',m0['ex'][0])
    refetch();chk('S9 identical re-import after the library update: unchanged (name, stamp and label kept)',S('g3')==m0)
    setlog('g3',[X('Hb Squat',155,5),X('Pullup',0,8)]);refetch();m1=S('g3')
    chk('S10 corrected weights arrive; the merged name, the stamp and the High bar label stay (identity certain through the stamp)',m1['ex'][0]['w']=='155' and m1['ex'][0]['n']=='Squat' and m1['ex'][0].get('mg')==m0['ex'][0]['mg'] and m1['ex'][0].get('v')=='high-bar' and IMC()==0,m1['ex'][0])
    setlog('g3',[X('Hb Squat',155,5,v='low-bar'),X('Pullup',0,8)]);refetch()
    chk('S11 the client now labels that record Low bar but the library update already labelled it High bar: conflict reported, record unchanged',S('g3')==m1 and IMC()==1,ev("db.clients[0].imc"))
    ev("db.clients[0].imc=[]")
    setlog('g3',[X('Pullup',0,8),X('Hb Squat',155,5)]);refetch()
    chk('S12 the client reorders its exercises: the stamped record cannot be matched by position, so it is reported and the trainer\'s copy is untouched',S('g3')==m1 and IMC()==1 and 'cannot be matched' in ev("db.clients[0].imc[0].why"),ev("db.clients[0].imc"))
    ev("db.clients[0].imc=[]")
    setlog('g3',[X('Hb Squat',155,5),X('Pullup',0,8),X('Dip',0,8)]);refetch()
    chk('S13 the client adds an exercise: structure differs, so reported, nothing overwritten',S('g3')==m1 and IMC()==1,ev("db.clients[0].imc"))
    ev("db.clients[0].imc=[]")
    # --- older imports (no fingerprint) behave as in 1.2.1 when nothing was assigned
    setlog('g4',[X('Pullup',0,8),X('Bench Press',100,5)]);refetch();ev("delete db.clients[0].sessions.find(x=>x.id=='cl_g4').cl.ih;sv()")
    setlog('g4',[X('Pullup',0,10),X('Bench Press',100,5)]);refetch()
    chk('S14 a workout imported before 1.2.2 (no fingerprint) with nothing assigned is replaced by the corrected one, as before',S('g4')['ex'][0]['sl'][0]['r']=='10' and S('g4')['cl'].get('ih') and IMC()==0)
    setlog('g5',[X('Squat',150,5),X('Bench Press',100,5)]);refetch();ev("delete db.clients[0].sessions.find(x=>x.id=='cl_g5').cl.ih;sv()");ev("vtOpen('c1','Squat');vtSet('v','low-bar');vtBulk('all');vtApply(vtChosen().filter(r=>r.s.id=='cl_g5'),'Squat','low-bar','Low bar')")
    setlog('g5',[X('Squat',152,5),X('Bench Press',100,5)]);refetch()
    chk('S15 an older import that has a tag: still merged safely (tag kept, new weight applied) because identity is certain',S('g5')['ex'][0]['w']=='152' and S('g5')['ex'][0].get('v')=='low-bar' and S('g5')['ex'][0].get('tg') and IMC()==0,S('g5')['ex'][0])
    # --- survives a restart: no false conflict from how the data is stored
    A.reload();A.wait_for_timeout(1800);ev=A.evaluate
    before=S('g3');setlog('g3',[X('Hb Squat',155,5),X('Pullup',0,8)]);refetch()
    chk('S16 after closing and reopening the app, the identical re-import is still recognised as unchanged (no false conflict)',S('g3')==before and IMC()==0,IMC())
    setlog('g3',[X('Hb Squat',156,5),X('Pullup',0,8)]);refetch()
    chk('S17 and after the restart a real correction still merges cleanly',S('g3')['ex'][0]['w']=='156' and S('g3')['ex'][0]['mg']==m0['ex'][0]['mg'] and IMC()==0,S('g3')['ex'][0])
    chk('E0 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
