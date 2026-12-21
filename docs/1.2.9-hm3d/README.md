# Library 1.2.9: true 3D heat-map character

Owner request 2026-12-21. Decision D-022. Details, rebuild steps and test evidence: HANDOFF.md (2026-12-21 entry).

- raw/full_run_summary.txt: full regression on the final app files (1,820 passed, 1 failed: the date-expired phase22 fixture, also failing on live main).
- raw/rerun_phase22_after_fixture_fix.txt: phase22 108/108, isolation_audit, guard_selftest after the fixture fix.
- raw/hm3d129_test.txt: the 30 targeted 3D checks.
- raw/app_sha256.txt: SHA-256 of the shipped files.
- shots/: renders at 0, 90, 180 and 315 degrees with the test recovery colours (red high, orange recovering, yellow mild, green low).
