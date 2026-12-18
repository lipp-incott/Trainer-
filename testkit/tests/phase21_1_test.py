"""Phase 21.1: one progression rule set (hint = engine), tested max vs heaviest single, inactivity and missed-workout insights.
Runs on the trainer app and the client app. Expected values for the insight tables come from an independent Python reference."""
import sys,json
from p20_common import *
srv,B=serve();chk=Checks()
src=open(HERE/'phase21_test.py',encoding='utf-8').read();SEED21=src.split('SEED21="""')[1].split('"""')[0]
TCD="()=>{window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='cl1');if(!c){c={id:'cl1',name:'Alex',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c}}"
# synthetic client: rows = list of sessions, oldest first. each session = [daysAgo, [[w,r,rir|None],...], target|None]
MK="""(rows,goal)=>{const c={id:'z',name:'Z',gd:goal||3,bw:[],sessions:[]};rows.forEach((r,i)=>{const d=ymd(new Date(Date.now()-r[0]*864e5));c.sessions.push({id:'q'+i,date:d,fin:true,name:'W',ex:[{n:'Bench Press',s:'3',r:'8-12',w:'60',...(r[2]?{pt:r[2]}:{}),sl:r[1].map(x=>({w:String(x[0]),r:String(x[1]),d:true,...(x[2]!=null?{rir:String(x[2])}:{})}))}]})});return c}"""
DEC="""(rows,goal)=>{const c=(%s)(rows,goal);const X=pfExs(c,'Bench Press'),tr=pfTrend(X),G=pfGate(X,tr),R=pfRec(X,tr);return JSON.stringify({g:G.k,r:R.k,next:G.next||null,why:G.why||null,t:G.text||''})}"""%MK
T={'s':3,'r':'8-12','w':60}
def sets(r,rir,w=60,n=3):return [[w,r,rir]]*n
def run(b,kind):
    ctx,pg,errs=open_app(b,B,kind);K=kind+': ';pg.evaluate(TCD)
    ev=lambda js:pg.evaluate(js);SESS=lambda:pg.evaluate("JSON.stringify(TC().sessions)")
    dec=lambda rows,goal=3:json.loads(pg.evaluate("("+DEC+")(%s,%d)"%(json.dumps(rows),goal)))
    # ============ 1. unified progression rules ============
    a=dec([[14,sets(12,1),T],[7,sets(12,1),T]]);chk(K+'H1 target met but every set rated 1 reps in reserve: HOLD, no increase (the old conflict)',a['g']=='hold' and a['r']!='increase' and 'Stay at 60' in a['t'],a)
    a=dec([[14,sets(12,2),T],[7,sets(12,2),T]]);chk(K+'H2 target met, every set rated 2+: increase to 65 (hint and engine agree)',a['g']=='increase' and a['r']=='increase' and a['next']==65 and a['why']=='rir',a)
    a=dec([[14,sets(8,3,w=60),None],[7,sets(8,3,w=60),None]]);chk(K+'H3 no target, every set rated 3: increase (existing hint behaviour kept)',a['g']=='increase' and a['r']=='increase',a)
    a=dec([[14,sets(12,2),T],[7,[[60,12,2],[60,12,2],[60,12,0]],T]]);chk(K+'H4 one set to failure (RIR 0) blocks the increase: hold',a['g']=='hold' and a['r']!='increase',a)
    a=dec([[14,sets(12,0),T],[7,sets(12,0),T]]);chk(K+'H5 all sets at RIR 0: repeat the weight',a['g']=='repeat' and 'Very hard' in a['t'] and a['r']!='increase',a)
    a=dec([[14,sets(12,None),T],[7,sets(12,None),T]]);chk(K+'H6 no RIR logged, target met two sessions running: increase because of the reps, not an assumed RIR',a['g']=='increase' and a['why']=='two' and 'no complete reps-in-reserve rating' in a['t'],a)
    a=dec([[14,sets(10,None),T],[7,sets(12,None),T]]);chk(K+'H7 no RIR logged, target met only once: nothing suggested',a['g']=='none' and a['r']!='increase',a)
    a=dec([[14,sets(8,None,w=60),None],[7,sets(8,None,w=60),None]]);chk(K+'H8 no RIR and no target: nothing suggested (nothing is assumed)',a['g']=='none' and a['r']!='increase',a)
    a=dec([[14,sets(12,None),T],[7,[[60,12,2],[60,12,2],[60,12,None]],T]]);chk(K+'H9 partly rated (2, 2, unrated) is treated as unrated: increase only through the two-session reps rule',a['g']=='increase' and a['why']=='two',a)
    a=dec([[14,sets(10,None),T],[7,[[60,12,2],[60,12,2],[60,12,None]],T]]);chk(K+'H10 partly rated and target met once: no increase',a['g']=='none',a)
    a=dec([[14,sets(12,2),T],[7,sets(9,3),T]]);chk(K+'H11 comfortable RIR but reps below target: no increase',a['g']=='none' and a['r']!='increase',a)
    a=dec([[28,sets(12,3,w=60),T],[21,sets(12,3,w=57.5),T],[14,sets(12,3,w=55),T],[7,sets(12,3,w=52.5),T]]);chk(K+'H12 declining top weight: no increase even though every set felt easy',a['g']=='none' and a['r']=='review',a)
    a=dec([[7,sets(12,3),T]]);chk(K+'H13 only one logged session: no recommendation from either system',a['g']=='none' and a['r']=='insufficient',a)
    # the two systems agree in every scenario
    scen=[[[14,sets(12,r),T],[7,sets(12,r),T]] for r in (None,0,1,2,3,4)]+[[[14,sets(r2,2),T],[7,sets(r2,2),T]] for r2 in (5,8,10,12)]+[[[14,sets(12,None),T],[7,sets(12,2),T]],[[14,sets(12,1),T],[7,sets(12,3),T]]]
    ag=[(dec(x)['g']=='increase')==(dec(x)['r']=='increase') for x in scen]
    chk(K+'H14 hint decision and engine recommendation agree in all %d scenarios'%len(scen),all(ag),ag)
    chk(K+'H15 RIR thresholds come from one constant (2 = comfortable) used by both',ev("PFC.rirEasy")==2)
    # real logging sheet: ONE recommendation shown, no contradiction
    def sheet_for(rir,k2):
        pg.evaluate(SEED21);pg.wait_for_timeout(200)
        pg.evaluate("""([rir])=>{const c=TC();c.sessions=c.sessions.filter(s=>!['s14','s7','live'].includes(s.id));const D=n=>ymd(new Date(Date.now()-n*864e5));
          [14,7].forEach(d=>c.sessions.push({id:'r'+d,date:D(d),fin:true,name:'W',ex:[{n:'Overhead Press',s:'3',r:'8-12',w:'60',pt:{s:3,r:'8-12',w:60},sl:[0,1,2].map(()=>({w:'60',r:'12',d:true,rir:String(rir)}))}]}));
          c.sessions.push({id:'live',date:td(),name:'Today',ex:[{n:'Overhead Press',s:'3',r:'8-12',w:'60',pt:{s:3,r:'8-12',w:60}}]});view={t:'client',id:c.id,tab:'train',open:'live'};sv();R();exS('live',0)}""",[rir]);pg.wait_for_timeout(600)
        return pg.evaluate("(document.querySelector('.sh .hint')||{innerText:''}).innerText"),pg.evaluate("document.querySelectorAll('.sh .hint').length")
    h,n=sheet_for(1,0);chk(K+'H16 logging sheet with RIR 1: the hint says stay, and nothing says "Try 65"',n==1 and 'Stay at 60' in h and 'Try 65' not in pg.evaluate("document.querySelector('.sh').innerText"),(h,n))
    pg.evaluate("shClose()");h,n=sheet_for(2,0);chk(K+'H17 logging sheet with RIR 2: one hint, "Try 65 lb"',n==1 and 'Try 65 lb' in h and 'Stay at' not in pg.evaluate("document.querySelector('.sh').innerText"),(h,n))
    pg.evaluate("shClose()");pg.evaluate("exH(TC().id,'Overhead Press')");pg.wait_for_timeout(500);hh=pg.evaluate("document.querySelector('.sh').innerText").lower()
    if kind=='coach':chk(K+'H18 history panel says the same thing as the hint (increase to 65)',('ready to increase' in hh and 'try 65 lb' in hh),hh[:300])
    else:chk(K+'H18 client app: history shows no recommendation box (trainer-only)',pg.evaluate("document.querySelectorAll('.sh .pqrec').length")==0)
    pg.evaluate("shClose();shClose()")
    # ============ 2. tested max ============
    pg.evaluate(SEED21);pg.wait_for_timeout(300);S0=SESS()
    X=json.loads(ev("JSON.stringify((()=>{const X=pfExs(TC(),'Deadlift');return{tm:X.tm.length,single:X.sess.at(-1).single}})())"))
    chk(K+'M1 historical workout with a logged single of 220 and no max-test marker: not a tested max',X['tm']==0 and X['single']==220,X)
    pg.evaluate("exH(TC().id,'Deadlift')");pg.wait_for_timeout(600);h=pg.evaluate("document.querySelector('.sh').innerText").lower()
    chk(K+'M2 history labels: est. 1rm, tested 1rm (none recorded) and heaviest single (not a max test) are three different things',all(x in h for x in ['est. 1rm','tested 1rm','none recorded','heaviest single','not a max test']),h[:400])
    if kind=='coach':
        chk(K+'M3 trainer sees "Record tested max" and "Mark heaviest single as tested"',all(x in h for x in ['record tested max','mark heaviest single as tested']),h[-500:])
        pg.evaluate("pfTmNew(TC().id,'Deadlift')");pg.wait_for_timeout(300)
        chk(K+'M4 record dialog is pre-filled with the heaviest single but nothing is saved until confirmed',pg.evaluate("(document.querySelector('#mi')||{}).value")=='220' and ev("(TC().tm||[]).length")==0)
        pg.evaluate("document.querySelector('#mi').value='0'");pg.evaluate("document.querySelector('#mo').click()");pg.wait_for_timeout(200)
        chk(K+'M5 an invalid weight (0) is rejected',ev("(TC().tm||[]).length")==0)
        pg.evaluate("pfTmNew(TC().id,'Deadlift')");pg.wait_for_timeout(200);pg.evaluate("document.querySelector('#mi').value='225';document.querySelector('#mo').click()");pg.wait_for_timeout(300)
        tm=json.loads(ev("JSON.stringify(TC().tm)"))
        chk(K+'M6 recording stores one explicit entry for today on the client (weight 225), nothing else',len(tm)==1 and tm[0]['w']==225 and tm[0]['d']==ev("td()"),tm)
        h=pg.evaluate("document.querySelector('.sh').innerText").lower()
        chk(K+'M7 now Tested 1RM shows 225 lb as a recorded max test, the single stays 220',('225 lb' in h and 'recorded max test' in h and '220 lb' in h),h[:500])
        chk(K+'M8 workout records are byte-identical after recording',SESS()==S0)
        pg.evaluate("pfTmMark(TC().id,'Deadlift')");pg.wait_for_timeout(300);pg.evaluate("document.querySelector('#mo').click()");pg.wait_for_timeout(300)
        tm=json.loads(ev("JSON.stringify(TC().tm)"))
        sd=ev("TC().sessions.find(s=>s.ex.some(e=>e.n=='Deadlift')).date")
        chk(K+'M9 marking the heaviest single stores a second entry dated on that workout, linked to it',len(tm)==2 and tm[1]['w']==220 and tm[1]['d']==sd and tm[1].get('sid')=='s7',tm)
        chk(K+'M10 the same max cannot be recorded twice',ev("pfTmAdd(TC().id,'Deadlift',220,'%s','s7')"%sd)==False and ev("TC().tm.length")==2)
        chk(K+'M11 weights above 1500 or non-numeric are refused',ev("pfTmAdd(TC().id,'Deadlift',2000)")==False and ev("pfTmAdd(TC().id,'Deadlift','abc')")==False)
        chk(K+'M12 after marking, the "Mark heaviest single" button is gone',('mark heaviest single' not in pg.evaluate("document.querySelector('.sh').innerText").lower()))
        # rename follows the alias, undo restores
        ev("exApply('Deadlift','Conventional Deadlift')");ok1=ev("pfExs(TC(),'Conventional Deadlift').tm.length");ev("exUndo()");ok2=ev("pfExs(TC(),'Deadlift').tm.length")
        chk(K+'M13 tested maxes follow an exercise rename and merge, and come back on undo',ok1==2 and ok2==2,(ok1,ok2))
        pg.evaluate("shClose()");pg.evaluate("view={t:'client',id:TC().id,tab:'body',ps:'sum'};R()");pg.wait_for_timeout(500);t=pg.evaluate("document.body.innerText").lower()
        chk(K+'M14 Performance card lists recorded tested maxes under their own label',('tested 1rm · recorded' in t and 'deadlift' in t and 'estimated 1rm is a calculation' in t),t[:200])
        pg.evaluate("exH(TC().id,'Deadlift')");pg.wait_for_timeout(500);pg.evaluate("pfTmDel(TC().id,TC().tm[0].id)");pg.wait_for_timeout(200);pg.evaluate("document.querySelector('#mo').click()");pg.wait_for_timeout(300)
        chk(K+'M15 a tested max can be removed again; workouts still untouched',ev("TC().tm.length")==1 and SESS()==S0)
        pg.evaluate("TC().tm.forEach(m=>pfTmDel(TC().id,m.id));document.querySelector('#mo')&&document.querySelector('#mo').click()");pg.wait_for_timeout(300)
        pg.evaluate("shClose()")
    else:
        pg.evaluate("TC().tm=[{id:'t1',n:'Deadlift',w:230,d:ymd(new Date())}];sv();shR()");pg.wait_for_timeout(300);h=pg.evaluate("document.querySelector('.sh').innerText").lower()
        chk(K+'M3 client app shows a recorded tested max (230)',('230 lb' in h and 'recorded max test' in h),h[:400])
        chk(K+'M4 client app has no way to record, mark or remove a tested max',all(x not in h for x in ['record tested max','mark heaviest','remove']) and ev("pfTmNew(TC().id,'Deadlift'),pfTmMark(TC().id,'Deadlift'),pfTmDel(TC().id,'t1'),document.querySelectorAll('.dlgb').length")==0 and ev("TC().tm.length")==1)
        pg.evaluate("shClose();delete TC().tm")
    # ============ 3. inactivity and missed workouts (independent reference) ============
    def ref(goal,days_ago):  # days_ago = list of completed-session ages in days; today = 0
        exp=goal*2;D=sorted(days_ago,reverse=True)
        last=min(days_ago);idle=last
        n14=sum(1 for a in days_ago if a<=13)
        first=max(days_ago)
        def sh(e):  # window e..e-13 days ago
            if (e+13)>first:return False
            c=sum(1 for a in days_ago if e<=a<=e+13)
            return c*2<=exp and exp-c>=2
        if idle>=21:return 'gone'
        if idle>=10:return 'idle'
        return 'missed' if sh(0) and len(days_ago)>=3 else None
    def insights(days_ago,goal,at=0):
        rows=[[a,[[60,5,None]]*3,None] for a in days_ago]
        return json.loads(pg.evaluate("(a)=>{const c=(%s)(a[0],a[1]);return JSON.stringify(pfIns(c,%s).filter(i=>['idle','gone','missed'].includes(i.type)).map(i=>[i.type,i.title,i.text,i.sig]))}"%(MK,"ymd(new Date(Date.now()+%d*864e5))"%at if at else "undefined"),[rows,goal]))
    base=[0,3,7,10,14,17,21,24,28,31,35,38]  # steady ~2 a week, newest first
    def hist(idle,extra=()):return [a+idle for a in base]+list(extra)
    for idle in (9,10,15,20,21,30):
        r=insights(hist(idle),3);types=[x[0] for x in r];want=ref(3,hist(idle))
        chk(K+'A%d %d days since the last workout: %s'%(idle,idle,want or 'no alert'),(types==[want] if want else types==[]),(r,want))
    r=insights(hist(15),3);chk(K+'A15b 15 days: text names the days and the goal; no duplicate missed-workout alert',len(r)==1 and 'No workout for 15 days' in r[0][1] and 'Goal is 3 a week' in r[0][2],r)
    r=insights(hist(21),3);chk(K+'A21b 21 days is flagged as extended inactivity INSTEAD of (not on top of) the 10-day alert',len(r)==1 and r[0][1]=='Extended inactivity' and '21 days' in r[0][2],r)
    # goals
    ok=[];bad=[]
    for g in (1,2,3,4,5):
        for n14 in (0,1,2,3,4,5,6,7,8,10):
            ages=[1+i*(13//max(n14,1)) if n14 else None for i in range(n14)];ages=[a for a in ages if a is not None and a<=13][:n14]
            if len(ages)!=n14 or (n14 and len(set(ages))!=n14):continue
            days=sorted(set(ages+[20,24,28,33,37,41,45,48]))   # older history so the client is established
            if n14==0:continue
            want=ref(g,days);r=insights(days,g);got=r[0][0] if r else None
            (ok if got==want else bad).append((g,n14,got,want))
    chk(K+'G1 weekly goals 1-5 against 1-10 sessions in the last 14 days: %d cases match the reference'%(len(ok)+len(bad)),not bad and len(ok)>20,bad[:4])
    f=lambda g,days:[x[0] for x in insights(days,g)]
    est=[20,24,28,33,37,41,45,48]
    chk(K+'G2 same 3 sessions in 14 days: fine on goal 1 and 2, missed on goal 3 and above',f(1,[2,7,12]+est)==[] and f(2,[2,7,12]+est)==[] and f(3,[2,7,12]+est)==['missed'] and f(5,[2,7,12]+est)==['missed'],[f(g,[2,7,12]+est) for g in (1,2,3,5)])
    chk(K+'G3 a new client (first workout inside the last 14 days) is not called out for missing workouts',f(3,[1,3])==[])
    # stable signature and dismissal
    def sig(days,at,goal=3):
        r=insights(days,goal,at);return r[0][3] if r else None
    d0=hist(12)
    chk(K+'D1 the alert keeps the same key while the same inactivity continues (12 -> 14 -> 18 days)',sig(d0,0)==sig(d0,2)==sig(d0,6) and sig(d0,0) is not None,(sig(d0,0),sig(d0,2),sig(d0,6)))
    chk(K+'D2 the missed-workout alert also keeps one key while the shortfall continues',sig([2,7,12]+est,0)==sig([2,7,12]+est,1) and sig([2,7,12]+est,0) is not None,(sig([2,7,12]+est,0),sig([2,7,12]+est,1)))
    # dismissal lifecycle on a real client
    pg.evaluate(SEED21);pg.wait_for_timeout(200)
    SETUP="""(idle)=>{const c=TC();c.sessions=[];const D=n=>ymd(new Date(Date.now()-n*864e5));[0,3,7,10,14,17,21,24,28,31,35,38,42,45].forEach(a=>c.sessions.push({id:'a'+a,date:D(a+idle),fin:true,name:'W',ex:[{n:'Bench Press',s:'3',r:'5',w:'100',sl:[{w:'100',r:'5',d:true}]}]}));delete c.ins;c.gd=3;sv();return c.sessions.length}"""
    pg.evaluate(SETUP,15)
    ins=lambda:json.loads(pg.evaluate("JSON.stringify(pfIns(TC()).filter(i=>['idle','gone','missed'].includes(i.type)).map(i=>({t:i.type,k:i.key,st:pfInsSt(i)})))"))
    chk(K+'D3 15 days idle: one alert, not dismissed',ins()==[{'t':'idle','k':'idl','st':''}],ins())
    if kind=='coach':
        pg.evaluate("go('hub',0,0,{})");pg.wait_for_timeout(600);t=pg.evaluate("document.body.innerText")
        chk(K+'D4 the idle client shows on the trainer home (it does not drop off the list)',('No workout for 15 days' in t and 'Coaching insights' in t),t[:300])
        pg.evaluate("pfInsA('cl1','idl',pfEnc(pfIns(TC()).find(i=>i.type=='idle').sig),'reviewed')");pg.wait_for_timeout(300)
        chk(K+'D5 reviewed keeps it visible but dimmed',pg.evaluate("document.querySelectorAll('.pqi.rv').length")==1)
        pg.evaluate("pfInsA('cl1','idl',pfEnc(pfIns(TC()).find(i=>i.type=='idle').sig),'dismissed')");pg.wait_for_timeout(300)
        chk(K+'D6 dismissed: gone from the list, counted under Hidden',('No workout for 15 days' not in pg.evaluate("[...document.querySelectorAll('.pqi:not(.rv)')].map(e=>e.innerText).join('|')")) and 'Hidden (1)' in pg.evaluate("document.body.innerText"))
        # time passes: still the same inactivity => still hidden
        at=lambda n:json.loads(pg.evaluate("JSON.stringify(pfIns(TC(),ymd(new Date(Date.now()+%d*864e5))).filter(i=>['idle','gone','missed'].includes(i.type)).map(i=>({t:i.type,k:i.key,st:pfInsSt(i)})))"%n))
        chk(K+'D7 three more idle days (18 days): same alert, still dismissed',at(3)==[{'t':'idle','k':'idl','st':'dismissed'}],at(3))
        chk(K+'D8 at 21+ days the extended-inactivity alert is a genuinely new alert and is shown even though the 10-day one was dismissed',at(6)==[{'t':'gone','k':'gon','st':''}],at(6))
        pg.evaluate("pfInsA('cl1','gon',pfEnc(pfIns(TC(),ymd(new Date(Date.now()+6*864e5))).find(i=>i.type=='gone').sig),'addressed')")
        pg.evaluate("TC().sessions.push({id:'back',date:ymd(new Date(Date.now()+7*864e5)),fin:true,name:'W',ex:[{n:'Bench Press',s:'3',r:'5',w:'100',sl:[{w:'100',r:'5',d:true}]}]})")
        later=lambda n:json.loads(pg.evaluate("JSON.stringify(pfIns(TC(),ymd(new Date(Date.now()+%d*864e5))).filter(i=>['idle','gone','missed'].includes(i.type)).map(i=>({t:i.type,k:i.key,st:pfInsSt(i)})))"%n))
        chk(K+'D9 client returns (workout on day 7); a month later they go quiet again: a NEW alert appears, the old dismissal does not hide it',later(7+12)==[{'t':'idle','k':'idl','st':''}],later(7+12))
        chk(K+'D10 inactive and archived clients are excluded from the home list',pg.evaluate("""(()=>{const c=TC();c.ar=true;const a=pfInsAll().length;c.ar=false;c.st='inactive';const b=pfInsAll().length;c.st='on hold';const d=pfInsAll().length;c.st='active';return a+'|'+b+'|'+d})()""").split('|')[:2]==['0','0'])
        pg.evaluate("TC().ins={}");pg.evaluate("delete TC().ins")
    else:
        chk(K+'D4 client app: no coaching insights, no home list',ev("pfHome()")=='' and 'No workout for' not in pg.evaluate("document.body.innerText"))
    chk(K+'no page errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for k in ['coach','client']:run(b,k)
    b.close()
sys.exit(chk.done())
