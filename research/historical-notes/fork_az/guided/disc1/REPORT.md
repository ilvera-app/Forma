# DISC1 REPORT (2026-12-08). Plain words. Pass lines: PASS_LINES.md (written first). Notes: progress.md
Answer keys (known optima) were never given to the search. Nothing here is a new discovery.

| Task | Pass line | Result | Verdict |
|---|---|---|---|
| S1 sorting n=3..8 (plain beam, score = count of distinct 0-1 vectors) | reach 3,5,9,12,16,19 | 3,5,9,12,16,19 reached for n=3..8 (n=8 with beam width 5, 2.4k expansions; width 1: 21-24) | PASS |
| S1 learned guide vs plain, equal compute | guide better | guide WORSE: n=7 width 100: 17-18 vs 16; n=8 width 50: 23-24 vs 19; n=9 width 100: fails/30 vs 26. n=9 plain stays at 26 (optimum 25) even with width 8000 | FAIL (no gain) |
| S1 random restarts (20,000 each) | baseline | n=5:9, n=6:12, n=7:17, n=8:23 (optimum 9,12,16,19) | baseline |
| S2 exact 4-input circuits, gates AND/OR/XOR/NOT, NOT costs 1 | exhaustive truth | exact for 63,500 of 65,536 functions (sizes 0..7: 4, 22, 128, 691, 3181, 12639, 27165, 19670); 2,036 functions need >= 8 (not resolved) | key made |
| S2 key checks | 2nd implementation | 63,496 circuits replayed in Python: 0 wrong; unpruned set search agrees on all 16,665 functions of size <=5 | PASS |
| S2 search matches optimum on >= 99% | beam search, Hamming distance vs learned distance (net trained on exact sizes <=5, tested on sizes 6 and 7, held out) | width 200, 200 targets each: size-6 targets optimal 9 (Hamming) vs 42 (learned); size-7 targets 3 vs 19. Width 1500, 60 targets: size 6: 12 vs 34; size 7: 4 vs 14. Learned also used fewer expansions | FAIL (far below 99%); learned guide clearly better than plain Hamming |
| S2 expert iteration (retrain on own verified finds) | improve per round | flat (42,35,43 optimal of 200): no gain, labels from beam are often not optimal | no gain |
| S3 Strassen 2x2 rank 7, from scratch | found, exact | 40 of 40 random starts gave exact integer rank-7 (entries -1,0,1); rank 6 control: 0 of 10 (as theory says). Checked two ways: exact tensor equality and polynomial expansion | PASS |
| S3 3x3 | rank < 27, 23 a stretch | exact integer (entries -1,0,1) found for rank 27 (6/6), 26, 25, 24, and 23 (1 of ~3 starts tried at that rank); rank 23 file int_n3_R23_s1.npy, polynomial check True, random matrix check 2000 True | rank 23 = known best (Laderman); equals, not better |
| S3 rank 22 (would be NEW) | exact | 2 processes x about 20 min (about 2-3 starts each, rank 22): 0 exact | not found |
| S4 bit tricks | - | NOT DONE (no time; not started) | NOT DONE |

## Short answers
- Can the machinery rediscover known optima it was not told? Sorting n<=8: yes (but a plain, simple heuristic already does it; the learned guide did not help and was worse). Strassen 7 and 3x3 rank 23: yes, from random starts, exactly checked. 4-input circuits: the exhaustive search is the exact key; the beam searches reach the optimum on only 10-20% (learned) of size 6-7 functions, so they do NOT rediscover optima reliably.
- Where the learned guide helps: circuits (a distance net trained on small exact sizes carries over to bigger held-out sizes, 2-4 times more optimal hits, fewer expansions). Where not: sorting networks (plain count heuristic is already strong; my net trained only on its own good paths, saw no bad paths, and ranked worse). Strassen/3x3: NO guide was built; only plain least-squares restarts with a push toward integers. So the guided-vs-plain test there is NOT DONE.
- Better than known: none. Sorting n=9 not even equal (26 vs 25). Rank 22 not found.

## Honest limits
- Circuit beam search stores function values, not wiring; size is exact by construction (each step adds one gate) but the beam circuits were not replayed as wiring. The exhaustive key circuits were replayed.
- The 2,036 functions of size >= 8 are unresolved (search stopped at 7), they are not "proved at 8".
- Sorting depth (layers) not tested. Only 0-1 and permutation checks for sizes (all 2^n 0-1 inputs and all n! permutations, 2 implementations).
- Rank 23 count: 1 success in the few starts run at rank 23; rank 24/25/26 succeeded faster. Starts per rank were small (not a clean success-rate).
- "Equal compute": sorting and circuits compared at equal beam width (expansions listed in logs); the guide's training time (net fit) is extra and not counted.

## Files (all in fork_az/guided/disc1)
sortnet.py (beam + guide), randbase.py, circ4.c (exact search), circ_check.py (checks), circsearch.py (beam, Hamming vs learned), circsearch_W200.log, circsearch_W1500.log, mm.py + pen.py (matrix mult search), verify_poly.py (polynomial identity), int_n*_R*_s*.npy (all exact algorithms: U,V,W matrices), circ4_best.bin / circ4_wit.bin (exact table + circuits).
