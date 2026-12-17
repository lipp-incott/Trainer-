#!/usr/bin/env python3
"""Isolated verification of the Library 1.2.6 database migration against a REAL PostgreSQL server.
Uses the unmodified Trainer Log SQL files (original/phase0,2,3,4,5,6) on top of Supabase stand-ins (00_supabase_stubs.sql).
Everything runs in a throw-away database 'tl_sandbox'. Needs: PostgreSQL server, psycopg2, env PGHOST/PGPORT/PGUSER (superuser).
Exit code 0 only if every check passed."""
import os,sys,threading,time,uuid,json,hashlib
import psycopg2
HERE=os.path.dirname(os.path.abspath(__file__));MIG=os.path.join(HERE,'..','migrations')
DSN=dict(host=os.environ.get('PGHOST','127.0.0.1'),port=int(os.environ.get('PGPORT','54326')),user=os.environ.get('PGUSER','postgres'),dbname='tl_sandbox')
RES=[]
def chk(name,ok,info=''):
    RES.append((name,bool(ok)));print(('PASS ' if ok else 'FAIL ')+name+('' if ok else '  -> '+str(info)),flush=True)
def conn(uid=None,role='authenticated'):
    c=psycopg2.connect(**DSN);c.autocommit=True;cur=c.cursor()
    if role!='postgres':
        cur.execute('set role '+role)
        if uid:cur.execute("select set_config('request.jwt.claim.sub',%s,false), set_config('request.jwt.claims',%s,false)",(uid,json.dumps({'sub':uid,'role':role})))
    return c,cur
def sql_file(p):
    c,cur=conn(role='postgres');cur.execute(open(p,encoding='utf-8').read());c.close()
def catalog():
    c,cur=conn(role='postgres')
    cur.execute("select p.oid::regprocedure::text,md5(pg_get_functiondef(p.oid)),coalesce(p.proacl::text,'') from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' order by 1")
    f=cur.fetchall()
    cur.execute("select tablename,policyname,md5(coalesce(qual,'')||coalesce(with_check,'')) from pg_policies where schemaname='public' order by 1,2");pol=cur.fetchall()
    cur.execute("select event_object_table,trigger_name,md5(action_statement) from information_schema.triggers where trigger_schema='public' order by 1,2");tr=cur.fetchall()
    cur.execute("select md5(string_agg(t::text,'|' order by client_id,id)) from public.workout_logs t");d=cur.fetchone()
    c.close();return f,pol,tr,d
def fn_names():
    c,cur=conn(role='postgres');cur.execute("select p.oid::regprocedure::text from pg_proc p where proname='mark_log_imported' order by 1");r=[x[0] for x in cur.fetchall()];c.close();return r
# ---------- fixtures ----------
adm,a=conn(role='postgres')
a.execute("truncate public.workout_logs, public.client_links, public.profiles cascade");a.execute("delete from auth.users")
U={k:str(uuid.uuid4()) for k in ['coach1','coach2','alice','bob']}
for k,v in U.items():a.execute("insert into auth.users(id,email) values(%s,%s)",(v,k+'@example.test'))
for k in ['coach1','coach2']:a.execute("insert into public.profiles(user_id,role) values(%s,'coach')",(U[k],))
for k in ['alice','bob']:a.execute("insert into public.profiles(user_id,role) values(%s,'client')",(U[k],))
L={}
for cl,co in [('alice','coach1'),('bob','coach2')]:
    a.execute("insert into public.client_links(coach_id,local_client_id,display_name,auth_user_id,status) values(%s,%s,%s,%s,'active') returning id",(U[co],'c_'+cl,cl,U[cl]));L[cl]=a.fetchone()[0]
def client_put(who,lid,note,status='finished'):
    c,cur=conn(U[who])
    cur.execute("select 1 from public.workout_logs where client_id=%s and id=%s",(L[who],lid))
    if cur.fetchone():cur.execute("update public.workout_logs set data=%s,status=%s where client_id=%s and id=%s",(json.dumps({'v':2,'note':note}),status,L[who],lid))
    else:cur.execute("insert into public.workout_logs(client_id,id,log_date,status,data) values(%s,%s,current_date,%s,%s)",(L[who],lid,status,json.dumps({'v':2,'note':note})))
    c.close()
def row(who,lid):
    c,cur=conn(role='postgres');cur.execute("select updated_at,imported_at,data,status,to_char(updated_at at time zone 'UTC','YYYY-MM-DD\"T\"HH24:MI:SS.US')||'+00:00' from public.workout_logs where client_id=%s and id=%s",(L[who],lid));r=cur.fetchone();c.close();return r
