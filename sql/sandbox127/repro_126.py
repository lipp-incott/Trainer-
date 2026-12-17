#!/usr/bin/env python3
"""Reproduces, on the UNMODIFIED 1.2.6 database (phase 0-6 + lib126 migration), the problems found in review.
Run after run_sandbox.sh has built tl_sandbox (and the lib126 migration is installed). Prints CONFIRMED / NOT REPRODUCED."""
import os,sys,json,time,uuid,threading,psycopg2
DSN=dict(host=os.environ.get('PGHOST','127.0.0.1'),port=int(os.environ.get('PGPORT','54326')),user=os.environ.get('PGUSER','postgres'),dbname='tl_sandbox')
def conn(uid=None,role='authenticated',auto=True):
    c=psycopg2.connect(**DSN);c.autocommit=auto;cur=c.cursor()
    if role!='postgres':
        cur.execute('set role '+role)
        if uid:cur.execute("select set_config('request.jwt.claim.sub',%s,false),set_config('request.jwt.claims',%s,false)",(uid,json.dumps({'sub':uid,'role':role})))
    return c,cur
a,ac=conn(role='postgres')
ac.execute("truncate public.workout_logs, public.client_links, public.profiles cascade");ac.execute("delete from auth.users")
U={k:str(uuid.uuid4()) for k in ['coach','alice']}
for k,v in U.items():ac.execute("insert into auth.users(id,email) values(%s,%s)",(v,k+'@example.test'))
ac.execute("insert into public.profiles(user_id,role) values(%s,'coach'),(%s,'client')",(U['coach'],U['alice']))
ac.execute("insert into public.client_links(coach_id,local_client_id,display_name,auth_user_id,status) values(%s,'c_a','alice',%s,'active') returning id",(U['coach'],U['alice']));L=ac.fetchone()[0]
def row(lid):
    ac.execute("select updated_at,imported_at,data->>'note',to_json(updated_at)#>>'{}' from public.workout_logs where client_id=%s and id=%s",(L,lid));return ac.fetchone()
def listed(lid):u,i,*_=row(lid);return i is None or u>i
def put(lid,note):
    c,cur=conn(U['alice'])
    cur.execute("insert into public.workout_logs(client_id,id,log_date,status,data) values(%s,%s,current_date,'finished',%s) on conflict(client_id,id) do update set data=excluded.data",(L,lid,json.dumps({'note':note})));c.close()
res=[]
def rep(name,ok,info):res.append(ok);print(('CONFIRMED     ' if ok else 'NOT REPRODUCED ')+name+'\n     '+str(info),flush=True)
# ---- R1: transaction-start timestamp race (guard_logs uses now()) ----
put('r1','rev1');seen=row('r1')[3]
cl,clc=conn(U['alice'],auto=False)
clc.execute("select now()")            # client's save transaction has started (PostgREST: jwt set_config etc. run first)
t0=clc.fetchone()[0];time.sleep(0.3)  # ...work inside the same request before the row is locked
c2,cu=conn(U['coach']);cu.execute("select public.mark_log_imported(%s,'r1',%s)",(L,seen));ack=cu.fetchone()[0];c2.close()
clc.execute("update public.workout_logs set data=%s where client_id=%s and id='r1'",(json.dumps({'note':'rev2'}),L));cl.commit();cl.close()
u,i,note,_=row('r1')
rep('R1 timestamp race: the coach acknowledged rev1 (true), the client then committed rev2, but rev2 got updated_at EARLIER than imported_at and is HIDDEN from the coach list',ack is True and note=='rev2' and u<i and not listed('r1'),dict(ack=ack,updated_at=str(u),imported_at=str(i),note=note,listed=listed('r1')))
# ---- R2: a coach can bypass the revision check with a direct table UPDATE (PostgREST PATCH) ----
put('r2','v1');put('r2','v2')   # coach never saw v2
c,cur=conn(U['coach'])
try:cur.execute("update public.workout_logs set imported_at=now()+interval '1 day' where client_id=%s and id='r2'",(L,));r2='updated %d row'%cur.rowcount
except Exception as e:r2='ERR '+str(e).splitlines()[0]
c.close()
rep('R2 direct UPDATE bypass: a coach session can set imported_at directly (no seen-revision check), hiding v2',r2.startswith('updated 1') and not listed('r2'),dict(result=r2,listed=listed('r2')))
put('r2','v3')
rep('R2b ...and because imported_at was pushed a day ahead, the client\'s NEXT edit (v3) is hidden too',not listed('r2'),dict(listed=listed('r2'),row=[str(x) for x in row('r2')]))
c,cur=conn(U['coach'])
put('r3','a');ua=row('r3')[0]
try:cur.execute("update public.workout_logs set updated_at=updated_at-interval '1 hour', imported_at=now() where client_id=%s and id='r3'",(L,));r3='updated %d row'%cur.rowcount
except Exception as e:r3='ERR '+str(e).splitlines()[0]
c.close()
rep('R2c a coach session can also rewrite updated_at directly (not covered by the guard)',r3.startswith('updated 1') and row('r3')[0]!=ua,dict(result=r3,before=str(ua),after=str(row('r3')[0])))
print('\n%d of %d problems reproduced'%(sum(res),len(res)))
