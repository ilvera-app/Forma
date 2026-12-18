time: 2026-12-10T22:42:22.556Z
source: agent-aa9d03281be1f337f.jsonl
(helper output, saved verbatim; not owner text)

# SORT3 report (23:09-23:41, CPU only, BelowNormal, at most 8 processes)

Writing REPORT.md was refused, so the full report is here. Work folder: `C:\Users\ilver\Desktop\AI\fork_az\guided\sort3\`. PASS_LINES.md was written before any run. Post-hoc changes are marked [POST-HOC]. Untested ideas are marked [PROPOSAL].

## 1. Answer in plain words
- **Gap 1 is closed.** I added one new generic move. It turns a number in the slow program into a parameter, then splits the input and gives each child a CHANGED parameter. The new parameter is found by checks.
  - Median: the loop found quickselect by itself, linear in C.
  - Search: the loop found an index-range binary search by itself, log n in C.
  - v7 found neither.
- **Gap 2: the new language parts work, but no clever idea appeared by itself.** The parts are a while loop, number parameters and a zero table indexed by value; Python and C agree on them.
  - The counting idea came only from a move I added by hand, "group equal items with a table". As you asked, it is marked HAND-ADDED and close to the answer, and it is NOT counted as invented by itself.
- **Gap 3: not compounding.** The guide got one jump after round 1, then stayed flat.
- **Gap 4: mixed.** Held-out "exists, descending" tasks transferred well; "rank, descending" tasks got worse.
- **Concept ladder (your proposal): reach compounds, effort does not.**
  - With solved tasks as concepts, round-3 tasks are solved that the frozen library and the plain loop cannot solve at the same budget.
  - Tries per new task did NOT fall.
- **0 wrong** in every C check.

## 2. Gap 1: children with a changed spec
The move (generic, hand-written, in psplit.py):
1. **LIFT:** a number expression is computed once from the input size or from constants, for example `(n-1)//2` or the loop bounds `1..n`. It becomes a parameter. The slow body with the parameter becomes the more general oracle g_slow(a, p).
2. **SPLIT WITH A PARAMETER MAP.** Two kinds, both found by checks against g_slow:
   - **pval:** split by compare with a pivot. The parameter is compared with the part sizes to pick ONE child. That child gets p, or p minus the sizes before it, or a 1-item answer.
   - **prange:** two loop bounds become an index range. A compare of a[mid] picks one half. There is no slicing.

| task (3 seeds, 1000 tries) | v7 (sort2) | v6p (move, no guide) | v8 (move, old guide) | v9 (move, round-4 guide) |
|---|---|---|---|---|
| median: seeds sub-quadratic | 0/3 (87k) | 2/3 | **3/3 (3.2-4.6k)**, at tries 143/185/366 | 0/3 |
| search: seeds log | 0/3 (512-687) | **2/3 (138-150)** | 0/3 | **3/3 (132)** |

- v8 and v9 fail on one task each for the same reason: the guide's top decisions fail on the loop's own messy program, and each failure costs about 170 checks.

C check (gcc, compared with a Python reference the loop never sees):

| program | wrong | worst-case step exponent, n=1e3..1e5 |
|---|---|---|
| median v8, 3 seeds | 0 of 69,970 | 1.007 (942k steps at n=1e5) |
| search v6p, seeds 0 and 2 | 0 of 21,865 | 0.09 (101-105 steps at n=1e5) |

The v9 search programs were not C-checked; only the in-loop check ran on them.

Best median program (v8, unused copy removed):
```
def f(a): n=len(a); return g2(a, (n-1)//2)
def g2(a, p0): if len(a)<=4: return s2(a,p0)
  pv=a[m//2]; P0=[x<pv], P1=[x==pv], P2=[x>pv]; S1=len(P0); S2=S1+len(P1)
  if p0<S1: return g2(P0, p0)  elif p0<S2: return P1[0:1]  else: return g2(P2, p0-S2)
```
Best search program (v6p seed 0):
```
def f(a): return g1(a, 1, len(a))
def g1(a, p0, p1): if p1-p0<=2: return s1(a,p0,p1)   # s1 = the old scan on the range
  mid=(p0-1+p1)//2
  if a[mid] < a[0]: return g1(a, mid+1, p1) else: return g1(a, p0, mid+1)
```

