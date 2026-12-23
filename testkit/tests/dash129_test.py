"""Library 1.2.9 owner feedback (items 3 to 7): Records in History, card reordering (one system, coach and client),
no global search bars, new client Home, tab purposes. Real apps, mocked Supabase, real touch events through CDP.
TL_SHOTS=<dir> also saves screenshots."""
from p20_common import *
chk=Checks();srv,B=serve();SHOTS=os.environ.get('TL_SHOTS')
DATA="""()=>{pref.swipeOn=1;prefSave();const c=OWN();const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};const S=(n,r,w)=>({n,s:'3',r:String(r),w:String(w),sl:[1,2,3].map(()=>({r:String(r),w:String(w),d:true}))});
c.sessions=[21,16,14,9,7,3,1].map((d,i)=>({id:'s'+i,date:D(d),name:i%2?'Pull':'Push',fin:true,ex:i%2?[S('Pendlay Row',8,100+i*5),S('Dumbbell Bicep Curl',10,25)]:[S('Barbell Bench Press - Medium Grip',8,120+i*5),S('Triceps Pushdown',12,40)]}));c.bw=[{d:D(30),w:'182'},{d:D(2),w:'180'}];
c.prg={id:'pg1',name:'Strength Block',start:D(15),days:[{id:'d1',name:'Upper',ex:[{id:'e1',n:'Barbell Bench Press - Medium Grip',s:'4',r:'5',w:'140'},{id:'e2',n:'Pendlay Row',s:'3',r:'8',w:'110'},{id:'e3',n:'Dumbbell Bicep Curl',s:'3',r:'10',w:'25'},{id:'e4',n:'Triceps Pushdown',s:'3',r:'12',w:'40'}]}]};
if(!window.PMODE&&!db.clients.some(x=>x.id=='c9'))db.clients.push({id:'c9',name:'Maya Chen',goal:'',inj:'',bw:[],gd:3,sessions:JSON.parse(JSON.stringify(c.sessions))});
sv();go('hub');view={t:'client',id:c.id,tab:'home'};R();scrollTo(0,0)}"""
KEYS="[...document.querySelectorAll('#app .lyc')].map(e=>e.dataset.k).join()"
HDR="(k=>{const s=document.querySelector('.lyc[data-k=\"'+k+'\"]');const e=document.body.classList.contains('lyon')?s.querySelector('.lygr'):s.querySelector('.lyt');let r=e.getBoundingClientRect();if(r.top<70||r.top>innerHeight-160){e.scrollIntoView({block:'center'});r=e.getBoundingClientRect()}return[r.left+Math.min(24,r.width/2),r.top+Math.min(24,r.height/2)]})"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    def app(kind):
        ctx,pg,errs=open_app(b,B,kind);cd=ctx.new_cdp_session(pg);cd.send('Emulation.setTouchEmulationEnabled',{'enabled':True,'maxTouchPoints':2});pg.evaluate(DATA);pg.wait_for_timeout(400);return ctx,pg,errs,cd
    def T(cd,k,pt=None):cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':pt[0],'y':pt[1]}] if pt else []})
    def press(pg,cd,k,hold=560):
        x,y=pg.evaluate(HDR+'(%s)'%json.dumps(k));T(cd,'touchStart',(x,y));pg.wait_for_timeout(hold);return x,y
    def drag(pg,cd,x,y,dy,n=8,ms=25):
        for i in range(1,n+1):T(cd,'touchMove',(x,y+dy*i/n));pg.wait_for_timeout(ms)
    def shot(pg,n):
        if SHOTS:Path(SHOTS).mkdir(parents=True,exist_ok=True);pg.screenshot(path=str(Path(SHOTS)/(n+'.png')))
    for kind in ['client','coach']:
        K=kind+' ';ctx,pg,errs,cd=app(kind);ev=pg.evaluate;tx=lambda:ev("document.getElementById('app').innerText")
        # 5 search
        chk(K+'S1 no global search bar in the header',ev("document.querySelectorAll('header input').length")==0)
        chk(K+'S2 header is one short row',ev("document.querySelector('header').offsetHeight")<=62,ev("document.querySelector('header').offsetHeight"))
        ev("go('lib')");pg.wait_for_timeout(300);pg.fill('#lq','nordic');pg.wait_for_timeout(500)
        chk(K+'S3 exercise search still works inside the Exercise Library','Natural Glute Ham Raise' in tx(),tx()[:300])
        ev("LQ='';go('hub')")
        # 3 records
        ev(DATA);ev("view.ps='sum';setTab('body')");seg=ev("[...document.querySelectorAll('.pseg button')].map(e=>e.innerText).join()")
        chk(K+'R1 Progress has no Records section',seg=='Summary,Strength,Volume,Targets' and 'Timeline' not in tx(),seg)
        ev("view.ps='rec';R()");chk(K+'R2 an old link to Progress/Records falls back to Summary','Progress report' in tx())
        ev("view.ps='sum';setTab('hist')");pg.wait_for_timeout(200)
        chk(K+'R3 Records are in History, below the workout history',ev(KEYS)=='cal,list,rec',ev(KEYS))
        want=ev("prAll(C()).filter(p=>p.d>=aRng(C()).a).length");n=ev("(view.prl=99,R(),document.querySelectorAll('.lyc[data-k=rec] .smr').length)")
        chk(K+'R4 the timeline lists every record in the range',want>0 and n==want,(want,n))
        ev("arSet('7')");r7=ev("document.querySelectorAll('.lyc[data-k=rec] .smr').length");chk(K+'R5 the range filter works in History',r7==ev("prAll(C()).filter(p=>p.d>=aRng(C()).a).length") and r7<n,(r7,n));ev("arSet('90')")
        ev("view.prt='x';R()");chk(K+'R6 By exercise shows best sets','heaviest' in tx().lower() and 'est. 1rm' in tx().lower());ev("view.prt='t';R()")
        # 4 reorder: touch
        ev("setTab('home')");pg.wait_for_timeout(200);D0=ev(KEYS);chk(K+'L1 Home default order',D0=='today,rec,week,qa',D0)
        x,y=press(pg,cd,'week',200);mid=ev('!!LYP');T(cd,'touchEnd');pg.wait_for_timeout(500);chk(K+'L2 a short press does not start reordering',mid and not ev('!!LYE'),mid)
        ev('scrollTo(0,0)');x,y=press(pg,cd,'rec',60);sy=ev('scrollY');drag(pg,cd,x,y,-120);pg.wait_for_timeout(500);a=ev('!!LYE||!!LYD');T(cd,'touchEnd');pg.wait_for_timeout(200);chk(K+'L3 moving first scrolls the page and never starts reordering',not a and ev('scrollY')>sy,(a,sy,ev('scrollY')));ev('scrollTo(0,0)')
        x,y=press(pg,cd,'rec');on=ev("[LYE,!!LYD,document.body.classList.contains('lyon')]");chk(K+'L4 long-press on a card header starts reordering with the card in hand',on==['home',True,True],on);shot(pg,kind+'-1-press')
        drag(pg,cd,x,y,-110);mid=ev(KEYS);ev("R()");held=ev("!!LYD&&document.querySelector('.lyg')!=null");shot(pg,kind+'-2-drag');T(cd,'touchEnd');pg.wait_for_timeout(350)
        chk(K+'L5 a background redraw waits while a card is held',held)
        chk(K+'L6 dropping above the first card puts it on top',ev(KEYS)=='rec,today,week,qa' and not ev('!!LYD'),ev(KEYS));shot(pg,kind+'-3-dropped')
        chk(K+'L7 no tab change, sheet or workout was triggered by the drag',ev("curTab(C())=='home'&&!SH.length&&!C().sessions.some(s=>s.date==td())"))
        x,y=press(pg,cd,'rec',40);drag(pg,cd,x,y,150);T(cd,'touchEnd');pg.wait_for_timeout(350);chk(K+'L8 in reorder mode the handle drags at once',ev(KEYS)=='today,week,rec,qa',ev(KEYS))
        x,y=press(pg,cd,'rec',40);drag(pg,cd,x,y,-130);T(cd,'touchCancel');pg.wait_for_timeout(500);chk(K+'L9 an interrupted drag puts the card back',ev(KEYS)=='today,week,rec,qa' and not ev('!!LYD'),ev(KEYS))
        # accessible
        pg.focus('.lyc[data-k=rec] .lyb button[aria-label="Move Muscle recovery up"]');pg.keyboard.press('Enter');pg.wait_for_timeout(250);pg.keyboard.press('Enter');pg.wait_for_timeout(250)
        foc=ev("document.activeElement.getAttribute('aria-label')");chk(K+'L10 the arrow buttons move a card from the keyboard, keep focus and announce it',ev(KEYS)=='rec,today,week,qa' and foc=='Move Muscle recovery down' and ev("document.querySelector('.lys').textContent")=='Muscle recovery, position 1 of 4',(ev(KEYS),foc))
        chk(K+'L11 arrow buttons are at least 44 px and labelled',ev("[...document.querySelectorAll('.lyb button')].every(e=>e.offsetWidth>=44&&e.offsetHeight>=44&&e.getAttribute('aria-label'))"))
        pg.click('.lyd button.p');pg.wait_for_timeout(200);chk(K+'L12 Done shows the cards in the new order',ev(KEYS)=='rec,today,week,qa' and not ev('!!LYE') and 'Reorder cards' in tx())
        pg.reload();pg.wait_for_timeout(2200);ev("()=>{"+OWN_JS+"}");ev("view={t:'client',id:OWN().id,tab:'home'};R()");chk(K+'L13 the order survives a reload',ev(KEYS)=='rec,today,week,qa',ev(KEYS))
        lk=ev("Object.keys(localStorage).filter(k=>/_lay_/.test(k))");chk(K+'L14 stored on the device under the account, apart from the other app',len(lk)==1 and lk[0].startswith('tlc_lay_' if kind=='client' else 'tl_lay_'),lk)
        chk(K+'L15 not in preferences, data or the backup',ev("!JSON.stringify(pref).includes('qa')&&!JSON.stringify(db).includes('\"qa\"')"))
        ev("view.ps='sum';setTab('body')");chk(K+'L16 other dashboards keep their own order',ev(KEYS)=='rpt,pf,ms,cns,bw',ev(KEYS))
        ev("lyOpen()");[ev("document.querySelector('.lyc[data-k=bw] .lyb button').click()") for _ in range(4)];ev("lyDone()");chk(K+'L17 Body Weight can go to the top of Summary',ev(KEYS)=='bw,rpt,pf,ms,cns',ev(KEYS))
        ev("view.ps='tgt';setTab('body')");o=ev(KEYS);ev("lyOpen()");[ev("document.querySelector('.lyc[data-k=mus] .lyb button').click()") for _ in range(3)];ev("lyDone()");chk(K+'L18 Muscle Recovery can go to the top of Targets',o.startswith('wk,mt,load,mus') and ev(KEYS).startswith('mus,wk,mt,load'),(o,ev(KEYS)))
        # account isolation, new cards, unknown keys, bad data
        k0=ev('lyKey()');iso=ev("(()=>{const k=PMODE_K=>0;const o=localStorage.getItem(lyKey());const w=ownerOf;ownerOf=()=>({u:'other-user'});setTab('home');const r=[lyKey(),%s];ownerOf=w;setTab('home');return r})()"%KEYS)
        chk(K+'L19 another account on the same device gets the default order',iso[0]!=k0 and iso[1]=='today,rec,week,qa' and ev(KEYS)=='rec,today,week,qa',iso)
        nw=ev("(()=>{const o=localStorage.getItem(lyKey());lyPut('tst',['c','gone','a']);const r=[lyOrd('tst',['a','b','c','d']).join()];LYDEF.tst=['a','b','c','d'];lySave('tst',['a','c','d']);r.push(lyOrd('tst',['a','b','c','d']).join());lyPut('tst',null);return r})()")
        chk(K+'L20 a new card joins next to its default neighbour, hidden and unknown cards keep their place',nw==['c,d,gone,a,b','a,c,gone,d,b'],nw)
        bad=ev("(()=>{const o=localStorage.getItem(lyKey()),r=[];for(const v of ['{','null','{\"d\":{\"home\":5}}','{\"d\":{\"home\":[null,7]}}']){localStorage.setItem(lyKey(),v);R();r.push(%s)}localStorage.setItem(lyKey(),o);R();return r})()"%KEYS)
        chk(K+'L21 damaged settings fall back to the default order',bad==['today,rec,week,qa']*4,bad)
        ev("lyOpen();lyReset();lyDone()");chk(K+'L22 Reset restores the default for this dashboard only',ev(KEYS)=='today,rec,week,qa' and ev("lyAll()['p.sum'][0]")=='bw')
        ev("lyOpen();setTab('train')");chk(K+'L23 leaving the page ends reorder mode',not ev("!!LYE||document.body.classList.contains('lyon')"))
        # auto scroll
        ev("view.ps='sum';setTab('body');scrollTo(0,0)");pg.set_viewport_size({'width':390,'height':430});pg.wait_for_timeout(200);x,y=press(pg,cd,'bw');T(cd,'touchMove',(x,y+20));s0=ev('scrollY');T(cd,'touchMove',(x,425));pg.wait_for_timeout(900);s1=ev('scrollY');T(cd,'touchEnd');pg.wait_for_timeout(350)
        chk(K+'L24 holding a card at the screen edge scrolls the page and stops at the end of the list',s1>s0 and ev(KEYS).endswith('bw') and s1<=ev("document.body.scrollHeight-document.body.clientHeight")+1,(s0,s1,ev(KEYS)));ev('lyDone()');pg.set_viewport_size({'width':390,'height':844})
        # mouse
        ev("setTab('home')");pg.wait_for_timeout(900);x,y=ev(HDR+"('week')");pg.mouse.move(x,y);pg.mouse.down();pg.wait_for_timeout(560);pg.mouse.move(x,y-60,steps=5);pg.mouse.move(x,y-160,steps=5);pg.mouse.up();pg.wait_for_timeout(350);chk(K+'L25 works with a mouse',ev(KEYS).startswith('week,'),ev(KEYS));ev('lyReset();lyDone()')
        # arbitration contract
        ev("window.gxCancel=()=>false");press(pg,cd,'week');a=ev('!!LYE||!!LYD');T(cd,'touchEnd');chk(K+'L26 no drag when the gesture layer already owns the touch',not a);ev("delete window.gxCancel")
        x,y=ev(HDR+"('week')");T(cd,'touchStart',(x,y));pg.wait_for_timeout(100);was=ev('!!LYP');ev("document.dispatchEvent(new CustomEvent('gxclaim',{detail:'x'}))");pg.wait_for_timeout(520);a=ev('!!LYE||!!LYD');T(cd,'touchEnd');chk(K+'L27 a swipe that wins the touch cancels the long press',was and not a)
        # with swipes on (the whole suite runs that way): a swipe from a card header is a swipe, reorder mode has none
        def swipe(k,dx):
            x,y=ev(HDR+'(%s)'%json.dumps(k));T(cd,'touchStart',(x+(0 if dx>0 else 150),y))
            for i in range(1,8):T(cd,'touchMove',(x+(0 if dx>0 else 150)+dx*i/7,y+i));pg.wait_for_timeout(16)
            T(cd,'touchEnd');pg.wait_for_timeout(700)
        ev("setTab('home')");swipe('rec',-140);chk(K+'L28 a sideways swipe that starts on a card header changes tab, no reordering',ev("curTab(C())")=='train' and not ev('!!LYE||!!LYD'),ev("[curTab(C()),LYE]"))
        ev("setTab('home');lyOpen()");o=ev(KEYS);swipe('week',-140);chk(K+'L29 in reorder mode a sideways swipe changes neither the tab nor the order',ev("curTab(C())")=='home' and ev('LYE')=='home' and ev(KEYS)==o,(ev("curTab(C())"),ev(KEYS)));ev('lyDone()')
        # 6 home
        ev(DATA);pg.wait_for_timeout(200);t=tx();chk(K+'H1 Home offers the next workout with its exercises and a Start button',all(z in t for z in ['Upper','4 exercises · 13 sets','Bench Press','4 × 5','+1 more','Strength Block','Start workout']),t[:400])
        chk(K+'H2 recovery preview starts no 3D renderer and no second map',ev("document.querySelectorAll('.hmh .hmhf img').length==1&&!document.querySelector('.hmv')&&!document.querySelector('canvas')&&!HM3.gl"))
        same=ev("(()=>{const M=recEst(C(),Date.now()).m;return [...document.querySelectorAll('.hmh polygon[data-k]')].every(p=>p.getAttribute('fill')==hmCol(M[p.dataset.k].st))&&[...document.querySelectorAll('.hmhl>div')].every(d=>{const k=MORD.find(k=>MN[k]==d.querySelector('b').innerText);return !k||HMS[M[k].st][0]==d.querySelector('.m').innerText})})()");chk(K+'H3 the preview shows exactly what the shared recovery engine says',same)
        chk(K+'H4 recovery is labelled as an estimate','ESTIMATE' in t.upper() and 'Not a measure of readiness' in t)
        n=ev("(()=>{const s=ymd(new Date(new Date().getFullYear(),new Date().getMonth(),new Date().getDate()-new Date().getDay()));return C().sessions.filter(x=>x.date>=s&&x.date<=td()&&isDone(C(),x)).length})()");chk(K+'H5 weekly activity counts recorded workouts','%d of 3 workouts'%n in t,t)
        pg.click('.hmh .more');pg.wait_for_timeout(500);top=ev("document.querySelector('.lyc[data-k=mus]').getBoundingClientRect().top");chk(K+'H6 Recovery details opens the full card in Progress',ev("curTab(C())")=='body' and ev("view.ps")=='tgt' and 0<=top<200,top)
        ev("setTab('home')");pg.click('.phero button.p');pg.wait_for_timeout(500);chk(K+'H7 Start workout creates today\'s workout and opens it',ev("curTab(C())")=='train' and ev("C().sessions.filter(s=>s.date==td()).length")==1)
        ev("setTab('home')");t=tx();chk(K+'H8 an active workout shows Resume','Resume workout' in t and 'In progress'.upper() in t.upper() and 'Start workout' not in t);pg.click('.phero button.p');pg.wait_for_timeout(300);chk(K+'H9 Resume opens it, no second workout',ev("curTab(C())")=='train' and ev("C().sessions.filter(s=>s.date==td()).length")==1)
        ev("C().sessions.at(-1).ex[0].sl[0].d=true;C().sessions.at(-1).fin=true;sv();setTab('home')");chk(K+'H10 a finished workout shows complete','Workout complete' in tx() and 'Resume' not in tx())
        ev("()=>{const c=C();c.sessions=[];c.prg=null;sv();R()}");t=tx();chk(K+'H11 a new user sees a clear start, no empty data','Ready to train?' in t and 'Log a workout to see your estimate' in t,t[:500])
        w0=ev("C().bw.length");ev("qBw()");pg.fill('#mi','181.4');pg.click('#mo');pg.wait_for_timeout(200);chk(K+'H12 Log weight adds a weigh-in and changes no other',ev("C().bw.length")==w0+1 and ev("C().bw.some(x=>x.d==td()&&x.w=='181.4')"));ev("qBw()");pg.fill('#mi','abc');pg.click('#mo');pg.wait_for_timeout(200);chk(K+'H13 text that is not a weight is refused',ev("C().bw.length")==w0+1)
        # 7 tabs
        nav=ev("tabsFor(C()).map(x=>x[2]).join()");chk(K+'N1 tabs',nav=='Today,Training,History,Progress,Profile',nav)
        if kind=='client':
            pg.click("#nv a:has-text('Profile')");pg.wait_for_timeout(300);t=tx();chk(K+'N2 Profile holds account and preferences only',all(z in t for z in ['sam@x.com','My details','Weekly goal','Settings']) and 'Library' not in t and 'lient' not in t,t);pg.click("text=Settings");pg.wait_for_timeout(300);chk(K+'N3 Settings opens from Profile',ev("SH.length")==1);ev('shClose()');pg.wait_for_timeout(300)
        else:
            ev("go('hub')");chk(K+'C1 trainer Home cards',ev(KEYS).startswith('next,kpi,today,qa') and ev(KEYS).endswith('act'),ev(KEYS))
            for tab,ks in [('overview','sum,next,prg,pr,pg'),('body','rpt,pf,cns,str,load,mus,cmp,bw,pkg'),('targets','wk,mt'),('log','ms,cal,list,rec')]:
                ev("go('client','c9');setTab('%s')"%tab);chk(K+'C2 client '+tab+' cards',ev(KEYS)==ks,ev(KEYS))
            ev("lyOpen()");ev("document.querySelector('.lyc[data-k=rec] .lyb button').click()");ev("lyDone()");ev("go('client',OWN().id);setTab('hist')");chk(K+'C3 the client Log and My Training keep separate orders',ev(KEYS).endswith('rec') or ev(KEYS)=='cal,rec',ev(KEYS))
            ev("go('home')");pg.fill('#clq','may');pg.wait_for_timeout(200);chk(K+'C4 client search still works in Clients','Maya Chen' in tx());pg.fill('#clq','zzz');pg.wait_for_timeout(200);chk(K+'C5 ...and filters','No clients found' in tx());ev("clUpd('')")
        chk(K+'E1 no page errors',not errs,errs);ctx.close()
    # coached client: today, rest day, late, week done
    ctx,pg,errs,cd=app('coached');ev=pg.evaluate;tx=lambda:ev("document.querySelector('.phero').innerText")
    RX="""(L)=>{const c=OWN();c.sessions=[];const D=n=>{const d=new Date();d.setDate(d.getDate()+n);return ymd(d)};CXA.prog={name:'Coach Plan',summary:{weeks:4,start:D(-1)}};cxCur=()=>1;CXA.rx=L.map((x,i)=>({key:'k'+i,version:1,week:x[2]||1,day_name:x[0],planned_date:x[1]==null?null:D(x[1]),exercises:[{n:'Pendlay Row',s:'3',r:'8',w:'90'}]}));view={t:'client',id:c.id,tab:'home'};R()}"""
    ev(RX,[['Lower',0],['Upper',2]]);t=tx();chk("coached P1 today's assigned workout",'TODAY’S WORKOUT' in t.upper() and 'Lower' in t and 'Coach Plan' in t and '3 × 8' in t,t)
    pg.click('.phero button.p');pg.wait_for_timeout(300);chk('coached P2 Start opens the assigned workout, linked to the plan',ev("(C().sessions.at(-1).prx||{}).k")=='k0')
    ev(RX,[['Upper',2]]);t=tx();chk('coached P3 a day without a planned workout is a rest day with the next one named','Rest day' in t and 'Next: Upper' in t and 'Start it early' in t,t);shot(pg,'coached-rest')
    ev(RX,[['Missed',-1],['Upper',2]]);t=tx();chk('coached P4 a missed workout is offered first','Missed' in t and 'PLANNED FOR YESTERDAY' in t.upper(),t)
    ev(RX,[['Any',None]]);t=tx();chk('coached P5 workouts without a date show as Up next','UP NEXT' in t.upper() and 'Any' in t,t)
    ev(RX,[['Done',0],['Next week',None,2]]);ev("()=>{const c=C();c.sessions=[{id:'d',date:ymd(new Date(Date.now()-864e5)),name:'Done',fin:true,ex:[{n:'Lateral Raise',s:'1',r:'12',w:'15',sl:[{r:'12',w:'15',d:true}]}],prx:{k:'k0',v:1}}];R()}");t=tx();chk('coached P6 when the week is done the next one is named','workouts are done' in t and 'Next week' in t,t)
    ev(RX,[]);t=tx();chk('coached P7 nothing planned is said plainly','No workout planned' in t and 'Start a workout anyway' in t,t)
    chk('coached E1 no page errors',not errs,errs);b.close()
sys.exit(chk.done())
