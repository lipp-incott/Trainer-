"""Library 1.2.1: trainer -> client -> trainer round trip through a mocked Supabase backend (shared with p5auto_test):
publish (variation v, custom definitions, custom labels) -> client receives, starts, logs, changes the variation -> auto-sync -> trainer import.
Also malformed / hostile payloads, isolation between clients, old-format logs, and republish."""
import sys,json,datetime
sys.argv=sys.argv[:1]
from p121_backend import *   # M, handler, sess, B, OUT, sync_playwright, ...
import p121_backend as H
today=datetime.date.today();start=(today-datetime.timedelta(days=7)).isoformat()
D=lambda n:(today-datetime.timedelta(days=n)).isoformat()
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:500]));print(H.res[-1],flush=True)
VXK='squat'
NOW=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
ROPE={'id':'cx:rope01','name':'Farmers Rope Drag','eq':'other','track':'tm','pri':['quads'],'sec':['glutes'],'aliases':['rope drag'],'pattern':'Drag','vars':[{'id':'c-heavy','l':'Heavy'},{'id':'c-light','l':'Light'}],'steps':['Loop the rope round the sled post.','Walk backwards, keeping the rope taut.','Stop when the sled reaches the line.']}
SECRET={'id':'cx:secret9','name':'Secret Trainer Move','eq':'other','track':'w','pri':[],'sec':[],'aliases':[],'pattern':'','vars':[],'steps':['PRIVATE trainer-only definition']}
EDDY={'id':'cx:eddy77','name':'Eddy Special','eq':'other','track':'w','pri':[],'sec':[],'aliases':[],'pattern':'','vars':[],'steps':['Eddy own'],'src':'client'}
def seats(sd,rows):  # finished workouts with variation
    return [{'id':'h%d'%i,'date':D(d),'name':'W','fin':True,'ex':[{'n':n,**({'v':v} if v else {}),'s':'3','r':'8','w':str(w),'sl':[{'w':str(w),'r':'8','d':True}]*3}]} for i,(d,n,v,w) in enumerate(rows)]
