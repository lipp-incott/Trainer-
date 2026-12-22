"""Start a program in any week: assigning, changing the week later, dates, and the week the client app shows (invented data only)."""
import json,sys
from p20_common import *
srv,B=serve();chk=Checks()
SEED="""()=>{while(SH.length)shClose();const c=OWN(),N=['Monday · A','Wednesday · B','Friday · C'],mk=(id,n,wx)=>{const days=N.map((x,i)=>({id:id+i,name:x,ex:[{id:id+'b'+i,n:'Squat',s:'3',r:'5',w:'100'}]})),wd={};
for(let k=1;k<=n;k++){wd[k]={};days.forEach((y,i)=>wd[k][y.id]={name:y.name,ex:k==9&&i==1?[]:[{id:id+k+'_'+i,n:'Squat',s:'3',r:'5',w:String(100+k)}]})}
return{id,name:'Plan '+id,ex:[],days,blk:{weeks:n,rnd:2.5,ov:{},wo:0,...(wx?{wd}:{}),phases:n>4?[{...mkPh('acc',1,4),name:'Base'},{...mkPh('int',5,n),name:'Build'}]:[]}}};
db.tpl=[mk('X',16,1),mk('R',8,0),mk('S',1,0),mk('L',52,1),{id:'P',name:'Plain',ex:[],days:[{id:'p0',name:'A',ex:[{id:'pe',n:'Squat',s:'3',r:'5',w:'100'}]}]}];
c.sessions=[{id:'old',date:'2026-01-05',name:'Old',fin:true,ex:[{n:'Squat',s:'1',r:'5',w:'90',sl:[{r:'5',w:'90',d:true}]}]}];delete c.prg;delete c.pgh;view={t:'client',id:c.id,tab:'train'};sv();R()}"""
TX="()=>SH.length?SH.at(-1).querySelector('.sb').innerText:document.getElementById('app').innerText"
DAY="n=>{const x=new Date(td()+'T00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)}"
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in [(390,844),(320,568)]:
        ctx,pg,errs=open_app(b,B,'coach',w,h);cx,cp,cerr=open_app(b,B,'client',w,h);K='%dpx: '%w;E=pg.evaluate
        S=lambda s,t=250:(pg.click(s),pg.wait_for_timeout(t))
        WK="()=>[pgWk(OWN()),pgWd(OWN().prg,pgWk(OWN())),OWN().prg.start]"
        # the client app works out the week by itself from the shared summary
        cl=lambda:cp.evaluate("s=>{CXA.prog={summary:s};return cxCur()}",E("pubBuild(OWN()).sum"))
        def asg(i,k,d=None):
            E(SEED);E("i=>pgAssign(i,OWN().id)",i);pg.wait_for_timeout(300)
            if k>1:S(".sh .wkc[data-wk='%d']"%k)
            if d:pg.fill('#pgst',d);pg.dispatch_event('#pgst','change')
        asg(0,1);t=E(TX);chk(K+'A1 assigning offers every week, week 1 is chosen',E("document.querySelectorAll('.sh .wkc').length")==16 and 'Week 1 of 16' in t and 'Base' in t and 'skipped' not in t and E("g('pgst').value===td()"),t)
        S(".sh button:has-text('Assign program')",400);chk(K+'A2 week 1 behaves as before',E("OWN().prg.blk.wo")==0 and E(WK)==[1,E("td()"),E("td()")] and cl()==1)
        d0=E(DAY,3);asg(0,1,d0);S(".sh .wkc[data-wk='7']");t=E(TX)
        chk(K+'A3 picking week 7 keeps the typed date and says what happens to weeks 1 to 6',E("g('pgst').value")==d0 and 'Week 7 of 16 · Build' in t and 'Weeks 1 to 6 are skipped, not marked as done' in t,t)
        chk(K+'A4 the sheet fits the screen',E("(()=>{const r=document.querySelector('.sh'),q=r.getBoundingClientRect();return[...r.querySelectorAll('.wkc,button,input')].every(e=>{const x=e.getBoundingClientRect();return x.right<=q.right+1&&x.left>=q.left-1})})()"))
        S(".sh button:has-text('Assign program')",400);chk(K+'A5 a start date in the future still opens on week 7 in both apps, and week 7 begins that day',E(WK)==[7,d0,d0] and cl()==7,(E(WK),cl()))
        asg(0,7);S(".sh button:has-text('Assign program')",400);x=E(WK);t=E(TX)
        chk(K+'B1 week 7 starts today in both apps',x==[7,E("td()"),E("td()")] and cl()==7 and 'Week 7 of 16' in t,(x,cl(),t[:400]))
        chk(K+'B2 nothing is marked as done and logged workouts stay',E("[OWN().sessions.length,pgWkS(OWN(),7).completedWorkouts,pgDone(OWN(),OWN().prg)].join()")=='1,0,6')
        chk(K+'B3 the following weeks count on from there, up to the last week',[E("n=>{const p=OWN().prg,s=p.start,x=new Date(s+'T00:00Z');x.setUTCDate(x.getUTCDate()-n);p.start=x.toISOString().slice(0,10);const r=pgWk(OWN());p.start=s;return r}",n) for n in (6,7,63,70)]==[7,8,16,16])
        E("startP(0,pgWk(OWN()))");pg.wait_for_timeout(400);chk(K+'B4 the first workout is the one of week 7',E("(()=>{const s=OWN().sessions.find(x=>x.pid);return s?s.pwk+'|'+s.ex[0].sl[0].w:document.querySelector('.sh').innerText})()")=='7|107',E("JSON.stringify(OWN().sessions)"))
        chk(K+'B5 the library program itself is unchanged',E("db.tpl[0].blk.wo")==0)
        E("OWN().sessions.find(x=>x.pid).fin=true;OWN().sessions.find(x=>x.pid).ex[0].sl.forEach(s=>s.d=true);view={t:'client',id:OWN().id,tab:'train'};sv();R()");pg.wait_for_timeout(300);s0=E("JSON.stringify([OWN().sessions,OWN().prg.days,OWN().prg.blk.wd,OWN().prg.start])")
        S("button:has-text('Change week')",400);t=E(TX);chk(K+'C1 the program card opens the week list on the current week','Week 7 of 16 · Build · current week' in t and E("[...document.querySelectorAll('.sh button')].find(x=>x.innerText.startsWith('Continue from')).disabled"),t)
        S(".sh .wkc[data-wk='10']");S(".sh button:has-text('Continue from week 10')",400);chk(K+'C2 forward to week 10 in both apps',E("pgWk(OWN())")==10 and cl()==10 and not E("SH.length"))
        S("button:has-text('Change week')",400);S(".sh .wkc[data-wk='3']");S(".sh button:has-text('Continue from week 3')",400);chk(K+'C3 and back to week 3',E("pgWk(OWN())")==3 and cl()==3)
        chk(K+'C4 changing the week touches no workout, no plan and no start date',E("JSON.stringify([OWN().sessions,OWN().prg.days,OWN().prg.blk.wd,OWN().prg.start])")==s0)
        E("n=>{OWN().prg.start=n}",E(DAY,10));E("i=>pgCurGo(OWN().id,i)",5);chk(K+'C5 changing the week before the start date',E(WK)[:2]==[5,E(DAY,10)] and cl()==5,E(WK))
        pg.reload();pg.wait_for_timeout(900);E('()=>{'+OWN_JS+'}');chk(K+'C6 it is still there after reopening',E("pgWk(OWN())")==5)
        asg(1,4);S(".sh button:has-text('Assign program')",400);chk(K+'D1 a block built in the app works the same way',E("pgWk(OWN())")==4 and cl()==4 and E("!OWN().prg.blk.wd"))
        for i in (2,4):
            asg(i,1);chk(K+'D2 a program without weeks to choose is assigned at once: '+str(i),E("!!OWN().prg&&!SH.length"))
        asg(3,1);S(".sh .wkpg button:has-text('W33')");S(".sh .wkc[data-wk='40']");S(".sh button:has-text('Assign program')",400);chk(K+'D3 52 weeks: week 40',E("pgWk(OWN())")==40 and cl()==40)
        chk(K+'Z1 no JavaScript errors',not errs and not cerr,(errs,cerr));ctx.close();cx.close()
    b.close()
sys.exit(chk.done())
