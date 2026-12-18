# FAST1 progress

## checkpoint 1 (~07:55)
- Pass lines first (PASS_LINES.md). New loop engine feng.c + driver fast.py (flags SIMD, TABLE, ORDER, PFREE, TRIE, CLS, threads).
- Fix: Windows gcc AVX stack alignment crash -> build with -Wa,-muse-unaligned-vector-move.

## checkpoint 2 (~08:35)
- C enumerator fenum.c: SAME trees in SAME order as python Enum, levels 1-4 (checked); level 4 0.57 s (python 27 s); level 5 = 19.0 M trees in 20 s.
- slp engine fslp.c: answer sets IDENTICAL to old (raw set in plain mode; normal form with symmetry/live pruning) for absdu
  sltu/nosltu/msb at 5 ops and minmax/sltu at 4 ops. 5 ops: plain 2.6-3x, +symmetry+live 13-15x single thread, 10 threads 81-92x.
  Last-level inversion and widest-point-first: NO gain.
- H2 binary search FOUND (bsearch6.log): level 6, 44 s, the only spec-fitting program = textbook; exact n=2,4 all, random to n=256.

## checkpoint 3 (~09:10)
- absdu WITHOUT compare: none at 6 ops (no msb: 57 s, 5.0e10 nodes; with msb: 76 s, 6.4e10 nodes; 4 threads) -> absdu6.log.
- Class cache (CLS) for the first chunk: exact (sets identical at level 4), 1.4x at level 4.
- New families to level 5 (reach_new.log, 4 threads): found bitlen (L5), ilog2 (L5), clz (L4), thermo (L4), mod3 (L3), lowrun (L2),
  evenpopc (L3); NOT found ctz, sq (x*x) up to level 5. Independent re-check (verify_found.py): all exact incl. odd widths,
  EXCEPT mod3 = right only at even widths (wrong at 7, 9, 11, 31, 33): spec widths 2,4,8 do not pin odd widths.
- Old engine levels 1-3 nearly done (old_all.log); next: identity+ablation table (compare.py), old level-4 sample, level 6 streaming.

## checkpoint 4 (~09:05)
- IDENTITY: all 21 (family, level 1-3) pairs: new fit sets IDENTICAL to old for every variant (compare12.log, compare3.log, tables.py).
- Level 3, 7 families: old 3,036 s (under load) -> new single thread 5.8 s (x522), 10 threads 1.3 s (x2,261).
  Quiet re-measure flp2 level 3: old 401.5 s, new 0.57 s (x702) / 0.16 s (x2,464). (LOOP2's own run yesterday: ~280 s.)
- Level 4 (identity post only, loop2 rule): old ~172-189 s (from 20k-tree sample, sets identical) vs new 3.5 s 1 thread (x49),
  0.96 s 10 threads (x179). Level 5 new 32.7 s (10 threads); old estimate ~4,900 s + python enumeration. Speed-up is SMALLER at
  levels >= 4: the big level-3 factor comes from checking 265 posts at once (bit table); with 1 post that part is gone.
- Class cache: x1.56 at level 4, x1.40 at level 5 (does not grow).
- GPU ESTIMATE (gpu_est.py): 0.28 lane-ops per candidate; CPU uses 2.4% of its peak; a GPU at 2-10% efficiency ~54-538x this CPU. Estimate only.
- Write of REPORT.md refused by the tool: full report goes into the hand-back.
- Running: level 6 streaming (no top-level dedupe, ~975 M trees) for ctz and sq (reach6.log).

## checkpoint 5 / FINAL (~12:10)
- Level 6 streaming (976 M trees, 10 threads): ctz FOUND (1,707 s; 507 general of 557 checked), x*x FOUND (2,719 s; shift-add
  a += (x and -(bit p of x)) << p). Both re-checked independently: 0 wrong (exhaustive w<=12 incl. odd, random to 128).
- slp pruning factor grows with size: nodes plain/pruned = 1.0, 1.5, 2.8, 5.7, 13.0 at 2..6 ops (plain 6 ops 6.55e11 nodes, 327 s at 10 threads).
- absdu 7 ops not run (estimated ~1.5 h at 10 threads; textbook route needs ~10 ops anyway).
- Full report is in the hand-back (REPORT.md write refused). MASTER.md section 6 line added.
