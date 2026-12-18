#!/usr/bin/env python3
"""Library 1.2.7 database verification on a REAL PostgreSQL (throw-away database tl_sandbox; never Supabase).
Builds: Supabase stand-ins + unmodified phase 0,2,3,4,5,6 + lib126 migration, puts 1.2.6-era rows in place, then applies
lib127_revision_guard.sql and checks upgrade, behaviour, concurrency, old-app compatibility, legacy retirement and rollback.
Env: PGHOST PGPORT PGUSER (superuser on a scratch server). Exit 0 only if every check passed."""
import os,sys,json,time,uuid,random,threading,subprocess,psycopg2
HERE=os.path.dirname(os.path.abspath(__file__));SB=os.path.join(HERE,'..','sandbox');MIG=os.path.join(HERE,'..','migrations')
DSN=dict(host=os.environ.get('PGHOST','127.0.0.1'),port=int(os.environ.get('PGPORT','54326')),user=os.environ.get('PGUSER','postgres'),dbname='tl_sandbox')
RES=[]
def chk(name,ok,info=''):
    RES.append((name,bool(ok)));print(('PASS ' if ok else 'FAIL ')+name+('' if ok else '  -> '+str(info)),flush=True)
def psql_file(p):
    r=subprocess.run(['psql','-q','-v','ON_ERROR_STOP=1','-d','tl_sandbox','-f',p],capture_output=True,text=True)
    if r.returncode:raise SystemExit('SQL failed: %s\n%s'%(p,r.stderr))
# ---------- build ----------
subprocess.run(['psql','-qc','drop database if exists tl_sandbox','-d','postgres'],capture_output=True)
subprocess.run(['psql','-qc','create database tl_sandbox','-d','postgres'],check=True,capture_output=True)
for f in ['00_supabase_stubs.sql','original/phase0_client_app.sql','original/phase2_publish.sql','original/phase3_logs.sql','original/phase4_solo.sql','original/phase5_autosync.sql','original/phase6_hardening.sql']:
    psql_file(os.path.join(SB,f))
psql_file(os.path.join(MIG,'lib126_mark_log_imported_revision_safe.sql'))
def conn(uid=None,role='authenticated',auto=True):
    c=psycopg2.connect(**DSN);c.autocommit=auto;cur=c.cursor()
    if role!='postgres':
        cur.execute('set role '+role)
        if uid:cur.execute("select set_config('request.jwt.claim.sub',%s,false),set_config('request.jwt.claims',%s,false)",(uid,json.dumps({'sub':uid,'role':role})))
    return c,cur
A,ac=conn(role='postgres')
def q(sql,*a):ac.execute(sql,a);return ac.fetchall() if ac.description else None
U={k:str(uuid.uuid4()) for k in ['coach1','coach2','alice','bob']}
for k,v in U.items():q("insert into auth.users(id,email) values(%s,%s)",v,k+'@example.test')
q("insert into public.profiles(user_id,role) values(%s,'coach'),(%s,'coach'),(%s,'client'),(%s,'client')",U['coach1'],U['coach2'],U['alice'],U['bob'])
L={}
for cl,co in [('alice','coach1'),('bob','coach2')]:
    L[cl]=q("insert into public.client_links(coach_id,local_client_id,display_name,auth_user_id,status) values(%s,%s,%s,%s,'active') returning id",U[co],'c_'+cl,cl,U[cl])[0][0]
def put(who,lid,note,status='finished',extra=None):
    c,cur=conn(U[who]);d={'note':note}
    cols="client_id,id,log_date,status,data"+(",".join(['']+list(extra)) if extra else '')
    vals=[L[who],lid,status,json.dumps(d)]+(list(extra.values()) if extra else [])
    ph="%s,%s,current_date,%s,%s"+(",%s"*len(extra) if extra else '')
    try:cur.execute("insert into public.workout_logs(%s) values(%s) on conflict(client_id,id) do update set data=excluded.data,status=excluded.status%s"%(cols,ph,''.join(',%s=excluded.%s'%(k,k) for k in (extra or {}))),vals);return 'ok'
    except Exception as e:return 'ERR:'+str(e).splitlines()[0]
    finally:c.close()
