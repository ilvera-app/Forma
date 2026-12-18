# SYS2 REPORT: the false-friend breaker (2026-12-08). Plain words.
Pass lines: PASS_LINES.md (written before any result). Tables: out/tables2.md, out/tables3.md. Rounds: progress.md. Missing-knowledge list: MISSING_KNOWLEDGE.md. system/ (SYS1) was not changed.

## One-line verdict
The breaker works: wrong commits fall a lot and success rises. But the main pass line S1 FAILS: at the pre-registered point (wrong <= 5%) T1 success is 29.4% [23.1,35.8], line was >= 30.0 and lower bound >= 25 (SYS1: 16.9%). Gain over the SYS1-like system at the same rule: +14.2 [+10.2,+17.6] points.

## What was built
1. BATTERY: 1,172 fresh inputs (pd edge battery 201, literals taken from the pieces' sources 515, typed 142, grammar 314; none among the 1,863 stored inputs). All 12,395 pieces were RUN on it (node --permission, no writes, no child processes, empty env; 12,337 ran, 58 slow/crash). The judge (stored test inputs) is untouched, so battery and judge are separate. Check: pieces that fit all pool answers but fail the judge are not identical to the target on the battery in 99.6% of cases; correct pieces are identical in 81%, never below 98% agreement.
2. Check step (breaker): after the normal questions, up to 4 (+4 extra when the person disagrees with my best piece) questions from the battery that split the remaining candidates most. The simulated person answers the target's exact output (0/10/20% wrong, 10% "I don't know", and "don't care" on nasty inputs with probability dkn = 30% in the main run). A disagreement lowers that piece like any other answer.
3. Self-check (no human): among tied pieces, the one whose behaviour on the battery is the majority wins; outlier score and battery features go to the gate.
4. Early stop removed (switch). 5. Gate: boosted trees on 18 features, trained ONLY on experience wishes (self-play on memory, not T1/T2/T3), threshold chosen on held-out libraries of the experience set. 6. "Nothing fits": abstain list in MISSING_KNOWLEDGE.md.
Scope limits: the battery is global (same inputs for every piece), not per piece; all inputs are strings; person is simulated; experience wishes: only 5,484 distinct targets exist outside the test libraries, so "10k wishes" = those 5,484 with 2 human-noise seeds (about 11k); experience wishes are harder than T1 (20% success vs 41% raw), so the gate is careful.

## Operating curve (T1, human noise 10%, dont-know 10%, dont-care on nasty 30%; 3 seeds; 95% bootstrap over libraries)
Gate chosen BEFORE looking at T1 (wrong <= x% on held-out experience):
| system | point | T1 success | T1 wrong commit | T2 success / wrong | T3 success / wrong | honest "nothing fits" on unsolvable T1 |
|---|---|---|---|---|---|---|
| SYS1 report (noise 0, other gate) | 5% | 16.9 [11.5,22.6] | 5.1 | 1.9 | - | 95% |
| SYS1-like in SYS2 machinery (early stop, pool checks) | <=5% | 15.3 [10.6,20.2] | 4.4 | 1.8 / 2.6 | 2.8 / 2.4 | 95% |
| no early stop | <=5% | 19.2 [13.5,24.7] | 5.6 | 3.8 / 3.3 | 3.2 / 4.7 | 94% |
| SYS2 full (breaker) | <=5% | 29.4 [23.1,35.8] | 4.4 [2.0,7.5] | 7.1 / 2.4 | 6.2 / 5.1 | 94% |
| SYS1-like | <=10% | 23.2 [17.3,29.5] | 7.6 | 4.0 / 5.7 | 4.8 / 5.6 | 91% |
| no early stop | <=10% | 28.9 [22.4,35.3] | 10.0 | 6.5 / 6.9 | 6.7 / 8.2 | 87% |
| SYS2 full (breaker) | <=10% | 36.9 [29.8,43.8] | 9.6 [6.4,13.6] | 10.0 / 6.2 | 9.4 / 8.1 | 85% |
| no gate: SYS1-like | none | 38.8 | 24.6 [19.2,30.7] | | | |
| no gate: SYS2 full | none | 41.4 | 14.6 [10.4,19.5] | | | |
Paired SYS2 full minus SYS1-like: success +14.2 [+10.2,+17.6] at 5%, +13.8 [+10.0,+17.4] at 10%; wrong no different (the gate fixes wrong).
Looking at T1 afterwards (NOT pre-registered, optimistic): best success with wrong <= 5%: 30.8; <= 3%: 23.1; <= 7.5%: 35.0; <= 10%: 38.6; SYS1-like 16.9 / 10.4 / 22.2 / 26.5.
Other settings (same gate): noise 0: 35.6 / 5.8 wrong; noise 20%: 18.6 / 3.5; dont-care on nasty 0%: 29.9 / 3.8; 60%: 30.0 / 4.4 (no effect: the breaker did not need nasty answers much, or the gate does not use them).

## Pass lines (honest)
| line | needed | got | result |
|---|---|---|---|
| S1 | T1 success >= 30 at wrong <= 5%, lower bound >= 25 | 29.4 [23.1,35.8], wrong 4.4 | FAIL (0.6 under; lower bound 23.1) |
| S2 | success >= 34 at wrong <= 10% | 36.9 [29.8,43.8], wrong 9.6 | PASS (point) |
| S3 | no gate: wrong <= 10% at success >= 36 | 14.6% wrong at 41.4 | FAIL (from 24.6 to 14.6) |
| S4 | >= 50% of the 40 hard false-friend targets caught | wrong commits among them 34.2% -> 17.5% without gate (49% fewer); with gate 12.5% vs 12.5% | FAIL |
| S5 | early stop removal: wrong -3 or more, interval below 0 | -3.2 [-5.4,-1.0] | PASS |
| S6 | "nothing fits" >= 90% on unsolvable at S1 point | 94% | PASS |
| S7 | leak test (name words deleted) change <= 3 points; shuffled answers <= 2% | 29.4 -> 26.2 (-3.2); shuffled 0.0% | FAIL by 0.2 (control passes) |
| S8 | T2/T3 reported | T2 7.1, T3 6.2 (at 5% point) | reported |
Also: battery answers taken from ANOTHER target: success 1.1%, wrong 0.3% (the breaker really uses the right answers).
Hard false-friend targets: I count 40 of 240 (a wrong piece fits all 631 pool answers; SYS1 said about 45).

## Which part matters (each arm with its own gate, same 4,000 experience wishes, point 5%; T1 success, full2 minus arm; paired)
| removed | success diff | verdict |
|---|---|---|
| battery questions (no early stop, no checks, no battery) | +8.3 [+5.0,+11.8] | the breaker is the gain |
| all of it, back to SYS1-like | +13.7 [+9.4,+18.0] | |
| self-check vote | none provable (self 39.0 vs 39.9 no gate; no wrong change) | not proven |
| early stop (alone) | wrong -3.2 without gate; success +1.1 [-0.5,+2.7] | removing helps wrong, not success |
| pool judge checks added on top of the breaker | adding them lowers success by 3.2 [1.1,5.3] | do not add |
| 8 instead of 4 battery questions, name words, trust gate | intervals include 0 | not proven |
Note: ablation gates are noisy (the same arm moves 4-6 points when the gate is refit on 4,000 vs 5,484 wishes), so only gaps over ~8 points are firm.

## Honest nothing-fits / missing knowledge
At the 5% point 159 of 240 T1 wishes (seed 0) say "I do not know this yet": 123 have no correct piece in memory (need new knowledge), 36 have one (gate too careful). List with reasons: MISSING_KNOWLEDGE.md.

## Why S1 and S4 failed (plain)
Raw wrong commits stay at 14.6%: many targets have no right piece (about 54%), and the system commits to a close one when answers fit. The gate removes those but also drops some right ones. Experience wishes are harder than T1, so the gate is stricter than needed (T1 raw accuracy 74% vs 55% on experience). A gate trained on wishes closer to T1 (informative examples, near-copy removal like T1) is the next lever; I did not tune on T1.

## Next
1. Make experience wishes look like T1 (informative examples) and retrain the gate; 2. per-piece literal probes (global battery here); 3. real person test with plain input texts; 4. fetch knowledge from MISSING_KNOWLEDGE.md (123 of 159 need new pieces).
Files: fork_az/guided/system2/ (system/engine.py, run2.py, gate.py, analyze2.py, analyze3.py, memory.py; battery/; out/runs; progress.md; MISSING_KNOWLEDGE.md). No process left running.
