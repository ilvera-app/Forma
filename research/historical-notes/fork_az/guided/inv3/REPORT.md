time: 2026-12-11T12:09:08.450Z
source: agent-ab77621868d3a95f7.jsonl
(helper output, saved verbatim; not owner text)

# INV3 report: removing the hand choices that INV2 listed [PROPOSAL test]

The system would not let me write REPORT.md, so the full report is here.

- **Folder:** `C:\Users\ilver\Desktop\AI\fork_az\guided\inv3\`. I copied the code from inv2 and did not change inv2.
- **Pass lines:** I wrote `PASS_LINES.md` at 12:40, before any run.
- **Limits:** CPU only, BelowNormal priority, at most 3 of my processes at once. None are still running.
- **Disk:** C has 93 GB free.
- **MASTER.md:** milestone lines are in fork_az/MASTER.md.
- **[POST-HOC]** marks any choice I made after seeing a result.

## 1. Plain answer
I ran items 1, 2 and 3 as one run. New file: `gen.py`.
- **Schedule:** the same for every task, with no per-task setting. In round r, terms can be up to size 5+r and the solver width is 2^r.
- **F:** takes any list term and any number terms from the pool.
- **Numbers:** built by plain enumeration by size.

Results:
- **Sort: PASS.**
  - Law: quicksort with pivot a[n//2].
  - Found in round 2 (size 7, width 4) after 6.5 s.
  - C growth 1.14. **0 wrong** on 69,970 inputs.
  - Rounds 0 and 1 found pivots a[0] and a[1]. The judge measured growth 2.0 for both, so the schedule widened by itself.
- **Binary search: PASS.**
  - Law: `a[0]<a[(p0+p1)//2] ? F(a, p0, (p0+p1)//2) : F(a, (p0+p1)//2, p1)`
  - Found in round 3 (size 8, width 8) after 60 s.
  - C growth 0.105. **0 wrong** on 21,865 inputs.
  - Comes with a [POST-HOC] bug fix; see section 3.
- **Median (linear select): FAIL.**
  - Not found in 900 s.
  - Its recursive call `F({x>a[n//2]}, p0-len({x<=a[n//2]}))` has size 14. The run only reached size 10.
- **Item 1 overall: FAIL** (2 of 3 targets).
- **Middle baseline** (merging, no solver shapes): it found **none** of the 3 targets in 900 s each.
- **Bad ("killer") inputs:** every law with a middle pivot becomes **quadratic** (growth about 2.0). They stay correct (0 wrong). So "linear" did not survive.

## 2. Pass lines
| line | result |
|---|---|
| 1. Auto width: all 3 targets, no per-task setting | **FAIL** (sort PASS, search PASS, median FAIL) |
| 2. Generic F (any list, any numbers, same size limit) | sort and search still found; median not in budget |
| 3. Number pool by plain size enumeration | binary search **still found**; quickselect **not found** in 900 s |
| 4. Middle baseline, same budget | run: finds **nothing** for sort, search or median |
| 5. Killer input in the growth judge | run: middle pivots become **quadratic** for sort and median |

## 3. What changed (gen.py)
**Pool:**
- Terms are built from the bottom up by size.
- Each term's values on the probes are computed from the values of its parts. Terms that give the same values are merged.
- Parts:
  - numbers: p_j, 0, 1, n, len(L), x//2, x+y, x-y
  - items: a[i]
  - lists: a, [], [v], head(L), filter(x op v, L)
  - tests: i<j, v op w
  - recursive call: F(L, i, ...), where L is any list term without recursion and the numbers are any number terms
- The only limit is the size cap, the same for everything.

**Removed:**
- The hand-picked number forms: p-len(filter), (p0+p1)//2, and the +1 rules.
- The rule "F only on a one-level filter" (1 parameter) and the rule "F only on an index range" (2 parameters).
- Beam 6/12 and "3 terms per side".

**Schedule:**
- Each round: size cap 5+r and width W = 2^r. W is used for 3 things: the beam of the concat solver, the beam of the if-chain solver, and the terms per side for the 1-split if.
- Every lift variant is tried in every round.
- All laws that pass the check in a round go to the C growth judge: n = 512, 2048 and 8192, worst of 4 shapes (sorted, reversed, all equal, random).
- The run stops at the first round that has an improving law: worst growth at least 0.3 below the slow program's growth. Among those, the lowest growth is picked.
- The cap is 900 s for every task.
- I dropped CEGIS (adding counterexamples as new probes). Wrong candidates are now just rejected by the bounded check.

**[POST-HOC bug fix]:**
- My first version judged only the 12 smallest laws per round, but PASS_LINES says all of them.
- With that version, binary search passed the check in round 3 but was never judged.
- I fixed it to judge all laws, ordered by inv2's measured "kept work", and reran search.
- Sort was not affected: it had at most 2 laws per round.
- The first search run is kept as `res/gen_search_solver_v1_judge12.*`.

## 4. Solver runs
| task | round reached | size cap | laws that passed the check | terms built | time | result |
|---|---|---|---|---|---|---|
| sort | 2 | 7 | 4 (pivots a[0], a[1], a[n//2], a[n//2//2]) | 65,194 (rounds 0–2) | 6.5 s to the pick | PASS: 1.14, 0 wrong |
| search | 3 | 8 | 90 (4 improve, all at growth 0.105) | 234,518 (rounds 0–3) | 60 s to the pick | PASS: 0.105, 0 wrong |
| median | 5 (3 of 15 variants done) | 10 | 0 | about 2.2 million | 900 s | FAIL |

- **Size of each law's largest part:**
  - sort: F(filter) is size 6
  - search: F(a, p0, mid) is size 7
  - median: F(filter, p0-len(filter)) is size 14, and the test p0<len(filter) is size 8
- **Median cost:** one lift variant took about 4 minutes at size 10, and the cost grows about 3 times per size step. Size 14 would take roughly 5 hours per variant, and there are 15 variants. This is an estimate; I did not run it.

## 5. Middle baseline
Setup:
- Merging: yes. Solver shapes: no.
- Concat and if are plain grammar parts, enumerated by size like everything else.
- A law counts as found if a recursive term in the pool matches the target on all probes.
- Same 900 s cap.

| task | size reached | size of the whole target law | terms built | found? |
|---|---|---|---|---|
| sort | 12 | 16 (pivot a[0]), 19 (a[n//2]) | 13.5 million | **no** |
| search | 12 | 23 | 16.2 million | **no** |
| median | 11 | 43 | 18.5 million | **no** |

**What the solver shapes add:**
- With the solver shapes, the pool only needs the parts of a law: size 6 to 7 for sort and search.
- Without them, the whole law must be in the pool: size 16 to 43.
- So, here, merging alone is not enough. The solver shapes are what make sort (6.5 s) and search (60 s) reachable.
- This is the middle comparison that inv2 lacked.

## 6. Killer inputs (item 5)
**How the bad input is built:**
- Take a pivot rule f. Put the smallest value at position f(n). Then put the next smallest value at position f of what is left, and so on.
- This makes every pivot the smallest item of its sub-list, because the filters keep the order of items.
- Rules used: n//2-1, n//2, n//2+1, (n+1)//2.
- These shapes were added to the judge only for this item. The pass/fail lines in section 2 use the 4 normal shapes.

| law | worst growth, normal shapes | worst growth, with killers | wrong |
|---|---|---|---|
| sort, pivot a[n//2] (this run's pick) | 1.14 | **1.996** | 0 |
| median, pivot a[(1+n)//2] (inv2's pick) | 0.999 | **1.998** | 0 of 69,970 |
| median, pivot a[n//2] | 0.998 | **1.999** | 0 of 69,970 |

- Each of the 4 killer inputs breaks every one of these laws, not only the law with its own rule.
- I rebuilt the median laws by hand from inv2's law text, because this run did not find median.
- So "linear" was only true on the 4 easy shapes.
- A select that is linear on every input needs a pivot rule that no single input can beat, such as median of medians or a random pivot. Neither is in the grammar.

## 7. Hand bias that still remains (audit)
1. **The list of parts.** Filter, len, //2, a[i] and head. Filter is the partition step. inv2 removed it for sort only, at about 250 times the cost.
2. **The rule that recursion must shrink.** With 2 parameters, "smaller" means a smaller p1-p0 (an index range); otherwise it means a shorter list. This is what lets F(a, p0, mid) count as smaller. I chose it knowing search needs it.
3. **Lifting numbers to parameters** (sort4's psplit). It is generic, but it is what turns search into a function over an index range.
4. **No nested recursion.** An F result cannot go inside a filter, len or test. I chose this for speed.
5. **The solver shapes** (concat by prefix, if-chain 2 deep, 1-split if). They are generic synthesis methods, but section 5 shows they carry the result.
6. **Schedule constants.** Start size 5; each round adds 1 to the size cap and doubles the width; 900 s cap; judge sizes 512/2048/8192; the 0.3 rule; small inputs (4 items or fewer) go to the old program. All the same for every task, fixed before the runs. The "judge every law" fix was made after a result.
7. **Probes.** inv2's extra probes (long runs of equal values, big sorted arrays) are used for every task. They were designed with search in mind.
8. **The judge's shapes.** The 4 easy shapes are what made "linear" look true (see section 6).
9. **Order of judging** (by inv2's kept-work measure). It only affects speed, because every law that passes the check is judged.

## 8. Next steps [PROPOSAL]
1. **Median:** solve the if-chain's branch pieces as their own small targets. For example, solve F's number argument as a sub-goal instead of listing every term up to size 14.
2. **Pivots:** put the killer shapes into the main judge. Then the search must find a pivot rule that survives them, which needs a random part or median of medians.

## Files (in `C:\Users\ilver\Desktop\AI\fork_az\guided\inv3\`)
- `PASS_LINES.md`
- `gen.py`: pool, schedule, solver and baseline modes, C judge, killer shapes
- `killer.py`
- `res\`:
  - gen_sort_solver.json (smoke run, 120 s cap)
  - gen_search_solver.json and .log
  - gen_search_solver_v1_judge12.json and .log
  - gen_median_solver.json and .log
  - gen_sort_baseline.json and .log
  - gen_search_baseline.json and .log
  - gen_median_baseline.json and .log
  - killer.json and killer.log

The sort solver ran only once, as the smoke test with a 120 s cap. It finished within that cap, so the 900 s cap never came into play.
