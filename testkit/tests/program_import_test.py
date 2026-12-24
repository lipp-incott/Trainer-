"""Program spreadsheet import (mocked Supabase, invented data only).
A to F: the reader and engine (tools/program-import/) are replaced by a stub that returns a hand-made tl-program-import/1 object, to check what the
app does with the contract. G: the real reader and engine with an invented 16-week workbook. H: exact weeks (blk.wd). I: reference weights.
J: both real apps. K: past dates inside the current week. L: the coach's device is behind the client's phone."""
import sys,json,copy
from pathlib import Path
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
from program_import_book import build
HERE_=Path(__file__).resolve().parent
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:900]));print(H.res[-1],flush=True)
BASE=json.loads((HERE_/'fixtures'/'program_import'/'contract_sample.json').read_text(encoding='utf-8'))
STUB={'o':None}
SEED={'clients':[{'id':'c1','name':'Ana Test','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[{'id':'s0','date':'2026-01-05','name':'Old','fin':True,'ex':[{'n':'Lat Pulldown','s':'1','r':'8','w':'100','sl':[{'r':'8','w':'100','d':True}]}]}]}],
 'tpl':[{'id':'old','name':'Existing plan','ex':[],'days':[{'id':'od','name':'A','ex':[{'id':'oe','n':'Deadlift','s':'3','r':'5','w':'200'}]}]}]}
NET={'off':False}
def cloud(route,req):   # NET['off']: reads of what the client did fail, as with a lost connection
    if NET['off'] and req.method=='GET' and ('/workout_logs' in req.url or '/client_state' in req.url):return route.abort('connectionfailed')
    return handler(route,req)
def js(route,body):route.fulfill(status=200,headers={'content-type':'text/javascript'},body=body)
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    ctx=b.new_context(viewport={'width':390,'height':844});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
    ctx.route('**/tools/program-import/reader.js*',lambda r:js(r,"export async function readProgramFile(f){return{file:f.name,sheets:[],bytes:f.size}}"))
    ctx.route('**/tools/program-import/engine.js*',lambda r:js(r,"export function interpretProgram(grid){if(grid.bytes!==4)throw new Error('bad grid');return window.__stub}"))
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
    def fresh(seed=SEED,pref=None):
        pg.goto(B+'index.html');E('([d,p])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify({mig1:1,...p}))}',[seed,pref or {}]);pg.reload();pg.wait_for_timeout(900)
    def load(o,name='plan.xlsx'):
        E("while(SH.length)shClose();PI=null;go('prg')");pg.wait_for_timeout(350);pg.click("text=Import");pg.wait_for_timeout(300)
        E("o=>{window.__stub=o}",o);pg.set_input_files('.sh input[type=file]',{'name':name,'mimeType':'application/octet-stream','buffer':b'PK00'});pg.wait_for_timeout(400)
    T=lambda:E("document.querySelector('.sh .sb')?SH.at(-1).querySelector('.sb').innerText:''")
    off=lambda:E("(document.getElementById('pisv')||{disabled:true}).disabled")
    tpl=lambda:E("JSON.parse(localStorage.getItem('trainerlog1')).tpl")
    def bad(fn):
        o=copy.deepcopy(BASE);fn(o);load(o);return T()
    r0=lambda o:o['weeks'][0]['days'][0]['rows'][0]
    def both(o,d,r,**k):
        for w in o['weeks']:w['days'][d]['rows'][r].update(copy.deepcopy(k))
    # ---------- A file handling and structure ----------
    fresh();before=E("localStorage.getItem('trainerlog1')")
    load(BASE);t=T()
    chk('A1 reader and engine are loaded on demand and the preview opens','2 weeks' in t and '4 workouts' in t and '14 exercise rows' in t,t[:400])
    load(BASE,'plan.pdf');chk('A2 other file types are refused with a clear message','Choose an .xlsx or .csv file.' in T(),T())
    for n,fn,w in [('unknown contract version',lambda o:o.update(schema='x/2'),'different version'),('no weeks',lambda o:o.update(weeks=[]),'No training weeks'),
        ('duplicate week',lambda o:o['weeks'][1].update(n=1),'Week 1 appears twice'),('week 53',lambda o:o['weeks'][1].update(n=53),'not between 1 and 52'),('missing week',lambda o:o['weeks'][1].update(n=3),'Week 2 is missing'),
        ('duplicate row id',lambda o:o['weeks'][1]['days'][0]['rows'][0].update(id='w1-mon-1'),'appears twice'),('kilograms',lambda o:o['program'].update(unit='kg'),'use lb'),('same day twice',lambda o:o['weeks'][0]['days'][1].update(key='mon'),'same day twice')]:
        t=bad(fn);chk('A3 file problem stops the import: '+n,w in t and off(),t[:300])
    for v in ['[]','null','"x"','{"schema":"tl-program-import/1","weeks":[null,{"n":1,"days":[null,{"key":"a","rows":[null,5]}]}],"refs":[null],"issues":[null],"optionalDays":"x"}']:
        load(json.loads(v));chk('A4 malformed engine output never crashes and never saves: '+v[:24],off() and not errs,errs)
    pg.route('**/tools/program-import/engine.js*',lambda r:r.fulfill(status=404,body=''));pg.reload();pg.wait_for_timeout(700);load(BASE)
    chk('A5 a missing engine file is explained, nothing else breaks','could not be loaded' in T(),T());pg.unroute('**/tools/program-import/engine.js*')
    chk('A6 nothing was stored by any preview',json.loads(E("localStorage.getItem('trainerlog1')"))==json.loads(before))
    # ---------- B matching ----------
    fresh();load(BASE)
    nm=lambda:{x['base']:x for x in E("PI.names.map(x=>({base:x.base,to:x.to,sug:x.sug}))")}
    n=nm()
    chk('B1 known names and aliases match on their own, with the variation',n['Paused bench press']['to']=={'t':'use','n':'Bench Press','v':'paused'} and n['Lat pulldown']['to']['n']=='Lat Pulldown' and n['Pallof press']['to'],n)
    chk('B2 uncertain names are only suggested, never chosen',n['Low-bar squat']['to'] is None and {'n':'Squat','v':'low-bar'} in n['Low-bar squat']['sug'] and n['Seated DB shoulder press']['to'] is None and {'n':'Dumbbell Shoulder Press','v':'seated'} in n['Seated DB shoulder press']['sug'],n)
    chk('B3 an unknown name has no match',n['Zottman tempo hold']['to'] is None,n['Zottman tempo hold'])
    q=lambda s:E("b=>piMatch(b)",s)
    x=q('Paused low-bar squat');chk('B4 two variation words: both labels are offered, nothing is picked',x['ok'] is None and {'n':'Squat','v':'low-bar'} in x['sug'] and {'n':'Squat','v':'paused'} in x['sug'],x)
    x=q('Paused deadlift');chk('B5 paused deadlift is not silently a deadlift: [1.4.4] it is the Paused variation',x['ok']=={'n':'Deadlift','v':'paused'},x)
    chk('B6 a coach rename wins',E("(()=>{pref.alias={'Low-bar squat':'My Squat'};ALR=null;const r=piMatch('low bar squat').ok;delete pref.alias;ALR=null;return r})()")=={'n':'My Squat','v':''})
    chk('B7 the wording that the chosen exercise does not say is noticed',E("[piLost('Conventional deadlift',{n:'Deadlift',v:''}),piLost('Low-bar squat',{n:'Squat',v:'low-bar'}),piLost('Leg extension',{n:'Leg Extensions',v:''}),piLost('Paused low-bar squat',{n:'Squat',v:'low-bar'})]")==[True,False,False,True])
    chk('B8 saving is blocked while names or optional work are open',off() and 'items to settle' in T(),T()[:300])
    # ---------- C settle by tapping, save, check ----------
    pg.click("button:has-text('Squat · Low bar')");pg.wait_for_timeout(150);pg.click("button:has-text('Dumbbell Shoulder Press · Seated')");pg.wait_for_timeout(150)
    pg.click("button:has-text('New custom exercise')");pg.wait_for_timeout(250);pg.click(".dlgb button:has-text('Use this name')");pg.wait_for_timeout(250)
    t=T();chk('C1 optional rows still block until the coach decides','optional exercise rows' in t and off(),t[:500])
    chk('C2 the standalone optional workout is off by default',E("piLive(PI.D.opt[0].rows[0])") is False)
    pg.click("button:has-text('Keep, marked Optional')");pg.wait_for_timeout(200);t=T()
    chk('C3 everything settled: save is available','Everything is settled' in t and not off(),t[-400:])
    chk('C4 dates without a year are shown as written',(E("PI.wo[1]=1;shR()"),'2/3 (as written)' in T())[1],T()[:1500])
    pg.click("button:has-text('Save as a separate template')");pg.wait_for_timeout(200)
    pg.screenshot(path=str(OUT/'program_import_preview.png'))
    pg.click('#pisv');pg.wait_for_timeout(700);L=tpl();P=next((x for x in L if x['name']=='Sample block'),None)
    chk('C5 one program and one template are added; the existing one is untouched',len(L)==3 and P and L[0]==SEED['tpl'][0] and L[2]['name']=='Easy extra day' and 'days' not in L[2],[x['name'] for x in L])
    W1=P['blk']['wd']['1'];a=W1[P['days'][0]['id']]['ex'];bb=W1[P['days'][1]['id']]['ex']
    chk('C6 percentage row: fixed weight, effort, rest, wording',[a[0][k] for k in('n','v','s','r','w','rir','rest')]==['Squat','low-bar','1','1','255','RPE 8','180'] and a[0]['note']=='Top single · Build to 1×1 · 85% of Squat · Rest 3–5 min · Practice heavy setup',a[0])
    chk('C7 the percentage, reference and rounding are kept as data',a[0]['imp']['ld']=={'k':'percent','pct':.85,'ref':'squat','rl':'Squat','rv':300,'rnd':5,'u':'lb','sv':255} and a[0]['imp']['src']=='Program!A10:I10' and a[0]['imp']['px']=='Build to 1×1',a[0]['imp'])
    chk('C8 optional back-off stays marked optional',a[1]['note'].startswith('Optional · Back-off') and a[1]['imp']['opt']==1 and a[1]['w']=='210',a[1])
    chk('C9 weight chosen on the day stays empty and says so; plain "3×8–10" is not repeated',a[2]['w']=='' and a[2]['note']=='Choose the weight on the day' and a[2]['r']=='8-10',a[2])
    chk('C10 per-side reps, bodyweight, superset kept',a[3]['r']=='10 / side' and a[3]['note']=='Bodyweight' and a[2]['gp']==a[3]['gp'] and 'gp' not in a[0],a[2:])
    chk('C11 fixed weight, RIR range, start range, seconds, tempo',bb[0]['w']=='185' and bb[0]['rir']=='2-3 RIR' and bb[1]['w']=='' and bb[1]['note'].startswith('Start 30–35 lb') and bb[2]['r']=='30 sec' and bb[2]['tp']=='3-1-1',bb)
    k=P['blk'];chk('C12 phase is a label only (no second scaling), day notes, dates as written and file notes kept for the coach',k['weeks']==2 and [(h['t'],h['name'],h['from'],h['to'],h['vp'],h['ip'],h['rp'],h['rir'],h['rest']) for h in k['phases']]==[('str','Practice',1,2,100,100,'','','')] and k['wd']['1'][P['days'][0]['id']]['nt']=='Arrive warm' and k['wd']['1'][P['days'][0]['id']]['dr']=='2/3' and k['imp']['notes']==['Accessory loads are per hand'],k)
    cx=E("Object.values(JSON.parse(localStorage.getItem('tlp')).cx||{})");chk('C13 the custom exercise exists only after saving, tracked by time',len(cx)==1 and cx[0]['track']=='tm' and bb[2]['n']==cx[0]['name'],cx)
    chk('C14 a restore point was taken first',E("snaps().some(x=>x.why=='Before importing a program')"))
    chk('C15 nobody was assigned',E("!db.clients[0].prg"))
    chk('C16 weekly plan gives exactly the imported numbers in both weeks',E("(()=>{const p=db.tpl[1];return [1,2].every(k=>p.days.every(d=>pgPlanDay(p,k,d).every((q,i)=>['s','r','w','rir','note'].every(f=>String(q[f])==String(p.blk.wd[k][d.id].ex[i][f])))))})()"))
    # ---------- D assign, start, publish, backup ----------
    E("pgAssign(1,'c1')");pg.wait_for_timeout(300);chk('D0 assigning asks for a start date (today by default)',E("g('pgst').value===td()"));pg.click("button:has-text('Assign program')");pg.wait_for_timeout(400)
    chk('D1 assigning keeps rows and source data',E("(()=>{const p=db.clients[0].prg,e=p.blk.wd[1][p.days[0].id].ex[0];return e.w=='255'&&e.imp.ld.pct===.85&&p.blk.imp.refs[0].value===300})()"))
    pub=E("pubBuild(db.clients[0])");s=json.dumps(pub['items'],ensure_ascii=False)
    chk('D2 publishing sends the exercises but none of the import data',len(pub['items'])==4 and '"imp"' not in s and 'Program!' not in s and '"255"' in s,s[:300])
    E("go('client','c1');mkS(td(),'p0w1')");pg.wait_for_timeout(300)
    chk('D3 a workout starts from the imported day',E("(()=>{const s=db.clients[0].sessions.find(x=>x.pid);return s.ex[0].n=='Squat'&&s.ex[0].sl.length==1&&s.ex[0].sl[0].w=='255'&&!('imp' in s.ex[0])})()"))
    chk('D4 backup and repair keep the program unchanged',E("(()=>{const o=cl_(bkD()),a=JSON.stringify(o.tpl);return fixDb(o)===0&&JSON.stringify(o.tpl)===a&&JSON.stringify(db.tpl)===a})()"))
    E("while(SH.length)shClose();pgOpen('p',1);PE_.x=0;PRJ=0;PGX=1;addX('Deadlift')");pg.wait_for_timeout(200)
    chk('D5 replacing the exercise drops the old percentage data',E("(()=>{const t=db.tpl[1],w=t.blk.wd,d=t.days[0].id;return w[1][d].ex[0].n=='Deadlift'&&!w[1][d].ex[0].imp&&w[2][d].ex[0].n=='Squat'})()"))
    # ---------- E what must be settled ----------
    fresh()
    settle="()=>{PI.names.forEach(x=>{if(!x.to)x.to={t:'use',n:'Squat',v:''}});PI.optR='keep';shR()}"
    def st(fn):
        o=copy.deepcopy(BASE);fn(o);load(o);E(settle);return o
    st(lambda o:None);chk('E0 control: the sample itself can be saved',not off(),T()[:300])
    def noref(o):
        o['refs'][0]['value']=None
        for w in o['weeks']:
            for r in w['days'][0]['rows'][:2]:r['load'].update(refValue=None,value=None)
    st(noref);chk('E1 missing reference blocks saving',off() and 'No value for the reference lift' in T(),T()[:600])
    pg.fill("input[aria-label='Squat in lb']",'320');pg.dispatch_event("input[aria-label='Squat in lb']",'change');pg.wait_for_timeout(200)
    chk('E2 typing the reference once settles every row',not off() and E("piOut(PI.D.rows[0]).w+'|'+piOut(PI.D.rows[1]).w+'|'+piOut(PI.D.rows[0]).imp.ld.rv")=='270|225|320',E("piBlock().bad.map(r=>piBad(r))"))
    st(lambda o:both(o,0,0,load={'kind':'percent','pct':.85,'ref':'deadlift','round':5,'value':None,'refValue':None,'unit':'lb'}));chk('E3 a reference that is not in the file blocks saving and can be typed',off() and 'deadlift' in T())
    st(lambda o:r0(o)['load'].update(value=245));t=T();chk('E4 sheet weight and calculated weight disagree: the coach must choose',off() and 'do not agree' in t,t[:500])
    pg.click("#x, .sh .lst .lr:has-text('do not agree')");pg.wait_for_timeout(300);t=T();chk('E5 the row shows source, raw text and both weights','Program!A10:I10' in t and 'Build to 1×1' in t and '245 lb' in t and '255 lb' in t,t)
    pg.click("button.chp:has-text('255 lb')");pg.wait_for_timeout(150);pg.click("button:has-text('Use these values')");pg.wait_for_timeout(400);chk('E6 choosing one settles it',not off(),T()[:300])
    for n,k,w in [('no sets',{'sets':None},'sets is missing'),('20 sets',{'sets':20},'1 to 12'),('2.5 sets',{'sets':2.5},'1 to 12'),('no reps',{'reps':{'text':'','lo':None,'hi':None}},'reps are missing'),('unknown load',{'load':{'kind':'velocity'}},'weight could not'),('fixed without a value',{'load':{'kind':'fixed','value':None}},'weight could not'),
        ('kilogram row',{'load':{'kind':'fixed','value':100,'unit':'kg'}},'not lb'),('percent over 150',{'load':{'kind':'percent','pct':85,'ref':'squat','round':5,'value':255,'refValue':300}},'0 to 150'),('unknown role',{'role':'cluster'},'Unknown kind of set'),('unreadable effort',{'effort':'hard'},'effort')]:
        st(lambda o:both(o,0,0,**k));t=T();chk('E7 needs an answer before saving: '+n,off() and w in t,t[:500])
    st(lambda o:both(o,0,0,sets=None,prescriptionRaw='Build to a heavy single'));E("PI.D.rows.filter(r=>piBad(r).length).forEach(r=>{piFix(r.i);PIF.s='99';piFixOk()})");pg.wait_for_timeout(200)
    chk('E8 invalid typed values are refused','whole number from 1 to 12' in T(),T())
    E("while(SH.length>1)shClose();PI.D.rows.filter(r=>piBad(r).length).forEach(r=>{piFix(r.i);PIF.s='1';PIF.r='1';PIF.w='';piFixOk()})");pg.wait_for_timeout(300)
    chk('E9 the original wording of a settled row stays in the note',not off() and 'Build to a heavy single' in E("piOut(PI.D.rows[0]).note"),E("piOut(PI.D.rows[0])"))
    st(lambda o:o['issues'].append({'level':'error','code':'UNSUPPORTED','src':'Program!D12','msg':'Cluster notation is not supported.'}))
    chk('E10 an engine error on a cell blocks its row',off() and 'Cluster notation' in T() and E("piBlock().bad.map(r=>r.id)")==['w1-mon-3'],E("piBlock().bad.map(r=>r.id)"))
    st(lambda o:o['issues'].append({'level':'error','code':'SHEET','src':'','msg':'A second table was not read.'}));chk('E11 an engine error without a row needs a tick',off());pg.click("label:has-text('second table') input");pg.wait_for_timeout(200);chk('E12 ticking it settles it',not off())
    st(lambda o:None);E("PI.optR='drop';shR()");chk('E13 leaving optional rows out removes them',E("(()=>{const m=piMake();return m.blk.wd[1][m.days[0].id].ex.length})()")==3 and not off())
    def od(o):
        for w in o['weeks']:w['days'][1]['optional']=True
    st(od);chk('E14 an optional day inside the weeks needs a decision',off());E("PI.optD='keep';shR()");chk('E15 kept optional day says Optional in its name and rows',not off() and E("(()=>{const d=piMake().days[1];return d.name.startsWith('Optional · ')&&d.ex.every(e=>e.note.startsWith('Optional')&&e.imp.opt)})()"))
    def codes(o):
        for w in o['weeks']:
            for x in w['days'][0]['rows'][:2]:x['load'].update(ref=None,refValue=None,value=None,round=None)
        o['issues'].append({'level':'error','code':'MISSING_REFERENCE','src':o['weeks'][0]['days'][0]['rows'][0]['src'],'msg':'Percentage target requires a confirmed lift reference'})
    st(codes);chk('E16 percentages with no lift named: one reference per exercise is asked for',off() and pg.locator("input[aria-label='Low-bar squat in lb']").count()==1,T()[:500])
    pg.fill("input[aria-label='Low-bar squat in lb']",'300');pg.dispatch_event("input[aria-label='Low-bar squat in lb']",'change');pg.wait_for_timeout(200);chk('E17 typing it settles the rows and the engine error',not off(),E("piBlock().bad.map(r=>piBad(r))"))
    for c in ['NO_WORKOUTS','DUPLICATE_WEEK','WEEK_RANGE','INVALID_GRID']:
        st(lambda o:o['issues'].append({'level':'error','code':c,'src':'','msg':'Structure problem'}));chk('E18 structure errors cannot be ticked away: '+c,'cannot be imported yet' in T() and off(),T()[:200])
    st(lambda o:o['issues'].append({'level':'warn','code':'UNIT_ASSUMED','src':'','msg':'Confirm pounds before saving'}));chk('E19 a file that names no unit needs the coach to confirm pounds',off() and 'in pounds' in T());pg.click("label:has-text('in pounds') input");pg.wait_for_timeout(200);chk('E20 confirming settles it',not off())
    st(lambda o:r0(o)['load'].update(cached=240));chk('E21 the saved cell value is compared with the calculated one',off() and 'do not agree' in T())
    # ---------- F safety ----------
    X='<img src=x onerror="window.__xss=1">'
    def xs(o):
        o['program'].update(name=X,notes=[X]);o['refs'][0].update(label=X,src=X);o['weeks'][0].update(label=X,phase=X);o['issues']+=[{'level':'error','code':X,'src':X,'msg':X}];o['ignored'].append({'src':X,'why':X});o['optionalDays'][0]['name']=X
        for w in o['weeks']:w['days'][0].update(name=X,notes=X,dateRaw=X);w['days'][0]['rows'][0].update(note=X,prescriptionRaw=X,tempo=X);w['days'][1]['rows'][2]['name']={'raw':X,'base':X}
    load((lambda o:(xs(o),o)[1])(copy.deepcopy(BASE)));E("PI.wo={1:1,2:1};PI.wn=1;PI.dn=1;shR();piFix(0)");pg.wait_for_timeout(300);E("shClose();piFind(PI.names.length-1)");pg.wait_for_timeout(300)
    chk('F1 text from the file is never run as HTML',not E("window.__xss") and E("!document.querySelector('.sh img[src=\"x\"]')"));E("shClose()")
    st(lambda o:None);E("window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k=='trainerlog1')throw new Error('full');return _si.call(this,k,v)};PI.names.find(x=>x.base=='Zottman tempo hold').to={t:'cx',n:'Zottman tempo hold'};piSave()");pg.wait_for_timeout(300)
    chk('F2 full storage: nothing half-saved, the preview stays open',E("db.tpl.length==1&&!pref.cx&&!!PI&&!!PI.D"));E("Storage.prototype.setItem=_si;document.querySelectorAll('.dlgb').forEach(e=>e.remove());piSave();piSave&&0");pg.wait_for_timeout(500)
    chk('F3 saving again works and adds it once',len(tpl())==2,len(tpl()))
    st(lambda o:None);E("shClose()");pg.wait_for_timeout(350);pg.click("text=Import");pg.wait_for_timeout(300);chk('F4 closing the sheet by accident keeps the answers',not off())
    w=E("[document.documentElement.scrollWidth,innerWidth,SH.at(-1).querySelector('.sb').scrollWidth,SH.at(-1).querySelector('.sb').clientWidth]");chk('F5 nothing overflows sideways at 390 px',w[0]<=w[1] and w[2]<=w[3],w)
    pc=ctx.new_page();pc.goto(B+'client/app.html');pc.wait_for_timeout(900);chk('F6 the client app contains no importer',pc.evaluate("typeof piOpen=='undefined'&&!document.documentElement.innerHTML.includes('piOpen')"))
    # ---------- G the real reader and engine ----------
    ctx.unroute('**/tools/program-import/reader.js*');ctx.unroute('**/tools/program-import/engine.js*');fresh()
    def real(buf,name='plan.xlsx'):
        E("while(SH.length)shClose();PI=null;go('prg')");pg.wait_for_timeout(350);pg.click("text=Import");pg.wait_for_timeout(300);pg.set_input_files('.sh input[type=file]',{'name':name,'mimeType':'application/octet-stream','buffer':buf});pg.wait_for_function("PI&&!PI.busy",timeout=15000);pg.wait_for_timeout(200)
    book,cnt=build();real(book);t=T()
    chk('G1 real .xlsx: 16 weeks, 48 workouts, every row and percentage read','16 weeks' in t and '48 workouts' in t and '%d exercise rows'%cnt['rows'] in t and E("PI.D.rows.filter(r=>r.load.kind=='percent').length")==cnt['pct'],(cnt,t[:300]))
    chk('G2 calculated weights equal the saved cell values, no engine errors',E("PI.D.rows.every(r=>r.load.kind!='percent'||r.load.value===r.load.cached)&&!PI.D.iss.some(e=>e.err)&&!piBlock().bad.length"),E("[PI.D.iss,piBlock().bad.map(r=>[r.src,piBad(r)])]"))
    chk('G3 logged result and omitted exercise are listed as ignored; the optional day is off',E("PI.D.ign.length")==2 and E("PI.D.opt.length===1&&!piLive(PI.D.opt[0].rows[0])"))
    pg.click("button:has-text('Squat · Low bar')");pg.wait_for_timeout(150);E("(()=>{const f=(b,n)=>{const j=PI.names.findIndex(x=>x.base==b);PI.names[j].to={t:'use',n,v:''}};f('Conventional deadlift','Deadlift');f('DB lateral raise','Side Lateral Raise');PI.names.filter(x=>!x.to&&x.rows.some(i=>piLive(PI.D.rows[i]))).forEach(x=>x.to={t:'skip'});shR()})()");pg.wait_for_timeout(200)
    chk('G4 after matching, saving is available',not off() and E("PI.names.every(x=>!x.to||x.to.t!='skip')"),T()[-300:]);pg.click('#pisv');pg.wait_for_timeout(700)
    real(build(True)[0]);chk('G5 a saved cell that differs from its formula blocks one row',E("piBlock().bad.length")==1 and off(),E("piBlock().bad.length"))
    real(b'not a zip','bad.xlsx');chk('G6 a damaged file gives a message and no preview','could not be read' in T() and E("!PI.D"),T()[:200])
    real(b'Week,Day,Exercise,Sets,Reps,Weight (lb),RPE\n1,Day 1,Leg extension,3,10,50,7\n2,Day 1,Leg extension,3,8,60,8\n');chk('G7 a renamed .csv with the wrong ending is refused','could not be read' in T(),T()[:200])
    real(b'Week,Day,Exercise,Sets,Reps,Weight (lb),RPE\n1,Day 1,Leg extension,3,10,50,7\n2,Day 1,Leg extension,3,8,60,8\n','p.csv');chk('G8 a .csv works',not off() and E("(()=>{const m=piMake();return [1,2].map(k=>m.blk.wd[k][m.days[0].id].ex[0].w).join()})()")=='50,60',T()[:300])
    # ---------- H exact weeks ----------
    P=tpl()[1];sig="(p=>Object.keys(p.blk.wd).map(k=>p.days.map(d=>{const y=p.blk.wd[k][d.id];return y.name+':'+y.ex.map(e=>[e.n,e.v||'',e.s,e.r,e.w,e.rest,e.rir,e.note,e.imp?JSON.stringify(e.imp):''].join('/')).join(';')})))"
    ref=E(sig+"(db.tpl[1])")
    chk('H1 three days, 16 different weeks; a day may carry another title in one week',len(P['days'])==3 and len(P['blk']['wd'])==16 and 'Easy pull' in json.dumps(P['blk']['wd']['4']) and len({json.dumps(x) for x in ref})>=14,[d['name'] for d in P['days']])
    ids="(p=>{const a=[p.id,...p.days.map(d=>d.id)];Object.values(p.blk.wd).forEach(w=>Object.values(w).forEach(y=>y.ex.forEach(e=>a.push(e.id))));return a})"
    E("pgDupLib(1)");chk('H2 duplicate: same weeks and percentage data, all ids new',E(sig+"(db.tpl.at(-1))")==ref and E("(()=>{const a=new Set(%s(db.tpl[1])),b=%s(db.tpl.at(-1));return b.every(x=>!a.has(x))&&new Set(b).size===b.length&&Object.values(db.tpl.at(-1).blk.wd).every(w=>Object.keys(w).every(k=>db.tpl.at(-1).days.some(d=>d.id===k)))})()"%(ids,ids)))
    mon=E("(()=>{const d=new Date(td()+'T00:00Z');d.setUTCDate(d.getUTCDate()-((d.getUTCDay()+6)%7));return d.toISOString().slice(0,10)})()")
    E("s=>{const t=db.tpl[1];pgPut('c1',t.name,t.days,t.id,t.blk,1,s)}",mon);pg.wait_for_timeout(300)
    chk('H3 assign: same weeks, chosen start date, library copy untouched',E(sig+"(db.clients[0].prg)")==ref and E("db.clients[0].prg.start")==mon and E(sig+"(db.tpl[1])")==ref)
    B_=E("pubBuild(db.clients[0])");it=B_['items'];dt=__import__('datetime').date
    chk('H4 publish: 48 workouts, each week its own numbers, dated on its weekday',len(it)==48 and [x['day_name'].split(' · ')[0] for x in it]==['Day 1','Day 2','Day 3']*16 and it[11]['day_name'].startswith('Day 3 · Easy') and all(dt.fromisoformat(x['planned_date']).strftime('%A').lower()==E("k=>{const[,w,d]=k.split('|'),p=db.clients[0].prg;return p.blk.wd[w.slice(1)][d].name.split(' ')[0].toLowerCase()}",x['key']) for x in it) and it[0]['exercises'][0]['w']!=it[3]['exercises'][0]['w'] and it[0]['planned_date']==mon,it[0])
    chk('H5 phases do not scale exact weeks',E("(()=>{const p=pgCp(db.clients[0].prg);p.blk.phases.forEach(h=>{h.vp=50;h.ip=50;h.rp='1';h.rest=9});const q=pgPlanDay(p,1,p.days[0])[0],e=p.blk.wd[1][p.days[0].id].ex[0];return q.s==e.s&&q.w==e.w&&q.r==e.r&&q.rest==e.rest})()"))
    E("go('client','c1')");pg.wait_for_timeout(200);E("pgWeek('c1',9)");pg.wait_for_timeout(300);chk('H6 the week view shows that week',"Back-off" in E("JSON.stringify(pgAt(db.clients[0].prg,9,db.clients[0].prg.days[0]).ex.map(e=>e.note))") and T().count('Squat')>=2,T()[:300])
    E("pgWxE('c1',9,0,1);pgF(1,'w','111')");pg.wait_for_timeout(200);chk('H7 editing one week changes that week only',E("(()=>{const p=db.clients[0].prg,d=p.days[0].id;return p.blk.wd[9][d].ex[1].w==='111'&&Object.keys(p.blk.wd).filter(k=>k!=9).every(k=>p.blk.wd[k][d].ex.every(e=>e.w!=='111'))})()"))
    E("while(SH.length)shClose();pgSaveLib('c1')");chk('H8 save to library keeps the weeks, including the edit',E("(()=>{const t=db.tpl.at(-1);return t.blk.wd[9][t.days[0].id].ex[1].w==='111'})()"))
    E("(()=>{const i=db.tpl.length-1;pgOpen('p',i,'','b');pgSetWeeks(18)})()");pg.wait_for_timeout(300)
    chk('H9 longer: the old weeks stay, new weeks are explicitly empty and are not published',E("(()=>{const t=db.tpl.at(-1);return t.blk.weeks===18&&t.days.every(d=>t.blk.wd[17][d.id].ex.length===0&&t.blk.wd[16][d.id].ex.length>0)&&pgPlanDay(t,17,t.days[0]).length===0&&pubBuild({prg:{...t,start:td()}}).items.length===48})()"))
    E("PE_.tab='d';PE_.wk=17;shR();pgWkCopy()");chk('H10 an empty week can be filled from the week before, with its own rows',E("(()=>{const t=db.tpl.at(-1),d=t.days[0].id,a=t.blk.wd[16][d].ex,b=t.blk.wd[17][d].ex;return a.length===b.length&&a[0].w===b[0].w&&a[0].id!==b[0].id})()"))
    E("pgSetWeeks(10)");pg.wait_for_timeout(300);w1=E("db.tpl.at(-1).blk.weeks");pg.click(".dlgb button:has-text('Remove')");pg.wait_for_timeout(300);chk('H11 shorter: asks first, then removes only the later weeks',w1==18 and E("Object.keys(db.tpl.at(-1).blk.wd).length")==10 and E("db.tpl.at(-1).blk.weeks")==10)
    E("while(SH.length)shClose();pgOpen('p',db.tpl.length-1);PE_.wk=2;PE_.d=0;pgDupDay()");pg.wait_for_timeout(300);E("pgOpen('p',db.tpl.length-1);PE_.wk=2;pgNewDay('Extra',[pgNew('Plank')])")
    chk('H12 days can be copied and added; a new day belongs to the shown week',E("(()=>{const t=db.tpl.at(-1),w=t.blk.wd;return t.days.length===5&&Object.keys(w).every(k=>w[k][t.days[1].id].ex.length===w[k][t.days[0].id].ex.length)&&w[2][t.days[4].id].ex.length===1&&w[1][t.days[4].id].ex.length===0})()"),E("db.tpl.at(-1).days.map(d=>d.name)"))
    E("while(SH.length)shClose()");chk('H13 backup, repair and restore keep exact weeks; damaged weeks are repaired, not fatal',E("(()=>{const o=cl_(bkD()),a=JSON.stringify(o.tpl);if(fixDb(o)!==0||JSON.stringify(o.tpl)!==a)return false;const d=o.tpl[1].days[0].id;o.tpl[1].blk.wd[1][d]={ex:5};o.tpl[1].blk.wd[2]=null;const n=fixDb(o);const q=cl_(bkD());q.tpl[1].blk.wd=[];fixDb(q);return n===2&&Array.isArray(o.tpl[1].blk.wd[1][d].ex)&&!q.tpl[1].blk.wd})()"))
    chk('H14 renaming or merging an exercise reaches the exact weeks, and the path can be followed back',E("(()=>{let n=0,ok=true;exRoots((e,p)=>{if(p.includes('|wd|')){n++;ok=ok&&exAt(p)===e}});return n>100&&ok})()"))
    old=E("(()=>{const t={id:'x',name:'Old',ex:[],days:[{id:'a',name:'A',ex:[{id:'e',n:'Row',s:'3',r:'8',w:'100',pr:{m:'w',a:'5',ev:'1',ok:true}}]}],blk:{weeks:4,rnd:2.5,ov:{'2|e':{w:'1'}},wo:0,phases:[mkPh('hyp',1,4)]}};return[1,2,3].map(k=>pgPlanDay(t,k,t.days[0])[0].w).join()})()");chk('H15 repeating programs work as before (progression and one-week edits)',old=='100,1,110',old)
    # ---------- I reference weights ----------
    E("db.clients[0].sessions=db.clients[0].sessions.filter(s=>!s.pid);db.clients[0].prg.start=new Date(Date.parse(td()+'T00:00Z')-14*864e5).toISOString().slice(0,10);sv();go('client','c1')");pg.wait_for_timeout(200)   # today = week 3
    E("mkS(td(),'p0w3')");E("(()=>{const s=db.clients[0].sessions.at(-1);s.ex[0].sl[0].d=true;const t=db.clients[0].prg;db.clients[0].sessions.push({id:'fin5',date:td(),fin:true,pid:t.id,pdi:t.days[0].id,pwk:5,name:'done early',ex:[{n:'Squat',v:'low-bar',s:'1',r:'5',w:'200',sl:[{r:'5',w:'200',d:true}]}]});CLG.map={L1:{id:'L1',local_client_id:'c1'}};CLG.list=[{id:'x',client_id:'L1',prescription_key:t.id+'|w6|'+t.days[0].id}];sv()})()")
    snapS=E("JSON.stringify(db.clients[0].sessions)");wk="(k,i)=>{const p=db.clients[0].prg;return p.blk.wd[k][p.days[i].id].ex.map(e=>e.w).join('/')}";bef={k:E("k=>(%s)(k,0)"%wk,k) for k in range(1,17)};benc=E("(%s)(10,1)"%wk)
    E("while(SH.length)shClose();pgCm('c1')");pg.wait_for_timeout(300);pg.click("text=Update reference weights");pg.wait_for_timeout(700)
    chk('I1 opens from the client program menu; nothing to save before a number is typed',pg.locator('#prgo').is_disabled() and 'have not been started' in T(),T()[:400])
    pg.fill("input[aria-label='New Squat in lb']",'340');pg.dispatch_event("input[aria-label='New Squat in lb']",'change');pg.wait_for_timeout(300);t=T();pg.screenshot(path=str(OUT/'program_import_refs.png'))
    chk('I2 preview: started (week 3), finished (week 5), client-logged (week 6) and past weeks are excluded, hand-changed weight too',all('Week %d ·'%k not in t for k in(1,2,3,5,6)) and 'Week 4 ·' in t and '3 started or finished workouts, 2 past workouts, 1 weight you changed by hand' in t,t[:200]+t[-400:])
    chk('I3 the preview alone changes nothing',{k:E("k=>(%s)(k,0)"%wk,k) for k in range(1,17)}==bef)
    pg.click(".pgc label:has-text('Week 8 ·') input");pg.wait_for_timeout(200)
    E("mkS(td(),'p0w7')");snapS=E("JSON.stringify(db.clients[0].sessions)")   # started while the sheet is open
    E("pgRefGo()");pg.wait_for_timeout(200);pg.click(".dlgb button:has-text('Recalculate')");pg.wait_for_timeout(500);aft={k:E("k=>(%s)(k,0)"%wk,k) for k in range(1,17)}
    chk('I4 only future, unstarted, ticked workouts changed',[k for k in aft if aft[k]!=bef[k]]==[4,9,10,11,12,13,14,15,16],[(k,bef[k],aft[k]) for k in aft if aft[k]!=bef[k]])
    chk('I5 new weight = percentage of the new reference, rounded to 5; bench and hand-set weight untouched',E("(()=>{const p=db.clients[0].prg,e=p.blk.wd[10][p.days[0].id].ex[0];return e.w===String(Math.round(340*e.imp.ld.pct/5)*5)&&e.imp.ld.rv===340&&p.blk.wd[9][p.days[0].id].ex[1].w==='111'&&p.blk.wd[3][p.days[0].id].ex[0].imp.ld.rv===310})()") and E("(%s)(10,1)"%wk)==benc)
    chk('I6 every logged or started workout is byte for byte the same',E("JSON.stringify(db.clients[0].sessions)")==snapS)
    chk('I7 restore point taken, reference stored, library copy unchanged',E("snaps().some(x=>x.why=='Before updating reference weights')&&db.clients[0].prg.blk.imp.refs.find(f=>f.key=='squat').value===340&&db.tpl[1].blk.imp.refs.find(f=>f.key=='squat').value===310") and E(sig+"(db.tpl[1])")==ref)
    E("pgTl('c1')");pg.wait_for_timeout(200);chk('I8 a tested max or profile change never recalculates by itself',E("(()=>{const a=JSON.stringify(db.clients[0].prg);db.clients[0].tm=[{n:'Squat',w:500,d:td()}];sv();return JSON.stringify(db.clients[0].prg)===a})()"));E("while(SH.length)shClose()")
    chk('I9 starting the next block copies the exact weeks and their percentage data',E("(()=>{const p=db.clients[0].prg,a=%s(p);pgNextBlk('c1');pgNbGo();const q=db.clients[0].prg;return q.id!==p.id&&JSON.stringify(%s(q))===JSON.stringify(a)&&db.clients[0].pgh.at(-1).id===p.id})()"%(sig,sig)));pg.wait_for_timeout(300)
    E("pgRefS('',1)");pg.wait_for_timeout(500);pg.fill("input[aria-label='New Deadlift in lb']",'400');pg.dispatch_event("input[aria-label='New Deadlift in lb']",'change');pg.wait_for_timeout(300);chk('I10 a library program: all weeks can be recalculated','Recalculate 16 workouts' in T(),T()[-200:])
    # ---------- J both real apps: share, client starts, coach recalculates, shares again ----------
    lib=tpl()[1];M.pws['coach@x.com']='coachpass1';M.pws['ana@x.com']='anapass123';sc=sess('coach@x.com');M.coach.add('uid-1');sess('ana@x.com')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Ana Test','auth':None,'status':'invited'};M.toks['ct']='L1'
    def app(url,init=None,args=None):
        c=b.new_context(viewport={'width':390,'height':844});c.route('https://clcgjcjitukirxtwhpay.supabase.co/**',cloud);q=c.new_page();q.on('pageerror',lambda e:errs.append(str(e)));q.goto(B+url)
        if init:q.evaluate(init,args);q.reload()
        q.wait_for_timeout(900);return q
    A=app('index.html','([d,s])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify({mig1:1}));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}));localStorage.setItem("tl_sbuid","uid-1");localStorage.setItem("tl_dirty","1")}',[{'clients':[{'id':'c1','name':'Ana Test','goal':'','inj':'','nt':'','bw':[],'sessions':[]}],'tpl':[lib]},sc])
    A.evaluate("()=>{const t=db.tpl[0];pgPut('c1',t.name,t.days,t.id,t.blk,1)}");A.wait_for_timeout(300)
    def share():
        A.evaluate("()=>{while(SH.length)shClose();view={t:'client',id:'c1',tab:'train'};R();invS()}");A.wait_for_timeout(1000);A.click("button:has-text('Share program with client'),button:has-text('Share latest changes')");A.wait_for_timeout(300);A.click("button:has-text('Share now')");A.wait_for_timeout(1200)
    share();call=M.calls[-1];s0=json.dumps(call)
    chk('J1 shared through the real button: 48 workouts, no import data or reference values',len(call['p_items'])==48 and '"imp"' not in s0 and '"refs"' not in s0 and 'Program!' not in s0 and 'per hand' not in s0)
    C=app('client/index.html');C.evaluate("localStorage.setItem('tlc_inv','ct')");C.reload();C.wait_for_timeout(600);C.fill('#em','ana@x.com');C.fill('#pw','anapass123');C.click('button.pr');C.wait_for_timeout(3500);C.evaluate("setTab('train')");C.wait_for_timeout(600)
    rx="(k,i)=>{const L=cxRowsWk(k);const r=L.find(x=>x.day_name.startsWith('Day 1'));return r.exercises[i].w}";w1=C.evaluate("(%s)(1,0)"%rx);w9=C.evaluate("(%s)(9,0)"%rx)
    chk('J2 the client app shows different numbers per week',C.evaluate("CXA.rx.length")==48 and w1!=w9 and w1==call['p_items'][0]['exercises'][0]['w'],(w1,w9))
    C.evaluate("startRx(cxRowsWk(1).find(x=>x.day_name.startsWith('Day 1')).key)");C.wait_for_timeout(400);mine="JSON.stringify(ensureOwn().sessions.find(s=>s.prx))";m0=C.evaluate(mine)
    A.evaluate("()=>{while(SH.length)shClose();pgRefS('c1',-1)}");A.wait_for_timeout(600);A.fill("input[aria-label='New Squat in lb']",'340');A.dispatch_event("input[aria-label='New Squat in lb']",'change');A.wait_for_timeout(300);A.click('#prgo');A.wait_for_timeout(200);A.click(".dlgb button:has-text('Recalculate')");A.wait_for_timeout(500)
    C.evaluate("cxLoadRx()");C.wait_for_timeout(500);chk('J3 nothing reaches the client until the coach shares again',C.evaluate("(%s)(9,0)"%rx)==w9)
    share();C.evaluate("cxLoadRx()");C.wait_for_timeout(800);n9=C.evaluate("(%s)(9,0)"%rx)
    chk('J4 after sharing, future workouts show the new weights; the workout open on the client phone keeps its old ones',float(n9)>float(w9) and C.evaluate(mine)==m0,(w9,n9))
    # ---------- L the coach's device is behind the client's phone ----------
    key=lambda k:A.evaluate("k=>{const p=db.clients[0].prg;return p.id+'|w'+k+'|'+p.days.find(d=>d.name.startsWith('Monday')).id}",k)
    aw=lambda k:A.evaluate("k=>{const p=db.clients[0].prg;return p.blk.wd[k][p.days.find(d=>d.name.startsWith('Monday')).id].ex[0].w}",k)
    local=lambda:A.evaluate("JSON.stringify([db.clients[0].prg,db.clients[0].sessions])")
    row=lambda k:next(r for r in M.rows if r['key']==key(k) and not r['superseded'])
    def op(v):
        A.evaluate("()=>{while(SH.length)shClose();pgRefS('c1',-1)}");A.wait_for_timeout(900);A.fill("input[aria-label='New Squat in lb']",str(v));A.dispatch_event("input[aria-label='New Squat in lb']",'change');A.wait_for_timeout(300)
    def ok_():A.click('#prgo');A.wait_for_timeout(200);A.click(".dlgb button:has-text('Recalculate')");A.wait_for_timeout(900)
    start="k=>startRx(cxRowsWk(k).find(x=>x.day_name.startsWith('Day 1')).key)"
    fin="k=>{const c=ensureOwn(),q=cxRowsWk(k).find(x=>x.day_name.startsWith('Day 1')).key,s=c.sessions.find(x=>x.prx&&x.prx.k==q);s.ex.forEach(e=>{e.sl.forEach(x=>x.d=true);sy(e)});s.fin=true;sv()}"
    C.evaluate(start,2);C.evaluate(start,3);C.evaluate(fin,3);C.wait_for_timeout(3500);lg=repr(M.logs);own="JSON.stringify(ensureOwn().sessions)";o0=C.evaluate(own)
    chk('L1 the phone reports which trainer workouts are open, by key only',M.cs['L1']['data'].get('op')==sorted([key(1),key(2)]) and [r['prescription_key'] for r in M.logs.values()]==[key(3)],M.cs['L1']['data'])
    stale=A.evaluate("k=>!db.clients[0].sessions.length&&!CLG.list.length",0);bw={k:aw(k) for k in range(1,8)};op(400);t=A.evaluate("SH.at(-1).querySelector('.sb').innerText")
    chk('L2 a coach device that never heard of them leaves them out of the preview',stale and all('Week %d · Day 1'%k not in t for k in(1,2,3)) and 'Week 4 · Day 1' in t and '3 started or finished workouts' in t,(stale,t[:300],t[-300:]))
    C.evaluate(start,4);C.wait_for_timeout(3000);o0=C.evaluate(own);ok_()   # started after the preview was drawn
    af={k:aw(k) for k in range(1,8)};chk('L3 a workout started after the preview opened is caught at confirmation; later ones change',all(af[k]==bw[k] for k in(1,2,3,4)) and all(af[k]!=bw[k] for k in(5,6,7)),(bw,af))
    before=local();op(420);NET['off']=True;ok_();e=A.evaluate("(document.getElementById('prerr')||{}).innerText||''")
    chk('L4 no certain answer from the cloud: nothing is recalculated, and it says so',local()==before and 'Nothing was changed' in e,e)
    r4=copy.deepcopy(row(4));r3=copy.deepcopy(row(3));n=len(M.calls);share();chk('L5 no certain answer from the cloud: nothing is shared',len(M.calls)==n and row(4)==r4)
    NET['off']=False;A.evaluate("()=>{const p=db.clients[0].prg,d=p.days.find(x=>x.name.startsWith('Monday')).id;[3,4].forEach(k=>p.blk.wd[k][d].ex[0].w='999');sv();INV.busy=0}");r5=row(5)['version']
    # three: week 1 was recalculated in J before the phone had reported it as open
    share();tt=A.evaluate("document.body.innerText");sent={x['key']:x for x in M.calls[-1]['p_items']}
    chk('L6 sharing keeps started and finished workouts exactly as the client has them, and still updates future ones',len(M.calls)==n+1 and row(3)==r3 and row(4)==r4 and row(5)['version']==r5+1 and sent[key(4)]['exercises']==r4['exercises'] and '3 started or finished workouts kept' in tt,(row(4),tt[-300:]))
    C.evaluate("cxLoadRx()");C.wait_for_timeout(600);chk('L7 the client\'s own workouts and the logs in the cloud are byte for byte the same',C.evaluate(own)==o0 and repr(M.logs)==lg)
    before=local();op(430);A.evaluate("localStorage.removeItem('tl_sb')");ok_();e=A.evaluate("(document.getElementById('prerr')||{}).innerText||''")
    chk('L8 signed out, with a client who has the app: nothing is recalculated',local()==before and 'Sign in to Cloud sync' in e,e)
    # ---------- K past dates inside the current week ----------
    dx=b.new_context(viewport={'width':390,'height':844});dx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);D=dx.new_page();D.on('pageerror',lambda e:errs.append(str(e)))
    D.clock.set_fixed_time(datetime.datetime(2027,1,20,12,0));D.goto(B+'index.html')   # a Wednesday; week 3 of a program that starts on Monday January 4
    names=['Monday · A','Tuesday · B','Wednesday · C','Friday · D','Day 5'];mk=lambda:{'id':'P','name':'Dated','start':'2027-01-04','days':[{'id':'d%d'%i,'name':x,'ex':[]} for i,x in enumerate(names)],
      'blk':{'weeks':4,'wo':0,'rnd':5,'ov':{},'phases':[],'imp':{'v':1,'refs':[{'key':'squat','label':'Squat','value':300}]},'wd':{str(k):{'d%d'%i:{'name':x,'ex':[{'id':'e%d_%d'%(k,i),'n':'Squat','s':'3','r':'5','w':'150','imp':{'w':'150','ld':{'k':'percent','pct':.5,'ref':'squat','rv':300,'rnd':5}}}]} for i,x in enumerate(names)} for k in range(1,5)}}}
    D.evaluate("d=>{localStorage.clear();localStorage.setItem('trainerlog1',JSON.stringify(d));localStorage.setItem('tlp',JSON.stringify({mig1:1}))}",{'clients':[{'id':'c1','name':'Ana Test','goal':'','inj':'','nt':'','bw':[],'sessions':[],'prg':mk()}],'tpl':[]});D.reload();D.wait_for_timeout(900)
    why="()=>{const c=db.clients[0],p=c.prg,o={};[1,2,3,4].forEach(k=>o[k]=p.days.map(d=>pgRefNo(p,c,k,d.id)))"+";return o}";w=D.evaluate(why)
    chk('K1 earlier days of this week are past; today, later days and days without a weekday are not',w=={'1':['past']*5,'2':['past']*5,'3':['past','past','','',''],'4':['']*5},w)
    D.evaluate("pgRefS('c1',-1)");D.wait_for_timeout(600);D.fill("input[aria-label='New Squat in lb']",'400');D.dispatch_event("input[aria-label='New Squat in lb']",'change');D.wait_for_timeout(300);t=D.evaluate("SH.at(-1).querySelector('.sb').innerText")
    D.click('#prgo');D.wait_for_timeout(200);D.click(".dlgb button:has-text('Recalculate')");D.wait_for_timeout(500);w=D.evaluate("(()=>{const p=db.clients[0].prg;return [1,2,3,4].map(k=>p.days.map(d=>p.blk.wd[k][d.id].ex[0].w).join())})()")
    chk('K2 only workouts from today on are recalculated',w==['150,150,150,150,150']*2+['150,150,200,200,200','200,200,200,200,200'] and '12 past workouts' in t,(w,t[-300:]))
    D.clock.set_fixed_time(datetime.datetime(2027,2,3,12,0));w=D.evaluate(why);chk('K3 after the last week every workout is past',all(x=='past' for v in w.values() for x in v),w)
    D.clock.set_fixed_time(datetime.datetime(2027,1,1,12,0));w=D.evaluate(why);chk('K4 before the start date nothing is past',all(x=='' for v in w.values() for x in v),w)
    chk('Z1 no JavaScript errors',not errs,errs[:5])
    b.close()
print('%d checks: %d failed'%(len(H.res),sum(1 for x in H.res if x.startswith('FAIL'))))
print('ALL PASSED' if H.ok else 'NOT ALL PASSED');sys.exit(0 if H.ok else 1)
