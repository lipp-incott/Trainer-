#!/usr/bin/env python3
"""Library 1.2.7 END-TO-END run that replaces the manual staging checklist (no Supabase project is touched).
Stack: real PostgreSQL 16 + real PostgREST + local Supabase-Auth stand-in (stack.py); the UNMODIFIED coach and client apps
run in Chromium, signed in as simulated coach and client accounts, exactly as a person would use them.
Story: a 1.2.6 database with real 1.2.6 usage -> 1.2.7 migration -> old app copies -> 1.2.7 apps -> race -> security
-> rollback -> 1.2.7 app falling back -> re-apply. Exit 0 only if every check passed.
Env: PGHOST PGPORT PGUSER PGRST_BIN, TL_WWW (folder with v124/ v125/ v126/ v127/ app copies; TL_NEW picks the newest-app slot, default v127, see README.md)."""
import os,sys,json,datetime,time,traceback,faulthandler,signal
faulthandler.register(signal.SIGUSR1)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stack as S
from playwright.sync_api import sync_playwright
WWW=os.environ.get('TL_WWW','/tmp/e2e_www');open(os.path.join(WWW,'blank.html'),'w').write('<!doctype html><title>blank</title>')
NEW=os.environ.get('TL_NEW','v127')  # slot of the newest app under test (TL_NEW=v128 for the 1.2.8 candidate)
RES=[];ERRS=[]
def chk(n,c,i=''):
    RES.append((n,bool(c)));print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:900]),flush=True)
def note(t):print('     · '+t,flush=True)
today=datetime.date.today();start=(today-datetime.timedelta(days=7)).isoformat()
DB={'clients':[{'id':'c1','name':'Qian Li','goal':'','inj':'knee private','nt':'PRIVATE NOTE','bw':[],'gd':3,'sessions':[],
  'prg':{'id':'pg1','src':'','name':'Block','start':start,'days':[{'id':'d1','name':'Push','ex':[{'id':'e1','n':'Bench Press','s':'3','r':'5','w':'100'}]}]}}],'tpl':[]}
