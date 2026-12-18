-- Library 1.2.7, PRODUCTION step C: READ-ONLY check AFTER the migration. Changes nothing.
-- Compare with the result of lib127_preflight_readonly.sql: "fingerprint" must be identical (no workout data or time changed),
-- and "rows marked re-check (imported_rev 0)" must equal the "acked" count from before (unless a client saved in between).
-- Every line in column "ok" must say true. If not: run lib127_rollback.sql and stop.
with w as (select * from public.workout_logs)
select 'fingerprint (data+times)' as item, md5(coalesce(string_agg(client_id::text||'/'||id||':'||md5(data::text)||':'||status||':'||updated_at::text||':'||coalesce(imported_at::text,'-'),',' order by client_id,id),'')) as value, null::boolean as ok from w
union all select 'workout_logs rows', count(*)::text, null from w
union all select 'rows marked re-check (imported_rev 0)', count(*) filter (where imported_rev=0)::text, null from w
union all select 'columns rev and imported_rev', count(*)::text, count(*)=2 from information_schema.columns where table_schema='public' and table_name='workout_logs' and column_name in ('rev','imported_rev')
union all select 'every row has a revision', count(*) filter (where rev is null or rev<1)::text||' without', count(*) filter (where rev is null or rev<1)=0 from w
union all select 'mark_log_imported_rev installed', coalesce(to_regprocedure('public.mark_log_imported_rev(uuid,text,bigint)')::text,'MISSING'), to_regprocedure('public.mark_log_imported_rev(uuid,text,bigint)') is not null
union all select 'signed-in users may call it', has_function_privilege('authenticated','public.mark_log_imported_rev(uuid,text,bigint)','execute')::text, has_function_privilege('authenticated','public.mark_log_imported_rev(uuid,text,bigint)','execute')
union all select '1.2.6 function still callable', has_function_privilege('authenticated','public.mark_log_imported(uuid,text,timestamptz)','execute')::text, has_function_privilege('authenticated','public.mark_log_imported(uuid,text,timestamptz)','execute')
union all select 'legacy 2-argument function retired', (not has_function_privilege('authenticated','public.mark_log_imported(uuid,text)','execute'))::text, not has_function_privilege('authenticated','public.mark_log_imported(uuid,text)','execute')
union all select 'anonymous cannot call the new function', (not has_function_privilege('anon','public.mark_log_imported_rev(uuid,text,bigint)','execute'))::text, not has_function_privilege('anon','public.mark_log_imported_rev(uuid,text,bigint)','execute')
union all select 'rollback backup saved', count(*)::text, count(*)>=3 from public.tl_schema_backup
union all select 'private tables closed to the API', (not has_table_privilege('authenticated','public.tl_schema_backup','select') and not has_table_privilege('anon','public.tl_schema_backup','select') and not has_table_privilege('authenticated','public.tl_ack_calls','select') and not has_table_privilege('anon','public.tl_ack_calls','select'))::text,
                 not has_table_privilege('authenticated','public.tl_schema_backup','select') and not has_table_privilege('anon','public.tl_schema_backup','select') and not has_table_privilege('authenticated','public.tl_ack_calls','select') and not has_table_privilege('anon','public.tl_ack_calls','select')
union all select 'guard trigger on workout_logs', count(*)::text, count(*)>=1 from pg_trigger t join pg_proc p on p.oid=t.tgfoid where t.tgrelid='public.workout_logs'::regclass and p.proname='guard_logs' and not t.tgisinternal
union all select 'row level security on workout_logs', relrowsecurity::text, relrowsecurity from pg_class where oid='public.workout_logs'::regclass;