def row(who,lid):
    r=q("select updated_at,imported_at,data->>'note',to_json(updated_at)#>>'{}',%s from public.workout_logs where client_id=%%s and id=%%s"%('rev,imported_rev' if HAS_REV else 'null,null'),L[who],lid)
    return r[0] if r else None
HAS_REV=False
def listed_ts(who,lid):u,i,*_=row(who,lid);return i is None or u>i                      # 1.2.6 app rule
def listed_rev(who,lid):                                                                # 1.2.7 app rule: waiting OR to be re-checked
    u,i,_,_,rv,irv=row(who,lid);return True if irv is None or irv==0 else rv>irv
def recheck(who,lid):return row(who,lid)[5]==0                                          # 1.2.7 reconciliation list (imported_rev=0)
def call(who,sql,*a):
    c,cur=conn(U[who])
    try:cur.execute(sql,a);return cur.fetchone()[0] if cur.description else 'ok'
    except Exception as e:return 'ERR:'+str(e).strip().splitlines()[0]
    finally:c.close()
m3=lambda co,who,lid,seen:call(co,"select public.mark_log_imported(%s,%s,%s::timestamptz)",L[who],lid,seen)
m2=lambda co,who,lid:(lambda r:'ok' if r in (None,'') else r)(call(co,"select public.mark_log_imported(%s,%s)",L[who],lid))
mr=lambda co,who,lid,rv:call(co,"select public.mark_log_imported_rev(%s,%s,%s::bigint)",L[who],lid,rv)
def catalog():
    f=q("select p.oid::regprocedure::text,md5(pg_get_functiondef(p.oid)),coalesce(p.proacl::text,'') from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' order by 1")
    pol=q("select tablename,policyname,cmd,roles::text,md5(coalesce(qual,'')||coalesce(with_check,'')) from pg_policies where schemaname='public' order by 1,2")
    tr=q("select event_object_table,trigger_name,event_manipulation,md5(action_statement) from information_schema.triggers where trigger_schema='public' order by 1,2,3")
    tb=q("select table_name,column_name,data_type,coalesce(column_default,'') from information_schema.columns where table_schema='public' order by 1,2")
    gr=q("select table_name,grantee,privilege_type from information_schema.role_table_grants where table_schema='public' order by 1,2,3")
    d=q("select md5(string_agg(concat_ws('|',client_id,id,prescription_key,prescription_version,log_date,status,data,source,updated_at,finished_at,imported_at),'#' order by client_id,id)) from public.workout_logs")[0][0]
    return dict(f=f,pol=pol,tr=tr,tb=tb,gr=gr,d=d)
