"""Regression: existing workout history, program assignment and plan calculations must behave exactly as before Phase 20.
Differential test: the same scenario runs on the saved pre-Phase-20 app (fixtures/coach-before-phase20.html) and on the current app."""
import sys,json
from p20_common import *
srv,B=serve();chk=Checks()
GRID="""()=>{const out=[];const types=['hyp','str','end','pow','dl','rec'];
const exs=[{id:'a',s:'3',r:'8-12',w:'100'},{id:'b',s:'4',r:'5',w:'60.5',pr:{m:'w',a:2.5,ev:1,ok:true}},{id:'c',s:'3',r:'6-10',w:'40',pr:{m:'r',a:2.5,ev:1,ok:true}},{id:'d',s:'2',r:'10',w:'',pr:{m:'s',a:1,ev:2,ok:true}},{id:'e',s:'3',r:'5',w:'80',pr:{m:'w',a:5,ev:2,ok:false}},{id:'f',s:'5',r:'3',w:'120',rest:'200',tp:'30X0',rir:'1'}];
for(let n=1;n<=12;n++){const ph=[];let f=1;types.forEach((t,i)=>{if(f>n)return;const to=Math.min(n,f+1);ph.push(mkPh(t,f,to));f=to+1});
 const b={weeks:n,rnd:2.5,ov:{'2|a':{w:'101'},'3|b':{s:'9'}},wo:0,phases:ph.map((p,i)=>({...p,id:'ph'+i}))};
 for(let k=1;k<=n;k++)exs.forEach(e=>{const q=pgPlan(b,k,e);delete q.why;out.push([n,k,e.id,q])})}
return JSON.stringify({pht:Object.fromEntries(types.map(k=>[k,PHT[k]])),out})}"""
STAGE1="""()=>{const c=ownC();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};const set=(r,w)=>({r:String(r),w:String(w),d:true});
c.sessions=[{id:'h1',date:D(40),name:'Legacy',fin:true,ex:[{n:'Bench',s:'3',r:'5',w:'90',sl:[set(5,90)]}]},{id:'h2',date:D(20),name:'Legacy 2',fin:true,pid:'oldp',pdi:'od',pwk:2,pph:'str',ex:[{n:'Squat',s:'3',r:'5',w:'120',sl:[set(5,120)]}]}];c.pgh=[{id:'oldp',name:'Old program',start:D(60),end:D(30),days:[{id:'od',name:'Old day',ex:[{n:'Squat',s:'3',r:'5',w:'110'}]}]}];delete c.prg;
db.tpl=db.tpl||[];db.tpl.push({id:'tA',name:'Block A',ex:[],days:[{id:'t1',name:'Push',ex:[{id:'x1',n:'Bench',s:'4',r:'5',w:'100',pr:{m:'w',a:5,ev:1,ok:true}}]},{id:'t2',name:'Pull',ex:[{id:'x2',n:'Row',s:'3',r:'8',w:'80'}]}],blk:{weeks:4,rnd:2.5,ov:{},wo:0,phases:[mkPh('hyp',1,3),mkPh('dl',4,4)]}});
db.tpl.push({id:'tB',name:'Plain B',ex:[],days:[{id:'t3',name:'Full',ex:[{id:'x3',n:'Squat',s:'5',r:'5',w:'120'}]}]});
window.__A=db.tpl.length-2;window.__B=db.tpl.length-1;view={t:'client',id:c.id,tab:'train'};sv();R();pgAssign(window.__A,c.id)}"""
NORM="""()=>{const c=ownC();const m={};let n=0;const id=x=>x==null?x:(m[x]??(m[x]='#'+(++n)));
return JSON.stringify({sessions:c.sessions.map(s=>({date:s.date,name:s.name,fin:!!s.fin,pid:id(s.pid),pdi:id(s.pdi),pwk:s.pwk||0,pph:s.pph||'',ex:s.ex.map(e=>[e.n,e.s,e.r,e.w,(e.sl||[]).length])})),
pgh:(c.pgh||[]).map(h=>({id:id(h.id),name:h.name,ended:!!h.end,blk:h.blk?{weeks:h.blk.weeks,ph:h.blk.phases.map(p=>p.t+p.from+'-'+p.to)}:null,days:h.days.map(d=>d.name+':'+d.ex.map(e=>e.n+e.s+e.r+e.w).join())})),
prg:c.prg?{id:id(c.prg.id),name:c.prg.name,src:c.prg.src,days:c.prg.days.map(d=>d.name+':'+d.ex.map(e=>e.n+'/'+e.s+'/'+e.r+'/'+e.w+'/'+(e.pr?e.pr.ok:'-')).join()),blk:c.prg.blk?c.prg.blk.weeks:0}:null,tpl:db.tpl.length})}"""
def scenario(b,url):
    ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B+url);pg.wait_for_timeout(1500)
    st={}
    st['grid']=json.loads(pg.evaluate(GRID))
    pg.evaluate(STAGE1);pg.wait_for_timeout(400);
    # a block now asks for the week and the start date; week 1 and today are preselected and must give the same result as before Phase 20
    pg.evaluate("(()=>{const x=[...document.querySelectorAll('.sh button')].find(x=>x.innerText=='Assign program');x&&x.click()})()");pg.wait_for_timeout(400);st['assigned']=json.loads(pg.evaluate(NORM))
    pg.evaluate("startP(0,2)");pg.wait_for_timeout(500);st['started']=json.loads(pg.evaluate(NORM))
    pg.evaluate("()=>{const c=ownC();c.sessions.at(-1).fin=true;sv();R()}")
    pg.evaluate("pgAssign(window.__B,ownC().id)");pg.wait_for_timeout(300);pg.evaluate("(()=>{const m=document.querySelector('#mo');m&&m.click()})()");pg.wait_for_timeout(400);st['replaced']=json.loads(pg.evaluate(NORM))
    pg.evaluate("startP(0)");pg.wait_for_timeout(400);st['plain_started']=json.loads(pg.evaluate(NORM))
    pg.evaluate("()=>{ownC().sessions.at(-1).fin=true;sv()}");pg.evaluate("pgEnd(ownC().id)");pg.wait_for_timeout(300);pg.evaluate("(()=>{const m=document.querySelector('#mo');m&&m.click()})()");pg.wait_for_timeout(400);st['ended']=json.loads(pg.evaluate(NORM))
    ctx.close();return st,errs
