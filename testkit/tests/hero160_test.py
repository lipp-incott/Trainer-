"""1.6.0: the 3D figure is THE demonstration of the exercise page, in place, in the coach and the client app (real motion files, real WebGL).
Checks: poster first, loads by itself and only then; one figure at a time; stops when covered, scrolled away or in the background; variations in place;
failure = poster and "Try again", never an older demonstration; exercises without a motion say so; an open workout keeps what was typed;
the exact list of the catalog entries without a demonstration (docs/1.6.0-3d-player/NO_DEMONSTRATION.json)."""
import sys,os,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.argv=sys.argv[:1]
from p20_common import *
sys.path.insert(0,str(ROOT/'tools/demo3d'))
chk=Checks();GL=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']
NO=json.loads((ROOT/'docs/1.6.0-3d-player/NO_DEMONSTRATION.json').read_text(encoding='utf-8'));import coverage as COV
ON="n=>D3&&D3.n===n&&(D3.st=='on'||D3.st=='err')"
OLD="()=>document.querySelectorAll('video,iframe,.mxgo,.fxsp,.fxths,.d3b').length"
def app(b,base,kind):
    P='K ' if kind=='coach' else 'C ';T=lambda s:P+s
    ctx,pg,errs=open_app(b,base,kind);ev=pg.evaluate;wait=pg.wait_for_timeout;reqs=[];pg.on('request',lambda r:reqs.append(r.url) if 'demo3d' in r.url else None)
    L=ev(COV.JS);pg.evaluate(SEED);on=lambda n:pg.wait_for_function(ON,arg=n,timeout=60000);shut=lambda:(ev("()=>{while(SH.length)shClose()}"),wait(330))
    st=lambda:ev("()=>[D3.st,D3.demo.state.playing,D3.v,D3.a.m,D3.box===SH.at(-1),document.querySelectorAll('.d3').length]")
    ev("()=>{go('lib')}");wait(500);ev("()=>exHowP('Lat Pulldown','')");a=len(reqs);r=ev("()=>{libS('Lat Pulldown');const d=document.querySelector('.d3pg .d3');return[!!d,!!d.querySelector('.d3p img'),d.querySelector('.d3s').textContent]}")
    chk(T('1 the page opens with the picture as poster; nothing 3D was loaded for the list'),a==0 and r==[True,True,''],[a,r])
    on('Lat Pulldown');wait(200);r=st();y=ev("()=>{const h=document.querySelector('.fxt').getBoundingClientRect(),v=document.querySelector('.d3v').getBoundingClientRect(),i=document.querySelector('.fxseg').getBoundingClientRect();return h.bottom<=v.top&&v.bottom<innerHeight&&v.bottom<i.top}")
    chk(T('2 the figure starts by itself in its place: below the name, above the instructions, fully visible'),r==['on',True,'','lat-pulldown',True,1] and y,[r,y])
    n=len(reqs);ev("()=>document.querySelector('.d3v3[data-v=wide]').click()");pg.wait_for_function("()=>D3&&D3.v=='wide'&&D3.st=='on'",timeout=60000);wait(100);r=st();c=ev("()=>[...document.querySelectorAll('.d3v3')].filter(x=>x.getAttribute('aria-pressed')=='true').map(x=>x.dataset.v)")
    chk(T('3 a variation is shown in the same place, its own movement, marked as chosen'),r[2:]==['wide','wide-grip-lat-pulldown',True,1] and c==['wide'] and ev("()=>SH.length")==1,[r,c])
    ev("()=>document.querySelector('.d3v3[data-v=wide]').click()");pg.wait_for_function("()=>D3&&D3.v==''&&D3.st=='on'",timeout=60000);chk(T('4 a second tap goes back to the exercise itself'),st()[3]=='lat-pulldown' and ev("()=>!document.querySelector('.d3v3[aria-pressed=true]')"))
    ev("()=>{window._c=D3.el.querySelector('canvas');window._d=D3;sheet('Above',()=>'x')}");wait(150);p1=ev("()=>D3.demo.state.playing");ev("()=>shClose()");wait(400);r=ev("()=>[D3===_d,_c.isConnected,D3.demo.state.playing]")
    chk(T('5 covered by another sheet it pauses; after that the same figure goes on'),not p1 and r==[True,True,True],[p1,r])
    ev("()=>{SH.at(-1).querySelector('.sb').scrollTop=9999}");wait(350);a=ev("()=>D3.demo.state.playing");ev("()=>{SH.at(-1).querySelector('.sb').scrollTop=0}");wait(350);chk(T('6 scrolled out of sight it pauses, back in sight it goes on; the instructions scroll freely'),not a and ev("()=>D3.demo.state.playing"))
    ev("()=>{d3Play();SH.at(-1).querySelector('.sb').scrollTop=9999}");wait(300);ev("()=>{SH.at(-1).querySelector('.sb').scrollTop=0}");wait(300);chk(T('7 paused by the person it stays paused'),not ev("()=>D3.demo.state.playing"))
    ev("()=>{window._gl=D3.demo.inner.renderer.getContext();d3Open('Squat','')}");on('Squat');r=ev("()=>[_gl.isContextLost(),document.querySelectorAll('.d3[data-st=on]').length]");ev("()=>shClose()");on('Lat Pulldown');wait(300);chk(T('8 another demonstration on top takes the place of the one below, which comes back after it'),r==[True,1] and st()[3:]==['lat-pulldown',True,1],[r,st()])
    ev("()=>{window._gl=D3.demo.inner.renderer.getContext();shClose()}");wait(400);chk(T('9 leaving the page frees everything'),ev("()=>D3===null&&_gl.isContextLost()&&!document.querySelector('.d3')"))
    n=len(reqs);ev("()=>{libS('Pendlay Row');shClose()}");wait(600);chk(T('10 closed at once: nothing is downloaded'),len(reqs)==n and ev("()=>D3===null"),reqs[n:])
    ev("async()=>{for(let i=0;i<15;i++){libS(['Squat','Deadlift','Bench Press'][i%3]);await new Promise(r=>setTimeout(r,i%5*90));shClose()}libS('Cossack Squat')}");on('Cossack Squat');wait(300);chk(T('11 quick opening and closing leaves only the last one'),st()[0]=='on' and st()[4:]==[True,1],st());shut()
    # failures: poster and retry, no older demonstration
    ctx.route('**/clips/**',lambda r:r.abort());ev("()=>libS('Zercher Squat')");on('Zercher Squat');wait(100);r=ev("()=>[D3.st,getComputedStyle(D3.el.querySelector('.d3p')).display!='none',!!D3.el.querySelector('.d3p img'),D3.el.querySelector('.d3s').innerText.replace(/\\s+/g,' ')]")+[ev(OLD)]
    chk(T('12 it cannot be loaded: the picture stays with "Try again", nothing older takes its place'),r==['err',True,True,'The 3D demonstration could not be loaded. Try again',0],r)
    pg.locator('.d3s button').click();pg.wait_for_function("()=>D3.st=='err'",timeout=60000);ctx.unroute('**/clips/**');pg.locator('.d3s button').click();pg.wait_for_function("()=>D3.st=='on'",timeout=60000);chk(T('13 "Try again" can fail again and then works'),st()[:2]==['on',True]);shut()
    # no motion: said plainly
    for n in('Stomach Vacuum','Adductor/Groin'):
        q=len(reqs);ev("n=>libS(n)",n);wait(700);r=ev("()=>{const s=document.querySelector('.sh .d3no');return[!!s,s&&s.querySelector('.d3s').innerText,!!s&&!!s.querySelector('img'),document.querySelectorAll('.fxi p').length>0,document.querySelectorAll('.d3pg,.d3s button').length]}")+[ev(OLD),len(reqs)-q]
        chk(T('14 %s has no demonstration: its picture, a plain sentence and its instructions, nothing else'%n),r==[True,'There is no 3D demonstration for this exercise.',True,True,0,0,0],r);shut()
    r=ev("()=>{const a=document.createElement('div');a.innerHTML=exHowP('Stomach Vacuum','');return[a.querySelectorAll('.d3i').length,a.querySelectorAll('img').length,a.innerText.includes('There is no 3D demonstration'),a.querySelectorAll('li').length>2]}");chk(T('15 How-To says the same'),r==[0,1,True,True],r)
    # a workout in progress
    r=ev("""()=>{const c=OWN(),d=ymd(new Date());c.sessions.push({id:'wk',date:d,name:'Now',fin:false,ex:[{n:'Squat',s:'2',r:'5',w:'100',note:'keep',sl:[{r:'5',w:'100',d:false},{r:'5',w:'100',d:false}]}]});sv();view={t:'client',id:c.id,tab:NT(c)?'train':'workout'};R();return!!C()}""")
    ev("()=>{HOW.clear();exS('wk',0)}");wait(400);ok=ev("()=>!!document.querySelector('.howb')")
    ev("()=>{document.querySelector('.howb').click()}");wait(200);ev("()=>{const i=document.querySelector('.bd .fs input');i.value='137.5';i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))}");b0=ev("()=>JSON.stringify(S_('wk'))")
    ev("()=>document.querySelector('.howp .d3i').click()");on('Squat');wait(200);ev("()=>shClose()");wait(400);r=ev("()=>[JSON.stringify(S_('wk')),document.querySelector('.bd .fs input').value,!!document.querySelector('.howp'),D3===null,document.querySelectorAll('.howp img').length]")
    chk(T('16 in a workout: How-To has the picture, a tap opens the figure, and the typed weight, reps and note stay'),ok and r==[b0,'137.5',True,True,1] and '137.5' in b0 and 'keep' in b0,[ok,r[1:],b0[:200]])
    ev("()=>libS('Squat')");on('Squat');ev("()=>shClose()");wait(400);chk(T('17 the same with the exercise page on top of the workout'),ev("()=>[JSON.stringify(S_('wk')),document.querySelector('.bd .fs input').value]")==[b0,'137.5']);shut()
    # coverage, against the list the owner is asked about
    miss=sorted({x['name']+('|'+x['variation'] if x['variation'] else '') for x in L if not x['m']});want=sorted(x['name'] for x in NO['exceptions'])
    chk(T('18 %d of %d selectable entries have an approved demonstration; the other %d are exactly the listed exceptions'%(sum(bool(x['m']) for x in L),len(L),len(miss))),miss==want and len(L)==NO['selectable'],[miss,len(L)])
    r=ev("L=>L.filter(n=>{const a=exHowP(n);return!(a.includes('<img')&&a.includes('<li>')&&a.includes('There is no 3D demonstration')&&!exRetired(n))})",want);chk(T('19 each exception keeps its picture and instructions, stays selectable and says that it has no demonstration'),r==[],r)
    chk(T('20 no page error'),errs==[],errs);ctx.close()
srv,base=serve()
with sync_playwright() as p:
    b=p.chromium.launch(args=GL);app(b,base,'coach');app(b,base,'client')
    c=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');pg=c.new_page();pg.goto(base+'index.html');pg.wait_for_timeout(900);pg.evaluate("()=>libS('Squat')");pg.wait_for_function(ON,arg='Squat',timeout=60000);chk('G1 with reduced motion the page shows the figure standing still',pg.evaluate("()=>!D3.demo.state.playing&&D3.el.querySelector('.d3pl').textContent=='Play'"));c.close();b.close()
sys.exit(chk.done())
