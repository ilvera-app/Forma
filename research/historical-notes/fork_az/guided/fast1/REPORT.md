time: 2026-12-10T11:03:34.039Z
source: agent-afb18f44b7a715eeb.jsonl
(helper output, saved verbatim; not owner text)

# FAST1 REPORT (2026-12-10). Plain words. The tool would not let me write REPORT.md, so the full report is here.
Folder: fork_az/guided/fast1/. Nothing outside it was changed, except one line I added to fork_az/MASTER.md section 6. Pass lines were written before any result (PASS_LINES.md). Checkpoints are in progress.md.

## One line
The answers are the same and the search is much faster.
- **Loop search:** the set of programs that fit the spec is identical to the old engine's on all 7 LOOP2 families, at every level. At level 3 it is about 520x faster on one core and about 2,300x with 10 threads.
- **Straight-line search:** the answer sets are identical. It is 13-15x faster on one core and 80-90x with 10 threads.
- **Reach:** this buys 2-3 more levels of program size in the same time. New finds:
  - binary search, level 6
  - ctz and x*x, level 6
  - bit length and integer log2, level 5
  - clz and the "thermometer" code (1 << popcount) - 1, level 4
- **Not found:** absdu without a compare op (none up to 6 ops).
- Most of the gain is speed by a fixed factor. One pruning idea grows with size, but the search space still grows exponentially.

## What was built
- **feng.c + fast.py (new loop engine).** Same schema space, same tree list, same headers, premodes and posts as loop2/eng.c. Each idea can be switched on or off:
  - **TABLE:** the post check uses a bit table. All 265 posts are tested at once, 64 per word.
  - **SIMD:** one vector op covers 16 spec columns × 8 premodes, using 16-bit lanes. Values stay below 2^11, so this is exact.
  - **ORDER:** the cheap width-2 columns are checked first, ordered by measured kill rate.
  - **PFREE:** trees without p are computed once per iteration-count triple.
  - **TRIE:** headers that agree at one width share that part of the work.
  - **CLS:** trees with the same value table on the width-2 domain share the first check. This is exact.
  - **Threads:** a work counter hands out blocks of trees (work stealing). BelowNormal priority, at most 10 threads.
- **fenum.c:** a C copy of the Python tree enumerator. It gives the same trees in the same order for levels 1-4 (checked). Level 4 takes 0.6 s (Python: 27 s); level 5 (19.0 M trees) takes 17 s. It can also stream level 6 (976 M trees) without the duplicate check at the top level, which removes nothing.
- **fslp.c (new straight-line engine).** Same space as slp.c. Additions:
  - **SYM:** independent steps must come in a fixed order.
  - **LIVE:** programs with unused steps are cut.
  - **Threads.**
- A copy of the old slp.c with the 64-solution cap raised, used only for the comparison. LOOP2's old absdu+sltu run had stopped at 64 of the real 128 solutions.
- Windows gcc crashed on AVX code (stack alignment). Fixed by building with `-Wa,-muse-unaligned-vector-move`.

## Correctness (C1, C2): PASS
- **C1 (loop engine):** all 21 (family, level 1-3) pairs give IDENTICAL fit sets, for every combination of ideas: 7 variants × 21 pairs, 0 different. Logs: compare12.log, compare3.log.
  - Level 4: identical on 20,000-tree samples for 3 families.
  - CLS on vs off at level 4: identical.
- **C2 (straight-line engine):** absdu with sltu, without sltu and with msb at 5 ops, and with umin/umax and with sltu at 4 ops:
  - plain mode gives the identical raw set;
  - with SYM/LIVE, the set is identical after normalising (dead steps removed, independent steps in one order).

## Speed (S1-S3)
**Loop engine at level 3.** Old time is measured on this PC under other helpers' load. A quiet re-measure of flp2 gave old 401.5 s, new 0.57 s (x702) on one thread and 0.16 s (x2,464) with 10 threads.

