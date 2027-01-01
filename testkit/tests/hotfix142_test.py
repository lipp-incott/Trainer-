"""1.4.2 UI hotfix: one rest-timer switch, exercise search for Strength progression, keyboard and row selection in the exercise searches, denser menus.
Both apps, touch input in Chromium at iPhone size, invented data, no cloud. Not covered here: the real iOS keyboard (the focus that controls it is checked)."""
from p20_common import *
chk=Checks();srv,B=serve()
SEED="""(own)=>{const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)},X=(n,w,v)=>({n,s:'2',r:'5',w:String(w),rpe:'',note:'',...(v?{v}:{}),sl:[{r:'5',w:String(w),d:true},{r:'5',w:String(w),d:true}]});
 const c=own?OWN():(db.clients.push({id:'c1',name:'Ann Test',sessions:[],bw:[],ap:[]}),db.clients.find(x=>x.id=='c1'));
 c.sessions=[{id:'h1',date:D(20),fin:1,ex:[X('Romanian Deadlift',100),X('Bench Press',90),X('Arnold Press',20)]},{id:'h2',date:D(12),fin:1,ex:[X('Romanian Deadlift',110),X('Bench Press',95)]},{id:'h3',date:D(5),fin:1,ex:[X('Romanian Deadlift',120)]},
  {id:'now',date:td(),name:'Push day',ex:[{n:'Bench Press',s:'2',r:'5',w:'95',rpe:'',note:'',sl:[{r:'5',w:'95',d:false},{r:'5',w:'95',d:false}]},{n:'Arnold Press',s:'2',r:'8',w:'20',rpe:'',note:'',sl:[{r:'8',w:'20',d:false},{r:'8',w:'20',d:false}]}]}];
 if(!own)db.clients.push({id:'c2',name:'Bob Test',bw:[],ap:[],sessions:[{id:'z1',date:D(3),fin:1,ex:[X('Leg Press',200)]}]});
 pref.rest={'Bench Press':{w:120,u:45}};pref.rtOff={'Arnold Press':1};delete pref.rtNo;delete pref.rpeOff;prefSave();go('client',c.id);R();return c.id}"""
