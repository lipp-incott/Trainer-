-- OPTIONAL hardening. Run only AFTER every coach device uses Library 1.2.6 and the migration has been verified.
-- The legacy two-argument mark_log_imported cannot check the revision, so an old cached app build that still calls it can
-- still hide a newer client revision. This removes the permission to call it. Older app builds will then fail to
-- acknowledge (workouts stay listed), which is the safe direction.
revoke execute on function public.mark_log_imported(uuid, text) from authenticated;
notify pgrst, 'reload schema';
-- UNDO:
--   grant execute on function public.mark_log_imported(uuid, text) to authenticated;
--   notify pgrst, 'reload schema';
