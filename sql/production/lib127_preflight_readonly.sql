-- Library 1.2.7, PRODUCTION step A: READ-ONLY check BEFORE the migration. Changes nothing.
-- Paste in the Supabase SQL editor of the LIVE project (clcgjcjitukirxtwhpay; check the address bar), Run.
-- Save the whole result (screenshot or copy). You need the "acked" count and the fingerprint afterwards.
with w as (select * from public.workout_logs)
select 'database'                as item, current_database()::text as value
union all select 'workout_logs rows',        count(*)::text from w
union all select 'acked (re-check after 1.2.7)', count(*) filter (where imported_at is not null and updated_at<=imported_at)::text from w
union all select 'waiting',                  count(*) filter (where imported_at is null or updated_at>imported_at)::text from w
union all select 'fingerprint (data+times)', md5(coalesce(string_agg(client_id::text||'/'||id||':'||md5(data::text)||':'||status||':'||updated_at::text||':'||coalesce(imported_at::text,'-'),',' order by client_id,id),''))
                                             from w
union all select '1.2.6 function mark_log_imported(uuid,text,timestamptz)', coalesce(to_regprocedure('public.mark_log_imported(uuid,text,timestamptz)')::text,'MISSING - stop, install 1.2.6 first')
union all select 'legacy mark_log_imported(uuid,text)', case when to_regprocedure('public.mark_log_imported(uuid,text)') is null then 'not installed'
                   when has_function_privilege('authenticated','public.mark_log_imported(uuid,text)','execute') then 'granted' else 'revoked' end
union all select '1.2.7 already installed?', case when exists(select 1 from information_schema.columns where table_schema='public' and table_name='workout_logs' and column_name='rev') then 'YES (re-run is safe)' else 'no' end;
