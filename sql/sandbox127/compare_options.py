#!/usr/bin/env python3
"""Item 2: compares three database variants under the same scenarios (throw-away tl_sandbox only).
  A  1.2.6 as published (guard_logs uses now())
  B  1.2.6 with ONLY now() -> clock_timestamp() in guard_logs (the minimal one-word change)
  C  1.2.7 (lib127_revision_guard.sql: monotonic updated_at + rev/imported_rev + closed acknowledgement path)
Scenarios: S1 transaction-start race; S2 randomized stress; S3 clock stepped back after an acknowledgement (simulated by an
acknowledgement time 2 s in the future); S4 direct coach UPDATE of imported_at."""
import os,sys,json,time,uuid,random,threading,subprocess,psycopg2
HERE=os.path.dirname(os.path.abspath(__file__));SB=os.path.join(HERE,'..','sandbox');MIG=os.path.join(HERE,'..','migrations')
DSN=dict(host=os.environ.get('PGHOST','127.0.0.1'),port=int(os.environ.get('PGPORT','54326')),user=os.environ.get('PGUSER','postgres'),dbname='tl_sandbox')
def psql(args):r=subprocess.run(['psql','-q','-v','ON_ERROR_STOP=1']+args,capture_output=True,text=True);assert not r.returncode,r.stderr
def build(variant):
    subprocess.run(['psql','-qc','drop database if exists tl_sandbox','-d','postgres'],capture_output=True);psql(['-c','create database tl_sandbox','-d','postgres'])
    for f in ['00_supabase_stubs.sql','original/phase0_client_app.sql','original/phase2_publish.sql','original/phase3_logs.sql','original/phase4_solo.sql','original/phase5_autosync.sql','original/phase6_hardening.sql']:psql(['-d','tl_sandbox','-f',os.path.join(SB,f)])
    psql(['-d','tl_sandbox','-f',os.path.join(MIG,'lib126_mark_log_imported_revision_safe.sql')])
    if variant=='B':
        c=psycopg2.connect(**DSN);c.autocommit=True;cur=c.cursor();cur.execute("select pg_get_functiondef('public.guard_logs()'::regprocedure)");d=cur.fetchone()[0]
        cur.execute(d.replace('new.updated_at:=now()','new.updated_at:=clock_timestamp()'));c.close()
    if variant=='C':psql(['-d','tl_sandbox','-f',os.path.join(MIG,'lib127_revision_guard.sql')])
def conn(uid=None,auto=True):
    c=psycopg2.connect(**DSN);c.autocommit=auto;cur=c.cursor()
    if uid:cur.execute('set role authenticated');cur.execute("select set_config('request.jwt.claim.sub',%s,false)",(uid,))
    return c,cur
def run(variant):
    build(variant);A,ac=conn()
    U={k:str(uuid.uuid4()) for k in ['coach','alice']}
    for k,v in U.items():ac.execute("insert into auth.users(id,email) values(%s,%s)",(v,k+'@x.test'))
    ac.execute("insert into public.profiles(user_id,role) values(%s,'coach'),(%s,'client')",(U['coach'],U['alice']))
    ac.execute("insert into public.client_links(coach_id,local_client_id,display_name,auth_user_id,status) values(%s,'c','a',%s,'active') returning id",(U['coach'],U['alice']));L=ac.fetchone()[0]
    def row(l):ac.execute("select updated_at,imported_at,data->>'note',to_json(updated_at)#>>'{}' from public.workout_logs where client_id=%s and id=%s",(L,l));return ac.fetchone()
    def listed(l):u,i,*_=row(l);return i is None or u>i
    def put(l,n):
        c,cur=conn(U['alice']);cur.execute("insert into public.workout_logs(client_id,id,log_date,status,data) values(%s,%s,current_date,'finished',%s) on conflict(client_id,id) do update set data=excluded.data",(L,l,json.dumps({'note':n})));c.close()
    def ack(l,seen):
        c,cur=conn(U['coach'])
        try:cur.execute("select public.mark_log_imported(%s,%s,%s)",(L,l,seen));return cur.fetchone()[0]
        except Exception as e:return 'ERR'
        finally:c.close()
    out={}
    # S1
    put('s1','r1');s=row('s1');cl,clc=conn(U['alice'],False);clc.execute('select 1');time.sleep(0.25);a=ack('s1',s[3])
    clc.execute("update public.workout_logs set data=%s where client_id=%s and id='s1'",(json.dumps({'note':'r2'}),L));cl.commit();cl.close()
    out['S1 race: newer revision hidden']=a is True and not listed('s1')
    # S2
    rnd=random.Random(3);put('s2','w0');stop=threading.Event();acked=set();hidden=0
    def w():
        k=0
        while not stop.is_set():
            k+=1;c,cur=conn(U['alice'],False);cur.execute('select 1');time.sleep(rnd.random()*0.004)
            cur.execute("update public.workout_logs set data=%s where client_id=%s and id='s2'",(json.dumps({'note':'w%d'%k}),L));time.sleep(rnd.random()*0.003);c.commit();c.close();time.sleep(0.005+rnd.random()*0.03)
    ts=[threading.Thread(target=w) for _ in range(2)];[t.start() for t in ts]
    for i in range(120):
        r=row('s2');time.sleep(rnd.random()*0.003)
        if ack('s2',r[3]) is True:acked.add(r[2])
        cur=row('s2')
        if not listed('s2') and cur[2] not in acked:hidden+=1
    stop.set();[t.join() for t in ts]
    out['S2 stress: unseen revision hidden (count of 120 rounds)']=hidden
    # S3 clock stepped back by 2 s after an acknowledgement
    put('s3','a');s=row('s3');ack('s3',s[3])
    c,cur=conn();cur.execute("select set_config('app.moving','1',false)");cur.execute("update public.workout_logs set imported_at=now()+interval '2 seconds' where client_id=%s and id='s3'",(L,));c.close()
    put('s3','b');out['S3 clock stepped back: next client edit hidden']=not listed('s3')
    # S4
    put('s4','v1');put('s4','v2');c,cur=conn(U['coach'])
    try:cur.execute("update public.workout_logs set imported_at=now() where client_id=%s and id='s4'",(L,));r='allowed'
    except Exception:r='refused'
    c.close();out['S4 direct coach UPDATE of imported_at']=r
    return out
res={v:run(v) for v in 'ABC'}
for k in res['A']:
    print('%-58s A(1.2.6)=%-8s B(clock_timestamp only)=%-8s C(1.2.7)=%s'%(k,res['A'][k],res['B'][k],res['C'][k]))
