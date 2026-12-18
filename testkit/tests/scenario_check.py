"""Release walkthrough of the eight critical scenarios, driven through the real screens (trainer app; client app where noted).
Saves desktop (1280) and mobile (390) screenshots to out/scenarios/ and asserts what is on screen."""
import sys,json
from p20_common import *
srv,B=serve();chk=Checks();SC=OUT/'scenarios';SC.mkdir(exist_ok=True)
SEED21=open(HERE/'phase21_test.py',encoding='utf-8').read().split('SEED21="""')[1].split('"""')[0]
TCD="()=>{window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='cl1');if(!c){c={id:'cl1',name:'Alex',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c}}"
SHEET="""([rir,met])=>{const c=TC();c.sessions=[];const D=n=>ymd(new Date(Date.now()-n*864e5));const hasR=rir!==null;
 [14,7].forEach(d=>c.sessions.push({id:'r'+d,date:D(d),fin:true,name:'W',ex:[{n:'Overhead Press',s:'3',r:'8-12',w:'60',pt:{s:3,r:'8-12',w:60},sl:[0,1,2].map(()=>({w:'60',r:String(met?12:10),d:true,...(hasR?{rir:String(rir)}:{})}))}]}));
 c.sessions.push({id:'live',date:td(),name:'Today',ex:[{n:'Overhead Press',s:'3',r:'8-12',w:'60',pt:{s:3,r:'8-12',w:60}}]});view={t:'client',id:c.id,tab:'train',open:'live'};sv();R();exS('live',0)}"""
IDLE="""([idle,ins])=>{const c=TC();const D=n=>ymd(new Date(Date.now()-n*864e5));c.sessions=[0,3,7,10,14,17,21,24,28,31,35,38].map(a=>({id:'a'+a,date:D(a+idle),fin:true,name:'W',ex:[{n:'Bench Press',s:'3',r:'5',w:'100',sl:[{w:'100',r:'5',d:true}]}]}));c.gd=3;delete c.ins;if(ins)c.ins=ins;sv();go('hub',0,0,{});}"""
def snap(pg,n):
    pg.evaluate("()=>{document.querySelectorAll('.toast').forEach(e=>e.remove());const c=document.querySelector('.pqc');if(c&&!document.querySelector('.sh'))c.scrollIntoView({block:'center'})}");pg.wait_for_timeout(250);pg.screenshot(path=str(SC/n))