TXT="()=>SH.at(-1).innerText"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    for who in ['coach','client']:
        K=who+' ';ctx,pg,errs=open_app(b,B,who);ev=pg.evaluate;W=pg.wait_for_timeout;cid=ev(SEED,who!='coach');W(300)
        cd=ctx.new_cdp_session(pg);cd.send('Emulation.setTouchEmulationEnabled',{'enabled':True})
        T=lambda t,x=0,y=None:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if y is None else [{'x':x,'y':y}]})
        def drag(x0,y0,x1,y1,n=10):
            T('touchStart',x0,y0)
            for i in range(1,n+1):T('touchMove',x0+(x1-x0)*i/n,y0+(y1-y0)*i/n);W(16)
            T('touchEnd');W(450)
        def tap(x,y):T('touchStart',x,y);T('touchEnd');W(250)
        foc=lambda:ev("document.activeElement&&document.activeElement.matches('input[data-s]')")
        hist=lambda:ev("JSON.stringify(db.clients.map(c=>c.sessions.filter(s=>s.fin)))");h0=hist();NK='tlp' if who=='coach' else 'tlcp'
        saved=lambda:ev("k=>JSON.parse(localStorage.getItem(k))",NK)
        # ---- rest timer
        W(200);ev("axResume('%s')"%cid);W(300);chk(K+'T1 an exercise switched off before this version follows the global switch again',ev("!rtIsOff()&&restE({n:'Arnold Press'}).w==90"))
        ev("exS('now',0);tgd('now',0,0)");W(300);chk(K+'T2 timer on: a logged set starts the saved 2:00',ev('RT&&RT.dur')==120,ev('RT'))
        ev("moreX('now',0)");W(400);o=ev("(()=>{const f=i=>g(i).getBoundingClientRect(),a=f('rpetog'),b=f('rttog');return[a.bottom<=b.top,g('rttog').closest('.card').previousElementSibling===g('rpetog').closest('.card'),a.height,b.height,g('rttog').innerText]})()")
        chk(K+'T3 More: the timer switch sits directly below Effort question, both at least 44 px',o[0] and o[1] and o[2]>=44 and o[3]>=44 and o[4]=='Turn off timer',o)
        pg.click('#rttog');W(300);chk(K+'T4 off: the running timer stops at once, saved, rest times and RIR untouched',ev('RT')is None and saved().get('rtNo')==1 and saved()['rest']=={'Bench Press':{'w':120,'u':45}} and not saved().get('rpeOff') and 'Turn on timer' in ev(TXT),saved())
        ev('shClose()');W(300);ev("tgd('now',0,1)");W(200);chk(K+'T5 off: no timer after the next set, the effort question still comes',ev('RT')is None and ev('!!RP') and 'Timer off' in ev(TXT))
        ev("while(SH.length)shClose()");W(300);ev("axI('now',1);tgd('now',1,0)");W(200);chk(K+'T6 off for another exercise and on the workout page too; the timer strip is gone',ev('RT')is None and ev("document.querySelector('.axt').innerText")=='')
        pg.reload();W(2000);chk(K+'T7 still off after a restart',ev('rtIsOff()'))
        ev("([c])=>{go('client',c);axResume(c)}",[cid]);W(400);ev("exS('now',0);restBtn('now',0)");W(300);pg.click('#rtoff');W(300);chk(K+'T8 back on from the rest window, times as before',not ev('rtIsOff()') and not saved().get('rtNo') and saved()['rest']['Bench Press']=={'w':120,'u':45})
        pg.click('#rtoff');W(300);chk(K+'T9 No timer turns the global switch off',ev('rtIsOff()') and 'off for every exercise' in ev(TXT))
        ev("while(SH.length)shClose()");ev('openSet()');W(400);r=ev("(()=>{const x=[...document.querySelectorAll('.sr')].find(e=>/Rest timer/.test(e.innerText));return x&&x.querySelector('.seg .on').innerText})()");chk(K+'T10 Settings shows the same switch',r=='Off',r);ev("rtSetS(1)");W(200);chk(K+'T11 on again from Settings',not ev('rtIsOff()'));ev("while(SH.length)shClose()");W(300)
        if who=='coach':ev("rt(90,'Bench Press');go('client','c2')");W(200);n=ev('RQ.size');ev('rtSet(1)');chk(K+'T12 a timer still running for a client who is not on screen stops too',n==1 and ev('RQ.size')==0,n);ev('rtSet(0)')
        # ---- strength search
        ev("([c,t])=>{axPause();go('client',c);setTab('body');if(t)view.ps='str';ARG='all';R()}",[cid,who!='coach']);W(400)
        chk(K+'S1 no native list; the button names the exercise and its workouts',ev("!document.querySelector('select[aria-label=\"Choose exercise\"]')") and ev("g('strb').innerText").split()==['Romanian','Deadlift','3','workouts'],ev("g('strb').innerText"))
        ROW="[...document.querySelectorAll('.stpr')].map(e=>[e.querySelector('b').innerText,e.querySelector('.m').innerText])";USE=[['Romanian Deadlift','3 workouts'],['Bench Press','2 workouts'],['Arnold Press','1 workout']]
        ev("g('strb').scrollIntoView({block:'center'})");y0=ev('scrollY');pg.click('#strb');W(400);R0=ev(ROW);norm=lambda L:[[a.replace('Barbell ','').replace('Dumbbell ',''),n] for a,n in L]
        chk(K+'S2 only what this client logged, most used first, with counts',norm(R0)==USE,R0)
        pg.click('#sto button:nth-child(2)');W(100);chk(K+'S3 A to Z',[x[0] for x in ev(ROW)]==sorted(x[0] for x in R0),ev(ROW))
        for q in ['rdl','bench','xyzzy']:pg.fill('#stq',q);W(60);chk(K+'S4 instant search and other names: '+q,len(ev(ROW))==(0 if q=='xyzzy' else 1),ev(ROW))
        pg.fill('#stq','bench');pg.focus('#stq');q=ev("(()=>{const r=document.querySelector('.stpr').getBoundingClientRect();return[r.left+8,r.top+r.height/2,r.height]})()");tap(q[0],q[1]);W(500)
        chk(K+'S5 a tap at the row edge picks it, closes the sheet, updates the chart, page stays in place',ev('SH.length')==0 and 'Bench Press' in ev("g('strb').innerText") and '95' in ev("g('strb').closest('.card').querySelector('.ovg').innerText") and abs(ev('scrollY')-y0)<3 and q[2]>=44,[q,y0,ev('scrollY')])
        # ---- picker
        ev("axResume('%s')"%cid);W(300);ev("pickS('now')");W(500)
        chk(K+'P0 workout fields keep their size',ev("(()=>{const i=document.querySelector('.axs input'),c=getComputedStyle(i);return i.offsetHeight==44&&c.fontSize=='17px'})()"))
        ev('()=>{window.d3Find=()=>null}') # which rows have a 3D demonstration on the picture changes with the approvals; that button has its own suite (thumb3d160_test)
        pg.set_viewport_size({'width':390,'height':500});W(200);pg.fill('#pq','s');pg.focus('#pq');W(100);h1=ev("document.querySelector('.bd:last-of-type .sb').clientHeight");drag(200,420,200,250)
        pg.set_viewport_size({'width':390,'height':844});W(450);s=ev("(()=>{const x=g('pl').closest('.sb');return[x.scrollTop,x.clientHeight,g('pq').value]})()")
        chk(K+'P1 scrolling the results puts the keyboard away; text and position stay; the list grows',not foc() and s[0]>60 and s[2]=='s' and s[1]>h1+300,[foc(),s,h1])
        pg.focus('#pq');P="(i=>{const r=[...document.querySelectorAll('.pkr')].filter(e=>e.getBoundingClientRect().top>300)[i].getBoundingClientRect();return[r.left,r.top,r.width,r.height]})"
        sc=ev("g('pl').closest('.sb').scrollTop");r=ev(P+'(0)');tap(r[0]+3,r[1]+4);a=ev('PSEL.length');f1=foc();r=ev(P+'(1)');tap(r[0]+r[2]-8,r[1]+r[3]/2);r=ev(P+'(2)');tap(r[0]+r[2]*.5,r[1]+r[3]-3)
        chk(K+'P2 corner, check box and text side of a row all select; keyboard away; three selected; position kept',a==1 and not f1 and ev('PSEL.length')==3 and abs(ev("g('pl').closest('.sb').scrollTop")-sc)<2,[a,f1,ev('PSEL')])
        S0=ev('PSEL.slice()');q=ev("(()=>{const r=[...document.querySelectorAll('.pkr .stb')].filter(e=>e.getBoundingClientRect().top>300)[3].getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2,r.width,r.height]})()");f0=ev('FAV().length');tap(q[0],q[1])
        chk(K+'P3 the star only marks a favourite: selection and search text stay, 44 px',ev('FAV().length')==f0+1 and ev('PSEL.slice()')==S0 and ev("g('pq').value")=='s' and q[2]>=44 and q[3]>=44,[q,ev('PSEL')])
        pg.focus('#pq');pg.keyboard.type(' ');W(80);chk(K+'P4 typing keeps the keyboard',foc())
        z=ev("(()=>{const f=(s,p)=>getComputedStyle(document.querySelector(s))[p];return[f('.pkr .tx','width'),f('.pki b','fontSize'),f('.pki .m','fontSize'),f('.pkr','paddingTop'),f('#pq','fontSize'),f('.hd2','fontSize'),Math.min(...[...document.querySelectorAll('.pkr,.axpk button,.axpk select')].filter(e=>e.offsetHeight).map(e=>e.offsetHeight))]})()")
        chk(K+'P5 sizes: picture 64 with padding 4 [1.4.8, owner], name 15 to 13.5, detail 12 to 10.8, title 18 to 16; search field 16; every target 44 or more',z[:6]==['64px','13.5px','10.8px','4px','16px','16px'] and z[6]>=44,z)
        n=ev("S_('now').ex.length");pg.click('#pkft button.p');W(500);chk(K+'P6 the three are added together, in order',ev("S_('now').ex.length")==n+3)
        ev("repl('now',0)");W(400);pg.fill('#pq','squat');pg.focus('#pq');r=ev("(()=>{const r=document.querySelector('.pkr').getBoundingClientRect();return[r.right-60,r.top+r.height/2]})()");tap(r[0]-60,r[1]);W(400);chk(K+'P7 replace stays one tap anywhere on the row',ev('SH.length')==0 and 'quat' in ev("S_('now').ex[0].n"),ev("S_('now').ex[0].n"))
        # ---- the other exercise searches
        for name,js,sel in [('match to library',"lxPick('Bench Press')",'#lxq'),('merge source','emSource()','.em-sheet input[data-s]')]+([('library page',"go('lib')",'#lq')]):
            ev(js);W(500);pg.focus(sel);W(80);f0=foc();drag(200,640,200,460);f1=foc()
            chk(K+'O '+name+': scrolling the results puts the keyboard away',f0 and not f1,[f0,f1])
            if name!='library page':ev("while(SH.length)shClose()");W(300)
        # ---- every size: nothing sideways, menu targets
        bad=[]
        for w,h in [(320,568),(390,844),(430,932),(820,1180)]:
            pg.set_viewport_size({'width':w,'height':h})
            for nm,js in [('more',"moreX('now',1)"),('rest',"restBtn('now',1)"),('strength',"strS('%s')"%cid),('picker',"pickS('now')"),('manage',"renX('now',1)")]:
                ev("([c])=>{go('client',c);axResume(c)}",[cid]);W(80);ev("exS('now',1)") if nm in('more','rest','manage') else None;ev(js);W(330)
                r=ev("(()=>{const s=SH.at(-1).querySelector('.sh'),b=s.querySelector('.sb');return[b.scrollWidth-b.clientWidth,[...s.querySelectorAll('button')].filter(e=>e.offsetWidth&&(e.offsetHeight<44||e.offsetWidth<44)).map(e=>e.innerText.slice(0,14)+':'+e.offsetWidth+'x'+e.offsetHeight)]})()")
                if r[0]>1 or r[1]:bad.append([w,nm,r])
                if w==390:pg.screenshot(path=str(OUT/('h142-%s-%s.png'%(who,nm))))
                ev("while(SH.length)shClose()");W(60)
        chk(K+'Z1 menus at 320 to 820 px: no sideways scroll, targets at least 44 px',not bad,bad[:6])
        chk(K+'Z2 finished workouts are unchanged',hist()==h0);chk(K+'Z3 no page errors',not errs,errs[:3]);ctx.close()
    # ---- the two apps in one browser keep their own switch
    ctx,pg,errs=open_app(b,B,'client');q=ctx.new_page();q.goto(B+'index.html');q.wait_for_timeout(1200);q.evaluate('rtSet(1)');pg.reload();pg.wait_for_timeout(1800);a=pg.evaluate('rtIsOff()');pg.evaluate('rtSet(1)');q.evaluate('rtSet(0)');pg.reload();pg.wait_for_timeout(1800)
    chk('I1 coach and client app: each keeps its own timer switch',a is False and pg.evaluate('rtIsOff()') and not q.evaluate('rtIsOff()'),a);ctx.close();b.close()
raise SystemExit(chk.done())
