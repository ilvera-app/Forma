time: 2026-12-10T22:09:14.825Z
source: agent-af5fb071a040e5e80.jsonl
(helper output, saved verbatim; not owner text)

# SORT2 report: which architecture fixes and speeds up buggy slow code by itself (sorting as the lab task)

Writing REPORT.md was refused (subagents may not write report files), so the full report is below. Work folder: `C:\Users\ilver\Desktop\AI\fork_az\guided\sort2\`. Pass lines were written in PASS_LINES.md before any run. Post-hoc changes are marked [POST-HOC]. Untested ideas are marked [PROPOSAL].

## 1. Answer in plain words
- **Keep v7.** It has four parts:
  - a checker with facts (each failing input is shrunk to a tiny counterexample);
  - "split the intent", where the children's contracts are **worked out by checks** rather than guessed;
  - a "small fix" restart rule;
  - a guide that only picks the split. The guide is trained across a family of 56-86 generated tasks. Its input is checked facts about the task, never code edits.
- From the buggy, slow bubble sort it reaches a correct sort, then n log n, by itself in 5 of 5 seeds. On held-out sorting tasks the guide's first proposal is the right split.
- **0 wrong programs** in every independent C check.
- Clever answers it did **not** find: binary search, quickselect, hash-based dedup, counting sort, and an adaptive method for nearly-sorted input.

## 2. What was built
- **lang.py**: a generic language.
  - It has numbers, arrays, index, compare, + - * //, for loops, if, calls and recursion, slice, concat and new array.
  - It compiles to Python with a step counter.
  - It has static types (number vs array) and a number bound of 2^40.
- **tasks.py**: each task is a spec checker, a buggy slow start program, an input domain and its cost input shapes.
- **arch.py**: the loop. Modules can be switched on and off: facts, split, derive, guide, ops, oneside, smallfix, fast, xiw.
- **runv.py**: runs versions × seeds in parallel at BelowNormal priority.
- **cprint.py**: prints any program to C. This is a second evaluator and gives real timing. Step counts in Python and C were equal every time.
- **final.py**: the independent check.
  - It compiles each program to C with gcc and compares the output with a Python reference that the loop never uses.
  - About 70,000 inputs per program: all arrays up to n=6, 20,000 random arrays up to n=300, and special arrays.
  - It measures worst-case steps and nanoseconds at n = 1e3, 1e4 and 1e5.
- **xi.py, xi_eval2.py**: expert iteration for the split decision over 86 generated tasks.
- **Cost judge**: worst case over generic input shapes (random, in order, reversed, all equal, few distinct; nearly-ordered shapes for sort_nearly).
  - [POST-HOC, from the coordinator] Earlier runs used random inputs only.
  - [POST-HOC fix] Slice and concat now cost their length; before, they cost 1 step each. The earlier claims were re-judged with this fix and they hold.

## 3. Versions and why each was tried
| version | what it adds | why |
|---|---|---|
| v0 | random generic edits + checker | baseline |
| v1 | facts: shrunk counterexamples become new tests; fault spectrum on them picks where to edit; hot spots guide the speed phase | "a bug is a visible gap" |
| v2a | intent split with random settings (kind, pivot, action per part, order, combine) | first try of the split idea |
| v2 | the loop chooses only the partition; child contracts are derived by checks, using the old correct program as the child: which order composes, which part needs no work, which part can be dropped | v2a almost never composed |
| v3 / v3w | learned guide on edits and splits (w = warmed from other seeds) | intuition |
| v4 / v4w | its own operations: blocks mined from good programs | "change its own language" |
| v3s | guide used only for the split choice, 30% exploration | v3 hurt the bug fix |
| v5 / v2s / v0s | [POST-HOC] small-fix rule: while still wrong, more than 4 accepted edits away from the start → restart from the start | dedup got stuck (deception) |
| v6 | one-side split: a runtime test picks ONE child and drops the rest; the test is derived by checks; option "first item is a parameter" | idea A (search, quickselect) |
| v7 | v6 + split decisions ranked by the guide trained across the task family (dense labels, task facts as input) | intuition across tasks |
| …f | same version on the faster loop; results identical try for try | speed |

## 4. Curves on sort
5 seeds, 1,000 tries each, worst-case cost judge. Each cell shows seeds correct / cost / growth exponent. Cost = worst-case steps summed over n = 32, 64 and 128. The exponent is measured from n=32 to n=128.

| tries | v0 | v1 | v2 | v3 | v3w | v4 |
|---|---|---|---|---|---|---|
| 50 | 1/5, 117k, 2.02 | 4/5, 86k, 2.00 | 4/5, 45k, 1.82 | 2/5, 54k | 0/5 | 2/5, 54k |
| 100 | 1/5 | 5/5, 54k | 5/5, 44k, 1.82 | 3/5, 46k | 3/5, 46k | 3/5, 54k |
| 200 | 3/5, 75k, 2.01 | 5/5, 54k | **5/5, 8.6k, 1.17** | 4/5, 46k | 4/5, 10k | 4/5, 27k |
| 400 | 4/5, 75k | 5/5, 54k | 5/5, 8.4k, 1.15 | 4/5, 17k | 4/5, 7.8k | 4/5, 8.3k |
| 1000 | 5/5, 74k, 2.01 | 5/5, 54k, 2.00 | 5/5, 7.7k, 1.15 | 4/5, 7.1k | 4/5, 7.0k | 4/5, 8.0k |

Milestones, counted in tries:
- **v0:** correct after 21-443 tries; never sub-quadratic.
- **v1:** correct after 8-84 tries; never sub-quadratic.
- **v2:** correct after 8-84 tries; sub-quadratic after 28, 65, 92, 141 and 183 tries (2.6-7.6 s).
- **v2a:** sub-quadratic in only 2 of 5 seeds (after 358 and 513 tries).
- **v3 and v4:** one seed never became correct.

**v7 against v6 on the held-out sorting tasks** (5 seeds; the only difference is how the split is chosen):

| task | v6: seeds sub-quadratic (tries) | v7: seeds sub-quadratic (tries) | v7 tries from correct to sub-quadratic |
|---|---|---|---|
| sort | 3/5 (323-964) | **5/5** (14, 18, 22, 39, 786*) | 3-6 |
| sort_nearly | 2/5 (21, 971) | **5/5** (14-42, 786*) | 3-9 |
| sort_small | 4/5 (39-815) | **5/5** (12-39, 330*) | 1-6 |

*In those seeds the bug fix itself took 783 or 329 tries.

v2 needed 16-106 tries from correct to sub-quadratic, so v7 needs about 15-25x fewer.

Best program found (v7, seed 2, sort):
```
def f(a): n=len(a); if n<=4: return b1(a)
  pv=a[n//2]; P0=[x<pv], P1=[x==pv], P2=[x>pv] (one pass)
  return f(P0) ++ P1 ++ f(P2)
def b1(a): the repaired bubble sort (bounds n-2-p with p from -1)
```
The pivot also moved by itself. It started at a[0] or a[last]; the worst-case judge then pushed it to a[n//2], and in some seeds to a[n//3] or a[n//4].

## 5. Independent check in C
gcc, compared with a Python reference the loop never sees.

| programs | wrong | worst-case exponent, n=1e3..1e5 (steps / time) | time at n=1e5 |
|---|---|---|---|
| sort v2, 5 seeds | 0 of 69,970 each | 1.09-1.12 / 0.99-1.15 | 136-199 ms |
| sort v7, 5 seeds | 0 | 1.12-1.13 / 1.06-1.11 | 113-158 ms |
| sort_nearly v7, 3 seeds | 0 | 1.12 / 1.12-1.14 | 99-108 ms |
| sort_small v7, 5 seeds | 0 of 69,862 | **1.00-1.01 (linear)** / 0.90-0.96 | 10-14 ms |
| sort_small v2f, seed 0 | 0 | 0.97 | 10.6 ms |
| ksmall v0, seed 1 | 0 | **1.00 (linear)** / 1.16 | 1.7 ms |
| ksmall v7, 2 seeds | 0 | 2.0 (n^2 in the worst case) | 6.7-7.5 s |
| sort v0, 5 seeds | 0 | 2.00 | 75-82 s (measured at 1e5 for 2 seeds) |
| cycle A (v1 and v2, old cost model) | 0 of 70,082 | v2 1.08-1.10 | 0.16-0.20 s |

- **Re-judging after the cost fix changes no earlier claim.** v2 sort is still n log n. sort_small is linear in C. ksmall v0 seed 1 is linear.
- Not checked in C: the 19 good held-out split decisions from xi.py, and the v0/v1 sort_small programs at n=1e5. I stopped that n^2 check to free the CPU. Its finished lines showed 0 wrong.

## 6. Task suite
Same code for every task; only the spec, start program and inputs differ. 3-5 seeds each.

| task | correct | best idea found | worst-case complexity | textbook best |
|---|---|---|---|---|
| sort | 5/5 | 3-way split on a middle pivot | n log n | n log n |
| sort_small (values 0..7) | 5/5 | the same split; with few distinct values the recursion stops early | **linear** (found by itself, but it is not counting sort) | linear |
| sort_nearly | 5/5 | the same split | n log n | adaptive, near linear: **not found** |
| ksmall (5 smallest) | 5/5 | v0 seed 1 found a non-textbook guard, `if k == len(r)`, which skips every round after the 5th. v6/v7 found the one-side split `if len(P0) >= 5: f(P0) else old(a)` | v0 seed 1 linear; v7 n^2 in the worst case (all-equal input) | linear |
| median | 3/3 (after the small-fix rule) | nothing | n^2 | linear selection: **not found** |
| search in sorted | 3/3 | the one-side split built a correct slicing binary search, but it costs 947-1,339 steps against 463 for the scan, so it was rejected | linear | log n: **not reachable** |
| dedup | 0-1/3 before the small-fix rule, 3/3 after | nothing | n^2 | linear (hashing): no map in the language |

- The loop also keeps an archive of different correct programs: 1-7 different cost profiles per run.
- **Speed of the loop:** 15 → 24 tries/s on sort (1.6x) with identical results. Smaller tasks run at 40-850 tries/s. A run takes 1-2 minutes.

## 7. What each part contributed
- **Facts (v1):** the bug fix comes 3-10x sooner (median 35 tries against 162 for v0). No speed gain on its own.
- **Splits with derived contracts (v2):** all of the n^2 → n log n gain. With random split settings (v2a) it rarely works.
- **Guide on edits (v3):** it hurts (7/10 correct against 10/10).
  - Diagnosis: only 0.8% of its labels are positive, and it learns inside one run only. It ends up pushing down the moves it picks most often.
  - Guide on splits only (v3s): neutral, so drop the edit guide.
- **Own operations (v4):** 0 improvements from about 700 macro tries. Drop.
- **Small-fix rule:** dedup went from 0-1/3 to 3/3 correct, median from 1-2/3 to 3/3. Keep.
- **Idea A (one-side split, v6):** BUILT, and it makes up 48 of the 72 split decisions. Its programs pass the checks, but on no task does it give a real gain:
  - search: slicing costs as much as scanning;
  - ksmall: only a small gain, and the worst case stays n^2;
  - median: the child would need a different spec (rank k), and no split can make that.
- **Expert iteration (xi.py):**
  - 56 generated tasks × 72 decisions = 4,032 labelled tries.
  - The guide's input is checked facts: probed output relations (permutation, non-decreasing, small output, …) and input facts (small range, nearly ordered, many repeats).
  - Held-out result: the first proposal is right on sort, sort_nearly, sort_small and ksmall. A random order would need, on average, the 36th, 36th, 15th and 9th decision.
  - Data curve, measured as held-out tasks solved by the first proposal: 0/5 with 0 training tasks, 1/5 with 6, 4/5 with 15 or more.
- **Transfer limit:** dedup ranks 40-58, worse than random (10.4).
  - Adding 30 tasks from 6 new generic relations (distinct, filter keeping order, member, count, count distinct; "keeps order + no repeats" never appear together) brings dedup to rank 16-21. That is still worse than random.
  - Search and median have 0 good decisions among the 72, so they cannot be scored.
  - This is one round of expert iteration, not yet a multi-round loop.

## 8. Generality guard
| hand-written item | generic or sort-specific |
|---|---|
| Edits: change constant, compare op, arithmetic op or variable; replace, wrap or unwrap an expression; delete, duplicate, insert or swap statements; add an enclosing loop variable to a loop bound | generic |
| Facts: counterexample shrinking, fault spectrum, hot spots, never-used statements | generic |
| Relation facts: same length, permutation, items come from input, non-decreasing, non-increasing, no repeats, keeps input order | generic |
| Input facts: small value range, nearly ordered, many repeats | generic |
| Partitions: cut by position (half / first / last); filter by compare with a chosen item (2 parts, any compare op); 3-way compare split (<, ==, >); optional "first item is a parameter" | generic. Note: the 3-way split is the move quicksort uses, but it is a generic group-by-compare move and was also used on dedup, count and ksmall |
| Derived combines: concat in some order, identity, drop, re-solve with the old program; one-side test (parameter vs pivot, or part size ≥ small constant) | generic |
| Cost shapes, small-fix restart, cost cap | generic |

- **Sort-specific items: 0.**
- Outside the system, as the brief allows: the spec checkers (the sort checker uses `sorted()` as a fast path) and the hand-written start programs.
- The same code, unchanged, ran on 6 other hand tasks and 86 generated tasks.

## 9. Pass lines
- **(a) 0 wrong — PASS.** 0 wrong in every C check (40+ programs, about 70k inputs each).
  - The C evaluator found 2 bugs in the language itself: Python allowed `list*1`, and Python numbers had no bound. Both were fixed in the language, and every run was redone after the fixes.
- **(b) buggy → correct by itself — PASS.** v0, v1 and v2 each 5/5.
- **(c) sub-quadratic by itself — PASS.** v2 and v7, 5/5 seeds, exponent 1.09-1.13 at n = 1e3..1e5 (C, worst case).
- **(d) beats v0 at equal budget — PASS.**
  - v2 costs 7.4k-9.2k against v0's 54k-75k, better in every seed.
  - v7 against v6: 5/5 seeds sub-quadratic against 2-4/5.
- **(e) 0 sort-specific items, same code runs on other tasks — PASS.** But the clever answers on those tasks were not found.

## 10. Next steps [PROPOSAL, in this order]
1. **Children with a CHANGED spec.** For example, "k-th smallest" with k as a parameter, or a lo..hi range as parameters. This is the missing generic move behind median/quickselect and a real binary search. Idea A without it gives no gain.
2. **Language additions:** index-range recursion, a while loop, and a counter/map array. These are needed for hashing, counting sort and log-n search.
3. **Multi-round expert iteration:** solved tasks become new training data; measure the curve round by round.
4. **Training tasks that combine relations**, so that dedup-like combinations transfer.

## 11. Files
All under `C:\Users\ilver\Desktop\AI\fork_az\guided\sort2\`:
- PASS_LINES.md, progress.md
- lang.py, tasks.py, arch.py, runv.py, cprint.py, final.py, summarize.py, suite_sum.py, xi.py, xi_eval2.py, mkwarm.py, smoke.py, smoke2.py
- `res\`:
  - main cycles: cA_sort.json + cA_summary.md, cB_sort.json + cB_summary.md, c7_*.json + c7_summary.md
  - speed and guide: cS_speed.json, cS_speed2.json, cG_guide.json, diag_fix.json
  - task suite: suite_*.json, suite2_*, suite3_* (+ suite_summary.md, suite2_summary.md)
  - expert iteration: xi_train.json, xi_train2.json, xi_held.json, xi_held5.json, xi_eval.json, xi_eval.log, xi_eval2.json, xi_eval2.log, xi_w.json, xi_label.log
  - C checks: final_cA.log, final_cB.log, final_ss.log, final_c7_*.log, final_rejudge_summary.txt
  - other: train_v3.json, train_v4.json, warm_sort.json, OLD_untyped_c2_v2.log
- `cbuild\`: the compiled C programs.
- Lines added to fork_az/MASTER.md. No worldmodel files and no other guided folders were changed. All my processes are stopped.
