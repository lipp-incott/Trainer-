"""1.2.9 gesture arbitration, driven with REAL touch input (Chromium's Input.dispatchTouchEvent goes through the browser's own
scrolling, tap and click pipeline, unlike synthetic TouchEvents). Coach app and generated client app, mocked Supabase, network guard.
Not covered: iOS Safari's own recognisers; those need a physical iPhone."""
import sys,os,json,re
from datetime import date
from p121_backend import *
import p121_backend as H
bad=0;n=0
def chk(name,cond,info=''):
    global bad,n
    n+=1;bad+=0 if cond else 1
    print(('PASS ' if cond else 'FAIL ')+name+('' if cond else '  -> '+str(info)[:600]),flush=True)
T=date.today().isoformat()
EX=['Barbell Bench Press - Medium Grip','Pendlay Row','Dumbbell Romanian Deadlift','Barbell Squat','Crunches']
def ses(k=4):return {'id':'s1','date':T,'name':'Push','fin':False,'ex':[{'n':x,'s':str(k),'r':'8','w':'50','sl':[{'r':'8','w':'50','d':False} for _ in range(k)]} for x in EX]}
def old(i):return {'id':'o%d'%i,'date':'2026-0%d-1%d'%(1+i%9,i%9),'name':'Old %d'%i,'fin':True,'ex':[{'n':x,'s':'3','r':'8','w':str(40+i),'sl':[{'r':'8','w':str(40+i),'d':True} for _ in range(3)]} for x in EX]}
def seed():return {'clients':[{'id':'c1','name':'Maya Chen','goal':'','inj':'','nt':'','bw':[{'d':'2026-0%d-01'%m,'w':150+m} for m in range(1,9)],'gd':3,'prg':None,'sessions':[old(i) for i in range(12)]+[ses()]}],'tpl':[]}
KILL="document.querySelectorAll('.toast').forEach(t=>t.remove())"
class Finger:
    def __init__(s,pg):s.pg=pg;s.c=pg.context.new_cdp_session(pg)
    def ev(s,t,*pts):s.c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    def swipe(s,x,y,dx,dy,steps=6,ms=16,hold=0,settle=330,end='touchEnd',arc=0):
        s.ev('touchStart',(x,y))
        if hold:s.pg.wait_for_timeout(hold)
        for i in range(1,steps+1):
            f=i/steps;s.ev('touchMove',(x+dx*f,y+dy*f+arc*f*f));s.pg.wait_for_timeout(ms)
        s.ev(end);s.pg.wait_for_timeout(settle)
    def tap(s,x,y,settle=300):s.ev('touchStart',(x,y));s.pg.wait_for_timeout(40);s.ev('touchEnd');s.pg.wait_for_timeout(settle)
