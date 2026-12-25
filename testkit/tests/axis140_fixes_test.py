"""1.4.0 Axis, ChatGPT review of PR 33: (R) rest timer and RIR belong to one client, workout, exercise and set, (U) Resume never drops
unsaved text without asking, (P) planned sets that were never logged count for nothing. Every group runs for a coached client, for the
coach's own My Training and for the client app. Real apps in Chromium, invented data, no cloud."""
from p20_common import *
chk=Checks();srv,B=serve()
BP='Barbell Bench Press - Medium Grip';LR='Lateral Raise';SQ='Barbell Squat'
DATA="""()=>{window.DAY=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};
const S=(n,r,w)=>({n,s:'3',r:String(r),w:String(w),rpe:'',note:'',sl:[1,2,3].map(()=>({r:String(r),w:String(w),d:true}))}),L=(n,r,w)=>({n,s:'3',r:String(r),w:String(w),rpe:'',note:''});
/* one workout of this version, one typed before set lists existed (no sl, no fin), one with a set list that has no "d" at all */
const H=id=>[{id:id+'-old',date:DAY(60),name:'Typed',ex:[L('Barbell Bench Press - Medium Grip',8,100),L('Lateral Raise',12,15)]},{id:id+'-tab',date:DAY(50),name:'Table',ex:[{...L('Lateral Raise',12,15),sl:[1,2,3].map(()=>({r:'12',w:'15'}))}]},{id:id+'-new',date:DAY(20),name:'Logged',fin:true,ex:[S('Barbell Bench Press - Medium Grip',8,105),S('Lateral Raise',12,15)]}];
const o=OWN();o.sessions=H('own');if(!window.PMODE){db.clients=[o,{id:'c1',name:'Maya Chen',goal:'',inj:'',bw:[],gd:3,sessions:H('maya')},{id:'c2',name:'Jordan Reed',goal:'',inj:'',bw:[],gd:3,sessions:H('jordan')}]}
db.tpl=[{id:'t1',name:'Plain',ex:[{n:'Barbell Bench Press - Medium Grip',s:'3',r:'8',w:'300'},{n:'Lateral Raise',s:'2',r:'12',w:'60'}]}];sv();
window.CL=k=>k=='own'?OWN():db.clients.find(c=>c.id==k);window.SHOW=k=>{while(SH.length)shClose();if(window.PMODE){view.tab='train';R()}else{go('client',CL(k).id);setTab(k=='own'?'train':'workout')}};
/* a workout from the template, through the app's own start function */
window.BEGIN=k=>{const c=CL(k);c.sessions=c.sessions.filter(x=>x.date!=td());SHOW(k);mkS(td(),'t0');SHOW(k);return axOpen(C()).id};
window.WIPE=()=>{db.clients.forEach(c=>c.sessions=c.sessions.filter(x=>x.date!=td()));RQ.clear();rtHide();sv();R()};
/* every number the app derives from today's workout, plus totals of the client's whole history */
window.NUM=(k,all)=>{const c=CL(k),s=c.sessions.filter(x=>x.date==td()).at(-1),st=s&&sStats(c,s),sum=o=>Object.values(o).reduce((a,b)=>a+b,0);
 if(all)return JSON.stringify([c.sessions.filter(x=>x.date<td()).map(x=>[x.id,sStats(c,x),vol(x),sum(heat([x])),isDone(c,x)]),rcSets(c).filter(x=>x.date<td()).length]);
 return{sets:st.sets,reps:st.reps,vol:st.vol,pvol:vol(s),ex:st.ex,prs:st.prs.length,heat:sum(heat([s])),rec:rcSets(c).filter(x=>x.sid==s.id).length,hist:hRows(c.id,'Barbell Bench Press - Medium Grip').concat(hRows(c.id,'Lateral Raise')).filter(r=>r.s.id==s.id).reduce((a,r)=>a+r.W.length,0),week:rcVolume(c,{range:7})?rcSets(c).filter(x=>x.date==td()).length:0,load:/300|>60</.test(tLoad(c))?1:0,prAll:prAll(c).filter(p=>p.d==td()).length,done:isDone(c,s)}}}"""