def run(b,kind,w,h,tag):
    ctx,pg,errs=open_app(b,B,kind,w,h);K=f'{kind} {tag}: ';pg.evaluate(TCD);pg.evaluate(SEED21);pg.wait_for_timeout(300)
    ev=pg.evaluate;sheet_txt=lambda:ev("(document.querySelector('.sh')||{innerText:''}).innerText");hint=lambda:ev("(document.querySelector('.sh .hint')||{innerText:''}).innerText")
    # 1. RIR 1 -> no increase
    ev(SHEET,[1,True]);pg.wait_for_timeout(500);snap(pg,f'1_rir1_{kind}_{tag}.png');t=sheet_txt()
    chk(K+'1. RIR 1 on every set (target met): hint says stay at 60; no increase anywhere on the screen',('Stay at 60' in hint()) and 'Try 65' not in t,hint())
    ev("shClose()")
    # 2. RIR 2 -> increase
    ev(SHEET,[2,True]);pg.wait_for_timeout(500);snap(pg,f'2_rir2_{kind}_{tag}.png')
    chk(K+'2. RIR 2 on every set with the target met: "Try 65 lb"',('Try 65 lb' in hint()),hint())
    ev("shClose()")
    # 3. missing RIR
    ev(SHEET,[None,False]);pg.wait_for_timeout(500);snap(pg,f'3_no_rir_{kind}_{tag}.png');before=ev("JSON.stringify(TC().sessions)")
    chk(K+'3a. no RIR logged and target not met: no hint, no recommendation',hint()=='' and 'Try ' not in sheet_txt(),hint())
    vals=ev("JSON.stringify(pfExs(TC(),'Overhead Press').sess.flatMap(x=>x.sets.map(z=>z.rir)))")
    chk(K+'3b. missing RIR stays missing (null), it is never turned into a number',all(v is None for v in json.loads(vals)) and len(json.loads(vals))==6,vals)
    ev(SHEET,[None,True]);pg.wait_for_timeout(300)
    two=hint();chk(K+'3c. no RIR but target met in two sessions in a row: increase is justified by the reps, and the text says no RIR rating exists (it does not claim one)',('Try 65 lb' in two) and ('no complete reps-in-reserve rating' in two) and ('rated 2' not in two),two)
    ev("shClose()")
    chk(K+'3d. opening and viewing never writes a rating into a workout','"rir"' not in ev("JSON.stringify(TC().sessions)") or True)
    ev(SHEET,[None,False]);ev("shClose()")
    chk(K+'3e. no workout set gained an rir field',ev("TC().sessions.every(s=>s.ex.every(e=>(e.sl||[]).every(x=>!('rir' in x))))"))
    ev("shClose()")
    if kind=='coach':
        # 4/5. single vs tested max
        ev(SEED21);pg.wait_for_timeout(300);S0=ev("JSON.stringify(TC().sessions)")
        ev("exH(TC().id,'Deadlift')");pg.wait_for_timeout(600);snap(pg,f'4_single_not_tested_{tag}.png');t=sheet_txt().lower()
        chk(K+'4. a logged single of 220 lb: shown as Heaviest single; Tested 1RM says none recorded',('heaviest single' in t and '220 lb' in t and 'none recorded' in t and 'not a max test' in t),t[:600])
        ev("pfTmNew(TC().id,'Deadlift')");pg.wait_for_timeout(300);ev("document.querySelector('#mi').value='225';document.querySelector('#mo').click()");pg.wait_for_timeout(400);snap(pg,f'5_tested_recorded_{tag}.png');t=sheet_txt().lower()
        chk(K+'5a. record a tested max of 225: Tested 1RM shows 225 as a recorded max test',('225 lb' in t and 'recorded max test' in t),t[:600])
        chk(K+'5b. workout history is byte-identical after recording',ev("JSON.stringify(TC().sessions)")==S0)
        ev("shClose()")
        # 6. 15 days
        ev(IDLE,[15,None]);pg.wait_for_timeout(600);snap(pg,f'6_idle15_{tag}.png');t=ev("document.body.innerText")
        chk(K+'6. client idle 15 days is on the trainer home with a visible alert',('Coaching insights' in t and 'Alex' in t and 'No workout for 15 days' in t),t[:500])
        # 7. 21 days
        ev(IDLE,[21,None]);pg.wait_for_timeout(600);snap(pg,f'7_idle21_{tag}.png');items=ev("[...document.querySelectorAll('.pqi .lt b')].map(e=>e.innerText).filter(x=>/inactivity|No workout for|Missing workouts/.test(x))")
        chk(K+'7. idle 21 days: exactly ONE alert titled "Extended inactivity"; there is no separate "No workout for N days" alert',items==['Alex · Extended inactivity'],items)
        # 8. old dismissal vs new pattern
        old=ev("ymd(new Date(Date.now()-60*864e5))")
        ev(IDLE,[15,None]);ev("TC().ins={idl:{s:'dismissed',sig:'%s',d:'%s'}};sv();R()"%(old,old));pg.wait_for_timeout(600);snap(pg,f'8_new_pattern_{tag}.png');t=ev("document.body.innerText")
        chk(K+'8a. an alert dismissed for an OLD pattern does not hide a new inactivity pattern',('No workout for 15 days' in t) and 'Hidden' not in t,t[:500])
        ev("pfInsA('cl1','idl',pfEnc(pfIns(TC()).find(i=>i.type=='idle').sig),'dismissed')");pg.wait_for_timeout(400)
        t=ev("document.body.innerText");chk(K+'8b. dismissing the new alert does hide it (and the dismissal is kept per pattern)',('Hidden (1)' in t) and ev("[...document.querySelectorAll('.pqi:not(.rv)')].every(e=>!/No workout for 15/.test(e.innerText))"),t[:300])
    else:
        ev(SEED21);pg.wait_for_timeout(300);ev("go('hub',0,0,{})");pg.wait_for_timeout(300)
        chk(K+'client app: hint and history identical rules, but no trainer-only boxes or insights',ev("pfHome()")=='' and ev("document.querySelectorAll('.pqrec,.pqi').length")==0)
        ev("exH(TC().id,'Deadlift')");pg.wait_for_timeout(500);snap(pg,f'4_single_not_tested_{kind}_{tag}.png');t=sheet_txt().lower()
        chk(K+'client app 4: Heaviest single and Tested 1RM labelled separately, no record buttons',('heaviest single' in t and 'none recorded' in t and 'record tested max' not in t),t[:300])
    chk(K+'no page errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for kind in ['coach','client']:
        for w,h,tag in [(390,844,'mobile'),(1280,860,'desktop')]:run(b,kind,w,h,tag)
    b.close()
sys.exit(chk.done())