def mark3(coach,who,lid,seen):
    c,cur=conn(U[coach])
    try:
        cur.execute("select public.mark_log_imported(%s,%s,%s)",(L[who],lid,seen));return cur.fetchone()[0]
    except Exception as e:return 'ERR:'+str(e).strip().splitlines()[0]
    finally:c.close()
def mark2(coach,who,lid):
    c,cur=conn(U[coach])
    try:cur.execute("select public.mark_log_imported(%s,%s)",(L[who],lid));return 'ok'
    except Exception as e:return 'ERR:'+str(e).strip().splitlines()[0]
    finally:c.close()
def listed(who,lid):  # the coach app's pending filter: imported_at is null or updated_at > imported_at
    u,i,*_=row(who,lid);return i is None or u>i
# ---------- 0. before the migration: the problem exists ----------
pre=catalog()
chk('S0 baseline: only the two-argument function exists before the migration',fn_names()==['mark_log_imported(uuid,text)'],fn_names())
client_put('alice','w0','rev1');seen0=row('alice','w0')[4]
client_put('alice','w0','rev2')   # the client saves a newer revision after the coach fetched rev1
r=mark2('coach1','alice','w0')
chk('S1 PROBLEM CONFIRMED on the legacy function: it acknowledges although a newer revision exists, and the newer revision is then HIDDEN from the coach list',r=='ok' and not listed('alice','w0') and row('alice','w0')[2]['note']=='rev2',(r,row('alice','w0')))
# ---------- apply the migration ----------
pre2=catalog()   # snapshot immediately before the migration
sql_file(os.path.join(MIG,'lib126_mark_log_imported_revision_safe.sql'))
sql_file(os.path.join(MIG,'lib126_mark_log_imported_revision_safe.sql'))
chk('S2 migration applies cleanly and can be applied twice (idempotent); both functions exist, no ambiguity',fn_names()==['mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)'],fn_names())
post=catalog()
chk('S3 migration changed nothing else: every other function (definition and grants), policy and trigger identical; all rows identical',[x for x in post[0] if 'mark_log_imported(uuid,text,timestamp' not in x[0]]==pre2[0] and post[1]==pre2[1] and post[2]==pre2[2] and post[3]==pre2[3],'diff')
c,cur=conn(role='postgres');cur.execute("select has_function_privilege('anon','public.mark_log_imported(uuid,text,timestamptz)','execute'),has_function_privilege('authenticated','public.mark_log_imported(uuid,text,timestamptz)','execute'),has_function_privilege('public','public.mark_log_imported(uuid,text,timestamptz)','execute')");g=cur.fetchone();c.close()
chk('S4 privileges: anon cannot execute, authenticated can, public cannot',g==(False,True,False),g)
# ---------- behaviour ----------
client_put('alice','w1','one');s=row('alice','w1')
r=mark3('coach1','alice','w1',s[4]);a1=row('alice','w1')
chk('S5 seen revision (as PostgREST would send it, microsecond ISO text) is acknowledged: returns true, imported_at set, workout data and updated_at untouched',r is True and a1[1] is not None and a1[0]==s[0] and a1[2]==s[2] and not listed('alice','w1'),(r,a1))
client_put('alice','w2','v1');s=row('alice','w2');client_put('alice','w2','v2');n=row('alice','w2')
r=mark3('coach1','alice','w2',s[4]);a2=row('alice','w2')
chk('S6 RACE: the client saved a newer revision after the coach fetched. The old revision is NOT acknowledged: returns false, imported_at stays empty, the newer revision stays listed',r is False and a2[1] is None and listed('alice','w2') and a2[2]['note']=='v2' and a2[0]==n[0],(r,a2))
r=mark3('coach1','alice','w2',n[4])
chk('S7 the newer revision is acknowledged on the next attempt (returns true) and is then no longer listed',r is True and not listed('alice','w2'),r)
client_put('alice','w2','v3');
chk('S8 a client edit AFTER an acknowledgement is listed again (updated_at newer than imported_at)',listed('alice','w2'))
r1=mark3('coach1','alice','w1',s[4]) if False else None
# repeated acknowledgement of the same revision is harmless
client_put('alice','w3','x');s=row('alice','w3');ra=mark3('coach1','alice','w3',s[4]);rb=mark3('coach1','alice','w3',s[4])
chk('S9 acknowledging the same revision twice is harmless (true, true); still hidden; data unchanged',ra is True and rb is True and not listed('alice','w3') and row('alice','w3')[2]==s[2])
# ---------- authorization ----------
client_put('bob','b1','bobs');sb=row('bob','b1')
chk('S10 another coach cannot acknowledge a client that is not theirs',mark3('coach1','bob','b1',sb[4])=='ERR:not allowed' and row('bob','b1')[1] is None,mark3('coach1','bob','b1',sb[4]))
chk('S11 the client cannot acknowledge their own workout',mark3('bob','bob','b1',sb[4])=='ERR:not allowed' and row('bob','b1')[1] is None)
c,cur=conn(role='anon')
try:cur.execute("select public.mark_log_imported(%s,%s,now())",(L['bob'],'b1'));an='ran'
except Exception as e:an=str(e).splitlines()[0]
c.close()
chk('S12 anonymous callers are refused (permission denied)','permission denied' in an,an)
c,cur=conn(role='authenticated')
try:cur.execute("select public.mark_log_imported(%s,%s,now())",(L['bob'],'b1'));an='ran'
except Exception as e:an=str(e).splitlines()[0]
c.close()
chk('S13 an authenticated session without a user id is refused','not allowed' in an,an)
chk('S14 unknown workout: clear error, nothing changed',mark3('coach1','alice','nope',sb[4])=='ERR:log not found or not finished')
client_put('alice','ip','draft',status='in_progress');sp=row('alice','ip')
chk('S15 an unfinished workout is never acknowledged',mark3('coach1','alice','ip',sp[4])=='ERR:log not found or not finished' and row('alice','ip')[1] is None)
chk('S16 a missing revision is refused',mark3('coach1','alice','w3',None)=='ERR:seen revision required')
# ---------- true concurrency: the coach call arrives while the client's newer save is still in flight ----------
client_put('alice','cc','base');scc=row('alice','cc')
cl,clc=conn(U['alice']);cl.autocommit=False
clc.execute("update public.workout_logs set data=%s where client_id=%s and id=%s",(json.dumps({'v':2,'note':'newer'}),L['alice'],'cc'))   # uncommitted: row locked
out={}
def coach():
    c2,cu=conn(U['coach1']);t=time.time()
    try:cu.execute("select public.mark_log_imported(%s,%s,%s)",(L['alice'],'cc',scc[4]));out['r']=cu.fetchone()[0]
    except Exception as e:out['r']='ERR:'+str(e)
    out['waited']=time.time()-t;c2.close()