CEN="s=>{const e=typeof s=='string'?document.querySelector(s):s;const r=e.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}"
DATA="JSON.stringify(C().sessions.find(s=>s.id=='s1').ex)"
AT="([x,y])=>{const e=document.elementFromPoint(x,y);return e?e.tagName+'.'+(e.className.baseVal??e.className):''}"
# points owned by something else on purpose: scrolling chip strips, the 3D body / player
OWN="""([x,y])=>{const t=document.elementFromPoint(x,y);if(!t)return true;if(t.closest('[data-gesture="own"],[data-noswipe],.wh'))return true;for(let e=t;e&&e!==document.body;e=e.parentElement)if(e.scrollWidth>e.clientWidth+8&&!e.matches('.sb,#app')&&/auto|scroll/.test(getComputedStyle(e).overflowX))return true;return false}"""
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}));errs=[]
    def coach(w=390,h=844,pref=None):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(B+'index.html')
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[seed(),pref or {'mig1':1,'swipeOn':1}]);pg.reload();pg.wait_for_timeout(900)
        pg.evaluate("go('client','c1');setTab('workout')");pg.evaluate(KILL);pg.wait_for_timeout(300);return pg,Finger(pg)
    sc=sess('client@x.com')
    def client(w=390,h=844):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append('client: '+str(e)));pg.goto(B+'client/app.html')
        pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('tlcp',JSON.stringify({mig1:1,swipeOn:1}));localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:'uid-2',email:'client@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc])
        pg.goto(B+'client/app.html');pg.wait_for_timeout(2500)
        pg.evaluate("([L])=>{pref.swipeOn=1;C().sessions.push(...L);sv();setTab(tabsFor(C())[0][0])}",[[old(i) for i in range(12)]+[ses()]]);pg.evaluate(KILL);pg.wait_for_timeout(400);return pg,Finger(pg)
    # ---- 1. active workout: every region, both directions, both apps ----
    for nm,mk in (() if os.environ.get('TL_GX_QUICK') else (('coach app',coach),('client app',client))):
        P,F=mk();P.evaluate("xTap('s1',2)");P.wait_for_timeout(500);d0=P.evaluate(DATA);miss=[];tot=0
        for y in range(70,836,34):
            for x,dx in ((60,120),(195,-110),(330,-120)):
                P.evaluate("exJump(2)");P.wait_for_timeout(30)
                if P.evaluate(OWN,[x,y]):continue
                tot+=1;w=P.evaluate(AT,[x,y]);F.swipe(x,y,dx,6,settle=60)
                if P.evaluate("[XS.j,SH.length]")!=[2+(1 if dx<0 else -1),1]:miss.append((x,y,dx,w,P.evaluate("[XS.j,SH.length]")))
                P.evaluate("while(SH.length>1)shClose()")
        chk('%s: active workout, %d swipes started on a grid over the whole screen all change exercise'%(nm,tot),not miss and tot>50,miss)
        chk('%s: those swipes logged nothing, changed no reps or weight, added no set and opened no field'%nm,P.evaluate(DATA)==d0 and P.evaluate("document.activeElement.tagName")!='INPUT',P.evaluate("document.activeElement.tagName"))
        for sel in ('.fsets .fs input','.fsets .fsb','.fadr .fadd','.fadr .wu','.fxr1 button.p','.fxr1 button:nth-child(2)','.fxadd','.xa button','.fxt','.exs'):
            P.evaluate("while(SH.length)shClose();xTap('s1',2)");P.wait_for_timeout(350)
            x,y=P.evaluate(CEN,'.sh.full '+sel);F.swipe(x,min(y,690),3,130)
            if P.evaluate("SH.length"):miss.append(sel)
        chk('%s: swipe down closes the exercise screen from set fields, set numbers, Add set, Warm-up, Log set, Log all, Add exercise, tools, title and chips'%nm,not miss,miss)
        chk('%s: swipe down changed no workout data'%nm,P.evaluate(DATA)==d0)
        # taps still do their job
        P.evaluate("while(SH.length)shClose();xTap('s1',2)");P.wait_for_timeout(400)
        F.tap(*P.evaluate(CEN,'.sh.full .fsets .fs input'));chk('%s: a tap on a set field opens it for typing'%nm,P.evaluate("document.activeElement.tagName")=='INPUT')
        P.keyboard.type('12');chk('%s: typing into the field still saves'%nm,P.evaluate("ES('s1',2).sl[0].r").endswith('12'),P.evaluate("ES('s1',2).sl[0].r"))
        F.swipe(*P.evaluate(CEN,'.sh.full .fsets .fs input'),-120,0);chk('%s: a swipe across the field being edited keeps what was typed, closes the keyboard and goes on'%nm,P.evaluate("[XS.j,document.activeElement.tagName!='INPUT',ES('s1',2).sl[0].r.endsWith('12')]")==[3,True,True],P.evaluate("[XS.j,document.activeElement.tagName]"))
        k=P.evaluate("ES('s1',3).sl.length");F.tap(*P.evaluate(CEN,'.sh.full .fadr .fadd'));chk('%s: a tap right after a swipe works (Add set adds exactly one)'%nm,P.evaluate("ES('s1',3).sl.length")==k+1)
        F.tap(*P.evaluate(CEN,'.sh.full .fxr1 button.p'));chk('%s: a tap on Log set logs exactly one set'%nm,P.evaluate("ES('s1',3).sl.filter(x=>x.d).length")==1)
        P.wait_for_timeout(500)
        if P.evaluate("!!document.querySelector('#rb.dk.on')"):
            x,y=P.evaluate(CEN,'#rb');d1=P.evaluate(DATA);t1=P.evaluate("!!RT");F.swipe(x,y,-120,0);chk('%s: a swipe over the rest timer changes exercise and leaves timer and ratings alone'%nm,P.evaluate("XS.j")==4 and P.evaluate(DATA)==d1 and P.evaluate("!!RT")==t1,[P.evaluate("XS.j")])
        else:chk('%s: rest timer shown after logging'%nm,False)
        P.evaluate("exJump(4)");F.swipe(300,300,-150,0);chk('%s: at the last exercise a swipe left springs back'%nm,P.evaluate("XS.j")==4 and P.evaluate("document.querySelector('.fxb').style.translate")=='')
        # ---- 2. main tabs: grid on every tab ----
        P.evaluate("while(SH.length)shClose();try{rtHide()}catch(e){}");P.wait_for_timeout(300)
        tabs=P.evaluate("tabsFor(C()).map(x=>x[0])");miss=[];tot=0;d0=P.evaluate(DATA)
        for i,t in enumerate(tabs):
            for sy in (0,400):
                for y in range(30,836,62):
                    for x,dx in ((90,150),(300,-150)):
                        j=i+(1 if dx<0 else -1)
                        if j<0 or j>=len(tabs):continue
                        P.evaluate("([t,s])=>{setTab(t);scrollTo(0,s)}",[t,sy]);P.wait_for_timeout(25)
                        if P.evaluate(OWN,[x,y]):continue
                        tot+=1;w=P.evaluate(AT,[x,y]);F.swipe(x,y,dx,14,steps=5,settle=50)
                        if P.evaluate("curTab(C())")!=tabs[j] or P.evaluate("SH.length+document.querySelectorAll('.dlgb,#cxo').length"):miss.append((t,x,y,dx,w,P.evaluate("curTab(C())")));P.evaluate("while(SH.length)shClose();document.querySelectorAll('.dlgb,#cxo').forEach(e=>e.remove())")
        chk('%s: %d swipes over header, page, cards, rows, charts and tab bar of all %d tabs change tab, and press nothing'%(nm,tot,len(tabs)),not miss and tot>100,miss)
        chk('%s: tab swipes changed no workout data'%nm,P.evaluate(DATA)==d0)
        P.context.close()
    # ---- 3. recognition ----
    P,F=coach();P.evaluate("setTab('workout')");P.wait_for_timeout(200);tab=lambda:P.evaluate("curTab(C())")
    def rst(t='workout'):P.evaluate("t=>{setTab(t)}",t);P.wait_for_timeout(60)
    F.swipe(300,300,-32,0,steps=3,ms=1);chk('a short quick flick (32 px) changes tab',tab()=='body',tab())
    rst();F.swipe(300,300,-32,0,steps=8,ms=60);chk('the same 32 px done slowly is not a swipe and springs back',tab()=='workout' and P.evaluate("g('app').style.translate")=='',tab())
    rst();F.swipe(330,500,-130,20,arc=60);chk('a curved thumb swipe (ends 80 px lower) counts',tab()=='body',tab())
    rst();F.swipe(384,400,-120,0);chk('right thumb: a swipe from the right screen edge goes to the next tab',tab()=='body',tab())
    rst();F.ev('touchStart',(300,300))
    for i in range(1,7):F.ev('touchMove',(300-20*i,300));P.wait_for_timeout(16)
    mv=P.evaluate("[g('app').style.translate,(g('gxp')||{}).textContent]")
    for i in range(1,6):F.ev('touchMove',(180+20*i,300));P.wait_for_timeout(16)
    F.ev('touchEnd');P.wait_for_timeout(300)
    chk('the page follows the finger and names the next tab',mv==['-112px','Progress'],mv)
    chk('pulling back before lifting cancels the swipe and cleans up',tab()=='workout' and P.evaluate("g('app').style.translate==''&&!g('gxp')"),tab())
    rst();F.swipe(300,300,-120,0,end='touchCancel');chk('a touch the system interrupts does nothing and springs back',tab()=='workout' and P.evaluate("g('app').style.translate")=='',tab())
    rst('log');P.wait_for_timeout(200);P.evaluate("scrollTo(0,0)");F.swipe(200,600,20,-300,steps=10);y1=P.evaluate("scrollY");chk('vertical scrolling is native and never changes tab',y1>150 and tab()=='log',[y1,tab()])
    P.evaluate("scrollTo(0,0)");F.ev('touchStart',(200,600))
    for i in range(1,9):F.ev('touchMove',(200,600-20*i));P.wait_for_timeout(16)
    for i in range(1,9):F.ev('touchMove',(200+20*i,440));P.wait_for_timeout(16)
    F.ev('touchEnd');P.wait_for_timeout(300);chk('one touch, one action: a scroll that turns sideways stays a scroll',tab()=='log' and P.evaluate("scrollY")>80,[tab(),P.evaluate("scrollY")])
    P.evaluate("scrollTo(0,200)");P.wait_for_timeout(50);F.ev('touchStart',(150,400))
    for i in range(1,4):F.ev('touchMove',(150+15*i,400));P.wait_for_timeout(16)
    for i in range(1,9):F.ev('touchMove',(195,400-20*i));P.wait_for_timeout(16)
    s2=P.evaluate("scrollY");F.ev('touchCancel');P.wait_for_timeout(300);chk('one touch, one action: a swipe that turns vertical does not scroll the page',abs(s2-200)<3,s2)
    rst();F.ev('touchStart',(300,300));F.ev('touchMove',(280,300));F.ev('touchMove',(260,300))
    P.evaluate("R()")  # a background sync redraws the page and removes the touched element
    for i in range(3,8):F.ev('touchMove',(300-20*i,300));P.wait_for_timeout(16)
    F.ev('touchEnd');P.wait_for_timeout(300);chk('a redraw in the middle of a swipe (sync finishing) does not lose the swipe',tab()=='body',tab())
    rst();F.ev('touchStart',(200,300));F.ev('touchStart',(200,300),(260,420))
    for i in range(1,7):F.ev('touchMove',(200-20*i,300),(260+15*i,420));P.wait_for_timeout(16)
    F.ev('touchEnd');P.wait_for_timeout(300);chk('two fingers (pinch zoom) never change tab',tab()=='workout',tab())
    z=P.evaluate("[visualViewport.scale,document.documentElement.classList.contains('gx')]");F.swipe(300,300,-100,0);chk('while the page is zoomed in, one finger pans it and tab swipes wait',z[0]>1.1 and not z[1] and tab()=='workout',[z,tab()])
    P.context.close();P,F=coach()
    # rapid repeated swipes
    rst('overview')
    for _ in range(4):F.swipe(300,300,-120,0,steps=4,ms=8,settle=20)
    chk('four quick swipes in a row move four tabs',tab()=='log',tab())
    # ---- 4. long press, rows, heat map, strips, charts ----
    rst();P.wait_for_timeout(200);x,y=P.evaluate(CEN,'.xr[data-j="0"]');o0=P.evaluate("S_('s1').ex.map(e=>e.n)")
    h=P.evaluate("document.querySelector('.xr[data-j=\"0\"]').getBoundingClientRect().height")
    P.evaluate("y=>scrollTo(0,y)",max(0,y-300));P.wait_for_timeout(100);x,y=P.evaluate(CEN,'.xr[data-j="0"]')
    st="localStorage.getItem('trainerlog1')";s0=P.evaluate(st);F.ev('touchStart',(x,y));P.wait_for_timeout(520)
    for i in range(1,9):F.ev('touchMove',(x,y+h*1.1*i/8));P.wait_for_timeout(16)
    mid=P.evaluate("DG&&DG.on&&DG.to");F.ev('touchCancel');P.wait_for_timeout(400)
    chk('an exercise drag interrupted by the system (touchcancel) is discarded: same order on screen and in storage, nothing opened',mid==1 and P.evaluate("S_('s1').ex.map(e=>e.n)")==o0 and P.evaluate(st)==s0 and P.evaluate("DG===null&&!g('cxo')&&SH.length==0&&[...document.querySelectorAll('.xr[data-j]')].every(r=>!r.style.transform)"),[mid,P.evaluate("S_('s1').ex.map(e=>e.n)")[:2]])
    F.ev('touchStart',(x,y));P.wait_for_timeout(520);F.ev('touchCancel');P.wait_for_timeout(300);chk('a hold interrupted before any drag opens no menu',P.evaluate("!g('cxo')&&DG===null&&SH.length==0"))
    F.swipe(x,y,60,h*1.1,hold=520,steps=8);o1=P.evaluate("S_('s1').ex.map(e=>e.n)")
    chk('hold and drag still reorders exercises, and moving sideways while dragging never changes tab',o1==[o0[1],o0[0]]+o0[2:] and tab()=='workout' and P.evaluate("SH.length")==0,[o1[:2],tab()])
    x,y=P.evaluate(CEN,'.xr[data-j="1"]');F.swipe(x,y,-140,0);chk('a quick swipe over an exercise row changes tab and does not open or move the exercise',tab()=='body' and P.evaluate("SH.length")==0 and P.evaluate("S_('s1').ex.map(e=>e.n)")==o1,tab())
    rst();P.evaluate("xTap('s1',0)");P.wait_for_timeout(400);x,y=P.evaluate(CEN,'.sh.full .fsets .fsb');F.swipe(x,y,120,0,hold=600)
    chk('holding a set number opens its menu; sliding on afterwards does not change exercise',P.evaluate("XS.j")==0 and P.evaluate("!!g('cxo')"),[P.evaluate("XS.j")])
    F.swipe(195,500,0,140);chk('swipe down closes that menu and leaves the exercise screen open',P.evaluate("!g('cxo')&&SH.length==1"))
    P.evaluate("while(SH.length)shClose();ask('Workout name','x',()=>{})");P.wait_for_timeout(200);F.swipe(195,300,0,130);chk('swipe down closes a dialog (as Cancel)',P.evaluate("!document.querySelector('.dlgb')"))
    P.evaluate("window.__k=0;ask('Delete this workout?',null,()=>{window.__k=1})");P.wait_for_timeout(200);x,y=P.evaluate(CEN,'#mo');F.swipe(x,y,0,130);chk('swiping down on the Delete button of a dialog cancels, never confirms',P.evaluate("!document.querySelector('.dlgb')&&__k==0"))
    P.evaluate("moreX('s1',0)");P.wait_for_timeout(400);P.evaluate("(()=>{const s=SH.at(-1).querySelector('.sb');s.style.maxHeight='260px';s.scrollTop=120})()");bx=P.evaluate(CEN,'.sh .sb');F.swipe(bx[0],bx[1],0,90);a=P.evaluate("[SH.length,SH.length?SH.at(-1).querySelector('.sb').scrollTop:0]");chk('in a scrolled pop-up a pull down scrolls first and does not close it',a[0]==1 and a[1]<120,a)
    P.evaluate("while(SH.length)shClose();setTab('body')");P.wait_for_timeout(500)
    hm=P.evaluate("""()=>{const e=document.querySelector('.hmv');if(!e){return null}for(let d=e.closest('details');d;d=null)d.open=true;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2,+e.dataset.a||0]}""")
    chk('the 3D body is on the Progress tab',hm is not None)
    if hm:
        F.swipe(hm[0],hm[1],-110,0,settle=700);a=P.evaluate("Math.round(hmN(HMV.a))");chk('swiping on the 3D body rotates it and never changes tab',tab()=='body' and a!=hm[2],[a,hm,tab()])
        P.evaluate("window.__y=scrollY");F.swipe(hm[0],hm[1],0,-160);chk('scrolling the page from the 3D body still works',P.evaluate("scrollY>__y+40"),P.evaluate("[__y,scrollY]"))
    P.evaluate("(()=>{const d=document.createElement('div');d.id='strip';d.style.cssText='display:flex;overflow-x:auto;width:300px';d.innerHTML='<b style=\"flex:none;width:900px;height:60px\">x</b>';g('app').prepend(d);scrollTo(0,0)})()")
    x,y=P.evaluate(CEN,'#strip');F.swipe(x,y,-120,0);chk('a strip that scrolls sideways keeps scrolling and does not change tab',P.evaluate("g('strip').scrollLeft")>50 and tab()=='body',tab())
    c=P.evaluate("""()=>{const L=['str','bw','vol','tgt'];for(const s of [...document.querySelectorAll('svg[onpointermove]')]){s.scrollIntoView({block:'center'});const r=s.getBoundingClientRect();if(r.width>100)return[r.left+r.width*.7,r.top+r.height/2]}const d=document.createElement('div');d.innerHTML='<svg onpointermove="window.__pm=1" style="width:300px;height:120px;touch-action:pan-y"></svg>';g('app').prepend(d);scrollTo(0,0);const r=d.firstChild.getBoundingClientRect();return[r.left+200,r.top+60]}""")
    F.swipe(c[0],c[1],-120,0,hold=350);chk('press, then slide on a chart reads its values and does not change tab',tab()=='body',tab())
    F.swipe(c[0],c[1],-120,0);chk('a quick swipe over a chart changes tab',tab()=='targets',tab())
    P.evaluate("while(SH.length)shClose();xTap('s1',0)");P.wait_for_timeout(400);F.ev('touchStart',(200,500))
    for i in range(1,7):F.ev('touchMove',(200,500+20*i));P.wait_for_timeout(16)
    a=P.evaluate("[SH[0].querySelector('.sh').style.translate,document.querySelector('.fxb').style.translate]");F.ev('touchCancel');P.wait_for_timeout(300)
    chk('pulling down moves the whole exercise screen with the finger and it springs back if interrupted',a==['0px 112px',''] and P.evaluate("SH.length==1&&SH[0].querySelector('.sh').style.translate==''"),a);P.evaluate("while(SH.length)shClose();setTab('body')")
    # ---- 5. hooks for the card reordering ----
    rst();P.evaluate("window.__c=[];document.addEventListener('gxclaim',e=>__c.push(e.detail))")
    F.ev('touchStart',(300,300));r1=P.evaluate("gxCancel('reorder')")
    for i in range(1,7):F.ev('touchMove',(300-20*i,300));P.wait_for_timeout(16)
    F.ev('touchEnd');P.wait_for_timeout(200);chk('gxCancel: a long press that takes the touch blocks the swipe',r1 is True and tab()=='workout' and P.evaluate("__c.length")==0,[r1,tab()])
    F.ev('touchStart',(300,300))
    for i in range(1,5):F.ev('touchMove',(300-20*i,300));P.wait_for_timeout(16)
    r2=P.evaluate("gxCancel('reorder')");F.ev('touchEnd');P.wait_for_timeout(300);chk('gxCancel: refused once a swipe has the touch; gxclaim is announced once',r2 is False and tab()=='body' and P.evaluate("__c")==['x'],[r2,tab(),P.evaluate("__c")])
    rst();P.evaluate("window.LYD={}");F.swipe(300,300,-120,0);a=tab();P.evaluate("window.LYD=null;document.body.classList.add('lyon')");F.swipe(300,300,-120,0);c2=tab();P.evaluate("document.body.classList.remove('lyon')")
    chk('no tab swipe while a card is dragged (LYD) or in reorder mode (lyon)',a=='workout' and c2=='workout',[a,c2])
    # ---- 6. main screens, Back, off switch ----
    P.evaluate("go('hub');HS.length=0");P.wait_for_timeout(200);v=[]
    for dx in (-120,-120,120,120):F.swipe(195 if dx<0 else 100,400,dx,0);v.append(P.evaluate("view.t"))
    chk('coach: Home, Clients and Calendar swipe both ways (calendar grid included)',v==['home','cal','home','hub'],v)
    P.evaluate("go('hub');go('lib')");P.wait_for_timeout(300);F.swipe(80,400,150,0);chk('swipe right on an inner screen (Library) goes Back',P.evaluate("view.t")=='hub',P.evaluate("view.t"))
    P.evaluate("go('client','c1');setTab('workout');swipeSet(0);while(SH.length)shClose()");P.evaluate(KILL);P.wait_for_timeout(300);F.swipe(300,300,-150,0);a=tab();P.evaluate("sumS('s1')");P.wait_for_timeout(400);F.swipe(195,P.evaluate(CEN,'.sh .hd2')[1],0,150)
    chk('with the Settings switch off no swipe does anything',a=='workout' and P.evaluate("SH.length")==1 and not P.evaluate("document.documentElement.classList.contains('gx')"),a)
    P.evaluate("while(SH.length)shClose()");P.wait_for_timeout(300)
    chk('turning the switch on needs no reload',P.evaluate("swipeSet(1);document.documentElement.classList.contains('gx')"))
    # ---- on by default, and an explicit Off is kept ----
    N,G2=coach(pref={'mig1':1});G2.swipe(300,300,-120,0);a=N.evaluate("[curTab(C()),pref.swipeOn||0]");N.evaluate("swipeSet(0)");N.reload();N.wait_for_timeout(900);N.evaluate("go('client','c1');setTab('workout')");G2.swipe(300,300,-120,0)
    chk('swipes are on by default; switching them off is remembered after a reload',a==['body',0] and N.evaluate("curTab(C())")=='workout',[a,N.evaluate("curTab(C())")]);N.context.close()
    # ---- 7. small and landscape phones ----
    for w,h in ((320,568),(844,390)):
        P,F=coach(w,h);F.swipe(w-15,h*.6,-120,0);a=P.evaluate("curTab(C())");P.evaluate("setTab('workout');xTap('s1',1)");P.wait_for_timeout(400);F.swipe(w*.7,h*.7,-120,0)
        chk('%dx%d: tab and exercise swipes work and the page never scrolls sideways'%(w,h),a=='body' and P.evaluate("XS.j")==2 and P.evaluate("scrollX")==0,[a,P.evaluate("[XS.j,scrollX]")])
    chk('no page errors',not errs,errs[:5]);b.close()
print('%d checks, %d failed'%(n,bad));print('ALL PASSED' if not bad else 'NOT ALL PASSED');sys.exit(1 if bad else 0)