# ---------- 1.2.6-era data ----------
put('alice','acked','a1');s=row('alice','acked');m3('coach1','alice','acked',s[3])
put('alice','pend','p1')
put('alice','edited','e1');s=row('alice','edited');m3('coach1','alice','edited',s[3]);put('alice','edited','e2')
put('alice','draft','d','in_progress')
put('bob','b1','b');s=row('bob','b1');m3('coach2','bob','b1',s[3])
# a revision HIDDEN before the migration (legacy acknowledgement after an unseen client save)
put('alice','hid','seen');put('alice','hid','never-seen');m2('coach1','alice','hid')
pre=catalog()
# ---------- upgrade ----------
psql_file(os.path.join(MIG,'lib127_revision_guard.sql'));post1=catalog()
psql_file(os.path.join(MIG,'lib127_revision_guard.sql'));post=catalog();HAS_REV=True
chk('U1 migration applies cleanly twice; second run changes nothing',post1==post,'diff')
chk('U2 every original column of every workout row is byte-identical after the upgrade (no updated_at bump, no re-listing)',post['d']==pre['d'])
newf={'mark_log_imported_rev(uuid,text,bigint)','tl_ack_note(text)'}
chg={'guard_logs()','mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)'}
pf={x[0]:x for x in pre['f']};qf={x[0]:x for x in post['f']}
chk('U3 functions: exactly two new (mark_log_imported_rev, private tl_ack_note) and exactly the three intended replaced; every other function identical (definition and grants)',set(qf)-set(pf)==newf and not set(pf)-set(qf) and {k for k in pf if pf[k]!=qf[k]}==chg,({k for k in pf if pf[k]!=qf[k]},set(qf)-set(pf)))
chk('U4 policies and triggers unchanged',post['pol']==pre['pol'] and post['tr']==pre['tr'])
tb_new=[x for x in post['tb'] if x not in pre['tb']]
chk('U5 schema: only workout_logs.rev, workout_logs.imported_rev and the two private tables were added',set((t,c) for t,c,*_ in tb_new)=={('workout_logs','rev'),('workout_logs','imported_rev'),('tl_schema_backup','name'),('tl_schema_backup','def'),('tl_schema_backup','saved_at'),('tl_ack_calls','coach_id'),('tl_ack_calls','fn'),('tl_ack_calls','calls'),('tl_ack_calls','first_call'),('tl_ack_calls','last_call')} and not [x for x in pre['tb'] if x not in post['tb']],tb_new)
chk('U6 the new private tables have no grants for anon/authenticated (not reachable through the API)',not [g for g in post['gr'] if g[0] in('tl_schema_backup','tl_ack_calls') and g[1] in('anon','authenticated','PUBLIC')])
bk=q("select name from public.tl_schema_backup order by 1")
chk('U7 backup holds the three pre-1.2.7 definitions, their exact permission lists (round 3) and the legacy permission (granted), from the FIRST run (identical to the originals)',[x[0] for x in bk]==sorted(list(chg)+['acl:'+k for k in chg]+['grant:mark_log_imported(uuid,text)']) and q("select def from public.tl_schema_backup where name='grant:mark_log_imported(uuid,text)'")[0][0]=='granted' and all(q("select md5(def) from public.tl_schema_backup where name=%s",k)[0][0]==pf[k][1] for k in chg) and all(q("select def from public.tl_schema_backup where name=%s",'acl:'+k)[0][0]==(pf[k][2] or 'DEFAULT') for k in chg),[x[0] for x in bk])
st={k:row(*k) for k in [('alice','acked'),('alice','pend'),('alice','edited'),('alice','draft'),('bob','b1'),('alice','hid')]}
chk('U8 backfill: EVERY row that looks acknowledged is marked 0 = unverified, to be re-checked (no pre-1.2.7 acknowledgement is trusted); waiting rows stay NULL; rev=1 everywhere',
    st[('alice','acked')][5]==0 and st[('bob','b1')][5]==0 and st[('alice','hid')][5]==0 and st[('alice','pend')][5] is None and st[('alice','edited')][5] is None and st[('alice','draft')][5] is None and all(v[4]==1 for v in st.values()),st)
chk('U8b RECONCILIATION: the revision hidden before the migration ("never-seen", invisible to the 1.2.6 list) is offered to the 1.2.7 re-check',not listed_ts('alice','hid') and recheck('alice','hid') and row('alice','hid')[2]=='never-seen')
chk('U9 waiting rows are listed by both rules; old-app (timestamp) listing of every row is unchanged by the upgrade',[k[1] for k in st if listed_ts(*k)]==['pend','edited','draft'] and all(listed_rev(*k) for k in st if listed_ts(*k)))
put('alice','acked','a2')
chk('U10b a client edit of a row marked 0 becomes an ordinary waiting revision (imported_rev NULL, rev 2), listed by both rules',row('alice','acked')[5] is None and row('alice','acked')[4]==2 and listed_ts('alice','acked') and listed_rev('alice','acked'))
s_=row('alice','hid')
chk('U10c re-check acknowledgement of a 0 row by its revision number marks it verified (imported_rev = rev)',mr('coach1','alice','hid',s_[4]) is True and row('alice','hid')[5]==s_[4] and not listed_rev('alice','hid'))
c,cur=conn(role='authenticated')
gp=[]
for t in ['tl_schema_backup','tl_ack_calls']:
    for r in ['anon','authenticated']:
        cur.execute("select has_table_privilege(%s,%s,'select')",(r,'public.'+t));gp.append(cur.fetchone()[0])