th=threading.Thread(target=coach);th.start();time.sleep(1.2)
blocked=th.is_alive()
cl.commit();cl.close();th.join(10)
fin=row('alice','cc')
chk('S17 CONCURRENCY: the acknowledgement waits for the client\'s in-flight save, then correctly refuses (false); the newer revision is still listed',blocked and out.get('r') is False and fin[1] is None and listed('alice','cc') and fin[2]['note']=='newer',(blocked,out,fin))
# ---------- named-argument calls as PostgREST makes them ----------
c,cur=conn(U['coach1']);client_put('alice','nm','n');snm=row('alice','nm')
cur.execute("select public.mark_log_imported(p_client_id=>%s,p_log_id=>%s,p_seen_updated_at=>%s)",(L['alice'],'nm',snm[4]));r3=cur.fetchone()[0]
client_put('alice','nm2','n');cur.execute("select public.mark_log_imported(p_client_id=>%s,p_log_id=>%s)",(L['alice'],'nm2'));c.close()
chk('S18 both call shapes resolve without ambiguity (3-argument returns true; the old 2-argument still works for old app builds)',r3 is True and not listed('alice','nm2'))
# ---------- rollback ----------
pre_rb=catalog()
sql_file(os.path.join(MIG,'lib126_rollback.sql'))
rb=catalog()
chk('S19 ROLLBACK removes only the new function: functions (definition and grants), policies, triggers identical to just before the migration; every row identical to the state just before rollback',fn_names()==['mark_log_imported(uuid,text)'] and rb[0]==pre2[0] and rb[1]==pre2[1] and rb[2]==pre2[2] and rb[3]==pre_rb[3],(fn_names(),))
r=mark3('coach1','alice','w1',s[4])
chk('S20 after rollback the new call is refused as "function not found" (the app reaches its safe failure state)','Could not find' in r or 'does not exist' in r,r)
sql_file(os.path.join(MIG,'lib126_mark_log_imported_revision_safe.sql'))
# ---------- optional hardening and its undo ----------
sql_file(os.path.join(MIG,'lib126_optional_disable_legacy.sql'))
client_put('alice','h1','h');sh=row('alice','h1')
chk('S21 optional hardening: the legacy function is refused, the new one still works',mark2('coach1','alice','h1').startswith('ERR:permission denied') and mark3('coach1','alice','h1',sh[4]) is True)
c,cur=conn(role='postgres');cur.execute("grant execute on function public.mark_log_imported(uuid, text) to authenticated");c.close()
client_put('alice','h2','h');chk('S22 hardening undo restores the legacy permission',mark2('coach1','alice','h2')=='ok')
bad=[n for n,o in RES if not o]
print('\n%d checks, %d failed'%(len(RES),len(bad)));print('ALL PASS' if not bad else 'SOME FAILED: '+', '.join(bad));sys.exit(1 if bad else 0)
