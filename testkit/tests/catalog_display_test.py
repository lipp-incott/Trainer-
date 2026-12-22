"""Standard exercise names, week grid and Day 1/2/3 labels in the trainer and the client app (invented data only).
A: display names never change what is stored. B: search, typing and duplicates. C: chest-supported rows in the import. D: every screen shows the new names.
E: day labels. F: week grid and progress, 16 and 52 weeks. G: the client's program card."""
import json,sys
from p20_common import *
srv,B=serve();chk=Checks()
CAT=json.loads((HERE.parents[1]/'tools'/'catalog-display'/'catalog.json').read_text(encoding='utf-8'))['entries'] if (HERE.parents[1]/'tools'/'catalog-display'/'catalog.json').exists() else None
SEED_="""()=>{const c=OWN(),d=n=>{const x=new Date(td()+'T00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)},E=(n,w,v)=>({n,s:'3',r:'5',w:String(w),...(v?{v}:{}),sl:[1,2,3].map(()=>({r:'5',w:String(w),d:true}))});
const L=['Barbell Bench Press - Medium Grip','Dumbbell Incline Row','Alternate Hammer Curl','Barbell Full Squat','Bench Press','Chest Supported Row','My Special Press'];
c.sessions=[21,14,7,3,1].map((n,i)=>({id:'h'+i,date:d(-n),name:'Old '+i,fin:true,ex:L.map((x,j)=>E(x,100+5*i+j,x=='Bench Press'&&i%2?'paused':''))}));
const NM=['Monday · Squat focus (coached)','Wednesday - Bench','Friday · Coached','Day 4 | Independent | Conditioning','Tuesday · Pull (Independent)'];
const days=NM.map((n,i)=>({id:'d'+i,name:n,ex:[]})),wd={};for(let k=1;k<=16;k++){wd[k]={};days.forEach((y,i)=>wd[k][y.id]={name:y.name,ex:(k==4&&i==1)||(k>8&&i>2)?[]:[{id:'e'+k+'_'+i,n:L[i%4],s:'3',r:'5',w:String(100+k),imp:{ld:{k:'fixed'}}},{id:'f'+k+'_'+i,n:L[(i+1)%4],s:'3',r:'8',w:'50'}]})}
days.forEach(y=>y.ex=wd[1][y.id].ex.map(e=>({...e,id:e.id+'b'})));
c.prg={id:'PG',src:'',name:'Imported plan',start:d(-28),days,blk:{weeks:16,rnd:2.5,ov:{},wo:0,wd,phases:[{...mkPh('acc',1,4),name:'Base'},{...mkPh('int',5,12),name:'Build'},{...mkPh('dl',13,16),name:'Easy'}],imp:{v:1,file:'x.csv',refs:[],notes:[]}}};
c.sessions.push({id:'w1a',date:d(-27),name:'x',fin:true,pid:'PG',pdi:'d0',pwk:1,ex:[E(L[0],90)]},{id:'w1b',date:d(-26),name:'x',fin:true,pid:'PG',pdi:'d0',pwk:1,ex:[E(L[0],90)]},{id:'w2',date:d(-20),name:'x',fin:true,pid:'PG',pdi:'d1',pwk:2,ex:[E(L[0],90)]});c.sessions.sort((a,b)=>a.date<b.date?-1:1);
pref.fav=['Dumbbell Incline Row'];db.tpl=[{id:'T1',name:'Template one',ex:[{id:'t1',n:L[1],s:'3',r:'8',w:'40'}]},{id:'T2',name:'Plain plan',ex:[],days:[{id:'z',name:'Monday Upper',ex:[{id:'t2',n:L[0],s:'3',r:'8',w:'40'}]}]}];sv();R()}"""
OLD=['Barbell Bench Press - Medium Grip','Dumbbell Incline Row','Alternate Hammer Curl','Barbell Full Squat']
NEW=['Bench Press','Incline Dumbbell Row','Alternating Hammer Curl','Full-Depth Barbell Squat']
SEEN="""()=>{const o=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(p&&!p.closest('script,style,datalist'))o.push(n.nodeValue)}
document.querySelectorAll('[aria-label],[title],input,textarea').forEach(e=>{if(e.closest('datalist'))return;o.push(e.getAttribute('aria-label')||'',e.getAttribute('title')||'',e.value&&typeof e.value=='string'&&e.type!='hidden'&&e.type!='radio'&&e.type!='checkbox'?e.value:'')});return o.join('\\n')}"""
TXT="()=>SH.length?SH.at(-1).querySelector('.sb').innerText:document.getElementById('app').innerText"
OVER="()=>{const r=document.querySelector('.sh')||document.body,R=r.getBoundingClientRect();return[...r.querySelectorAll('.wkh,.wkg,.wkc,.wkb,.wkb button,.wkpr,.wkph')].filter(e=>{const q=e.getBoundingClientRect();return q.width&&(q.right>R.right+1||q.left<R.left-1||e.scrollWidth>e.clientWidth+1)}).map(e=>e.className+e.scrollWidth+'/'+e.clientWidth)}"
def run(b,kind,w,h):
    ctx,pg,errs=open_app(b,B,kind,w,h);K='%s %dpx: '%(kind,w);E=pg.evaluate
    # ---------- A
    if CAT:
        r=E("d=>[d.filter(e=>exN(e.name)!==e.display).length,d.filter(e=>e.name!==e.display&&exKey(norm(e.name))===exKey(e.name)&&exN(norm(e.name))!==e.display).length,CDT.size,d.every(e=>CDT.displayName(e.id,'')===e.display&&CDT.get(e.id).name===e.name),Object.keys(CDN).length,d.filter(e=>{const i=LX.findIndex(x=>x[0]===e.name);return i<0}).length]",CAT)
        chk(K+'A1 all 924 catalog entries keep id and name; 292 show the standard name',r==[0,0,924,True,292,0],r)
        chk(K+'A2 the display names never enter identity: ids and media slugs of all entries are the same as the catalog',E("d=>d.every(e=>{const i=LX.findIndex(x=>x[0]===e.name);return (i<LXN0?'fedb:'+LX[i][0].toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''):CATA.find(y=>y.name===e.name).id)===e.id})",CAT))
    chk(K+"A3 the owner's own names stay as written",E("['Bench Press','Squat','Deadlift','Chest Supported Row','My Special Press','Paused Thing'].every(n=>exN(n)===n)"))
    E(SEED_);pg.wait_for_timeout(500);s0=E("localStorage.getItem(document.title&&window.PMODE?'tlcapp1':'trainerlog1')")
    chk(K+'A4 stored names, sessions and program are the original ones',all(x in s0 for x in OLD) and not any('"n":"%s"'%x in s0 for x in NEW[1:]))
    chk(K+'A5 history, records and pictures follow the original name',E("(()=>{const c=OWN();return hRows(c.id,'Dumbbell Incline Row').length===5&&anEx(c).some(x=>x[0].startsWith('Dumbbell Incline Row')&&x[2]==='Incline Dumbbell Row')&&LX[lxFind('Dumbbell Incline Row')][0]==='Dumbbell Incline Row'&&exId('Dumbbell Incline Row')==='fedb:dumbbell-incline-row'})()"))
    # ---------- B
    chk(K+'B1 typing a new name leads to the exercise with the history; other names are not touched',E("[norm('incline dumbbell row'),norm('Alternating Hammer Curls'),norm('Bench Press'),norm('bench press'),norm('my special press'),norm('Incline Bench Press')].join('|')")=='Dumbbell Incline Row|Alternate Hammer Curl|Bench Press|Bench Press|My Special Press|Incline Bench Press')
    chk(K+'B2 two exercises with the same words are told apart in lists',E("[exN2('Barbell Bench Press - Medium Grip'),exN2('Bench Press'),exN2('Dumbbell Incline Row')].join('|')")=='Bench Press (Barbell Bench Press - Medium Grip)|Bench Press|Incline Dumbbell Row')
    E("pickS('h0','ax')");pg.wait_for_timeout(400);res=[]
    for q in ['Incline Dumbbell Row','dumbbell incline row']:
        pg.fill('#pq',q);pg.wait_for_timeout(200);res.append(E("[document.querySelectorAll('#pl [data-n=\"Dumbbell Incline Row\"]').length>0,document.querySelectorAll('#pl .pkadd').length,document.getElementById('pl').innerText.includes('Incline Dumbbell Row')]"))
    chk(K+'B3 the picker finds it by the new and by the old name, and offers no duplicate',res==[[True,0,True]]*2,res)
    E("while(SH.length)shClose()")
    # ---------- H fresh account: a typed standard name is the catalog exercise from the first workout on
    f0=E("()=>{window.__b=[JSON.stringify(db),JSON.stringify(pref)];db.clients.forEach(c=>{c.sessions=[];delete c.prg;delete c.pgh});db.tpl=[];pref.fav=[];USN=null;OWN().sessions.push({id:'n1',date:td(),name:'New',ex:[]});view={t:'client',id:OWN().id,tab:'train'};R();pickS('n1','a');return usedNames().size}");pg.wait_for_timeout(300)
    pg.fill('#pq','Bench Press');pg.wait_for_timeout(200);E("addX('Bench Press')");pg.wait_for_timeout(200);E("while(SH.length)shClose()")
    r=E("(()=>{const e=OWN().sessions[0].ex[0];return[e.n,exId(e.n),exN(e.n)]})()");E("OWN().sessions[0].ex.push({n:norm('Barbell Bench Press - Medium Grip'),s:'1',r:'5',w:'1'},{n:norm('bench press'),s:'1',r:'5',w:'1'});USN=null")
    chk(K+'H1 fresh account: typing Bench Press stores the catalog exercise, shown as Bench Press; every spelling lands in one record',f0==0 and r==['Barbell Bench Press - Medium Grip','fedb:barbell-bench-press-medium-grip','Bench Press'] and E("new Set(OWN().sessions[0].ex.map(e=>e.n)).size")==1,(f0,r))
    r=E("(()=>{OWN().sessions=[];USN=null;const o=[];db.tpl=[{id:'q',name:'T',ex:[{n:'Bench Press',s:'3',r:'5',w:'1'}]}];o.push(norm('bench press'));db.tpl=[];pref.alias={...(pref.alias||{}),'My Bench':'Bench Press'};o.push(norm('My Bench'),norm('Bench Press'));delete pref.alias['My Bench'];pref.alias={...pref.alias};o.push(norm('Bench Press'));const c0=pref.cx;pref.cx={...(c0||{}),zz:{id:'zz',name:'Bench Press',eq:'barbell',pri:['chest'],sec:[],vars:[]}};cxSync();USN=null;o.push(norm('Bench Press'));if(c0)pref.cx=c0;else delete pref.cx;const x=CATNK['bench press'];delete CATNK['bench press'];delete CATK['bench press'];delete XM['bench press'];o.push(norm('Squat'),norm('Deadlift'));return o})()")
    chk(K+'H2 a name that is planned, an alias target or a custom exercise stays; Squat and Deadlift behave as before',r==['Bench Press','Bench Press','Bench Press','Barbell Bench Press - Medium Grip','Bench Press','Squat','Deadlift'],r)
    r=E("[...CDL].filter(([k,h])=>h&&XM[k]!==h.i&&!CATK[k]).filter(([k,h])=>exKey(norm(exN(h.n)))!==exKey(norm(h.n))).map(([k,h])=>[h.n,norm(exN(h.n)),norm(h.n)])");chk(K+'H3 the same holds for every standard name',r==[],r)
    E("()=>{db=JSON.parse(__b[0]);pref=JSON.parse(__b[1]);USN=null;MUC.clear();LXC=null;sv();R()}");pg.wait_for_timeout(200)
    # ---------- D
    bad=[];seen=[0];walk=lambda n:(pg.wait_for_timeout(120),seen.__setitem__(0,seen[0]+1),[bad.append((n,x)) for x in OLD if x in E(SEEN).replace('Bench Press (Barbell Bench Press - Medium Grip)','')])
    E("go('hub')") if kind=='client' else E("go('client',OWN().id)")
    for t in E("tabsFor(C()).map(x=>x[0])"):
        E("t=>setTab(t)",t);walk('tab '+t)
        for i in range(E("document.querySelectorAll('#app .seg button,#app .arg button').length")):
            E("i=>{const x=document.querySelectorAll('#app .seg button,#app .arg button')[i];x&&x.click()}",i);walk('tab %s part %d'%(t,i));E("while(SH.length)shClose()")
    SC=[("exS","exS('h0',1)"),("exS2","exS('h0',0)"),("library card","libS('Dumbbell Incline Row')"),("library card open","libS('Barbell Bench Press - Medium Grip');document.querySelectorAll('.sh details').forEach(x=>x.open=true)"),("match","lxPick('Dumbbell Incline Row')"),
        ("history","exH(OWN().id,'Alternate Hammer Curl','')"),("muscles","musE('Barbell Full Squat')"),("picker","pickS('h0','ax')"),("start","view={t:'client',id:OWN().id,tab:'train'};R();startW()"),("timeline","pgTl(OWN().id);document.querySelector('.wko').open=true"),("week","pgWeek(OWN().id,3)"),
        ("editor","pgOpen('c',0,OWN().id)"),("editor row","pgOpen('c',0,OWN().id);PE_.x=0;shR()"),("editor block","pgOpen('c',0,OWN().id,'b')"),("move","pgOpen('c',0,OWN().id);pgMoveTo(0)"),("program history","OWN().pgh=[{...pgCp(OWN().prg),id:'OLDP',end:td()}];pgHist(OWN().id)"),("compare","pgCmp(OWN().id)"),
        ("template","pgOpen('t',0)"),("plain program","pgOpen('p',1)"),("session","view={t:'client',id:OWN().id,tab:'log',open:'h4'};R()"),("library","go('lib')"),("programs","go('prg')"),("exercise page","go('ex',0,'Dumbbell Incline Row')"),("duplicates","rvOpen()")]
    for n,j in SC:
        E("while(SH.length)shClose()")
        try:E("()=>{%s}"%j)
        except Exception as e:bad.append((n,'error',str(e)[:160]));continue
        walk(n)
    E("while(SH.length)shClose()");chk(K+'D1 no screen shows an old catalog name (%d screens)'%seen[0],not bad and seen[0]>30,[(n,x,E('x=>x',x)) for n,*r in bad for x in r][:40])
    E("go('lib');LQ='row';R()");pg.wait_for_timeout(300);chk(K+'D2 the library lists the standard name and keeps the original as its key',E("(()=>{const x=document.querySelector('#app [data-n=\"Dumbbell Incline Row\"]');return!!x&&x.innerText.includes('Incline Dumbbell Row')})()"));E("LQ=''")
    chk(K+'D3 looking at screens changed nothing that is stored',E("(a=>{const o=JSON.parse(a),n=JSON.parse(localStorage.getItem(window.PMODE?'tlcapp1':'trainerlog1'));const f=x=>JSON.stringify(x.clients.map(c=>[c.sessions,c.prg]));return f(o)===f(n)})",s0))
    # ---------- E
    N="k=>OWN().prg.days.map((d,i)=>pgDN(OWN().prg,k,i))"
    chk(K+'E1 Day 1, 2, 3 with the focus; weekday, coached and independent are gone',E(N,1)==['Day 1 · Squat focus','Day 2 · Bench','Day 3','Day 4 · Conditioning','Day 5 · Pull'],E(N,1))
    chk(K+'E2 a week with an empty day counts only real workouts',E(N,4)==['Day 1 · Squat focus','Empty day','Day 2','Day 3 · Conditioning','Day 4 · Pull'],E(N,4))
    v=E("['Mon: Upper','Thursday','Day 2: Lower - coached','Workout 3 - Coached session','Sunshine flow','Optional · Saturday · Easy pull','Monday Squat','Coached','Press-ups · Heavy','(Independent) Friday: Row day','Non-coached · Legs'].map(dayClean)")
    chk(K+'E3 other ways to write it',v==['Upper','','Lower','','Sunshine flow','Optional · Easy pull','Squat','','Press-ups · Heavy','Row day','Legs'],v)
    chk(K+'E4 file names, dates and identity are unchanged',E("(()=>{const c=OWN(),p=c.prg,o=pubBuild(c).items;return p.blk.wd[1].d1.name==='Wednesday - Bench'&&o[1].key==='PG|w1|d1'&&o[1].planned_date===pgDayDate(p,1,'Wednesday - Bench')&&new Date(o[1].planned_date+'T00:00Z').getUTCDay()===3&&o[1].day_name==='Day 2 · Bench'})()"))
    chk(K+'E5 a program that was not imported keeps its day names',E("[pgDN(db.tpl[1],0,0),pubBuild({prg:{...db.tpl[1],start:td()}}).items[0].day_name].join()")=='Monday Upper,Monday Upper')
    E("view={t:'client',id:OWN().id,tab:'train'};R();mkS(td(),'p1w5')");pg.wait_for_timeout(200);chk(K+'E6 a started workout is called Day 2 and stays linked to its day and week',E("(()=>{const s=OWN().sessions.find(x=>x.pwk==5);return[s.name,s.pid,s.pdi,s.pwk].join()})()")=='Day 2 · Bench,PG,d1,5')
    # ---------- F
    E("OWN().sessions=OWN().sessions.filter(x=>x.pwk!=5);sv();pgTl(OWN().id)");pg.wait_for_timeout(500);t=E(TXT)
    chk(K+'F1 opens on the current week with phase and real progress (a repeated workout counts once)','Week 5 of 16' in t and 'Current week' in t and 'Build' in t and '2 of 63 workouts done' in t,t[:400])
    G="()=>[...document.querySelectorAll('.sh .wkc')].map(e=>{const r=e.getBoundingClientRect();return[e.dataset.wk,Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height),e.getAttribute('aria-pressed'),e.innerText.replace(/\\s+/g,' ').trim()]})"
    g=E(G);chk(K+'F2 sixteen weeks in four columns, each at least 44 px',len(g)==16 and len({x[1] for x in g})==4 and all(x[3]>=44 and x[4]>=44 for x in g) and g[0][6]=='W1 1/5' and g[3][6]=='W4 0/4' and [x[0] for x in g if x[5]=='true']==['5'],g[:5])
    pg.click(".sh button[aria-label='Next week']");pg.wait_for_timeout(200);t=E(TXT);a='Week 6 of 16' in t and 'Go to week 5' in t and t.count('Day 3')==1
    pg.click(".sh .wkc[data-wk='4']");pg.wait_for_timeout(200);t=E(TXT);bb='Week 4 of 16' in t and 'Base' in t and 'Day 4' in t and 'Day 5' not in t
    pg.click(".sh button[aria-label='Previous week']");pg.wait_for_timeout(200);E("shR()");c='Week 3 of 16' in E(TXT);chk(K+'F3 next, previous and tapping a week; the choice stays after a redraw',a and bb and c,(a,bb,c,t[:300]))
    chk(K+'F4 the bar with Previous and Next stays at the bottom edge',E("(()=>{const r=document.querySelector('.sh .wkb.st').getBoundingClientRect();const q=document.querySelector('.sh').getBoundingClientRect().bottom;return r.bottom<=q+1&&r.bottom>q-40&&[...document.querySelectorAll('.sh .wkb.st button')].every(x=>x.getBoundingClientRect().height>=44)})()"))
    E("tlGo(1)");pg.wait_for_timeout(150);x1=pg.locator(".sh button[aria-label='Previous week']").is_disabled();E("tlGo(16)");pg.wait_for_timeout(150);chk(K+'F5 stops at the first and last week; a deload week says progression is paused',x1 and pg.locator(".sh button[aria-label='Next week']").is_disabled() and 'progression paused' in E(TXT))
    chk(K+'F6 nothing cut off',E(OVER)==[],E(OVER));pg.screenshot(path=str(OUT/('catalog_timeline_%s_%d.png'%(kind,w))))
    pg.click(".sh .pgd button:has-text('Start')");pg.wait_for_timeout(500);chk(K+'F7 Start begins that exact workout',E("(()=>{const s=OWN().sessions.filter(x=>x.pwk==16);return s.length===1&&s[0].pdi==='d0'&&s[0].ex[0].w==='116'})()"))
    E("(()=>{const b=OWN().prg.blk;for(let k=17;k<=52;k++)b.wd[k]=pgCp(b.wd[1]);b.weeks=52;sv();while(SH.length)shClose();pgTl(OWN().id);tlGo(50)})()");pg.wait_for_timeout(300);g=E(G);pp=E("[...document.querySelectorAll('.sh .wkpg button')].map(x=>x.innerText)")
    pg.click(".sh .wkpg button:has-text('W1–16')");pg.wait_for_timeout(150);g2=E(G);chk(K+'F8 52 weeks: four pages, the one with the selected week first',[x[0] for x in g]==['49','50','51','52'] and pp==['W1–16','W17–32','W33–48','W49–52'] and len(g2)==16 and 'Week 50 of 52' in E(TXT) and E(OVER)==[],(g,pp))
    # ---------- G
    if kind=='client':
        E("""()=>{while(SH.length)shClose();const c=OWN(),D=n=>{const x=new Date(td()+'T00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)};delete c.prg;c.sessions=c.sessions.filter(x=>!x.pid);CXA.on=()=>true;cxLoadRx=async()=>{};cxPush=async()=>{};
CXA.prog={name:'Coach plan',summary:{weeks:16,start:D(-7),phases:[{name:'Base',from:1,to:4,goal:'Volume'},{name:'Build',from:5,to:16}]}};CXA.rx=[];for(let k=1;k<=16;k++)['Day 1 · Squat focus','Day 2','Day 10 · Last'].forEach((n,i)=>CXA.rx.push({key:'P|w'+k+'|d'+i,version:1,week:k,day_name:n,planned_date:D(0),exercises:[{n:'Dumbbell Incline Row',s:'3',r:'5',w:'50'}]}));CXA.wk=2;
c.sessions.push({id:'r1',date:td(),name:'Day 1 · Squat focus',fin:true,prx:{k:'P|w1|d0',v:1},ex:[{n:'Dumbbell Incline Row',s:'1',r:'5',w:'50',sl:[{r:'5',w:'50',d:true}]}]});sv();view={t:'client',id:c.id,tab:'train'};R()}""");pg.wait_for_timeout(400);t=E("document.getElementById('app').innerText")
        chk(K+'G1 the card shows week, phase, real progress and day titles in order','Week 2 of 16' in t and 'Base · Volume' in t and '1 of 48 workouts done' in t and t.find('Squat focus')<t.find('Day 2\n')<t.find('Day 10') and 'Incline Dumbbell Row' in t and 'Dumbbell Incline Row' not in t,t[:600])
        pg.click("#app button:has-text('All weeks')");pg.wait_for_timeout(200);pg.click("#app .wkc[data-wk='1']");pg.wait_for_timeout(200);t=E("document.getElementById('app').innerText");chk(K+'G2 the week grid opens and selects; a finished workout is marked','Week 1 of 16' in t and '1/3' in t and 'Day 1 ✓' in t and E(OVER)==[],(t[:400],E(OVER)))
        pg.screenshot(path=str(OUT/('catalog_client_card_%d.png'%w)))
        pg.click("#app button[aria-label='Next week']");pg.wait_for_timeout(200);pg.click("#app button.stc:has-text('Squat focus')");pg.wait_for_timeout(300);chk(K+'G3 starting keeps the prescription key and the original exercise name',E("(()=>{const s=OWN().sessions.find(x=>x.prx&&x.prx.k==='P|w2|d0');return!!s&&s.ex[0].n==='Dumbbell Incline Row'&&s.name==='Day 1 · Squat focus'})()"))
    else:
        # ---------- C
        M=E("""()=>['Chest-Supported Row','chest supported row','Chest Supported DB Row','Chest-supported rows (slow)','Incline Dumbbell Row','Chest Press'].map(n=>{const r=piMatch(n);return[r.ok&&r.ok.n,!!r.csr,r.sug.map(x=>(x.l||'')+'>'+x.n+(x.cx?'*':''))]})""")
        chk(K+'C1 a chest-supported row is never matched on its own, however it is written',all(not x[0] and x[1] for x in M[:4]) and M[4][0]=='Dumbbell Incline Row' and not M[5][1],M[3:])
        chk(K+'C2 the coach is asked for the equipment; only Dumbbell leads to the incline dumbbell row',M[2][2]==['Cable>Chest-Supported Cable Row*','Machine>Chest-Supported Machine Row*','Dumbbell>Dumbbell Incline Row','Barbell>Chest-Supported Barbell Row*'] and M[0][2][0].endswith('>Chest Supported Row'),M)
    chk(K+'no page errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    run(b,'coach',390,844);run(b,'client',390,844);run(b,'client',320,640);run(b,'coach',1100,800)
    b.close()
sys.exit(chk.done())
