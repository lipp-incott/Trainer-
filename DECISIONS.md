# Trainer Log — Decision register

Initial snapshot: 2026-12-17. Proposed decisions do not imply owner approval.

| ID | Status | Decision | Rationale / gate |
| --- | --- | --- | --- |
| D-001 | Documented in 1.2.6 review package | Use revision-checked acknowledgement, not the legacy client fallback. | Avoid acknowledging an unseen revision; 1.2.7 review may refine the mechanism. |
| D-002 | Proposed | Complete 1.2.7 correctness review before Phase 22 implementation. | Avoid layering UI changes onto unresolved sync correctness. |
| D-003 | Proposed | Permit independent read-only UX planning and media design while correctness work proceeds. | Parallel progress with no overlapping production edits. |
| D-004 | Proposed | One implementation owner per affected module; separate branches and coordinate integration. | Minimize conflicting edits. |
| D-005 | Pending | Choose a compatible synchronization correction. | Requires reproduction, precision/compatibility assessment, migrations, rollback and tests. |
| D-006 | Pending | Approve Phase 22 scope, navigation design and acceptance criteria. | Requires read-only audit and product owner review. |
| D-007 | Pending | Approve Phase 23 animation format, quality bar and exercise-ID mapping. | Requires asset/performance/technical evaluation. |

## How to record decisions

Add IDs rather than silently rewriting history. Record the date, owner/approver, status (proposed/approved/rejected/superseded), alternatives considered, rationale, affected modules, rollback implications and evidence. Capture unresolved questions without treating AI recommendations as owner approval.

Production changes, deployments and live migrations require explicit product owner approval.