c.close()
chk('U10 anon and authenticated cannot read the private tables',not any(gp),gp)
g=q("select has_function_privilege('anon','public.mark_log_imported_rev(uuid,text,bigint)','execute'),has_function_privilege('authenticated','public.mark_log_imported_rev(uuid,text,bigint)','execute'),has_function_privilege('public','public.mark_log_imported_rev(uuid,text,bigint)','execute')")[0]
chk('U11 new function privileges: anon no, authenticated yes, public no',g==(False,True,False),g)
# ---------- revision behaviour ----------
put('alice','r','1');a=row('alice','r');put('alice','r','2');b=row('alice','r');put('alice','r','3');c3=row('alice','r')
chk('B1 rev starts at 1 and increases by exactly 1 per client save',(a[4],b[4],c3[4])==(1,2,3))
put('alice','forge','x',extra={'rev':999,'imported_rev':999,'imported_at':'2099-01-01T00:00:00Z','updated_at':'2099-01-01T00:00:00Z'})
f=row('alice','forge')
chk('B2 a client cannot forge rev, imported_rev, imported_at or updated_at on insert',f[4]==1 and f[5] is None and f[1] is None and f[0].year<2099,f)
put('alice','forge','y',extra={'rev':999,'imported_rev':999,'imported_at':'2099-01-01T00:00:00Z','updated_at':'2099-01-01T00:00:00Z'})
f=row('alice','forge')
chk('B3 ...nor on update (rev=2, still not acknowledged, updated_at server-set)',f[4]==2 and f[5] is None and f[1] is None and f[0].year<2099,f)
ts=[];put('alice','mono','0')
for i in range(150):put('alice','mono',str(i));ts.append(row('alice','mono')[0])
chk('B4 updated_at is strictly increasing over 150 rapid saves of one row',all(ts[i]<ts[i+1] for i in range(len(ts)-1)))
put('alice','ack','v1');s=row('alice','ack')
chk('B5 mark_log_imported_rev with the seen rev: true; imported_rev=rev; imported_at>=updated_at; data and updated_at untouched; no longer listed',mr('coach1','alice','ack',s[4]) is True and row('alice','ack')[5]==s[4] and row('alice','ack')[1]>=s[0] and row('alice','ack')[0]==s[0] and not listed_rev('alice','ack') and not listed_ts('alice','ack'))
put('alice','ack','v2');n=row('alice','ack')
chk('B6 a client edit after the acknowledgement is listed again under BOTH rules (updated_at > imported_at guaranteed)',listed_rev('alice','ack') and listed_ts('alice','ack') and n[0]>n[1])
chk('B7 a stale rev is refused (false), nothing marked',mr('coach1','alice','ack',s[4]) is False and row('alice','ack')[5]==s[4] and listed_rev('alice','ack'))
chk('B8 errors: unknown log, unfinished log, missing rev',mr('coach1','alice','nope',1)=='ERR:log not found or not finished' and mr('coach1','alice','draft',1)=='ERR:log not found or not finished' and mr('coach1','alice','ack',None)=='ERR:seen revision required')
put('bob','bx','x')
chk('B9 another coach and the client themselves are refused',mr('coach1','bob','bx',1)=='ERR:not allowed' and mr('bob','bob','bx',1)=='ERR:not allowed')
c,cur=conn(role='authenticated')
try:cur.execute("select public.mark_log_imported_rev(%s,'bx',1)",(L['bob'],));an='ran'
except Exception as e:an=str(e).splitlines()[0]
c.close()
c,cur=conn(role='anon')
try:cur.execute("select public.mark_log_imported_rev(%s,'bx',1)",(L['bob'],));an2='ran'
except Exception as e:an2=str(e).splitlines()[0]
c.close()
chk('B10 no-user session: not allowed; anon: permission denied','not allowed' in an and 'permission denied' in an2,(an,an2))
# ---------- direct table UPDATE bypass (item 5) ----------
put('alice','byp','v1');put('alice','byp','v2');b0=row('alice','byp')
outs=[call('coach1',"update public.workout_logs set "+s_+" where client_id=%s and id='byp'",L['alice']) for s_ in
      ["imported_at=now()+interval '1 day'","imported_rev=rev","updated_at=updated_at-interval '1 hour'","rev=rev+5","imported_at=now(), imported_rev=rev, rev=rev, updated_at=updated_at"]]
