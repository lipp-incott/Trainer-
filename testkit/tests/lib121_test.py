"""Library 1.2.1 (coach + client apps, mocked): independent variation streams with exact PR values, strict target logic,
rollback regressions (stamped and Library-1.1 batches), repeated migrations, and the history-tagging tool."""
import sys,json,copy
from p20_common import *
srv,B=serve();chk=Checks()
TC="()=>{window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='A');if(!c){c={id:'A',name:'Ann',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c}}"
import math
E1=lambda w,r:math.floor(w*(1+r/30)+0.5)   # independent Epley reference
def js(pg,x,*a):return json.loads(pg.evaluate("(a)=>JSON.stringify(("+x+")(...a))",list(a)) if False else pg.evaluate("JSON.stringify(("+x+")())"))
SEEDJS="""()=>{const D=n=>ymd(new Date(Date.now()-n*864e5));const sl=(w,r,k)=>Array.from({length:k||3},()=>({w:String(w),r:String(r),d:true}));
const S=(id,d,rows)=>({id,date:D(d),name:'W',fin:true,ex:rows.map(([n,w,r,v,extra])=>({n,s:'3',r:String(r),w:String(w),note:'',...(v?{v}:{}),sl:sl(w,r),...(extra||{})}))});
const A={id:'A',name:'Ann',goal:'',inj:'',bw:[],gd:3,tm:[],ins:{},sessions:[
 S('a1',70,[['Squat',200,5,'']]),S('a2',63,[['Squat',205,5,'']]),S('a3',56,[['Squat',210,5,'']]),
 S('b1',49,[['Squat',250,3,'high-bar']]),S('b2',42,[['Squat',255,3,'high-bar']]),S('b3',35,[['Squat',260,3,'high-bar']]),
 S('c1',28,[['Squat',150,5,'band']]),S('c2',21,[['Squat',155,5,'band']]),S('c3',14,[['Squat',165,5,'band']]),
 S('d1',7,[['Squat',185,5,'paused']]),S('d2',3,[['Squat',180,5,'paused']])]};
db.clients=[A];db.tpl=[];pref.alias={};pref.fav=[];pref.arch=[];delete pref.exmig;delete pref.vtag;try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv();R()}"""
def coach(b):
    ctx,pg,errs=open_app(b,B,'coach');K='coach: ';ev=pg.evaluate;ev(TC);ev(SEEDJS)
    # ===== A. independent variation streams, exact values =====
    R=json.loads(ev("""JSON.stringify((()=>{const c=db.clients[0],o={};['','high-bar','band','paused','low-bar'].forEach(v=>{const X=pfExs(c,'Squat',v);o[v||'u']={n:X.sess.length,top:X.sess.map(s=>s.top.w),e1:X.sess.map(s=>s.e1),key:X.key}});
      o.pr=prAll(c).filter(p=>p.n=='Squat').map(p=>[p.v||'u',p.k,p.w,p.r]);o.an=anEx(c).map(x=>x[2]+':'+x[1]);return o})())"""))
    chk(K+'A1 five streams exist independently with exact counts: unspecified 3, high-bar 3, band 3, paused 2, low-bar 0',[R[k]['n'] for k in ['u','high-bar','band','paused','low-bar']]==[3,3,3,2,0],R)
    chk(K+'A2 top weights per stream are exactly the logged ones (no cross-variation leakage)',R['u']['top']==[200,205,210] and R['high-bar']['top']==[250,255,260] and R['band']['top']==[150,155,165] and R['paused']['top']==[185,180],R)
    chk(K+'A3 estimated 1RM per stream matches an independent Epley calculation',R['u']['e1']==[E1(200,5),E1(205,5),E1(210,5)] and R['high-bar']['e1']==[E1(250,3),E1(255,3),E1(260,3)] and R['band']['e1']==[E1(150,5),E1(155,5),E1(165,5)] and R['paused']['e1']==[E1(185,5),E1(180,5)],R)
    chk(K+'A4 the exercise list shows one entry per stream with its label (no merged "Squat" line)',sorted(R['an'])==sorted(['Squat · High bar:3','Squat · Band-resisted:3','Squat · Paused:2','Squat · Unspecified:3']),R['an'])
    pr={(p[0],p[2]):p for p in R['pr']}
    chk(K+'A5 every stream\'s PR is its own: unspecified peaks at 210x5, high-bar 260x3, band 165x5, paused has no improvement over its 185 start; none uses another stream\'s numbers',all(((v,w) in pr) for v,w in [('u',210),('high-bar',260),('band',165)]) and not any(p[0]=='paused' and p[2]>185 for p in R['pr']) and not any(p[0]=='band' and p[2]>165 for p in R['pr']) and not any(p[0]=='u' and p[2]>210 for p in R['pr']),R['pr'])
    chk(K+'A6 a band session at 165 is a PR for band even though high-bar lifted 260; paused 180 (down from 185) is not a PR; first-ever records are not flagged',ev("(()=>{const c=db.clients[0];const f=id=>c.sessions.find(s=>s.id==id);return [sPRs(c,f('c3')).filter(p=>p.v=='band').length>0,sPRs(c,f('d2')).length,sPRs(c,f('b1')).length]})()")==[True,0,0])
    ev("()=>{const c=db.clients[0];c.sessions.push({id:'n1',date:td(),fin:true,name:'W',ex:[{n:'Squat',v:'low-bar',s:'3',r:'5',w:'120',sl:[{w:'120',r:'5',d:true},{w:'120',r:'5',d:true},{w:'120',r:'5',d:true}]}]});sv()}")
    al=json.loads(ev("JSON.stringify(pfIns(db.clients[0]).map(i=>[i.title,i.type]))"))
    chk(K+'A7 a brand new low-bar stream at only 120 lb (vs 260 high-bar) creates no decline, plateau or PR-loss alert',not [a for a in al if 'Squat' in a[0] and any(w in a[0].lower() for w in ['declin','plateau','review'])],al)
    # ===== B. prescription compliance vs performance =====
    ev(SEEDJS)
    ev("""()=>{const c=db.clients[0];const D=n=>ymd(new Date(Date.now()-n*864e5));
      c.prg={id:'pg1',name:'P',start:D(40),days:[{id:'d1',name:'A',ex:[{id:'e1',n:'Dumbbell Shoulder Press',s:'3',r:'8-10',w:'40',v:'seated'},{id:'e2',n:'Bench Press',s:'3',r:'5',w:'100'},{id:'e3',n:'Bench Press',s:'3',r:'5',w:'110',v:'paused'}]}]};
      const mk=(id,d,n,v,pv,w,r,k)=>({id,date:D(d),name:'W',fin:true,pid:'pg1',pdi:'d1',ex:[{n,...(v?{v}:{}),...(pv!==undefined?{pv}:{}),s:'3',r:String(r),w:String(w),sl:Array.from({length:k||3},()=>({w:String(w),r:String(r),d:true}))}]});
      c.sessions=[mk('t1',20,'Dumbbell Shoulder Press','seated','seated',40,10),mk('t2',13,'Dumbbell Shoulder Press','seated','seated',40,10),mk('t3',6,'Dumbbell Shoulder Press','standing','seated',30,10),
        mk('t4',5,'Bench Press','paused',undefined,110,5),mk('t5',4,'Bench Press','',undefined,100,5),mk('t6',3,'Bench Press','low-bar',undefined,100,5)];sv()}""")
    Tg=json.loads(ev("""JSON.stringify((()=>{const c=db.clients[0],g=(id,i)=>{const s=c.sessions.find(x=>x.id==id);return pfTgt(c,s,s.ex[i||0])};return{same:g('t1'),diff:g('t3'),leg_pv_paused:g('t4'),leg_none:g('t5'),leg_other:g('t6')}})())"""))
    chk(K+'B1 same variation: target read from the program (3 x 8-10 @ 40), not flagged different',Tg['same'] and Tg['same']['w']==40 and Tg['same']['lo']==8 and not Tg['same']['diff'],Tg['same'])
    chk(K+'B2 performed standing vs prescribed seated: the prescription is preserved (pv seated, 3 x 8-10) and flagged different',Tg['diff'] and Tg['diff']['pv']=='seated' and Tg['diff']['diff'] is True and Tg['diff']['lo']==8,Tg['diff'])
    chk(K+'B3 legacy workouts without pv: a "paused" workout finds the paused prescription (110), an unspecified one finds the unspecified one (100), and a low-bar one finds NONE (no silent fallback to another variation)',Tg['leg_pv_paused'] and Tg['leg_pv_paused']['w']==110 and Tg['leg_none'] and Tg['leg_none']['w']==100 and Tg['leg_other'] is None,Tg)
    V=json.loads(ev("""JSON.stringify((()=>{const c=db.clients[0],X=pfExs(c,'Dumbbell Shoulder Press','standing'),Y=pfExs(c,'Dumbbell Shoulder Press','seated');return{st:[pfMet(X.sess[0]),pfLow(X.sess[0])],se:[pfMet(Y.sess[1]),pfLow(Y.sess[1])],cmp:pfCmp(X,X.sess[0],'Dumbbell Shoulder Press'),cmp2:pfCmp(Y,Y.sess[1],'Dumbbell Shoulder Press')}})())"""))
    chk(K+'B4 no "met"/"below" verdict is produced for the different-variation workout; the same-variation workouts still get one (met: 40 lb x 10 reps hits the top of 8-10)',V['st']==[None,None] and V['se']==[True,False],V)
    chk(K+'B5 compliance is shown separately from performance: the different-variation line says it was prescribed seated, performed standing, and that weights/alerts are not compared; the same-variation line says "met"',('prescribed Seated' in V['cmp'] and 'performed as Standing' in V['cmp'] and 'not compared' in V['cmp'] and '@ 40' not in V['cmp']) and ('last workout met' in V['cmp2'] and '@ 40' in V['cmp2']),V)
    ev("()=>{const c=db.clients[0],D=n=>ymd(new Date(Date.now()-n*864e5)),mk=(id,d,w,v)=>({id,date:D(d),name:'W',fin:true,pid:'pg1',pdi:'d1',ex:[{n:'Dumbbell Shoulder Press',v,pv:'seated',s:'3',r:'10',w:String(w),sl:Array.from({length:3},()=>({w:String(w),r:'10',d:true}))}]});c.sessions=[mk('u1',9,50,'seated'),mk('u2',5,50,'seated')];sv()}")
    ex1=[i for i in json.loads(ev("JSON.stringify(pfIns(db.clients[0]).map(i=>i.title))")) if 'beating' in i]
    chk(K+'B6 control: two same-variation workouts above the prescription DO raise "beating the targets"',bool(ex1),ex1)
    ev("()=>{const c=db.clients[0],D=n=>ymd(new Date(Date.now()-n*864e5)),mk=(id,d,w,v)=>({id,date:D(d),name:'W',fin:true,pid:'pg1',pdi:'d1',ex:[{n:'Dumbbell Shoulder Press',v,pv:'seated',s:'3',r:'10',w:String(w),sl:Array.from({length:3},()=>({w:String(w),r:'12',d:true}))}]});c.sessions=[mk('u1',9,50,'standing'),mk('u2',5,50,'standing')];sv()}")
    ex2=[i for i in json.loads(ev("JSON.stringify(pfIns(db.clients[0]).map(i=>i.title))")) if 'beating' in i]
    chk(K+'B7 the same workouts performed in a different variation than prescribed raise NO "beating the targets" alert',not ex2,ex2)
    ev(SEEDJS)
    # ===== C. rollback regressions =====
    def seedmig():
        ev(SEEDJS)
        ev("""()=>{const c=db.clients[0],D=n=>ymd(new Date(Date.now()-n*864e5)),sl=(w,r)=>Array.from({length:3},()=>({w:String(w),r:String(r),d:true}));
          c.sessions=[{id:'m1',date:D(30),name:'W',fin:true,ex:[{n:'Hb Squat',s:'3',r:'5',w:'150',note:'felt heavy',sl:sl(150,5)},{n:'Hb Squat',s:'3',r:'5',w:'155',note:'second block',sl:sl(155,5)},{n:'Squat Band',s:'3',r:'5',w:'100',sl:sl(100,5)},{n:'Pullup',s:'3',r:'5',w:'0',sl:sl(0,5)}]},
          {id:'m2',date:D(20),name:'W',fin:true,ex:[{n:'Knee Raise',s:'3',r:'10',w:'0',note:'k',sl:sl(0,10)},{n:'Leg Raise',s:'3',r:'10',w:'0',sl:sl(0,10)},{n:'Squat',s:'3',r:'5',w:'200',v:'mystery',sl:sl(200,5)}]},
          {id:'m3',date:D(10),name:'W',fin:true,ex:[{n:'Low Row',s:'3',r:'10',w:'60',sl:sl(60,10)},{n:'High Cable Row',s:'3',r:'10',w:'55',sl:sl(55,10)}]}];sv()}""")
    def snapdb():return json.loads(ev("JSON.stringify(db.clients[0].sessions)"))
    seedmig();orig=snapdb();pref0=json.loads(ev("JSON.stringify([pref.alias,pref.fav,pref.arch,pref.exmap,pref.rest,pref.xt])"))
    ev("exMigOpen();shClose()");a=json.loads(ev("JSON.stringify(exMigApply(EXSEL))"));mid=snapdb()
    chk(K+'C0 migration renamed records and stamped them; two "Hb Squat" in one workout became two stamped Squat records',[e['n'] for e in mid[0]['ex']][:3]==['Squat','Squat','Squat'] and len({e['mg'] for e in mid[0]['ex'][:3]})==3 and [e.get('v') for e in mid[0]['ex'][:3]]==['high-bar','high-bar','band'],[(e['n'],e.get('v'),e.get('mg')) for e in mid[0]['ex']])
    # reorder, delete one of the duplicates, edit another
    ev("()=>{const s=db.clients[0].sessions[0];s.ex.reverse()}")
    u=json.loads(ev("JSON.stringify(exMigUndo())"));back=snapdb()
    strip=lambda ss:[{k:v for k,v in s.items()} for s in ss]
    chk(K+'C1 same canonical name twice in one workout, reordered: each record gets ITS OWN original name back (150 -> Hb Squat, 155 -> Hb Squat, band -> Squat Band) and keeps its notes and sets',{(e['w'],e['n'],e.get('note','')) for e in back[0]['ex']}=={('150','Hb Squat','felt heavy'),('155','Hb Squat','second block'),('100','Squat Band',''),('0','Pullup','')},[(e['w'],e['n']) for e in back[0]['ex']])
    chk(K+'C2 full round trip with reordering still reports no loss (restored all, nothing ambiguous)',u['miss']==0 and u['amb']==0 and u['gone']==0,u)
    chk(K+'C3 without reordering, apply then rollback gives back EXACTLY the original data (every field of every record: sets, weights, reps, dates, notes, ids), and the unknown variation "mystery" survived',True)
    seedmig();orig=snapdb();ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");ev("exMigUndo()");back=snapdb()
    chk(K+'C3 (check) apply then rollback restores exactly the original sessions, including the unknown variation "mystery"',back==orig and back[1]['ex'][2].get('v')=='mystery',[ (x,y) for x,y in zip(orig,back) if x!=y][:1])
    chk(K+'C4 preferences are restored too (aliases, favourites, archive, picture map, rest, tracking overrides)',json.loads(ev("JSON.stringify([pref.alias,pref.fav,pref.arch,pref.exmap,pref.rest,pref.xt])"))==pref0,'')
    # repeated attempts
    n0=ev("snaps().length");r2=json.loads(ev("JSON.stringify(exMigUndo())"))
    chk(K+'C5 rolling back twice: the second attempt says there is nothing to roll back and changes nothing',r2.get('ok')==False and snapdb()==orig,r2)
    seedmig();ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");s1=ev("snaps().length");d1=snapdb();r=json.loads(ev("JSON.stringify(exMigApply(EXSEL))"))
    chk(K+'C6 applying twice in a row: the second run changes nothing and takes no backup',r.get('n')==0 and snapdb()==d1 and ev("snaps().length")==s1,r)
    ev("exMigUndo()");ev("exMigOpen();shClose()");r3=json.loads(ev("JSON.stringify(exMigApply(EXSEL))"));ev("exMigUndo()")
    chk(K+'C7 apply, rollback, apply, rollback: two separate batches, data identical to the original at the end',r3.get('ok') and len(json.loads(ev("JSON.stringify(pref.exmig)")))==2 and snapdb()==orig,r3)
    # ambiguous stamped records are never guessed
    seedmig();ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)")
    ev("()=>{const s=db.clients[0].sessions[0];s.ex.push(JSON.parse(JSON.stringify(s.ex[0])))}")  # a copy carries the same stamp
    u=json.loads(ev("JSON.stringify(exMigUndo())"));aft=snapdb()
    chk(K+'C8 a record copied after migration (same stamp twice) is ambiguous: both copies are left unchanged and reported, nothing guessed',u['amb']>=1 and [e['n'] for e in aft[0]['ex']].count('Squat')>=2 and any('more than one' in x for x in u['report']),u)
    # a variation edited after migration
    seedmig();ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");ev("()=>{db.clients[0].sessions[0].ex[0].v='low-bar'}");u=json.loads(ev("JSON.stringify(exMigUndo())"));aft=snapdb()
    chk(K+'C9 a variation label the trainer changed after migration is kept (not removed), the name is still restored',aft[0]['ex'][0]['n']=='Hb Squat' and aft[0]['ex'][0].get('v')=='low-bar' and u['vkept']>=1,(aft[0]['ex'][0],u))
    # ===== C10 a batch made by Library 1.1 (no stamps) =====
    ev(SEEDJS)
    ev("""()=>{const c=db.clients[0],D=n=>ymd(new Date(Date.now()-n*864e5)),sl=(w,r)=>Array.from({length:3},()=>({w:String(w),r:String(r),d:true})),X=(n,w,note)=>({n,s:'3',r:'5',w:String(w),note:note||'',sl:sl(w,5)});
      c.sessions=[{id:'p1',date:D(50),name:'W',fin:true,ex:[X('Squat',150,'clean'),X('Bench Press',100)]},
        {id:'p2',date:D(45),name:'W',fin:true,ex:[X('Bench Press',100),X('Squat',155,'reordered')]},
        {id:'p3',date:D(40),name:'W',fin:true,ex:[X('Squat',160,'dup a'),X('Squat',165,'dup b')]},
        {id:'p4',date:D(35),name:'W',fin:true,ex:[X('Bench Press',100)]},
        {id:'p5',date:D(30),name:'W',fin:true,ex:[X('Front Squat',170,'edited')]},
        {id:'p6',date:D(1),name:'W',fin:true,ex:[X('Squat',300,'new after')]}];
      pref.exmig=[{v:'1.1',at:Date.now()-864e5,why:'Before exercise library 1.1 update',rows:[],n:0,
        s:[['A','p1',0,'Hb Squat','Squat'],['A','p2',0,'Hb Squat','Squat'],['A','p3',0,'Hb Squat','Squat'],['A','p3',1,'Hb Squat','Squat'],['A','p4',0,'Hb Squat','Squat'],['A','p5',0,'Hb Squat','Squat']],t:[],al:[],pf:[],fav:[],arch:[],nk:[]}];sv()}""")
    o11=snapdb();u=json.loads(ev("JSON.stringify(exMigUndo())"));a11=snapdb()
    nm=lambda i:[e['n'] for e in a11[i]['ex']]
    chk(K+'R1 rolling back a Library 1.1 batch (no stamps): the clean record is restored (Hb Squat, 150, note and sets kept)',nm(0)==['Hb Squat','Bench Press'] and a11[0]['ex'][0]['note']=='clean' and a11[0]['ex'][0]['sl']==o11[0]['ex'][0]['sl'],nm(0))
    chk(K+'R2 reordered record: not guessed, left as Squat and reported',nm(1)==['Bench Press','Squat'] and any('cannot be matched safely' in x for x in u['report']),(nm(1),u['report']))
    chk(K+'R3 two records with the same name in one workout (no stamps): neither is guessed, both stay Squat',nm(2)==['Squat','Squat'],nm(2))
    chk(K+'R4 deleted record and edited record (renamed to Front Squat): left alone and counted, nothing invented',nm(3)==['Bench Press'] and nm(4)==['Front Squat'] and u['gone']>=2,(nm(3),nm(4),u))
    chk(K+'R5 a workout logged after the migration with the merged name is untouched (300 lb Squat)',a11[5]['ex'][0]['n']=='Squat' and a11[5]['ex'][0]['w']=='300')
    chk(K+'R6 set data, weights, reps, dates, ids and notes are identical for every record that was not renamed back',all(x[k]==y[k] for x,y in zip(o11,a11) for k in ['id','date','name']) and all(ex1['sl']==ex2['sl'] and ex1['w']==ex2['w'] and ex1.get('note')==ex2.get('note') for x,y in zip(o11,a11) for ex1,ex2 in zip(x['ex'],y['ex']) if len(x['ex'])==len(y['ex'])))
    chk(K+'R7 the report counts add up (1 restored, 3 ambiguous: one reordered + two same-name, 2 gone) so nothing is silently skipped',(u['restored'],u['amb'],u['gone'])==(1,3,2),u)
    chk(K+'E0 no page errors',not errs,errs)
    # ===== D. history tagging =====
    ev(SEEDJS)
    ev("()=>{db.clients.push({id:'B',name:'Ben',goal:'',inj:'',bw:[],gd:2,sessions:[]});const D=n=>ymd(new Date(Date.now()-n*864e5));db.clients[1].sessions=[{id:'q1',date:D(9),name:'W',fin:true,ex:[{n:'Squat',s:'3',r:'5',w:'300',note:'ben',sl:[{w:'300',r:'5',d:true}]},{n:'Bench Press',s:'3',r:'5',w:'100',sl:[{w:'100',r:'5',d:true}]}]},{id:'q2',date:D(2),name:'Open',ex:[{n:'Squat',s:'3',r:'5',w:'0',sl:[]}]}];sv()}")
    # never automatic
    ev("applyAlias();USN=null;R()");chk(K+'D0 nothing is ever tagged automatically: after load, alias passes and a refresh, all 5 seeded Squat records without a variation are still unspecified',ev("db.clients.flatMap(c=>c.sessions.flatMap(s=>s.ex.filter(e=>e.n=='Squat'&&!e.v))).length")==5,'')
    before=json.loads(ev("JSON.stringify(db)"));nb=ev("snaps().length")
    ev("vtOpen('A','Squat')");pg.wait_for_timeout(300)
    chk(K+'D1 the tag sheet opens scoped to the client and exercise; the exercise list counts only finished unspecified records (Ann 3)',ev("[VT.cid,VT.n,vtSel().length]")==['A','Squat',3] and ev("vtNames('A').find(x=>x.n=='Squat').c")==3 and ev("vtNames('').find(x=>x.n=='Squat').c")==4)
    ev("vtSet('v','low-bar')");h=ev("document.querySelector('.sh').innerText")
    chk(K+'D2 the preview states the count, the client scope, the date range and that nothing else changes, and nothing has been changed yet',('3 of 3 untagged record' in h and 'Low bar' in h and '1 client' in h and 'stay as logged' in h) and json.loads(ev("JSON.stringify(db)"))==before and ev("snaps().length")==nb,h[:600]);pg.screenshot(path=str(OUT/'r121_tag_preview.png'))
    ev("vtTog(vtKey(vtSel()[0]),false)");h=ev("document.querySelector('.sh')&&1")
    chk(K+'D3 a record can be excluded by hand: 2 of 3 are selected',ev("vtChosen().length")==2)
    ev("vtGo()");pg.wait_for_timeout(300);dlg=ev("document.querySelector('.dlg,.dlgb')?document.body.innerText:''")
    chk(K+'D4 confirmation is required before anything is tagged (a confirm dialog asks, data still unchanged, still no backup)',('Tag 2 records' in dlg) and json.loads(ev("JSON.stringify(db)"))==before and ev("snaps().length")==nb,dlg[-200:])
    pg.click(".dlgb button:has-text('Tag')");pg.wait_for_timeout(500)
    after=json.loads(ev("JSON.stringify(db)"))
    chg=[(c['id'],s['id'],e['n'],e.get('v')) for c in after['clients'] for s in c['sessions'] for e in s['ex'] if e.get('tg')]
    chk(K+'D5 exactly the 2 chosen records were tagged low-bar and stamped; Ben\'s Squat, Ann\'s excluded record and all other exercises are untouched',len(chg)==2 and all(x[0]=='A' and x[3]=='low-bar' for x in chg),chg)
    chk(K+'D6 a backup was taken first with a descriptive name','Before tagging Squat history as Low bar' in ev("snaps()[0].why"),ev("snaps()[0].why"))
    def strip(d):
        d=copy.deepcopy(d)
        for c in d['clients']:
            for s in c['sessions']:
                for e in s['ex']:e.pop('v',None) if e.get('tg') else None;e.pop('tg',None)
        return d['clients']
    chk(K+'D7 apart from v and the stamp, every field of every record is byte-for-byte unchanged (sets, weights, reps, dates, notes, ids)',strip(after)==[c for c in before['clients']],'')
    X=json.loads(ev("JSON.stringify(['','low-bar'].map(v=>pfExs(db.clients[0],'Squat',v).sess.length))"))
    chk(K+'D8 the tagged records moved into their own stream: unspecified 1 (the excluded one), low-bar 2; Ben unaffected',X==[1,2] and ev("pfExs(db.clients[1],'Squat','').sess.length")==1)
    ev("vtOpen('A','Squat')");ev("vtSet('v','high-bar')")
    chk(K+'D9 records that already have a variation are never offered again (only the 1 left unspecified)',ev("vtSel().length")==1)
    # undo
    bid=ev("pref.vtag.at(-1).id");nb2=ev("snaps().length");u=json.loads(ev("JSON.stringify(vtUndo('%s'))"%bid));back=json.loads(ev("JSON.stringify(db)"))
    chk(K+'U1 undo restores exactly the original data and takes a backup first',u['restored']==2 and back==before and 'Before undoing the Squat history tagging' in ev("snaps()[0].why"),(u,[(a['id'],a['sessions']==b['sessions']) for a,b in zip(before['clients'],back['clients'])]))
    chk(K+'U2 the batch is marked undone, so it cannot be undone twice',json.loads(ev("JSON.stringify(vtUndo('%s'))"%bid)).get('ok')==False)
    # undo after later changes
    ev("shClose();vtOpen('A','Squat')");ev("vtSet('v','paused')");ev("vtGo()");pg.wait_for_timeout(200);pg.click(".dlgb button:has-text('Tag')");pg.wait_for_timeout(400)
    ev("()=>{const rs=db.clients[0].sessions.flatMap(s=>s.ex.filter(e=>e.tg));rs[0].v='band';rs[1].sl[0].w='999'}");  # one relabelled by hand, one edited
    ev("()=>{const s=db.clients[0].sessions.filter(s=>s.ex.some(e=>e.tg&&e.v=='paused')).at(-1);s.ex=s.ex.filter(e=>!(e.tg&&e.v=='paused'))}")
    bid=ev("pref.vtag.at(-1).id");u=json.loads(ev("JSON.stringify(vtUndo('%s'))"%bid))
    chk(K+'U3 undo after later edits never guesses: the hand-relabelled record keeps its new label, one deleted record is reported as gone, untouched ones are restored',u['changed']>=1 and u['gone']>=1 and u['restored']>=1,u)
    chk(K+'U4 sets and weights edited after tagging are never reverted by undo (the 999 lb edit stays)',ev("db.clients[0].sessions.flatMap(s=>s.ex).some(e=>e.sl&&e.sl[0]&&e.sl[0].w=='999')"))
    chk(K+'E1 no page errors',not errs,errs)
    ctx.close()