with sync_playwright() as p:
    b=p.chromium.launch()
    old,e1=scenario(b,'__fixtures__/coach-before-phase20.html');new,e2=scenario(b,'index.html');b.close()
chk('X1 scenario produced real data on the baseline (not an empty comparison)',len(old['grid']['out'])==468 and len(old['started']['sessions'])==3 and old['replaced']['pgh'][-1]['name']=='Block A',str(old['started'])[:200])
chk('X2 original six phase types identical to the baseline',old['grid']['pht']==new['grid']['pht'])
chk('X3 468 plan calculations identical to the baseline (all 6 phases, all progression types, week edits)',old['grid']['out']==new['grid']['out'])
chk('X4 assigning a block program: same program, history untouched',old['assigned']==new['assigned'],(old['assigned'],new['assigned']))
chk('X5 starting a block workout: same session, week and phase link',old['started']==new['started'],(old['started']['sessions'][-1],new['started']['sessions'][-1]))
chk('X6 replacing the program archives the block and keeps workouts',old['replaced']==new['replaced'])
chk('X7 plain program workout logs as before',old['plain_started']==new['plain_started'])
chk('X8 ending a program moves it to history as before',old['ended']==new['ended'])
chk('X9 legacy workouts with and without block links are untouched',new['ended']['sessions'][0].get('pid') is None and new['ended']['sessions'][1]['pwk']==2 and new['ended']['sessions'][1]['pph']=='str')
chk('no page errors on either build',not e1 and not e2,(e1,e2))
sys.exit(chk.done())
