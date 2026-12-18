# SORT2 progress

## 21:47 checkpoint 1
- PASS_LINES.md written before runs.
- Built: lang.py (generic language + compile to Python with step counter), tasks.py (sort / dedup / ksmall: spec checkers + buggy slow starts),
  arch.py (loop with switchable modules: facts, split, guide, warm, ops), runv.py (parallel runner, BelowNormal), cprint.py (C printer, step counts match Python: 93 = 93),
  final.py (independent C-run check vs Python reference + timing to n=10^5).
- First smoke run (300 iters, v0/v1/v2 seed 0): no version fixed the bug in 300 iters; v0 bloated (fixed: equal fitness now only accepted if program not bigger).

## 22:05 checkpoint 2
- v2a (random split parameters: kind, pivot, op, per-part action, order, combine): on 5 training seeds it never found a real recursive split;
  it accepted "partition then re-solve with old bubble" splits (cheaper steps, still n^2). Reason: random search over ~1,600 split settings.
- v2 (NEW, architecture change): REASON FIRST for splits: pick only a partition (generic), then DERIVE the children's contracts by checks
  (which order of child results meets the parent spec, which part needs no work = identity, which part can be dropped). Found a recursive 3-way split by itself in 10-93 iterations, 5/5 seeds (untyped run).
- BUG FOUND by the C printer (second evaluator): my Python language allowed list*1 (Python repetition) -> C refused. Fixed with a static type check (numbers vs arrays) in the language kernel. All earlier runs discarded and re-run (res/OLD_untyped_*).
- Step limit lowered to 10 n^2 (+2000) so slow candidates time out fast; runs have a 240 s cap.

## 22:50 checkpoint 3
- Cost judge = WORST over generic input shapes (coordinator). v2 still 5/5 sub-quadratic; pivot moved by itself from a[0]/a[last] to a[n//2] (or n//3, n//4).
- Speed: 15 -> 24 tries/s on sort (same results try-for-try).
- Guide on edits hurts (7/10 vs 10/10); guide only on split choice = neutral. Diagnosis: 0.8% positive labels, learns within one run.
- Task suite (6 tasks): sort_small near-linear via 3-way split (exp 0.73-0.84); ksmall v0 seed 1 found a non-textbook linear guard; search/median stay linear/n^2; dedup deception fixed by "small fix" restart rule (post-hoc, all versions).
- Cost model fix: slice/concat now cost their length (Python and C agree). Re-judge running.
- One-side split (v6, idea A): built; ksmall found "if len(P0)>=5: f(P0) else base(a)" (quickselect-like) but worst-case shapes keep it n^2; search split never accepted (slicing costs as much as scanning).
- Started expert iteration (xi.py): 56 generated tasks x 72 split decisions, dense labels, guide on task FACTS, held-out = hand suite.

## 23:08 DONE
- v7 (derived intent splits + guide on split decisions trained across 56-86 generated tasks) = keep. Held-out sort/sort_nearly/sort_small: 5/5 seeds n log n (sort_small linear), 1-9 tries from correct to fast; v6 (random split choice) 2-4/5.
- C checks: 0 wrong everywhere (~70k inputs/program); sort v7 exp 1.12-1.13, sort_small exp 1.00, ksmall v0 seed 1 linear (exp 1.00); ksmall v7 still n^2 worst case.
- Not found: binary search, quickselect, hash dedup, counting sort, adaptive nearly-sorted. Missing: children with a CHANGED spec (rank/range parameters), index-range recursion, while loop, map.
- Report in hand-back (REPORT.md write refused for subagents).
