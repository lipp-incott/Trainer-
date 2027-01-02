"""1.4.0 Axis: coach tabs, client workspace bar, pause and resume, logging on the workout page, multi-exercise picker,
isolation between clients and My Training, widths. Real apps in Chromium, invented data, no cloud.
Not covered here: a real iPhone (safe areas, keyboard, swipe feel)."""
from p20_common import *
chk=Checks();srv,B=serve()
DATA="""()=>{const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};const S=(n,r,w,v)=>({n,s:'3',r:String(r),w:String(w),...(v?{v}:{}),sl:[1,2,3].map(()=>({r:String(r),w:String(w),d:true}))});
const ses=(id,k)=>[9,6,3].map((d,i)=>({id:id+i,date:D(d),name:id+' day '+i,fin:true,ex:[S('Barbell Bench Press - Medium Grip',8,100+k+i*5),S('Lateral Raise',12,15)]}));
if(window.PMODE){OWN().sessions=ses('own',50)}else{const o=OWN();o.sessions=ses('own',50);db.clients=[o,{id:'c1',name:'Maya Chen',goal:'Strength',inj:'',bw:[],gd:3,sessions:ses('maya',0)},{id:'c2',name:'Jordan Reed',goal:'',inj:'',bw:[],gd:3,sessions:ses('jordan',20)}]}
sv();go('hub')}"""
OPEN="""id=>{const c=db.clients.find(x=>x.id==id)||OWN();c.sessions=c.sessions.filter(x=>x.date!=td());c.sessions.push({id:'w-'+c.id,date:td(),name:'Session',ex:[{n:'Barbell Bench Press - Medium Grip',s:'3',r:'8',w:'115',rpe:'',note:''},{n:'Lateral Raise',s:'2',r:'12',w:'15',rpe:'',note:''}]});sv();if(!window.PMODE)go('client',c.id);view.tab=NT(c)?'train':'workout';R()}"""
VIS="(s=>{const e=document.querySelector(s);if(!e)return false;const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return r.width>0&&r.bottom<=innerHeight+1&&!!t&&(e===t||e.contains(t))})"
with sync_playwright() as p:
    b=p.chromium.launch()
    # ---- coach ----
    ctx,pg,errs=open_app(b,B,'coach');ev=pg.evaluate;W=pg.wait_for_timeout;ev(DATA);W(300)
    nav=lambda:ev("[...document.querySelectorAll('#nv button')].map(e=>e.innerText.trim()).join()");app=lambda:ev("document.getElementById('app').innerText")
    vis=lambda s:ev(VIS+'(%s)'%json.dumps(s));tab=lambda t:(pg.locator('#nv button',has_text=t).click(),W(250));close=lambda:(ev("while(SH.length)shClose()"),W(320))
    chk('A1 coach tabs',nav()=='Today,Clients,Programs,Library,More',nav())
    ok=[]
    for t,v in [('Clients','home'),('Programs','prg'),('Library','lib'),('More','more'),('Today','hub')]:
        tab(t);ok.append(ev('view.t')==v and ev("document.querySelector('#nv [aria-current]').innerText.trim()")==t)
    chk('A2 every coach tab opens its page and is marked as current',all(ok),ok)
    tab('More');t=app();chk('A3 More holds Calendar, My Training, imports, merging, backup and Settings',all(x in t for x in ['Calendar','My Training','Import program','Import from Notes','merging','backup','Settings']),t)
    ev("go('hub')");pg.click("[aria-label='Open calendar']");W(200);chk('A4 the calendar is one tap from Today',ev('view.t')=='cal')
    # client workspace
    tab('Clients');pg.locator('#cll >> text=Maya Chen').first.click();W(300)
    chk('B1 a client replaces the coach tabs',nav()=='Overview,Training,Log,Progress,Details',nav())
    chk('B2 name and All clients sit in the bar; the header and its Back are gone',vis('#axx button') and 'Maya Chen' in ev("document.getElementById('axx').innerText") and not ev("document.querySelector('header').offsetHeight"))
    ok=[]
    for t,h in [('Training','Training'),('Log','Training log'),('Progress','Progress'),('Details','Details'),('Overview','Overview')]:
        tab(t);ok.append([ev("document.querySelector('#app h2').innerText"),'Maya Chen' in ev("document.getElementById('axx').innerText"),ev('view.id')])
    chk('B3 each client tab opens its own page for the same client',[o[0] for o in ok]==['Training','Training log','Progress','Details','Overview'] and all(o[1] and o[2]=='c1' for o in ok),ok)
    tab('Progress');pg.locator('.axsg button',has_text='Targets').click();W(200);chk('B4 Targets is inside Progress and the bar stays on Progress','Weekly set targets' in ev("document.querySelector('.ly').innerHTML") and ev("document.querySelector('#nv [aria-current]').innerText.trim()")=='Progress')
    tab('Details');t=app();chk('B5 Details holds goals, injuries, preferences, notes, status, archive and delete',all(x in t for x in ['Goals','Injuries','Training preferences','Notes','Status','Weekly goal','Archive client','Delete permanently']),t[:400])
    ev("C().prg={id:'pg1',name:'Block',start:td(),days:[{id:'d1',name:'Upper',ex:[{id:'e1',n:'Barbell Bench Press - Medium Grip',s:'3',r:'8',w:'115'}]}]};sv()")
    bad=[]
    for n,j in [('program editor',"pgOpen('c',0,'c1')"),('workout summary',"sumS('maya2')"),('workout editor',"sessS('maya2')"),('exercise in a past workout',"exS('maya2',0)"),('exercise history',"exH('c1','Lateral Raise','')"),('client details',"cEdit()")]:
        ev(j);W(400)
        r=ev("(()=>{const s=SH.at(-1).querySelector('.sh').getBoundingClientRect(),d=g('dock').getBoundingClientRect();return [s.bottom,d.top]})()")
        if not(vis('#axx button') and vis('#nv button') and r[0]<=r[1]+1):bad.append((n,r))
        close()
    chk('B6 the client bar stays visible and tappable under program, summary, history, editor and exercise screens',not bad,bad)
    ev("pgOpen('c',0,'c1')");W(400);tab('Log');chk('B7 a bar tab closes the open screen and goes there',ev('SH.length')==0 and ev('curTab(C())')=='log')
    ev("apNew(td(),'c1')");W(350);pg.fill('#an','Unsaved plan');pg.locator('#nv button',has_text='Overview').click();W(250)
    chk('B8 leaving a form with unsaved text asks first and names the client',ev("!!document.querySelector('.dlgb')&&SH.length==1") and 'Maya Chen' in ev("document.querySelector('.dlg').innerText"))
    pg.click('#mx');W(150);chk('B9 Stay keeps the text',ev("g('an').value")=='Unsaved plan');pg.locator('#nv button',has_text='Overview').click();W(200);pg.click('#mo');W(400);chk('B10 Leave closes it and saves nothing',ev("SH.length==0&&!(C().ap||[]).length&&curTab(C())=='overview'"))
    ev("cEdit()");W(350);pg.fill(".sh input[type=tel]",'555 0100');pg.locator('#nv button',has_text='Log').click();W(350);chk('B11 a form that saves as you type does not ask',ev("!document.querySelector('.dlgb')&&!SH.length&&C().ph=='555 0100'"))
    pg.click('#axx button');W(300);chk('B12 All clients returns to the roster with the coach tabs',ev('view.t')=='home' and nav().startswith('Today,Clients'))
    # workout screen
    ev(OPEN,'c1');W(350)
    chk('C1 workout: client name on top, controls at the bottom, tabs hidden','Maya Chen' in ev("document.querySelector('header').innerText") and vis('.axa button') and not ev("g('nv').offsetHeight"))
    chk('C2 opening the page stores nothing for untouched exercises',ev("axOpen(C()).ex.every(e=>!e.sl)"))
    chk('C3 last time shows next to each set',ev("[...document.querySelector('.axw').querySelectorAll('.axp')].map(e=>e.innerText).join()")=='110×8,110×8,110×8',ev("[...document.querySelectorAll('.axp')].map(e=>e.innerText).join()"))
    f=pg.locator(".axs input[data-f='w']").first;f.fill('120');W(150)
    chk('C4 a weight typed on the page is saved and carries to the later sets',ev("axOpen(C()).ex[0].sl.map(x=>x.w).join()")=='120,120,120' and ev("[...document.querySelectorAll('.axw')][0].querySelectorAll('input[data-f=w]')[2].value")=='120')
    f.focus();f.fill('125');ev("setTimeout(()=>R(),0)");W(300);chk('C5 a background redraw waits while a set is being typed',ev("document.activeElement.dataset.f=='w'&&document.activeElement.value=='125'"));ev("document.activeElement.blur()");W(200)
    pg.locator('.axk').first.click();W(400);chk('C6 Done logs exactly that set, asks RIR and starts the rest timer',ev("axOpen(C()).ex[0].sl.map(x=>!!x.d).join()")=='true,false,false' and ev('!!RT&&!!RP') and vis('#rb.on'))
    pg.locator('#rb .rir button').nth(2).click();W(200);chk('C7 the RIR answer is stored on the set',ev("axOpen(C()).ex[0].sl[0].rir")=='2')
    pg.locator('.axb button',has_text='Set').first.click();W(150);pg.locator('.axb button',has_text='Warm-up').first.click();W(150);chk('C8 add set and warm-up on the page',ev("axOpen(C()).ex[0].sl.length==5&&axOpen(C()).ex[0].sl[0].wu===true"))
    pg.locator('.axn').nth(1).click();W(250);chk('C9 the set number opens type, drop set, failure and delete',all(x in ev("g('cxo').innerText") for x in ['Warm-up','Drop','Failure','Delete set']));ev('ctxX()')
    pg.locator('.axw .xn').first.click();W(450);chk('C10 the exercise name opens the full logger',ev("!!XS&&!!document.querySelector('.sh.full .fxft')"));close()
    snap=ev("JSON.stringify(axOpen(C()))");e0=ev('RT.end')
    pg.locator('.axa button',has_text='Pause').click();W(300)
    chk('C11 Pause brings the client tabs back and changes nothing in the workout',nav().startswith('Overview,Training') and ev("JSON.stringify(axOpen(C()))")==snap and 'Resume workout' in app())
    tab('Log');chk('C12 other client pages offer Resume, with the running rest time',vis('#axr button') and 'rest' in ev("g('axr').innerText"))
    pg.click('#axx button');W(250);chk('C13 the roster names whose workout is open','Maya Chen' in ev("g('axr').innerText"))
    ev("go('client','c2')");W(250);chk('C14 another client never shows that workout','Maya' not in ev("document.body.innerText") and not ev("g('axr').innerText") and 'Resume' not in app())
    chk('C15 another client shows only their own log',(tab('Log'),'jordan day' in app() and 'maya' not in app() and 'own day' not in app())[1])
    ev("go('client',OWN().id)");W(250);chk('C16 My Training is separate: own tabs, own data',nav()=='Today,Training,History,Progress,Profile' and not ev("g('axr').innerText") and 'Coach view' in ev("g('axx').innerText"),nav())
    ev("go('home')");W(200);pg.click('#axr button');W(350);chk('C17 Resume returns to the same workout, sets and timer intact',ev("view.id=='c1'&&!!axFocus()") and ev("JSON.stringify(axOpen(C()))")==snap and ev('RT&&RT.end')==e0)
    # drag with folded sets
    h=pg.locator('.axw .xr.xc').first.bounding_box();pg.mouse.move(h['x']+90,h['y']+30);pg.mouse.down();W(480);fold=ev("document.body.classList.contains('axdg')");k=ev("[DG.el.getBoundingClientRect().top,DG.h]")
    pg.mouse.move(h['x']+90,h['y']+30+k[1]*.6,steps=6);pg.mouse.move(h['x']+90,h['y']+30+k[1],steps=4);pg.mouse.up();W(350)
    chk('C18 holding an exercise folds the tables and dragging reorders it with its sets',fold and abs(k[0]-h['y'])<=2 and ev("axOpen(C()).ex.map(e=>e.n).join('|')")=='Lateral Raise|Barbell Bench Press - Medium Grip' and ev("axOpen(C()).ex[1].sl.length")==5 and not ev("document.body.classList.contains('axdg')"),(fold,k,h['y'],ev("axOpen(C()).ex.map(e=>e.n).join('|')")))
    # picker
    PK="n=>[...document.querySelectorAll('#pl .pkr')].find(e=>e.dataset.n==n).click()";before=ev("JSON.stringify(axOpen(C()).ex)");e0=ev('RT.end')
    pg.locator('.axa button',has_text='Add exercise').click();W(450);chk('D1 nothing selected: the button is visible and disabled',pg.locator('#pkft button.p').is_disabled() and vis('#pkft button') and 'Maya Chen' in ev("SH.at(-1).querySelector('.hd2').innerText"))
    pick=[]
    for q in ['squat','row','curl']:
        pg.fill('#pq',q);W(200);n=ev("[...document.querySelectorAll('#pl .pkr')].map(e=>e.dataset.n).find(n=>!axOpen(C()).ex.some(e=>e.n==n))");ev(PK,n);pick.append(n);W(60)
    chk('D2 the selection survives three searches',ev('PSEL.length')==3 and 'Add exercises (3)' in pg.locator('#pkft button.p').inner_text())
    pg.fill('#pq','');W(150);pg.click('.pkfb');W(350);pg.locator('.pkfg button',has_text='Legs').click();pg.locator('.axpf button.p').click();W(400);chk('D3 and a filter change',ev('PSEL.length')==3)
    pg.locator('#pkft button',has_text='Review').click();W(150);chk('D4 review lists them in tapping order',ev("[...document.querySelectorAll('.pkrw')].map(e=>e.dataset.n).join('|')")=='|'.join(pick))
    pg.locator('.pkrw button').nth(1).click();W(120);chk('D5 one can be removed in review',ev('PSEL.join("|")')==pick[0]+'|'+pick[2] and 'Add exercises (2)' in pg.locator('#pkft button.p').inner_text())
    pg.locator('#pkft button',has_text='Back').click();W(150);ev(PK,'Barbell Full Squat') if ev("[...document.querySelectorAll('#pl .pkr')].some(e=>e.dataset.n=='Barbell Full Squat')") and 'Barbell Full Squat' not in pick else None
    sel=ev('PSEL.slice()');ev("(()=>{const b=document.querySelector('#pkft button.p');b.click();b.click();b.click()})()");W(450)
    ex=ev("axOpen(C()).ex.map(e=>e.n)");chk('D6 three fast taps on Add append the selection once, in order',ex[2:]==[ev('n=>norm(n)',n) for n in sel],(ex,sel))
    chk('D7 the exercises already there keep every value, and the rest timer keeps running',ev("JSON.stringify(axOpen(C()).ex.slice(0,2))")==before and ev('RT&&RT.end')==e0)
    n0=ev("axOpen(C()).ex.length");ev("pickS(axOpen(C()).id)");W(350);ev("document.querySelectorAll('#pl .pkr')[0].click();document.querySelectorAll('#pl .pkr')[1].click()");pg.click('.sh .x');W(400);chk('D8 closing drops only the pending selection',ev("axOpen(C()).ex.length")==n0)
    ev("pickS(axOpen(C()).id)");W(350);chk('D9 a new picker starts empty',ev('PSEL.length')==0);chk('D10 exercises already in the workout are marked',ev("[...document.querySelectorAll('#pl .pkr')].filter(e=>/In this workout/.test(e.innerText)).length")>=2)
    ev(PK,'Barbell Bench Press - Medium Grip');ev('pkRv(1)');W(150);t=ev("g('pl').innerText");v=ev("[...document.querySelectorAll('.pkrw select option')].map(o=>o.value).filter(Boolean)[0]||''")
    if v:pg.select_option('.pkrw select',v)
    pg.locator('#pkft button.p').click();W(400);chk('D11 the same exercise can be added on purpose as another variation','adds it again' in t and v and ev("axOpen(C()).ex.at(-1).n")=='Barbell Bench Press - Medium Grip' and ev("axOpen(C()).ex.at(-1).v")==v,(t,v))
    ev("pickS(axOpen(C()).id)");W(350);ev("document.querySelectorAll('#pl .pkr')[3].click()");pg.fill('#pq','Zottman Twist Special');W(200);pg.click('#pl .pkadd');W(150);chk('D12 a new name joins the selection instead of closing the picker',ev('PSEL.length')==2 and ev('SH.length')==1);n0=ev("axOpen(C()).ex.length");pg.locator('#pkft button.p').click();W(400);chk('D13 and is added with the rest',ev("axOpen(C()).ex.length")==n0+2)
    ev("exS(axOpen(C()).id,0)");W(400);n0=ev("axOpen(C()).ex.length");pg.click('.fxadd');W(400);ev("[...document.querySelectorAll('#pl .pkr')].slice(4,6).forEach(e=>e.click())");pg.locator('#pkft button.p').click();W(450);chk('D14 from the full logger: several at once, then the first new one opens',ev("axOpen(C()).ex.length")==n0+2 and ev('XS.j')==n0)
    ev("repl(axOpen(C()).id,XS.j)");W(400);ev("document.querySelectorAll('#pl .pkr')[7].click()");W(400);chk('D15 Replace is still one tap and adds nothing',ev("axOpen(C()).ex.length")==n0+2 and ev('SH.length')==1);close()
    # picker with keyboard and screen reader: only keys from here on, state read from the browser's own accessibility tree
    cdp=ctx.new_cdp_session(pg);K=pg.keyboard.press
    def ax():  # what a screen reader gets for the focused control
        o=cdp.send('Runtime.evaluate',{'expression':'document.activeElement'})['result'];x=cdp.send('Accessibility.getPartialAXTree',{'objectId':o['objectId'],'fetchRelatives':False})['nodes'][0]
        return x['role']['value'],x['name']['value'],{q['name']:q['value'].get('value') for q in x.get('properties',[])}.get('pressed')
    ev("C().sessions.push({id:'kb',date:td(),name:'K',ex:[]});sv();pickS('kb')");W(450);foc=lambda:ev("(e=>[e.className,(e.closest('[data-n]')||{dataset:{}}).dataset.n||''])(document.activeElement)")
    pg.focus('#pq');n=0
    while 'pki' not in foc()[0] and n<30:K('Tab');n+=1
    n1=foc()[1];r=ax();chk('K1 Tab reaches the first exercise: a button named after it, not pressed',r[0]=='button' and ev("n=>exN(n)",n1) in r[1] and str(r[2])=='false',(n,r))
    y0=ev("document.querySelector('.axpk .sb').scrollTop");K('Space');W(80);r=ax();chk('K2 Space selects it, says pressed, keeps the focus and does not scroll the list',str(r[2])=='true' and foc()[1]==n1 and ev('PSEL.join()')==n1 and ev("document.querySelector('.axpk .sb').scrollTop")==y0,(r,foc()))
    live="document.getElementById('pklv').textContent";m1=ev(live);ev("window.__lv=document.getElementById('pklv')");K('Tab');r=ax();chk('K3 the star is its own button with the exercise in its name',r[0]=='button' and r[1]=='Favorite '+ev("n=>exN(n)",n1) and str(r[2])=='false' and ev('PSEL.length')==1,r)
    K('Enter');W(250);f=foc();chk('K4 Enter on the star marks a favorite, leaves the selection alone and keeps the focus on that star',ev("n=>isF(n)",n1) and ev('PSEL.join()')==n1 and 'stb' in f[0] and f[1]==n1 and str(ax()[2])=='true',f);K('Enter');W(250)
    # [1.6.0] a movement with an approved 3D demonstration has one more button before the row, with its own name
    K('Tab')
    if 'd3i' in foc()[0]:r=ax();chk('K4b the 3D button of the next exercise is its own stop with the exercise in its name',r[0]=='button' and r[1].endswith(': view in 3D'),r);K('Tab')
    n2=foc()[1];K('Enter');W(80);chk('K5 Enter selects the next one; the count is announced in one lasting status region',n2 not in ('',n1) and ev('PSEL.length')==2 and m1=='1 selected' and ev(live)=='2 selected' and ev("window.__lv===document.getElementById('pklv')&&__lv.getAttribute('role')=='status'"),(m1,ev(live)))
    pg.locator('#pkft button',has_text='Review').focus();r=ax();K('Enter');W(120);chk('K6 the review button says how many are selected; opening the review keeps the focus on it',r[1]=='Review 2 selected exercises' and ax()[1]=='Back to search',(r,ax()))
    pg.locator('.pkrw button').first.focus();K('Enter');W(120);chk('K7 removing one in the review moves the focus to the next one',ev('PSEL.join()')==n2 and foc()[1]==n2,foc());K('Enter');W(120);chk('K8 removing the last one leaves the focus inside the picker',ev("!PSEL.length&&!!document.activeElement.closest('.axpk')&&document.activeElement.tagName=='BUTTON'"),foc())
    pg.locator('#pkft button',has_text='Back').focus();K('Enter');W(120)
    pg.locator('.pkfb').focus();K('Enter');W(350);pg.locator('.pkfg button',has_text='Legs').focus();K('Enter');W(150);r=ax();pg.locator('.axpf button.p').focus();K('Enter');W(400);chk('K9 a filter says it is on and keeps the focus; after Apply the focus is on the filter button, which says one is active',r[1]=='Legs' and str(r[2])=='true' and ax()[1]=='Filters, 1 active',(r,ax()))
    pg.fill('#pq','Keyboard Special Lift');W(200);n=0
    while 'pkadd' not in foc()[0] and n<30:K('Tab');n+=1
    K('Space');W(150);r=ax();chk('K10 a new name can be selected with the keyboard and keeps the focus',ev('PSEL.join()')=='Keyboard Special Lift' and r[0]=='button' and str(r[2])=='true',r)
    pg.locator('#pkft button.p').focus();K('Enter');W(400);chk('K11 Enter on the Add button adds it once',ev("S_('kb').ex.map(e=>e.n).join()")=='Keyboard Special Lift' and not ev('SH.length'))
    ev("repl('kb',0)");W(400);pg.focus('#pq');n=0
    while 'pki' not in foc()[0] and n<30:K('Tab');n+=1
    n1=foc()[1];r=ax();K('Enter');W(400);chk('K12 Replace works with Enter, and its rows are plain buttons without a pressed state',r[0]=='button' and r[2] is None and ev("S_('kb').ex.map(e=>e.n).join()")==ev('n=>norm(n)',n1),(r,ev("S_('kb').ex.map(e=>e.n)")))
    close();ev("C().sessions=C().sessions.filter(x=>x.id!='kb');sv();R()");W(200)
    # finish
    ev("(()=>{const s=axOpen(C());s.ex=s.ex.slice(0,2);s.ex.forEach(e=>{exInit(e);e.sl.forEach(x=>x.d=true)});sv();R()})()");W(200);pg.locator('.axa button',has_text='Finish').click();W(500)
    chk('E1 Finish opens the summary inside the client, bar visible, timer stopped','Workout complete' in ev("SH.at(-1).innerText") and vis('#axx button') and ev('!RT'));pg.locator('.sh button',has_text='Done').last.click();W(400);chk('E2 Done lands on the client log, saved once',ev("curTab(C())=='log'&&view.id=='c1'&&C().sessions.filter(x=>x.date==td()&&x.fin).length==1"))
    # blank workout and program days
    ev("go('client','c2');view.tab='overview';R();startW()");W(350);ev("stGo('b')");W(400);chk('F1 a blank workout opens with a prompt to choose several',ev('!!axFocus()') and 'Choose your exercises' in app())
    pg.locator('.addx').click();W(400);ev("[...document.querySelectorAll('#pl .pkr')].slice(0,4).forEach(e=>e.click())");pg.locator('#pkft button.p').click();W(400);chk('F2 four exercises in one go',ev("axOpen(C()).ex.length")==4);ev("finS(axOpen(C()).id)");W(200);close()
    wd="{1:{d1:{name:'A',ex:[{id:'a1',n:'Lateral Raise',s:'3',r:'10',w:'10'}]}},2:{d1:{name:'A',ex:[{id:'a2',n:'Lateral Raise',s:'4',r:'8',w:'12'}]}},3:{d1:{name:'A',ex:[{id:'a3',n:'Lateral Raise',s:'5',r:'6',w:'14'}]}}}"
    ev("()=>{db.tpl=[{id:'x1',name:'Exact',days:[{id:'d1',name:'A',ex:[{id:'a0',n:'Lateral Raise',s:'3',r:'10',w:'10'}]}],blk:{weeks:3,phases:[],rnd:2.5,wd:%s}}];sv();go('prg');pgOpen('p',0)}"%wd);W(400);keep=ev("JSON.stringify([db.tpl[0].blk.wd[1],db.tpl[0].blk.wd[3]])");ev("PE_.wk=2;shR();pgPick()");W(400);ev("[...document.querySelectorAll('#pl .pkr')].filter(e=>e.dataset.n!='Lateral Raise').slice(0,3).forEach(e=>e.click())");pg.locator('#pkft button.p').click();W(400)
    chk('F3 a program with exact weeks: three exercises go to the chosen week only',ev("db.tpl[0].blk.wd[2].d1.ex.length")==4 and ev("JSON.stringify(db.tpl[0].blk.wd[2].d1.ex[0])")==ev("JSON.stringify({id:'a2',n:'Lateral Raise',s:'4',r:'8',w:'12'})") and ev("JSON.stringify([db.tpl[0].blk.wd[1],db.tpl[0].blk.wd[3]])")==keep,ev("JSON.stringify(db.tpl[0].blk.wd)"));close()
    # a repeated workout nobody has opened yet
    ev("c=>{const x=db.clients.find(q=>q.id==c);x.sessions=x.sessions.filter(s=>s.date!=td());sv();go('client',c);mkS(td(),'last')}",'c1');W(400);close();ev("axFocus()&&axPause()");W(200);ev("setTab('workout')");W(200)
    keep=ev("JSON.stringify(C().sessions)");raw=ev("axOpen(C()).ex.every(e=>e.sl.every(x=>x.d===false))");t=app();chk('I1 a repeated workout shows its planned sets before it is opened, not 0 of 0',raw and '0 of 6 sets done' in t and '0 of 0' not in t,(raw,t[:200]))
    ev("go('hub')");W(200);t=app();chk('I2 Today and the Resume strip show the same count','0/6 sets' in t and '0 of 6 sets' in ev("g('axr').innerText"),t[:200])
    ev("axResume('c1')");W(250);t=ev("document.querySelector('.axpg').innerText");chk('I3 the workout page counts planned sets and shows no volume before a set is done','0 of 6 sets' in t and 'lb' not in t,t)
    pg.locator('.axk').first.click();W(300);t=ev("document.querySelector('.axpg').innerText");chk('I4 after one set: 1 of 6 and the volume of that set only','1 of 6 sets' in t and ' '+ev("(e=>(e.sl[0].r*e.sl[0].w).toLocaleString())(axOpen(C()).ex[0])")+' lb' in t,t)
    r=ev("async()=>{const I=[...document.querySelectorAll('.axw')][1].querySelectorAll('input');I[0].focus();I[1].focus();await new Promise(r=>setTimeout(r,80));const p=document.activeElement===I[1];I[1].blur();return p}")
    ev("exS(axOpen(C()).id,1)");W(450);r2=ev("async()=>{const I=document.querySelectorAll('.sh.full .fsets .fs input');I[0].focus();I[1].focus();await new Promise(r=>setTimeout(r,80));const p=document.activeElement===I[1];I[1].blur();return p}");close()
    chk('I7 moving quickly from reps to weight keeps the focus on weight (before, the reps field took it back and got the weight)',r and r2,(r,r2))
    ev("rtHide();C().sessions=C().sessions.filter(x=>x.date!=td());sv();setTab('workout')");W(200)
    # keyboard sized viewport: pop-ups may use the space of the bar
    chk('G1 while a keyboard is open a pop-up uses the full height',ev("(()=>{go('client','c1');setTab('log');return axGap({height:innerHeight-300})===0&&axGap({height:innerHeight})>0})()"))
    # widths
    bad=[]
    for w,h in [(320,568),(375,667),(393,852),(430,932),(820,1180)]:
        pg.set_viewport_size({'width':w,'height':h})
        for n,j in [('today',"go('hub')"),('more',"go('more')"),('overview',"go('client','c1');setTab('overview')"),('training',"setTab('workout')"),('log',"setTab('log')"),('progress',"setTab('body')"),('details',"setTab('det')")]:
            ev(j);W(120)
            r=ev("[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('#dock button')].filter(e=>e.offsetWidth&&(e.offsetHeight<44||e.scrollWidth>e.clientWidth+1)).length]")
            if r!=[0,0]:bad.append((w,n,r))
        ev(OPEN,'c1');W(200);r=ev("[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('.axs button,.axs input,#dock button,.axb button')].filter(e=>e.offsetWidth&&(e.offsetHeight<44||e.scrollWidth>e.clientWidth+2)).length]")
        if r!=[0,0]:bad.append((w,'workout',r))
        ev("C().sessions=C().sessions.filter(x=>x.date!=td());sv();R()")
    chk('G2 320 to 820 px: no sideways scroll, bar and set controls at least 44 px high, no cut labels',not bad,bad)
    chk('G3 no page errors (coach)',not errs,errs);ctx.close()
    # ---- client app ----
    ctx,pg,errs=open_app(b,B,'client');ev=pg.evaluate;W=pg.wait_for_timeout;ev(DATA);W(300)
    t=ev("[...document.querySelectorAll('#nv a')].map(e=>e.innerText.trim()).join()");chk('H1 client app tabs, no coach bar',t=='Today,Training,History,Progress,Profile' and not ev("g('axx').innerText"),t)
    ev(OPEN,'me');W(350);chk('H2 the client app has the same workout controls',ev("!!axFocus()") and ev("document.querySelectorAll('.axa button').length")==3)
    pg.locator('.axk').first.click();W(300);pg.locator('.axa button',has_text='Add exercise').click();W(450);ev("[...document.querySelectorAll('#pl .pkr')].slice(5,8).forEach(e=>e.click())");pg.locator('#pkft button.p').click();W(400);chk('H3 several exercises at once, the logged set stays',ev("axOpen(C()).ex.length")==5 and ev("axOpen(C()).ex[0].sl[0].d===true"))
    pg.locator('.axa button',has_text='Pause').click();W(250);chk('H4 Pause and resume',ev("!axFocus()") and 'Resume workout' in ev("g('app').innerText"));ev('axResume()');W(200);chk('H5 the workout is back with its sets',ev("!!axFocus()&&axOpen(C()).ex.length==5"))
    ev("C().sessions=C().sessions.filter(x=>x.date!=td());db.tpl=[];C().prg=null;sv();setTab('hist')");W(250);chk('I5 the personal History page has its title',ev("document.querySelector('#app h2').innerText")=='History')
    bad=[]
    for w in [320,393]:
        pg.set_viewport_size({'width':w,'height':760});ev("setTab('train')");W(200)
        r=ev("(()=>{const k=[...document.querySelectorAll('#app>.stc,main .stc,.card')].filter(e=>e.offsetHeight).map(e=>e.getBoundingClientRect()).sort((a,b)=>a.top-b.top);let m=99;for(let i=1;i<k.length;i++)if(k[i].top>k[i-1].top+1)m=Math.min(m,k[i].top-k[i-1].bottom);return [m,document.querySelector('.cde2 .m').getBoundingClientRect().width]})()")
        if r[0]<6 or r[1]<130:bad.append((w,'training',r))
        ev("setTab('body')");W(200)
        r=ev("(()=>{const s=document.querySelector('.pseg'),b=[...s.children],f=s.getBoundingClientRect();return [s.scrollWidth-s.clientWidth,f.right-b.at(-1).getBoundingClientRect().right,Math.max(...b.map(e=>e.scrollWidth-e.clientWidth))]})()")
        if r[0]>0 or r[1]>8 or r[2]>0:bad.append((w,'progress tabs',r))
    ev("setTab('train')");W(200);chk('I8 the personal Training page keeps its Muscle recovery card',ev("!!document.querySelector('#app .hmd')"))
    chk('I6 Training cards do not touch, the empty text has room and the Progress tabs fill their row',not bad,bad)
    chk('H6 no page errors (client app)',not errs,errs);b.close()
sys.exit(chk.done())
