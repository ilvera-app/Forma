# innovspeed LOG (id | idea | speed-up | identical? | keep/drop | why)
Fixed bench: QUICK=1 (10 programs/bucket), MS=100000000 BUDGET=1500, config base. Base results: results/base_B_b1_0.jsonl, base_B_b2_0.jsonl.
BASELINE (1 core): b1 (size 3-11): 6/10 built right, median 0.32 s per built program, but 3 of the 4 others burn all 1500 checks = 40-42 s each; overall 36 checks/s (~28 ms per check, ~34 network looks per check, ~0.8 ms per look).
           b2 (size 12-25): 4/10 built right, median 5.2 s, failures 28-56 s each; 39.5 checks/s.
           Time split (profile, failing small program): network layers 1-2 (row) 30%, layer 3 (forward) 30%, key making/encoding/GC ~15%, rest small.
E1 | network layers 1-3: 4 inputs per pass, same order + same float32 rounding (accum helper) | 1.26x small, 1.20x mid (checks/s 36->46, 39->47) | identical (0 of 20 differ) | KEEP | free, bit-for-bit
E2 | unroll 8 inputs instead of 4 | 1.19x/1.20x (same as E1 within noise) | identical | DROP | no gain over 4
F1 | give up earlier: BUDGET 1500 -> 400 (changes results: only for programs that fail anyway; solved ones needed <=311 checks) | b1 wall 125s->31s (4.1x), b2 209s->58s (3.6x) | changes results: built 6/6 and 4/4 same, WRONG 0, 3+5 failures now stop at 400 | KEEP as option | solved programs on quick bench need max 311 checks; risk: big programs may need more (see b3 check counts)
F2 | size-tiered budget: b1 BUDGET=40, b2 BUDGET=320 (changes results; tuned on only 10 programs per bucket, so overfit risk) | b1 125s->6.4s (19.5x), b2 209s->50.6s (4.1x) | built 6/6 and 4/4 same, WRONG 0 | KEEP as proposal, needs full 40x4 check | solved programs split in two groups: <=20 checks or ~260-295; nothing between 311 and 1500 seen in any saved result

## ROUND 2 (derive.cjs, results/baseFB1500_*.jsonl, run.ts now logs callC/callMs per build call and writes results after every program)
JOB1 FULL CHECK (40 programs per bucket, MS=1e8, base budget 1500 really run; 400/tiered DERIVED from per-call check counts, est. cpu-sum seconds; derivation validated by a real 400 run on b3: 8 built, 130 s vs derived 8, 164 s):
 b1: base 26/40 built WRONG 0 478s | 400: 26/40 139s | tier 40: 26/40 23s (built programs needed <=22 checks)
 b2: base 14/40 WRONG 0 620s | 400: 14/40 191s | tier 320: 14/40 160s (needed <=281)
 b3: base 10/40 WRONG 0 566s | 400: 8/40 164s (real 130s). LOST: b3_test_13-25 (needed 791 checks), b3_test_15-24 (1333 in one call, 2179 total)
 b4: base 5/40 WRONG 0 584s | 400: 4/40 163s. LOST: b4_f_h2-27 (1442 in one call, 1493 total)
 => 40 safe for b1, 320 safe for b2, 400 NOT safe for size 26+. Biggest solved needed 1442 checks.
 built at k=1 (one-shot top-1 chain): b1 21/26, b2 9/14, b3 2/10; the rest k=2 or 4. The one-shot is ALREADY the first stage of base.
C1 | network forward (layers 1-4) ported to C (cbench/fwd.c, gcc, -ffp-contract=off, double product+add then float32 round, same order) | 1.9x (-O2), 4.3x (-O3 -march=native): 766 -> 3297 full forwards/s, 16 rows | bit-identical (0 of 9600 floats differ) | microbench only, NOT wired in (node->C needs child process/addon; the row+wish caches already skip many passes, so real gain on a whole run is smaller than 4x)
I1 | cross-program cache of sub-wish answers by exact fingerprint | none | would be identical | DROP | logged all search-solved sub-wishes in b1 (65) and b2 (231): 0 seen in two programs (wishes carry each program's own example values)
