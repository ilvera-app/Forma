time: 2026-12-11T13:48:57.115Z
source: agent-aceb3da62b7a289da.jsonl
(helper output, saved verbatim; not owner text)

# INV5 report: general sub-goals and a general bad-input finder [PROPOSAL test]

The system would not let me write REPORT.md, so the full report is here.
- **Folder:** `C:\Users\ilver\Desktop\AI\fork_az\guided\inv5\`. I copied the code from inv4 and did not change inv4.
- **Pass lines:** `PASS_LINES.md` was written at 14:06, before any run.
- **Limits:** CPU only, BelowNormal priority, at most 2 runs plus 1 watchdog at once. Nothing is still running; the watchdog is stopped.
- **Disk:** C has 92 GB free.
- **MASTER.md:** 4 milestone lines.
- **[POST-HOC]** marks every change I made after seeing a result.

## 1. Plain answer
| goal | result |
|---|---|
| 1. ksmall found by the general sub-goals | **FAIL.** Not found in 900 s. |
| 1. Sort, median and search still found by the same code | **PASS.** All 3 found, 0 wrong. Search only just made it: 879 s of the 900 s cap. |
| 2. Finder rediscovers the killers | **FAIL as written.** Yes for a[0] (2.005) and a[n//4] (1.967). For a[n//2] only 1.392, and the line was 1.7. |
| 2. Random pivots survive the finder | **PASS.** Sort 1.158, median 0.94. |
| 2. Finder inside the main judge | **It caught a case no hand-built killer covers.** The median pivot a[p0//2] passed the normal shapes (1.113). The finder pushed it to 2.005, so it was rejected. |
| 3. New tasks | **Not run.** No time left. |

Growth means how fast the step count rises with input size: about 1.0 is linear, about 1.15 is n log n, about 2.0 is quadratic.

## 2. Main runs
Same code and same schedule for every task: round r has size cap 5+r and width 2^r, 900 s cap. Flags SUB=1 RAND=1 FIND=1.

| task | law found | round | time | worst growth (finder included) | finder growth | wrong |
|---|---|---|---|---|---|---|
| sort | quicksort, pivot a[rand(0,n)] | 3 | 69 s | 1.158 | 1.158 | 0 / 69,970 |
| median | quickselect, pivot a[rand(1,n)] | 4 | 627 s | 1.022 | 0.94 | 0 / 69,970 |
| search | binary search `a[0]<a[(p0+p1)//2] ? F(a,p0,mid) : F(a,mid,p1)` | 3 | 879 s | 0.105 | 0.104 | 0 / 21,865 |
| ksmall | none | reached round 2 | 900 s (cap) | – | – | – |

Growth of the slow programs: sort 1.94, median 1.97, search 0.97, ksmall 1.91.

- **Search got much slower:** 879 s, against 186 s in inv4. The new sub-goal step can spend up to 20 s on each open branch, so each variant takes longer.
- **A wrong law got past the bounded check again.** It was a median law with pivot a[0] and the branch `F(head(a), p0//32)`. The C judge rejected it.
- **Sort and median ran on older code.** They started at 14:07 and 14:11, before my 3 [POST-HOC] fixes to the cat code (section 5). Their winning laws do not use a cat sub-goal, so I expect the same result on the final code, but I did not rerun them. Search and ksmall ran on the final code.

## 3. ksmall: why it failed
**A correct fast law exists in the grammar.** I wrote it by hand and checked it in t5.py. It matches on all 109 probes and is 0 wrong on all 10,784 bounded-check inputs:
`len(le)<k ? F(le,len(le)) ++ F(hi,k-len(le)) : (len(lo)<k ? F(lo,len(lo)) ++ take(eq,k-len(lo)) : F(lo,k))`
- lo, le, eq and hi are the items <, <=, == and > the pivot.
- It needs the new part take(L, m), the first m items of L (hand bias, see section 6). With repeated values there is no other way to build "the first m copies of the pivot".

**The new branch filler works.** In t7.py I gave it the hard branch's probes by hand (the probes where len(le) < k). It found this by itself:
`F({x<=a[0]}, len({x<=a[0]})) ++ F({x>a[0]}, p0-len({x<=a[0]}))`

**The if-chain step is what fails:**
- It never picked the 2 tests (len(le)<k and len(lo)<k) that open those branches.
- At each level it keeps only W options, and it puts branches that are already filled first.
- In round 2, the variant where k is a parameter made only 5 partial laws. Their 5 open branches were all the wrong ones, and none got filled.

**Time also ran out:**
- A random pivot needs round 4 (size 9).
- The run ended in round 2 at the cap. The useless laws that split the copy loop's range cost about 1 minute each in the C judge.

## 4. Goal 2: the bad-input finder (killfind.py)
How it works:
- It starts at n=256 from the 4 normal shapes plus random inputs.
- 40 generations, 24 mutants each, keeping the 8 inputs with the most steps.
- Mutations: swap two items, copy a value, reverse a piece, nudge a value, put in a new random value.
- The best inputs are then stretched to n=512 and n=1024 and climbed 20 more generations at each size.
- Random programs: 3 seeds during the climb, 10 seeds for every reported number.

Test on hand-written sort laws (used only to test the finder):

| pivot | finder growth | result |
|---|---|---|
| a[0] | 2.005 | killer rediscovered |
| a[n//4] | 1.967 | killer rediscovered |
| a[n//2] | 1.392 | only partly (line 1.7) → **FAIL** |
| a[rand(0,n)] | 1.158 | survives (line ≤ 1.3) → **PASS** |

In the main runs:
- **Median pivot a[p0//2]:** the finder gave 2.005 and the law was rejected. The own-rule killer cannot build an input for it, because the pivot depends on a parameter.
- **Median pivot a[p0//2//2]:** the finder gave only 1.247. That still counted as "improving", but random won with 1.022. I don't know whether 1.247 is the real growth or the finder missed.
- **a[n//2]:** in the main judge it is still rejected by the own-rule killer, not by the finder.

## 5. Changes made after seeing results [POST-HOC]
1. **Bug fix:** the first piece of a cat may be empty on some probes. Before, it was refused everywhere, so no cat was ever tried for ksmall.
2. **Bug fix:** the first piece must be non-empty on at least one probe. Before, `F([], 0)` always won.
3. **First pieces:** keep up to W of them, ranked by the longest total prefix, and try slot pieces before pool pieces. Before, only the single smallest was kept, and it was junk.
4. **Watchdog:** limit cut from 150 s to 40 s.
   - The C judge programs ignore Python's timeout, the same bug as in inv4.
   - I also added a judge timeout setting (JTO=20) for search and ksmall. It had no effect because of that bug.
5. **ksmall restarted 3 times.** The earlier logs are kept: res/g5_ksmall_run1_prebug.log, g5_ksmall_run2_slowjudge.log, g5_ksmall_run3_emptypiece.log. One restart briefly used a 1500 s cap; I stopped it within a minute and reran with 900 s.

## 6. Audit: hand bias
1. **take(L, I) is a new part.** I added it because my own analysis said ksmall needs it. It was declared in PASS_LINES before any run and is used for every task, but it is still hand bias.
2. **Open-branch shapes are my choices, the same for every task:**
   - if-chain 2 deep, at most 2 open branches
   - fillers: a pool term; F(L, ?) or take(L, ?) with a number sub-goal; or a cat of 2 pieces where one piece is solved again as its own sub-target
   - sub-goal depth limit 2
3. **The "longest prefix" rule** for the first piece of a cat is my choice. Fixes 1 to 3 changed it after ksmall failed.
4. **Filter of an open sub-target is not built.** Filters come only from the pool.
5. **Finder settings** (sizes, generations, kinds of mutation) are mine. They were fixed before the runs and are the same for every law.
6. **Post-hoc items:** everything in section 5.
7. **C correctness check:** 0 wrong for every picked law.

## 7. Next steps [PROPOSAL]
1. If-chain: pick tests by how well each side can be filled by a sub-goal, not "already filled first". This is what blocks ksmall.
2. Make the sub-goal step cheaper, for example by caching the prefix scan, so search is not 5 times slower.
3. Finder: more generations or restarts, to reach the a[n//2] killer.
4. Then run goal 3 (the new tasks).

## Files (in `C:\Users\ilver\Desktop\AI\fork_az\guided\inv5\`)
- PASS_LINES.md
- New code:
  - sub5.py: the general sub-goal solver
  - gen5.py: gen4 plus sub5 plus the finder in the judge
  - killfind.py: the bad-input finder
  - wd5.ps1: the watchdog
- disc.py and compile_law.py: take added, marked INV5
- Hand checks: t5.py (the ksmall law is correct), t6.py and t7.py (the branch filler on the hard branch)
- Results in `res\`:
  - g5_{sort,median,search,ksmall}_solver_sub1_rand1_find1.json and the g5_*.log files
  - killfind_diag.json and .log
  - wd5.log
  - the 3 earlier ksmall logs
