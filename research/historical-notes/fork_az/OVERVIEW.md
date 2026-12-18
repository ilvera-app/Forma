# OVERVIEW (one page, 2026-12-10). What we have, what works, why growth was slow, the plan.

## 1. The machine in one picture
WISH (examples / spec / real source)
  -> SOLVER: searches programs in a small exact language WITH LOOPS (schemas found by itself from tiny sizes 2,4,8)
  -> JUDGE: exact check (all inputs at small sizes + random big ones). Nothing is stored unless the judge says yes.
  -> MEMORY: verified programs, laws, many solutions per behaviour.
  -> TEACHER: only adds domain pieces (a missing operation) when the solver is blocked.
Loop: solve -> check -> store -> next, harder problems.

## 2. What is proven to work (measured)
- Exact judge is the anchor: without it the judge is wrong a lot (error 0.74 vs 0.09).
- Loops found by itself: 11 of 12 families, sort with nested loop exact to n=32, gcd, fast power, integer square root.
- Learned once at size 2-8, works at size 64 and more: reach doubles per round.
- Meet-in-the-middle and a C engine: 17-63x faster, 90 -> 130 of 240 hard tasks.
- Knows when it does not know (0.93-0.95).
- Runs real code with its own interpreter: 92% of unseen functions.

## 3. What failed (measured)
- Learned teacher, learned chooser, learned macros, small frozen LLM translator, test-time tuning.
- Building real functions only from examples: 2.7% (helpers, regex, options are the wall).
- Memory that is only lookup grows slowly (+a few points per doubling).
- Stored knowledge about 1% wrong, goal 0.01%.

## 4. Why growth was slow (my analysis, plain)
- LOOKUP: each doubling of memory covers a constant extra slice. Real tasks have a long tail. That is log growth, always.
- SEARCH: cost grows exponentially with program size. More compute buys only a little more size. Also log growth.
- So more data or more compute alone can never give exponential growth. Only REUSE that MULTIPLIES can:
  a) LOOPS: a small body covers inputs of any size (found: reach doubles).
  b) SPLITTING: a big wish split into parts with their own exact checks: cost ADDS instead of MULTIPLIES.
  c) COMPOSING proven parts: N parts give N x N, N x N x N combinations, all already checked.
  d) READING code instead of guessing it: real code is given; turning it into our exact form is cheap, then the solver improves it.
- The hard open question: can the system FIND the split itself (not given by us)? That decides "immense logic".

