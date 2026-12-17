# Trainer Log — AI workstream handoff

## Start of every session

1. Read PROJECT_STATUS.md, ROADMAP.md, CHANGELOG.md, DECISIONS.md and this file.
2. Check the latest relevant Git branch and exact commit; confirm the workstream scope with the owner.
3. Identify parallel work and avoid editing another thread's files without coordination.
4. State any capability, access or test limitations explicitly. Never imply a live deployment or test occurred if it did not.

## Roles

- Product owner: final scope, design and production approvals.
- ChatGPT technical lead: independent code review, QA, architecture and copy-ready implementation prompts; no production modifications without approval.
- Main Claude developer: approved implementation, isolated fixes, tests, migrations, release artifacts.
- Dedicated UX thread: read-only Phase 22 audit and plan until scope/baseline approved.
- ChatGPT media thread: original exercise media and animation standards, mapping and integration design.
- Exercise research thread: catalog consistency, definitions and identity-safe proposals.

## Workstream handoff template

Copy this block for every milestone or transfer:

- Date/time:
- Workstream / phase:
- Status:
- Baseline branch + commit SHA:
- Scope and acceptance criteria:
- Completed changes:
- Changed files / proposed files:
- Tests executed (commands, environment, passed/failed counts):
- Evidence / artifact links / checksums:
- Tests not executed and why:
- Risks, migration and rollback:
- Open questions / approval needed:
- Dependencies / overlapping work:
- Recommended next task:
- Review owner:

## Coordination rules

- Use one canonical set of these files, kept with the GitHub project; update only facts supported by evidence.
- Prefer small reviewable branches/PRs, and don't overwrite another workstream's changes.
- Preserve exercise IDs, workout history and client compatibility unless a migration has been explicitly reviewed and authorized.
- No real client data, API secrets, private keys or production credentials in handoffs.
- Do not deploy, run live database migrations, or merge unreviewed changes without explicit owner approval.
- If documentation conflicts with actual code or Git history, flag the discrepancy and confirm the latest evidence rather than guessing.

## Handoff log

### 2026-12-17, exercise library audit (Thread 3)

- Date/time: 2026-12-17, 2:15 PM PT
- Workstream / phase: Exercise catalog research
- Status: Ready for review. Read-only; nothing implemented.
- Baseline branch + commit SHA: main 2cd693b (index.html be8ca7ec…0c87, client/app.html c77f6598…f7af, matching the 1.2.6 release hashes)
- Scope and acceptance criteria: audit the 924 definitions and the 1.2 catalog overlay; propose identity-safe fixes; no code, data or schema change.
- Completed changes: audit document (Claude Doc "Trainer Log — Exercise library audit (Thread 3)", https://claude.ai/artifact/6Zoqnha6nWCtnkC2jNuDhQ); decisions D1–D12 settled at the owner's request (DECISIONS.md D-009); D1 change spec (audit section 10).
- Changed files / proposed files: this branch changes only PROJECT_STATUS.md, DECISIONS.md, HANDOFF.md. D1, when approved, changes the XM block in index.html and regenerates client/app.html via tests/build_client_app.py.
- Tests executed: Node extraction of LX/XM/EXCAT/GM from index.html at 2cd693b, rerunning lxFind with the catalog override and hidden-picture redirect: 924 definitions (876 base + 48 additions), 186 XM keys, 141 GM keys; all 17 D1 rows confirmed (current vs target, equipment, weight step, barbell flag). XM/GM/EXCAT blocks identical in index.html and client/app.html.
- Tests not executed and why: tests/run_all.py and Windows quick run not run, because no app file changed and tests/ is not in the GitHub repo.
- Risks, migration and rollback: D1 changes how-to, muscles (past charts recalculate), weight step for 3 names and the hero picture for 7 names that today show the owner's gv picture. No stored data changes; rollback = previous index.html.
- Open questions / approval needed: owner go-ahead to implement D1 after 1.2.7; owner may overrule D4–D7 and D9 from gym knowledge.
- Dependencies / overlapping work: none with 1.2.7 or Phase 22. D2 waits for the 1.2.7 mus() fix and Phase 23.
- Recommended next task: implement D1 on a branch with the test plan in audit section 10.
- Review owner: product owner

### 2026-12-17, Library 1.2.8 data, decision D1 (exercise research thread)

- Status: Ready for review. Not published. Owner approved D1 ("go").
- Baseline: main 6f8299f; index.html = 1.2.6 release (be8ca7ec…). D1 also applies cleanly after the 1.2.7 coach-app diff (checked).
- Changed files: index.html and client/app.html (XM table only; client rebuilt by tests/build_client_app.py); tools/lib128_d1_patch.py; tests/lib128_test.py, tests/fixtures/lib126_resolution.json, tests/lib11_regress_test.py (D1 exemption), tests/run_all.py, tests/expected_counts.json; docs/LIBRARY_128_D1.md.
- Tests: full run_all on the 1.2.6 package with D1: 1,469 passed, 4 failed (all lib11_regress_test G1, D1 names only, intended). After the exemption: lib11_regress_test 18/18, lib128_test 9/9, isolation_audit 7/7. 0 unmocked Supabase requests.
- Not run: Windows quick run, real phone, live Supabase (not touched).
- Rollback: restore previous index.html and client/app.html. No data to undo.
- Next: owner checks a few of the 17 names on a phone; after 1.2.7 ships, rerun the patch script on the 1.2.7 index.html, rebuild the client app, run the suite, then publish with approval.

### 2026-12-17 (update), D1 corrections on the 1.2.7 candidate

- Owner corrections applied (D-010): lateral cable raise → Standing Low-Pulley Deltoid Raise; others confirmed.
- App files removed from the PR: apply with tools/lib128_d1_patch.py on the approved 1.2.7 files, then rebuild the client app.
- Baseline: 1.2.7 candidate r2 (PR 7, 0151ce4; index.html 65e0827f…). Full run_all incl. lib127_test: 1,530 passed, 0 failed, 43 runs; lib128_test 10/10 after adding D10.
- Next: when 1.2.7 is approved, re-run the patch + full suite on the approved files; then owner approval to publish.

### 2026-12-17, mus() custom-exercise muscle fix (exercise research thread)

- Status: Ready for review, not published. Independent of D1 (tools/lib128_mus_patch.py).
- Bug: custom exercises store app muscle keys; musD() read them via the library-word table, dropping 8 of 13. Reproduced on 1.2.7 r2 (quads+hams main scored glutes 0.5 only).
- Tests: lib128_mus_test 7/7 (4/7 fail on unfixed code). Full run_all on 1.2.7 r2 + D1 + fix: 1,538 passed, 0 failed, 44 runs, 0 unmocked Supabase requests. All 924 built-in definitions give identical muscles.
- Not run: Windows quick run, real phone. Rollback: previous index.html and client/app.html.
- Release order: approved 1.2.7 -> lib128_d1_patch.py -> lib128_mus_patch.py -> build_client_app.py -> full suite -> owner approval.
