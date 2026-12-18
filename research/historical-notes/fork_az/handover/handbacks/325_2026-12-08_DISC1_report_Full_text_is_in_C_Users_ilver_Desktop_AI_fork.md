time: 2026-12-08T07:30:29.476Z
source: agent-a48036979643ee08e.jsonl
(helper output, saved verbatim; not owner text)

DISC1 report. Full text is in C:\Users\ilver\Desktop\AI\fork_az\guided\disc1\REPORT.md; pass lines are in PASS_LINES.md in the same folder. The search was never told the known optima. Nothing here is a new discovery.

| Task | Result | Verdict |
|---|---|---|
| S1 sorting networks n=3..8, plain beam search (score = number of distinct 0-1 vectors left) | Reaches 3, 5, 9, 12, 16, 19, the known optima. At n=8 beam width 5 is enough (about 2.4k expansions); width 1 gives 21-24. Each network is checked on all 2^n 0-1 inputs and all n! permutations. | PASS |
| S1 learned guide vs plain, equal compute | Guide is worse. n=7 width 100: 17-18 vs 16. n=8 width 50: 23-24 vs 19. n=9 width 100: 30 or no network vs 26. Plain n=9 stays at 26 (optimum 25) even at width 8000. | FAIL, no gain |
| S1 random restarts (20,000 each) | n=5: 9, n=6: 12, n=7: 17, n=8: 23. Optima are 9, 12, 16, 19. | baseline |
| S2 exact key, 4-input circuits, gates AND/OR/XOR/NOT with NOT costing 1 | Exact size for 63,500 of 65,536 functions. Counts for sizes 0..7: 4, 22, 128, 691, 3181, 12639, 27165, 19670. 2,036 functions need 8 or more and were not resolved (search stopped at 7). Key checks: 63,496 circuits replayed in Python, 0 wrong; an unpruned set search agrees on all 16,665 functions of size 5 or less. | key made, checks PASS |
| S2 search vs optimum: beam search with Hamming distance vs a learned distance net trained on exact sizes <=5, tested on held-out sizes 6 and 7 | Width 200, 200 targets each. Size 6, optimal found: 9 (Hamming) vs 42 (learned). Size 7: 3 vs 19. Width 1500, 60 targets: size 6: 12 vs 34; size 7: 4 vs 14. The learned guide also used fewer expansions. The pass line was a match on at least 99% of functions. | FAIL (10-60% at best); learned clearly beats plain Hamming |
| S2 expert iteration (retrain on its own verified finds) | Flat over 3 rounds (42, 35, 43 optimal of 200). Beam finds are often not optimal, so the labels are noisy. | no gain |
| S3 Strassen 2x2 | 40 of 40 random starts gave an exact integer rank-7 algorithm (entries -1, 0, 1). Rank 6 control: 0 of 10. Checked by exact tensor equality, polynomial expansion, and random matrix products. | PASS |
| S3 3x3 matrix multiplication | Exact integer algorithms found for rank 27 (6 of 6 starts), 26, 25, 24 and 23. Rank 23 is int_n3_R23_s1.npy; it passes the polynomial identity and a 2000-product random check. Rank 23 equals the known best (Laderman), it is not better. Starts per rank were small, so these are not clean success rates. | rank 23 matched |
| S3 rank 22 (would be new) | 2 processes, about 20 minutes each, roughly 2-3 starts each: no exact solution. | not found |
| S4 bit tricks | Not started. | NOT DONE |

**Short answers**
- **Does it rediscover known optima it was not told?** Yes for sorting n<=8, Strassen 7, and 3x3 rank 23. A plain popcount beam already does sorting. For 4-input circuits it does not do so reliably.
- **Where the learned guide helps:** circuits, where a net trained on small exact sizes transfers to held-out larger sizes (2-4 times more optimal hits). Where it does not: sorting, where it is worse than the plain heuristic.
- **Matrix multiplication guide:** I built none. The search there is plain least-squares restarts with a push toward integers, so guided vs plain is NOT DONE for S3.
- **Better than known:** none. Sorting n=9 is not even equal (26 vs 25), and rank 22 was not found.

**Limits**
- The circuit beam search stores function values, not wiring. Its sizes are exact by construction (one gate per step), but those circuits were not replayed as wiring. The exhaustive key circuits were replayed.
- The 2,036 circuits of size 8 or more are unresolved, not proved.
- Sorting depth (layers) was not tested.
- The guide's training time is not counted in "equal compute".

All code, logs, the exact table (circ4_best.bin, circ4_wit.bin) and the exact matrix algorithms (int_n*_R*_s*.npy) are in C:\Users\ilver\Desktop\AI\fork_az\guided\disc1. fork_az/work and fork_az/pe were not changed.
