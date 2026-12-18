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

### 2026-12-17, Phase 22 implementation prep (Thread 2)

- Date/time: 2026-12-17, 3:10 PM PT
- Workstream / phase: Phase 22 mobile UX
- Status: Ready for review (plan). Prototype approved by independent review. Implementation not started.
- Baseline branch + commit SHA: plan checked against the 1.2.7 candidate = main 1.2.6 (be8ca7ec…) + PR 7 diffs, reproducing index.html 65e0827f…3bc9 and client/app.html 0ad9798b…23dd. Branch claude/project-thread-31geaw (PR 6).
- Scope and acceptance criteria: prototype/phase22/IMPLEMENTATION-PLAN.md (code map, four build slices, automated test plan); acceptance criteria in Phase22-proposal.txt.
- Completed changes: prototype revision 2; implementation plan; coordination-file updates.
- Changed files / proposed files: only prototype/phase22/* and the four coordination files. Future build: index.html (regenerating client/app.html), viewport line of client/index.html.
- Tests executed: prototype only, headless Chromium + Playwright: 24/24 regression and 49/49 review-fix checks, 0 script errors (prototype/phase22/tests/). Code map verified by reproducing the 1.2.7 candidate and diffing function lists against 1.2.6.
- Tests not executed and why: no app tests (no app change). Real-device swipe feel, Wake Lock and VoiceOver can't be automated.
- Risks, migration and rollback: no database or stored-data change; rollback = previous app files. Gestures behind a Settings switch.
- Open questions / approval needed: D-010 (P22-D1–D4), sent to coordinator.
- Dependencies / overlapping work: waits for PR 7 (1.2.7) live; rebase on PR 5 (1.2.8 D1) if it lands first. Never edits clg*/im*/sb* sync code or the 1.2.7 rest wheels.
- Recommended next task: once 1.2.7 is live, re-check the code map on the live commit, then build slice P22-1.
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-17, Phase 22 Thread 2 complete (awaiting authorization)

- Date/time: 2026-12-17, 3:15 PM PT
- Workstream / phase: Phase 22 mobile UX
- Status: Complete — awaiting the owner's authorization to begin Phase 22. Nothing implemented in the app.
- Baseline branch + commit SHA: branch claude/project-thread-31geaw (draft PR 6, keep as draft; do not merge or publish the prototype).
- Completed changes: D-010.1–.4 recorded as approved; duplicate D-008 resolved by renumbering the Phase 22 design decisions to D-011 (with a note in DECISIONS.md); IMPLEMENTATION-PLAN.md §5a (deferred rendering never changes sync: sync code untouched, deferral only inside R(), immediate redraw if the open workout changed), expanded "cannot be verified" table, §8 recheck steps.
- Tests executed: none new (documentation only). Prototype evidence unchanged: 24/24 and 49/49.
- Tests not executed and why: recheck against the released 1.2.7 waits for its release (plan §8).
- Open questions / approval needed: owner authorization to start Phase 22, after 1.2.7 (and 1.2.8 D1) are live.
- Dependencies / overlapping work: 1.2.7 (PR 7) has priority. Phase 22 never edits sync code or the 1.2.7 rest wheels.
- Recommended next task: when 1.2.7 is released, run plan §8, then wait for authorization before slice P22-1.
- Review owner: product owner

### 2026-12-18, Phase 22 authorized; test scaffolding (Thread 2)

- Status: Owner authorized the full Phase 22 implementation (gestures off by default, D-010.3). Build waits for the 1.2.8 code to be final (order 1.2.7 → 1.2.8 → A+B → C). No app files changed.
- Completed changes: `tests/phase22/phase22_test.py` drives the real coach app with mocked Supabase and the network guard. INV checks (sync code fingerprint, stored data after a scripted workout, no page errors) are pinned on the 1.2.7 candidate; ACC checks for tracks A, B, C report PENDING until built (`TL_P22=A,B,C` makes them binding).
- Tests executed: on the 1.2.7 candidate (index.html 65e0827f…): 23 checks, 0 failed, 16 pending; INV stable over 3 runs.
- Tests not executed and why: client/app.html driver not written yet (different navigation); needs release-package helpers (paths.py, netguard.py, p121_backend.py) that aren't in the repository.
- Risks: fixtures must be re-pinned on the released 1.2.7/1.2.8 (plan §8) before they are used as the gate.
- Recommended next task: when 1.2.8 is final, re-pin, re-check the code map, then build slice P22-1 on its own branch (PR 6 stays a draft prototype PR).