chk('B11 a coach session can NOT change imported_at, imported_rev, updated_at or rev by direct UPDATE (all refused, row unchanged, still listed)',all(o.startswith('ERR:coach may only mark logs as imported') for o in outs) and row('alice','byp')==b0 and listed_rev('alice','byp'),outs)
o=call('coach1',"update public.workout_logs set data='{}'::jsonb where client_id=%s and id='byp'",L['alice'])
chk('B12 ...and still cannot edit the client\'s workout data (refused)',o.startswith('ERR:coach may only mark logs as imported'),o)
o=call('coach2',"update public.workout_logs set imported_at=now() where client_id=%s and id='byp'",L['alice'])
chk('B13 a coach of a different client updates nothing (row level security)',o=='ok' and row('alice','byp')==b0,o)
# ---------- race (item 1) replayed on 1.2.7 ----------
def race(seen_kind):
    put('alice','race','rev1');s=row('alice','race')
    cl,clc=conn(U['alice'],auto=False);clc.execute("select now()");time.sleep(0.25)
    ack=m3('coach1','alice','race',s[3]) if seen_kind=='ts' else mr('coach1','alice','race',s[4])
    clc.execute("update public.workout_logs set data=%s where client_id=%s and id='race'",(json.dumps({'note':'rev2'}),L['alice']));cl.commit();cl.close()
    return ack,row('alice','race')
