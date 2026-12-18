time: 2026-12-11T13:02:30.706Z
source: agent-a43d2afbb0ca0726f.jsonl
(helper output, saved verbatim; not owner text)

# LAD1 report: does invention compound? (13:19 to 14:02) [PROPOSAL test]

The tool would not let me write REPORT.md, so the full report is here.

- **Folder:** C:\Users\ilver\Desktop\AI\fork_az\guided\lad1\
- **Pass lines:** PASS_LINES.md was written before any run. The pilot changes and the restart are added to it.
- **Limits:** CPU only, BelowNormal priority, at most 3 of my processes at once. None are still running.
- **Disk:** C has 93 GB free.
- **MASTER.md:** milestone lines added.

## 1. Plain answer
**PASS: FAIL.** Pass line 2 fails.

**More tasks get solved with the library.**
- LIB solved 7 of 12 tasks. NOLIB solved 4.
- Three tasks were solved only by reusing old laws:
  - median: 1.0 s
  - third smallest: 0.2 s
  - three smallest: 0.5 s
- NOLIB found none of these three in 120 s.

**Tasks do not get cheaper with the library.**
- Only 3 tasks were solved by both arms: max, min and sort. None was 3x cheaper in LIB.
- Sort was about 9x dearer in LIB: 62,551 terms and 83 s, against 6,921 terms and 1.9 s.
- LIB also failed sorted_distinct, which NOLIB solved in 1.1 s.
- The cause: every library part makes the pool bigger at every size.

**0 wrong in C.** 17 laws, each run on 70,082 inputs, all 0 wrong.

**Task order matters a lot.** SHUF (shuffled order) solved 6 of 12, but not the same ones as LIB.
- It got count_distinct and min from the library.
- It missed is_sorted, median and third smallest.

**Known limit (the note from INV4):**
- The sort law uses the item at position n//4 as its pivot. It passes the 4 fixed bad inputs.
- A bad input built for that pivot makes it slow: growth 1.98, which is close to the slow program's 2.0.
- So every law that reuses this sort is slow on such an input too.
- Only max, min and is_sorted stay fast on bad inputs built for their own laws.

## 2. Pass lines
| line | result |
|---|---|
| 1. LIB solves more than NOLIB | **PASS** (7 vs 4) |
| 2. On tasks both solve, at least 3 later tasks at least 3x cheaper in LIB | **FAIL** (0 tasks. Both arms solved only max, min and sort. NOLIB terms ÷ LIB terms: 1.0, 0.89, 0.11) |
| 3. 0 wrong in C | **PASS** (17 laws × 70,082 inputs, 0 wrong) |

**[POST-HOC] view, not the pass line.**
- On the 3 tasks only LIB solved, NOLIB built 345,000 to 365,000 terms in 120 s and found no law.
- LIB built 1,320 to 14,218 terms.
- So LIB was at least 24x to 260x cheaper there. This is a lower bound against a search that failed, not "both solved".

## 3. Per task (run 2, cap 120 s)
Each cell: solved / seconds / terms built.

| # | task | NOLIB | LIB | library parts in LIB's law | SHUF |
|---|---|---|---|---|---|
| 1 | max | yes / 0.2 / 2,714 | yes / 0.2 / 2,714 | none | yes / 0.3 / 2,714 |
| 2 | min | yes / 0.4 / 2,714 | yes / 0.7 / 3,066 | none | yes / 0.2 / 898, law `take(L_sorted_distinct(a),1)` |
| 3 | range | no | no | - | no |
| 4 | is_sorted | no / 120 / 923,547 | **yes / 73.9 / 778,304** | X2 (= a[1]), twice | no |
| 5 | sort | yes / 1.9 / 6,921 | yes / **83.4** / 62,551 | none | yes / 23.4 / 37,643 |
| 6 | sorted_distinct | yes / 1.1 / 7,069 | **no** / 139 | - | yes / 1.8 / 8,031 |
| 7 | count_distinct | no | no | - | **yes / 0.2 / 543**, law `[len(L_sorted_distinct(a))]` |
| 8 | median | no / 120 / 345,216 | **yes / 1.0 / 14,218** | L_sort ×2, L_max, X4 | no |
| 9 | third_smallest | no / 120 / 346,229 | **yes / 0.2 / 1,320** | L_sort, X4, X2 | no |
| 10 | three_smallest | no / 120 / 364,511 | **yes / 0.5 / 1,693** | L_min ×2, X9, L_third_smallest | yes / 5.6 / 14,303 (L_min, L_sort ×2) |
| 11 | second_largest_distinct | no | no | - | no |
| 12 | mode | no | no | - | no |

SHUF task order: median, mode, max, third_smallest, sorted_distinct, count_distinct, is_sorted, second_largest_distinct, sort, min, three_smallest, range.

