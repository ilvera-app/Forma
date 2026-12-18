start Sun Dec  6 08:52:22 RST 2026
baseline set 'base' (plain z3, real glue) started Sun Dec  6 08:52:23 RST 2026
unit tests pass (n9/unit_test.py): fake cvc5 sat vs z3 unsat -> unknown + loud log; cvc5 unknown never a verdict. Unit file renamed UNIT_*
base done: 66 PROVEN 1 BOUNDED (isTokenValid), sum 1298s wall 917s. race set started Sun Dec  6 09:07:49 RST 2026
race set KILLED by system (low memory) Sun Dec  6 09:08:48 RST 2026; not restarted (rule: only when asked)
resume Sun Dec  6 09:09:57 RST 2026: isTokenValid x2 plain, x2 race, one job
isTokenValid: plain1 BOUNDED 257s, plain2 UNKNOWN(timeout 10/14 goals) 616s, race1 PROVEN 98s, race2 PROVEN 99s => plain z3 is flaky (timing), race stable. Next: full race 1 job (race1job), then plain 1 job (base1job) Sun Dec  6 09:28:02 RST 2026
race1job done Sun Dec  6 09:50:19 RST 2026; base1job running
full results: race1job 67/67 PROVEN 1322s; base1job 66 PROVEN+1 UNKNOWN(diff_commonPrefix) 1704s => -22.4% (<25%: time line FAILS). Plants now (info) Sun Dec  6 10:18:31 RST 2026
plants killed by low memory at sd_h1 Sun Dec  6 10:24:26 RST 2026; report written
