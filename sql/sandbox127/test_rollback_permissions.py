#!/usr/bin/env python3
"""Library 1.2.7 review round 3, item 2: the rollback must restore EXACTLY the permissions every affected function had before
the migration (guard_logs(), mark_log_imported(uuid,text), mark_log_imported(uuid,text,timestamptz)), whatever they were.
Runs on the local stand-in database tl_e2e (../e2e127/stack.py): every Trainer Log SQL file runs as the non-superuser owner,
like the Supabase SQL editor. Never Supabase. Exit 0 only if every check passed.
Permissions are compared as the set of (grantee, privilege, grant option) after expanding a default (NULL) list, plus the
effective EXECUTE right of PUBLIC, anon, authenticated and service_role."""
import os,sys,json
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..','e2e127'))
import stack as S
RES=[]
def chk(n,c,i=''):RES.append(bool(c));print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+json.dumps(i,default=str)[:1500]),flush=True)
F=['guard_logs()','mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)']
def perms():
    o={}
    for f in F:
        acl=S.qj("""select case when a.grantee=0 then 'PUBLIC' else pg_get_userbyid(a.grantee) end g,a.privilege_type p,a.is_grantable o
                    from pg_proc p,aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a where p.oid='public.%s'::regprocedure order by 1,2,3"""%f)
        eff={r:S.q("select has_function_privilege('%s','public.%s','execute')"%(r,f)) for r in ('anon','authenticated','service_role')}
        eff['PUBLIC']=S.q("select has_function_privilege('tl_nobody','public.%s','execute')"%f)
        o[f]={'acl':[(x['g'],x['p'],x['o']) for x in acl],'eff':eff}
    return o
def su(sql):S.psql(sql,user=S.PG['user'])
def fresh():
    S.build_126();su("do $$ begin if not exists (select 1 from pg_roles where rolname='tl_nobody') then create role tl_nobody nologin; end if; end $$")
mig=lambda:S.psql(f=os.path.join(H,'..','migrations','lib127_revision_guard.sql'),user=S.OWNER)
rb=lambda:S.psql(f=os.path.join(H,'..','migrations','lib127_rollback.sql'),user=S.OWNER)
# 1. the normal 1.2.6 state
fresh();p0=perms();mig();rb()
chk('RP1 normal 1.2.6 permissions: after migrate + rollback every affected function has exactly the permissions it had',perms()==p0,{'before':p0,'after':perms()})
# 2. an unusual but possible production state: permissions changed by hand at some point
fresh()
S.psql("""grant execute on function public.guard_logs() to anon, authenticated;
grant execute on function public.mark_log_imported(uuid,text,timestamptz) to anon;
revoke execute on function public.mark_log_imported(uuid,text,timestamptz) from service_role;
grant execute on function public.mark_log_imported(uuid,text) to public;
grant execute on function public.mark_log_imported(uuid,text) to service_role with grant option;""",user=S.OWNER)
p0=perms();mig();pm=perms()
chk('RP2 setup: the migration still applies its own rules on top of that state (legacy closed to everyone, anonymous cannot acknowledge, guard closed)',
    pm['mark_log_imported(uuid,text)']['eff']['authenticated']=='f' and pm['mark_log_imported(uuid,text)']['eff']['PUBLIC']=='f' and pm['mark_log_imported(uuid,text,timestamp with time zone)']['eff']['anon']=='f' and pm['guard_logs()']['eff']['anon']=='f',pm)
rb();p1=perms()
chk('RP3 hand-changed permissions: after rollback each of the three functions has EXACTLY its earlier permission list (grantees, rights, grant options)',all(p1[f]['acl']==p0[f]['acl'] for f in F),{f:{'before':p0[f]['acl'],'after':p1[f]['acl']} for f in F if p1[f]['acl']!=p0[f]['acl']})
chk('RP4 ...and the same effective EXECUTE right for PUBLIC, anon, authenticated and service_role',all(p1[f]['eff']==p0[f]['eff'] for f in F),{f:{'before':p0[f]['eff'],'after':p1[f]['eff']} for f in F if p1[f]['eff']!=p0[f]['eff']})
# 3. migration run twice: the first run's snapshot is kept
fresh();S.psql("grant execute on function public.mark_log_imported(uuid,text,timestamptz) to anon",user=S.OWNER);p0=perms();mig();mig();rb()
chk('RP5 migration run twice before the rollback: the permissions saved by the FIRST run are restored',perms()==p0,{'before':p0,'after':perms()})
# 4. a function with the default (empty) permission list
fresh();su("update pg_proc set proacl=null where oid='public.mark_log_imported(uuid,text,timestamptz)'::regprocedure")   # test setup only (superuser)
p0=perms();mig();rb()
chk('RP6 a function that had the DEFAULT permissions (owner and PUBLIC) gets exactly those back',perms()==p0,{'before':p0,'after':perms()})
# 5. rollback, re-apply, rollback again
fresh();S.psql("grant execute on function public.guard_logs() to authenticated",user=S.OWNER);p0=perms();mig();rb();mig();rb()
chk('RP7 migrate, rollback, migrate again, rollback again: still exactly the original permissions',perms()==p0,{'before':p0,'after':perms()})
chk('RP8 nothing of 1.2.7 is left after the rollback (no backup table, no new function, no new columns)',S.q("select count(*) from pg_class where relname in ('tl_schema_backup','tl_ack_calls')")=='0' and S.q("select to_regprocedure('public.mark_log_imported_rev(uuid,text,bigint)') is null")=='t' and S.q("select count(*) from information_schema.columns where table_name='workout_logs' and column_name in ('rev','imported_rev')")=='0')
n=sum(RES);print('\nrollback permissions: %d passed, %d failed, %d checks'%(n,len(RES)-n,len(RES)));sys.exit(0 if n==len(RES) else 1)
