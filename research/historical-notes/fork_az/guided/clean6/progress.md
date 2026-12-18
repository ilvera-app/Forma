# CLEAN6 progress (checkpoints)
## 15:27 checkpoint 0
- Read CLEAN5 report/pass lines/code. PASS_LINES.md written. Extractor = night4/closure.js (members-only import of a JSON array -> detached forEach).
## 15:33 checkpoint 1
- E1 PASS: fixed extractor (clean6/closure6.js) re-extracts c0075/78 toAlpha2; new piece = original on all 6,095 C6 inputs (0 diffs); the stored piece differs on 12 (control).
- E2 PASS: 143 loose-member pieces re-extracted: OLD extractor reproduces all 143 exactly; FIXED changes 6 (all array-like: toAlpha2, mngen list, validog x4); all 6 new pieces match originals on all C6 inputs. 137 unchanged. night4/closure.js patched (backup night4/closure_before_clean6.js).
- gen6.py (NEW6 + UNI6) written; tune: C6 catches both CLEAN5 held-out misses (info, tuned). Running: C6 runner on CLEAN5's whole held-out batch (runner cross-check).
## 16:03 checkpoint 2
- Runner mutrun6.js cross-checked on CLEAN5's whole held-out batch: per-set verdicts agree with CLEAN5's runner except 3 ADV catches that were time-out artifacts (2 known c0000/90; 1 new: c0128/66 m6, original 4.9 s vs mutant 1 ms, same answer). Fixed a runner bug (float time-out -> error on 22 slow units; box.js rounds now). On CLEAN5's batch (tuned, info only): C6 37/38 CLEAN3-def.
- mutrun6/box/mut6/gen6 frozen + hashes in PASS_LINES. Census NEW6 worker A running (~25 s/chunk). Held-out worker 0 started after cross-check; worker 1 starts when census ends. NU=2400 units, PER 6.
## 16:05 checkpoint 3
- CENSUS with new inputs DONE (1 worker, 27 min): all 10,436 trusted pieces got a full NEW6+UNI6 result vs ORIGINAL; ~1,040 new inputs per piece, 10.86 M calls; 0 differences, 0 slow, 0 flaky -> 0 wrong. Tarballs/work dirs deleted by the driver.
- Held-out: worker 0 running (1,143 units, 8,327 mutants), worker 1 starting.
## ## 16:36 checkpoint 5
- Held-out #1 (C6, frozen) stopped at 16:30 after 708 units: CLEAN3-def 79/102 = 0.775 (one-sided low 0.696); widened 92/115 = 0.800 (low 0.729). 0 false alarms on 708 copies. CLEAN5's 0.947 did not hold up on a bigger batch.
- C7 written (gen7.py REAL7+PREAL7), tuned on #1 misses (catches 15 of 23), frozen. Started census7 (worker A) and held-out #2 worker 0 (NU 1600, PER 9).
## 17:05 checkpoint 6
- census7 interim: 1 difference: c0114/3.js @agrora/decimal createInfo on '9672486822' (original object, stored RangeError). Re-checked each side in its own process: the ORIGINAL also fails the same way on a later run ('Array buffer allocation failed', 96 GB typed array). Memory-dependent, not a code difference -> not wrong; kept OUT of the trusted part as 'no clean result' (conservative).
## 17:11 checkpoint 7
- census7 DONE (REAL7+PREAL7, ~2,000 more inputs per piece): 10,432 of 10,436 full (99.96%); 0 wrong (the one difference, c0114/3, is memory-dependent: the original fails the same way when re-run); 4 no result (2 crash, 1 no fetch, 1 flaky both sides). trust_clean6.json: W2 10,431, W2u6 5.
- Held-out #2 (C7): worker 1 started after census7.
## 18:35 final
- Held-out #2 (C7, frozen, 1,526 units): CLEAN3-def 241/284 = 0.849 (low 0.809); widened 279/322 = 0.866 (low 0.831). 0 false alarms on 1,526 copies. 22 ADV catches came from the re-time rule; looked at examples: real slow faults (original 0-1 ms, mutant 2.4-4.3 s in all 3 rounds).
- Bound: k=1, N=10,431; pessimistic missed <= 2 -> 0.019%: B2 FAIL. Nothing running.
