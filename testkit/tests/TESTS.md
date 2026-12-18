# Trainer Log tests

See ../README.md for how to run everything. Suites (each prints PASS/FAIL per check and ALL PASS at the end):

| File | Covers |
|---|---|
| phase21_test.py | performance engine: 1RM estimates, trends, plateau/decline, recommendations, insight states, trainer-only visibility, records untouched |
| p21_regress_test.py | existing PR, series, records, history, strength and volume results identical to fixtures/coach-before-phase21.html |
| p21_ux_test.py | Performance card, history panel, logging strip, home insights at 390px and 1280px, no overflow |
| phase21_1_test.py | H = one progression rule set (RIR, missing RIR, hint = engine); M = tested max vs heaviest single vs estimate; A/G/D = inactivity, weekly goals, stable keys, dismissal and reappearance |
| scenario_check.py | the eight release scenarios through the real screens; screenshots in out/scenarios/ |
| phase20*_test.py, p20_*_test.py | Phase 20 blocks and periodization (fixtures/coach-before-phase20.html is the baseline) |
| core, workflow, progdash, edit, coachnav, navv2, pers, pers2, reliab, followup, followup2, p2pub, p5auto, acct | earlier phases, unchanged logic; paths made relative in 21.2 |