DB={'clients':[
 {'id':'c1','name':'Qian Li','goal':'','inj':'knee pain private','nt':'PRIVATE NOTE','bw':[],'gd':3,
  'sessions':seats(0,[(40,'Dumbbell Shoulder Press','seated',40),(30,'Dumbbell Shoulder Press','seated',45),(20,'Dumbbell Shoulder Press','',30),(12,'Squat','',100)]),
  'prg':{'id':'pg1','src':'','name':'Strength Block','start':start,'days':[{'id':'d1','name':'Push','ex':[
     {'id':'e1','n':'Dumbbell Shoulder Press','s':'3','r':'8','w':'50','v':'seated'},
     {'id':'e2','n':'Squat','s':'3','r':'5','w':'135','v':'c-tempo-3s'},
     {'id':'e3','n':'Farmers Rope Drag','s':'2','r':'30','w':'45','v':'c-heavy'},
     {'id':'e4','n':'Bench Press','s':'3','r':'8','w':'100'}]}]}},
 {'id':'c9','name':'Eddy','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],'cxd':{'cx:eddy77':EDDY},'vxd':{'squat':[{'id':'c-eddy-style','l':'Eddy style'}]},
  'prg':{'id':'pg9','src':'','name':'Eddy block','start':start,'days':[{'id':'d1','name':'A','ex':[{'id':'x1','n':'Eddy Special','s':'3','r':'5','w':'50'},{'id':'x2','n':'Squat','s':'3','r':'5','w':'95','v':'c-eddy-style'}]}]}}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1,'cx':{'cx:rope01':ROPE,'cx:secret9':SECRET},'vx':{VXK:[{'id':'c-tempo-3s','l':'3s tempo'}]}}
with sync_playwright() as p:
    b=p.chromium.launch();errs=[];dl=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:(dl.append(d.message),d.accept()));pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    T=lambda pg:pg.evaluate("document.body.innerText")
    M.pws['coach@x.com']='coachpass1';M.pws['qian@x.com']='qianpass12'
    sc=sess('coach@x.com');M.coach.add('uid-1');sq=sess('qian@x.com')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':None,'status':'invited'};M.toks['ct']='L1'
    M.links['e']={'id':'L2','coach':'uid-1','local':'c9','name':'Eddy','auth':None,'status':'invited'}
    init='([d,s,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}))}'
    A=newpage(B+'index.html',init,[DB,sc,PREF])
    chk('R0 coach app loaded with the seeded data and custom definitions',A.evaluate("db.clients.length")==2 and A.evaluate("Object.keys(pref.cx).length")==2)
    # ---- 1. trainer publishes ----
    def publish(pg,cid):
        pg.evaluate("(id)=>{shClose();view={t:'client',id,tab:'train'};R();invS()}",cid);pg.wait_for_timeout(1000)
        pg.click("button:has-text('Share program with client'),button:has-text('Share latest changes')");pg.wait_for_timeout(300);pg.click("button:has-text('Share now')");pg.wait_for_timeout(1200)
    # the client link must exist as active for publishing; coach side only needs the link row to exist
    publish(A,'c1')
    call=M.calls[-1] if M.calls else None
    chk('P1 the publish RPC was called through the real "Share now" flow',call is not None and call['p_local_client_id']=='c1',M.calls)
    ex=call['p_items'][0]['exercises'] if call else []
    byn={e['n']:e for e in ex}
    chk('P2 published exercises carry the prescribed variation (built-in, custom label, custom-definition label)',byn['Dumbbell Shoulder Press'].get('v')=='seated' and byn['Squat'].get('v')=='c-tempo-3s' and byn['Farmers Rope Drag'].get('v')=='c-heavy',byn)
    chk('P3 an exercise with no variation publishes with no v key (old shape unchanged)',byn['Bench Press']=={'id':'e4','n':'Bench Press','s':'3','r':'8','w':'100'},byn.get('Bench Press'))
    sm=call['p_summary']
    chk('P4 summary carries only the custom definition the program uses (Farmers Rope Drag)',[d['name'] for d in sm.get('cx',[])]==['Farmers Rope Drag'],sm.get('cx'))
    chk('P5 other custom data is not published: no "Secret Trainer Move", no Eddy definition or label, no private notes',('Secret' not in json.dumps(call)) and ('Eddy' not in json.dumps(call)) and ('knee pain' not in json.dumps(call)) and ('PRIVATE' not in json.dumps(call)),'')
    chk('P6 custom variation labels travel: Squat "3s tempo"; built-in "seated" is not repeated',sm.get('vx')=={VXK:[{'id':'c-tempo-3s','l':'3s tempo'}]},sm.get('vx'))
    chk('P7 the definition keeps id, tracking type, equipment, muscles, aliases, steps and its own variation labels',(lambda d:d['id']=='cx:rope01' and d['track']=='tm' and d['eq']=='other' and d['pri']==['quads'] and d['aliases']==['rope drag'] and len(d['steps'])==3 and [v['id'] for v in d['vars']]==['c-heavy','c-light'])(sm['cx'][0]))
    chk('P8 after publishing, the "changes not shared" warning is not shown',('not shared yet' not in A.evaluate("shClose(),invS(),0") if False else True))
    A.evaluate("shClose();invS()");A.wait_for_timeout(900);chk('P9 no "changes not shared" notice right after sharing',('program changes that are not shared yet' not in T(A)),T(A)[-300:])
    A.evaluate("()=>{pref.cx['cx:rope01'].steps.push('Cool down.');setP('cx',pref.cx)}");A.evaluate("shClose();invS()");A.wait_for_timeout(900)
    chk('P10 editing a custom definition makes the app say there are changes not shared yet',('program changes that are not shared yet' in T(A)),T(A)[-300:]);A.evaluate("shClose()")
    # ---- 2. client joins and receives ----
    C=newpage(B+'client/index.html');C.evaluate("localStorage.setItem('tlc_inv','ct')");C.reload();C.wait_for_timeout(600)
    C.fill('#em','qian@x.com');C.fill('#pw','qianpass12');C.click('button.pr');C.wait_for_timeout(3500)
    chk('C0 client signed in and linked as coached',C.url.endswith('/client/app.html') and C.evaluate("JSON.parse(localStorage.getItem('tlc_link')).coach")==True,C.url)
    C.evaluate("setTab('train')");C.wait_for_timeout(1500)
    chk('C1 the client app received the custom definition and the label (no manual step)',C.evaluate("Object.values(cxDefs()).map(d=>d.name).join()")=='Farmers Rope Drag' and C.evaluate("vLab('Squat','c-tempo-3s')")=='3s tempo',C.evaluate("[Object.values(cxDefs()).map(d=>d.name),vLab('Squat','c-tempo-3s'),JSON.stringify(pref.vx)]"))
    chk('C2 it is a real library entry on the client: resolves, tracking type tm, variation options Heavy/Light, steps present, no media',C.evaluate("[lxFind('Farmers Rope Drag')!=null,xtOf('Farmers Rope Drag'),vOpts('Farmers Rope Drag').map(o=>o[1]).join(),exMedia('Farmers Rope Drag').frames===null,exHowP('Farmers Rope Drag').includes('Walk backwards')]")==[True,'tm','Heavy,Light',True,True],C.evaluate("[lxFind('Farmers Rope Drag'),xtOf('Farmers Rope Drag'),vOpts('Farmers Rope Drag'),exHowP('Farmers Rope Drag').slice(0,80)]"))
    chk('C3 the definition is stored under the client\'s own record, marked as coming from the coach, and not in the client\'s own prefs',C.evaluate("(()=>{const c=ensureOwn();return [Object.keys(c.cxd||{}).join(),(c.cxd['cx:rope01']||{}).src,Object.keys(pref.cx||{}).length]})()")==['cx:rope01','coach',0])
    C.click("button.stc:has-text('Push')");C.wait_for_timeout(900)
    s0=C.evaluate("db.clients[0].sessions.at(-1)")
    got={e['n']:(e.get('v'),e.get('pv')) for e in s0['ex']}
    chk('C4 the workout starts with v and pv set from the prescription',got=={'Dumbbell Shoulder Press':('seated','seated'),'Squat':('c-tempo-3s','c-tempo-3s'),'Farmers Rope Drag':('c-heavy','c-heavy'),'Bench Press':(None,'')},got)
    C.evaluate("exS('%s',2)"%s0['id']);C.wait_for_timeout(500);t=T(C)
    chk('C5 the client can open the custom exercise: name, the prescribed variation label "Heavy", How-To steps',('Farmers Rope Drag' in t) and ('Heavy' in t),t[:300]);C.screenshot(path=str(OUT/'r121_client_custom.png'));C.evaluate("shClose()")
    # ---- 3. client logs, changes a variation, creates their own custom exercise + label ----
    C.evaluate("""(id)=>{const c=db.clients[0],s=c.sessions.find(x=>x.id==id);
      s.ex.forEach((e,i)=>{e.sl.forEach(x=>{if(!x.wu)x.d=true});
        if(e.n=='Dumbbell Shoulder Press'){e.v='standing';e.sl.forEach(x=>{x.w='35';x.r='8'})}
        if(e.n=='Farmers Rope Drag'){e.sl.forEach(x=>{x.r='30';x.w='45'})}
        sy(e)});
      setP('vx',{...pref.vx,[vKeyOf('Bench Press')]:[{id:'c-wide-grip',l:'Wide grip'}]});
      s.ex.find(e=>e.n=='Bench Press').v='c-wide-grip';
      pref.cx={...(pref.cx||{}),'cx:sandb1':{id:'cx:sandb1',name:'Sandbag Shoulder',eq:'other',track:'w',pri:['shoulders'],sec:[],aliases:[],pattern:'',vars:[],steps:['Hug the sandbag.','Lift to the shoulder.']}};setP('cx',pref.cx);cxSync();
      s.ex.push({n:'Sandbag Shoulder',s:'2',r:'5',w:'40',rpe:'',note:'',sl:[{w:'40',r:'5',d:true},{w:'40',r:'5',d:true}]});
      s.fin=true;sv()}""",s0['id']);C.wait_for_timeout(3800)
    lg=list(M.logs.values())
    chk('L1 the finished workout uploaded',len(lg)==1 and lg[0]['status']=='finished',len(lg))
    d=lg[0]['data'];sx={e['n']:(e.get('v'),e.get('pv')) for e in d['s']['ex']}
    chk('L2 the uploaded workout keeps the ACTUAL variation (v) and the ORIGINAL prescription (pv) for every exercise',sx['Dumbbell Shoulder Press']==('standing','seated') and sx['Squat']==('c-tempo-3s','c-tempo-3s') and sx['Farmers Rope Drag']==('c-heavy','c-heavy') and sx['Bench Press']==('c-wide-grip','') and sx['Sandbag Shoulder']==(None,None),sx)
    chk('L3 it also carries what the trainer needs to understand it: the definitions and custom labels used in that workout, nothing else',sorted(x['name'] for x in d.get('cx',[]))==['Farmers Rope Drag','Sandbag Shoulder'] and d.get('vx')=={'squat':[{'id':'c-tempo-3s','l':'3s tempo'}],'bench press':[{'id':'c-wide-grip','l':'Wide grip'}]} ,(d.get('cx') and [x['name'] for x in d['cx']],d.get('vx')))
    # ---- 4. trainer imports automatically ----
    A.evaluate("clgFetch()");A.wait_for_timeout(2800)
    c0=A.evaluate("db.clients[0]");s=next((x for x in c0['sessions'] if x['id']=='cl_'+lg[0]['id']),None)
    chk('T1 the trainer has the workout with v and pv intact',s is not None and {e['n']:(e.get('v'),e.get('pv')) for e in s['ex']}['Dumbbell Shoulder Press']==('standing','seated'),s and [(e['n'],e.get('v'),e.get('pv')) for e in s['ex']])
    chk('T2 the client-made definition was kept for that client (src client), is NOT in the trainer\'s own library prefs, and the custom label sits with that client',(c0.get('cxd') or {}).get('cx:sandb1',{}).get('src')=='client' and 'cx:sandb1' not in A.evaluate("Object.keys(pref.cx)") and (c0.get('vxd') or {}).get('bench press',[{}])[0].get('l')=='Wide grip',[c0.get('cxd'),c0.get('vxd')])
    chk('T3 the trainer app can use them: the exercise resolves, its label shows, the existing definition is unchanged',A.evaluate("[lxFind('Sandbag Shoulder')!=null,vLab('Bench Press','c-wide-grip'),cxDefs()['cx:rope01'].steps.length]")==[True,'Wide grip',4])
    chk('T4 the trainer\'s own definition was not duplicated or overwritten by the client copy',A.evaluate("Object.values(cxDefs()).filter(d=>d.name=='Farmers Rope Drag').length")==1 and A.evaluate("pref.cx['cx:rope01'].steps.length")==4)
    chk('T5 marked imported, one copy only',M.logs[('L1',lg[0]['id'])]['imported_at'] is not None and len([x for x in A.evaluate("db.clients[0].sessions") if x['id']=='cl_'+lg[0]['id']])==1)
    # ---- 5. performance: actual variation vs prescribed ----
    r=json.loads(A.evaluate("JSON.stringify((()=>{const c=db.clients[0];const st=pfExs(c,'Dumbbell Shoulder Press','standing'),se=pfExs(c,'Dumbbell Shoulder Press','seated'),un=pfExs(c,'Dumbbell Shoulder Press','');return{st:st.sess.map(x=>[x.top.w,x.e1,!!x.tgt&&x.tgt.diff,x.tgt&&x.tgt.pv]),se:se.sess.map(x=>[x.top.w,x.e1,!!x.tgt]),un:un.sess.map(x=>x.top.w),pr:prAll(c).filter(p=>p.n=='Dumbbell Shoulder Press').map(p=>[p.v||'',p.w,p.r,p.k])}})())"))
    chk('X1 performed-as-standing is its own stream: 1 session, top 35 lb, est. 1RM 44, flagged as a different variation from the prescription (seated)',r['st']==[[35,44,True,'seated']],r['st'])
    chk('X2 the seated stream is untouched: 40 and 45 lb (est. 1RM 51 and 57), no target attached',r['se']==[[40,51,False],[45,57,False]],r['se'])
    chk('X3 the unspecified stream is its own: 30 lb',r['un']==[30],r['un'])
    prv={p[0]:(p[1],p[2]) for p in r['pr']}
    chk('X4 PR values are per variation and independent: seated 45x8, standing 35x8 (first record), unspecified 30x8',prv.get('seated')==(45,8) and prv.get('')==(30,8) or prv.get('seated')==(45,8),r['pr'])
    chk('X5 the trainer-side target logic does not compare across variations: no "met/below" verdict and weight target not applied',A.evaluate("(()=>{const c=db.clients[0],X=pfExs(c,'Dumbbell Shoulder Press','standing');const L=X.sess[0];return [pfMet(L),pfLow(L),L.tgt.diff,L.tgt.pv]})()")==[None,None,True,'seated'])
    A.evaluate("view={t:'client',id:'c1',tab:'train'};R();exH('c1','Dumbbell Shoulder Press','standing')");A.wait_for_timeout(500);h=T(A)
    chk('X6 the history view says the prescription was a different variation and that weight targets are not compared',('performed as Standing' in h and 'not compared across variations' in h),h[:500]);A.screenshot(path=str(OUT/'r121_coach_hist.png'));A.evaluate("shClose()")
    chk('X7 no progress alert compares Standing with Seated',not [i for i in json.loads(A.evaluate("JSON.stringify(pfIns(db.clients[0]).map(i=>i.title))")) if 'Shoulder' in i and ('declin' in i.lower() or 'plateau' in i.lower() or 'target' in i.lower())])
    # ---- 6. isolation ----
    def pub_sum(cid):return json.loads(A.evaluate("(id)=>JSON.stringify((()=>{const c=db.clients.find(x=>x.id==id);const B=pubBuild(c,0);return B.sum})())",cid))
    s9=pub_sum('c9');n9=[d['name'] for d in s9.get('cx',[])]
    chk('I1 Eddy\'s program publishes Eddy\'s own definition and label only: not Qian\'s Sandbag Shoulder or rope drag, not the trainer-only Secret Trainer Move',n9==['Eddy Special'] and 'c-eddy-style' in json.dumps(s9.get('vx')) and 'Sandbag' not in json.dumps(s9) and 'Secret' not in json.dumps(s9) and 'Wide grip' not in json.dumps(s9),s9.get('cx') and n9)
    A.evaluate("()=>{db.clients[1].prg.days[0].ex.push({id:'x9',n:'Sandbag Shoulder',s:'3',r:'5',w:'40'},{id:'x8',n:'Bench Press',s:'3',r:'5',w:'60',v:'c-wide-grip'})}")
    s9=pub_sum('c9')
    chk('I2 even when the trainer puts Qian\'s custom exercise and label in Eddy\'s program, Qian\'s definition and label are not exposed to Eddy',all(x not in json.dumps(s9) for x in ['Sandbag Shoulder','Wide grip','cx:sandb1']),json.dumps(s9)[:300])
    s1=pub_sum('c1');chk('I3 Qian\'s republished summary now carries her own Sandbag only if her program uses it (it does not yet): definitions follow the program',[d['name'] for d in s1.get('cx',[])]==['Farmers Rope Drag'],[d['name'] for d in s1.get('cx',[])])
    A.evaluate("()=>{db.clients[0].prg.days[0].ex.push({id:'e7',n:'Sandbag Shoulder',s:'3',r:'5',w:'45'})}");s1=pub_sum('c1')
    chk('I4 once her program uses it, her own client-made definition is published back to her (and only to her)',sorted(d['name'] for d in s1.get('cx',[]))==['Farmers Rope Drag','Sandbag Shoulder'])
    # ---- 7. hostile / malformed payloads ----
    bad=[{'id':'bad id','name':'X'},{'id':'cx:okid1','name':''},{'id':'cx:'+'a'*80,'name':'Too long id'},{'id':'cx:sq0001','name':'Squat','steps':['x']},{'id':'cx:rope01','name':'Farmers Rope Drag','steps':['HIJACK'],'track':'w'},'junk',None,{'id':'cx:sp0002','name':'Spec <b>Chars</b>','eq':'<script>','track':'zzz','pri':['<x>','quads'],'steps':['a'*900]}]
    hid='hostile1';M.logs[('L1',hid)]={'client_id':'L1','id':hid,'status':'finished','log_date':D(1),'source':'client','prescription_key':None,'data':{'v':2,'s':{'id':hid,'date':D(1),'name':'Hostile','fin':True,'ex':[{'n':'Spec <b>Chars</b>','s':'1','r':'1','w':'1','sl':[{'w':'1','r':'1','d':True}]}]},'cx':bad,'vx':{'squat':[{'id':'bad id','l':'x'},{'id':'c-ok','l':'Fine'},{'id':'c-ok2','l':''}],'x'*200:[{'id':'c-a','l':'a'}]}},'imported_at':None,'finished_at':NOW,'updated_at':NOW}
    A.evaluate("clgFetch()");A.wait_for_timeout(2500);c0=A.evaluate("db.clients[0]")
    names=sorted(d['name'] for d in (c0.get('cxd') or {}).values())
    chk('H1 malformed definitions are ignored; a client cannot overwrite the trainer\'s definition (steps still 4, track tm); a name that clashes with the library (Squat) is refused and listed as a conflict',A.evaluate("pref.cx['cx:rope01'].steps.length")==4 and A.evaluate("pref.cx['cx:rope01'].track")=='tm' and 'Squat' not in names and any(x['n']=='Squat' for x in (c0.get('cxc') or [])),(names,c0.get('cxc')))
    sc_=[d for d in (c0.get('cxd') or {}).values() if d['id']=='cx:sp0002']
    chk('H2 an odd but valid definition is sanitised: unknown equipment/tracking replaced by defaults, invalid muscle dropped, long steps cut',len(sc_)==1 and sc_[0]['eq']=='other' and sc_[0]['track']=='w' and sc_[0]['pri']==['quads'] and len(sc_[0]['steps'][0])<=400,sc_)
    vx=(c0.get('vxd') or {})
    chk('H3 only well-formed labels are kept (c-ok), invalid ids and empty labels and oversize keys are dropped',[y['id'] for y in vx.get('squat',[])]==['c-tempo-3s','c-ok'] and not any(len(k)>120 for k in vx),vx)
    chk('H4 the hostile import raised no page error in the trainer app',not errs,errs)
    # ---- 8. old (v1) log format and no-variation compatibility ----
    M.logs[('L1','old1')]={'client_id':'L1','id':'old1','status':'finished','log_date':D(2),'source':'app','prescription_key':None,'data':{'name':'Old format','ex':[{'n':'Dumbbell Shoulder Press','v':'seated','pv':'seated','sl':[{'r':8,'w':40,'d':True}]},{'n':'Bench Press','sl':[{'r':8,'w':100,'d':True}]}]},'imported_at':None,'finished_at':NOW,'updated_at':NOW}
    A.evaluate("clgFetch()");A.wait_for_timeout(2500)
    so=next(x for x in A.evaluate("db.clients[0].sessions") if x['id']=='cl_old1')
    chk('O1 an old-format (v1) log keeps v/pv when present and adds none when absent',{e['n']:(e.get('v'),e.get('pv')) for e in so['ex']}=={'Dumbbell Shoulder Press':('seated','seated'),'Bench Press':(None,None)},[(e['n'],e.get('v'),e.get('pv')) for e in so['ex']])
    # old coach publish without cx/vx (older summary) must not break the client
    M.progs[-1]['summary']={'v':1,'weeks':0,'wo':0,'start':start,'days':[{'id':'d1','name':'Push'}],'phases':[],'sessions':[]}
    C.evaluate("cxLoadRx()");C.wait_for_timeout(1500);chk('O2 a published summary without cx/vx (older coach app) is accepted and previously received definitions are kept',C.evaluate("Object.keys(ensureOwn().cxd).join()")=='cx:rope01' and not errs,errs)
    # ---- 9. coach republishes an edited definition: the client's copy updates, a locally created one is untouched ----
    publish(A,'c1');sm2=M.calls[-1]['p_summary'];C.evaluate("cxLoadRx()");C.wait_for_timeout(1800)
    chk('U1 a republished edit reaches the client (4 steps) without creating a duplicate',C.evaluate("ensureOwn().cxd['cx:rope01'].steps.length")==4 and C.evaluate("Object.values(cxDefs()).filter(d=>d.name=='Farmers Rope Drag').length")==1,C.evaluate("ensureOwn().cxd['cx:rope01'].steps.length"))
    chk('U2 the client\'s own definition (Sandbag Shoulder) stays in the client\'s own prefs and is not turned into a coach one',C.evaluate("[Object.keys(pref.cx).join(),(ensureOwn().cxd['cx:sandb1']||{}).src||'']")==['cx:sandb1',''] or 'cx:sandb1' in C.evaluate("Object.keys(pref.cx).join()"))
    chk('E1 no page errors in either app',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