ack,r=race('ts')
chk('B14 RACE FIXED (1.2.6 app path): rev1 acknowledged, the client\'s rev2 whose transaction started earlier is LISTED (updated_at > imported_at)',ack is True and r[2]=='rev2' and r[0]>r[1] and listed_ts('alice','race') and listed_rev('alice','race'),(ack,r))
ack,r=race('rev')
chk('B15 RACE FIXED (1.2.7 rev path): same interleaving, rev2 is listed',ack is True and r[2]=='rev2' and listed_rev('alice','race') and listed_ts('alice','race'),(ack,r))
# concurrency: client save in flight while the coach acknowledges
put('alice','cc','base');s=row('alice','cc')
cl,clc=conn(U['alice'],auto=False);clc.execute("update public.workout_logs set data=%s where client_id=%s and id='cc'",(json.dumps({'note':'newer'}),L['alice']))
out={}
def coach():t=time.time();out['r']=mr('coach1','alice','cc',s[4]);out['w']=time.time()-t
th=threading.Thread(target=coach);th.start();time.sleep(1.0);blocked=th.is_alive();cl.commit();cl.close();th.join(10)
chk('B16 CONCURRENCY: the acknowledgement waits for the in-flight client save, then refuses (false); the newer revision stays listed',blocked and out.get('r') is False and listed_rev('alice','cc') and row('alice','cc')[2]=='newer',(blocked,out))
# randomized stress: client writers (with delayed lock, as in the race) against a coach that fetches then acknowledges
def stress(kind,rounds=120,seed=7):
    rnd=random.Random(seed);put('alice','st'+kind,'s0');bad=[];seen_note={}
    stop=threading.Event();errs=[]
    def writer():
        k=0
        while not stop.is_set():
            k+=1
            try:
                c,cur=conn(U['alice'],auto=False);cur.execute("select now()");time.sleep(rnd.random()*0.004)
                cur.execute("update public.workout_logs set data=%s where client_id=%s and id=%s",(json.dumps({'note':'w%d'%k}),L['alice'],'st'+kind));time.sleep(rnd.random()*0.003);c.commit();c.close();time.sleep(0.005+rnd.random()*0.03)
            except Exception as e:errs.append(str(e))
    ths=[threading.Thread(target=writer) for _ in range(2)];[t.start() for t in ths]
    acked={}
    for i in range(rounds):
        r=row('alice','st'+kind);time.sleep(rnd.random()*0.003)
        res=m3('coach1','alice','st'+kind,r[3]) if kind=='ts' else mr('coach1','alice','st'+kind,r[4])
        if res is True:acked[r[4] if kind!='ts' else r[3]]=r[2]
        # invariant: if the row is NOT listed, its current content is exactly one the coach acknowledged after seeing it
        cur=row('alice','st'+kind);hid=not(listed_ts('alice','st'+kind) if kind=='ts' else listed_rev('alice','st'+kind))
        if hid and cur[2] not in acked.values():bad.append((cur[2],cur[3],str(cur[1])))
    stop.set();[t.join() for t in ths];return bad,len(acked),errs
for kind in ['ts','rev']:
    bad,na,errs=stress(kind)
    chk('B17-%s STRESS (2 concurrent client writers with delayed row locks vs 120 fetch+acknowledge rounds): a revision the coach never saw is NEVER hidden (%d acknowledged)'%(kind,na),not bad and na>=10 and not errs,(bad[:3],errs[:2]))
