# Trainer Log — Decision register

Initial snapshot: 2026-12-17. Proposed decisions do not imply owner approval.

| ID | Status | Decision | Rationale / gate |
| --- | --- | --- | --- |
| D-001 | Documented in 1.2.6 review package | Use revision-checked acknowledgement, not the legacy client fallback. | Avoid acknowledging an unseen revision; 1.2.7 review may refine the mechanism. |
| D-002 | Proposed | Complete 1.2.7 correctness review before Phase 22 implementation. | Avoid layering UI changes onto unresolved sync correctness. |
| D-003 | Proposed | Permit independent read-only UX planning and media design while correctness work proceeds. | Parallel progress with no overlapping production edits. |
| D-004 | Proposed | One implementation owner per affected module; separate branches and coordinate integration. | Minimize conflicting edits. |
| D-005 | Pending | Choose a compatible synchronization correction. | Requires reproduction, precision/compatibility assessment, migrations, rollback and tests. |
| D-006 | Decided 2026-12-17 (see D-011; was numbered D-008 by mistake) | Approve Phase 22 scope, navigation design and acceptance criteria. | Read-only audit done; the owner delegated the open questions to Claude's judgment. Implementation still gated by D-002. |
| D-007 | Pending | Approve Phase 23 animation format, quality bar and exercise-ID mapping. | Requires asset/performance/technical evaluation. |

## D-011 (formerly D-008) — Phase 22 open questions (2026-12-17)

Source: [Phase 22 mobile UX audit and implementation proposal](https://claude.ai/artifact/1JFo7YhD4ae2GPBoVrJX7V). Approver: product owner, who on 2026-12-17 asked Claude to "answer those questions for me and use your best judgment". Each item below takes the proposal's recommendation. Status: decided (delegated). Nothing is built until Library 1.2.7 is verified and live (D-002); findings are re-checked against 1.2.7 first.

| ID | Question | Decision | Notes / rollback |
| --- | --- | --- | --- |
| D-011.1 | Phase 22 essential scope | Tracks A (workout screen) and B (layout/accessibility) first; gesture track C (22.1–22.7) after. | Gestures work best once the screens underneath are fixed. |
| D-011.2 | Client header (B1) | Full profile card only on Overview; other client tabs show a compact one-line header that opens it. | Display only; no data change. |
| D-011.3 | Finish check (A2) | Offers Keep logging (default), Remove empty exercises, Finish anyway. | Remove empty exercises never touches sets with data. |
| D-011.4 | Keep screen on (A5) | On by default during workouts, with a Settings switch stored per device. | Fails silently where unsupported. New per-device preference; no change to synced data. |
| D-011.5 | RIR vs RPE wording | "RIR" in all visible text. | Labels only. Stored fields and keys (e.g. pref.rpeOff) keep their names, so logs, backup and restore are unaffected. |
| D-011.6 | Offline launch (O6) | Not in Phase 22. Revisit with a version check once 1.2.7 is stable. | Avoids stale cached versions on phones. |
| D-011.7 | Older workout screen in client/index.html | Treat as still reachable. Phase 22 leaves it unchanged. | Removing it is a separate cleanup that needs owner approval. |
| D-011.8 | Gesture decisions 3–5 (1.2.6 closeout doc) | Phone back = in-app Back; tab swipes yes, header strip only on a live Workout tab; exercise swipes from the exercise header only, never over set rows. | Every gesture keeps its existing button; Settings kill switch. |

## How to record decisions

Add IDs rather than silently rewriting history. Record the date, owner/approver, status (proposed/approved/rejected/superseded), alternatives considered, rationale, affected modules, rollback implications and evidence. Capture unresolved questions without treating AI recommendations as owner approval.

Production changes, deployments and live migrations require explicit product owner approval.