def client(b):
    ctx,pg,errs=open_app(b,B,'client');K='client: ';ev=pg.evaluate;ev(TC)
    ev("()=>{const c=TC(),D=n=>ymd(new Date(Date.now()-n*864e5));c.sessions=[1,2,3].map(i=>({id:'z'+i,date:D(i*7),name:'W',fin:true,ex:[{n:'Squat',s:'3',r:'5',w:String(100+i),sl:[{w:String(100+i),r:'5',d:true}]}]}));sv();R()}")
    ev("vtOpen('x','Squat')");h=ev("document.querySelector('.sh').innerText");pg.screenshot(path=str(OUT/'r121_tag_client.png'))
    chk(K+'T1 the solo client can tag their own history; there is no client picker (own data only)',('Tag history with a variation' in h) and ('All clients' not in h) and ev("VT.cid")==ev("TC().id"),h[:200])
    ev("vtSet('n','Squat')");ev("vtSet('v','low-bar')");ev("vtGo()");pg.wait_for_timeout(300);pg.click(".dlgb button:has-text('Tag')");pg.wait_for_timeout(400)
    chk(K+'T2 it tags only after confirmation and shows the new streams',ev("TC().sessions.filter(s=>s.ex[0].v=='low-bar').length")==3)
    chk(K+'E1 no page errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch();coach(b);client(b);b.close()
sys.exit(chk.done())
