-- ============================================================================
-- Library 1.2.7: verify lib127_revision_guard.sql in YOUR STAGING Supabase project (SQL editor).
-- Run AFTER lib127_revision_guard.sql. It creates throw-away test users and rows and ALWAYS ends with an error on purpose,
-- which makes the database undo everything. Nothing is saved. Read the result in the error message (PASS / FAIL per check).
-- STAGING ONLY. Do not run against production.
-- ============================================================================
do $$
declare
  rep text := ''; npass int := 0; nfail int := 0;
  uc uuid := gen_random_uuid(); uc2 uuid := gen_random_uuid(); ua uuid := gen_random_uuid();
  lk uuid; r boolean; msg text; s0 text; t1 timestamptz; t2 timestamptz; t3 timestamptz; rv bigint; irv bigint; imp timestamptz; ok boolean;
  procedure_missing boolean;
begin
  procedure_missing := to_regprocedure('public.mark_log_imported_rev(uuid,text,bigint)') is null
     or not exists(select 1 from information_schema.columns where table_schema='public' and table_name='workout_logs' and column_name='rev');
  if procedure_missing then raise exception E'\nRESULT: FAIL. lib127_revision_guard.sql has not been run in this project yet. Run it first, then run this check again.'; end if;
  insert into auth.users(id,email) values (uc,'lib127-coach@example.test'),(uc2,'lib127-coach2@example.test'),(ua,'lib127-client@example.test');
  insert into public.profiles(user_id,role) values (uc,'coach'),(uc2,'coach'),(ua,'client');
  insert into public.client_links(coach_id,local_client_id,display_name,auth_user_id,status) values (uc,'c_t127','lib127 test',ua,'active') returning id into lk;

  -- client session
  perform set_config('request.jwt.claim.sub',ua::text,true); perform set_config('request.jwt.claims',json_build_object('sub',ua,'role','authenticated')::text,true);
  execute 'set local role authenticated';
  insert into public.workout_logs(client_id,id,log_date,status,data,rev,imported_rev,imported_at) values (lk,'t1',current_date,'finished','{"v":2,"note":"r1"}',99,99,now()+interval '1 day');
  execute 'reset role';
  select rev,imported_rev,imported_at,updated_at into rv,irv,imp,t1 from public.workout_logs where client_id=lk and id='t1';
  ok := rv=1 and irv is null and imp is null;
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W1 a new client workout starts at revision 1; the client cannot forge rev / imported_rev / imported_at'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  execute 'set local role authenticated';
  update public.workout_logs set data='{"v":2,"note":"r2"}' where client_id=lk and id='t1';
  update public.workout_logs set data='{"v":2,"note":"r3"}' where client_id=lk and id='t1';
  execute 'reset role';
  select rev,updated_at into rv,t3 from public.workout_logs where client_id=lk and id='t1';
  ok := rv=3 and t3>t1;
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W2 each client save adds 1 to the revision and moves updated_at forward, even inside one transaction (1.2.6 gave equal times)'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  -- coach session
  perform set_config('request.jwt.claim.sub',uc::text,true); perform set_config('request.jwt.claims',json_build_object('sub',uc,'role','authenticated')::text,true);
  begin execute 'set local role authenticated'; update public.workout_logs set imported_at=now() where client_id=lk and id='t1'; msg:='no error'; exception when others then msg:=sqlerrm; end; execute 'reset role';
  ok := msg like 'coach may only mark logs as imported%' and (select imported_at from public.workout_logs where client_id=lk and id='t1') is null;
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W3 a coach can NOT set imported_at by a direct table update ('||msg||')'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  begin execute 'set local role authenticated'; update public.workout_logs set updated_at=updated_at-interval '1 hour' where client_id=lk and id='t1'; msg:='no error'; exception when others then msg:=sqlerrm; end; execute 'reset role';
  ok := msg like 'coach may only mark logs as imported%';
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W4 ...nor rewrite updated_at ('||msg||')'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  execute 'set local role authenticated'; r := public.mark_log_imported_rev(lk,'t1',2); execute 'reset role';
  ok := r is false and (select imported_rev from public.workout_logs where client_id=lk and id='t1') is null;
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W5 acknowledging an old revision (2 while 3 is current) is refused (false), nothing marked'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  execute 'set local role authenticated'; r := public.mark_log_imported_rev(lk,'t1',3); execute 'reset role';
  select imported_rev,imported_at,updated_at into irv,imp,t3 from public.workout_logs where client_id=lk and id='t1';
  ok := r is true and irv=3 and imp>=t3 and (select data->>'note' from public.workout_logs where client_id=lk and id='t1')='r3';
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W6 acknowledging the current revision 3 succeeds (true); workout unchanged'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  -- an acknowledgement time that is AHEAD of the clock (as after a clock step back) must not hide the next edit
  perform set_config('app.moving','1',true); update public.workout_logs set imported_at=now()+interval '5 seconds' where client_id=lk and id='t1'; perform set_config('app.moving','',true);
  perform set_config('request.jwt.claim.sub',ua::text,true); perform set_config('request.jwt.claims',json_build_object('sub',ua,'role','authenticated')::text,true);
  execute 'set local role authenticated'; update public.workout_logs set data='{"v":2,"note":"r4"}' where client_id=lk and id='t1'; execute 'reset role';
  select rev,imported_rev,imported_at,updated_at into rv,irv,imp,t3 from public.workout_logs where client_id=lk and id='t1';
  ok := rv=4 and irv=3 and t3>imp;
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W7 a client edit after an acknowledgement is always listed again (rev 4 > 3 and updated_at > imported_at), even if the clock stepped back'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  -- 1.2.6 app path still works
  select to_json(updated_at)#>>'{}' into s0 from public.workout_logs where client_id=lk and id='t1';
  perform set_config('request.jwt.claim.sub',uc::text,true); perform set_config('request.jwt.claims',json_build_object('sub',uc,'role','authenticated')::text,true);
  execute 'set local role authenticated'; r := public.mark_log_imported(lk,'t1',s0::timestamptz); execute 'reset role';
  ok := r is true and (select imported_rev from public.workout_logs where client_id=lk and id='t1')=4;
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W8 the 1.2.6 app''s acknowledgement (exact updated_at text) still works and records revision 4'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  -- authorization
  perform set_config('request.jwt.claim.sub',uc2::text,true); perform set_config('request.jwt.claims',json_build_object('sub',uc2,'role','authenticated')::text,true);
  begin execute 'set local role authenticated'; r := public.mark_log_imported_rev(lk,'t1',4); msg:='no error'; exception when others then msg:=sqlerrm; end; execute 'reset role';
  ok := msg='not allowed'; rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W9 another coach is refused ('||msg||')'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  ok := has_function_privilege('authenticated','public.mark_log_imported_rev(uuid,text,bigint)','execute') and not has_function_privilege('anon','public.mark_log_imported_rev(uuid,text,bigint)','execute')
        and not has_table_privilege('authenticated','public.tl_ack_calls','select') and not has_table_privilege('authenticated','public.tl_schema_backup','select')
        and not has_function_privilege('authenticated','public.tl_ack_note(text)','execute');
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W10 privileges: signed-in users may call mark_log_imported_rev; anonymous may not; the private tables and helper are closed'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  ok := (select count(*) from public.tl_schema_backup where name in ('guard_logs()','mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)'))=3;
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W11 the rollback backup holds the three previous definitions'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  ok := not has_function_privilege('authenticated','public.mark_log_imported(uuid,text)','execute');
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W12 the legacy two-argument acknowledgement is retired (signed-in users cannot call it)'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  ok := not exists(select 1 from public.workout_logs where imported_at is not null and updated_at<=imported_at and imported_rev is null and id not like 't%');
  rep := rep||case when ok then 'PASS' else 'FAIL' end||'  W13 every row acknowledged before 1.2.7 is marked for re-check (imported_rev 0 or later verified); none left unmarked'||E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  raise exception E'\n==== LIB127 STAGING CHECK ====\n%\nRESULT: % passed, % failed. %\n(This script ends with an error ON PURPOSE so that the database undoes all the test rows. Nothing was saved.)\n=============================', rep, npass, nfail, case when nfail=0 then 'ALL CHECKS PASSED' else 'DO NOT PUBLISH: at least one check FAILED' end;
end $$;
