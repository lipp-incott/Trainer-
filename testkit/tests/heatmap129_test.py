"""Library 1.2.9 muscle heatmap (tools/lib129_heatmap_patch.py): recovery + volume modes, rotation, pinch zoom,
muscle selection, gesture isolation, swappable character, coach Workout tab + client Training tab card.
Runs the real coach app with mocked Supabase. recEst is stubbed where exact colours are checked, so the UI is
tested independently of the recovery engine (the engine has its own suite).
Since the 3D character (hm3d129_test) this suite runs with window.HM3OFF=1, i.e. it tests the 2D map that is
kept as the fallback when WebGL or the model is unavailable.
TL_SHOTS=<dir> also saves screenshots."""
import sys,os,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
sys.argv=sys.argv[:1]
from p121_backend import *
from datetime import date,timedelta
res=[];bad=0
def chk(name,cond,info=''):
    global bad
    if not cond:bad+=1
    line=('PASS ' if cond else 'FAIL ')+name+('' if cond else '  -> '+str(info)[:400]);res.append(line);print(line,flush=True)
D=lambda n:(date.today()-timedelta(days=n)).isoformat()
def sess(i,d,name,ex,fin=True):return {'id':'s%d'%i,'date':d,'name':name,'fin':fin,'ex':[{'n':n,'s':'3','r':'8','w':w,'sl':[{'r':'8','w':w,'d':True} for _ in range(3)]} for n,w in ex]}
PUSH=[('Barbell Bench Press - Medium Grip','135')];PULL=[('Pendlay Row','115')];LEGS=[('Dumbbell Romanian Deadlift','50')]
def seed(live=False):
    S=[sess(1,D(1),'Push',PUSH),sess(2,D(3),'Pull',PULL),sess(3,D(9),'Legs',LEGS)]
    if live:S.append(sess(4,D(0),'Push',PUSH,False))
    return {'clients':[{'id':'c1','name':'Maya Chen','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':S}],'tpl':[]}
STUB="""window.recEst=(c)=>({asOf:Date.now(),estimate:true,note:'Estimate from logged training only (test).',m:{
 chest:{st:'high',f:.9,last:'%s',d7:3,i7:0,trend:'up',hoursToGreen:40,contrib:[{n:'Barbell Bench Press - Medium Grip',sets:3,direct:true,last:'%s'}],hist:[{date:'%s',sid:'s1',load:3}]},
 tri:{st:'mod',f:.6,last:'%s',d7:0,i7:3,trend:'down',contrib:[{n:'Barbell Bench Press - Medium Grip',sets:3,direct:false,last:'%s'}],hist:[]},
 lats:{st:'mild',f:.3,last:'%s',d7:3,i7:0,trend:'down',contrib:[],hist:[]},hams:{st:'low',f:.05,last:'%s',d7:0,i7:0,trend:'flat',contrib:[],hist:[]}}});R()"""%(D(1),D(1),D(1),D(1),D(1),D(3),D(9))
SHOTS=os.environ.get('TL_SHOTS')
PTR="""([sel,pts,id])=>{const el=document.querySelector(sel);const r=el.getBoundingClientRect();const ev=(k,x,y,i)=>el.dispatchEvent(new PointerEvent(k,{bubbles:true,cancelable:true,pointerId:i,pointerType:'touch',isPrimary:i==1,clientX:r.left+x,clientY:r.top+y}));return{ev,r}}"""
DRAG="""([sel,x0,y0,dx,steps,ms])=>new Promise(res=>{const el=document.querySelector(sel);const r=el.getBoundingClientRect();const ev=(k,x,y)=>el.dispatchEvent(new PointerEvent(k,{bubbles:true,cancelable:true,pointerId:1,pointerType:'touch',isPrimary:true,clientX:r.left+x,clientY:r.top+y}));
 ev('pointerdown',x0,y0);let i=1;const st=()=>{if(i<=steps){ev('pointermove',x0+dx*i/steps,y0);i++;setTimeout(st,ms)}else{ev('pointerup',x0+dx,y0);res(1)}};setTimeout(st,ms)})"""
