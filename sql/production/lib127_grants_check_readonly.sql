-- Library 1.2.7, PRODUCTION step 0: READ-ONLY check for unexpected permissions BEFORE the migration. Changes nothing.
-- Lists every right that anonymous visitors (anon), signed-in users (authenticated) or everyone (PUBLIC) have on tables,
-- views and functions in the public schema (extension functions such as pgcrypto are left out), and marks each one.
-- Expected = what the Trainer Log SQL files (phase 0-6, 1.2.6) grant. The first row is the summary:
--   "unexpected: 0"  -> continue.   Anything else -> STOP, do not migrate, send the whole result to Claude.
with expected(kind,who,obj,priv) as (values
  ('function','authenticated','create_invite(text,text)','EXECUTE'),('function','authenticated','create_solo_invite(text)','EXECUTE'),
  ('function','authenticated','is_client_of(uuid)','EXECUTE'),('function','authenticated','is_coach()','EXECUTE'),('function','authenticated','is_coach_of(uuid)','EXECUTE'),
  ('function','authenticated','mark_log_imported(uuid,text)','EXECUTE'),('function','authenticated','mark_log_imported(uuid,text,timestamp with time zone)','EXECUTE'),
  ('function','authenticated','publish_program(text,text,text,date,jsonb,jsonb)','EXECUTE'),('function','authenticated','redeem_invite(text)','EXECUTE'),
  ('function','authenticated','unpublish_program(text)','EXECUTE'),
  ('table','authenticated','checkins','SELECT'),('table','authenticated','checkins','INSERT'),('table','authenticated','checkins','UPDATE'),
  ('table','authenticated','client_links','SELECT'),('table','authenticated','client_links','DELETE'),
  ('table','authenticated','client_state','SELECT'),('table','authenticated','client_state','INSERT'),('table','authenticated','client_state','UPDATE'),
  ('table','authenticated','feedback','SELECT'),('table','authenticated','feedback','INSERT'),('table','authenticated','feedback','UPDATE'),
  ('table','authenticated','goals','SELECT'),('table','authenticated','goals','INSERT'),('table','authenticated','goals','UPDATE'),('table','authenticated','goals','DELETE'),
  ('table','authenticated','my_workouts','SELECT'),('table','authenticated','my_workouts','INSERT'),('table','authenticated','my_workouts','UPDATE'),
  ('table','authenticated','prescribed_workouts','SELECT'),('table','authenticated','prescribed_workouts','INSERT'),('table','authenticated','prescribed_workouts','UPDATE'),('table','authenticated','prescribed_workouts','DELETE'),
  ('table','authenticated','profiles','SELECT'),
  ('table','authenticated','published_programs','SELECT'),('table','authenticated','published_programs','INSERT'),('table','authenticated','published_programs','UPDATE'),('table','authenticated','published_programs','DELETE'),
  ('table','authenticated','tl_docs','SELECT'),('table','authenticated','tl_docs','INSERT'),('table','authenticated','tl_docs','UPDATE'),('table','authenticated','tl_docs','DELETE'),
  ('table','authenticated','workout_logs','SELECT'),('table','authenticated','workout_logs','INSERT'),('table','authenticated','workout_logs','UPDATE')),
actual as (
  select 'function' kind, r.who, p.oid::regprocedure::text obj, 'EXECUTE' priv
  from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  cross join (values ('anon'),('authenticated'),('PUBLIC')) r(who)
  where n.nspname='public' and not exists (select 1 from pg_depend d where d.objid=p.oid and d.deptype='e')
    and case when r.who='PUBLIC' then exists (select 1 from aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a where a.grantee=0)
             else has_function_privilege(r.who,p.oid,'EXECUTE') end
  union all
  select 'table', r.who, c.relname, pr.priv
  from pg_class c join pg_namespace n on n.oid=c.relnamespace
  cross join (values ('anon'),('authenticated')) r(who)
  cross join (values ('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER')) pr(priv)
  where n.nspname='public' and c.relkind in ('r','v','m','p') and has_table_privilege(r.who,c.oid,pr.priv)),
marked as (select a.*, exists (select 1 from expected e where e.kind=a.kind and e.who=a.who and e.obj=a.obj and e.priv=a.priv) ok from actual a)
select '0 SUMMARY' as kind, '' as who, 'unexpected: '||count(*) filter (where not ok)||'  (expected rights present: '||count(*) filter (where ok)||' of '||(select count(*) from expected)||')' as obj, '' as priv, '' as status from marked
union all
select kind, who, obj, priv, case when ok then 'expected' else 'UNEXPECTED' end from marked
order by 1, 5 desc, 2, 3, 4;
