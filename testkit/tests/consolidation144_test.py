"""1.4.4 exercise consolidation: the owner's list and the other clear duplicates, merged from one reviewed screen with a backup, counts and undo.
Made-up data only. Coach app and client app."""
import sys,json,os
sys.argv=sys.argv[:1]
from p121_backend import *
from p20_common import open_app
R=[]
def chk(n,c,i=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+(i if isinstance(i,str) else json.dumps(i))[:900]),flush=True)
def dif(a,b,p=''):
    if type(a)!=type(b):return [p,str(a)[:80],str(b)[:80]]
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if a.get(k)!=b.get(k):return dif(a.get(k),b.get(k),p+'/'+k)
    if isinstance(a,list) and len(a)==len(b):
        for i,(q,w) in enumerate(zip(a,b)):
            if q!=w:return dif(q,w,p+'/%d'%i)
    return None if a==b else [p,str(a)[:80],str(b)[:80]]
# (old name, standard name, variation label) exactly as the owner wrote them
OWNER=[('Bench','Bench Press',''),('Close Grip Bench','Bench Press','Close Grip'),('Pause Bench','Bench Press','Paused'),('Underhand Lat Pulldown','Lat Pulldown','Underhand'),
('Underhand Machine','Lat Pulldown Machine','Underhand'),('Underhand Lat Pulldown Machine','Lat Pulldown Machine','Underhand'),('Deficit','Deadlift','Deficit'),('Deficit Deadlift','Deadlift','Deficit'),
('Delt Fly','Reverse Fly',''),('Deltoid Fly','Reverse Fly',''),('Back Fly','Reverse Fly',''),('Deltoid Cable Fly','Reverse Fly','Cable'),('Machine Back Fly','Reverse Fly','Machine'),
('Leg Raise',"Captain's Chair Leg Raise",''),('Knee Raise',"Captain's Chair Leg Raise",'Bent knees'),('TRX','TRX Row',''),('RTX','TRX Row',''),('Tricep','Triceps Pushdown',''),('Tricep Extension','Triceps Pushdown',''),
('SSB','SSB Squat',''),('Ab Roller','Ab Wheel',''),('Dumbbell Press','Dumbbell Bench Press',''),('Flat Dumbbell Press','Dumbbell Bench Press',''),('Flat Press','Flat Machine Chest Press',''),
('Flat Machine Press','Flat Machine Chest Press',''),('Chest Press Machine','Flat Machine Chest Press',''),('Dumbbell Row','Single Arm Dumbbell Row',''),('Lawn Mower','Single Arm Dumbbell Row',''),
('Single Arm Lunge','Lunge','Suitcase Load'),('Bar Lunge','Barbell Lunge',''),('Single Leg Press','Leg Press','Single Leg'),('Leg Press Single Leg','Leg Press','Single Leg'),('Ball Throw','Rotational Medicine Ball Throw',''),
('Wall Throw','Rotational Medicine Ball Throw',''),('Leg Curl','Seated Leg Curl',''),('Abductor Plank','Copenhagen Plank',''),('Dumbbell Complex','Dumbbell Clean and Press',''),
# [1.4.7] owner: both holds are a variation of the machine; the variation is logged as time
('Adductor Hold','Adductor Machine','Isometric Hold'),('Abductors Holds','Abductor Machine','Isometric Hold'),
# [1.4.7] the owner's answers on the names that were not clear
('Chest Press','Flat Machine Chest Press',''),('Single Arm Tricep Extension','Triceps Pushdown','Single Arm'),('Glute Raise','Glute Bridge','')]
OKED=[('Curl','Bicep Curl',''),('Chest Fly','Machine Chest Fly',''),('Bulgarian Split Squat','Split Squat',''),('Chest Supported Row','Machine Row',''),('Kettlebell Squat','Goblet Squat',''),('Tempo Squat','Squat','Tempo')]
DIFF=['Vertical Leg Press','Standing Cable Row','Bar Push Up','Kneeling Dumbbell Shoulder Press','SSB Front Squat']
HOLDS=['Adductor Hold','Abductors Holds']
KEPT=['Lat Pulldown','Lat Pulldown Machine','Deadlift','SSB Squat','Lunge','Barbell Lunge','Leg Press','Adductor Machine','Abductor Machine','Copenhagen Plank','For','Banded Lateral Hold','Single Leg Romanian Deadlift','Walking Lunge','Reverse Lunge']
GEN=['Hb Squat','Squat','Pullup','Pull Up','Seated Cable Row','Cable Row','face pull','Face Pull','Bicep Curl']+[x[0] for x in OKED]+DIFF
SEED="""([N,TODAY])=>{const D=n=>ymd(new Date(Date.now()-n*864e5));let k=0;const X=(n,o)=>{k++;return{n,s:'2',r:String(3+k%8),w:String(40+k),note:'note '+k,rpe:'',sl:[{w:String(40+k),r:String(3+k%8),d:true,rir:'2'},{w:String(45+k),r:'5',d:true},{w:'20',r:'5',d:true,wu:true},{w:'60',r:'5',d:false}],...(o||{})}};
const mk=(id,rep)=>({id,name:'Client '+id,goal:'',inj:'',nt:'',bw:[],gd:3,sessions:Array.from({length:rep*8},(_,i)=>({id:id+i,date:D(200-i*3),name:'W'+i,note:'n'+i,fin:true,ex:N.filter((_,j)=>j%8==i%8).map(n=>X(n))}))});
const a=mk('A',2),b=mk('B',1);a.tm=[{id:'t1',n:'Bench',w:300,d:D(9)},{id:'t2',n:'Close Grip Bench',w:250,d:D(8)},{id:'t3',n:'Deadlift',w:400,d:D(7)}];
a.prg={id:'pg',name:'P',start:D(5),days:[{id:'d1',name:'D',ex:['Bench','Pause Bench','Tricep','Underhand Machine','Lat Pulldown Machine'].map((n,i)=>({id:'e'+i,n,s:'3',r:'5',w:String(100+i)}))}]};a.pgh=[{id:'p0',name:'Old',days:[{id:'d',name:'D',ex:[{id:'z',n:'Leg Curl',s:'3',r:'9',w:'55'}]}]}];
db.clients=[a,b];db.tpl=[{id:'t',name:'T',ex:[],days:[{id:'y',name:'Y',ex:[{id:'q',n:'Dumbbell Row',s:'3',r:'8',w:'70'}]}]}];['alias','aliasMerge','exmig','nope','vx','fav','arch','log','exmap'].forEach(x=>delete pref[x]);pref.fav=['Bench'];pref.arch=['Lawn Mower','Seated Leg Curl'];pref.rest={Bench:180};
USN=null;MUC.clear();XCN.k=null;localStorage.removeItem(snapKey());localStorage.setItem('tlp',JSON.stringify(pref));sv();R()}"""
ST="JSON.stringify([db,Object.keys(pref).filter(k=>k!='exmig').sort().map(k=>[k,pref[k]])])"
CNT="()=>{const o={};db.clients.forEach(c=>c.sessions.forEach(s=>s.ex.forEach(e=>{const k=e.n+(e.v?'|'+vLab(e.n,e.v):'');o[k]=(o[k]||0)+1})));return o}"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    ctx,pg,errs=open_app(b,B,'coach');ev=pg.evaluate;names=[x[0] for x in OWNER]+KEPT+GEN
    # ---- names, ids, selection (nothing merged yet)
    ev("()=>{db.clients=[];db.tpl=[];USN=null}")
    bad=[(a,t,v,r) for a,t,v in OWNER for r in [ev("n=>{const t=norm(n);return[t,exImpl(n)?vLab(t,exImpl(n)):'']}",a)] if r!=[t,v]]
    chk('A1 every name of the owner list leads to its standard exercise and variation when typed',not bad,bad)
    chk('A2 Lat Pulldown Machine is its own exercise: own id, own variations, never an alias of Lat Pulldown',ev("[exId('Lat Pulldown'),exId('Lat Pulldown Machine'),norm('Lat Pulldown Machine'),vOpts('Lat Pulldown Machine').length>3,EXCAT.merges.some(m=>m.from=='lat pulldown machine'),gmI('Lat Pulldown Machine')]")==['fedb:wide-grip-lat-pulldown','tl:lat-pulldown-machine','Lat Pulldown Machine',True,False,'2330'])
    ids=ev("XC.filter(g=>g.own).map(g=>[g.to,exN(g.to),exId(g.to)])");chk('A3 23 standard exercises, each with one definition and a name of its own',len(ids)==23 and all(x[2] for x in ids) and len({x[1] for x in ids})==23,ids)
    dup=ev("()=>{const m={},b=[];XC.forEach(g=>[...(g.same||[]),...Object.values(g.vr||{}).flat(),...Object.values(g.lab||{}).flat()].forEach(n=>{const k=exKey(n);if(m[k]&&m[k]!=g.to)b.push([n,m[k],g.to]);m[k]=g.to;if(XC.some(h=>h!=g&&exKey(h.to)==k))b.push([n,'is a target',g.to])}));return b}")
    chk('A4 no name belongs to two exercises and no source is a destination',not dup,dup)
    ev(SEED,[names,0])
    chk('A5 For and Banded Lateral Hold are not offered and cannot be added; their workouts are kept',ev("()=>{pickS(db.clients[0].sessions[0].id);const t=[...PD].filter(x=>!exRetired(x.n)).map(x=>x.n);shClose();return[t.includes('For'),t.includes('Banded Lateral Hold'),exUse('For')>0,exUse('Banded Lateral Hold')>0,libF().some(x=>x.n=='For')]}")==[False,False,True,True,False])
    r=ev("()=>{const k=db,ka=pref.arch;pref.arch=[];db={clients:[{id:'q',name:'Q',goal:'',inj:'',nt:'',bw:[],gd:3,sessions:[{id:'q1',date:td(),name:'T',ex:[]}]}],tpl:[]};USN=null;view={t:'client',id:'q',tab:'training'};pickS('q1');const P=PD.map(x=>exN(x.n));shClose();db=k;pref.arch=ka;USN=null;view={t:'hub'};const m={};P.forEach(n=>m[n]=(m[n]||0)+1);return XC.filter(g=>g.own).map(g=>exN(g.to)).filter(d=>m[d]!==1)}")
    chk('A7 a fresh coach account: the picker offers each standard exercise exactly once',r==[],r)
    chk('A6 before the merge a new standard name goes to the logged old name, so the history is not split',ev("[norm('Bench Press'),norm('Triceps Pushdown'),norm('Reverse Fly')!='Reverse Fly',xcTwin('Single-Leg Leg Press')]")==['Bench','Tricep',True,True],ev("[norm('Bench Press'),norm('Triceps Pushdown'),norm('Reverse Fly'),xcTwin('Single-Leg Leg Press')]"))
    # ---- the merge through the screen
    s0=ev(ST);c0=ev(CNT);f0=ev("xcPrint()");tot0=ev("db.clients.map(c=>c.sessions.map(s=>sVol(s)))")
    ev("()=>{while(SH.length)shClose();go('lib')}");pg.wait_for_timeout(300);chk('B1 the library shows the card; opening it changes nothing',pg.locator("button:has-text('Review and merge')").count()==1 and ev(ST)==s0)
    pg.screenshot(path=str(OUT/'cons-card.png'));pg.click("button:has-text('Review and merge')");pg.wait_for_timeout(300);pg.screenshot(path=str(OUT/'cons-review.png'))
    rows=ev("XCS.rows");own=[(r['a'],r['b']) for r in rows if r['g']=='own' and not r['why']]
    chk('B2 all owner rows are listed and selected',{(a,t) for a,t,v in OWNER}<=set(own),[x for x in OWNER if (x[0],x[1]) not in own])
    chk('B3 [1.4.7] timed holds go to the machine as Isometric Hold, a variation that is time; as plain machine sets they are refused',all(any(r['a']==h and not r['why'] and r['v']=='c-isometric-hold' for r in rows) for h in HOLDS) and ev("['Adductor Machine','Abductor Machine'].map((m,i)=>[xtOf(m,'c-isometric-hold'),xtOf(m),emPlan(['Adductor Hold','Abductors Holds'][i],m,'','').reason.includes('Isometric Hold'),!!emPlan(['Adductor Hold','Abductors Holds'][i],m,'','',{xc:1}).reason])")==[['tm','w',True,True]]*2,[r for r in rows if r['a'] in HOLDS])
    chk('B4 [1.4.7] the names the owner answered are listed and selected, the ones that are different are not listed',all(any((r['a'],r['b'])==(a,t) and r['on'] and not r['why'] and (ev("([b,v])=>vLab(b,v)",[r['b'],r['v']])==v) for r in rows) for a,t,v in OKED) and not any(r['a'] in DIFF for r in rows),[r for r in rows if r['a'] in DIFF+[x[0] for x in OKED]])
    for w in (390,320):
        pg.set_viewport_size({'width':w,'height':844});pg.wait_for_timeout(150);chk('B5 no sideways overflow at %d px'%w,ev("()=>{const s=SH.at(-1).querySelector('.sb');return s.scrollWidth-s.clientWidth}")<=0)
    pg.set_viewport_size({'width':390,'height':844});pg.click('#xc-go');pg.wait_for_timeout(200);chk('B6 asks before it merges, nothing changed yet',ev(ST)==s0);pg.locator('.dlgb button',has_text='Merge').last.click();pg.wait_for_timeout(900);pg.screenshot(path=str(OUT/'cons-done.png'))
    res=ev("XCS.res");c1=ev(CNT);print('   merged',res and res['n'],'skipped',res and [(x['a'],x['why'][:60]) for x in res['skip']])
    chk('B7 a verified backup was saved first',ev("snaps().some(x=>x.why=='Before the exercise clean-up')"))
    exp={}
    for k,n in c0.items():
        r=next((r for r in rows if r['a']==k and not r['why'] and r['g']!='hold'),None);t=k
        if r:t=r['b']+('|'+(r['label'] or ev("([b,v])=>vLab(b,v)",[r['b'],r['v']])) if r['v'] else '')
        exp[t]=exp.get(t,0)+n
    chk('B8 before and after: every entry is where it belongs, none lost, none doubled',exp==c1 and sum(c0.values())==sum(c1.values()),{k:(exp.get(k),c1.get(k)) for k in set(exp)|set(c1) if exp.get(k)!=c1.get(k)})
    chk('B9 owner variations kept apart',all(c1.get(t+'|'+v,0)>=c0[a] for a,t,v in OWNER if v),c1)
    chk('B10 sets, reps, weights, notes, RIR, dates, warm-ups, programs and tested maxes identical',ev("xcPrint()")==f0)
    chk('B11 workout volume of every workout identical',ev("db.clients.map(c=>c.sessions.map(s=>sVol(s)))")==tot0)
    chk('B12 Lat Pulldown Machine keeps its own entries',c1['Lat Pulldown Machine']==c0['Lat Pulldown Machine'] and c1['Lat Pulldown']==c0['Lat Pulldown'] and c1['Lat Pulldown Machine|Underhand']==c0['Underhand Machine']+c0['Underhand Lat Pulldown Machine'])
    chk('B13 program, past program, template and tested maxes follow',ev("[db.clients[0].prg.days[0].ex.map(e=>[e.n,e.v||'',e.w]),db.clients[0].pgh[0].days[0].ex[0].n,db.tpl[0].days[0].ex[0].n,db.clients[0].tm.map(m=>[m.n,m.v||'',m.w])]")==[[['Bench Press','','100'],['Bench Press','paused','101'],['Triceps Pushdown','','102'],['Lat Pulldown Machine','underhand','103'],['Lat Pulldown Machine','','104']],'Seated Leg Curl','Single Arm Dumbbell Row',[['Bench Press','',300],['Bench Press','close-grip',250],['Deadlift','',400]]])
    chk('B14 favourite and rest time follow; an archived standard exercise with active history is active again',ev("[pref.fav,(pref.rest||{})['Bench Press'],pref.arch]")==[['Bench Press'],180,[]],ev("[pref.fav,pref.rest,pref.arch]"))
    chk('B15 different movements were not touched',all(c1.get(n)==c0[n] for n in ['For','Banded Lateral Hold','Single Leg Romanian Deadlift','Walking Lunge','Reverse Lunge']+DIFF))
    chk('B16 personal records: each variation has its own, the standard keeps its own',ev("(()=>{const c=db.clients[0];return[pfExs(c,'Bench Press','').sess.length,pfExs(c,'Bench Press','close-grip').sess.length,pfExs(c,'Bench Press','paused').sess.length]})()")==[2,2,2])
    chk('B17 the result screen shows the counts, and nothing is left to merge',pg.locator('.em-panel').count()>=len(OWNER) and ev("xcCount()")==0,ev("xcPlan().filter(r=>r.on&&!r.why)"))
    ev("()=>{while(SH.length)shClose()}");pg.reload();pg.wait_for_timeout(1500);chk('B18 after closing and reopening everything holds',ev(CNT)==c1 and ev("[norm('Bench'),emHidden('Bench'),exUse('Bench')]")==['Bench Press',True,0])
    # a phone that still logs the old name
    ev("()=>{db.clients[0].sessions.push({id:'late',date:td(),name:'L',fin:true,ex:[{n:'Close Grip Bench',s:'1',r:'5',w:'99',sl:[{w:'99',r:'5',d:true}]}]});USN=null;applyAlias()}")
    chk('B19 a later workout under an old name lands in the right variation',ev("(e=>[e.n,e.v,e.sl[0].w])(db.clients[0].sessions.find(s=>s.id=='late').ex[0])")==['Bench Press','close-grip','99']);ev("()=>{db.clients[0].sessions=db.clients[0].sessions.filter(s=>s.id!='late');USN=null;sv()}")
    ev("()=>{go('lib');emHistory()}");pg.wait_for_timeout(200);pg.click("button:has-text('Undo the whole clean-up')");pg.wait_for_timeout(150);pg.locator('.dlgb button',has_text='Undo').last.click();pg.wait_for_timeout(700)
    clean=lambda t:[json.loads(t)[0],{k:v for k,v in json.loads(t)[1] if v not in({},[],None) and k!='vx'}]
    x,y=clean(s0),clean(ev(ST));chk('B20 undo brings every record, program, tested max and setting back exactly',x==y,[{k:(x[1].get(k),y[1].get(k)) for k in set(x[1])|set(y[1]) if x[1].get(k)!=y[1].get(k)},dif(x[0],y[0])])
    ev("()=>{while(SH.length)shClose()}")
    # ---- a large history
    ev(SEED,[names,0]);r=ev("()=>{const c=db.clients[0],S=c.sessions.slice();for(let k=0;k<60;k++)S.forEach((s,i)=>c.sessions.push({...JSON.parse(JSON.stringify(s)),id:'x'+k+'_'+i}));USN=null;sv();const n=c.sessions.reduce((a,s)=>a+s.ex.length,0),t=performance.now();xcCount();const t1=performance.now(),q=%s,t2=performance.now();const u=xcUndo();return[n,q.ok,q.err||'',u.ok,u.miss,Math.round(t1-t),Math.round(t2-t1),Math.round(performance.now()-t2)]}"%"xcApply(xcPlan().filter(r=>r.on&&!r.why).map(r=>r.id))");print('   large history',r)
    chk('B21 a large history: merged and undone without a miss, the library opens in under 2 s',r[1] and r[3] and r[4]==0 and r[5]<2000,r)
    # ---- failures and limits
    ev(SEED,[names,0]);s0=ev(ST);ALL="xcApply(xcPlan().filter(r=>r.on&&!r.why).map(r=>r.id))"
    r=ev("()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k=='tl_snaps'||String(k).startsWith('tl_snaps'))throw new Error('full');return o.call(this,k,v)};const r=%s;Storage.prototype.setItem=o;return[r.ok]}"%ALL);chk('C1 no backup, no merge: nothing changed',r==[False] and ev(ST)==s0,r)
    r=ev("()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k=='trainerlog1'||(k=='tlp'&&String(v).includes('exmig')))throw new Error('full');return o.call(this,k,v)};const r=%s;Storage.prototype.setItem=o;return[r.ok,r.err]}"%ALL);chk('C2 the merged data cannot be stored: everything goes back',r[0]==False and ev(ST)==s0,r)
    r=ev("()=>{const o=exMigApply;exMigApply=function(a,m){const r=o(a,m);if(m&&m.b=='Deadlift')db.clients[0].sessions[0].ex[0].note='changed';return r};const r=%s;exMigApply=o;return[r.ok,r.err]}"%ALL);chk('C3 a record that changes during the merge is noticed and everything goes back',r[0]==False and ev(ST)==s0,r)
    ev(SEED,[names,0]);ev("()=>{db.clients[0].sessions[0].ex[0].mg='old.1';db.clients[0].sessions.push({id:'now',date:td(),name:'N',ex:[{n:'Leg Curl',s:'1',r:'5',w:'9',sl:[{w:'9',r:'5',d:false}]}]});pref.nope=['Ab Roller|Ab Wheel'];const e=db.clients[1].sessions.flatMap(s=>s.ex).find(e=>e.n=='Tricep');e.v='c-slow';pref.vx={tricep:[{id:'c-slow',l:'Slow'}]};USN=null;sv()}")
    n0=ev("db.clients[0].sessions[0].ex[0].n");P={r['a']:r for r in ev("xcPlan()")};chk('C4 records of an earlier merge, an open workout of today and a pair marked "keep separate" are left out',bool(P[n0]['why']) and 'open workout' in P['Leg Curl']['why'] and not P['Ab Roller']['on'],[P[n0],P['Leg Curl'],P['Ab Roller']])
    r=ev(ALL);c=ev(CNT);chk('C5 the other merges still go through; a label the coach made himself comes along',r['ok'] and c.get('Leg Curl') and c.get(n0) and c.get('Triceps Pushdown|Slow')==1 and 'Bench Press' in (list(c)+([] if n0!='Bench' else ['Bench Press'])),[r.get('err'),c.get('Triceps Pushdown|Slow')])
    chk('C6 no page errors (coach app)',not errs,errs);ctx.close()
    ctx,pg,errs=open_app(b,B,'client');ev=pg.evaluate
    chk('D1 client app: same names and variations, no merge button, the clean-up refuses',ev("()=>{libTools();const t=SH.at(-1).innerText;shClose();return[t.includes('Merge duplicate names'),xcApply(['x']).ok,xcCount(),norm('Underhand Machine'),exRetired('For')]}")==[False,False,0,'Lat Pulldown Machine',True]);r=ev("()=>{const c=OWN();c.sessions=[{id:'z1',date:td(),name:'T',ex:[]}];USN=null;view={t:'client',id:c.id,tab:'train'};pickS('z1');const P=PD.filter(x=>!exRetired(x.n)).map(x=>x.n);shClose();const L=libData().filter(x=>!exRetired(x.n)).map(x=>x.n),own=XC.filter(g=>g.own).map(g=>g.to),two=A=>{const m={};A.forEach(n=>{const d=exN(n);m[d]=(m[d]||0)+1});return own.map(n=>exN(n)).filter(d=>m[d]!==1)};return[two(P),two(L),P.filter(xcOff),L.filter(xcOff)]}")
    chk('D3 client app picker and library: each standard exercise once, no old name next to it',r==[[],[],[],[]],r);chk('D2 no page errors (client app)',not errs,errs);b.close()
print('%d checks, %d failed'%(len(R),R.count(False)));print('ALL PASS' if all(R) else 'SOME FAILED');sys.exit(0 if all(R) else 1)
