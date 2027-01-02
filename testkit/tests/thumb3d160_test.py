"""1.6.0 thumbnails that open the 3D demonstration. Real touch input, real WebGL (software), coach and client apps.
Checks: only approved motions, in the Library, workouts, the exercise picker and the Program Builder; one shared player; static pictures and no 3D file before a tap;
progress, selection, scroll position and typed values stay; every way a sheet can go gives the renderer back.
TL_SHOTS=<dir> also saves screenshots."""
import sys,os,json,re,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from p20_common import *
chk=Checks();SHOTS=os.environ.get('TL_SHOTS')
GL=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']
spec=importlib.util.spec_from_file_location('embed',ROOT/'tools/demo3d/embed.py');E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
REV=json.dumps(E.table(E.C['motions']),ensure_ascii=False);OKS=json.loads((ROOT/'tools/demo3d/approvals.json').read_text(encoding='utf-8'))['approved']
# ---- no other way out for a sheet ----
for f in('index.html','client/app.html'):
    s=(ROOT/f).read_text(encoding='utf-8');fn=lambda n:next(l for l in s.split('\n') if l.startswith('function '+n+'('))
    pops=[l[:24] for l in s.split('\n') if re.search(r'\bSH\.(pop|shift|splice)\(|\bSH\.length=[^=]',l)]
    raw=re.findall(r"querySelector(?:All)?\('\.(?:bd|sh)'\)[^;]{0,60}\.remove\(\)|body\.(?:innerHTML|textContent)=|body\.replaceChildren",s)
    chk('S1 %s: sheets are taken off the stack only in shClose, shDrop and the pagehide of the demonstration, all through shOff'%f,sorted(pops)==['function shClose(){const','function shDrop(){while(','window.addEventListener('] and "SH.splice(i,1);shOff(b);d3Free();b.remove()" in s and all('shOff(b)' in fn(n) for n in('shClose','shDrop')) and raw==[],[pops,raw])
    chk('S2 %s: changing page and assigning a program use shDrop'%f,'shDrop()' in fn('go') and any('shDrop();R();toast(name' in l for l in s.split('\n')))
class Touch:
    def __init__(s,b):s.b=b
    def new_context(s,**k):k['device_scale_factor']=2 if SHOTS else 1;return s.b.new_context(has_touch=True,is_mobile=True,**k)
SETUP="""()=>{const c=OWN();c.sessions=c.sessions.filter(s=>s.date!=td());delete c.prg;const X=(n,v,done)=>({n,...(v?{v}:{}),s:'3',r:'5',w:'135',rpe:'',note:'',sl:[0,1,2].map(i=>({r:'5',w:'135',d:!!done&&i==0}))});
 c.sessions.push({id:'t1',date:td(),name:'3D day',ex:[X('Bench Press'),X('Squat'),X('Deadlift','',1),X('Deadlift','paused'),X('SSB Squat'),X('Leg Press'),X('Barbell Curl')]});
 const P=(n,v)=>({id:uid(),n,...(v?{v}:{}),s:'3',r:'5',w:'100',rest:'',tp:'',note:'',wu:''}),L=()=>[P('Bench Press'),P('Squat'),P('Leg Press'),P('Barbell Curl'),P('SSB Squat'),P('Deadlift','paused'),P('Deadlift'),P('Lat Pulldown')];
 db.tpl=[{id:'tp1',name:'Program A',ex:[],days:[{id:'d1',name:'Day 1',ex:L()},{id:'d2',name:'Day 2',ex:[P('Squat')]}]},{name:'Template A',ex:L()}];sv();AXP.delete('t1');view={t:'client',id:c.id,tab:NT(c)?'train':'workout'};R()}"""
