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
| D-008 | Proposed (2026-12-17, exercise research thread) | Variation vs separate exercise rule: a variation keeps the movement pattern, main joints and roughly comparable load (grip, seated/standing, pause, tempo, attachment, small cable-height change); a separate exercise when the implement changes the load path, the stance changes the pattern, or one side replaces two (SSB vs straight bar, front vs back squat, single- vs two-leg, trap bar vs straight bar). Every variation keeps its own history. | Audit section 3. Needs owner approval to become the catalog rule. |
| D-009 | Settled by Claude, owner delegated (2026-12-17); implementation not approved | Exercise audit D1–D12: D1 definition-only repoints of 17 logged names (XM table only) as a data release after 1.2.7; D2 new muscle vocabulary/fields deferred to Phase 23 and after the 1.2.7 mus() fix; D3 two-hand swing; D4 Plate-Loaded Lateral Raise; D5 walking lunge to Bodyweight Walking Lunge, renegade row unchanged; D6/D7 unchanged (no evidence); D8 no merges, rear delt fly to Reverse Flyes with cable variation; D9 Cable Chest Press, Band Assisted Pull-Up; D10 standing cable row separate; D11 SSB squats get own definitions with D2. | No history, ID or stored-data change. Owner said "use your best judgment". Code/data change still needs owner go-ahead. Details: audit doc sections 9–10. |

## How to record decisions

Add IDs rather than silently rewriting history. Record the date, owner/approver, status (proposed/approved/rejected/superseded), alternatives considered, rationale, affected modules, rollback implications and evidence. Capture unresolved questions without treating AI recommendations as owner approval.

Production changes, deployments and live migrations require explicit product owner approval.
