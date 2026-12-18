time: 2026-12-11T11:33:17.383Z
source: agent-a86b0a7a37ae3f704.jsonl
(helper output, saved verbatim; not owner text)

# INV2 report: growth judge, binary search, plain-search baseline, filter audit [PROPOSAL test]

The system would not let me write REPORT.md, so the full report is here. Folder: `C:\Users\ilver\Desktop\AI\fork_az\guided\inv2\`. I copied the code from inv1 and did not change inv1. I wrote PASS_LINES.md before any run. CPU only, BelowNormal priority, at most 3 of my processes at once. None of my processes are still running. Milestone lines are in fork_az/MASTER.md. Disk C has 95 GB free. [POST-HOC] marks any choice I made after seeing a result.

## 1. Plain answer
- **T1 median (linear select): PASS only with beam 12, which I chose after seeing results. FAIL with beam 6.**
  - Beam 6 is inv1's default. Only 1 law passes the check, and it is the quadratic one (C growth 1.91). No law improves on the slow program.
  - Beam 12: 8 laws pass. The judge picks pivot `a[(1+n)//2]`: C growth **0.999**, **0 wrong** on 69,970 inputs.
  - I chose beam 12 because inv1 had already shown linear laws at beam 12. So this PASS is [POST-HOC].
- **T1 sort: PASS.** The judge picks pivot `a[n//2]`: C growth 1.14 (n log n), 0 wrong on 69,970 inputs. The other 5 checked laws grow about 2.0.
- **T1 ksmall: FAIL.**
  - The 4 laws that passed the check only split the index range of the slow program into two parts, like `F(a,p0,mid) ++ F(a,mid,p1)`. That cannot make it faster.
  - The first of them took more than 240 s at n = 8192 in C. The judging was going to take about 40 more minutes, so I stopped it.
  - No faster law was found.
- **T2 binary search: PASS.** It was found from the generic parts:
  `a[0]<a[(p0+p1)//2] ? F(a, p0, (p0+p1)//2) : F(a, (p0+p1)//2, p1)`
  - C growth **0.10** (log).
  - **0 wrong** on 21,865 inputs, for all 5 such laws I judged.
- **T3 plain search: it finds neither quicksort nor quickselect, and could not in any realistic time.** Our method finds quicksort in 1 s. Section 4 says what this comparison does and does not prove.
- **T4 filter part removed: PASS.** Quicksort is still the first checked candidate, with 0 wrong in C. Building the term pool becomes about 250 times slower.

## 2. T1: cost judge that sees growth
**How it works** (growth.py, same code for every task):
- Keep every law that passes the bounded check.
- Run each one in C at n = 512, 2048 and 8192, on four input shapes: sorted, reversed, all equal, random.
- Growth = log(steps at 8192 / steps at 512) / log 16, taking the worst shape.
- A law must grow at least 0.3 less than the slow program. Among those, pick the lowest growth.

**Median, beam 12, all 8 checked laws:**

| pivot | C growth (worst shape) | old Python judge exponent |
|---|---|---|
| a[2] | 1.997 | rejected |
| a[p0//2+1] | 1.907 | 0.971 (inv1's pick) |
| a[1] | 1.998 | rejected |
| a[(p0+1)//2+1] | 1.870 | 1.229 |
| **a[(1+n)//2]** | **0.999 (picked)** | 1.324 |
| a[n//2+1] | 1.156 | 1.000 |
| a[(1+n)//2+1] | 1.104 | 0.945 |
| a[(p0+n)//2] | 1.953 | 1.551 |

- The old Python judge only tests n up to 128, and it ranks these laws almost backwards. Running C at large n tells them apart.
- Limit: "linear" was measured on 4 shapes only. A middle pivot can still be quadratic on a specially built bad input.
- Sort took 66 s and checked 6 laws. Pivots a[0], a[1], a[2] and a[n-1] grow about 2.0 on sorted input.

## 3. T2: binary search
**What changed compared with inv1** (all generic):
1. **Wider if-split generation:** for every test in the pool, try the 3 smallest terms that fit each side. Inv1 tried only 1 term per side and only the 6 best tests. This was not one of the three ideas you listed and it is not in PASS_LINES. I added it before the run.
2. **Extra probes:** big sorted arrays (14 to 40 items) with long runs of equal values.
3. **Shrink filter after the check:** run each law on 400-item inputs and measure the largest share of the work the recursive call keeps. Keep laws at 0.6 or below. I chose the 0.6 threshold by hand.
4. The midpoint term `(p0+p1)//2` was already in the grammar.

| run | if-candidates | passed bounded check | left after shrink filter | C growth | wrong |
|---|---|---|---|---|---|
| full (3 terms per side, extra probes) | 3,852 | 71 | 12 (keep 0.50; the other 59 keep 0.997) | 0.10 | 0 |
| no extra probes, 3 terms per side | 3,311 | 11 | 2 | 0.10 | 0 |
| no extra probes, 1 term per side | 684 | 0 | 0 | - | - |

- **What made the difference was trying more than one term per side.** The extra probes only added more checked laws.
- The shrink filter cleanly separates halving laws (0.50) from step-by-one laws (0.997).
- Time: 114 s for the full run, 34 s without extra probes.
- [HAND] This script only tries versions where two numbers are lifted to parameters (an index range). That skipped the one-parameter versions.

## 4. T3: plain search baseline (the CGO 2025 bar)
**Setup:** same grammar, same probes, same bounded check. No fingerprint merging and no solver shapes. Whole terms are listed by size (uniform-cost search, which is A* with h = 0), and every list term with an F-call is tested.

| target | size of smallest correct term | terms up to that size (exact count) | measured speed | time to reach it | found in budget? |
|---|---|---|---|---|---|
| quicksort (pivot a[0]) | 16 | 1.1e11 | 91k terms/s | about 14 days (estimate) | **no** |
| quickselect (pivot a[1]) | 37 | 1.5e29 | 88k terms/s | about 5e16 years (estimate) | **no** |

- Both runs stopped at the memory cap (4 million stored terms) at size 10: after 16 s for sort and 36 s for median. They did not use the full 300 s budget, which makes no difference here. The number of terms grows about 5.7 times per size step.
- The counts above size 10 come from an exact counting formula (count.py). It matches the real listing exactly at sizes 2 to 10. The times are estimates.
- Ours for comparison: quicksort 1 s and 3 checked candidates; quickselect 13 to 80 s; binary search 34 to 114 s.
- **Fairness:** this baseline has no merging at all. Real CGO-style searchers usually merge terms that give the same outputs. So this shows that merging plus solver shapes beat brute force. It does not show that our solver shapes beat a searcher that merges. That middle test was not run.

## 5. T4: audit
**Grammar parts chosen knowing the targets:**
1. `filter(x OP a[i], L)`: this is the partition step (sort4's PART part). The test below shows it can be removed.
2. The recursive call `F(...)` has restricted shapes. With one parameter, F only runs on a one-level filter of `a`. With two parameters, F only runs on `(a, i, j)`, an index range. That index-range shape is exactly what binary search needs.
3. The number pool:
   - `p - len(filter)`, which is quickselect's "rank minus size of the left part";
   - `(p0+p1)//2` and `+1`, the midpoint.
   This is generic arithmetic, but I chose how deep it goes knowing the targets.
4. Items `a[i]` with small index terms such as n//2 and (1+n)//2. This is where the middle pivots come from.
5. Lifting loop bounds and constants to parameters (sort4's psplit). It is generic, but it is what turns search into a function over an index range.
6. Hand constants: base case n ≤ 4, the termination guard, the shrink threshold 0.6, 3 terms per side, beam 6 or 12.

**Filter part removed (nofilt.py):**
- The filter now takes a condition built from two items plus the current list item x, such as `a[0] > x`. That gives 432 possible conditions, including fixed ones like `a[0] < a[1]`. I reran sort discovery with it.
- Quicksort was the **1st** checked candidate: `F({x | a[0]>x}) ++ {x | a[0]==x} ++ F({x | a[0]<x})`.
- 6 laws were checked. Lowest growth: pivot a[n//2], C growth 1.15, **0 wrong** on 69,970 inputs.
- Cost: building the term pool took 282 s and 33,822 terms, against 1.1 s and 1,844 terms with the original filter part.
- Only sort was rerun this way, not median or search.

## 6. Pass lines
| line | result |
|---|---|
| T1 median linear (C ≤ 1.15) and 0 wrong | **PASS with beam 12 [POST-HOC]; FAIL with beam 6** |
| T1 sort | **PASS** (1.14, 0 wrong) |
| T1 ksmall | **FAIL** (no faster law; judging stopped by me) |
| T2 log search (C ≤ 0.35) and 0 wrong | **PASS** (0.10, 0 wrong) |
| T3 baseline run and reported | **done**: finds neither target in budget (needs about 14 days and about 5e16 years) |
| T4 quicksort without the filter part | **PASS** |

## 7. Next steps [PROPOSAL]
1. Make the solver's search width grow on its own until the growth judge finds an improving law. This would remove the post-hoc beam choice for median.
2. Run the middle baseline: merging but no solver shapes. That shows what the solver shapes add.
3. Repeat the filter-part removal for median and search.
4. Add a deliberately bad input shape to the growth judge, to test the middle pivots.

## Files (in `C:\Users\ilver\Desktop\AI\fork_az\guided\inv2\`)
- PASS_LINES.md
- New code:
  - growth.py: the growth judge
  - bs2.py: binary search; the ablations use the NOEXTRA and TAG settings
  - baseline.py: the plain search
  - count.py: exact term counts
  - nofilt.py: filter part removed
  - t_bs.py: debug check of the binary-search law
- Results in `res\`:
  - growth_sort.json, growth_median.json (beam 12), growth_median_beam6.json, growth_ksmall.log (stopped)
  - bs2_search.json, bs2_search_noextra.json, bs2_search_noextra_k1.json
  - baseline_sort.json, baseline_median.json, baseline_counts.json
  - nofilt_sort.json
  - a .log file for each run
