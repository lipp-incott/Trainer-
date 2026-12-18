"""Phase 21: performance engine (calculations, trends, recommendations, insights), data integrity, UI. Trainer app AND client app."""
import sys,json
from p20_common import *
srv,B=serve();chk=Checks()
TC_JS="window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='cl1');if(!c){c={id:'cl1',name:'Alex',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c};"
SEED21="""()=>{const c=TC();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};
const S=(a)=>a.map(x=>({w:String(x[0]),r:String(x[1]),d:x[3]!==false,...(x[2]!=null&&x[2]!==''?{rir:String(x[2])}:{}),...(x[4]?{wu:true}:{})}));
const ex=(n,sets,pt)=>({n,s:String(sets.length),r:'5',w:'0',sl:S(sets),...(pt?{pt}:{})});
c.sessions=[];c.pgh=[];delete c.prg;delete c.ins;
const add=(id,days,exs,fin)=>c.sessions.push({id,date:D(days),name:'Workout',fin:fin!==false,ex:exs});
add('legacy',42,[{n:'Bench Press',s:'3',r:'5',w:'95'}]);
[[35,100,150],[28,105,145],[21,110,140],[14,115,135],[7,120,130]].forEach(([d,b,q],i)=>{const e=[ex('Bench Press',[[b,5],[b,5],[b,5]]),ex('Back Squat',[[q,5],[q,5],[q,5]])];
 if(d<=28)e.push(ex('Barbell Row',[[100,8],[100,8],[100,8]]));
 if(d<=14)e.push(ex('Overhead Press',[[60,12,i==3?2:2],[60,12,3],[60,12,2]],{s:3,r:'8-12',w:60}));
 if(d==7){e[0].sl.unshift(...S([[45,10,'',true,1]]));e[0].sl.push(...S([[999,5,'',false]]));e.push(ex('Deadlift',[[200,3],[220,1]]));e.push({n:'Plank',s:'2',r:'60',w:'',sl:[{r:'60',w:'',d:true},{r:'60',w:'',d:true}]})}
 add('s'+d,d,e)});
add('live',0,[ex('Bench Press',[[300,5]])],false);
view={t:'client',id:c.id,tab:'body',ps:'sum'};sv();R()}"""
def run(b,kind):
    ctx,pg,errs=open_app(b,B,kind);K=kind+': ';pg.evaluate("()=>{"+TC_JS+"}")
    SESS=lambda:pg.evaluate("JSON.stringify(TC().sessions)")
    ST=lambda:pg.evaluate("document.body.innerText");SHT=lambda:pg.evaluate(SHT_JS)
    click=lambda sel:pg.evaluate("(s)=>{const m=document.querySelector(s);if(m){m.click();return true}return false}",sel)
    pg.evaluate(SEED21);pg.wait_for_timeout(500)
    S0=SESS()
    ev=lambda js:pg.evaluate(js)
    # ---- calculations
    X=json.loads(ev("JSON.stringify((()=>{const X=pfExs(TC(),'Bench Press');return {kind:X.kind,mode:X.mode,n:X.sess.length,skipped:X.skipped,v:X.sess.map(s=>s.v),sets:X.sess.at(-1).sets.length,tested:X.sess.at(-1).tested,vol:X.sess.at(-1).vol}})())"))
    chk(K+'E1 five completed sessions used; unfinished session, legacy no-set record, warm-up and not-done set are excluded',X['n']==5 and X['skipped']==1 and X['sets']==3,X)
    chk(K+'E2 estimated 1RM per session (Epley, reps 10 or fewer): 117,123,128,134,140',X['v']==[117,123,128,134,140] and X['mode']=='e1',X)
    chk(K+'E3 volume counts working sets only (120 x 5 x 3 = 1800)',X['vol']==1800,X)
    tr=json.loads(ev("JSON.stringify(pfTrend(pfExs(TC(),'Bench Press')))"))
    chk(K+'T1 improving: +20% over 5 sessions',tr['st']=='improving' and tr['pct']==20 and tr['from']==117 and tr['to']==140,tr)
    tr=json.loads(ev("JSON.stringify(pfTrend(pfExs(TC(),'Back Squat')))"))
    chk(K+'T2 declining: 4 consecutive drops, 175 -> 152',tr['st']=='declining' and tr['from']==175 and tr['to']==152 and tr['len']==5,tr)
    tr=json.loads(ev("JSON.stringify(pfTrend(pfExs(TC(),'Barbell Row')))"))
    chk(K+'T3 plateau: 4 sessions flat over 21 days',tr['st']=='plateau' and tr['len']==4,tr)
    tr=json.loads(ev("JSON.stringify(pfTrend(pfExs(TC(),'Overhead Press')))"))
    chk(K+'T4 two sessions are not enough for a trend',tr['st']=='insufficient',tr)
    chk(K+'T5 flat for 4 sessions inside 14 days is NOT a plateau',ev("""(()=>{const X={mode:'e1',kind:'load',sess:[0,3,6,9].map((d,i)=>({d:ymd(new Date(Date.now()-(10-d)*864e5)),v:140,e1:140,top:{w:120,r:5},sets:[],tgt:null}))};return pfTrend(X).st})()""")=='steady')
    chk(K+'T6 noise: 140,141,139,140,140 is a plateau (within 2%); 140,150,140,150,141 is steady (large swings, no run of drops)',ev("""(()=>{const mk=a=>({mode:'e1',kind:'load',sess:a.map((v,i)=>({d:ymd(new Date(Date.now()-(40-i*7)*864e5)),v}))});return pfTrend(mk([140,141,139,140,140])).st+'|'+pfTrend(mk([140,150,140,150,141])).st})()""")=='plateau|steady')
    r=lambda n:json.loads(ev("JSON.stringify((()=>{const X=pfExs(TC(),'%s');return pfRec(X,pfTrend(X))})())"%n))
    rc=r('Overhead Press');chk(K+'R1 increase: all sets hit 12 at 60 lb with 2+ RIR -> try 65',rc['k']=='increase' and rc['next']==65,rc)
    rc=r('Back Squat');chk(K+'R2 declining performance is flagged for review with the numbers',rc['k']=='review' and '175 → 152' in rc['text'],rc)
    rc=r('Barbell Row');chk(K+'R3 plateau is named, with the number of sessions',rc['k']=='plateau' and '4 sessions' in rc['text'],rc)
    rc=r('Deadlift');chk(K+'R4 one session: nothing is recommended',rc['k']=='insufficient',rc)
    rc=r('Plank');chk(K+'R5 time exercises are not trended',rc['k']=='na',rc)
    rc=r('Bench Press');chk(K+'R6 steady improvement with no prescription: no weight suggestion is invented',rc['k'] in('none','repgain') and rc['k']!='increase',rc)
    def mk(sessions):  # run rec on a synthetic exercise
        return json.loads(ev("""(()=>{const mkS=(w,r,rir,tg,n)=>({d:'2026-0'+(n+1)+'-01',v:0,e1:0,top:{w,r},sets:[...Array(3)].map((_,i)=>({w,r:Array.isArray(r)?r[i]:r,rir:rir==null?null:rir})),tgt:tg,maxr:Array.isArray(r)?Math.max(...r):r,reps:0,vol:0});
          const A=%s.map((a,i)=>{const s=mkS(a[0],a[1],a[2],a[3],i);s.v=a[0];s.top={w:a[0],r:Array.isArray(a[1])?Math.max(...a[1]):a[1]};return s});const X={name:'Bench Press',kind:'load',mode:'wt',sess:A};return JSON.stringify(pfRec(X,{st:'steady'}))})()"""%json.dumps(sessions)))
    T={'s':3,'lo':8,'hi':12,'w':100}
    chk(K+'R7 met target once with no RIR logged: needs a second session before suggesting an increase',mk([[100,12,None,T],[100,10,None,T]])['k']!='increase' and mk([[100,12,None,T],[100,10,None,T]])['k']!='increase')
    chk(K+'R8 met target twice in a row (no RIR): increase',mk([[100,12,None,T],[100,12,None,T]])['k']=='increase')
    chk(K+'R9 a set rated 0 reps in reserve blocks the increase',mk([[100,12,None,T],[100,12,0,T]])['k']!='increase')
    chk(K+'R10 below the prescribed reps in two sessions: hold or reduce',mk([[100,6,None,T],[100,6,None,T]])['k']=='below')
    chk(K+'R11 below target once is not enough',mk([[100,10,None,T],[100,6,None,T]])['k']!='below')
    chk(K+'R12 more reps at the same weight is recognised',mk([[100,[8,8,8],None,None],[100,[8,9,9],None,None]])['k']=='repgain' and '+2' in mk([[100,[8,8,8],None,None],[100,[8,9,9],None,None]])['text'])
    chk(K+'R13 a heavier weight with fewer reps is not called a rep gain',mk([[100,[8,8,8],None,None],[105,[6,6,6],None,None]])['k']!='repgain')
    # estimated vs tested
    ex1=json.loads(ev("JSON.stringify((()=>{const X=pfExs(TC(),'Deadlift');return {s:X.sess.at(-1).single,e:X.sess.at(-1).e1,tm:X.tm.length,t:X.sess.at(-1).tested===undefined}})())"))
    chk(K+'D1 a logged single is only the heaviest single (220); it is NOT a tested 1RM; the estimate stays separate',ex1['s']==220 and ex1['tm']==0 and ex1['t'] and ex1['e']==220,ex1)
    chk(K+'D2 no recorded max test = no tested 1RM on any exercise',ev("['Bench Press','Back Squat','Deadlift'].every(n=>pfExs(TC(),n).tm.length==0)"))
    chk(K+'D3 sets above 10 reps give no estimated 1RM',ev("(()=>{const c={sessions:[{id:'q',date:'2026-01-01',fin:true,ex:[{n:'Bench Press',sl:[{w:'100',r:'15',d:true}]}]}],ap:[]};return pfExs(c,'Bench Press').sess[0].e1})()")==0)
    chk(K+'D4 variations stay separate; case and spacing do not split an exercise',ev("pfKey('Incline Bench Press')!=pfKey('Bench Press')&&pfKey('  bench   PRESS ')==pfKey('Bench Press')"))
    # ---- integrity
    for f in ["pfAll(TC())","pfIns(TC())","pfCard(TC())","pfHome()","pfExP(TC().id,'Bench Press')","pfCons(TC())"]:ev(f)
    chk(K+'I1 running every calculation and screen does not change a single workout record',SESS()==S0)
    # ---- UI: Progress tab
    pg.evaluate("()=>{view={t:'client',id:TC().id,tab:'body',ps:'sum'};R()}");pg.wait_for_timeout(500);t=ST()
    chk(K+'U1 Performance card on the Progress tab: improving, little change, declining, consistency, estimate wording',all(x in t for x in ['Performance','Improving','Little or no change','Declining','Bench Press','Back Squat','Barbell Row','Estimated 1RM is a calculation']) and 'last 4 weeks' in t,t[:600])
    if kind=='coach':
        chk(K+'U2 trainer sees Ready to progress and coaching insights on the client',('Ready to progress' in t) and 'Overhead Press' in t and 'Coaching insights' in t and 'Back Squat: repeated declines' in t,t[:900])
    else:
        chk(K+'U2 client app shows no coaching insights, recommendations or flags',all(x not in t for x in ['Coaching insights','Ready to progress','Flag for review','repeated declines']),t[:600])
    # ---- UI: exercise history
    pg.evaluate("exH(TC().id,'Bench Press')");pg.wait_for_timeout(600);h=SHT()
    chk(K+'U3 history panel: best set, estimated and tested 1RM clearly different, volume',all(x in h.lower() for x in ['best set','est. 1rm','tested 1rm','not a tested max','no single logged','volume']),h[:600])
    chk(K+'U4 time ranges present',all(x in h for x in ['30 days','90 days','6 months','All time']))
    n_all=pg.evaluate("document.querySelectorAll('.sh .hrow').length");pg.evaluate("HX.r='30';shR()");pg.wait_for_timeout(300);n_30=pg.evaluate("document.querySelectorAll('.sh .hrow').length")
    chk(K+'U5 range filters the past sets list (all %d, 30 days %d)'%(n_all,n_30),n_30<n_all and n_30>=1,(n_all,n_30))
    pg.evaluate("HX.r='all';shR()");h=SHT()
    if kind=='coach':chk(K+'U6 trainer sees the improvement note',('improving' in h.lower()),h[:300])
    else:chk(K+'U6 client app history has no recommendation box',pg.evaluate("document.querySelectorAll('.sh .pqrec').length")==0)
    pg.evaluate("shClose();exH(TC().id,'Overhead Press')");pg.wait_for_timeout(500);h=SHT()
    if kind=='coach':chk(K+'U7 recommendation box for Overhead Press',('ready to increase' in h.lower()) and 'try 65 lb' in h.lower(),h[:400])
    pg.evaluate("shClose();shClose()")
    # ---- UI: logging strip
    pg.evaluate("""()=>{const c=TC();c.sessions=c.sessions.filter(s=>s.id!='live');c.sessions.push({id:'live',date:td(),name:'Today',ex:[{n:'Overhead Press',s:'3',r:'8-12',w:'60',pt:{s:3,r:'8-12',w:60}},{n:'Bench Press',s:'3',r:'5',w:'120'}]});view={t:'client',id:c.id,tab:'train',open:'live'};sv();R();exS('live',0)}""");pg.wait_for_timeout(700);l=pg.evaluate("(document.querySelector('.sh .pql')||{innerText:''}).innerText")
    chk(K+'L1 logging strip: last, best, target',all(x in l for x in ['Last','Best','Target']) and '3 × 8-12 @ 60' in l,l)
    hint=pg.evaluate("(document.querySelector('.sh .hint')||{innerText:''}).innerText")
    chk(K+'L2 one recommendation in the sheet (the hint). The strip has no second "next step" line',('Try 65 lb' in hint) and ('Next' not in l) and pg.evaluate("document.querySelectorAll('.sh .hint').length")==1,(hint,l))
    pg.evaluate("()=>{const e=ES('live',0);e.sl[0].w='60';e.sl[0].r='13';e.sl[0].d=true;sy(e);shR()}");pg.wait_for_timeout(300);l=pg.evaluate("(document.querySelector('.sh .pql')||{innerText:''}).innerText")
    chk(K+'L3 after logging a set the strip compares it with last time (+1 rep)',('Now' in l and '+1 rep' in l),l)
    pg.evaluate("exNav(1)");pg.wait_for_timeout(400);l=pg.evaluate("(document.querySelector('.sh .pql')||{innerText:''}).innerText");chk(K+'L4 strip is compact (3 short lines at most) and follows the exercise',('Bench' in pg.evaluate(SHT_JS)) and 'Last' in l and len(l)<220,len(l))
    chk(K+'L5 the unfinished workout never counts as history',ev("pfExs(TC(),'Bench Press').sess.every(s=>s.id!='live')"))
    pg.evaluate("shClose()")
    # ---- prescription stamped on new workouts
    pg.evaluate("""()=>{const c=TC();c.prg={id:'pp',name:'P',start:td(),days:[{id:'dd',name:'Push',ex:[{id:'ee',n:'Bench Press',s:'4',r:'6-8',w:'110'}]}]};view={t:'client',id:c.id,tab:'train'};sv();R();startP(0)}""");pg.wait_for_timeout(500)
    chk(K+'P1 a new program workout records what was prescribed (4 x 6-8 @ 110)',ev("JSON.stringify(TC().sessions.at(-1).ex[0].pt)")=='{"s":"4","r":"6-8","w":"110"}',ev("JSON.stringify(TC().sessions.at(-1).ex[0].pt)"))
    chk(K+'P2 older workouts started from a program use that program as the prescription',ev("""(()=>{const c=TC();c.sessions.push({id:'old1',date:'2026-01-10',fin:true,pid:'pp',pdi:'dd',ex:[{n:'Bench Press',sl:[{w:'110',r:'8',d:true}]}]});const t=pfTgt(c,c.sessions.at(-1),c.sessions.at(-1).ex[0]);c.sessions.pop();return JSON.stringify(t)})()""")=='{"s":4,"lo":6,"hi":8,"w":110,"src":"program"}')
    chk(K+'P3 a workout with no prescription has no target',ev("pfTgt(TC(),{pid:'',pdi:''},{n:'Bench Press'})===null"))
    # ---- insights (trainer app)
    if kind=='coach':
        pg.evaluate(SEED21);pg.wait_for_timeout(300);S0=SESS()
        ins=json.loads(ev("JSON.stringify(pfIns(TC()).map(i=>[i.type,i.name,i.sev]))"))
        types=sorted(i[0] for i in ins)
        chk(K+'S1 insights found: decline (Back Squat), stall (Barbell Row), missed workouts; no invented ones',types==['decline','missed','stall'] and ['decline','Back Squat',3] in ins and ['stall','Barbell Row',2] in ins,ins)
        pg.evaluate("go('hub',0,0,{})");pg.wait_for_timeout(600);t=ST()
        chk(K+'S2 coaching insights on the trainer home, naming the client',('Coaching insights' in t) and 'Alex' in t and 'repeated declines' in t,t[:800])
        pg.evaluate("pfInsA('cl1',pfEnc('dec|back squat'),pfEnc(pfIns(TC()).find(i=>i.type=='decline').sig),'reviewed')");pg.wait_for_timeout(300)
        chk(K+'S3 reviewed: stays visible but dimmed and moves down',pg.evaluate("document.querySelectorAll('.pqi.rv').length")==1 and 'repeated declines' in ST())
        pg.evaluate("pfInsA('cl1',pfEnc('dec|back squat'),pfEnc(pfIns(TC()).find(i=>i.type=='decline').sig),'dismissed')");pg.wait_for_timeout(300)
        vis=pg.evaluate("[...document.querySelectorAll('.pqi:not(.rv)')].map(e=>e.innerText).join('|')")
        chk(K+'S4 dismissed: hidden from the list, available under Hidden',('repeated declines' not in vis) and 'Hidden (1)' in ST())
        pg.evaluate("pfInsA('cl1',pfEnc('stl|barbell row'),pfEnc(pfIns(TC()).find(i=>i.type=='stall').sig),'addressed')");pg.wait_for_timeout(300)
        chk(K+'S5 addressed: hidden too, stored on the client',pg.evaluate("TC().ins['stl|barbell row'].s")=='addressed' and 'Hidden (2)' in ST())
        chk(K+'S6 the state is saved on the client record only (workouts untouched)',SESS()==S0 and pg.evaluate("JSON.stringify(Object.keys(TC().ins).sort())")=='["dec|back squat","stl|barbell row"]')
        pg.evaluate("go('client','cl1');view.tab='body';view.ps='sum';R()");pg.wait_for_timeout(500)
        # a new session continues the same decline: still the same pattern, still hidden
        pg.evaluate("()=>{const c=TC();c.sessions.push({id:'sx',date:ymd(new Date(Date.now()-2*864e5)),fin:true,name:'W',ex:[{n:'Back Squat',s:'3',r:'5',w:'125',sl:[1,2,3].map(()=>({w:'125',r:'5',d:true}))}]});sv()}")
        chk(K+'S7 the same pattern continuing stays hidden (dismissed insights do not nag)',pg.evaluate("pfIns(TC()).filter(i=>i.key=='dec|back squat').every(i=>pfInsSt(i)=='dismissed')"))
        pg.evaluate("()=>{const c=TC();c.sessions=c.sessions.filter(s=>s.id!='sx');c.sessions.find(s=>s.id=='s14').ex.find(e=>e.n=='Back Squat').sl.forEach(x=>x.w='160');sv()}")
        chk(K+'S8 a new pattern (different start) shows again',pg.evaluate("pfIns(TC()).filter(i=>i.key=='dec|back squat').every(i=>pfInsSt(i)=='')") or pg.evaluate("pfIns(TC()).filter(i=>i.key=='dec|back squat').length==0"))
        pg.evaluate(SEED21);pg.wait_for_timeout(200)
        pg.evaluate("pfInsA('cl1',pfEnc('stl|barbell row'),pfEnc(pfIns(TC()).find(i=>i.type=='stall').sig),'dismissed')");pg.evaluate("pfInsA('cl1',pfEnc('stl|barbell row'),'','')")
        chk(K+'S9 Show again clears the state',pg.evaluate("TC().ins===undefined"))
        chk(K+'S10 archived and inactive clients and the trainer’s own training get no insights on the home',pg.evaluate("""(()=>{const c=TC();c.ar=true;const a=pfInsAll().length;c.ar=false;c.st='inactive';const b=pfInsAll().length;c.st='active';return a+'|'+b})()""")=='0|0')
        chk(K+'S11 block finished produces a next-block insight',ev("""(()=>{const c=TC();c.prg={id:'zz',name:'B',start:ymd(new Date(Date.now()-90*864e5)),days:[],blk:{weeks:4,wo:0,phases:[]}};const r=pfIns(c).some(i=>i.type=='block');delete c.prg;return r})()"""))
    else:
        chk(K+'S1 client app: no coaching insights on the home',ev("typeof pfHome=='function'&&pfHome()===''"))
    chk(K+'no page errors',not errs,errs)
    ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for k in ['coach','client']:run(b,k)
    b.close()
sys.exit(chk.done())
