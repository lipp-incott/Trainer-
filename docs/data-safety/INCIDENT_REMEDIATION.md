# Personal profile and sync safety — incident remediation (draft)
 
## Incident
A single account had two personal training documents. The coach's personal history selected the first returned document; a newer document had more workouts. Both documents existed in cloud storage. The owner's data was recovered separately using an exported backup and guarded database cleanup. No real account identifiers, records, or backups are included here.

## First implementation (review only)
- Pick a personal profile deterministically by latest workout date, then count, then ID. New signed-in profiles use an account-scoped ID instead of a random ID. Existing profile IDs are not rewritten.
- Keep alternative personal profiles intact in both apps. A History warning opens a review of preserved copies and allows full export; no automatic date-based deduplication or conflict resolution.
- Mark local saves pending before writing, even if cloud sync is ready. Serialize cloud pushes; do not clear dirty state until the completed batch matches the current local state. Defer periodic pull while a push is active.
- Trigger daily recovery snapshots after local writes and cloud load; report failed automatic recovery in Settings. Do not claim synced in the Cloud sync settings while the dirty marker is set.

## Remaining release blockers
1. Integrate onto PR 33 without losing its changes; regenerate client from coach engine and verify parity.
2. Implement full account-bound sync session generation and durable acknowledged baseline verification. Audit every direct svTry/push, restore, client import, program/merge mutation, sign-out, and app background path. Add explicit durable delete intent; an absent local object alone must never represent a deletion.
3. Handle legacy random-ID profiles and simultaneous first sign-in/offline creation via server-backed canonical identity or safe conflict review. Do not assume an existing remote personal profile is absent after a failed request. Do not merge same-date workouts merely because names or exercise counts match. Preserve conflicting versions and fields.
4. Confirm snapshot isolation across account switching, storage quota, corrupted JSON, iOS background/relaunch; offer recovery download without replacing current data.
5. Test no regressions in coach-client isolation, completed workouts, programs, acknowledgements, and deletion semantics. Full mocked browser gate, local PostgreSQL/PostgREST e2e, two real devices and owner test account; do not publish prior to approval.

## Tests in this draft
`node testkit/tests/data_safety_test.mjs` exercises the actual extracted app functions with synthetic data: selection independent of document ordering, stable account ID, alternate copy preserved, dirty-before-write, snapshot trigger, and delayed upload followed by a newer local change. These were run on the patched function extracts in Node 24. Full integration, live Supabase and iPhone not tested.

No SQL applied, no deployment. Branch is not release-ready.
