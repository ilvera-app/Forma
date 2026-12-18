time: 2026-12-11T13:00:43.533Z
source: agent-ac6942ebcf43457ee.jsonl
(helper output, saved verbatim; not owner text)

# INV4 report: sub-goals for median, random pivots against bad inputs, ksmall [PROPOSAL test]

The system would not let me write REPORT.md, so the full report is here.
- **Folder:** `C:\Users\ilver\Desktop\AI\fork_az\guided\inv4\`. I copied the code from inv3 and did not change inv3.
- **Pass lines:** `PASS_LINES.md` was written before any run.
- **Limits:** CPU only, BelowNormal priority, at most 3 of my processes at once. None are still running.
- **Disk:** C has 93 GB free.
- **MASTER.md:** milestone lines are in fork_az/MASTER.md.
- **[POST-HOC]** marks every choice I made after seeing a result.

## 1. Plain answer
| goal | result |
|---|---|
| 1. Median via sub-goals | **PASS.** Quickselect found in round 3 after 22.5 s. Growth 0.998, **0 wrong** of 69,970. Sort and search are still found by the same code. |
| 2. Pivots that survive bad inputs | **FAIL as written. PASS after a [POST-HOC] fix.** See below. |
| 3. ksmall | **FAIL.** No faster law found. |

**Goal 2 in plain words:**
- With the 4 fixed "killer" inputs, both sort and median chose the pivot a[n//4] (a quarter of the way in).
- None of the 4 killers targets that rule, so it passed the line. But an input built against its own rule makes it **quadratic** (growth 1.996).
- So it passed the line by dodging the test, and I count that as FAIL.
- [POST-HOC] I added an "own-rule killer" to the judge: a bad input built for the law's own pivot rule.
- With that, both choose a **random pivot**:
  - sort: a[rand(0,n)], growth 1.165
  - median: a[rand(1,n)], growth 1.148
  - both with 0 wrong

**Terms used below:**
- Growth: how fast the step count rises with input size n. About 1.0 means linear, about 1.15 means n log n, about 2.0 means quadratic.
- Expected steps: steps averaged over several random seeds.

## 2. What is new
**Sub-goals (sub.py).**
- The if-chain solver (the same 2-deep decision list as before) may now leave **one** branch open when no pool term fills it.
- That open branch becomes its own small target: the probes where the branch is taken, and the outputs wanted there.
- It is filled with F(L, ?):
  - L is any list in the pool.
  - "?" is a number sub-goal. On each probe, the oracle (the old slow program) gives the set of numbers q that make F(L, q) right.
- The number sub-goal is filled by a pool number, or by undoing one number part once:
  - q = x+y, x−y or y−x, where x is one of the 4·W smallest numbers;
  - or q = y//2.
- Limits are tied only to the round width W and are the same for every task: at most W open branches per round, at most 4·W partial laws, 20 s per open branch. All were set before any run.

**rand(i, j):** a random number in [i, j), drawn once per call.
- In the pool each rand term has a fixed draw per probe, so merging equal values and the solver work unchanged.
- The bounded check draws fresh numbers for each input.
- The C judge runs 3 seeds and averages the steps (expected steps).
- C side: a `rnd()` function; compile_law draws each rand once at the start of the call.

**Killer judge:** worst growth over 8 shapes: 4 normal + 4 middle-pivot killers.
- [POST-HOC, flag KILL2] For every item a[I] in a law where I depends only on n, build the killer input for that rule.
- The killer list keeps growing during a run, so later laws are judged against every killer made so far.

**Median of 3: not added.** The grammar cannot build it. Items are only a[I], and there is no "if" on numbers or items.

## 3. Goal 1: sub-goals only (SUB=1, no rand, 4 normal shapes)
| task | found? | round (size cap, width) | time to pick | worst growth | wrong | inv3 (no sub-goals) |
|---|---|---|---|---|---|---|
| median | **yes** | 3 (8, 8) | 22.5 s | 0.998 | 0 / 69,970 | not found in 900 s |
| sort | yes | 2 (7, 4) | 4.5 s | 1.144 | 0 / 69,970 | 6.5 s |
| search | yes | 3 (8, 8) | 119.8 s | 0.105 | 0 / 21,865 | 60 s |

- **Median law:** `p0<len({x<a[n//2]}) ? F({x<a[n//2]}, p0) : (p0<len({x<=a[n//2]}) ? [a[n//2]] : F({x>a[n//2]}, p0-len({x<=a[n//2]})))`
- The last branch has size 14, too big for the pool. It was the open branch.
- The sub-goal found `p0 - len({x<=a[n//2]})` by undoing one minus: x = p0, and y = len(...) taken from the pool.
- **Cost in that variant:** 8 open branches, 5 filled, 8,552 oracle answer-sets, 1.3 s.
- This run used a 240 s cap, not 900 s. It found the law at 22.5 s, so the cap did not matter. The code is deterministic.
- **Search got slower:** 120 s instead of inv3's 60 s, because the sub-goal step runs on every variant.

## 4. Goal 2: SUB=1, RAND=1, killer judge
| run | task | pick | worst growth | wrong |
|---|---|---|---|---|
| 4 fixed killers (as in PASS_LINES) | sort | a[n//4], round 2, 7 s | 1.15 on 8 shapes; **1.996** on its own-rule killer [POST-HOC, killer4.py] | 0 |
| 4 fixed killers | median | a[n//4], round 4, 464 s | 1.001 on 8 shapes; **1.998** on its own-rule killer | 0 |
| + own-rule killers [POST-HOC] | sort | **a[rand(0,n)]**, round 3, 27 s | **1.165** (3 seeds); 1.156 (10 seeds) | 0 / 69,970 |
| + own-rule killers [POST-HOC] | median | **a[rand(1,n)]**, round 4, 569 s | **1.148** (3 seeds); 1.076 (10 seeds) | 0 / 69,970 |
| + own-rule killers [POST-HOC] | search | binary search, round 3, 186 s | 0.105 | 0 / 21,865 |

- Middle pivots (a[n//2]) become quadratic (about 2.0) on the killers, so the judge now rejects them.
- **The fixed killer list is gameable:** the search just finds a pivot rule the list does not cover.
- The own-rule killer closes that gap for every rule that depends only on n. Then only random pivots survive.
- **Median 1.148 is only just under the 1.15 line,** and 3 seeds are noisy. A [POST-HOC] re-check with 10 seeds (seeds10.py) gives 1.076, which shows it really is linear. Sort with 10 seeds: 1.156.
- **A wrong law got past the bounded check.** One law (pivot a[0], with the branch `F(head(a), p0//32)`) passed the bounded check but gave WRONG in C. The C judge rejected it. So the bounded check alone is not enough.

## 5. Goal 3: ksmall (full system) — FAIL
- Rounds 0 to 3 found only laws that split the range of the final copy loop, for example `F(a,p0,mid) ++ F(a,mid,p1)` and `F(a,p0,rand(p0+1,p1)) ++ ...`.
- The slow part is the selection sort before that loop, and these laws leave it untouched, so they cannot be faster. Each C judging timed out.
- 0 open branches were filled. A fast ksmall needs a branch with **two** recursive calls joined by cat. My sub-goal filler only puts in one F-call.
- I stopped the run during round-3 judging (search deadline 14:01). Rounds 0 to 3 were complete.
- **Timeout bug:** in the first ksmall run, one C judge program ignored its 120 s timeout and held the run for 14 min. I don't know why.
  - [POST-HOC] I added a watchdog (scratchpad wd.ps1) that stops judge programs after 150 s, then reran ksmall.
  - The first run is kept as res/g4_ksmall_run1_hungjudge.*.

## 6. Audit: hand bias
1. **The sub-goal mechanism:**
   - "One open branch" and "if-chain 2 deep" are my choices. Median needs exactly one open branch.
   - The open branch is filled only with an F-call that has a computed number. That is exactly the shape median needs. List fillers (filter, cat) are not tried.
   - The number inverses (+, −, //2) are generic, one per number part, one step only.
   - The constants (4·W, W open branches, 20 s) are the same for every task and were set before the runs.
2. **Is rand a hint? Partly yes.**
   - It is one generic part, with nothing about pivots built in.
   - But I added it because I knew random pivots beat killers, and the grammar has no other way out (no median of medians, no if on items).
   - The expected-steps judge (several seeds, averaged) is also a choice I made for rand.
3. **Killer shapes:**
   - The 4 fixed killers target middle pivots, which I knew about from inv3.
   - The own-rule killer [POST-HOC] is generic for any rule that depends only on n.
   - It does not cover rules that depend on the data or on the parameters (for example a[p0//2]).
4. **Post-hoc marks:**
   - the own-rule killer judge (KILL2)
   - killer4.py
   - the 10-seed re-check
   - the 150 s watchdog
   - stopping ksmall during round-3 judging
5. **Still true from inv3:** the list of parts, the shrink rule, lifting numbers to parameters, the probes, the schedule constants.

## 7. Next steps [PROPOSAL]
1. Use a generic bad-input finder that runs the law itself and climbs toward more steps, instead of hand-built killers.
2. Let open branches be filled by lists (cat, filter) and allow 2 open branches. ksmall needs this.
3. Use 10 seeds in the main judge for random programs.

## Files (in `C:\Users\ilver\Desktop\AI\fork_az\guided\inv4\`)
- PASS_LINES.md
- New code:
  - sub.py: the sub-goal solver
  - gen4.py: inv3's gen.py plus the flags SUB, RAND, KILL, KILL2
  - killer4.py: own-rule killer check
  - seeds10.py: 10-seed re-check
- Patched for rand (marked INV4): disc.py, cprint.py, compile_law.py, final.py
- Results in `res\`: g4_<task>_solver_<flags>.json and .log for every run, g4_sort_solver_sub1_rand1_kill1_ownkiller.json, seeds10.json, g4_ksmall_run1_hungjudge.*
