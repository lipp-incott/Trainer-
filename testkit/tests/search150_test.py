"""1.5.0 smart exercise search: the 50 acceptance cases of docs/1.5.0-search/SMART_SEARCH_SPEC.md (fixtures/search150_cases.json) typed into the real picker,
then every other search surface, variations, filters, the index after changes, "searching stores nothing", and speed.
Both apps, Chromium at iPhone size, invented data, no cloud. Not covered: a real iPhone, a real account."""
from p20_common import *
chk=Checks();srv,B=serve();CASES=json.loads((FIX/'search150_cases.json').read_text(encoding='utf-8'))['cases']
# names logged by the historical account; the numbers are how often. Favorites and the most used names do not match the row queries
SEED="""([own,hist])=>{const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)},X=(n,v)=>({n,...(v?{v}:{}),s:'1',r:'5',w:'50',rpe:'',note:'',sl:[{r:'5',w:'50',d:true}]});
 const c=own?OWN():(db.clients.push({id:'c1',name:'Ann Test',sessions:[],bw:[],ap:[]}),db.clients.find(x=>x.id=='c1'));c.sessions=[];pref.fav=[];
 if(hist){const U={'Cable Row':12,'Machine Row':11,'Bench Press':10,'Hammer Curl':9,'Bent Over Row':8,'Squat':8,'Deadlift':7,'Lat Pullover':7,'Push Press':6,'Lateral Raise':5,'Machine Lateral Raise':6,'Cable Lateral Raise':6,'Trap Bar Deadlift':1,'SSB Squat':1,'SSB Front Squat':4,'Standing Cable Row':3,'Kneeling Dumbbell Shoulder Press':1,'Overhead Press':1,'Lying Leg Curl':1,'Bicep Curl':6,'Romanian Deadlift':2,'Single Arm Dumbbell Row':3,'Lat Pulldown':3,'Leg Press':4,'Pendlay Row':1,'Développé – Épaule':1};
  for(let i=0;i<12;i++)c.sessions.push({id:'h'+i,date:D(20+i),fin:1,ex:Object.keys(U).filter(n=>U[n]>i).map(n=>X(n)).concat(i<2?[X('Bench Press','paused')]:[])});pref.fav=['Machine Row','Cable Row','Hammer Curl','Cable Lateral Raise']}
 c.sessions.push({id:'now',date:td(),name:'Pull day',ex:[X('Squat')]});USN=null;prefSave();
 if(hist){cxOpen('Foo Bar');cxSave()}
 go('client',c.id);R();return c.id}"""