# ---------- old app compatibility ----------
put('alice','old','o1');s=row('alice','old')
chk('C1 1.2.6 app: three-argument acknowledgement with the exact PostgREST text still returns true and sets imported_rev',m3('coach1','alice','old',s[3]) is True and row('alice','old')[5]==s[4])
c,cur=conn(role='postgres');cur.execute("select set_config('app.moving','1',false)");cur.execute("update public.workout_logs set updated_at='2026-12-17T10:00:00.123450+00' where client_id=%s and id='old'",(L['alice'],));c.close()
r=row('alice','old')
chk('C2 precision: a timestamp ending in 0 microseconds round-trips as trimmed text (%s) and still matches exactly'%r[3],r[3].endswith('.12345+00:00') and m3('coach1','alice','old',r[3]) is True)
chk('C3 ...but a millisecond-truncated copy (what JavaScript Date would produce) does NOT match, so the app must send the server text unchanged',m3('coach1','alice','old','2026-12-17T10:00:00.123Z') is False)
put('alice','leg','l1');put('alice','leg','l2')
r2_=m2('coach1','alice','leg')
chk('C4 LEGACY RETIRED AT RELEASE: a 1.2.4-or-older app copy gets "permission denied"; nothing is marked; the revision stays listed',r2_.startswith('ERR:permission denied') and row('alice','leg')[1] is None and listed_rev('alice','leg') and listed_ts('alice','leg'),r2_)
psql_file(os.path.join(MIG,'lib127_legacy_emergency_reenable.sql'))
r2_=m2('coach1','alice','leg')
chk('C5 emergency re-enable: the legacy call works again but records the acknowledgement as UNVERIFIED (imported_rev 0 -> re-checked by 1.2.7) and is counted',r2_=='ok' and row('alice','leg')[5]==0 and recheck('alice','leg') and q("select coalesce(sum(calls),0) from public.tl_ack_calls where fn='legacy'")[0][0]>=1,(r2_,row('alice','leg')))
q("revoke execute on function public.mark_log_imported(uuid, text) from authenticated")
cnt=dict(q("select fn,sum(calls) from public.tl_ack_calls group by fn"))
chk('C5b each acknowledgement path is counted separately (legacy / seen_updated_at / rev)',set(cnt)=={'legacy','seen_updated_at','rev'} and all(v>0 for v in cnt.values()),cnt)
o=call('coach1',"select public.tl_ack_note('rev')")
chk('C5c the private counter helper cannot be called by app users',o.startswith('ERR:permission denied'),o)
# solo -> coach move still bypasses the guard
cid=q("select id from public.client_links where id=%s",L['alice'])[0][0]
c,cur=conn(role='postgres');cur.execute("begin");cur.execute("select set_config('app.moving','1',true)");cur.execute("update public.workout_logs set rev=rev where client_id=%s and id='r'",(L['alice'],));cur.execute("commit");c.close()
chk('C6 the solo-to-coach move path (app.moving) is unchanged: no revision bump',row('alice','r')[4]==3)
# ---------- legacy retirement (item 4) ----------
put('alice','h','h1');s=row('alice','h')
chk('D1 with the legacy function retired, the 1.2.6 and 1.2.7 calls still work',m3('coach1','alice','h',s[3]) is True and mr('coach1','alice','h',row('alice','h')[4]) is True)
psql_file(os.path.join(MIG,'lib127_legacy_emergency_reenable.sql'));psql_file(os.path.join(MIG,'lib127_revision_guard.sql'))
chk('D2 re-running the 1.2.7 migration retires the legacy function again (an emergency re-enable is not left behind)',m2('coach1','alice','h').startswith('ERR:permission denied'))
chk('D3 re-running the migration keeps the FIRST backup of the legacy permission ("granted", from before 1.2.7)',q("select def from public.tl_schema_backup where name='grant:mark_log_imported(uuid,text)'")[0][0]=='granted')
# ---------- rollback ----------
pre_rb_d=q("select md5(string_agg(concat_ws('|',client_id,id,prescription_key,prescription_version,log_date,status,data,source,updated_at,finished_at,imported_at),'#' order by client_id,id)) from public.workout_logs")[0][0]
psql_file(os.path.join(MIG,'lib127_rollback.sql'));HAS_REV=False;rb=catalog()
chk('R1 rollback: functions (definition and grants), policies, triggers, columns and table grants identical to before 1.2.7',rb['f']==pre['f'] and rb['pol']==pre['pol'] and rb['tr']==pre['tr'] and rb['tb']==pre['tb'] and rb['gr']==pre['gr'],[x for x in rb['f'] if x not in pre['f']])
chk('R2 rollback leaves every workout row identical (original columns)',rb['d']==pre_rb_d)
o=mr('coach1','alice','h',1)
chk('R3 after rollback the 1.2.7 call is "function not found" (the 1.2.7 app then falls back to the 1.2.6 path)','does not exist' in o,o)
put('alice','after','x');s=row('alice','after')
chk('R4 after rollback the 1.2.6 path works as before',m3('coach1','alice','after',s[3]) is True)
put('alice','lg2','x')
chk('R0 after rollback the legacy function is callable again exactly as before 1.2.7',m2('coach1','alice','lg2')=='ok')
psql_file(os.path.join(MIG,'lib127_revision_guard.sql'));HAS_REV=True
chk('R5 the migration can be applied again after a rollback (backfill re-runs: the acknowledged row is marked for re-check)',row('alice','after')[5]==0 and recheck('alice','after') and not listed_ts('alice','after'))
bad=[n for n,o in RES if not o]
print('\n%d checks, %d failed'%(len(RES),len(bad)));print('ALL PASS' if not bad else 'SOME FAILED: '+', '.join(bad));sys.exit(1 if bad else 0)