## 3. Gap 2: language additions
- Added: functions with number parameters (index ranges), a while loop, and `zeros(k)` (a table you index by value; it costs k steps). Python and C were checked against each other: equal steps and output on 260 inputs, and both raise an error on the other 40.
- Random edits that may use while or zeros (v8L, sort_small and dedup, 3 seeds each): they never appeared in a best program or in the archive. Dedup became worse: 1/3 correct, against 3/3 without them.
- **[HAND-ADDED, close to the answer]** Group-by-value split.
  - A table counts the equal items. Groups go in value order or in first-seen order.
  - Per group, the action is found by checks: the old program, all copies, one copy, or drop.
  - Guard [hand constant]: values must be at most 16n; otherwise it uses the old program.
  - The loop used it (v8g):
    - sort_small: 3/3 linear (C exp 1.00, 0 wrong).
    - dedup: 2/3 linear (C exp 1.00, 0 wrong).
  - [POST-HOC] With a new "very large values" input shape, dedup falls back to n^2. So it is a table, not a hash.
  - The real test is whether the system can COMPOSE this move from table + loop + derived actions. **Not done [PROPOSAL].**

## 4. Gap 3: multi-round expert iteration
- Fixed held-out set: sort, sort_small, sort_nearly, ksmall, dedup, median, search.
- Round 0 guide = sort2's dense labels. Each round adds the loop's own tries on 14-15 new tasks: the guide's top 8 decisions + 2 random ones. There are 117 decisions in all (72 old + 45 parameter splits).

| round | train rows | first proposal right | mean rank of first good (random 31.1) | median checks to best | new batch solved |
|---|---|---|---|---|---|
| 0 | 6192 | 5/7 | 7.3 | 106 | - |
| 1 | 6342 | 5/7 | 10.3 | **9** | 12/15 |
| 2 | 6492 | 5/7 | 7.0 | 9 | 13/15 |
| 3 | 6632 | 5/7 | 7.7 | 9 | 7/14 |
| 4 | 6772 | 5/7 | 6.3 | 9 | 8/14 |

- One jump: search got prange first after round 1. Then it was flat. **Not compounding.** A guide over a fixed decision set saturates.
- Cost-aware ranking (success per check): round 0 needs 15 checks to best, not 106. But there was no gain across rounds, and the first proposal fell to 3/7. **Drop.**

## 5. Gap 4: transfer to held-out relation COMBINATIONS
"Descending × rank" and "descending × exists" were never in training.

| task | round 0 rank of first good | round 4 | random |
|---|---|---|---|
| exists = (desc, all) | 2 | **1** | 39 |
| exists > (desc, small) | 8 | **1** | 39 |
| exists < (desc, dups) | 1 | **1** | 23 |
| rank max (desc) | 12 | 18 | 20 |
| rank mid (desc) | 12 | 41 | 30 |
| rank min (desc) | 33 | 56 | 30 |
| rank q1 (desc, small) | 35 | 53 | 30 |

- Mean 24.4 against random 30.1, so better than random on average. But the rank tasks got WORSE with training.
- Reason: the checked facts cannot tell ascending rank from descending rank, because a 1-item output is both non-decreasing and non-increasing.
- [POST-HOC] The order of the parts is now derived by checks. Before this fix, the descending rank tasks could not be solved at all. The held-out labels were redone after the fix.