ZERO=dict(sets=0,reps=0,vol=0,pvol=0,ex=0,prs=0,heat=0,rec=0,hist=0,week=0,load=0,prAll=0,done=False)
VIS="(s=>{const e=document.querySelector(s);if(!e)return false;const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return r.width>0&&r.bottom<=innerHeight+1&&!!t&&(e===t||e.contains(t))})"
def fixes(pg,k,who):
    """findings 2 and 3, and the parts of finding 1 one person can meet alone"""
    ev=pg.evaluate;W=pg.wait_for_timeout;T=lambda n,t:'%s %s: %s'%(n,who,t);fin=lambda:(pg.locator('.axa button',has_text='Finish').click(),W(350))
    ask=lambda:ev("document.querySelector('.dlgb')&&document.querySelector('.dlgb').innerText")
    close=lambda:(ev("while(SH.length)shClose()"),W(320))
    # ---- R
    sid=ev('k=>BEGIN(k)',k);W(250);pg.locator('.axk').first.click();W(350)
    o=ev("RT&&RP&&[RT.o.c==C().id,RT.o.s,RT.o.e,RT.o.k,RP.c==C().id,RP.id,RP.n,RP.k]")
    chk(T('R1','the timer and the RIR question carry their client, workout, exercise and set'),o==[True,sid,BP,0,True,sid,BP,0],o)
    e0=ev('RT.end');pg.locator('.axa button',has_text='Pause').click();W(250);strip=ev("(g('axrt')||{}).textContent");ev('axResume()');W(250)
    chk(T('R2','Pause and Resume keep the same timer, question and workout'),strip and ev('RT.end')==e0 and ev('RP.id')==sid and ev('axFocus().id')==sid,(strip,))
    ev("(()=>{const s=axOpen(C());s.ex.reverse();sv();R()})()");W(150);pg.locator('#rb .rir button').nth(2).click();W(200)
    chk(T('R3','the answer reaches the set it was asked about after the exercises were reordered'),ev("axOpen(C()).ex.map(e=>e.sl.map(x=>x.rir||'-').join('')).join()")=='--,2--',ev("axOpen(C()).ex.map(e=>e.sl.map(x=>x.rir||'-').join('')).join()"))
    ev("rtHide();axOpen(C()).ex.reverse();sv();R()");pg.locator('.axk').nth(1).click();W(250);pg.locator('.axk').nth(1).click();W(250)
    chk(T('R4','undoing the set takes its question away'),ev('RP===null') and not ev("!!document.querySelector('.rbq')"))
    # ---- U
    dirty=lambda:(ev("apNew(td(),C().id)"),W(350),pg.fill('#an','Typed, not saved'),W(60))
    if ev('!window.PMODE'):
        ev("rt(60,'x',{c:C().id,s:axOpen(C()).id})");ev("axPause()");W(150);before=ev("JSON.stringify(db.clients)");dirty()
        chk(T('U1','Resume can be reached under an open form'),ev(VIS+"('#axr button')"))
        pg.click('#axr button');W(250);a=ask()
        chk(T('U2','Resume over typed text asks first'),a and 'Leave without saving?' in a and ev('SH.length')==1,a)
        pg.click('#mx');W(200);chk(T('U3','Stay keeps the form and every character, and the workout stays paused'),ev("g('an').value")=='Typed, not saved' and ev('SH.length')==1 and ev('!axFocus()'))
        pg.click('#axr button');W(250);pg.click('#mo');W(450)
        chk(T('U4','Leave drops only the form and opens the right workout'),ev('SH.length')==0 and ev('axFocus()&&axFocus().id')==sid and ev("JSON.stringify(db.clients)")==before)
        ev("axPause()");W(100);ev("apNew(td(),C().id)");W(350);pg.click('#axr button');W(400);chk(T('U5','a form nobody typed in does not ask'),not ask() and ev('!!axFocus()'))
        ev("axPause()");W(100);ev("sumS(C().sessions.find(x=>x.date<td()&&x.fin).id)");W(350);pg.locator('.smn textarea').first.fill('Felt strong');W(60);pg.click('#axr button');W(400)
        chk(T('U6','notes that save while typing do not ask and are kept'),not ask() and ev('!!axFocus()') and ev("JSON.stringify(C().sessions.find(x=>x.date<td()&&x.fin).sn||{})").count('Felt strong')==1)
    else:
        # the client app has no strip over its pop-ups; every Resume button calls the same function
        ev("axPause()");W(100);ev("ask0=0;sheet('Form',()=>'<input id=an>')");W(350);pg.fill('#an','Typed, not saved');W(60);ev('axResume()');W(200);a=ask();pg.click('#mx');W(150);s1=ev("g('an').value")
        chk(T('U2','Resume over typed text asks first, Stay keeps it'),a and 'Leave without saving?' in a and s1=='Typed, not saved' and ev('!axFocus()'),(a,s1))
        ev('axResume()');W(200);pg.click('#mo');W(400);chk(T('U4','Leave drops the form and opens the workout'),ev('SH.length')==0 and ev('axFocus()&&axFocus().id')==sid)
        ev("axPause()");W(100);ev("sheet('Form',()=>'<input id=an>')");W(300);ev('axResume()');W(400);chk(T('U5','a form nobody typed in does not ask'),not ask() and ev('!!axFocus()'))
    # ---- P
    ev('WIPE()');h0=ev('k=>NUM(k,1)',k);raw=ev("k=>JSON.stringify(CL(k).sessions)",k)
    sid=ev('k=>BEGIN(k)',k);W(250);n=ev('k=>NUM(k)',k);n['done']=False
    chk(T('P1','a started workout shows 0 of 5 planned sets and none of them is in a total'),'0 of 5 sets' in ev("document.querySelector('.axpg').innerText") and n==ZERO,n)
    fin();t=ev("SH.length?SH.at(-1).innerText:''");chk(T('P2','finishing an untouched workout asks first'),'No sets are logged in this workout yet' in t and ev("!axOpen(C()).fin&&g('fq-rm').disabled"),t)
    pg.click('#fq-keep');W(400);chk(T('P3','Keep logging returns to the open workout'),ev('axFocus()&&axFocus().id')==sid)
    fin();pg.click('#fq-any');W(500);n=ev('k=>NUM(k)',k);t=ev("SH.at(-1).innerText")
    chk(T('P4','finished untouched it stays in the log and counts for nothing, not as a completed workout either'),n==ZERO and 'Workout saved' in t and 'Workout complete' not in t and ev("s=>C().sessions.filter(x=>x.id==s&&x.fin).length",sid)==1,(n,t[:200]))
    close();ev('WIPE()')
    sid=ev('k=>BEGIN(k)',k);W(250);pg.locator('.axk').first.click();W(300);ev('rtHide()');fin();t=ev("SH.at(-1).innerText")
    chk(T('P5','one set of one exercise: the check names the untouched exercise and the open sets'),'1 exercise has no completed sets' in t and '1 of 3 sets done' in t,t)
    pg.click('#fq-any');W(500);n=ev('k=>NUM(k)',k);chk(T('P6','only the logged set counts: 1 set, 8 reps, 2,400 lb, 1 record exercise, 1 recovery set'),[n[x] for x in ['sets','reps','vol','pvol','ex','rec','hist','done']]==[1,8,2400,2400,1,1,1,True] and n['prs']==n['prAll']==1,n)
    t=ev("SH.at(-1).innerText");chk(T('P7','the summary says No completed sets for the other exercise'),'No completed sets' in t and '60' not in ev("[...document.querySelectorAll('.smx')].at(-1).innerText"),t[:300])
    chk(T('P8','the plan itself is kept next to what was done'),ev("s=>C().sessions.find(x=>x.id==s).ex.map(e=>[e.s,e.r,e.w,e.sl.filter(x=>x.d===true).length,e.sl.filter(x=>x.d===false).length].join('/')).join()",sid)=='3/8/300/1/2,2/12/60/0/2')
    tx=ev("()=>{let t='';const o=navigator.share;Object.defineProperty(navigator,'share',{configurable:true,value:x=>{t=x.text;return Promise.resolve()}});share(C().sessions.filter(x=>x.date==td()).at(-1).id);return t}")
    chk(T('P9','a shared recap lists the logged set only'),tx.count('300×8')==1 and 'not logged' in tx,tx)
    close();ev('WIPE()');ev('k=>BEGIN(k)',k);W(200);pg.locator('.axk').first.click();W(250);ev('rtHide()');fin();pg.click('#fq-rm');W(500)
    chk(T('P10','Remove empty exercises also removes one that was never opened'),ev("C().sessions.filter(x=>x.date==td()).at(-1).ex.map(e=>e.n).join()")==BP and ev('k=>NUM(k)',k)['sets']==1)
    close();ev('WIPE()');ev('k=>BEGIN(k)',k);ev("(()=>{const s=axOpen(C());s.ex.forEach(e=>e.sl.forEach(x=>x.d=true));sv();R()})()");W(150);fin();t=ev("SH.at(-1).innerText")
    chk(T('P11','a complete workout finishes without a question and counts in full'),'Workout complete' in t and ev('k=>NUM(k)',k)['sets']==5,t[:120])
    # a blank workout: no exercises at all
    BL="k=>{const c=CL(k);SHOW(k);startW();const r=[...document.querySelectorAll('button.stc')].find(b=>/stGo\\('b/.test(b.getAttribute('onclick')||''));r.click();SHOW(k);const s=axOpen(CL(k));return [s.id,s.ex.length]}"
    close();ev('WIPE()');cnt="k=>{const c=CL(k),D=document.createElement('div');D.innerHTML=tLoad(c);return JSON.stringify([cDone(c),prAll(c).length,rcSets(c).length,wkSets(c),D.innerText])}";c0=ev(cnt,k)
    sid,nx=ev(BL,k);W(300);fin();t=ev("SH.length?SH.at(-1).innerText:''")
    chk(T('P16','finishing a blank workout asks first, like one without logged sets'),nx==0 and 'No sets are logged in this workout yet' in t and ev("s=>!C().sessions.find(x=>x.id==s).fin&&g('fq-rm').disabled",sid),(nx,t))
    pg.click('#fq-keep');W(400);chk(T('P17','Keep logging returns to the open blank workout'),ev('axFocus()&&axFocus().id')==sid)
    fin();pg.click('#fq-any');W(500);t=ev("SH.at(-1).innerText");n=ev('k=>NUM(k)',k)
    chk(T('P18','finished blank it is saved as Not logged, never as complete'),'Workout saved' in t and 'Workout complete' not in t and n==ZERO and ev("s=>{const c=C(),x=c.sessions.find(y=>y.id==s);return x.fin===true&&kSt({c,s:x})=='nl'}",sid),(n,t[:200]))
    close();pages=[]
    for tb in (['home','train','hist'] if k=='own' else ['overview','workout','log']):ev('t=>setTab(t)',tb);W(150);pages.append(ev("g('app').innerText"))
    chk(T('P19','no page of this person calls it complete, and no total or completed count moved'),not any('workout complete' in x.lower() for x in pages) and ev(cnt,k)==c0,(ev(cnt,k),c0))
    ev(BL,k);W(250);pg.locator('.addx').click();W(400);ev("[...document.querySelectorAll('#pl .pkr')][0].click()");pg.locator('#pkft button.p').click();W(400);pg.locator('.axs input[data-f=r]').first.fill('8');ev("(()=>{const s=axOpen(C());s.ex[0].sl.forEach(x=>{x.d=true});sv();R()})()");W(150);fin();t=ev("SH.at(-1).innerText")
    chk(T('P20','a blank workout that got an exercise and logged sets still finishes as complete, without a question'),'Workout complete' in t and ev('k=>isDone(CL(k),CL(k).sessions.at(-1))',k),t[:150])
    # a workout started in the version before this one (no set lists yet) and finished in this one
    close();ev('WIPE()');ev("k=>{CL(k).sessions.push({id:'mid',date:td(),name:'Mid',ex:[{n:'Barbell Bench Press - Medium Grip',s:'3',r:'8',w:'300',rpe:'',note:''},{n:'Lateral Raise',s:'2',r:'12',w:'60',rpe:'',note:''}]});sv();SHOW(k)}",k);W(250)
    n=ev('k=>NUM(k)',k);n['done']=False;pg.locator('.axk').nth(3).click();W(250);ev('rtHide()');fin();pg.click('#fq-any');W(450);m=ev('k=>NUM(k)',k)
    chk(T('P12','a workout started before the update: nothing counts until logged, then only what was logged'),n==ZERO and [m['sets'],m['vol'],m['rec'],m['done']]==[1,720,1,True],(n,m))
    close();ev('WIPE()')
    # one started and never logged, looked at the next day
    ev("k=>{BEGIN(k);axOpen(C()).date=DAY(1);sv();R()}",k);q=ev("k=>{const c=CL(k),s=c.sessions.at(-1);return [sStats(c,s).sets,vol(s),Object.keys(heat([s])).length,rcSets(c).filter(x=>x.sid==s.id).length,isDone(c,s)]}",k)
    chk(T('P13','started, never logged and left overnight: still nothing, and not a completed workout'),q==[0,0,0,0,False],q)
    ev("k=>{const c=CL(k);c.sessions=c.sessions.filter(x=>x.date!=DAY(1));sv();R()}",k)
    ev("SHOW(%s)"%json.dumps(k));ev("setTab('log')");W(250)
    chk(T('P14','older workouts keep their stored data and every number, set lists or not'),ev('k=>NUM(k,1)',k)==h0 and ev("k=>JSON.stringify(CL(k).sessions)",k)==raw)
    z=json.loads(h0)[0];chk(T('P15','typed history without set lists still counts as completed'),z[0][1]['sets']==6 and z[0][1]['vol']==2940 and z[0][2]==2940 and z[0][4] is True and z[1][2]==540 and z[1][3]>0,z[:2])
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx,pg,errs=open_app(b,B,'coach');ev=pg.evaluate;W=pg.wait_for_timeout;ev(DATA);W(300)
    # ---- several people at once
    S={k:ev('k=>BEGIN(k)',k) for k in ['c1','c2','own']};ev('RQ.clear();rtHide()')
    go=lambda k:(ev('k=>SHOW(k)',k),W(200));st=lambda:ev("[RT&&RT.o.s,RP&&RP.id,!!document.querySelector('#rb.on')]")
    go('c1');pg.locator('.axk').first.click();W(300);end1=ev('RT.end');chk('T1 client A: timer and question on',st()==[S['c1'],S['c1'],True],st())
    go('c2');chk('T2 client B shows neither A’s timer nor A’s question',st()==[None,None,False] and 'Rest ·' not in ev("document.body.innerText"),st())
    ev("rateSet('0');rtSkip();rtAdd(30);rtPz();setNext(500);rbX()");go('c1')
    chk('T3 nothing pressed at B reached A: same timer, no answer, same weights',ev('RT.end')==end1 and ev('!RT.p') and ev("!axOpen(C()).ex[0].sl[0].rir&&axOpen(C()).ex[0].sl.every(x=>x.w=='300')") and st()==[S['c1'],S['c1'],True],st())
    go('c2');pg.locator('.axk').nth(3).click();W(300);chk('T4 B’s own timer runs next to A’s',st()==[S['c2'],S['c2'],True] and ev("RT.o.e")==LR and ev("rtOf('c1').end")==end1)
    pg.locator('#rb .rir button').nth(4).click();W(150);chk('T5 rating at B is stored on B’s set only',ev("CL('c2').sessions.at(-1).ex[1].sl[0].rir")=='0' and ev("CL('c1').sessions.at(-1).ex.every(e=>e.sl.every(x=>!x.rir))"))
    ev('rtPz()');l2=ev('rtLeft()');go('own');chk('T6 My Training shows neither',st()==[None,None,False],st());pg.locator('.axk').first.click();W(300);chk('T7 My Training has its own timer',st()==[S['own'],S['own'],True])
    go('c2');chk('T8 B’s paused timer comes back paused, at the same time',ev('RT.p')==1 and abs(ev('rtLeft()')-l2)<.01,ev('RT'))
    pg.locator('.axa button',has_text='Finish').click();W(350);pg.click('#fq-any');W(450)
    chk('T9 finishing B stops B’s timer only',ev("[!!rtOf('c1'),!!rtOf('c2'),!!rtOf(OWN().id)].join()")=='true,false,true' and ev("rtOf('c1').end")==end1);ev("while(SH.length)shClose()");W(300)
    go('c1');chk('T10 A continues with timer, question, sets and workout untouched',st()==[S['c1'],S['c1'],True] and ev('RT.end')==end1 and ev("axOpen(C()).ex.flatMap(e=>e.sl).filter(x=>x.d).length")==1)
    pg.locator('.axa button',has_text='Pause').click();W(200);ev("OWN().ar=1;go('hub')");W(250);r=ev("[g('axr').innerText,(g('axrt')||{dataset:{}}).dataset.c,!!document.querySelector('#rb.on')]")
    chk('T11 Today: the strip names client A with A’s own timer, no bar',r[0].startswith('Maya Chen') and r[1]=='c1' and not r[2],r);t1=ev("g('axrt').textContent");W(1300);chk('T12 that timer keeps counting there',ev("g('axrt').textContent")!=t1)
    ev("go('client','c2');setTab('overview')");W(250);chk('T13 inside client B no strip shows A’s workout or timer','rest' not in ev("g('axr').innerText") and 'Maya' not in ev("g('axr').innerText"),ev("g('axr').innerText"))
    # A's rest ends while B is on screen
    ev("window.BEEPS=0;beep=()=>{BEEPS++};rtOf('c1').end=Date.now()+200");W(700);chk('T14 a rest that ends off screen sounds once and shows nothing',ev('BEEPS')==1 and ev("rtOf('c1')===null") and st()==[None,None,False],(ev('BEEPS'),st()))
    ev("go('hub')");W(150);ev("axResume('c1')");W(300);chk('T15 Resume for A: right workout, its question still open, no timer',st()==[None,S['c1'],True] and ev('axFocus().id')==S['c1'],st())
    pg.locator('#rb .rir button').nth(1).click();W(150);chk('T16 the late answer lands on A’s set',ev("CL('c1').sessions.at(-1).ex[0].sl[0].rir")=='3')
    ev('delete OWN().ar');go('own');chk('T17 My Training still has its own',st()[0]==S['own'] and st()[1]==S['own'],st())
    go('c1');ev("OWN().sessions=OWN().sessions.filter(x=>x.date!=td());sv();R()");W(150);chk('T18 a deleted workout takes its timer along',ev('RQ.size')==0,ev('RQ.size'))
    # Resume with unsaved text, two open workouts: the right one opens
    ev("WIPE();BEGIN('c2');BEGIN('c1');axPause();setTab('body')");ev("rt(60,'x',{c:'c1',s:axOpen(C()).id})");W(150);ev("R();apNew(td(),'c1')");W(350);pg.fill('#an','abc');pg.click('#axr button');W(250);pg.click('#mo');W(400)
    chk('T19 Leave from a form opens this client’s workout, not the other open one',ev("view.id=='c1'&&axFocus()&&axFocus().id==CL('c1').sessions.at(-1).id"));ev('WIPE()')
    for k,who in [('c1','coach'),('own','My Training')]:fixes(pg,k,who)
    # dashboards and imports
    ev("WIPE();BEGIN('c1');BEGIN('c2');go('hub')");W(250);n0=ev("(c=>[wkSets(c).push,wkMu(c).chest||0,JSON.stringify(heat(c.sessions.filter(s=>s.date==td())))])(CL('c1'))");chk('P21 weekly set targets and muscle maps ignore started, unlogged workouts',n0==[0,0,'{}'],n0)
    ev("WIPE();SHOW('c1');setTab('log');openImp()");W(300);ev("(()=>{const d=new Date();g('it').value=(d.getMonth()+1)+'/'+d.getDate()+'\\nBench 3x8 100';g('im').value='c1';doImp2()})()");W(300);q=ev("(c=>{const s=c.sessions.at(-1);return [s.date==td(),sStats(c,s).sets,isDone(c,s),!!axOpen(c)]})(CL('c1'))")
    chk('P22 a log pasted with today’s date counts as done work, not as an open plan',q==[True,3,True,False],q)
    chk('Z1 no page errors (coach)',not errs,errs);ctx.close()
    ctx,pg,errs=open_app(b,B,'client');pg.evaluate(DATA);pg.wait_for_timeout(300);fixes(pg,'own','client app')
    chk('Z2 no page errors (client app)',not errs,errs);b.close()
sys.exit(chk.done())