| family | old s | one thread, all ideas | 10 threads |
|---|---|---|---|
| smear | 415 | 1.15 s (x361) | 0.24 s (x1,753) |
| invgray | 390 | 0.92 s (x423) | 0.19 s (x2,060) |
| parity | 456 | 1.11 s (x412) | 0.27 s (x1,717) |
| popc | 440 | 0.90 s (x490) | 0.21 s (x2,083) |
| flp2 | 454 | 0.59 s (x766) | 0.15 s (x3,112) |
| clp2 | 418 | 0.64 s (x653) | 0.16 s (x2,683) |
| rev | 463 | 0.51 s (x914) | 0.14 s (x3,345) |
| all 7 | 3,036 | 5.8 s (x522) | 1.3 s (x2,261) |

**Ablation (level 3, all 7 families, one thread).** Each row adds one idea to the row above.

| ideas on | time | speed-up |
|---|---|---|
| compiler flags only (old code, -O3 -march=native) | — | x1.16 (measured at level 2) |
| TABLE (bit-table post check) | 85.7 s | x35 |
| + SIMD | 27.6 s | x110 |
| + ORDER | 16.9 s | x180 |
| + PFREE | 14.0 s | x217 |
| + TRIE | 5.7 s | x530 |
| 10 threads | 1.3 s | x2,261 |

- 10 threads give only about 4x over one thread: the jobs are short and other helpers were using the CPU.
- Level 2: x143 on one thread, x437 with 10 threads.

**Level 4 and up: the factor is much smaller.** By the loop2 rule, levels 4 and up use only one post.
- Level 4: old about 172-189 s (measured on a sample). New 3.5 s on one thread (x49) and 0.96 s with 10 threads (x179).
- Level 5: new 33 s with 10 threads. Old estimate is about 4,900 s, plus Python enumeration that is not practical at this level.
- Reason: most of the level-3 gain came from checking 265 posts at once. With one post that part is gone.
- CLS gives x1.56 at level 4 and x1.40 at level 5. It does not grow.

**Straight-line engine (absdu, 5 ops).**

| op set | old | plain new | + SYM + LIVE | + 10 threads |
|---|---|---|---|---|
| no sltu | 33.9 s | x2.9 | x13.5 | x81 |
| msb | 45.1 s | x3.0 | x15.3 | x88 |
| sltu | 85.9 s | x2.6 | x13.2 | x92 |

- Two ideas gave no gain and are switched off: last-step inversion lookup and checking the widest point first.

**Pass lines:**
- S1 (≥30x one thread): PASS at levels 2-3 (x116-914), and also at level 4 (x49).
- S2 (≥100x with threads): PASS (level 3 x1,700-3,300; level 4 x179).
- S3 (≥10x straight-line): PASS.

## Fixed factor or does it grow? (R3)
- **Grows with size:** SYM + LIVE pruning in the straight-line search. Pruned-away factor at 2, 3, 4, 5, 6 ops: 1.0, 1.5, 2.8, 5.7, 13.0. At 6 ops: plain 6.55e11 nodes vs pruned 5.0e10.
- **Grows, from the enumeration side:** the C enumerator is 47x faster at level 4, and Python is impractical at level 5.
- **Fixed factor:** everything in the loop engine. TABLE, SIMD, TRIE, ORDER and threads are constant. CLS does not grow. The space still grows about 26x per level.

## Reach (R1): PASS
Largest level fully searched. Old = Python enumerator + old engine. New = C enumerator + new engine with 10 threads.

| budget | old | new |
|---|---|---|
| 1 s | level 1 | level 3 |
| 10 s | level 1 (level 2 takes ~15 s) | level 4 |
| 100 s | level 2 | level 5 (~50 s) |
| ~1 h | level 4 | level 6 (976 M trees, 28-45 min) |

New families searched up to level 5 or 6 (4 threads up to level 5, 10 threads at level 6).