**Laws LIB found** (F = the task's own function called on a shorter list):
- **max:** `a[0]>a[1] ? F({x in a | x>=a[0]}) : F(drop(a,1))`
- **min:** the same with the tests turned round.
- **is_sorted:** if a[0]>a[1], the answer is [0]; otherwise it is F of the rest.
- **sort:** quicksort with pivot a[n//4].
- **median:** if n is odd, `F(drop(L_sort(a),1))`; otherwise `L_max(take(L_sort(a), n//2))`.
- **third_smallest:** `[L_sort(a)[2]]`.
- **three_smallest:** `L_min(a) ++ L_min(drop(L_sort(a),1)) ++ L_third_smallest(a)`.

**How often library parts were used** (the "Library Learning Doesn't" check): the library was really used.
- LIB: L_sort in 3 winning laws; L_min in 1 law (twice); L_max in 1; L_third_smallest in 1; X2 in 2; X4 in 2; X9 in 1.
- SHUF: L_sorted_distinct in 2 laws; L_sort in 1 (twice); L_min in 1.
- The shared parts taken from solved laws (Stitch-style) were mostly trivial: a[1], drop(a,1), a[0], a[n//4], one filter. X9 = drop(L_sort(a),1) was the only useful one.

## 4. Bad input built for each law's own pivot [POST-HOC, asked by INV4]
- For each pivot a[I(n)] in a law, and in the library laws it calls, I built the input that puts the smallest (or largest) remaining value at that position of every sub-list.
- This is a separate column. The pre-registered judge was not changed.

| law | worst growth on its own bad input |
|---|---|
| max, min (all arms) | 1.006 |
| is_sorted (LIB) | 1.008 |
| sort (all arms) | **1.985** |
| sorted_distinct, count_distinct, min through L_sorted_distinct (SHUF) | **1.98** |
| median, third_smallest, three_smallest (LIB) | **1.98** |

- The fixed list of bad inputs was gamed by the n//4 pivot.
- The fast laws built on sort are fast only on the fixed shapes.

## 5. Cheat audit
- **No leaks:** before each task was solved, no library part gave that task's answers on its probes. 0 leaks in all arms.
- **Library parts run their own accepted law,** never the reference answer. The C program compiles the whole chain of laws.
- **NOLIB never had any added part.** Its laws were kept only for the C check.
- **The C check is separate code.** Its small-input answers (length 4 or less) are written by hand from the specs, apart from the Python code.
- **Same probes, same cap and same judge for every arm.**
- **Order effect:** large.
  - In LIB's order, sort came before median, so median and third smallest came cheap.
  - SHUF tried median and third smallest before sort existed, and failed them.
  - SHUF got count_distinct only because sorted_distinct came just before it.

## 6. Changes and honesty notes
- **New inventor.** lad.py is a new program in the same style as inv3's gen.py; gen.py's own code is not used. Small generic changes:
  - a[i] can read any list, not only the input;
  - take and drop replace head;
  - [number] can be an output;
  - a part that appears twice in a law is computed once per call, as a compiler does.
- **Cap 120 s, not 600 s,** to fit the time budget. This was written in PASS_LINES before running.
- **Two pilot changes before the main runs** (both in PASS_LINES):
  1. The judge stops a run as soon as its step count shows growth above 1.7.
  2. take and drop cost 1 step, because a slice is a view.
- **Run 1 was stopped.** It did not enforce the cap inside the solver, and one task ran over 10 minutes.
  - I added hard deadline checks and reran everything. Nothing else changed.
  - The numbers above are from run 2. Run 1 logs are in res\run1_nocap.
- **How growth is measured:** by counting steps in Python at n = 128 and n = 2048, not by C timing as in inv3. C is used for the correctness check only.
- **The slow programs:** every task's slow program compares all pairs, so its growth is 2.0. A law is accepted if its worst growth is 1.7 or less.
- **range cannot be written in this grammar.** Items (a[i]) and numbers are separate types, so max − min cannot be built. This holds for all arms.

## 7. Verdict
- **Solving more tasks: yes, here.** Old laws let new tasks be solved fast that the plain search could not reach (median, third smallest, three smallest, and count_distinct in SHUF).
- **Getting cheaper: no.** The library slows the search on tasks that do not need it: sort took about 45x longer (83 s against 1.9 s). In LIB it also lost sorted_distinct.
- **Pre-registered result: FAIL.**

## 8. Next steps [PROPOSAL]
1. Add library parts without making the pool bigger. For example, try library parts first at small sizes, or keep them in their own small pool.
2. Make items and numbers one type, so range, max − min and sums can be written.
3. Put pivot-specific bad inputs in the main judge. Then sort would need a pivot no single input can beat, or a merge-based law.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\lad1\)
- PASS_LINES.md
- Code:
  - lad.py: the inventor and the 3 arms
  - cgen.py: the C check
  - ownkill.py: bad inputs built for each law's own pivot
  - summ.py: the tables
- Results in res\:
  - LIB, NOLIB and SHUF results: .json and .log for each
  - C checks: C_LIB.json, C_NOLIB.json, C_SHUF.json
  - ownkill.json
  - run1_nocap\ (the stopped first run)
- gen.py and disc.py are unchanged copies from inv3, kept for reference.
