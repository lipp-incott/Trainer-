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