STORE="()=>JSON.stringify([db,pref,Object.entries(localStorage).filter(([k])=>!/^(tl_|tlc_)(snap|bh|tab)/.test(k)).sort()])"
ON="()=>D3&&(D3.st=='on'||D3.st=='err')"
WHO="r=>[...document.querySelectorAll(r+' .d3i')].map(b=>b.dataset.n+'|'+b.dataset.v)"
def app(b,base,kind):
    T=lambda s:('K ' if kind=='coach' else 'C ')+s
    ctx,pg,errs=open_app(Touch(b),base,kind);cdp=ctx.new_cdp_session(pg);reqs=[];pg.on('request',lambda r:reqs.append(r.url) if 'demo3d' in r.url else None)
    ev=pg.evaluate;wait=pg.wait_for_timeout;shot=lambda n:SHOTS and pg.screenshot(path=f'{SHOTS}/{kind}-{n}.png')
    ev(SEED);ev(SETUP);wait(300);store=ev(STORE)
    # what is approved today is marked everywhere, and nothing else
    al={(r['name'],r['variation']) for r in OKS};a=set(map(tuple,ev("()=>[...document.querySelectorAll('#app .d3i')].map(b=>[b.dataset.n,b.dataset.v])")));w=[x for x in[('Bench Press',''),('Squat',''),('Deadlift',''),('Deadlift','paused'),('SSB Squat',''),('Leg Press',''),('Barbell Curl','')] if x in al]
    chk(T('A0 released: the workout marks exactly the approved movements of today (the SSB Squat too, since the owner watched it on 2027-01-01)'),a==set(w) and len(w)==7,[a,w]);ev(D3ONE);ev("()=>R()");wait(200)
    top=lambda s:pg.locator('.bd').last.locator(s)
    def tap(l):l.scroll_into_view_if_needed();l.tap()
    def shut():ev("()=>{while(SH.length)shClose()}");wait(330)
    def shown():pg.wait_for_function(ON,timeout=60000);return ev("()=>[D3.st,D3.n,D3.v,D3.a.m,document.querySelectorAll('.d3').length]")
    DL=['on','Deadlift','','barbell-deadlift-tl1',1];pages=[]
    # A: what is offered in the released app
    # a marked thumbnail has exactly the place and size of the others
    POS="r=>{const f=e=>{const h=e.closest('.xr,.pgxh,.lgc'),a=e.getBoundingClientRect(),b=h.getBoundingClientRect(),t=h.querySelector('b').getBoundingClientRect();return[a.left-b.left,t.left-a.right,a.width,a.height,h.matches('.lgc')?0:a.top+a.height/2-b.top-b.height/2].map(x=>Math.round(x))},T=[...document.querySelectorAll(r+' :is(.xth,.th)')].filter(e=>e.offsetParent&&e.closest('.xr,.pgxh,.lgc')&&!e.closest('.addx,.pkadd')&&!e.parentNode.closest('.xth')&&e.closest('.xr,.pgxh,.lgc').querySelector('b')),m=T.filter(e=>e.closest('.d3t')).map(f),o=T.filter(e=>!e.closest('.d3t')).map(f);return[m.length>0,o.length>0,m.concat(o)]}";pos=[]
    live=ev(WHO,'#app');pos.append(ev(POS,'#app'));pages.append(['workout',live]);shot('1-workout')
    ev("()=>sessS('t1')");wait(300);pages.append(['workout sheet',ev(WHO,'.bd')]);shut()
    ev("()=>pickS('t1')");wait(300);pg.locator('#pq').fill('deadlift');wait(400);pages.append(['picker',ev(WHO,'.bd')]);pos.append(ev(POS,'.bd'));shot('2-picker');shut()
    ev("()=>pickS('t1','r',0)");wait(300);pg.locator('#pq').fill('deadlift');wait(400);pages.append(['replace',ev(WHO,'.bd')]);shut()
    for k,i,nm in(('p',0,'program'),('t',1,'template')):ev("([k,i])=>pgOpen(k,i)",[k,i]);wait(300);pages.append([nm,ev(WHO,'.bd')]);pos.append(ev(POS,'.bd'));nt=[pg.locator('.pgxh').count(),pg.locator('.pgxh .xth').count()];shot('3-'+nm);shut()
    ev("()=>{go('lib');LQ='deadlift';LP=0;R()}");wait(300);pages.append(['library',ev(WHO,'#app')]);pos.append(ev(POS,'#app'));shot('4-library')
    ev("()=>{pref.lv='grid';R()}");wait(200);pages.append(['library grid',ev(WHO,'#app')]);pos.append(ev(POS,'#app'));shot('5-grid');ev("()=>{delete pref.lv;R()}")
    chk(T('A1 with only the Deadlift approved only that is marked, in the workout, its sheet, the picker, Replace, programs, templates and the Library (list and grid)'),all(x[1]==['Deadlift|'] for x in pages),pages)
    chk(T('A1b a marked thumbnail has the same place, size and distance to the name as the others on every screen'),len(pos)==6 and all(x[0] and x[1] and all(max(c)-min(c)<=(1 if i==4 else 0) for i,c in enumerate(zip(*x[2]))) for x in pos),pos)
    chk(T('A2 no 3D file was asked for by any of these screens; the marked thumbnail is the same static picture'),not reqs and ev("()=>{const i=document.querySelector('#app .d3t img');return!!i&&/media\\/thumbs\\/deadlift\\.webp/.test(i.src)&&!document.querySelector('#app .d3t canvas')}"),reqs)
    chk(T('A3 every exercise in the Program Builder has a thumbnail'),nt==[8,8],nt)
    q=ev("()=>['Squat','SSB Squat','Bench Press','Barbell Curl'].map(n=>d3Th('<i></i>',n,'')).concat(d3Th('<i></i>','Deadlift','paused'),d3Th('<i></i>','Deadlift','deficit'))");chk(T('A4 movements that are not approved, and other variations, keep their thumbnail unchanged'),q==['<i></i>']*6,q)
    r=ev("()=>{const o=[],t=(k,v)=>{const b=pref[k];pref[k]={...(b||{}),...v};o.push(d3Th('x','Deadlift',''));if(b===undefined)delete pref[k];else pref[k]=b};t('gmap',{Deadlift:'x'});t('exmap',{Deadlift:5});t('alias',{Deadlift:'Pull'});return o}");chk(T('A5 an own picture, match or rename takes the 3D mark away'),r==['x']*3,r)
    ev("()=>{LM=true;LSel.clear();R()}");wait(150);n=pg.locator('#ll .d3i').count();pg.locator('#ll .lr .th').first.tap();wait(150);chk(T('A6 while selecting several Library exercises a tap on the picture selects'),n==0 and ev("()=>LSel.size")==1 and ev("()=>!D3"));ev("()=>{LM=false;LSel.clear();R()}")
    z=ev("()=>{const i=document.querySelector('#ll .d3i'),r=i.getBoundingClientRect(),m=i.firstChild.getBoundingClientRect();return[r.width>=44,r.height>=44,m.width,m.height,i.getAttribute('aria-label'),i.firstChild.getAttribute('aria-hidden')]}");chk(T('A7 the picture is a button of at least 44 px with a name; the mark is 20 px'),z==[True,True,20,20,'Deadlift: view in 3D','true'],z)
    # B: Library
    tap(pg.locator('#ll .d3i').first);s=shown();y=ev("()=>[SH.length,LQ,document.querySelector('.d3pg')]");shot('6-player')
    chk(T('B1 Library: the thumbnail opens the player directly, not the exercise page'),s==DL and y==[1,'deadlift',None],[s,y]);n=len(reqs);chk(T('B2 the 3D files load after the tap'),n>5 and all(u.startswith(base) for u in reqs),n)
    chk(T('B3 approval safeguards: correct form only, no tabs, no review note'),pg.locator('.d3f').count()==0 and pg.locator('.d3r').count()==0)
    ev("()=>{window._gl=D3.demo.inner.renderer.getContext()}");top('.hd2 .x').tap();wait(350);chk(T('B4 closing gives the graphics memory back'),ev("()=>_gl.isContextLost()&&!D3&&!SH.length"))
    pg.locator('#ll .lr b').first.tap();wait(300);chk(T('B5 the rest of the row still opens the exercise page, with its figure in place'),ev("()=>SH.length==1&&!!D3&&D3.box===SH[0]")and pg.locator('.bd .d3pg .d3').count()==1);shut()
    # C: the page of a running workout
    ev(SETUP);wait(300);pg.locator('.axw').nth(2).scroll_into_view_if_needed()
    inp=pg.locator('.axw').nth(2).locator('input[data-f="w"]').nth(1);inp.fill('225');ev("()=>{window._n=document.querySelectorAll('.axw')[2];window._i=document.querySelectorAll('.axw')[2].querySelectorAll('input[data-f=w]')[1]}")
    # a value the app has not taken over yet must survive as well
    ev("()=>{const i=document.querySelectorAll('.axw')[5].querySelector('input[data-f=r]');i.value='77';window._raw=i;document.activeElement.blur();scrollBy(0,37)}");wait(400)
    P="()=>[scrollY,_n.isConnected,_i.isConnected&&_i.value,_raw.isConnected&&_raw.value,document.querySelectorAll('.axk[aria-pressed=true]').length,JSON.stringify(S_('t1'))]"
    a=ev(P);pg.locator('.axw').nth(2).locator('.d3i').tap();s=shown();o=ev("()=>SH.length");top('.hd2 .x').tap();wait(350);c=ev(P)
    chk(T('C1 workout page: opens the same player on top, not the exercise logger'),s==DL and o==1,[s,o])
    chk(T('C2 closing leaves scroll position, typed values, finished sets and the page itself untouched'),a==c and a[0]>0 and a[2]=='225' and a[3]=='77' and a[4]==1,[a[:5],c[:5]])
    chk(T('C3 the focus goes back to the thumbnail'),ev("()=>document.activeElement&&document.activeElement.className")=='d3i')
    pg.locator('.axw').nth(2).locator('.d3i').tap();shown();pg.go_back();wait(350);chk(T('C4 the same with the phone Back'),ev(P)==a and ev("()=>!D3&&!SH.length"),ev(P)[:5])
    pg.locator('.axw').nth(2).locator('.d3i').tap();shown();pg.locator('.bd').last.tap(position={'x':200,'y':8});wait(350);chk(T('C5 the same with a tap beside the sheet'),ev(P)==a and ev("()=>!D3"),ev(P)[:5])
    # long press
    bx=pg.locator('.axw').nth(2).locator('.d3i').bounding_box();x0,y0=bx['x']+20,bx['y']+30
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y0}]});wait(620);cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});wait(450)
    chk(T('C6 holding the thumbnail still opens the exercise menu, not the player'),ev("()=>!!g('cxo')&&!D3"));ev("()=>ctxX()");wait(100)
    pg.locator('.axw').nth(2).locator('.d3i').tap();shown();chk(T('C7 after that a tap opens the player again'),ev("()=>!!D3"));shut()
    pg.locator('.axw').nth(1).locator('.xth').tap();wait(300);chk(T('C8 a thumbnail without 3D still opens the logger'),ev("()=>!!XS&&XS.j==1&&!D3&&SH.length==1"));shut()
    # D: logger with How-To
    ev("()=>{HOW.clear();exS('t1',2)}");wait(300);top('.howb').tap();wait(300);ev("()=>{const i=document.querySelectorAll('.bd .fs input')[3];i.value='230';i.dispatchEvent(new Event('input',{bubbles:true}));document.activeElement.blur();const s=SH.at(-1).querySelector('.sb');s.scrollTop=120;window._s=s;window._f=i}");wait(100)
    P="()=>[_s.scrollTop,_f.isConnected&&_f.value,XS&&XS.j,HOW.has('Deadlift'),JSON.stringify(S_('t1'))]"
    a=ev(P);ev("()=>document.querySelector('.bd .howp .d3i').click()");s=shown();top('.hd2 .x').tap();wait(350);c=ev(P);chk(T('D1 exercise logger: exercise, How-To, scroll position and values stay'),s==DL and a==c and a[0]>0 and a[1]=='230' and a[2]==2 and a[3],[a[:4],c[:4]]);shut()
    # E: picker
    ev("()=>pickS('t1')");wait(300);ev("()=>{PSEL=['Leg Press'];PF='legs';pkFc()}");pg.locator('#pq').fill('dead');wait(400);ev("()=>{window._r=document.querySelector('.bd .d3i').closest('.xr');document.activeElement.blur();SH.at(-1).querySelector('.sb').scrollTop=30}")
    P="()=>[PQ,g('pq').value,PSEL.join(),PF,_r.isConnected,SH.at(-1).querySelector('.sb').scrollTop,g('pkft').textContent]"
    a=ev(P);pg.locator('.bd .d3i').first.tap();s=shown();top('.hd2 .x').tap();wait(350);c=ev(P);chk(T('E1 picker: search text, filter, selection and scroll position stay, nothing gets selected'),s==DL and a==c and a[2]=='Leg Press' and a[1]=='dead',[s,a,c])
    pg.locator('.bd .pkr:has(.d3i) .pki').first.tap();wait(150);chk(T('E2 the rest of the row still selects'),ev("()=>PSEL.join()")=='Leg Press,Deadlift');shut();ev("()=>{PSEL=[]}")
    ev("()=>pickS('t1','r',0)");wait(300);pg.locator('#pq').fill('deadlift');wait(400);pg.locator('.bd .d3i').first.tap();s=shown();top('.hd2 .x').tap();wait(350);chk(T('E3 Replace: looking at the demonstration replaces nothing'),s==DL and ev("()=>S_('t1').ex[0].n=='Bench Press'&&SH.length==1&&PRJ===0"));shut()
    # F: Program Builder
    for k,i in(('p',0),('t',1)):
        ev("([k,i])=>{pgOpen(k,i);PE_.x=2;shR()}",[k,i]);wait(300);ev("()=>{const i=SH.at(-1).querySelectorAll('.pgf input')[1];i.value='8-10';i.dispatchEvent(new Event('input',{bubbles:true}));window._f=i}");top('.d3i').scroll_into_view_if_needed();wait(100)
        P="()=>[SH.at(-1).querySelector('.sb').scrollTop,_f.isConnected&&_f.value,PE_.x,PE_.d,pgDay().ex.map(e=>e.n+e.r).join()]"
        a=ev(P);top('.d3i').tap();s=shown();top('.hd2 .x').tap();wait(350);c=ev(P);chk(T('F1 Program Builder (%s): open exercise, values, day and scroll position stay'%k),s==DL and a==c and a[1]=='8-10' and a[2]==2 and a[0]>0,[s,a,c]);
        if k=='p':top('.pgxh b').nth(1).tap();wait(150);chk(T('F2 the rest of the row still opens the exercise settings'),ev("()=>PE_.x")==1)
        shut()
    ev("()=>{const c=OWN();pgPut(c.id,'P',db.tpl[0].days,'tp1',{weeks:4,phases:[]},1);pgOpen('c',0,c.id)}");wait(300);chk(T('F3 a program in use has the same thumbnails'),ev(WHO,'.bd')==['Deadlift|'] and pg.locator('.pgxh .xth').count()==8);shut();ev("()=>{delete OWN().prg}")
    # G: a change that arrives while the demonstration is open
    ev(SETUP);wait(200);ev("()=>exS('t1',2)");wait(200);ev("()=>d3Open('Deadlift','')");shown();ev("()=>{S_('t1').ex[2].sl[1].w='315';S_('t1').ex[1].n='Leg Press';R();shR()}");k0=ev("()=>D3&&D3.st");top('.hd2 .x').tap();wait(350)
    r=ev("()=>[SH.length,[...SH[0].querySelectorAll('.fs input')].map(i=>i.value).includes('315'),document.querySelectorAll('#app .axw .xn')[1].textContent]");chk(T('G1 a sync that arrives meanwhile does not stop the figure and shows after closing'),k0=='on' and r[0]==1 and r[1] and 'Leg Press' in r[2],[k0,r]);shut()
    # H: every way out gives the renderer back
    HOLD="()=>{window._m=D3.demo;window._gl=_m.inner.renderer.getContext()}"
    GONE="async()=>{await new Promise(r=>setTimeout(r,350));const f=_m.inner.renderer.info.render.frame;await new Promise(r=>setTimeout(r,250));return[_gl.isContextLost(),_m.inner.renderer.info.memory.geometries,_m.inner.renderer.info.memory.textures,_m.inner.renderer.info.render.frame===f,D3===null,SH.length,document.querySelectorAll('.bd').length,document.body.classList.contains('shw'),document.body.classList.contains('lk')]}"
    OK=[True,0,0,True,True,0,0,False,False]
    ways={'assigning a program (pgPut)':"()=>pgPut(OWN().id,'P',db.tpl[0].days,'tp1',null,1)",'assigning through the question':"()=>{pgPut(OWN().id,'Q',db.tpl[0].days,'tp1',null);[...document.querySelectorAll('.dlgb button')].at(-1).click()}",'another page (go)':"()=>go('prg')",'closing all sheets':"()=>{while(SH.length)shClose()}",'Escape':"()=>{while(SH.length)goBack()}",'leaving the app':"()=>{dispatchEvent(new Event('pagehide'));if(D3||SH.length!=1)throw Error('left open');shClose()}"}
    for w,f in ways.items():
        ev("()=>{go('lib');libS('Deadlift');d3Open('Deadlift','')}");shown();ev(HOLD);ev(f);r=ev(GONE);chk(T('H1 '+w+': figure, graphics memory and drawing are gone, the page is usable'),r==OK,r)
    ev("()=>{delete OWN().prg;OWN().pgh=[]}")
    # leaving the page with sheets above, below and on both sides of the figure; the figure running or still loading; coming back afterwards
    ev("()=>{window._mm=window.matchMedia}");L=[]
    for below in(0,1,2):
        for above in(0,1,2):
            ev("([a,b])=>{go('lib');for(let i=0;i<b;i++)sheet('Below '+i,()=>'<p>below</p>');d3Open('Deadlift','')}",[above,below]);shown();ev(HOLD)
            ev("a=>{for(let i=0;i<a;i++){sheet('Above '+i,()=>'<p>above</p>');SH.at(-1).free=()=>{window._up=(window._up||0)+1}}window._up=0;dispatchEvent(new Event('pagehide'))}",above);r=ev(GONE)
            if r[:5]!=[True,0,0,True,True] or r[5:]!=[above+below,above+below,above+below>0,above+below>0] or ev("()=>_up") or ev("()=>SH.map(b=>b.querySelector('.hd2 b').textContent)")!=[*['Below %d'%i for i in range(below)],*['Above %d'%i for i in range(above)]]:L.append([below,above,r])
            ev("()=>dispatchEvent(new Event('pageshow'))");d=ev("()=>{d3Open('Deadlift','');return SH.length}");s=shown();ev("()=>{while(SH.length)shClose()}");wait(330)
            if s!=DL or d!=above+below+1 or ev("()=>[SH.length,!!D3,document.querySelectorAll('.bd').length]")!=[0,False,0]:L.append(['return',below,above,s,d])
    chk(T('H1b leaving the page with 0 to 2 sheets above and below: only the figure goes, its memory is free, the other sheets stay in order, and it opens again after the return'),not L,L)
    r=ev("""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));go('lib');d3Open('Deadlift','');const d=D3;sheet('Above',()=>'<p>x</p>');dispatchEvent(new Event('pagehide'));await W(2500);const o=[D3===null,d.demo===null,d.st!='on',SH.length];dispatchEvent(new Event('pagehide'));o.push(SH.length);shClose();return o}""");chk(T('H1c leaving while it still loads under another sheet: it never starts; a second pagehide changes nothing'),r==[True,True,True,1,1],r);wait(330)
    r=ev("async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));go('lib');d3Open('Deadlift','');for(let j=0;j<600&&D3.st=='load';j++)await W(20);sheet('Above',()=>'');shDrop();const o=[D3===null,SH.length];libS('Squat');d3Open('Deadlift','');for(let j=0;j<600&&D3.st=='load';j++)await W(20);sheet('Above',()=>'');const u=D3;shClose();o.push(D3===u,SH.length);shClose();o.push(D3===null,SH.length);shClose();return o}");chk(T('H1d a sheet above the figure: closing it keeps the figure, closing all frees it'),r==[True,0,True,2,True,1],r);wait(330)
    r=ev("""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));go('lib');d3Open('Deadlift','');const d=D3;pgPut(OWN().id,'P',[{id:'d',name:'Day 1',ex:[]}],'',null,1);await W(2500);const out=[D3===null,d.demo===null,d.st];delete OWN().prg;OWN().pgh=[];return out}""");chk(T('H2 assigning a program while the figure still loads: it never starts'),r[:2]==[True,True] and r[2]!='on',r)
    ev("()=>{go('lib');LQ='deadlift';R()}");wait(200);r=ev("()=>{const b=document.querySelector('#ll .d3i');b.click();b.click();return[SH.length,document.querySelectorAll('.d3').length]}");shown();chk(T('H3 a double tap opens one player'),r==[1,1],r);shut()
    r=ev("""()=>{const n=[];const a={free:()=>n.push('a')},x=document.createElement('div');sheet('A',()=>'');SH.at(-1).free=()=>n.push('A');sheet('B',()=>'');SH.at(-1).free=()=>{n.push('B');throw new Error('x')};shDrop();n.push(SH.length);sheet('C',()=>'');SH.at(-1).free=()=>n.push('C');shClose();shClose();n.push(SH.length);return n}""");chk(T('H4 cleanup runs once for each sheet, also when one fails'),r==['B','A',0,'C',0],r);wait(330)
    r=ev("async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o=[];for(let i=0;i<12;i++){go('lib');d3Open('Deadlift','');for(let j=0;j<600&&D3.st=='load';j++)await W(20);/* counted once the first picture is drawn */for(let j=0;j<200&&!D3.demo.state.memory.geometries;j++)await W(10);o.push([D3.st,D3.demo.state.memory.geometries]);i%2?go('prg'):pgPut(OWN().id,'P',[{id:'d',name:'Day 1',ex:[]}],'',null,1);await W(20)}delete OWN().prg;OWN().pgh=[];return o}");chk(T('H5 12 openings closed by pgPut and go: all work, same memory'),len({tuple(x) for x in r})==1 and r[0][0]=='on',r)
    # I: picture that does not load
    ctx.route('**/media/thumbs/**',lambda r:r.abort());ev(SETUP);wait(900);r=ev(WHO,'#app');pg.locator('#app .d3i').first.tap();s=shown();chk(T('I1 when the picture fails the fallback picture keeps the 3D button'),r==['Deadlift|'] and s==DL,[r,s]);shut();ctx.unroute('**/media/thumbs/**')
    # J: review copy, all candidates
    ev("t=>{window.TL_D3_REVIEW=JSON.parse(t)}",REV);ev(SETUP);wait(300);a=ev(WHO,'#app');shot('7-review-workout');ev("()=>pgOpen('p',0)");wait(300);c=ev(WHO,'.bd');shot('8-review-program');top('.d3i').first.tap();shown();t=pg.locator('.d3f button').all_inner_texts();shot('9-review-player')
    chk(T('J1 review copy: every candidate with exactly this name and variation is marked, nothing similar'),a==['Bench Press|','Squat|','Deadlift|','Deadlift|paused','SSB Squat|','Leg Press|','Barbell Curl|'] and c==['Bench Press|','Squat|','Leg Press|','Barbell Curl|','SSB Squat|','Deadlift|paused','Deadlift|','Lat Pulldown|'],[a,c])
    chk(T('J2 the Correct Form and Incorrect Form tabs are the same from a thumbnail, and it is marked as not checked yet'),[re.sub('[^A-Za-z ]','',x).strip() for x in t]==['Correct Form','Incorrect Form'] and pg.locator('.d3r').count()==1,t);top('.d3f button').nth(1).tap();wait(400);chk(T('J3 Incorrect Form works'),ev("()=>D3.demo.state.wrong&&!!D3.mi"));shut()
    pg.set_viewport_size({'width':320,'height':568});w=[]
    for f in("()=>pgOpen('p',0)","()=>{pickS('t1');g('pq').value='squat';pkf()}","()=>{}"):ev(f);wait(400);w.append(ev("()=>{const s=SH.at(-1)?SH.at(-1).querySelector('.sb'):document.body;return[s.scrollWidth-s.clientWidth,[...s.querySelectorAll('.d3i')].filter(b=>{const r=b.getBoundingClientRect();return r.width<44||r.height<44||r.right>320}).length]}"));shut()
    chk(T('J4 320 px wide: nothing is cut off, targets stay at least 44 px'),w==[[0,0]]*3,w);pg.set_viewport_size({'width':390,'height':844})
    ev("()=>{delete window.TL_D3_REVIEW}")
    # stored data: put the test workout back and look only through every demonstration again
    ev(SETUP);wait(300);s0=ev("()=>JSON.stringify([db,pref])");
    for f in("()=>{}","()=>pgOpen('p',0)","()=>{go('lib');LQ='deadlift';R()}"):ev(f);wait(250);pg.locator('.d3i:visible').last.tap();shown();shut()
    chk(T('Z1 looking at demonstrations stores and changes nothing'),ev("()=>JSON.stringify([db,pref])")==s0)
    chk(T('Z2 no page error'),errs==[],errs);ctx.close()
srv,base=serve()
with sync_playwright() as p:
    b=p.chromium.launch(args=GL);only=__import__('os').environ.get('TL_APP')
    if only in(None,'coach'):app(b,base,'coach')
    if only in(None,'client'):app(b,base,'coached')
    b.close()
sys.exit(chk.done())
