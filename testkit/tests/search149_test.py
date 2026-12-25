"""1.4.9 exercise search: filter button and filter sheet, chips, bottom action with review, room above the keyboard, swipe down.
Both apps, touch input in Chromium at iPhone size, invented data, no cloud. The keyboard is a smaller screen here: the real iOS keyboard is not covered."""
from p20_common import *
chk=Checks();srv,B=serve()
SEED="""(own)=>{const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)},X=(n,w)=>({n,s:'2',r:'5',w:String(w),rpe:'',note:'',sl:[{r:'5',w:String(w),d:true},{r:'5',w:String(w),d:true}]});
 const c=own?OWN():(db.clients.push({id:'c1',name:'Ann Test',sessions:[],bw:[],ap:[]}),db.clients.find(x=>x.id=='c1'));
 c.sessions=[{id:'h1',date:D(20),fin:1,ex:[X('Bench Press',90),X('Arnold Press',20),X('Leg Press',200)]},{id:'h2',date:D(5),fin:1,ex:[X('Bench Press',95)]},{id:'now',date:td(),name:'Day',ex:[X('Arnold Press',20)]}];
 pref.fav=['Leg Press'];prefSave();go('client',c.id);R();return c.id}"""
ROWS="[...document.querySelectorAll('#pl .pkr')].map(e=>e.dataset.n)"
SB="document.querySelector('.axpk .sb')"
# the workout history, names and preferences, to see that searching and filtering stores nothing
STORE="JSON.stringify([db.clients.map(c=>c.sessions),pref])"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    for who in ['coach','client']:
        K=who+' ';ctx,pg,errs=open_app(b,B,who);ev=pg.evaluate;W=pg.wait_for_timeout;cid=ev(SEED,who!='coach');W(300);ev("axResume('%s')"%cid);W(300)
        cd=ctx.new_cdp_session(pg);cd.send('Emulation.setTouchEmulationEnabled',{'enabled':True})
        T=lambda t,x=0,y=None:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if y is None else [{'x':x,'y':y}]})
        def drag(x0,y0,x1,y1,n=10):
            T('touchStart',x0,y0)
            for i in range(1,n+1):T('touchMove',x0+(x1-x0)*i/n,y0+(y1-y0)*i/n);W(16)
            T('touchEnd');W(450)
        def pick(k,t):
            if k=='F':pg.locator('.pkfg button').get_by_text(t,exact=True).click()
            else:pg.click('.pkfm[data-k=%s]'%k);W(80);pg.locator('.pkfo').get_by_text(t,exact=True).click();W(80)
        cur=lambda:ev("[document.querySelector('.pkfg .on').textContent,...[...document.querySelectorAll('.pkfm')].map(e=>e.innerText.trim())]")
        badge=lambda:ev("(document.querySelector('.pkfb b')||{textContent:''}).textContent");chips=lambda:ev("[...document.querySelectorAll('#pfc .chp')].map(e=>e.innerText.replace('✕','').trim())")
        def openf():pg.click('.pkfb');W(400)
        def applyf():pg.locator('.axpf button.p').click();W(450)
        st0=ev(STORE);ev("pickS('now')");W(450);all0=ev(ROWS)
        # ---- layout
        chk(K+'A1 no category row, dropdowns or tabs; no chips; no number on the filter button',ev("!document.querySelector('.axpk select,.axpk .pkch,#pkt,.axpk .pkfg')&&getComputedStyle(g('pfc')).display=='none'") and badge()=='')
        z=ev("(()=>{const a=g('pq').getBoundingClientRect(),b=document.querySelector('.pkfb').getBoundingClientRect(),c=document.querySelector('#pl .pkr').getBoundingClientRect();return[Math.abs(a.top+a.height/2-b.top-b.height/2),b.left-a.right,b.width,b.height,innerWidth-b.right,c.top-a.bottom]})()")
        chk(K+'A2 the filter button is beside the search field, 44 px; the list starts right below',z[0]<1 and 0<z[1]<=12 and z[2]>=44 and z[3]>=44 and 0<=z[4]<=20 and z[5]<50,z)
        chk(K+'A3 pictures, stars and logged counts are still in the rows',ev("(()=>{const r=[...document.querySelectorAll('.pkr')];return r.every(e=>e.querySelector('.xth')&&e.querySelector('.stb'))&&r.some(e=>/2 logged/.test(e.innerText))})()"))
        # ---- filter sheet
        openf();chk(K+'B1 the sheet has the three filters, nothing chosen',cur()==['All','All muscles','All equipment'] and ev("[...document.querySelectorAll('.pkfg button')].map(e=>e.textContent).join()")=='★ Favorites,All,Push,Pull,Legs,Core')
        chk(K+'B2 the same choices as before: every muscle and equipment of the list',all(ev("([k,f])=>{pkFw(k);const L=[...document.querySelectorAll('.pkfo')],ok=L[0].dataset.v===''&&L[0].getAttribute('aria-checked')=='true'&&L.every(e=>e.offsetHeight>=44)&&L.slice(1).map(e=>e.dataset.v).sort().join()==[...new Set(PD.map(x=>x[f]).filter(Boolean))].sort().join();document.querySelector('.pkfk').click();return ok&&!!document.querySelector('.pkfg')}",a) for a in (['M','m'],['E','e'])))
        chk(K+'B3 every control 44 px high, Reset and Apply Filters in reach at the bottom',ev("[...document.querySelectorAll('.axpf button')].every(e=>e.offsetHeight>=44)&&document.querySelector('.axpf .hd2').innerText.replace(/\\s+/g,' ').includes('Filters Reset')&&document.querySelector('.axpf .pkft').innerText.trim()=='Apply Filters'&&document.querySelector('.axpf .pkft').getBoundingClientRect().bottom<=innerHeight&&document.querySelector('.axpf .pkft').getBoundingClientRect().bottom>innerHeight-130"))
        pick('F','Push');pick('M','Chest');W(60);n=ev("pkL(PFD).length");chk(K+'B4 choosing changes nothing in the list yet',ev('SH.length')==2 and ev(ROWS)==all0 and ev("PF+PM+PE")=='all')
        drag(195,ev("document.querySelector('.axpf .hd2').getBoundingClientRect().top+15"),195,700);chk(K+'B5 swiping the sheet down closes only the sheet and drops the choice',ev('SH.length')==1 and ev(ROWS)==all0 and badge()=='' and chips()==[])
        openf();pick('F','Push');pick('M','Chest');applyf()
        r=ev("[...document.querySelectorAll('#pl .pkr')].map(e=>e.dataset.n)");chk(K+'B6 Apply filters the list by both',len(r)==n and n>0 and ev("L=>L.every(n=>EC(n)=='push'&&topM(n)=='chest')",r),(n,r))
        chk(K+'B7 the button shows 2 and each filter has a chip',badge()=='2' and chips()==['Push','Chest'],(badge(),chips()))
        pg.fill('#pq','bench');W(150);chk(K+'B8 filters and chips stay while typing',chips()==['Push','Chest'] and ev(ROWS) and all(x in r for x in ev(ROWS)),ev(ROWS));pg.fill('#pq','')
        W(100);pg.locator('#pfc .chp').first.click();W(150);chk(K+'B9 a chip removes its filter',badge()=='1' and chips()==['Chest'] and ev("[PF,PM,PE].join()")=='all,chest,' and ev("L=>L.length>0&&L.every(n=>topM(n)=='chest')",ev(ROWS)))
        openf();chk(K+'B10 the sheet opens with the active filters',cur()==['All','Chest','All equipment']);pg.locator('.axpf button',has_text='Reset').click();W(60)
        chk(K+'B11 Reset clears the choice, the list waits for Apply',cur()==['All','All muscles','All equipment'] and ev('PM')=='chest');applyf();chk(K+'B12 Reset and Apply: everything again, no chips, no number',ev(ROWS)==all0 and badge()=='' and chips()==[])
        openf();pick('F','★ Favorites');applyf();chk(K+'B13 Favorites works as before',ev(ROWS)==['Leg Press'],ev(ROWS));pg.fill('#pq','bench');W(100)
        chk(K+'B14 nothing matches: said plainly, with a way out',ev("!!document.querySelector('.pkno button')"));pg.locator('.pkno button').click();W(150);chk(K+'B15 Clear filters keeps the search text',ev("g('pq').value")=='bench' and 'Bench Press' in ev(ROWS) and badge()=='')
        # ---- selection
        pg.fill('#pq','');W(100);tap=lambda n:pg.locator('#pl .pkr[data-n="%s"] .pki'%n).click()
        chk(K+'C1 nothing selected: no Review, Add is disabled',ev("g('pkft').querySelectorAll('button').length")==1 and pg.locator('#pkft button.p').is_disabled())
        tap('Bench Press');pg.fill('#pq','leg press');W(100);tap('Leg Press');openf();pick('E','Dumbbell');applyf();S=ev('PSEL.slice()')
        chk(K+'C2 the selection survives search, the filter sheet and Apply; the button counts it',S==['Bench Press','Leg Press'] and 'Add exercises (2)' in pg.locator('#pkft button.p').inner_text(),S)
        pg.fill('#pq','');W(100);r=[x for x in ev(ROWS) if x not in S and x!='Arnold Press'][0];tap(r);pg.locator('#pfc .chp').click();W(100);chk(K+'C3 and removing a chip; rows still show as selected',ev('PSEL.slice()')==S+[r] and ev("document.querySelector('#pl .pkr[data-n=\"Bench Press\"]').classList.contains('sel')"))
        pg.locator('#pkft button',has_text='Review').click();W(150);chk(K+'C4 Review lists them in order with their variations',ev("[...document.querySelectorAll('.pkrw')].map(e=>e.dataset.n)")==S+[r] and ev("document.querySelectorAll('.pkrw[data-n=\"Bench Press\"] option').length")>1 and not pg.locator('#pq').is_visible())
        v=ev("document.querySelector('.pkrw[data-n=\"Bench Press\"] option:nth-child(2)').value");pg.select_option('.pkrw[data-n="Bench Press"] select',v);pg.locator('.pkrw button').last.click();W(120)
        pg.locator('#pkft button',has_text='Back').click();W(150);chk(K+'C5 back to search with one removed',pg.locator('#pq').is_visible() and ev('PSEL.slice()')==S and ev(ROWS)==all0)
        # ---- keyboard: a screen 344 px shorter, as with the iPhone keyboard and its bar
        ev("pkRv(0)");ev(SB+".scrollTop=400");pg.focus('#pq');pg.set_viewport_size({'width':390,'height':500});W(400);pg.keyboard.type('press');W(200)
        z=ev("(()=>{const s=document.querySelector('.axpk').getBoundingClientRect(),f=g('pkft').getBoundingClientRect(),q=g('pq').getBoundingClientRect(),R=[...document.querySelectorAll('#pl .pkr')].map(e=>e.getBoundingClientRect());return[document.body.classList.contains('kbo'),s.top,s.bottom,f.bottom,q.top,R.filter(r=>r.top>=q.bottom&&r.bottom<=f.top).length,R[0].top>=q.bottom]})()")
        chk(K+'D1 with the keyboard: the window ends above it, search field and Add button stay, at least 3 whole matches between, the best match first',z[0] and z[1]>=0 and z[2]<=500 and z[3]<=500 and z[4]>0 and z[5]>=3 and z[6],z)
        chk(K+'D2 the rows for a new exercise come after the matches',ev("(()=>{const a=document.querySelector('.pkadd'),b=[...document.querySelectorAll('.pkr')].at(-1);return!!a&&!!(b.compareDocumentPosition(a)&4)})()"))
        drag(200,250,200,470);pg.set_viewport_size({'width':390,'height':844});W(450)
        chk(K+'D3 pulling the list down while typing only puts the keyboard away: picker, text and selection stay',ev('SH.length')==1 and ev('PSEL.slice()')==S and ev("g('pq').value")=='press' and ev("document.activeElement!==g('pq')&&!document.body.classList.contains('kbo')"))
        pg.focus('#pq');pg.set_viewport_size({'width':390,'height':500});W(300);pg.click('.pkfb');pg.set_viewport_size({'width':390,'height':844});W(450);chk(K+'D4 the filter button puts the keyboard away',ev("SH.length==2&&!/INPUT/.test(document.activeElement.tagName)"));pick('F','Push');applyf();chk(K+'D5 text, selection and new filter together',ev('PSEL.slice()')==S and ev("g('pq').value")=='press' and badge()=='1')
        openf();y=ev("SH.length");z=ev("(()=>{const e=document.querySelector('.axpf .hd2 .x'),r=e.getBoundingClientRect(),s=e.firstChild.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return[r.width>=44&&r.height>=44,s.width,r.right<=innerWidth,e.contains(t)]})()");pg.locator('.axpf .hd2 .x').click();W(400);chk(K+'D6 a small visible X closes the sheet and keeps the active filter',z==[True,30,True,True] and y==2 and badge()=='1' and ev('SH.length')==1)
        chk(K+'D7 searching, filtering and selecting stored nothing',ev(STORE)==st0)
        n0=ev("S_('now').ex.length");pg.locator('#pkft button.p').click();W(500);e=ev("S_('now').ex.slice(-2).map(e=>[e.n,e.v||''])");chk(K+'C6 Add adds the selection once, in order, with the variation',ev("S_('now').ex.length")==n0+2 and e[0]==['Bench Press',v] and e[1][0]=='Leg Press' and not ev('SH.length'),e)
        # ---- closing, replace
        ev("pickS('now')");W(450);chk(K+'E1 a new search starts without filters',badge()=='' and chips()==[] and ev("PF+PM+PE+PSEL.length+g('pq').value")=='all0');drag(195,ev("document.querySelector('.axpk .hd2').getBoundingClientRect().top+15"),195,700);chk(K+'E2 swiping the title down still closes the search',ev('SH.length')==0)
        ev("pickS('now')");W(450);pg.focus('#pq');drag(195,ev("document.querySelector('.axpk .hd2').getBoundingClientRect().top+15"),195,700);chk(K+'E3 also with the keyboard open',ev('SH.length')==0)
        ev("pickS('now')");W(450);drag(195,300,195,640);chk(K+'E4 and a pull on the list at its top, without the keyboard',ev('SH.length')==0)
        ev("repl('now',0)");W(450);openf();pick('F','Legs');applyf();x=ev(ROWS)[0];tap(x);W(400);chk(K+'E5 Replace: filters work, one tap replaces, no bottom button',ev("S_('now').ex[0].n")==ev('n=>norm(n)',x) and ev('SH.length')==0)
        # ---- small phone
        pg.set_viewport_size({'width':320,'height':568});W(200);ev("pickS('now')");W(450);ev("pkSet('M','chest')");ev("document.querySelectorAll('#pl .pkr')[0].click()");W(150)
        chk(K+'F1 320 px wide: nothing runs out of the window',ev("(()=>{const s=document.querySelector('.axpk .sb');return s.scrollWidth<=s.clientWidth&&[...document.querySelectorAll('.pkfb,#pkft button')].every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=320})})()"))
        chk(K+'Z no page errors',not errs,errs);ctx.close()
    b.close()
srv.shutdown();sys.exit(chk.done())