DB2={'clients':[{'id':'cb','name':'Bob','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],'prg':None}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1}
COACH,QIAN,COACH2,BOB='coach@e2e.test','qian@e2e.test','coach2@e2e.test','bob@e2e.test'
FUNCS="select p.oid::regprocedure::text f,md5(pg_get_functiondef(p.oid)) d,coalesce(p.proacl::text,'') a from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.proname in ('guard_logs','mark_log_imported','mark_log_imported_rev') order by 1"
ROWS="select id,md5(data::text) d,status,updated_at,imported_at,finished_at from workout_logs order by id"
def fns():   # privileges compared as a set: PostgreSQL may list the same grants in a different order after revoke/grant
    return [dict(r,a=sorted(r['a'].strip('{}').split(','))) for r in S.qj(FUNCS)]
def has_rev():return S.q("select count(*) from information_schema.columns where table_name='workout_logs' and column_name='rev'")=='1'
def rows():return {r['id']:r for r in S.qj("select id,updated_at,imported_at,data->'s'->'ex'->0->'sl'->0->>'w' w"+(",rev,imported_rev" if has_rev() else "")+" from workout_logs")}
S.build_126();S.start_api();W=S.serve(WWW)
S.add_user(COACH,'coachpass1','coach');S.add_user(QIAN,'qianpass12');S.add_user(COACH2,'coachpass2','coach');S.add_user(BOB,'bobpass123')
try:
 with sync_playwright() as pw:
  br=pw.chromium.launch()
  def device():
    c=br.new_context(viewport={'width':390,'height':800});c.route(S.SUPA+'/**',S.handler);return c
  def open_(ctx,path,tag):
    pg=ctx.new_page();pg.on('pageerror',lambda e:ERRS.append(tag+': '+str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(W+path);pg.wait_for_timeout(1200);return pg
  def seed(ctx,kv):
    pg=open_(ctx,'blank.html','seed');pg.evaluate("(kv)=>{for(const k in kv)localStorage.setItem(k,typeof kv[k]=='string'?kv[k]:JSON.stringify(kv[k]))}",kv);pg.close()
  # ---------------- PHASE 1: today's live setup: 1.2.6 database, 1.2.6 apps ----------------
  print('== Phase 1: 1.2.6 database + 1.2.6 apps (what is live today)',flush=True)
  FN126=fns()
  coachDev=device();seed(coachDev,{'trainerlog1':DB,'tlp':PREF})
  A=open_(coachDev,'v126/index.html','coach126')
  A.evaluate("sbS()");A.wait_for_timeout(300);A.fill('#sbe',COACH);A.fill('#sbpw','coachpass1');A.evaluate("sbPw('in')");A.wait_for_timeout(2000)
  A.evaluate("acctGo('move')");A.wait_for_timeout(400);A.click("button:has-text('Add data')");A.wait_for_timeout(3500)
  docs=S.qj("select kind,id from tl_docs order by 1,2")
  chk('E1 coach signs in through the app sign-in sheet (password), adds the device data; client, templates and prefs land in the cloud (tl_docs)',A.evaluate("ready&&!!sbSes()") and len(docs)==3,docs)
  tok=A.evaluate("(async()=>await (await sbReq('rpc/create_invite',{method:'POST',body:JSON.stringify({p_local_client_id:'c1',p_display_name:'Qian Li'})})).json())()")
  A.evaluate("(id)=>{shClose();view={t:'client',id,tab:'train'};R();invS()}",'c1');A.wait_for_timeout(1000)
  A.click("button:has-text('Share program with client'),button:has-text('Share latest changes')");A.wait_for_timeout(300);A.click("button:has-text('Share now')");A.wait_for_timeout(1800)
  chk('E2 coach shares the program (real publish_program): one published program with its prescribed workouts',S.q("select count(*) from published_programs")=='1' and int(S.q("select count(*) from prescribed_workouts"))>=1)
  clientDev=device();seed(clientDev,{'tlc_inv':tok})
  C=open_(clientDev,'v126/client/index.html','client126');C.fill('#em',QIAN);C.fill('#pw','qianpass12');C.click('button.pr');C.wait_for_timeout(3500)
  link=S.qj("select id,status,auth_user_id from client_links where local_client_id='c1'")[0];LID=link['id']
  chk('E3 client opens the invite link, signs in, is linked (real redeem_invite) and lands in the client app',C.url.endswith('/client/app.html') and link['status']=='active' and link['auth_user_id']==S.USERS[QIAN]['id'],(C.url,link))
  C.evaluate("setTab('train')");C.wait_for_timeout(2500)
  NRX=[0]
  def finish(pg,w):
    """Client logs a workout in the client app: the first one from the trainer's prescribed day, later ones as a blank workout
    with Bench Press added (the prescribed day can be done once). All sets ticked, then Finish (s.fin, sv) - the app uploads it."""
    ids0=pg.evaluate("db.clients[0].sessions.map(x=>x.id)")
    pg.evaluate("setTab('train')");pg.wait_for_timeout(1200);pg.evaluate("startW()");pg.wait_for_timeout(400)
    if not NRX[0]:pg.click(".stw button.stc:has-text('From your trainer')");NRX[0]=1
    else:pg.click(".stw button.stc[onclick=\"stGo('b')\"]")
    pg.wait_for_timeout(900)
    new=[x for x in pg.evaluate("db.clients[0].sessions.map(x=>x.id)") if x not in ids0]
    assert len(new)==1,("expected one new workout",new);sid=new[0]
    pg.evaluate("""([id,w])=>{const s=db.clients[0].sessions.find(x=>x.id==id);
      if(!s.ex.length)s.ex.push({n:'Bench Press',s:'3',r:'5',w:w,rpe:'',note:'',sl:[{w:w,r:'5',d:false},{w:w,r:'5',d:false},{w:w,r:'5',d:false}]});
      s.ex.forEach(e=>{e.sl.forEach(x=>{x.d=true;x.w=w;x.r='5'});sy(e)});s.fin=true;sv()}""",[sid,str(w)]);pg.wait_for_timeout(4500)
    return sid
  def edit(pg,sid,w):
    pg.evaluate("([id,w])=>{const s=db.clients[0].sessions.find(x=>x.id==id);s.ex.forEach(e=>{e.sl.forEach(x=>{x.w=w});sy(e)});sv()}",[sid,str(w)]);pg.wait_for_timeout(4500)
  def fetch(pg,t=3500):pg.evaluate("clgFetch()");pg.wait_for_timeout(t)
  def cs(pg,sid):return pg.evaluate("(id)=>db.clients.find(c=>c.id=='c1').sessions.filter(x=>x.id=='cl_'+id).map(x=>x.ex[0].sl[0].w)",sid)
  def imc(pg):return pg.evaluate("(db.clients.find(c=>c.id=='c1').imc||[]).filter(x=>!x.res).map(x=>x.sid)")
  W1=finish(C,101);r=rows()
  chk('E4 client finishes workout W1 (101 lb) in the client app: it is in workout_logs, not yet received',W1 in r and r[W1]['w']=='101' and r[W1]['imported_at'] is None,r)
  fetch(A);r=rows()
  chk('E5 coach app imports W1 once and acknowledges it with the 1.2.6 seen-time function (imported_at set)',cs(A,W1)==['101'] and r[W1]['imported_at'] is not None,(cs(A,W1),r[W1]))
  W2=finish(C,102);fetch(A);edit(C,W2,112);fetch(A);r=rows()
  note('W2 after the client edited it (102 -> 112) and the coach synced again: coach copy %s, held for review %s'%(cs(A,W2),imc(A)))
  chk('E6 client edits W2 after the coach received it (102 -> 112): the coach app picks up the change, still ONE copy',len(cs(A,W2))==1 and (cs(A,W2)==['112'] or W2 in [x[3:] for x in imc(A)]),(cs(A,W2),imc(A)))
  W3=finish(C,103);fetch(A)
  A.close()   # the coach is away for the rest of phase 1
  # A hidden revision, the 1.2.6 race outcome (reproduced for real by sql/sandbox127/repro_126.py): new content, but updated_at not after imported_at.
  S.psql("set session_replication_role=replica; update public.workout_logs set data=jsonb_set(data,'{s,ex,0,sl,0,w}','\"133\"') where id='%s'; update public.workout_logs set updated_at=imported_at where id='%s'"%(W3,W3),user=S.PG['user'])
  r=rows();chk('E7 setup: W3 carries a hidden revision (cloud 133 lb, coach has 103, updated_at not after imported_at) - the state the 1.2.6 race leaves behind',r[W3]['w']=='133' and r[W3]['updated_at']<=r[W3]['imported_at'],r[W3])
  W4=finish(C,104);r=rows()
  chk('E8 W4 finished while the coach app is closed: waiting in the cloud',r[W4]['imported_at'] is None,r[W4])
  # coach2 + Bob (old app copies later): Bob is linked through the real invite functions, his workout is the shape the client app sends
  t2=S.token_for(COACH2);tb=S.token_for(BOB)
  tok2=S.api('POST','rpc/create_invite',t2,{'p_local_client_id':'cb','p_display_name':'Bob'})[1];S.api('POST','rpc/redeem_invite',tb,{'p_token':tok2})
  LB=S.qj("select id from client_links where local_client_id='cb'")[0]['id']
  src=S.qj("select data,log_date,status,source,prescription_key from workout_logs where id='%s'"%W1)[0]
  for bid in ('b124','b125'):
    st,_=S.api('POST','workout_logs',tb,{'client_id':LB,'id':bid,'log_date':src['log_date'],'status':'finished','source':src['source'],'data':src['data'],'finished_at':datetime.datetime.now(datetime.UTC).isoformat()})
  chk('E9 setup: second coach and client (Bob) linked through the real invite functions; Bob has two waiting workouts',S.q("select count(*) from workout_logs where client_id='%s' and imported_at is null"%LB)=='2')
  # a Library 1.2.5 "check again" entry left on the coach device for W1
  seed(coachDev,{'tl_clgver':{LID+'/'+W1:rows()[W1]['updated_at']}})
  if os.environ.get('E2E_STOP')=='1':raise SystemExit
  # ---------------- PHASE 2: run the 1.2.7 migration, old apps keep working ----------------
  print('== Phase 2: 1.2.7 migration on the 1.2.6 database; old app copies',flush=True)
  before=S.qj(ROWS);S.run_sql_file('migrations/lib127_revision_guard.sql');after=S.qj(ROWS);r=rows()
  chk('E10 migration runs as the non-superuser owner (as in the Supabase SQL editor); not one workout\'s data, status or times changed',before==after,[(a,b) for a,b in zip(before,after) if a!=b])
  zero=sorted(k for k,v in r.items() if v['imported_rev']==0);nul=sorted(k for k,v in r.items() if v['imported_rev'] is None)
  chk('E11 every row is revision 1; every acknowledged row is marked "check again" (imported_rev 0: W1, W2, W3); waiting rows stay waiting (W4, Bob\'s two)',all(v['rev']==1 for v in r.values()) and zero==sorted([W1,W2,W3]) and nul==sorted([W4,'b124','b125']),(zero,nul))
  W5=finish(C,105);r=rows()
  chk('E12 the OLD 1.2.6 client app still saves new workouts on the 1.2.7 database (W5: revision 1, waiting)',r[W5]['rev']==1 and r[W5]['imported_rev'] is None and r[W5]['w']=='105',r[W5])
  edit(C,W2,122);r=rows()
  chk('E13 the OLD 1.2.6 client app edits W2 (112 -> 122): revision 2, waiting again (its "check again" mark becomes "waiting"), time moved forward',r[W2]['rev']==2 and r[W2]['imported_rev'] is None and r[W2]['updated_at']>r[W2]['imported_at'] and r[W2]['w']=='122',r[W2])
  for v in ('124','125'):
    d=device();seed(d,{'trainerlog1':DB2,'tlp':PREF,'tl_sb':{'at':S.token_for(COACH2),'rt':'rt.'+S.USERS[COACH2]['id'],'exp':int(time.time()*1000)+3600000,'uid':S.USERS[COACH2]['id'],'email':COACH2}})
    l0=len(S.LOG);O=open_(d,'v%s/index.html'%v,'coach'+v);e0=len(ERRS);O.wait_for_timeout(1500)
    fetch(O);n1=O.evaluate("(id)=>db.clients[0].sessions.filter(x=>x.id=='cl_'+id).length",'b'+v);fetch(O);n2=O.evaluate("(id)=>db.clients[0].sessions.filter(x=>x.id=='cl_'+id).length",'b'+v)
    rb=S.qj("select id,imported_at,imported_rev,rev from workout_logs where id='b%s'"%v)[0];acks=[(x[2],x[3][:90]) for x in S.LOG[l0:] if x[1].startswith('rpc/mark_log')]
    note('Library %s app acknowledgement calls: %s'%(v,acks))
    if v=='124':chk('E14 Library 1.2.4 coach app copy on the 1.2.7 database (old function retired): Bob\'s workout is kept on that device once, nothing is marked received (its legacy call is refused), no crash',n1==1 and n2==1 and rb['imported_at'] is None and acks and all(a[0] in (401,403) for a in acks) and len(ERRS)==e0,(n1,n2,rb,acks,ERRS[e0:]))
    else:chk('E15 Library 1.2.5 coach app copy: imports Bob\'s workout once and acknowledges it with the 1.2.6 function (imported_rev = rev)',n1==1 and n2==1 and rb['imported_at'] is not None and rb['imported_rev']==rb['rev'] and len(ERRS)==e0,(n1,n2,rb,ERRS[e0:]))
    d.close()
  A=open_(coachDev,'v126/index.html','coach126');A.wait_for_timeout(1500);fetch(A);r=rows()
  chk('E16 the OLD 1.2.6 coach app on the 1.2.7 database: imports W4 and W5 once and acknowledges them (imported_rev = rev); W2 change picked up',cs(A,W4)==['104'] and cs(A,W5)==['105'] and r[W4]['imported_rev']==1 and r[W5]['imported_rev']==1 and len(cs(A,W2))==1 and r[W2]['imported_rev']==2,(cs(A,W4),cs(A,W5),cs(A,W2),r[W4],r[W5],r[W2]))
  chk('E17 (known limit of the old app) the 1.2.6 coach app still cannot see W3\'s hidden revision: coach copy stays 103 - this is what the 1.2.7 app repairs',cs(A,W3)==['103'] and r[W3]['imported_rev']==0,(cs(A,W3),r[W3]))
  A.close()
  if os.environ.get('E2E_STOP')=='2':raise SystemExit
  # ---------------- PHASE 3: 1.2.7 apps ----------------
  print('== Phase 3: 1.2.7 coach and client apps',flush=True)
  A=open_(coachDev,NEW+'/index.html','coach127');A.wait_for_timeout(4000);r=rows()
  ver=A.evaluate("localStorage.getItem('tl_clgver')")
  chk('E18 1.2.7 coach app (same device, upgraded): the 1.2.5 "check again" entry for W1 is resolved and removed',not ver or LID+'/'+W1 not in ver,ver)
  chk('E19 reconciliation: W1 (identical on the device) is confirmed silently; no row is left marked "check again"',r[W1]['imported_rev']==r[W1]['rev'] and not [k for k,v in r.items() if v['imported_rev']==0] and W1 not in [x[3:] for x in imc(A)],(r[W1],[k for k,v in r.items() if v['imported_rev']==0]))
  chk('E20 reconciliation: W3\'s hidden revision (133 lb) is FOUND and held for the coach to review; the coach\'s 103 copy is not overwritten silently; one copy',cs(A,W3)==['103'] and W3 in [x[3:] for x in imc(A)] and r[W3]['imported_rev']==r[W3]['rev'],(cs(A,W3),imc(A),r[W3]))
  C.goto(W+NEW+'/client/app.html');C.wait_for_timeout(2500)
  W6=finish(C,106);fetch(A);r=rows()
  calls=[l for l in S.LOG if l[1].startswith('rpc/mark_log_imported')]
  chk('E21 1.2.7 client app + 1.2.7 coach app: W6 imported once and acknowledged with mark_log_imported_rev (imported_rev = rev); no legacy call ever',cs(A,W6)==['106'] and r[W6]['imported_rev']==r[W6]['rev']==1 and calls[-1][1]=='rpc/mark_log_imported_rev' and not any(c[1]=='rpc/mark_log_imported' and c[2]==200 and 'p_seen_updated_at' not in c[4] for c in calls),(cs(A,W6),r[W6],calls[-3:]))
  # RACE, end to end: the coach app's acknowledgement is parked; meanwhile the client edits the workout in the client app and it uploads
  W7=finish(C,107);S.HOLD['rpc/mark_log_imported_rev']=1;A.evaluate("clgFetch(),0")   # do not wait for it: its acknowledgement is parked
  for _ in range(40):
    if S.HELD:break
    A.wait_for_timeout(250)
  held=bool(S.HELD);print('     . ack parked:',held,flush=True);edit(C,W7,117);print('     . client edit done',flush=True);mid=rows()[W7];S.release();A.wait_for_timeout(4500);r=rows()
  chk('E22 RACE: the client edits W7 (107 -> 117, revision 2) while the coach app is acknowledging revision 1: the server refuses the stale acknowledgement, the app re-reads, imports 117 and acknowledges revision 2; one copy',held and mid['rev']==2 and cs(A,W7)==['117'] and r[W7]['imported_rev']==2,(held,mid,cs(A,W7),r[W7]))
  if os.environ.get('E2E_STOP')=='3':raise SystemExit
  # ---------------- security through the real API with real tokens ----------------
  tc,tq,ta=S.token_for(COACH),S.token_for(QIAN),S.token_for(None,'anon')
  st,b=S.api('PATCH','workout_logs?id=eq.'+W1,tc,{'data':{'v':2,'s':{'hacked':1}}},{'Prefer':'return=representation'})
  chk('E23 coach changes a client workout directly through the API: refused, nothing changed',st>=400 or b==[] ,(st,b));chk('E23b W1 unchanged after that attempt',rows()[W1]['w']=='101')
  st,b=S.api('PATCH','workout_logs?id=eq.'+W6,tc,{'imported_at':None,'imported_rev':None},{'Prefer':'return=representation'})
  chk('E24 coach rewrites the received marks directly through the API: refused',(st>=400 or b==[]) and rows()[W6]['imported_rev']==1,(st,b))
  st,b=S.api('PATCH','workout_logs?id=eq.'+W6,tq,{'imported_rev':999,'rev':999},{'Prefer':'return=representation'});r6=rows()[W6]
  chk('E25 client tries to set the revision numbers itself: they are not taken (rev counts by itself, imported_rev is not the client\'s to set)',r6['rev']!=999 and r6['imported_rev']!=999,(st,r6))
  st,b=S.api('POST','rpc/mark_log_imported_rev',tq,{'p_client_id':LID,'p_log_id':W6,'p_seen_rev':r6['rev']})
  chk('E26 client cannot call the coach acknowledgement function',st>=400 or b is False,(st,b))
  st,b=S.api('POST','rpc/mark_log_imported',tc,{'p_client_id':LID,'p_log_id':W6})
  chk('E27 the retired legacy 2-argument function is refused for signed-in users',st in (401,403) or (st>=400 and 'permission' in json.dumps(b)),(st,b))
  for tb_ in ('tl_schema_backup','tl_ack_calls'):
    st1,b1=S.api('GET',tb_,tc);st2,b2=S.api('GET',tb_,ta)
    chk('E28 private table %s is unreachable through the API (signed in and anonymous)'%tb_,st1>=400 and st2>=400,(st1,b1,st2,b2))
  st,b=S.api('POST','rpc/tl_ack_note',tc,{'p_fn':'x'});chk('E29 the private counter function tl_ack_note cannot be called through the API',st>=400,(st,b))
  st,b=S.api('GET','workout_logs?select=id',S.token_for(BOB));chk('E30 another client (Bob) sees only his own workouts, none of Qian\'s',all(x['id'].startswith('b') for x in b) and len(b)==2,b)
  st,b=S.api('GET','workout_logs?select=id',ta);chk('E31 anonymous requests read nothing',st>=400 or b==[],(st,b))
  leak=[t for t in ('workout_logs','published_programs','prescribed_workouts','client_links','client_state') if 'PRIVATE NOTE' in json.dumps(S.api('GET',t,tq)[1]) or 'knee private' in json.dumps(S.api('GET',t,tq)[1])]
  chk('E32 the coach\'s private notes and injuries never reach anything the client can read',not leak,leak)
  # rest timer preferences survive the real cloud round trip (item 7)
  A.evaluate("()=>{pref.rtOff=1;pref.rest={'Bench Press':{w:210}};setP('rtOff',1);setP('rest',pref.rest)}");A.wait_for_timeout(4000)
  d=device();seed(d,{'tl_sb':{'at':tc,'rt':'rt.'+S.USERS[COACH]['id'],'exp':int(time.time()*1000)+3600000,'uid':S.USERS[COACH]['id'],'email':COACH}})
  A2=open_(d,NEW+'/index.html','coach127b');A2.wait_for_timeout(4000);pf=A2.evaluate("[pref.rtOff,JSON.stringify(pref.rest||{})]");d.close()
  chk('E33 rest timer "off" and a per-exercise rest override saved on one device come back identical on a second device',pf==[1,'{"Bench Press":{"w":210}}'],pf)
  # ---------------- PHASE 4: rollback ----------------
  print('== Phase 4: rollback to 1.2.6',flush=True)
  before=S.qj(ROWS);S.run_sql_file('migrations/lib127_rollback.sql');after=S.qj(ROWS)
  chk('E34 rollback runs as the owner; not one workout\'s data, status or times changed',before==after,[(a,b) for a,b in zip(before,after) if a!=b])
  chk('E35 rollback restores the exact 1.2.6 functions and permissions (guard_logs and both mark_log_imported, same definition and grants) and removes the 1.2.7 additions',fns()==FN126 and not has_rev() and S.q("select count(*) from pg_class where relname in ('tl_schema_backup','tl_ack_calls')")=='0',(fns(),FN126))
  W8=finish(C,108);fetch(A);r=rows()
  chk('E36 1.2.7 coach app on the rolled-back database: notices the missing columns, imports W8 once and acknowledges it with the 1.2.6 function',cs(A,W8)==['108'] and r[W8]['imported_at'] is not None and A.evaluate("CLG.norev")==1,(cs(A,W8),r[W8]))
  A.close();A=open_(coachDev,'v126/index.html','coach126');W9=finish(C,109);fetch(A);r=rows()
  chk('E37 1.2.6 coach app on the rolled-back database works as before (W9 imported and acknowledged)',cs(A,W9)==['109'] and r[W9]['imported_at'] is not None,(cs(A,W9),r[W9]))
  A.close()
  # ---------------- PHASE 5: re-apply ----------------
  print('== Phase 5: re-apply 1.2.7',flush=True)
  before=S.qj(ROWS);S.run_sql_file('migrations/lib127_revision_guard.sql');after=S.qj(ROWS)
  chk('E38 re-applying the migration after a rollback changes no workout data',before==after)
  A=open_(coachDev,NEW+'/index.html','coach127');A.wait_for_timeout(4500);r=rows()
  q0=[k for k,v in r.items() if v['imported_rev']==0 and not k.startswith('b')]
  chk('E39 1.2.7 coach app reconciles again: every acknowledged Qian row confirmed silently (device copy identical), nothing new held for review',not q0 and sorted(imc(A))==['cl_'+W3],(q0,imc(A)))
  allw={W1:'101',W2:'122',W3:'103',W4:'104',W5:'105',W6:'106',W7:'117',W8:'108',W9:'109'}
  got={k:cs(A,k) for k in allw}
  chk('E40 every workout the client finished is on the coach device exactly once with its latest content (W3 keeps 103 with 133 waiting for review)',all(got[k]==[v] for k,v in allw.items()),got)
  A.close()
except SystemExit:pass
except Exception:traceback.print_exc();chk('E99 the run completed without an unexpected error',False)
finally:S.stop_api()
chk('E41 no JavaScript errors in any app page',not ERRS,ERRS)
chk('E42 every request was answered by the local stand-ins (no unknown auth/API path, nothing sent elsewhere)',not S.UNKNOWN,S.UNKNOWN)
n=sum(1 for _,o in RES if o);print('\nE2E 1.2.7: %d passed, %d failed, %d checks'%(n,len(RES)-n,len(RES)))
sys.exit(0 if n==len(RES) else 1)