## 6. Concept ladder (your proposal)
- Seed concepts are tasks the loop solved itself in this run: sort (quicksort), dedup (table), search, median.
- Allowed compositions: C(a) followed by a post step (X, X[0:e], X[e:e+1], or [len X], where e comes from the task's own slow program), or C2(C1(a)).
- Each candidate is checked on the spec and must be cheaper than the slow program.

| ladder task | round | growing library (tries) | frozen library (seed concepts only) | loop alone v8g, 1000 tries: seeds sub-quadratic |
|---|---|---|---|---|
| top3 / top8 sorted | 2 | solved (19): sort then first k | solved | 0/3, 0/3 |
| min item / q1 item | 2 | solved (32 / 40) | solved | 0/3, 2/3 |
| sorted distinct | 2 | solved (39): dedup then sort | solved | 3/3 |
| count distinct | 2 | solved (24): len of dedup | solved | 0/3 |
| dedup of sorted input | 2 | solved (5) | solved | 3/3 |
| first 3 distinct | 3 | **solved (16)**, via the concept sorted_distinct | NOT | 0/3 |
| 3rd distinct | 3 | **solved (80)** | NOT | 0/3 |
| min distinct | 3 | solved (20), via the concept min_item | solved (28) | 1/3 |

- **Reach compounds:** 3/3 round-3 tasks, against 1/3 for the frozen library and 0-1/3 for the loop alone.
- **Effort does not:** mean tries per task were 25.4 in round 2 and 38.7 in round 3. Concepts are ordered by fact match, which is a fixed rule, not learned. With alphabetical order it was 30 → 69.
- C check: 0 wrong on all 10. With the large-value shape, the sort-based ones are n log n (exp 1.16) and the dedup-based ones are n^2 (exp 1.98-2.0).
- [POST-HOC] The sort concept was first the counting version with a bubble-sort fallback. I switched it to the loop's quicksort solution. Both are the loop's own programs.

## 7. Pass lines
| line | result |
|---|---|
| (a) 0 wrong | **PASS**: 0 wrong in every C check (median, search, table dedup, sort_small, sort with large values, 10 ladder programs) |
| (b) median sub-quadratic in ≥2/3 seeds, search log in ≥2/3, same move | **PASS**: median v8 3/3 (exp 1.01); search v6p 2/3 (exp 0.09) |
| (c) new language parts checked in C; do the ideas appear? | **PASS** on the check. Appear by themselves: **NO** |
| (d) multi-round: last round ≥ round 0 on first proposal, and fewer checks to best | **PASS by the letter** (5/7 = 5/7; checks 106 → 9), but it is one jump, NOT compounding |
| (e) held-out combinations better than random | **PASS by the letter** (24.4 < 30.1), but the rank tasks are worse than random, so the real answer is mixed |
| (f) task-specific items = 0 | **PASS** (table below) |

## 8. Generality table (new items only; sort2's items unchanged)
| item | generic? |
|---|---|
| Lift a number value to a parameter (a value computed once from the size or constants, or the first loop's bounds) | generic |
| pval split: compare the parameter with part-size prefix sums; child parameter p or p−offset; 1-item answer; part order derived | generic (it is the quickselect shape, given as a move) |
| prange split: index range; compare a[mid] with a value computed before the loops, or with a[0], a[lo], a[hi−1] | generic (anchor a[0] = sort2's "first item is a parameter") |
| Language: parameters, while, zeros table | generic |
| Group-by-value table split + 16n guard | generic, but **HAND-ADDED and close to the answer** |
| Concept composer post steps: first-e / at-e / len | generic |
| Cost shape "very large values" | generic [POST-HOC] |

Task-specific items: 0. The checkers and slow start programs are outside the system, as before.

## 9. Next steps [PROPOSAL]
1. Let the guide rank CONCEPTS, not a fixed decision list. Train it on which concept matched which spec. Measure tries per new task over a longer ladder (more than 3 rounds). This is the real compounding test.
2. Compose the table move from parts (table + loop + derived per-group action) instead of giving it as one move.
3. Teach the facts the direction of a 1-item answer, for example a "rank from the top or the bottom" probe, so that descending rank transfers.
4. Train the guide on the loop's own messy programs, not only on clean starts, so that its top choices work inside the loop (this is the v9-median failure).
5. Gap 5 (sparse-attention guide) was not run.

## 10. Files
All under `C:\Users\ilver\Desktop\AI\fork_az\guided\sort3\`:
- PASS_LINES.md, progress.md
- **New code:** psplit.py (the gap 1 move and the table move), xi3.py (rounds and held-out combinations), concept.py (concept ladder), ladder_loop.py
- **Changed copies of sort2 code:** lang.py, cprint.py, final.py, arch.py, xi.py, tasks.py, runv.py
- **Tests:** t_ps.py, t_c.py, t_g.py, t_m.py, t_lc.py
- `res\`:
  - c1_* = gap 1; c2_* = new language parts; c3_* and c5_* = table move; c4_* = v9 guide
  - x3_* and x3c_* = rounds
  - ladder_* = concepts
  - final_*.log/json = C checks; lang2_check.log = Python vs C check of the new parts
  - prehoc\ = held-out labels from before the part-order fix
- Milestone lines are added to fork_az/MASTER.md.
- No process is left running. Disk C has 107 GB free. sort2, worldmodel and the other guided folders were not changed.
