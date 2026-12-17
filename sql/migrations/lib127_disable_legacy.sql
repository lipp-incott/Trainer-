-- Library 1.2.7, step 4: disable the legacy two-argument acknowledgement.
-- RUN ONLY when ALL of these are true (docs/SQL_MIGRATION_1.2.7.md, "Retiring the legacy function"):
--   * lib127_revision_guard.sql is installed and verified;
--   * Library 1.2.7 has been published and every trainer device has been opened and reloaded at least once since;
--   * this query has shown NO 'legacy' call since the 1.2.7 release date for at least 14 days, while 'rev' calls do appear:
--       select fn, calls, first_call, last_call from public.tl_ack_calls order by fn;
-- Effect: an old cached app copy that still calls it gets "permission denied". Those copies then do NOT mark anything
-- as received, so workouts stay in the list (the safe direction). Nothing is deleted.
revoke execute on function public.mark_log_imported(uuid, text) from authenticated;
notify pgrst, 'reload schema';
-- UNDO (restores the previous permission):
--   grant execute on function public.mark_log_imported(uuid, text) to authenticated;
--   notify pgrst, 'reload schema';