ROWS="[...document.querySelectorAll('#pl .pkr')].map(e=>e.dataset.n)"
VAR="Object.fromEntries([...document.querySelectorAll('#pl .pkr')].map(e=>[e.dataset.n,e.dataset.v]))"
ALL="JSON.stringify([db,pref,Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])])"
# the exercise uses this equipment, or a variation of it does
OKEQ="""()=>{window.okEq=(n,e)=>eqOf(n)==e||vOpts(n).some(([,l])=>{const W=((XSV.equipment[e]||'')+' '+(XSV.equipmentAlso[e]||'')).split(' ');return xsW(l).some(w=>W.includes(w))})}"""
def judge(c,L,V,seen,eligible):
    """problems of one case; a name that is not offered here at all has to be absent, never made up"""
    bad=[];E=lambda n:n in eligible
    if c.get('none'):bad+=['results '+str(L[:5])] if L else []
    f=c.get('first')
    if f and E(f) and (not L or L[0]!=f):bad.append('first is %s'%L[:3])
    if f and not E(f) and f in L:bad.append('made up '+f)
    for k,S in(('has',L),('top5',L[:5])):bad+=['missing %s in %s'%(n,L[:6]) for n in c.get(k,[]) if E(n) and n not in S]
    bad+=['unwanted '+n for n in c.get('not',[]) if n in L]
    if 'before' in c and all(map(E,c['before'])) and not L.index(c['before'][0])<L.index(c['before'][1]):bad.append('order')
    bad+=['variation %s: %r'%(n,V.get(n)) for n,v in c.get('v',{}).items() if E(n) and V.get(n)!=v]
    if 'same' in c and L!=seen[c['same']]:bad.append('differs from '+c['same'])
    if 'set' in c and sorted(L)!=sorted(seen[c['set']]):bad.append('other set than '+c['set'])
    if len(L)!=len(set(L)):bad.append('a name twice')
    return bad
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    for who in ['coach','client']:
        for hist in [True,False]:
            K='%s %s '%(who,'history' if hist else 'clean');ctx,pg,errs=open_app(b,B,who);ev=pg.evaluate;W=pg.wait_for_timeout;ev(OKEQ);cid=ev(SEED,[who!='coach',hist]);W(200)
            def type_(q):pg.fill('#pq',q);W(25);return ev(ROWS),ev(VAR)
            # ---- the 50 cases (on a clean account the first 12), in the rows as shown
            ev("pickS('now')");W(350);browse=ev(ROWS);heads=ev("[...document.querySelectorAll('#pl .pkh')].map(e=>e.innerText)");EL=set(ev("PD.filter(x=>!exRetired(x.n)&&!emHidden(x.n)).map(x=>x.n)"));seen={}
            for c in CASES if hist else CASES[:12]:
                L,V=type_(c['q']);seen[c['id']]=L
                if c.get('browse'):bad=[] if L==browse and ev("[...document.querySelectorAll('#pl .pkh')].map(e=>e.innerText)")==heads else ['browse order changed']
                else:bad=judge(c,L,V,seen,EL)
                if c.get('add') and not ev("!!document.querySelector('.pkadd')"):bad.append('no way to add it')
                if c.get('target') and ev("exId('Dumbbell Incline Row')")!=c['target']:bad.append('id')
                chk(K+c['id']+' '+c['q'].strip(),not bad,bad)
            chk(K+'every name asserted by Q01 to Q12 is offered here',{'Dumbbell Incline Row','Single Arm Dumbbell Row'}<=EL)
            type_('')
            # ---- library: the same twelve
            ev("shClose();go('lib')");W(250);bad=[];S={}
            for c in CASES[:12]:
                pg.fill('#lq',c['q']);W(25);L=ev("[...document.querySelectorAll('#ll .xr,#ll .lgc')].map(e=>e.dataset.n)");S[c['id']]=L;bad+=[(c['id'],x) for x in judge({k:v for k,v in c.items() if k!='v'},L,{},S,{'Dumbbell Incline Row','Single Arm Dumbbell Row'})]
            chk(K+'L1 Exercise Library: Q01 to Q12',not bad,bad);ev("LQ=''")
            if not hist:chk(K+'Z no page errors',not errs,errs);ctx.close();continue
            # ---- library: favorites, sorting, categories, archive
            q=lambda t:ev("t=>{LQ=t;const r=libF().map(x=>x.n);LQ='';return r}",t)
            chk(K+'L2 the exact name leads although others are favorites and used more',q('romanian deadlift')[0]=='Romanian Deadlift' and q('lateral raise')[0]=='Lateral Raise',q('lateral raise'))
            z=ev("(()=>{LQ='bench press';LS='az';const a=libF().map(x=>exN(x.n));LQ='';LS='use';const r=a.slice(1);return[a[0],r.length>1,r.join()==[...r].sort((x,y)=>x.localeCompare(y)).join()]})()");chk(K+'L3 sorted A to Z: the exact name first, the other matches by name',z==['Bench Press',True,True],z)
            z=ev("(()=>{const o=libF().map(x=>x.n);LC='legs';LQ='press';const a=libF();LC='all';LQ='';return[a.length>0&&a.every(x=>EC(x.n)=='legs'),JSON.stringify(o)==JSON.stringify(libF().map(x=>x.n))]})()");chk(K+'L4 the category filter still applies; an empty search is the list as before',z==[True,True],z)
            z=ev("(()=>{pref.arch=['Pendlay Row'];LQ='pendlay';const a=libF().map(x=>x.n);LA='arc';const r=libF().map(x=>x.n);LA='act';LQ='';pickS('now');PQ='pendlay';const k=pkL({F:'all',M:'',E:''}).map(x=>x.n);PQ='';shClose();pref.arch=[];LQ='pendlay';const c=libF().map(x=>x.n);LQ='';return[a.length,r,k.length,c]})()");chk(K+'L5 an archived exercise is found only in the archive, and again after restoring',z==[0,['Pendlay Row'],0,['Pendlay Row']],z)
            chk(K+'L6 removed and retired names never come back',ev("['banded lateral hold','bent press','barbell guillotine bench press'].every(t=>{LQ=t;const a=libF();LQ='';return!a.some(x=>exRetired(x.n))})"))
            # ---- picker: filters, headings, new exercise rows, variations
            ev("go('client','%s')"%cid);W(150);ev("pickS('now')");W(350);L,V=type_('row')
            chk(K+'P1 with a text the list is one ranking, not split by favorites and category',ev("[...document.querySelectorAll('#pl .pkh')].length")==1 and L[0]=='Cable Row',L[:5])
            z=ev("(()=>{PQ='press';const o={};for(const x of PD)if(x.e)o[x.e]=1;return Object.keys(o).every(e=>pkL({F:'all',M:'',E:e}).every(x=>okEq(x.n,e)))&&pkL({F:'legs',M:'',E:''}).every(x=>x.c=='legs')&&pkL({F:'fav',M:'',E:''}).every(x=>isF(x.n))})()");chk(K+'P2 category and equipment filters combine with the text',z)
            z=ev("(()=>{const e=eqOf('Reverse Fly'),o=['cable','machine','dumbbell'].filter(x=>x!=e),f=E=>pkL({F:'all',M:'',E}).some(x=>x.n=='Reverse Fly');PQ=o[0]+' reverse fly';const a=f(''),b=f(e);PQ='reverse fly';const c=f(e);PQ='';return[a,b,c]})()");chk(K+'P3 a variation that contradicts the equipment filter is not a match',z==[True,False,True],z)
            # ---- review of PR 47, 1: the equipment filter also finds the variations made with that equipment, and nothing else (Reverse Fly itself is a dumbbell exercise, so there no variation has to be chosen)
            fe=lambda q,E:ev("([q,E])=>{PQ=q;const r=pkL({F:'all',M:'',E}).map(x=>[x.n,PKH.get(x.n).v]);PQ='';return r}",[q,E])
            z=[fe(q,E) for q,E in[('cable reverse fly','cable'),('machine reverse fly','machine'),('dumbbell reverse fly','dumbbell'),('reverse fly','cable'),('reverse fly','machine')]];chk(K+'F1 a variation is found under the filter of its own equipment, and is the one offered',all(['Reverse Fly',v] in r for r,v in zip(z,['cable','machine','','cable','machine'])),z)
            z=[[q,E,r] for q,E in[('cable reverse fly','machine'),('cable reverse fly','dumbbell'),('machine reverse fly','cable'),('dumbbell reverse fly','cable'),('reverse fly','barbell'),('reverse fly','kettlebells'),('reverse fly','bands')] for r in[fe(q,E)] if any(x[0]=='Reverse Fly' for x in r)];chk(K+'F2 a variation with other equipment than the filter stays out',z==[],z)
            z=[fe('shrug',E) for E in['barbell','dumbbell','cable']];chk(K+'F3 Shrug: Barbell and Dumbbell only under their own filter',['Shrug','barbell'] in z[0] and ['Shrug','dumbbell'] in z[1] and not any(x[0]=='Shrug' for x in z[2]),z)
            z=ev("(()=>{const bad=[];for(const E of new Set(PD.map(x=>x.e)))if(E)for(const q of['fly','row','press','squat','curl','shrug','bench']){PQ=q;for(const x of pkL({F:'all',M:'',E}))if(!okEq(x.n,E))bad.push([q,E,x.n])}PQ='';const o=E=>pkL({F:'all',M:'',E}).every(x=>x.e==E);return[bad,o('cable'),o('dumbbell')]})()");chk(K+'F4 every filter with seven words: only that equipment or a variation of it; without a text the filter is as before',z==[[],True,True],z)
            z=ev("(()=>{const S=s=>JSON.stringify(s);PQ='cable reverse fly';PE='cable';pkDraw();const r=[...document.querySelectorAll('#pl .pkr')].find(e=>e.dataset.n=='Reverse Fly');if(!r)return'no row';const t=r.innerText.includes('Variation: Cable');pkTap(r);const v=pkVar('Reverse Fly').v;pkTap([...document.querySelectorAll('#pl .pkr')].find(e=>e.dataset.n=='Reverse Fly'));PE='';PQ='';g('pq').value='';pkDraw();return[t,v,PSEL.length]})()");chk(K+'F5 the filtered row names the Cable variation and selecting it takes that variation',z==[True,'cable',0],z)
            # ---- review of PR 47, 2: High Cable Row is Cable Row, High (decision of the owner); nothing is merged or renamed by a search
            z=ev("""cid=>{const f=q=>{PQ=q;const r=pkL({F:'all',M:'',E:''}).map(x=>[x.n,PKH.get(x.n).v]);PQ='';return r},H='High Cable Row',o={},snap=()=>JSON.stringify([db,pref]),a=snap(),id=[exId(H),exId('Cable Row')];
              o.first=['high cable row','High Cable Row','cable row high'].map(q=>f(q)[0]);o.gone=['high cable row','cable row','row','high cable ro'].some(q=>f(q).some(x=>x[0]==H));LQ='high cable row';o.lib=libF().map(x=>x.n).filter(n=>n==H||n=='Cable Row');LQ='';
              o.same=a==snap()&&JSON.stringify(id)==JSON.stringify([exId(H),exId('Cable Row')]);
              const s=S_('h5'),n0=s.ex.length;s.ex.push({n:H,s:'1',r:'8',w:'40',sl:[{r:'8',w:'40',d:true}]});USN=null;const b=snap();shClose();pickS('now');const r=f('high cable row');o.logged=r.slice(0,2);LQ='high cable row';o.lib2=libF().map(x=>x.n).slice(0,2);LQ='';STC=cid;STQ='high cable row';strL();o.str=STR_.map(x=>x[0]).includes(H);STQ='';
              o.kept=b==snap()&&s.ex[n0].n==H&&JSON.stringify(id)==JSON.stringify([exId(H),exId('Cable Row')]);s.ex.pop();USN=null;shClose();pickS('now');
              pref.fav.push(H);PD.some(x=>x.n==H)&&(o.fav=f('high cable row').slice(0,2).map(x=>x[0]));pref.fav.pop();return o}""",cid);
            chk(K+'H1 Cable Row with High comes first; the separate entry nobody logged is not offered beside it',z['first']==[['Cable Row','high']]*3 and not z['gone'] and z['lib']==['Cable Row'],z)
            chk(K+'H2 a logged High Cable Row stays findable, right after Cable Row, High: picker, Library and its own chart',z['logged']==[['Cable Row','high'],['High Cable Row','']] and z['lib2']==['Cable Row','High Cable Row'] and z['str'],z)
            chk(K+'H3 no record, name, id or preference changed; a favorite is not hidden',z['same'] and z['kept'] and z.get('fav',['Cable Row','High Cable Row'])==['Cable Row','High Cable Row'],z);W(350)
            nw=lambda t:(type_(t),ev("document.querySelectorAll('.pkadd').length"))[1]
            z=[nw(t) for t in['db row','Dumbbell Incline Row','cg bench','lawn mower','incline','my own thing']];chk(K+'P4 no "new exercise" row for a known name, other name or variation; still there for others',z==[0,0,0,0,1,1],z)
            pg.locator('#pfb button').click();W(350);pg.locator('.pkfm[data-k=E]').click();W(80);pg.locator('.pkfo').get_by_text('Cable',exact=True).click();W(80);pg.locator('.axpf button.p').click();W(400);L,V=type_('row');chk(K+'P5 the equipment filter from the sheet with a text',len(L)>0 and all(ev("n=>okEq(n,'cable')",n) for n in L) and ev("document.querySelectorAll('#pfc .chp').length")==1,L);pg.locator('#pfc .chp').click();W(80)
            tap=lambda n:pg.locator('#pl .pkr[data-n="%s"] .pki'%n).click();type_('cg bench')
            chk(K+'V1 the row says which variation was found','Variation: Close Grip' in pg.locator('#pl .pkr[data-n="Bench Press"]').inner_text())
            tap('Bench Press');type_('adductor hold');tap('Adductor Machine');type_('captains chair');tap("Captain's Chair Leg Raise");type_('paused bench');type_('');type_('bench')
            chk(K+'V2 later searches and clearing keep what was selected',ev("[PSEL.length,PSV['Bench Press'],PSV['Adductor Machine'],PSV[\"Captain's Chair Leg Raise\"]||'']")==[3,'close-grip','c-isometric-hold',''])
            pg.locator('#pkft button').first.click();W(150);z=ev("[...document.querySelectorAll('.pkrw')].map(e=>[e.dataset.n,(e.querySelector('select')||{value:''}).value])");chk(K+'V3 the review shows the variations and lets them be changed',z==[['Bench Press','close-grip'],['Adductor Machine','c-isometric-hold'],["Captain's Chair Leg Raise",'']],z)
            pg.select_option('.pkrw[data-n="Bench Press"] select','wide-grip');old=ev("JSON.stringify(db.clients.map(c=>c.sessions.filter(s=>s.id!='now')))");pg.locator('#pkft button.p').click();W(400)
            z=ev("S_('now').ex.slice(-3).map(e=>[e.n,e.v||''])");chk(K+'V4 the workout gets the exercise and the confirmed variation; earlier workouts are unchanged',z==[['Bench Press','wide-grip'],['Adductor Machine','c-isometric-hold'],["Captain's Chair Leg Raise",'']] and old==ev("JSON.stringify(db.clients.map(c=>c.sessions.filter(s=>s.id!='now')))"),z)
            ev("repl('now',0)");W(350);type_('wide grip lat pulldown');tap('Lat Pulldown');W(300);z=ev("[S_('now').ex[0].n,S_('now').ex[0].v]");chk(K+'V5 Replace is one tap and takes the variation that was named',z==['Lat Pulldown','wide'],z)
            z=ev("(()=>{const f=q=>{PQ=q;pkL({F:'all',M:'',E:''});return(PKH.get('Bench Press')||{}).v};return[f('grip bench'),f('bench'),f('pasued bench'),f('close bench'),f('paus bench')]})()");chk(K+'V6 no variation is chosen for a broad, begun or misspelled text',z==['','','','close-grip',''],z)
            z=ev("(()=>{pref.vx={...(pref.vx||{}),[vKeyOf('Squat')]:[{id:'c-zercher',l:'Zercher'}]};PQ='zercher squat';pkL({F:'all',M:'',E:''});const a=(PKH.get('Squat')||{}).v;pref.vx={};pkL({F:'all',M:'',E:''});return[a,PKH.has('Squat')]})()");chk(K+'V7 a coach\'s own variation is found at once and gone once removed',z==['c-zercher',False],z)
            # ---- program builder
            ev("()=>{db.tpl.push({id:'t1',name:'P',pg:1,days:[{id:'d1',name:'Day 1',ex:[]}]});PQ=''}");src=ev("pgPick.toString()");chk(K+'G1 the program builder uses the same picker','pickS(' in src)
            z=ev("(()=>{const d={ex:[]},o=pgDay;pgDay=()=>d;pickS('pg');PGX=1;PQ='paused bench';pkDraw();const e=[...document.querySelectorAll('#pl .pkr')].find(e=>e.dataset.n=='Bench Press');pkTap(e);pkAdd();pgDay=o;return d.ex.map(e=>[e.n,e.v])})()");chk(K+'G2 a program day gets the exercise with its variation',z==[['Bench Press','paused']],z);W(300);ev("while(SH.length)shClose()");W(200)
            # ---- strength progression
            ev("STC='%s';STO='use'"%cid);sr=lambda t:ev("t=>{STQ=t;const C=db.clients.find(x=>x.id==STC);const d=document.createElement('div');d.innerHTML=strL();return STR_.map(x=>[vsN(x[0]),vsV(x[0])])}",t)
            allk=sr('');chk(K+'S1 only the chart series of this client, in the same order without a text',ev("JSON.stringify(anEx(db.clients.find(x=>x.id==STC)).map(x=>x[0]))==JSON.stringify(STR_.map(x=>x[0]))"))
            z=sr('db row');chk(K+'S2 db row finds the logged dumbbell row and nothing never logged',z==[['Single Arm Dumbbell Row','']],z)
            z=[sr('paused bench'),sr('bench press')];chk(K+'S3 a variation finds its own series only; the name finds both',z[0]==[['Bench Press','paused']] and z[1][:2]==[['Bench Press',''],['Bench Press','paused']] and all(x in allk for y in z for x in y),z)
            if who=='coach':
                z=ev("(()=>{db.clients.push({id:'c2',name:'Bo Test',sessions:[{id:'z',date:'2026-01-02',fin:1,ex:[{n:'Zottman Curl',s:'1',r:'5',w:'9',sl:[{r:'5',w:'9',d:true}]}]}],bw:[],ap:[]});USN=null;STQ='zottman';strL();const a=STR_.length;STC='c2';strL();const b=STR_.length;db.clients.pop();USN=null;return[a,b]})()");chk(K+'S4 another client\'s exercises are not offered',z==[0,1],z)
                # ---- program import and merge
                z=ev("(()=>{const f=t=>{PIQ=t;piFindL(0);return window._piL.slice()};const a=f('db row').slice(0,5),b=f('dumbell incline row')[0],m=['Chest Supported Row','db row','dumbell incline row'].map(x=>JSON.stringify(piMatch(x)));f('db row');return[a.includes('Dumbbell Incline Row'),b,m.join()==['Chest Supported Row','db row','dumbell incline row'].map(x=>JSON.stringify(piMatch(x))).join(),!piMatch('dumbell incline row').ok]})()");chk(K+'I1 import: the manual search is smart, the automatic matching does not use it',z==[True,'Dumbbell Incline Row',True,True],z)
                z=ev("(()=>{const m=JSON.stringify([pref,db]);const a=emTargets('Machine Row','db row'),t=emTargets('Machine Row','dumbbbell rwoo'),e=emTargets('Machine Row','cable row')[0];EMSQ='bb row';const s=(emSourceList(),EMSL.slice());EMSQ='';return[a.slice(0,3).includes('Dumbbell Incline Row'),t.length,e,s.includes('Bent Over Row')&&!s.includes('Dumbbell Incline Row'),m==JSON.stringify([pref,db])]})()");chk(K+'M1 merge: destination and source search understand short words, correct no spelling and write nothing; sources are recorded names only',z==[True,0,'Cable Row',True,True],z)
            # ---- the index follows changes
            z=ev("(()=>{const f=q=>{pickS('now');PQ=q;const r=pkL({F:'all',M:'',E:''}).map(x=>x.n);shClose();return r};const o=[f('foo bar')[0]];const id=Object.keys(pref.cx).find(k=>pref.cx[k].name=='Foo Bar');cxOpen('',id);CXF.aliasT='Quux Thing';cxSave();while(SH.length)shClose();o.push(f('quux')[0]||'');cxDel(id);const y=[...document.querySelectorAll('button')].find(b=>b.innerText=='Delete');y.click();while(SH.length)shClose();o.push(f('foo bar').length,f('quux').length);return o})()");chk(K+'C1 a custom exercise is found, its new other name too, and both are gone after deleting it',z==['Foo Bar','Foo Bar',0,0],z)
            z=ev("(()=>{const f=q=>{LQ=q;const r=libF().map(x=>x.n);LQ='';return r},s=S_('now');const a=f('wobble');s.ex.push({n:'Wobble Lift',s:'1',r:'1',w:'1'});USN=null;const b=f('wobble');pref.alias={...(pref.alias||{}),'Giggle Lift':'Wobble Lift'};const c=f('giggle');const p={...pref.alias};delete p['Giggle Lift'];pref.alias=p;const d=f('giggle');s.ex.pop();USN=null;return[a,b,c,d,f('wobble')]})()");chk(K+'C2 a newly logged name, a rename and its undo',z==[[],['Wobble Lift'],['Wobble Lift'],[],[]],z)
            # ---- nothing is stored
            ev("go('client','%s')"%cid);W(300);net=[];pg.on('request',lambda r:net.append(r.method+' '+r.url) if r.method!='GET' or 'supabase' in r.url else None);ev("()=>{window._w=0;const o=Storage.prototype.setItem;Storage.prototype.setItem=function(){window._w++;return o.apply(this,arguments)}}");ev("pickS('now')");W(350);a=ev(ALL)
            for t in['d','db','db ','db r','db row','db ro','inclne','paused bench','','!!!','é–—','a'*400,'press '*60,'<b>"\'`','row']:type_(t)
            ev("shClose();go('lib')");W(200)
            for t in['db row','cg bench','']:pg.fill('#lq',t);W(25)
            z=[a==ev(ALL),ev('window._w'),net];chk(K+'N1 searching changes no data, no preference and no stored value, writes nothing and calls nothing',z==[True,0,[]],z)
            # ---- review of PR 47, 3: any name can be logged, saved as own exercise and typed; built-in property names of the language are only words
            ev("go('client','%s')"%cid);W(150)
            z=ev("""async()=>{const bad=[],N=['Constructor Curl','Constructor','constructor','toString','valueOf','__proto__','hasOwnProperty','hasOwnProperty Press','isPrototypeOf Row','propertyIsEnumerable','to locale string','__defineGetter__','prototype','__proto__ Row','null','undefined','NaN','0','length','name','Curl (constructor)','<b>x</b> "q" \\'s','a|b/c\\\\d','.*+?^${}()[]','Übung É','深蹲','🏋️ Lift','x'.repeat(300)];
              const s=S_('now'),keep=s.ex.slice(),T=(w,f)=>{try{const r=f();if(r!==true)bad.push([w,JSON.stringify(r)])}catch(e){bad.push([w,String(e)])}},has=(L,n)=>L.includes(n)||L.slice(0,4);
              const cl=db.clients.find(c=>c.sessions.some(x=>x.id=='now'));N.forEach((n,i)=>s.ex.push({n,s:'1',r:'5',w:'50',sl:[{r:'5',w:'50',d:true}]}));cl.sessions.push({id:'odd',date:'2026-01-05',fin:1,ex:N.map(n=>({n,s:'1',r:'5',w:'50',sl:[{r:'5',w:'50',d:true}]}))});USN=null;MUC.clear();XSK='';
              T('open',()=>{pickS('now');return true});const f={F:'all',M:'',E:''},P=q=>{PQ=q;return pkL(f).map(x=>x.n)},Lb=q=>{LQ=q;return libF().map(x=>x.n)},St=q=>{STC=cl.id;STQ=q;strL();return STR_.map(x=>vsN(x[0]))};
              for(const n of N){const w=xsW(n).length>0;T('picker '+n,()=>!w||has(P(n),n));T('rows '+n,()=>{PQ=n;pkDraw();return true});T('library '+n,()=>!w||has(Lb(n),n));T('strength '+n,()=>!w||has(St(n),n));T('begun '+n,()=>{for(let i=1;i<=Math.min(n.length,12);i++)P(n.slice(0,i));return true});
                T('variation '+n,()=>JSON.stringify(vOpts(n))=='[]'&&pkVar(n).v===undefined||pkVar(n));T('filter '+n,()=>{for(const E of['cable','dumbbell','body only']){PQ=n;pkL({F:'all',M:'',E})}return true})}
              for(const [q,n] of[['curl','Bicep Curl'],['db row','Single Arm Dumbbell Row'],['bench press','Bench Press'],['romanian deadlift','Romanian Deadlift']]){T('others: picker '+q,()=>has(P(q),n));T('others: library '+q,()=>has(Lb(q),n));T('others: strength '+q,()=>has(St(q),n))}
              if(typeof piLib=='function'&&typeof emTargets=='function')for(const n of N){T('import '+n,()=>{PIQ=n;piFindL(0);return !xsW(n).length||has(window._piL.map(exKey),exKey(n))});T('merge from '+n,()=>{EMSQ=n;emSourceList();return !xsW(n).length||has(EMSL,n)});T('merge into '+n,()=>{const r=emTargets('Squat',n);return Array.isArray(r)});T('merge of '+n,()=>Array.isArray(emTargets(n,'squat')))}
              PQ=LQ=STQ='';if(typeof EMSQ!='undefined')EMSQ='';let r=7;const rnd=k=>(r=(r*16807)%2147483647)%k,AL=[...'abcrow dbx-/\\'"(){}[].*+?\\\\^$|<>&0123456789éß_é🏋\\u0000\\u200d\\t',' constructor ',' __proto__ ',' toString ',' db ',' row '];
              const Z=Array.from({length:150},()=>Array.from({length:1+rnd(14)},()=>AL[rnd(AL.length)]).join(''));Z.forEach((q,i)=>{T('random text '+JSON.stringify(q),()=>{P(q);Lb(q);St(q);return true});});
              Z.slice(0,60).forEach(n=>s.ex.push({n,s:'1',r:'5',w:'5'}));USN=null;MUC.clear();T('random names',()=>{while(SH.length)shClose();pickS('now');['row','curl','constructor','db row','zzz'].forEach(q=>{P(q);Lb(q)});return has(P('bench press'),'Bench Press')});
              PQ=LQ=STQ='';while(SH.length)shClose();s.ex=keep;cl.sessions=cl.sessions.filter(x=>x.id!='odd');USN=null;MUC.clear();return[bad.length,bad.slice(0,12),({}).polluted===undefined&&Object.keys(Object.prototype).length==0]}""")
            chk(K+'X1 28 unusual logged names (Constructor Curl, constructor, __proto__, other scripts, symbols) and 150 random texts work in every search; other names stay findable',z==[0,[],True],z)
            z=ev("""(()=>{const o=[];for(const n of['Constructor Curl','constructor','toString','valueOf']){cxOpen(n);const e=cxSave();while(SH.length)shClose();const id=Object.keys(pref.cx).find(k=>pref.cx[k].name==n);pickS('now');PQ=n;const L=pkL({F:'all',M:'',E:''}).map(x=>x.n);PQ='curl';const c=pkL({F:'all',M:'',E:''}).some(x=>x.n=='Bicep Curl');PQ='';shClose();LQ=n;const l=libF().map(x=>x.n);LQ='';o.push([n,!!id,L[0],l.includes(n)||l.length,c]);if(id){pref.cx[id].del=1}}const d={...pref.cx};for(const k in d)if(d[k].del)delete d[k];pref.cx=d;return o})()""")
            chk(K+'X2 the same names saved as own exercises are found first and disturb no other search',all(r[1] and r[2]==r[0] and r[4] for r in z),z)
            # ---- names find themselves
            z=ev("(()=>{pickS('now');const bad=[];for(const x of PD){if(exRetired(x.n)||emHidden(x.n))continue;PQ=x.n;const L=pkL({F:'all',M:'',E:''}).slice(0,5);const sv=XSP.get(exKey(x.n));if(!L.some(y=>exKey(exN(y.n))==exKey(exN(x.n)))&&!(sv&&exKey(L[0].n)==exKey(sv[0])&&(PKH.get(L[0].n)||{}).v==sv[1]))bad.push([x.n,L.map(y=>y.n)])}PQ='';shClose();return[PD.length,bad]})()");chk(K+'N2 every offered exercise is found by its own full name, in the first five, or as the variation it was decided to be, in first place',z[1]==[] and z[0]>80,z)
            # ---- speed
            cd=ctx.new_cdp_session(pg);cd.send('Emulation.setCPUThrottlingRate',{'rate':4});ev("go('client','%s')"%cid);W(300);ev("pickS('now');XSD=new Map");W(600)
            z=ev("""()=>{const now=()=>performance.now(),Q=['d','db','db r','db ro','db row','incline db row','inclne dumbell row','paused bench','press','pull','sl rdl','bnech','lat pulldown machine','zzqvx nonsense'],f={F:'all',M:'',E:''};
              PQ='db row';let t=now();pkL(f);const cold=now()-t,T=[];for(let k=0;k<8;k++)for(const q of Q){PQ=q;t=now();pkL(f);T.push(now()-t)}T.sort((a,b)=>a-b);const U=[];for(const q of [...Q,...Q]){g('pq').value=q;t=now();pkf();document.body.offsetHeight;U.push(now()-t)}U.sort((a,b)=>a-b);
              const p=(A,x)=>Math.round(A[Math.floor(A.length*x)]*10)/10;return{n:PD.length,cold:Math.round(cold),p50:p(T,.5),p95:p(T,.95),draw50:p(U,.5),draw95:p(U,.95)}}""")
            print('   speed, CPU slowed 4 times:',who,json.dumps(z));chk(K+'T1 warm search p95 at most 50 ms with the CPU slowed 4 times',z['p95']<=50,z);chk(K+'T2 first search, index not prepared, under 1.5 s',z['cold']<1500,z)
            chk(K+'Z no page errors',not errs,errs);ctx.close()
    b.close()
srv.shutdown();sys.exit(chk.done())
