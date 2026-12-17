-- Rollback for lib126_mark_log_imported_revision_safe.sql.
-- Removes ONLY the new three-argument function. The original two-argument function and all data are untouched.
-- After this the 1.2.6 coach app reaches its safe failure state: workouts are saved on the device, nothing is marked
-- received, they stay in the list, and the app says the database update is missing. Nothing is lost or duplicated.
-- To go back fully, also put the previous app files (1.2.5 or earlier) back on GitHub Pages.
drop function if exists public.mark_log_imported(uuid, text, timestamptz);
notify pgrst, 'reload schema';
