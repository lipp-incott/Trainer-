"""Exercise Library 1.1: canonical names, migration preview/apply/rollback, the 30 additions, tracking types,
media absence and failure, coach + solo client + coached client. Mocked Supabase only."""
import sys,json,re
from p20_common import *
srv,B=serve();chk=Checks()
ROOTD=HERE.parent/'data'
CAT=json.loads((ROOTD/'exercise-catalog.json').read_text(encoding='utf-8'))
# Library 1.2 supersedes part of 1.1 (owner decisions): 5 of the 30 additions became aliases of existing entries, and 23 definitions were added.
CAT12=json.loads((ROOTD/'exercise-catalog-1.2.json').read_text(encoding='utf-8'));ADD12={a['name'] for a in CAT12['additions']}
CAT['merges']=CAT12['merges']  # the owner's 1.2 decisions replace the 1.1 merge table
CAT['additions_all']=CAT['additions'];CAT['additions']=[a for a in CAT['additions_all'] if a['name'] in ADD12];N181=[l.strip() for l in (ROOTD/'names-in-use-181.txt').read_text(encoding='utf-8').split('\n') if l.strip()]
TC="()=>{window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='A');if(!c){c={id:'A',name:'Ann',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c}}"
# realistic data: names stored the way the app stores them (title case through norm), plus odd spellings from old imports
SEED="""()=>{const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});
const S=(id,d,names)=>({id,date:D(d),name:'W',fin:true,ex:names.map((n,i)=>({n,s:'3',r:'5',w:String(100+i),note:'',sl:[st(100+i,5),st(100+i,5)]}))});
const A={id:'A',name:'Ann',goal:'',inj:'',bw:[],gd:3,sessions:[S('a1',40,['Hb Squat','Squat','Barbell Squat','Pullup','Leg Raise']),S('a2',30,['HB SQUAT','PULLUP','Knee Raise','Squat Band','Dips']),S('a3',20,['Shoulder Press','Incline','Chin Ups','Pull','Curl Up']),S('a4',10,['Squat','Pull Up','Lat Pulldown Wide','Lat Pulldown','Tricep'])],
 prg:{id:'p1',name:'Block',start:D(14),days:[{id:'d1',name:'A',ex:[{id:'x1',n:'Leg Curl',s:'3',r:'10',w:''},{id:'x2',n:'Incline Press',s:'3',r:'8',w:''}]}]},
 pgh:[{id:'p0',name:'Old block',start:D(90),days:[{id:'d0',name:'A',ex:[{id:'x0',n:'Hb Squat',s:'5',r:'5',w:''}]}]}],
 tm:[{id:'t1',n:'Hb Squat',w:315,d:D(25)}],ins:{'dec|hb squat':{s:'dismissed',sig:D(30),d:D(29)}}};
const Bc={id:'B',name:'Ben',goal:'',inj:'',bw:[],gd:2,sessions:[S('b1',12,['Dumbbell Row','Single Arm Dumbbell Row','Lying Leg Curl','Leg Curl']),S('b2',5,['Low Row','Deltoid Fly','Ab Roller'])]};
db.clients=[A,Bc];db.tpl=[{name:'T1',ex:[{n:'Low Row',s:'3',r:'10',w:''},{n:'Deltoid Fly',s:'3',r:'12',w:''}]}];
pref.alias={'Tricep':'Tricep Pushdown'};pref.fav=['Hb Squat','Bench'];pref.arch=['Calf Extension'];pref.rest={'Hb Squat':{w:150}};pref.xt={'Pullup':'bw'};delete pref.exmig;
try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}applyAlias();sv();R()}"""
READY=[m for m in CAT['merges'] if m['status']=='ready'];HOLD=[m for m in CAT['merges'] if m['status']=='hold']
def key(n):  # independent reference implementation of the canonical key
    n=re.sub(r'[^\x20-\x7e]','',str(n)).lower();n=re.sub(r'[-_/.,]+',' ',n);n=re.sub(r'\s+',' ',n).strip()
    for a,b in [(r'\bdb\b','dumbbell'),(r'\bkb\b','kettlebell'),(r'\bbb\b','barbell'),(r'\brdl\b','romanian deadlift'),(r'\b(pull|push|chin|sit)ups?\b',r'\1 up'),(r'^ssb$','ssb squat'),
                (r'(squat|lunge|jump|curl|raise|row|fly|pull|up|hyper|dip|shell|extension|kickback|deadlift|hold|carry|walk|pushdown)s$',r'\1'),(r'(crunch|press)es$',r'\1')]:n=re.sub(a,b,n)
    return n