| family | found at | time | program found |
|---|---|---|---|
| lowrun | level 2 | 0.3 s | — |
| mod3 | level 3 | 0.5 s | right only at EVEN widths; wrong at 7, 9, 11, 31, 33. Spec widths 2, 4, 8 do not pin odd widths. |
| evenpopc | level 3 | 0.6 s | — |
| clz | level 4 | 2.4 s | `a = 1 + (a or -(x>>p))` |
| thermo | level 4 | 2.7 s | — |
| bitlen | level 5 | 66 s | `a = p - ((p - a) or -(x>>p))` |
| ilog2 | level 5 | 97 s | — |
| ctz | level 6 | 1,707 s | `a = not(x or ((not a or x>>p) - 1))`, p = w..1 |
| x*x | level 6 | 2,719 s | textbook shift-add `a += (x and -((x>>p) and 1)) << p` |

- Every program in this table was re-checked with an independent Python evaluator (verify_found.py and inline checks): exhaustive at widths up to 12, including odd widths, plus random tests up to width 128.
- Result: 0 wrong, except mod3 (even widths only, as noted in the table).

## Hardest open items
- **H1, rev:** found again, at level 3 in under 1 s (LOOP2 needed 392 s).
- **H1, absdu WITHOUT a compare op: NOT found. FAIL.** The search is complete up to 6 ops:
  - 5 ops, with and without msb: none (complete search);
  - 6 ops, no msb: none (57 s, 5.0e10 nodes);
  - 6 ops, with msb: none (76 s, 6.4e10 nodes).
  - What blocks it: the textbook way (borrow bit by msb, then a conditional negate) needs about 10 ops. Exhaustive search cannot reach that size. 7 ops would take about 1.5 h with 10 threads; I did not run it in the time box. It needs composing from parts (the borrow bit as a found piece), not more brute force.
- **H2, binary search: FOUND. PASS.**
  - Task: lower_bound on a sorted list.
  - Given aid: one load primitive `ld(i) = L[i-1]`, like the compare-exchange given for LOOP2's sort; restricted op set {neg, ld, and, add, sltu}.
  - At most log2(n)+1 loop steps were allowed, so a linear scan cannot fit.
  - Spec: lists of length n = 2 (all), 4 and 8 (sampled).
  - Result: level 6 (10.9 M trees × 83 headers × 8 premodes), 44 s, exactly 1 program fits the spec. It is the textbook one: `a = a + (p and -(L[a+p-1] < x))`, p = n, n/2, ..., 1.
  - Checks: exact on all 45,918 lists and keys for n = 2 and 4, and on random lists for n = 16 to 256.

## GPU-style design and estimate (an ESTIMATE only; no GPU here, none rented)
- The kernel is already shaped like a GPU job: one block per (tree, header group); lanes are column × premode; every lane runs the same bytecode, so lanes do not diverge; the table lives in cache.
- Measured: 0.28 lane-ops per candidate. This CPU uses only 2.4% of its peak.
- At 2-10% efficiency, a mid to big GPU would be about 54-538x this CPU with 10 threads. This is untested.

## Honest notes
- Old times were measured while other helpers loaded the PC (about 57-68% CPU). Old runs are about 1.2-1.4x slower than LOOP2's own run yesterday, so the true speed-ups are a bit lower than the table shows (flp2: 702x quiet vs about 1,000x against yesterday's ~280 s, levels 1-3 included).
- With 10 threads the PC went near 100% CPU at times (BelowNormal priority, one heavy process at a time).
- Aid that stays, all hand-given: the schema grammar and op sets; for binary search the op set was cut down and `ld` was given; spec widths are powers of two only (that is why mod3 is wrong at odd widths).

## Files (fork_az/guided/fast1/)
- Engines: feng.c (feng6.dll is current), fenum.c (fenum3.dll), fslp.c (fslp2.dll), slp_big.c.
- Drivers: fast.py, fsearch.py, reach.py, reach6.py, bsearch.py, fslp.py, compare.py, tables.py, gpu_est.py, verify_found.py.
- Logs: old_all.log, compare12.log, compare3.log, quiet.log, lvl45.log, slp5.log, absdu6.log, reach_new.log, reach6.log, bsearch6.log.
- Data: old_res.pkl, compare_res.pkl.
- No processes of mine are still running.