## 5. Results of 2026-12-10 (day run)
| track | result |
|---|---|
| LIFT1 | READING real code into our exact form: 82% of usable functions (was 2.7% by building from examples). 27% get a verified shorter form, 0 broken. Found real inputs that split 231 of 346 sampled "twins". Learned rules grow fast but do not help real code much; 6% of them wrong under a wider check. |
| FAST1 | Same answers, search 500-2,300x faster. 100 s budget: size 2 -> 5. Found by itself: binary search, ctz, x*x, bit length, log2, clz. Mostly a fixed factor. |
| LOOP3 | Real code rebuilt 19.2% (was 2.7%), but mostly from a hand-written string library. Fast power, integer square root found. |
| BLUR1 | Cost grows LINEARLY with number of parts when the split is known (32 parts 0.4 s; 50-function project, 0 wrong, a change rebuilds ~1 function). Finding the split alone: FAIL. |
| AUTO1 | Self-teaching loop runs, 0 wrong. Teacher: 6 -> 23 base families. Library does NOT compound on new families (x1.5 only). |
| PLAY1 | Free play builds 105k checked behaviours; learning what blocks do works (6/6 properties) but the picker is no better than "nearest look-alike"; flat over rounds. WALL = PICKING the right parts: when given, 36-40 of 40 solve in ~160 steps. |
| SPLIT1 | Exact factor test finds WHERE to cut (kernel), not WHICH part (~15 fit the same cut); bijective parts invisible. Splits still die at 8 parts. 0 wrong. |
| CLEAN4 | Honest bound 0.38% (2,900 audits, 8 wrong: 1 real emoji-width bug, 7 likely timing flukes). 64 twin classes split; 110 locale/hidden-state pieces quarantined. Sampling can never reach 0.01% on this store: needs a full census (CLEAN5 running). |
| CLEAN5 | Census of all 10,495 trusted pieces vs the original packages: 1 wrong (extractor bug, quarantined). Trusted part 10,436. Bound 0.0096% (normal) / 0.019% (pessimistic): owner 0.01% line narrowly FAIL (was 38x off, now 2x). CLEAN4 slow cases were not wrong. Next: ~300 more held-out faults, or catch split('')/arithmetic faults. |
| CLEAN6 | Extractor bug fixed at the source. Re-check with ~3,000 new inputs per piece: 0 new wrong; trusted part 10,431. But the real catch rate on 284 fresh test faults is 0.85 (CLEAN5's 0.95 was luck on a small set). Strict bound 0.019%: owner 0.01% line FAIL. |
| LIFT2 | Reading real code: 89.2% of ALL 10,109 functions exact (95.5% of usable). Own regex engine: 0 wrong in 3.6M checks. Project change test 35% (FAIL) but found 111 real changes running all inputs missed. Rebuilding real functions from traces: 12% (FAIL); small ones 80%, big ones fail on one missing part (own regex, objects). |
| COMBO1 | All combined on 86 held-out tasks: 48-51 (PLAY1 49). Only the fast leftover search pays (+2 to +8). Dreaming about unsolved tasks = no better than random play. A plain RANDOM library grows 48 -> 55 over 6 rounds: lookup growth (log), not compounding. |
| PROJ1 | WHOLE real packages (6, 212 functions): read 210/212 exact, re-emitted JS 100% exact, found 6 real bugs across packages (e.g. dotCase("日本") = "", pluralize("constructor") returns a function), project-wide edit as a wish: 0 unintended changes, edit+verify 4-10 s per package; wish fully reached in 2 of 6 (FAIL). The safety check caught a bad first version of an edit at once. No LLM timing measured. |
| PROJ2 | WHOLE store (313 packages, 5,485 functions): 88.2% read exact in 43 min. 1,053 behaviour issues, all reproduced; precision 25% overall (behaviour checks ~2 in 3 real bugs; D5/D6 0 of 28 = noise). 594 multi-parameter functions fully checked (was 0). 5 automatic wishes: 0 unintended changes, median edit+verify 1.2 s, goal reached 42% (FAIL). A wish can stay "within spec" yet make things worse: needs a "no other check gets worse" rule. |
| PROJ3 | Bug-report precision 45% with rules fixed in advance (FAIL); 65% after changing 4 rules (new sample). No-regression guard: 0 rises in accepted edits. Wishes: rule alone 38%, rule + machine search 76% of runs reach the goal (round 2, after fixes), 0 unintended changes, median 3 s per run. Fix once, apply everywhere: 85 functions fixed without new search, but only 2 truly extra. Weak: Unicode letters (3/21), NFKC (0/16). |
| PROJ4 | Fair test, rules frozen, 150 NEW packages: precision 58% (FAIL, line 60%). Wishes reach goal 82% with search vs 57% rule only, 0 unintended changes (but easier mix; hard kinds 65%). Old fixes transfer to new code 19% (emoji 65%). Over half the 'new' functions behave like known ones. |
| SELF1 | Full self-learning loop built (solve, check, hindsight, own blocks, neural guide, own tasks), 0 wrong in 163k programs. Does NOT compound: flat over 12 rounds. With real-like training tasks: +8 in 2 rounds, then flat. The neural guide is the only part that helps (5-6x less search, once). Own blocks never help. Cause: it learns its own imagination, which does not carry over to real tasks. |
| SORT2 | Sorting as lab task for the general architecture, 0 sort knowledge. From a buggy slow bubble sort it fixes the bug and discovers a fast quicksort-shaped sort by itself (5/5 seeds), linear on small values; 0 wrong in C checks. Key part: split the intent, with child contracts worked out by checks. Intuition trained across 56 self-made tasks: first guess right on 4/5 new tasks, 15-25x fewer tries. Not yet: binary search, selection, hashing, transfer to new combinations. |
| SORT3 | Quickselect (linear) and binary search (log) reached by the loop, 0 wrong. Honest: the two split moves that allow this were hand-written and close to those shapes. Counting tricks came only from a hand move. Guide over several rounds: one jump, then flat. Solved tasks reused as concepts: it reaches harder tasks each round (3/3 vs 1/3 without growth), but tries per task do not fall yet. |
| SORT4 | Clever moves rebuilt from small parts and reused across tasks, 0 wrong. Honest cheat audit: the parts were skeletons of the answers and the space tiny (504), so close to brute force. No compounding of effort. Parked for the weekend architecture talk. |
| CLEAN3 | Store ~0.36% wrong (was ~1%). Trusted part 78% of store, 0 wrong in 699; honest bound 0.19%. New checks catch 98.7% of planted bugs. |

The one lesson of the day: SPEED and CHECKING are solved well enough. The bottleneck everywhere is the same: CHOOSING THE SPLIT / THE RIGHT PARTS. Solve that and cost goes from "multiplies" to "adds". SPLIT1 (running) attacks exactly this with an exact test instead of a guess.

## 6. What "a project faster than an LLM, fewer bugs" would need (proposal, not built)
1. Read the project (LIFT) -> every function in exact form with its contract.
2. A change = a new wish; the wish tree splits it; parts are solved in parallel; each part checked.
3. Every edit re-checks only what depends on it (zoomview: looks grow with depth, not with project size; tested 100% before).
4. Speed comes from: splitting (additive cost), reuse of proven parts, parallel checks. Consistency comes from: one exact judge for everything.

## 7. Day verdict 2026-12-10 (honest, plain)
- BIG WINS: reading real code (89% of all functions exact), speed (500-2,300x, same answers), new algorithms found by itself (binary search, ctz, x*x, fast power), store errors down (~1% -> ~0.36%; trusted part ~0.1-0.4%), hidden bugs found that testing misses (231 false twins, 111 project changes).
- NOT REACHED: exponential growth. Every self-learning loop today (AUTO1, PLAY1, SPLIT1, COMBO1) grows like LOOKUP: slowly (log), and cost per solve rises.
- WHY (measured 4 ways): the wall is choosing the right parts. Given the parts, problems are solved in ~160 steps and cost adds up (linear). Without them, nothing found them reliably: not a learned guide, not an exact factor test, not dreaming.
- WHERE THE PARTS CAN COME FROM: structure that comes with the problem. Real code has it (the code itself, traces, contracts, names). That is why READING real code works so well and guessing does not.
- PROPOSAL for next: make the system work on real projects by reading them (LIFT) and treat every edit as a small wish with its contract + traces (BLUR1 showed linear cost then). Speed: FAST1 engine. Correctness: CLEAN census + adversarial checks. This is the most realistic path to "a project faster than an LLM, with fewer bugs".
| JEPA1 | JEPA views on programs (LeCun PRH paper) | does not close transfer gap; raw probe fingerprint best; found sort3 held-out leak | guided/jepa1c/REPORT.md |
| EXE1 | exec-guided guide + stepping-stone archive | guide PASS (rank 3.9); archive reach yes, compounding FAIL; weak gate spreads errors | guided/exe1/REPORT.md |
| EXE2 | learned archive order + grown moves, fixed depth | compounding FAIL; learned order stops decay 3/3; grown moves no gain | guided/exe2/REPORT.md |
| INV1 | move discovery from primitives (Ruler style) | quicksort invented from generic parts; quickselect found but cost judge blind; binary search not found | guided/inv1/REPORT.md |
| EXE3 | learned step order + refine + replace-grown | compounding FAIL on mean; solved tasks' median 2-3x cheaper; unsolved tail flat; 1 wrong | guided/exe3/REPORT.md |
| INV2 | growth judge, binary search, brute-force baseline | quicksort, binary search invented from parts; median needs post-hoc beam; brute force hopeless; F shapes still hand-chosen | guided/inv2/REPORT.md |
| EXE4 | backward search, number features, tail checks | compounding FAIL; tail = sum/len tasks flat; POST-HOC dedup+tail halves unsolved (search, not learning); 0 wrong/2220 | guided/exe4/REPORT.md |
| INV3 | hints removed | quicksort + binary search still found with one schedule/generic F/numbers; median not in budget; worst-case pivots quadratic | guided/inv3/REPORT.md |
| INV4 | sub-goals inside inventor, random pivots | median found via sub-goals; random pivots chosen under own-rule killers; ksmall FAIL | guided/inv4/REPORT.md |
| LAD1 | does invention compound (library ladder) | more tasks solved via real reuse (7 vs 4); but library bloats pool, no task cheaper; order matters | guided/lad1/REPORT.md |
| INV5 | general sub-goals + bad-input finder | ksmall FAIL (if-test choice); random pivots survive finder; finder catches parameter pivots | guided/inv5/REPORT.md |
| LAD2 | relevance-picked library | 14/18 vs 4/18 via real reuse, no slowdown in main order; order-sensitive; pass line unmeetable | guided/lad2/REPORT.md |
| LAD3 | library + side pool + cost hold-back + revisit | PASS: 13-14/18 in 5/5 task orders, no slowdown, 0 wrong; filter still hand-made | guided/lad3/REPORT.md |
| INV6 | if-test by fill-ability, caches, 4 unseen tasks | ksmall FAIL, median regressed; unseen 2/4 (merge only via general sort) | guided/inv6/REPORT.md |
| REAL1 | real npm code facts | 76% runnable in package; same-output != same behaviour (1/20); jobs repeat, exact behaviours don't; idioms Zipf but open-ended | guided/real1/REPORT.md |