def names_of(dbj):
    o=[]
    def w(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if k=='ex' and isinstance(v,list):o.extend(e.get('n') for e in v if isinstance(e,dict))
                else:w(v)
        elif isinstance(x,list):
            for y in x:w(y)
    w(dbj);return o
def strip_stamps(dbj):
    def w(x):
        if isinstance(x,dict):return {k:w(v) for k,v in x.items() if k not in('mg','v')}
        if isinstance(x,list):return [w(y) for y in x]
        return x
    return w(dbj)
def strip_names(dbj):
    def w(x):
        if isinstance(x,dict):return {k:(None if k=='n' else w(v)) for k,v in x.items()}
        if isinstance(x,list):return [w(y) for y in x]
        return x
    return w(dbj)
def run(b,kind):
    ctx,pg,errs=open_app(b,B,kind);K=kind+': ';ev=pg.evaluate;ev(TC)
    req=[];pg.on('request',lambda r:req.append(r.url))
    # ===== canonical names (all apps) =====
    groups=[['Pull Up','pull up','PULL UP','  pull   up ','Pull-Up','Pullup','pull ups','Pull-ups','PULLUPS'],['Dumbbell Row','db row','DB Rows','dumbbell  rows'],['Romanian Deadlift','RDL','rdl'],['Kettlebell Swing','KB swing','kb Swing'],['Dip','dips','DIPS'],['Clamshells','clamshell','Clamshell'],['Chin Up','chin ups','Chin-Ups','chinups'],['Neutral Grip Pull Up','neutral grip pull ups','Neutral-Grip Pullups']]
    for g in groups:
        ks=ev("(a)=>a.map(exKey)",g);chk(K+'K1 one key for: '+' | '.join(g),len(set(ks))==1 and ks[0]==key(g[0]),ks)
    distinct=[['Squat','Squat Band','Hb Squat','Pause Squat'],['Leg Raise','Knee Raise','Hanging Leg Raise'],['Lat Pulldown','Lat Pulldown Wide'],['Cable Row','High Cable Row'],['Dumbbell Row','Single Arm Dumbbell Row'],['Leg Curl','Lying Leg Curl','Seated Leg Curl'],['Bench Press','Paused Bench Press'],['Tricep Pushdown','Single Arm Tricep Pushdown']]
    for g in distinct:
        ks=ev("(a)=>a.map(exKey)",g);chk(K+'K2 variations keep separate keys: '+' | '.join(g),len(set(ks))==len(g),ks)
    sample=N181+[a['name'] for a in CAT['additions']]+[x for a in CAT['additions'] for x in a['aliases']]+['  Hb  SQUAT ','Pull-Ups','DB Rows','Chin-Ups','KB swing','RDL']
    got=ev("(a)=>a.map(exKey)",sample);bad=[(n,g,key(n)) for n,g in zip(sample,got) if g!=key(n)]
    chk(K+'K3 app key matches the independent reference for %d names'%len(sample),not bad,bad[:5])
    chk(K+'K4 performance grouping (Phase 21) is unchanged: plural/case variants are not silently combined in analytics',ev("pfKey('Pull Ups')!=pfKey('Pull Up')&&pfKey('PULL UP')==pfKey('pull up')"))
    k181={key(n):n for n in N181};col=[(a['name'],x) for a in CAT['additions'] for x in [a['name']]+a['aliases'] if key(x) in k181]
    chk(K+'K5 no catalog name or alias collides with any of the 181 names in use',not col,col)
    chk(K+'K6 a new entry takes the catalog spelling: "neutral grip pullups" -> Neutral Grip Pull Up, "ski erg" -> SkiErg, "tke" -> Banded Terminal Knee Extension',ev("[norm('neutral grip pullups'),norm('ski erg'),norm('tke')].join('|')")=='Neutral Grip Pull Up|SkiErg|Banded Terminal Knee Extension')
    ev("()=>{const c=TC();c.sessions=[{id:'h1',date:ymd(new Date()),fin:true,ex:[{n:'Trx Row',s:'3',r:'8',w:''}]}];USN=null}")
    chk(K+'K7 a name already in history is never moved to the catalog spelling ("Trx Row" stays)',ev("norm('trx row')")=='Trx Row')
    ev("()=>{TC().sessions=[];USN=null}")
    # ===== the 30 additions =====
    A30=[a['name'] for a in CAT['additions']]
    MOVED=[a for a in CAT['additions_all'] if a['name'] not in ADD12]
    chk(K+'N0 the 5 additions Library 1.2 turned into aliases (owner/review decisions) still resolve by name to their existing entry',len(MOVED)==5 and all(ev("(n)=>norm(n)",a['name'])!=a['name'] or ev("(n)=>lxFind(n)",a['name'])<876 for a in MOVED),[a['name'] for a in MOVED])
    chk(K+'N1 all 1.1 additions that 1.2 still defines are in the library as definitions (index after the original 876)',ev("(a)=>a.every(n=>{const i=lxFind(n);return i!=null&&i>=LXN0&&LX[i][0]==n})",A30) and ev("LXN0")==876 and ev("LX.length")==876+len(CAT12['additions']))
    ev("()=>{const c=TC();c.sessions=[{id:'w1',date:td(),name:'Today',ex:[]}];view={t:'client',id:c.id,tab:'train',open:'w1'};sv();R();pickS('w1','',null)}");pg.wait_for_timeout(300)
    pd=ev("PD.map(x=>x.n)")
    chk(K+'N2 all 30 are in the add-exercise picker with no logged workout ([1.4.4] except the one that is now a variation)',[n for n in A30 if n not in pd]==['Single Arm Tricep Pushdown'],[n for n in A30 if n not in pd])
    chk(K+'N3 picker search finds them ("copenh", "ski", "nordic")',all(ev("(q)=>{PQ=q;return pkl()}",q).count(t)>=1 for q,t in [('copenh','Copenhagen Plank'),('ski','SkiErg'),('nordic','Natural Glute Ham Raise')]))
    ev("PQ='';addX('Copenhagen Plank')");pg.wait_for_timeout(200)
    chk(K+'N4 selecting one adds it to the workout under its catalog name',ev("S_('w1').ex.map(e=>e.n).join('|')")=='Copenhagen Plank')
    ev("shClose()")
    tr=ev("(a)=>a.map(n=>xtOf(n))",A30);want=[a['track'] for a in CAT['additions']]
    chk(K+'T1 tracking type comes from the catalog for all 30 (not name guessing)',tr==want,[(n,t,w) for n,t,w in zip(A30,tr,want) if t!=w])
    g=ev("(a)=>a.map(n=>xtGuess(n))",A30);diff=[(n,x,w) for n,x,w in zip(A30,g,want) if x!=w]
    chk(K+'T2 %d of 30 would be wrong with name guessing alone (shows the catalog matters)'%len(diff),len(diff)>=5,diff)
    chk(K+'T3 time, distance and bodyweight formats: Dead Hang 45s @16, SkiErg 500m in 2:00, Cossack Squat BW×8',ev("fmtSet('Dead Hang',{r:'45',w:'16'})+'|'+fmtSet('SkiErg',{r:'500',w:'2:00'})+'|'+fmtSet('Cossack Squat',{r:'8',w:''})")=='45s @16|500m in 2:00|BW×8')
    ev("xtSet('Dead Hang','w')");a1=ev("xtOf('Dead Hang')");ev("xtSet('Dead Hang','tm')");a2=ev("JSON.stringify(pref.xt||{})")
    chk(K+'T4 a trainer override still works, and setting it back to the catalog type removes the override',a1=='w' and 'Dead Hang' not in a2,(a1,a2))
    VOC=set(ev("[...new Set(LX.slice(0,LXN0).map(x=>x[3]).filter(Boolean))]"))
    meta=ev("(a)=>a.map(n=>({n,eq:eqOf(n),m:Object.keys(mus(n)).length,c:EC(n),st:LX[lxFind(n)][8].split('\\n').length,id:exId(n)}))",A30)
    chk(K+'T5 equipment for all 30 uses the existing filter groups',all(x['eq'] in VOC for x in meta),[x for x in meta if x['eq'] not in VOC])
    chk(K+'T6 every addition has muscles, a category, 4+ steps and a permanent tl: id',all(x['m']>0 and x['c'] and x['st']>=4 and x['id']=='tl:'+[a for a in CAT['additions'] if a['name']==x['n']][0]['id'][3:] for x in meta),[x for x in meta if not(x['m']>0 and x['st']>=4)])
    chk(K+'T7 instructions are the catalog text (original, not copied from RepDB)',ev("LX[lxFind('Dead Hang')][8]")=='\n'.join([a for a in CAT['additions'] if a['name']=='Dead Hang'][0]['steps']))
    # library list + usage filters + no duplicates by normalisation
    ev("()=>{const c=TC();c.sessions=[{id:'u1',date:ymd(new Date(Date.now()-864e5)),fin:true,ex:[{n:'bulgarian split squat',s:'3',r:'8',w:'40'},{n:'Squat',s:'3',r:'5',w:'100'}]}];USN=null;sv()}")
    L=ev("libData().map(x=>[x.n,x.u])")
    bss=[n for n,u in L if n.lower()=='bulgarian split squat']
    chk(K+'N5 a lowercase "bulgarian split squat" already in history is not duplicated by the catalog entry',bss==['bulgarian split squat'],bss)
    chk(K+'N6 all remaining additions appear in the Exercise Library with 0 uses',sum(1 for n,u in L if n in A30 and u==0)==len(A30)-1)
    chk(K+'N7 usage filters ignore never-logged entries ("1-2 times" shows only logged ones)',ev("LF='le2';const r=libF().every(x=>x.u>=1);LF='all';r"))
    if kind=='coach':
        ev("go('lib')");pg.wait_for_timeout(300);t=ev("document.body.innerText")
        chk(K+'N8 library subtitle still counts logged exercises only (2), never-logged rows say "Not logged yet"',('2 exercises in your logs' in t),t[:200])
        ev("go('lib');LQ='nordic';R()");pg.wait_for_timeout(300);t=ev("document.body.innerText")
        chk(K+'N9 the library search finds (by its other name) an addition nobody has logged',('Natural Glute Ham Raise' in t),t[:300])
        ev("LQ='';go('hub',0,0,{})")
        ev("()=>{const c=TC();c.prg={id:'pp',name:'P',start:td(),days:[{id:'dd',name:'A',ex:[]}]};sv()}")
        ok=ev("()=>{try{PE_={k:'c',i:-1,d:0,x:-1,cid:TC().id};const D=pgDay();if(!D)return 'noday';pgPick('',null);addX('Landmine Press');return pgDay().ex.map(e=>e.n).join('|')}catch(e){return 'ERR '+e.message}}")
        chk(K+'N10 program builder can add an addition (Landmine Press)',ok=='Landmine Press' or 'Landmine Press' in str(ok),ok)
        ev("shClose()")
    # media: the older picture layer, with the 1.4.6 thumbnails switched off (they have their own test, thumbs146_test)
    ev("()=>{XTOFF=1}")
    for n in ['Dead Hang','SkiErg','Paused Bench Press']:
        ev("(n)=>libS(n)",n);pg.wait_for_timeout(250)
        h=ev("()=>{const s=document.querySelector('.sh');return {imgs:s.querySelectorAll('img[data-ex]').length,none:!!s.querySelector('.d3p .th'),steps:s.querySelectorAll('.fxi p').length,txt:s.innerText.slice(0,400)}}")
        chk(K+'M1 %s detail without a thumbnail: no older picture, the letter tile as poster, steps shown'%n,h['imgs']==0 and h['none'] and (h['steps']>0 or ev("lxFind('%s')"%n) is None),h)
        ev("shClose()")
    th=ev("(a)=>a.map(n=>pkTh(n)+xth0(n)).join('')",A30) if ev("typeof xth0=='function'") else ev("(a)=>a.map(n=>pkTh(n)).join('')",A30)
    chk(K+'M2 list thumbnails for all 30 use the letter fallback, no image tag',('data-ex' not in th) and ('<img' not in th),th[:200])
    chk(K+'M3 how-to panel for an addition has steps and no image',ev("exHowP('Clamshells')").count('<img')==0 and '<li>' in ev("exHowP('Clamshells')"))
    ev("()=>{XTOFF=1}")
    chk(K+'M4 no request is ever made for a picture pack beyond the original ones (no ex/p9.json)',not any('/ex/p9' in u for u in req),[u for u in req if '/ex/' in u][:5])
    ev("libS('Squat')");pg.wait_for_timeout(1200)
    sq=ev("()=>[...document.querySelectorAll('.sh .d3p img')].map(i=>[i.naturalWidth>0,i.dataset.ex||'',i.src.split('/').slice(-2).join('/').slice(0,22)])")
    chk(K+'M5 [1.6.0] without a thumbnail the older picture is the poster: one still picture, no sequence of two',len(sq)==1 and sq[0][0] and ev("()=>document.querySelectorAll('.sh img').length")==1,sq)
    ev("()=>{XTOFF=0}");ev("shClose()")
    chk(K+'M6 media lookup is separate from the definition: additions report no media, Squat reports its legacy frames',ev("exMedia('Dead Hang').frames===null&&!!exMedia('Squat').frames&&exMedia('Squat').id=='fedb:barbell-squat'"))
    # Phase 21 on an addition
    ev("""()=>{const c=TC();const D=n=>ymd(new Date(Date.now()-n*864e5));c.sessions=[21,14,7].map((d,i)=>({id:'pb'+d,date:D(d),fin:true,name:'W',ex:[{n:'Paused Bench Press',s:'3',r:'5',w:String(100+i*5),sl:[0,1,2].map(()=>({w:String(100+i*5),r:'5',d:true,rir:'2'}))}]}));sv()}""")
    X=json.loads(ev("JSON.stringify((()=>{const X=pfExs(TC(),'Paused Bench Press');return{n:X.sess.length,v:X.sess.map(s=>s.v),tr:pfTrend(X).st}})())"))
    chk(K+'P1 performance tracking works on a new exercise (3 sessions, est. 1RM 117 -> 128, improving)',X['n']==3 and X['v']==[117,123,128] and X['tr']=='improving',X)
    if kind=='coach':
        ok=ev("pfTmAdd(TC().id,'Paused Bench Press',150,td())");chk(K+'P2 a tested max can be recorded on an addition',ok and ev("pfExs(TC(),'Paused Bench Press').tm.length")==1)
    # ===== migration (coach) / no migration (client apps) =====
    if kind!='coach':
        ev("libTools()");pg.wait_for_timeout(250)
        chk(K+'C1 no "Exercise library update" in this app and the merge function refuses',('Exercise library update' not in ev("document.querySelector('.sh').innerText")) and ev("exMigApply().ok")==False)
        ev("shClose()")
        chk(K+'no page errors',not errs,errs);ctx.close();return
    ev(SEED);pg.wait_for_timeout(300)
    db0=json.loads(ev("JSON.stringify(db)"));pref0=json.loads(ev("JSON.stringify(pref)"));snaps0=ev("snaps().length")
    plan=json.loads(ev("JSON.stringify(exPlan())"))
    rows={r['from']:r for r in plan['rows']}
    # independent expected counts
    allnames=names_of(db0)
    def tgt_of(frm,to):
        tk=key(to);want=re.sub(r'\b\w',lambda m:m.group(0).upper(),to);tn=[n for n in dict.fromkeys(allnames) if key(n)==tk]
        if want in tn:return want
        if key(frm)!=tk and tn:return max(tn,key=lambda n:allnames.count(n))
        return want
    def exp(frm,to):
        k=key(frm);T=tgt_of(frm,to);w=0;cl=set();t=0;pr=0;ph=0
        for c in db0['clients']:
            for s in c['sessions']:
                for e in s['ex']:
                    if key(e['n'])==k and e['n']!=T:w+=1;cl.add(c['id'])
            pr+=sum(1 for n in names_of(c.get('prg')) if key(n)==k and n!=T);ph+=sum(1 for n in names_of(c.get('pgh')) if key(n)==k and n!=T)
        t=sum(1 for n in names_of(db0['tpl']) if key(n)==k and n!=T);return w,len(cl),t,pr,ph
    bad=[]
    for m in CAT['merges']:
        r=rows[m['from']];w,cl,t,pr,ph=exp(m['from'],m['to'])
        if (r['n']['workouts'],r['n']['clients'],r['n']['templates'],r['n']['programs'],r['n']['archived'])!=(w,cl,t,pr,ph):bad.append((m['from'],r['n'],(w,cl,t,pr,ph)))
    chk(K+'G1 preview counts for all 39 rows match an independent count (workouts, clients, templates, programs, past programs)',not bad,bad[:4])
    chk(K+'G2 case variants are found: "Hb Squat" row lists both "Hb Squat" and "HB SQUAT"; "pullup" row lists "Pullup" and "PULLUP" but not the target "Pull Up"',sorted(rows['hb squat']['src'])==['HB SQUAT','Hb Squat'] and sorted(rows['pullup']['src'])==['PULLUP','Pullup'] and rows['pullup']['tgt']=='Pull Up',(rows['hb squat']['src'],rows['pullup']))
    chk(K+'G3 held rows are off by default, ready rows on',all(not rows[m['from']]['on'] for m in HOLD) and all(rows[m['from']]['on'] for m in READY))
    chk(K+'G4 your own mapping "Tricep -> Tricep Pushdown" is reported as a conflict and left alone',bool(rows['tricep']['conflict']) and 'Tricep Pushdown' in rows['tricep']['conflict'],rows['tricep']['conflict'])
    chk(K+'G5 performance records are counted: Hb Squat has 1 tested max and 1 insight state, and logged sets',rows['hb squat']['n']['tested']==1 and rows['hb squat']['n']['insights']==1 and rows['hb squat']['n']['logged']==2,rows['hb squat']['n'])
    chk(K+'G6 "Pull" is listed for archiving',plan['archive']==['Pull'],plan['archive'])
    chk(K+'G7 the preview changed nothing',json.loads(ev("JSON.stringify(db)"))==db0 and ev("snaps().length")==snaps0)
    # UI preview
    ev("exMigOpen()");pg.wait_for_timeout(400)
    t=ev("document.querySelector('.sh').innerText");pg.screenshot(path=str(OUT/'lib11_preview_mobile.png'))
    chk(K+'U1 preview sheet: says nothing changes until Apply, shows held rows and the conflict',all(x in t for x in ['Nothing changes until you apply','Arnold Press · Standing','You already map','Hb Squat, HB SQUAT → Squat']),t[:600])
    # apply via UI, counting saves
    ev("()=>{window.SVN=0;window._ls2=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k=='trainerlog1')window.SVN++;return window._ls2.call(this,k,v)}}")
    ev("[...document.querySelectorAll('.sh button')].find(b=>/^Apply/.test(b.innerText)).click()");pg.wait_for_timeout(250);ev("document.querySelector('#mo').click()");pg.wait_for_timeout(500)
    svn=ev("window.SVN");ev("()=>{Storage.prototype.setItem=window._ls2}")
    db1=json.loads(ev("JSON.stringify(db)"));pref1=json.loads(ev("JSON.stringify(pref)"))
    L=pref1.get('exmig',[{}])[-1]
    chk(K+'A1 one backup taken and verified before changes ("Before exercise library 1.2 update")',ev("snaps().length")==snaps0+1 and ev("snaps()[0].why")=='Before exercise library 1.2 update' and ev("JSON.parse(snaps()[0].d).clients.length")==2)
    chk(K+'A2 the backup holds the data exactly as it was before',json.loads(ev("JSON.stringify(JSON.parse(snaps()[0].d).clients)"))==db0['clients'])
    chk(K+'A3 saved once (no save per rename)',svn==1,svn)
    readyk={key(m['from']) for m in READY if m['from']!='tricep'};TG={r['tgt'] for r in plan['rows']};left=[n for n in names_of(db1) if key(n) in readyk and n not in TG]
    chk(K+'A4 no ready source name is left in workouts, templates, programs or past programs (any case)',not left,left)
    heldk={key(m['from']) for m in HOLD};held=sorted({n for n in names_of(db1) if key(n) in heldk})
    chk(K+'A5 held names are untouched',held==sorted({n for n in names_of(db0) if key(n) in heldk}),held)
    chk(K+'A6 sets, weights, reps, dates and ids are unchanged (only names differ)',strip_names(strip_stamps(db1))==strip_names(db0))  # 1.2 adds rollback stamps (mg) and owner-decided variation labels (v) next to the renamed names
    chk(K+'A7 renamed to the name already in use: Hb Squat / HB SQUAT / Barbell Squat -> "Squat"; Pullup -> "Pull Up"',db1['clients'][0]['sessions'][0]['ex'][0]['n']=='Squat' and db1['clients'][0]['sessions'][1]['ex'][0]['n']=='Squat' and db1['clients'][0]['sessions'][0]['ex'][3]['n']=='Pull Up')
    chk(K+'A8 templates, active program and past program updated',[e['n'] for e in db1['tpl'][0]['ex']]==['Cable Row','Rear Delt Fly'] and [e['n'] for e in db1['clients'][0]['prg']['days'][0]['ex']]==['Seated Leg Curl','Incline Dumbbell Press'] and db1['clients'][0]['pgh'][0]['days'][0]['ex'][0]['n']=='Squat')
    chk(K+'A9 favourites, rest time and tracking type follow the merge',pref1['fav']==['Squat','Bench'] and pref1['rest'].get('Squat')=={'w':150} and pref1['xt'].get('Pull Up')=='bw',(pref1['fav'],pref1['rest'],pref1['xt']))
    chk(K+'A10 the tested max (stored as "Hb Squat") is unchanged and now counts under Squat',db1['clients'][0]['tm']==db0['clients'][0]['tm'] and ev("pfExs(db.clients[0],'Squat').tm.length")==1)
    chk(K+'A11 "Pull" archived; its past workouts keep the name',('Pull' in pref1['arch']) and 'Pull' in names_of(db1))
    chk(K+'A12 your mapping Tricep -> Tricep Pushdown is unchanged',pref1['alias'].get('Tricep')=='Tricep Pushdown')
    chk(K+'A13 (1.2: owner decided Single Arm Dumbbell Row = Dumbbell Row) lying vs seated curls stay apart: B has Dumbbell Row x2, Lying Leg Curl, Seated Leg Curl',[e['n'] for e in db1['clients'][1]['sessions'][0]['ex']]==['Dumbbell Row','Dumbbell Row','Lying Leg Curl','Seated Leg Curl'])
    t=ev("document.querySelector('.sh')?document.querySelector('.sh').innerText:''");pg.screenshot(path=str(OUT/'lib11_applied_mobile.png'))
    chk(K+'U2 sheet now shows "Applied" with a Roll back button',('Roll back this update' in t),t[:300])
    # idempotent
    s1=ev("snaps().length");r=json.loads(ev("JSON.stringify(exMigApply(EXSEL))"))
    chk(K+'I1 running it again changes nothing and takes no new backup',r.get('n')==0 and ev("snaps().length")==s1 and json.loads(ev("JSON.stringify(db)"))==db1,r)
    # no reappearance
    chk(K+'R1 typing an old name gives the new one (hb squat, HB Squats, pullup, Low Row, deltoid fly)',ev("['hb squat','HB Squats','pullup','Low Row','deltoid fly'].map(norm).join('|')")=='Squat|Squat|Pull Up|Cable Row|Rear Delt Fly')
    ev("pickS(db.clients[0].sessions[0].id,'',null)");pd=ev("PD.map(x=>x.n)");ev("shClose()")
    chk(K+'R2 old names are not offered in the picker',not [n for n in pd if key(n) in readyk and n not in TG],[n for n in pd if key(n) in readyk and n not in TG])
    # old names arriving later: sync and client-log import
    ev("()=>{db.clients[0].sessions.push({id:'late',date:td(),fin:true,name:'W',ex:[{n:'Hb Squat',s:'3',r:'5',w:'100',sl:[{w:'100',r:'5',d:true}]},{n:'PULLUP',s:'3',r:'5',w:''}]});applyAlias()}")
    chk(K+'S1 a workout from another device with old names is renamed when it arrives (sync path)',ev("db.clients[0].sessions.find(s=>s.id=='late').ex.map(e=>e.n).join('|')")=='Squat|Pull Up')
    r=ev("()=>{CLG.map['L1']={id:'L1',local_client_id:'B',display_name:'Ben'};return clgDo({id:'r9',client_id:'L1',log_date:td(),source:'app',data:{ex:[{n:'Low Row',sl:[{r:10,w:50,d:true}]}]}})}")
    chk(K+'S2 a client workout imported with an old name (real import function) is renamed on import',r and ev("db.clients[1].sessions.filter(s=>/r9/.test(s.id)).map(s=>s.ex.map(e=>e.n).join('|')).join(',')")=='Cable Row',ev("db.clients[1].sessions.map(s=>s.id+':'+s.ex.map(e=>e.n).join('|'))"))
    IMP=ev("db.clients[1].sessions.find(s=>/r9/.test(s.id)).id")
    # rollback after new workouts
    ev("()=>{db.clients[0].sessions.push({id:'new1',date:td(),fin:true,name:'W',ex:[{n:'Squat',s:'3',r:'5',w:'120',sl:[{w:'120',r:'5',d:true}]}]});sv()}")
    ev("shClose();exMigOpen()");pg.wait_for_timeout(300);ev("[...document.querySelectorAll('.sh button')].find(b=>/Roll back this update/.test(b.innerText)).click()");pg.wait_for_timeout(250);ev("document.querySelector('#mo').click()");pg.wait_for_timeout(500)
    db2=json.loads(ev("JSON.stringify(db)"));pref2=json.loads(ev("JSON.stringify(pref)"))
    def without(d,ids):
        d=json.loads(json.dumps(d))
        for c in d['clients']:c['sessions']=[s for s in c['sessions'] if s['id'] not in ids]
        return d
    chk(K+'B1 rollback restores every name in workouts, templates, programs and past programs exactly',without(db2,{'late','new1',IMP})==db0,[(a,b) for a,b in zip(names_of(without(db2,{'late','new1',IMP})),names_of(db0)) if a!=b][:5])
    chk(K+'B2 workouts logged after the update are kept, and late arrivals go back to their original names',[e['n'] for s in db2['clients'][0]['sessions'] if s['id']=='late' for e in s['ex']]==['Hb Squat','PULLUP'] and any(s['id']=='new1' for s in db2['clients'][0]['sessions']) and [e['n'] for s in db2['clients'][1]['sessions'] if s['id']==IMP for e in s['ex']]==['Low Row'])
    keep=lambda p:{k:p.get(k) for k in ['alias','fav','arch','rest','xt','mus','exmap','gmap']}
    chk(K+'B3 aliases, favourites, archive, rest, tracking, muscle and media settings are back as they were',keep(pref2)==keep(pref0),[(k,keep(pref2)[k],keep(pref0)[k]) for k in keep(pref0) if keep(pref2)[k]!=keep(pref0)[k]])
    chk(K+'B4 a backup was taken before rolling back too',ev("snaps()[0].why").startswith('Before rolling back'))
    chk(K+'B5 the update is marked as rolled back and can be applied again',ev("pref.exmig.at(-1).rb>0") and ev("exMigCur()")==None)
    # apply again, then edit a renamed workout, then roll back
    ev("exMigApply()");ev("()=>{const s=db.clients[0].sessions.find(x=>x.id=='a1');s.ex.reverse();s.ex.splice(0,1);sv()}")
    r=json.loads(ev("JSON.stringify(exMigUndo())"))
    a1=[e['n'] for s in json.loads(ev("JSON.stringify(db)"))['clients'][0]['sessions'] if s['id']=='a1' for e in s['ex']]
    chk(K+'B6 rollback after a workout was reordered and an exercise deleted: the rest are restored, the missing one is reported',r['ok'] and r['miss']==1 and sorted(a1)==sorted(['Pullup','Barbell Squat','Squat','Hb Squat']),(r,a1))
    # failure paths
    ev(SEED);pg.wait_for_timeout(200);dbs=ev("JSON.stringify(db)")
    ev("()=>{window._ls=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==snapKey())throw new Error('quota');return window._ls.call(this,k,v)}}")
    r=json.loads(ev("JSON.stringify(exMigApply())"));ev("()=>{Storage.prototype.setItem=window._ls}")
    chk(K+'F1 if the backup cannot be saved and checked, nothing is changed',r['ok']==False and 'backup' in r['err'] and ev("JSON.stringify(db)")==dbs,r)
    ev("EXCAT.merges.push({from:'squat',to:'front squat',class:'x',status:'ready',note:''})");r=json.loads(ev("JSON.stringify(exMigApply())"));ev("EXCAT.merges.pop()")
    chk(K+'F2 an invalid mapping (a chain: squat is also a target) is refused before anything changes',r['ok']==False and 'Invalid' in r['err'] and ev("JSON.stringify(db)")==dbs,r)
    chk(K+'no page errors',not errs,errs);ctx.close()
def no_media(b,kind):
    ctx,pg,errs=open_app(b,B,kind);K=kind+' (media blocked): ';ev=pg.evaluate;ev(TC)
    pg.route('**/ex/**',lambda r:r.abort());pg.route('**/gv/**',lambda r:r.abort())
    ev("()=>{Object.keys(XD).forEach(k=>delete XD[k]);Object.keys(XL).forEach(k=>delete XL[k]);const c=TC();c.sessions=[{id:'m1',date:td(),name:'Today',ex:[{n:'Squat',s:'3',r:'5',w:'100'},{n:'Dead Hang',s:'2',r:'30',w:''}]}];view={t:'client',id:c.id,tab:'train',open:'m1'};sv();R()}");pg.wait_for_timeout(400)
    for n in ['Squat','Bench Press','Dead Hang']:ev("(n)=>libS(n)",n);pg.wait_for_timeout(700);ev("shClose()")
    ev("exS('m1',0)");pg.wait_for_timeout(500);ev("()=>{const e=ES('m1',0);e.sl[0].d=true;sy(e);shR()}");pg.wait_for_timeout(200);ev("shClose()")
    chk(K+'X1 pictures unavailable: exercise pages open, a set can be logged, no errors',ev("S_('m1').ex[0].sl[0].d===true") and not errs,errs)
    vis=ev("()=>{libS('Squat');const im=[...document.querySelectorAll('.sh .fxhero img')];return im.filter(i=>i.offsetWidth>0&&i.naturalWidth==0&&!/^data:image\\/gif/.test(i.src)).length}");ev("shClose()")
    chk(K+'X2 no broken-image icons are left visible',vis==0,vis)
    ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for k in ['coach','client','coached']:run(b,k)
    for k in ['coach','client']:no_media(b,k)
    b.close()
sys.exit(chk.done())
