-- EMERGENCY ONLY. Library 1.2.7 retires the legacy two-argument acknowledgement at release because it cannot check which
-- revision the trainer saw. Re-enable it only if a trainer device that cannot be updated (Library 1.2.4 or older) must
-- acknowledge workouts, and only for as long as needed. While enabled, its acknowledgements are recorded as UNVERIFIED
-- (imported_rev 0), so a Library 1.2.7 device re-checks those workouts against what it holds.
grant execute on function public.mark_log_imported(uuid, text) to authenticated;
notify pgrst, 'reload schema';
-- To retire it again:
--   revoke execute on function public.mark_log_imported(uuid, text) from authenticated;
--   notify pgrst, 'reload schema';
