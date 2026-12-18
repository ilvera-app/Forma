time: 2026-12-08T11:47:23.504Z
source: agent-a9c56a50aec12dbd8.jsonl
(helper output, saved verbatim; not owner text)

ZERO3 is finished. The report is at C:\Users\ilver\Desktop\AI\fork_az\guided\zero3\REPORT.md. The pass lines are in PASS_LINES.md in the same folder, and a MORNING-style line is appended to MASTER.md. Most of what you asked for did not pass.

**Test setup.** The boolean test covers 60 functions per exact minimum size, sizes 5 to 14. "Hard" means sizes 9 to 14, which is 360 tasks. The budget is 60,000 nodes per task. The judge found 0 bad programs in every arm of every round. I did not delete ladder14.bin, because the test needs it. The test top stays at size 14, because a size-15 ladder does not fit in 6 GB RAM.

**Results**
- **Mixed expansion (half size order, half net order) is a large, real win in the boolean world.** The fixed-source run F0 (1 seed) solved hard tasks as follows:

  | Round | 1 | 2 | 4 | 8 | 16 | 24 |
  |---|---|---|---|---|---|---|
  | Mixed | 30 | 153 | 174 | 256 | 296 | 306 |
  | Policy-only | 4 | 15 | 137 | 235 | 311 | 322 |

  - Controls at the same budget: plain 10, hand heuristic 106.
  - The frontier reaches the test top (size 14) at round 9.
  - At round 24, level 14 is solved 47/60. Zero2 solved 27/60 at its round 16.
  - Policy-only catches up around round 10 and is slightly better at the end, so the pass line "mixed ahead of policy-only by 12 at rounds 8, 16 and 24" fails at rounds 16 and 24.
  - There was no stability fix: one drop of more than 15 for mixed, none for policy-only.
- **Growth is not exponential.** A saturating curve fits best (AICc 137, against 177 linear and 180 exponential). It cannot be measured past the test top.
- **The adaptive task source with hindsight relabelling failed.** It composed solved pieces into harder tasks and relabelled every intermediate value the search built. It gave a strong round 1 (133 to 144, against 30 for fixed) and then stayed flat at 150 to 170 (A0 stopped at round 9, A1 at round 7).
  - Against the fixed source: -101 [-121, -81] at round 8 for A0, and -69 [-89, -49] at round 7 for B0.
  - B0 is a variant that extends one solved piece by a small random piece; it was stopped at round 7.
  - E0 (same extension source, no hindsight; 1 seed, stopped at round 15) was also behind: -47 at round 8 and -18 [-35, -2] at round 15.
  - A's composed tasks were mostly unsolvable (99 to 143 of 240 unsolved after the big budget, against 3 to 5 for fixed).
  - The pass lines for adaptive-beats-fixed (A1), not-capped (A2) and harder tasks (A3) all fail. The exponential claim (A4) is not supported.
- **Ablations (rounds 8 and 24):**
  - Shuffled labels learn nothing (1 and 2).
  - Frozen round-1 nets stay at their round-1 level: A0 133, E0 24.
  - Value head: 143 vs 155 in A0, 202 vs 209 in E0 (no help).
  - Oracle-trained arm was not repeated, and the plain/hand comparison at 4x budget was not run.
- **Integer world W2: not run.** None of the 10 named bit tricks were tested, so it counts as not passed.
- **String/list world W3 failed after 4 rounds.** I built the guided search on the str1 language (no lambdas). Every solution is re-checked on all 1,381 inputs, with 0 false positives. The test is 39 distinct real behaviours (strictly removed from training) plus 100 held-out landscape behaviours, at 10,000 nodes:

  | Arm | Real behaviours rebuilt (of 39) | Held-out landscape (of 100) |
  |---|---|---|
  | Plain | 23 | 3 |
  | Hand heuristic | 21 | 19 |
  | Hand heuristic + mix | 24 | 16 |
  | Learned guide, round 4 | 19 | 5 |

  - The learned guide beats neither plain nor the hand heuristic.
  - An exact-behaviour lookup in the 5,200-behaviour landscape store finds only 5 of the 39 real behaviours and 0 of the 100 held-out ones. Plain and hand search rebuild 21 to 24 of the 39 from nothing, so guided building writes no more than unguided search does. Evidence is weak (1 seed, 4 rounds).

**Limits**
- F and E have 1 seed, A has 2 but stopped early, and W3 has 1 seed.
- I stopped A0, A1, B0, E0 and W3 early to save CPU. A and B were already flat or far behind.
- The first launch of A blew up the library through huge tree sizes. I fixed it by capping tree size at 60 for hindsight targets, measuring library size by DAG size, and clipping the size input at 40, then restarted all runs. The first launch is in `zero3\aborted_v1`.
- Hindsight and composed targets were checked against the test functions by exact equality before use.
- Nothing outside zero3/ was touched except the MASTER.md line. At most 3 python processes ran at BelowNormal priority. The state_*.pkl files are 140 to 223 MB each and can be deleted.

Why adaptive failed is a guess, not tested. My composed targets looked random and sat far above what the guide could solve. Hindsight values were mostly easy, on-policy values. Both crowded the capped 250k-row training pool.
