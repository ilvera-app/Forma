time: 2026-12-10T23:12:01.055Z
source: agent-a6cb387ef8d8bbf6f.jsonl
(helper output, saved verbatim; not owner text)

# SORT4 report (23:43 to 00:11; stopped early because the owner parked the work)

Folder: `C:\Users\ilver\Desktop\AI\fork_az\guided\sort4\`. PASS_LINES.md was written before any run. [POST-HOC] marks changes made after seeing results. [UNFINISHED] marks work that did not finish. All my processes are stopped. Milestone lines are in fork_az/MASTER.md.

## 1. Plain answer
- **Moves rebuilt from tiny parts: yes.** With the shaped moves removed, a search over combinations of small parts rebuilt all 5 targets in 4 of 4 search orders:
  - the quicksort 3-way split;
  - quickselect;
  - index binary search;
  - counting sort;
  - table dedup.
- **0 wrong in C** on all 14 rebuilt programs.
- **But it is near brute force.** The whole move space is only 504 combinations, and some parts are already close to the answer (see the cheat audit).
- **Reuse works.** A move invented on one task solved 7 other tasks, usually in 1-2 tries.
- **Reach compounds, effort does not (yet).** In the no-guide ladder, tasks reached rose from 5/7 to 7/7. Tries per task fell (146 → 47), then rose again (129) as the list of concepts grew.
- **The learned guide is unfinished.** Its runs were stopped in rounds 1-4. The partial signs are mixed.

## 2. The parts (exact) and the move space
| part | definition | options |
|---|---|---|
| PICK | choose one item by index | array: a[0], a[n//2], a[n-1]; range: lo, (lo+hi)//2, hi-1 (3) |
| PART | split a part by `x OP picked item`; 1 or 2 steps, and step 2 can split any part made so far | target part × OP in {<, <=, >, >=, ==, !=} |
| COMB=cat | join the parts. Order (all permutations) and per-part action (rec / id / drop; [POST-HOC] + "one item") are **derived by checks** | |
| COMB=sel | LIFT a value computed once to a parameter p. TEST `p < sizes of the parts before` picks ONE child. Per part: head / rec(p − offset) / rec(p) / old program, **derived** | |
| RANGE | LIFT the first loop's bounds to lo..hi; PICK an index; TEST `a[i] OP anchor`. OP and the half to recurse on are **derived** | anchor ∈ {value computed at the top, a[0], a[lo], a[hi-1]} |
| TABLE | value-indexed table; per-item update; a loop; an emit rule | update {count, mark} × loop {values up, values down, input} × emit {all copies, one, one+clear, old program on the group} |
| CONCEPT | a solved task, callable, + a post step; or 2 concepts chained | post {id, first e, item at e, len} |

**Hand constants (generic):**
- n ≤ 4 goes to the old program.
- The table is used only if values are in 0..16n.
- A move is accepted only if it is cheaper AND its growth exponent is at least 0.3 lower (worst case over input shapes, including very large values).

**Space size:** split 468 + range 12 + table 24 = **504**.
- Size 3: 42 combinations.
- Size 4: 228.
- Size 6: 216.

## 3. The 5 rebuilt moves
Budget 600 tries each. "Tries" are given for size order, then 3 random orders.

| target | composition found | size | tries (size order; random 0/1/2) | combinations at that size |
|---|---|---|---|---|
| quicksort (sortA) | pick mid; part by x<pv; part the rest by x<=pv; concat, derived (rec, id, rec) | 4 | 65; 40 / 5 / 21 | 228 |
| quickselect (median) | pick mid; 2 partitions; lift (n-1)//2; select one child, derived (rec_off, head, rec_off) | 6 | 311; 4 / 20 / 46 | 216 |
| binary search (search) | lift range; pick (lo+hi)//2; test a[mid] < a[0] (derived); recurse on a half (derived) | 4 | 263; 96 / 355 / 379 | 228 |
| counting sort (sort_small) | table count; loop over values; emit all copies | 3 | 19 (random orders found a 3-way split instead, also linear) | 42 |
| table dedup (dedup_small) | table count/mark; loop over the input; emit one + clear | 3 | 29; 68 / 250 / 141 | 42 |

**C check** (gcc, 22k-70k inputs each): **0 wrong in 14 of 14.** Growth in C (steps):
- quickselect: 1.04-1.09 (linear);
- binary search: 0.085 (log);
- counting sort and table dedup: 1.00;
- quicksort: 1.15.

Caveat: for quicksort and quickselect the n=1e5 point did not run in C, probably because the very-large-values shape at n=1e5 exceeds the language's number bound (not checked). Their exponent is from n=1e3..1e4.

## 4. Ladder: 6 rounds, 39 generated tasks, held-out tasks in every round
Budget: 300 tries or 150 s per task.

**Variants:**
- **noguide:** fixed order (stored moves, then concepts, then fresh by size).
- **noinv:** primitives only, one partition step, no composition.
- **full:** learned guide + library.
- **frozen:** library and guide frozen after round 1.
- **nolib:** guide, but no library.

**Run 1 (hands-off, no code change between rounds), complete for noguide and noinv:**

| round | noguide: train reached | held reached | mean tries | via stored / concept / new |
|---|---|---|---|---|
| 1 | 4/5 | 1/2 | 149 | 0/0/5 |
| 2 | 4/5 | 1/2 | 97 | 3/2/0 |
| 3 | 4/5 | 2/2 | 88 | 1/5/0 |
| 4 | 2/4 | 1/2 | 190 | 0/3/0 |
| 5 | 3/4 | 1/2 | 171 | 1/3/0 |
| 6 | 2/4 | 2/3 | 207 | 0/4/0 |

- noinv solved 0/39.
- In run 1, the sorted-distinct tasks failed: a concat part could not be "keep one item".

**Run 2 = run 1 + [POST-HOC] "one item" action in concat; noguide complete:**

| round | train | held | mean tries (all) | mean tries (held) | via stored / concept / new |
|---|---|---|---|---|---|
| 1 | 4/5 | 1/2 | 146 | 183 | 0/0/5 |
| 2 | 5/5 | 1/2 | 54 | 151 | 4/2/0 |
| 3 | 5/5 | 2/2 | 54 | 78 | 2/5/0 |
| 4 | 4/4 | 2/2 | 47 | 38 | 0/6/0 |
| 5 | 4/4 | 2/2 | 104 | 53 | 1/5/0 |
| 6 | 4/4 | 3/3 | 129 | 92 | 0/7/0 |

- Reach rises to 100%.
- Tries fall to round 4, then rise: the fixed order walks through a growing list of concepts.
- Most later solutions are "sort, then take item/first k" (n log n), not quickselect.

**Guided variants [UNFINISHED]:**
- Run 1 full/frozen/nolib stopped in round 3-4.
- Run 3 (full/frozen/nolib with [POST-HOC] denser guide labels) stopped in round 2.
- Partial run 1 full against run 1 noguide, held-out mean tries: round 2 50 vs 151; round 3 1.5 vs 64. But train tasks in round 3 were worse (125 vs 88), and the guide missed tasks that noguide solved (topD5, distA cases).
- Run 3 full: rankA_q1 got quickselect on its FIRST try in round 2 (a move found only during guide labelling). One example only.

## 5. Pass lines
| line | result |
|---|---|
| (a) 0 wrong in C | **PASS** for the 14 rebuilt programs. The ladder programs were not C-checked [UNFINISHED]. |
| (b) rebuild from primitives, ≥ 2/3 orders, ≤ 600 tries | **PASS**: 5/5 targets, 4/4 orders each |
| (c) ≥ 3 tasks solved by a move invented on another task | **PASS**: 7 in run 2 (binary search ×4, 3-way split ×3) |
| (d) compounding over ≥ 5 rounds | **FAIL** for noguide: reach rises, tries fall then rise. Guided runs [UNFINISHED]. |
| (e) the guide lowers tries on held-out tasks | [UNFINISHED]. Partial: yes on rounds 2-3 held-out, worse on some train tasks. |
| (f) descending rank tasks need no more tries than ascending | **FAIL**: mean 186 vs 180 (run 2 noguide). The direction fact was added, but the fixed order does not use it. |
| (g) 0 task-specific items | **PASS** (hand constants listed above) |

## 6. Cheat audit (strict)
| result | (1) part shaped like the answer | (2) slow correct program as oracle | (3) held-out close to training | (4) post-hoc | (5) code changed between rounds | (6) retrieval instead of building |
|---|---|---|---|---|---|---|
| quicksort split | partly. The 3-way split is really composed (2 partition steps), but "concat with recurse" is the quicksort skeleton. | YES: part actions and order are derived against it | n/a | no | no | no |
| quickselect | YES: "select one child by p vs part sizes, recurse with p − offset" IS the quickselect skeleton. Only the partition and the actions are found. | YES | n/a | no | no | no |
| binary search | YES: RANGE (lift bounds, pick middle, test, recurse on half) is the binary-search skeleton. Only OP, anchor and half are found. | YES | n/a | no | no | no |
| counting sort | **YES, strongly:** "table count + loop over values + emit all" is counting sort in 3 choices | no oracle used (the checker only) | n/a | no | no | no |
| table dedup | **YES, strongly** (table + loop over input + emit one + clear) | no | n/a | no | no | no |
| ladder reuse | the stored moves are the skeletons above | YES | **YES**: held-out tasks differ from training by direction, k or rank | the "one item" action is post-hoc (run 2+); dense labels are post-hoc (run 3) | **Run 1: NO** (hands-off). Runs 2/3 changed code once, before starting. | **Concepts = YES**: a stored solved program + a post step. Stored moves = no: only the structure is stored, and actions are re-derived per task. |

- **Brute force:** the whole space is 504 combinations, and finds took 4-379 tries. This is close to enumeration. The count of how many of the 504 work per task was started and stopped [UNFINISHED].

**Hands-off run (run 1, the loop alone, no code change, all 6 rounds):**
- noguide reached 4/5, 4/5, 4/5, 2/4, 3/4 and 2/4 train tasks and 1-2 held-out tasks per round.
- It invented 5 moves in round 1, then reused them (binary search 4×, 3-way split) and built concepts.
- Tries per task fell then rose (149 → 88 → 207).
- Sorted-distinct tasks failed.

## 7. Honest verdict
- Moves can be composed from small parts and reused across tasks, with 0 wrong.
- But the parts for quickselect, binary search and counting are skeletons of those answers, and the space is tiny.
- There is no compounding of effort. Without a guide, tries rise as the library grows. The learned guide was not finished, so its effect is not shown.

## 8. Next steps [PROPOSAL]
1. Finish the guided runs (full / frozen / nolib with dense labels) and the brute-force count.
2. Break the skeleton parts into smaller ones (e.g. a select combine made from TEST + offset arithmetic), so the space is large and brute force fails. Then the guide must matter.
3. C-check the ladder programs.
4. Train the guide on messy programs (not done).

## Files
In `C:\Users\ilver\Desktop\AI\fork_az\guided\sort4\`:
- Code: inv.py (parts and moves), ladder.py (rounds, library, guide), tasks4.py (task family), rediscover.py, density.py, final4.py, summ.py, t_inv.py, t_tasks.py, PASS_LINES.md.
- `res\`:
  - rediscover.json/.log;
  - final4_rediscover.json/.log;
  - ladder_*_s0.json + .log for each run: run 1 = no tag, run 2 = `_v2`, run 3 = `_v3`.
- Copies of the sort3 code, unchanged: lang.py, cprint.py, final.py, arch.py, tasks.py, xi.py, xi3.py, runv.py, psplit.py.

