# PROVE2 progress (one line per round)
- 06:10 round g2: 10136 new units checked (total 10136, ok 9967, fail 169), 702 s, remaining 0
- 06:15 round old: 2447 new units checked (total 2447, ok 2389, fail 58), 288 s, remaining 0
- 06:42 T2 done: 11,529 G2 units T2 (77.5%), twins 27/1252 groups split, locale 42 demoted; oracle for planted faults started
- 07:03 planted-fault test A done (see mut_summary_A.json); audit3 started
- 07:22 AUDIT3 (3,200): 73 bad = 2.28% FAIL. classes: false twins 45, slow 21, flaky/zone 11, state/replay 4. Fix: full gen3 check on ALL T1+ units + twin split, then audit 3b on fresh sample
- 07:46 full gen3 check part 2 started (8,522 of 13,758 done)
- 08:0x full gen3 check done on 13,758 units -> trust3.json (27 quarantined flaky/zone, 67 demoted slow, 47 of 1,232 twin groups split); audit 3b (fresh 3,200, new seeds/zones) started
- 08:50 planted faults A and B done; audit 3b: 14/3200 bad; exported
