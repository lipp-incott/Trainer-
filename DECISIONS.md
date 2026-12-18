# Trainer Log — Decision register

Initial snapshot: 2026-12-17. Proposed decisions do not imply owner approval.

| ID | Status | Decision | Rationale / gate |
| --- | --- | --- | --- |
| D-001 | Documented in 1.2.6 review package | Use revision-checked acknowledgement, not the legacy client fallback. | Avoid acknowledging an unseen revision; 1.2.7 review may refine the mechanism. |
| D-002 | Proposed | Complete 1.2.7 correctness review before Phase 22 implementation. | Avoid layering UI changes onto unresolved sync correctness. |
| D-003 | Proposed | Permit independent read-only UX planning and media design while correctness work proceeds. | Parallel progress with no overlapping production edits. |
| D-004 | Proposed | One implementation owner per affected module; separate branches and coordinate integration. | Minimize conflicting edits. |
| D-005 | Proposed (2026-12-17, 1.2.7 thread); architecture accepted in principle by ChatGPT review | Integer revision (`rev`/`imported_rev`) with compare-and-set, plus strictly increasing `updated_at` for older app copies; legacy two-argument acknowledgement retired at release; all pre-1.2.7 acknowledgements re-checked by the app. | Alternatives compared: `clock_timestamp()` only (fails clock step-back and direct-update bypass). Needs independent re-review, staging verification and owner approval. |
| D-006 | Decided 2026-12-17 (see D-008) | Approve Phase 22 scope, navigation design and acceptance criteria. | Read-only audit done; the owner delegated the open questions to Claude's judgment. Implementation still gated by D-002. |
| D-007 | Pending | Approve Phase 23 animation format, quality bar and exercise-ID mapping. | Requires asset/performance/technical evaluation. |
| D-008 | Proposed (2026-12-17, exercise research thread) | Variation vs separate exercise rule: a variation keeps the movement pattern, main joints and roughly comparable load (grip, seated/standing, pause, tempo, attachment, small cable-height change); a separate exercise when the implement changes the load path, the stance changes the pattern, or one side replaces two (SSB vs straight bar, front vs back squat, single- vs two-leg, trap bar vs straight bar). Every variation keeps its own history. | Audit section 3. Needs owner approval to become the catalog rule. |
| D-009 | Settled by Claude, owner delegated (2026-12-17); D1 implementation approved by owner 2026-12-17 ("go"), release after 1.2.7 | Exercise audit D1–D12: D1 definition-only repoints of 17 logged names (XM table only) as a data release after 1.2.7; D2 new muscle vocabulary/fields deferred to Phase 23 and after the 1.2.7 mus() fix; D3 two-hand swing; D4 Plate-Loaded Lateral Raise; D5 walking lunge to Bodyweight Walking Lunge, renegade row unchanged; D6/D7 unchanged (no evidence); D8 no merges, rear delt fly to Reverse Flyes with cable variation; D9 Cable Chest Press, Band Assisted Pull-Up; D10 standing cable row separate; D11 SSB squats get own definitions with D2. | No history, ID or stored-data change. Owner said "use your best judgment". Code/data change still needs owner go-ahead. Details: audit doc sections 9–10. |
| D-012 | Decided by owner 2026-12-18 | Library 1.2.7 skips the Supabase STAGING SQL step (staging plan steps 1-3); the migration goes straight to production with the rollback ready. The automated end-to-end run (`sql/e2e127/`, real PostgreSQL + PostgREST + the real apps, 44/44) stands in for staging. Applies to 1.2.7 only; the standing rule "test database changes on staging first" is otherwise unchanged. | Owner answered "Skip" to the coordinator's question (recommendation was to run it). Production still needs ChatGPT approval of PR #7 and the owner's final go. Accepted risk: real Supabase Auth, its PostgREST version and the real tl_docs table are first exercised in production; mitigations: backups first, read-only checks before and after, `lib127_rollback.sql` ready. (Numbered D-012 because D-010/D-011 are in use on the Phase 22 branch.) |

## D-008 — Phase 22 open questions (2026-12-17)

Source: [Phase 22 mobile UX audit and implementation proposal](https://claude.ai/artifact/1JFo7YhD4ae2GPBoVrJX7V). Approver: product owner, who on 2026-12-17 asked Claude to "answer those questions for me and use your best judgment". Each item below takes the proposal's recommendation. Status: decided (delegated). Nothing is built until Library 1.2.7 is verified and live (D-002); findings are re-checked against 1.2.7 first.

| ID | Question | Decision | Notes / rollback |
| --- | --- | --- | --- |
| D-008.1 | Phase 22 essential scope | Tracks A (workout screen) and B (layout/accessibility) first; gesture track C (22.1–22.7) after. | Gestures work best once the screens underneath are fixed. |
| D-008.2 | Client header (B1) | Full profile card only on Overview; other client tabs show a compact one-line header that opens it. | Display only; no data change. |
| D-008.3 | Finish check (A2) | Offers Keep logging (default), Remove empty exercises, Finish anyway. | Remove empty exercises never touches sets with data. |
| D-008.4 | Keep screen on (A5) | On by default during workouts, with a Settings switch stored per device. | Fails silently where unsupported. New per-device preference; no change to synced data. |
| D-008.5 | RIR vs RPE wording | "RIR" in all visible text. | Labels only. Stored fields and keys (e.g. pref.rpeOff) keep their names, so logs, backup and restore are unaffected. |
| D-008.6 | Offline launch (O6) | Not in Phase 22. Revisit with a version check once 1.2.7 is stable. | Avoids stale cached versions on phones. |
| D-008.7 | Older workout screen in client/index.html | Treat as still reachable. Phase 22 leaves it unchanged. | Removing it is a separate cleanup that needs owner approval. |
| D-008.8 | Gesture decisions 3–5 (1.2.6 closeout doc) | Phone back = in-app Back; tab swipes yes, header strip only on a live Workout tab; exercise swipes from the exercise header only, never over set rows. | Every gesture keeps its existing button; Settings kill switch. |
| D-010 | Approved by owner (2026-12-17) | D1 mapping clarifications: split squat = Bulgarian split squat (Split Squat with Dumbbells, rear foot elevated); cable bench press = Cable Chest Press; assisted pull up = Band Assisted Pull-Up; clap push up shares Plyo Push-up; lateral cable raise = standing cable lateral raise (Standing Low-Pulley Deltoid Raise), not the seated bent-over Cable Seated Lateral Raise. | No new catalog entry needed. Logged names, history and device mappings preserved. |
| D-011 | Development approved by owner 2026-12-17 (roadmap step 2, "Library 1.2.8 exercise and muscle-tracking corrections"); release still needs final approval after ChatGPT review | Fix mus() so custom-exercise muscles are counted (8 of 13 app muscle keys were dropped). One expression in musD(); built-in definitions unchanged (all 924 checked). Ships as tools/lib128_mus_patch.py, independent of D1. | Changes muscle analytics for custom exercises only (corrects them). No stored data change. docs/LIBRARY_128_MUS.md |

## How to record decisions

Add IDs rather than silently rewriting history. Record the date, owner/approver, status (proposed/approved/rejected/superseded), alternatives considered, rationale, affected modules, rollback implications and evidence. Capture unresolved questions without treating AI recommendations as owner approval.

Production changes, deployments and live migrations require explicit product owner approval.