PINCH="""([sel,f])=>new Promise(res=>{const el=document.querySelector(sel);const r=el.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;const ev=(k,i,x)=>el.dispatchEvent(new PointerEvent(k,{bubbles:true,cancelable:true,pointerId:i,pointerType:'touch',isPrimary:i==1,clientX:x,clientY:cy}));
 ev('pointerdown',1,cx-40);ev('pointerdown',2,cx+40);let i=1;const st=()=>{if(i<=6){const d=40+40*(f-1)*i/6;ev('pointermove',1,cx-d);ev('pointermove',2,cx+d);i++;setTimeout(st,20)}else{ev('pointerup',1,cx-40*f);ev('pointerup',2,cx+40*f);res(1)}};setTimeout(st,20)})"""
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM')
    b=p.chromium.launch(**({'executable_path':exe} if exe else {}));errs=[]
    def page(db=None,pref=None,w=390,h=844):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,device_scale_factor=2 if SHOTS else 1);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        ctx.add_init_script('window.HM3OFF=1')  # 2D map (the fallback when WebGL is missing); the 3D viewer has hm3d129_test
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+'index.html')
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[db or seed(),pref or {'mig1':1,'swipeOn':1}]);pg.reload();pg.wait_for_timeout(800)
        pg.evaluate("go('client','c1');setTab('body')");pg.wait_for_timeout(300);return pg
    def shot(pg,n,sel='.hmc,.hmvol'):
        if SHOTS:
            Path(SHOTS).mkdir(parents=True,exist_ok=True);pg.evaluate(f"document.querySelector('{sel}').scrollIntoView({{block:'start'}})");pg.wait_for_timeout(200);pg.screenshot(path=str(Path(SHOTS)/(n+'.png')))
    P=page()
    chk('Progress shows the Muscles card in Recovery mode by default, with the Recovery / Training volume switch',P.locator('.hmc.hmrec').count()==1 and P.locator('.hmsg button').count()==2 and P.evaluate("HM.v")=='rec')
    chk('the old Muscle volume card is not shown twice (one muscles card)',P.locator('.mc').count()==1,P.locator('.mc').count())
    noeng=P.evaluate("typeof recEst!='function'")
    if noeng:
        chk('without the recovery engine every muscle is grey "Not enough data" and the page says so',P.locator('.hmun').count()==1 and P.evaluate("[...document.querySelectorAll('.hmvw[data-v=front] polygon[data-k]')].every(x=>x.getAttribute('fill')=='#5d6175')"))
    else:
        chk('with the recovery engine the map renders a colour for every muscle',P.evaluate("[...document.querySelectorAll('.hmvw[data-v=front] polygon[data-k]')].every(x=>/^#|^hsl|^rgb/.test(x.getAttribute('fill')))"))
    P.evaluate(STUB);P.wait_for_timeout(200)
    fills=P.evaluate("Object.fromEntries(['chest','tri','lats','hams','quads'].map(k=>[k,(document.querySelector('.hmvw polygon[data-k='+k+']')||{getAttribute:()=>null}).getAttribute('fill')]))")
    want={'chest':P.evaluate("hmCol('high')"),'tri':P.evaluate("hmCol('mod')"),'lats':P.evaluate("hmCol('mild')"),'hams':P.evaluate("hmCol('low')"),'quads':P.evaluate("hmCol('none')")}
    chk('recovery colours follow the estimate: red high, orange recovering, yellow mild, green low, grey no data',fills==want,[fills,want])
    chk('the five colours are distinct and grey means no data',len(set(want.values()))==5 and P.locator('.hmlg span').count()==5)
    chk('the estimate note is shown next to the map',P.locator('.hmnote').inner_text().startswith('Estimate from logged training only'),P.locator('.hmnote').inner_text())
    chk('muscles are listed most fatigued first (accessible alternative to the map)',P.evaluate("[...document.querySelectorAll('.hmrec .mrw')].map(x=>x.id).slice(0,4).join()")=='rr_chest,rr_tri,rr_lats,rr_hams',P.evaluate("[...document.querySelectorAll('.hmrec .mrw')].map(x=>x.id).slice(0,4).join()"))
    shot(P,'01-recovery')
    P.evaluate("document.querySelector('.hmvw[data-v=front] polygon[data-k=chest]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");P.wait_for_timeout(250)
    t=P.locator('#rr_chest .mdet').inner_text() if P.locator('#rr_chest .mdet').count() else ''
    chk('tapping a muscle on the map selects it and shows status, last trained, direct/indirect sets, trend, exercises and workouts',P.evaluate("HM.rs")=='chest' and all(x.lower() in t.lower() for x in ['High fatigue','Last trained','3 direct · 0 indirect sets','Fatigue rising','Barbell Bench Press','recent workouts']),t)
    chk('the selected muscle is outlined and the others are dimmed',P.evaluate("document.querySelector('.hmvw polygon[data-k=chest]').getAttribute('stroke')")=='#fff' and P.evaluate("document.querySelector('.hmvw polygon[data-k=quads]').getAttribute('opacity')")=='.38')
    shot(P,'02-selected')
    P.evaluate("document.querySelector('#rr_chest .mrb').click()");P.wait_for_timeout(200)
    chk('tapping the selected row again clears the selection',P.evaluate("HM.rs")==None)
    # rotation, momentum, snap, isolation
    tab=P.evaluate("curTab(C())")
    P.evaluate(DRAG,['.hmv',150,200,220,8,20]);P.wait_for_timeout(1500)
    a=P.evaluate("Math.round(((HMV.a%360)+360)%360)")
    chk('a horizontal swipe on the character rotates it and it settles on a view (front or rear)',a in (0,180),a)
    chk('rotating the character never changes the client tab (gesture isolation, swipes on)',P.evaluate("curTab(C())")==tab and P.evaluate("view.t")=='client')
    chk('a rotate does not select a muscle',P.evaluate("HM.rs")==None)
    P.evaluate("hmTo(180)");P.wait_for_timeout(450)
    chk('Rear shortcut turns to the rear view and labels it',P.evaluate("Math.round(((HMV.a%360)+360)%360)")==180 and P.locator('.hma').text_content()=='Rear' and P.evaluate("getComputedStyle(document.querySelector('.hmvw[data-v=back]')).visibility")=='visible')
    shot(P,'03-rear')
    P.locator('.hmbar button',has_text='Front').click();P.wait_for_timeout(450)
    chk('Front shortcut turns back to the front view',P.evaluate("Math.round(((HMV.a%360)+360)%360)")==0 and P.locator('.hma').text_content()=='Front')
    P.evaluate(DRAG,['.hmv',150,200,60,4,15]);P.wait_for_timeout(80)
    mid=P.evaluate("[document.querySelector('.hmvw[data-v=front]').style.transform]")
    chk('mid-turn the view is narrowed (simulated turntable)',mid[0].startswith('scaleX(0.') ,mid)
    P.wait_for_timeout(1200)
    P.evaluate(PINCH,['.hmv',2]);P.wait_for_timeout(200)
    z=P.evaluate("HMV.z")
    chk('pinch to zoom enlarges the character (up to 3x) and shows Reset zoom',1.5<z<=3 and P.locator('.hmzr').is_visible(),z)
    P.locator('.hmzr').click();P.wait_for_timeout(150)
    chk('Reset zoom returns to 1x',P.evaluate("HMV.z")==1)
    chk('the viewer is excluded from tab swipes and swipe-down (data-gesture="own")',P.evaluate("document.querySelector('.hmv').matches('[data-gesture=\"own\"]')"))
    # volume mode
    P.evaluate("hmMode('vol')");P.wait_for_timeout(200)
    chips=P.evaluate("[...document.querySelectorAll('.hmvol .chs button')].map(x=>x.textContent)")
    chk('Training volume mode has Workout, 7, 14 and 30 day periods (and keeps Month, 3 months, All, Custom)',chips[:4]==['Workout','7 days','14 days','30 days'] and all(x in chips for x in ['Month','3 months','All','Custom']),chips)
    P.evaluate("hmSet('m','14')");P.wait_for_timeout(150)
    chk('14 days covers the last 14 days',P.locator('.hmvol .hmn b').inner_text()=='Last 14 days' and '3 sessions' in P.locator('.hmvol').inner_text(),P.locator('.hmvol .hmn b').inner_text())
    vf=P.evaluate("document.querySelector('.hmvw polygon[data-k=chest]').getAttribute('fill')")
    chk('volume uses the blue scale, never the recovery colours',vf.startswith('hsl(19') or vf.startswith('hsl(20') or vf.startswith('hsl(21') or vf=='#4a4e66',vf)
    chk('volume names muscles with little or no work in the period',('Little or no work this period' in P.locator('.hmvol').inner_text()) and 'Calves' in P.locator('.hmun').inner_text())
    P.evaluate("document.querySelector('.hmvw[data-v=front] polygon[data-k=chest]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");P.wait_for_timeout(250)
    chk('tapping a muscle in volume mode shows direct and indirect sets',P.locator('.hmvol .mdet').count()==1 and 'direct ·' in P.locator('.hmvol .mdet').inner_text(),P.locator('.hmvol').inner_text()[:300])
    shot(P,'04-volume')
    P.evaluate("hmSet('m','ws')");P.wait_for_timeout(150)
    chk('Workout period shows the latest workout',P.locator('.hmvol .hmn b').inner_text().startswith('Push'),P.locator('.hmvol .hmn b').inner_text())
    P.evaluate("hmMode('rec')")
    # workout tab mini card
    P.evaluate("setTab('workout')");P.wait_for_timeout(200)
    chk('coach Workout tab (no workout in progress) has a collapsed Muscle recovery card',P.locator('details.hmd').count()==1 and P.locator('details.hmd .hmv').count()==0)
    P.locator('details.hmd summary').click();P.wait_for_timeout(300)
    chk('opening it shows the recovery map in place (no pop-up)',P.locator('details.hmd .hmv').count()==1 and P.evaluate("SH.length")==0)
    chk('its summary names the muscles still recovering',('Still recovering: Chest, Triceps' in P.locator('details.hmd summary').inner_text()),P.locator('details.hmd summary').inner_text())
    shot(P,'05-workout-tab','details.hmd')
    L=page(seed(True));L.evaluate("setTab('workout')");L.wait_for_timeout(200)
    chk('during a live workout the Workout tab has no recovery card (no clutter while logging)',L.locator('details.hmd').count()==0)
    # swappable character
    art="""HM_ART={views:[0,90,180,270].map(a=>({id:'v'+a,label:'View '+a,a,w:100,h:200,img:'data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="200"><rect width="100" height="200" fill="#888"/></svg>'),regions:{chest:['30 40 70 40 70 70 30 70'],quads:['30 110 70 110 70 160 30 160']}}))};HMV.a=0;R()"""
    A=page();A.evaluate(STUB);A.evaluate(art);A.wait_for_timeout(200)
    chk('a character manifest replaces the built-in map (4 views)',A.locator('.hmvw').count()==4 and A.locator('.hmvw img').count()==4)
    A.evaluate("hmTo(90)");A.wait_for_timeout(450)
    op=A.evaluate("[...document.querySelectorAll('.hmvw')].map(x=>+x.style.opacity)")
    chk('rotating to 90 degrees shows the 90-degree view',op[1]==1 and A.locator('.hma').text_content()=='View 90',op)
    A.evaluate("document.querySelector('.hmvw[data-v=v90] polygon[data-k=chest]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");A.wait_for_timeout(200)
    chk('muscle regions in the manifest are tappable by muscle id',A.evaluate("HM.rs")=='chest')
    chk('manifest regions are coloured by the estimate',A.evaluate("document.querySelector('.hmvw[data-v=v90] polygon[data-k=chest]').getAttribute('fill')")==A.evaluate("hmCol('high')"))
    # client app build carries the same code
    cl=(ROOT/'client'/'app.html').read_text(encoding='utf-8')
    chk('client app build includes the heatmap and the Training tab card',all(x in cl for x in ['function recCard(','train:c=>pTrain(c)+hmMini(c)','function hmFig(']))
    chk('no page errors',not errs,errs[:5])
    b.close()
print('%d checks: %d failed'%(len(res),bad));print('ALL PASSED' if not bad else 'FAILURES')
sys.exit(1 if bad else 0)
