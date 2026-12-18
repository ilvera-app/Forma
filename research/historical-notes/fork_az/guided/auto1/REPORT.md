# AUTO1 report (2026-12-10). Plain words.
One line: the loop runs 12 rounds, 2 seeds, 9 arms, 0 wrong programs accepted (after a bug fix, see 7). The teacher lets the solver grow from 6 to 23 base families. But the big counts (111 families) are mostly compositions, so reuse and growth are high BY CONSTRUCTION. On families that are NOT compositions, the library does not compound: transfer saves time (x1.5 to x1.7) but time per family goes UP with library size and programs are worse.

## 1. What was built (fork_az/guided/auto1/)
- TEACHER: gives domain knowledge only (16 lessons: arithmetic, shift by counter, order compare, min/max, top bit, divide and conquer, list ops, ring butterfly, compare-exchange, "open class" lessons). Never a program. Picks lessons from the judge's report: blocked families + headroom (families above best known cost). Counterfactual probes are charged to the node budget.
- SOLVER: schema search (loop2 engines), library of verified programs used as atoms (chains and pairwise combos), improver (re-solve after a lesson, keep only a verified cheaper program).
- JUDGE: exact (exhaustive tables 2,4,8,16 bits; adversarial 32/64; wide judge both shift rules on base int loops), counterexamples (CEGIS), quality filter (new, non-constant, not identity), judge focus (skip known-blocked), independent final audit with new seeds, width ladder (each round checks bigger width up to 4096 bits / lists 512).
- 23 base families (7 int, 7 two-input, 9 list) + families composed by the task source (exact reference = composition). 12 rounds. Same cumulative work budget for all arms (60 per round).
- Code: kit.py solve.py loop.py nocomp.py hard.py calib.py analyze.py analyze_nc.py; results.md, results_nc.md, runs/*.pkl, runs_fix/.

## 2. Pass lines (written first, PASS_LINES.md)
| line | result | verdict |
|---|---|---|
| P1 12 rounds, 0 wrong accepted | 20 runs, all audits 0 wrong (runs/, runs_fix/, nocomp libraries) | PASS (after fix, section 7) |
| P2a library reuse >= 30% of later solves | main 91% (rounds 7-12). Controlled test: on compositions 100%, on non-compositions 65-68% (transfer) / 15-17% (compose) | PASS but by construction for compositions |
| P2b cost per new family falls with library size | library search work per composite RISES: +0.0009 per item [0.00086, 0.00101] (that is x15 over 100 items). Fresh families: time per family rises (7 s first third to 19 s last third, seed 1) | FAIL |
| P3 lessons per round fall, solved per round not | lessons r1-6: 8, r7-12: 6; solved r1-6: 37, r7-12: 74 | PASS but weak: menu has only 16 lessons, so lessons must stop |
| P4 teacher beats no-teacher and random by >= 2, interval > 0 | main 111 vs noteacher 108 (+3, both seeds identical so interval [3,3] is degenerate); vs random 58 (+38,+68); vs no-teacher with all classes posed 68 (+43) | PASS vs random and vs all-open; vs noteacher NOT meaningful (see 4) |
| P5 found cost <= textbook static cost on >= 70% | 22 of 23 (runs_fix, flat search fixed to shortest first); only prefixmin 3 vs 2 | PASS |

## 3. Arms (cumulative families solved at round 12, seeds 1 and 2; base = of 23 base families)
| arm | total s1/s2 | base solved | compositions solved | lessons used | note |
|---|---|---|---|---|---|
| human_all (all lessons given at round 1, reference) | 133/132 | 23 | 110 | 0 | ceiling |
| main (teacher from judge report) | 111/111 | 23 | 88 | 14 | |
| selfinst (random instances, no exhaustive generator) | 111/111 | 23 | 88 | 14 | same: CEGIS repairs it |
| nocegis | 111/111 | 23 | 95 | 16 | same count; no wrong program accepted either |
| nofocus | 113/109 | 23 | 90/86 | 14 | no gain from focus at this budget |
| noteacher (fixed op sets, int class only) | 108/108 | 6 | 102 | 0 | wins on count by composing ints |
| noteacher_open (all classes posed, fixed ops) | 68/68 | 6 | 62 | 0 | |
| random teacher | 73/43 | 23 | 50/20 | 16 | random lessons waste rounds |
| nolib (no library) | 33/26 | 23 | 10/3 | 14 | scratch search per composite costs 13 work |
Why seeds 1 and 2 look the same: the seed only changes which compositions are drawn. Not independent evidence.
Honest reading: "families solved" is dominated by compositions, so no-teacher (108) nearly equals main (111). What the teacher really buys is BASE capability: 6 to 23 base families (and 3 bigger ones below). Teacher cost: probes took 178 of 454 work in main seed 1.

## 4. Library reuse is by construction: the separating control (nocomp.py, real wall and CPU seconds, 60 families per stream, seed library = 7 base int families, op set fixed)
Tiers: compose (library pairs), transfer (step trees of library programs + one-edit changes, all loop headers), scratch (full enumeration to 3 ops).
| stream | solved by compose | by transfer | by scratch | wall s per family: scratch only | with library tiers | total speedup | time vs library size |
|---|---|---|---|---|---|---|---|
| NOT compositions (hand-written unary + random programs), seed 1 | 15% | 68% (53 exact + 15 mutant) | 97% | 20.9 | 12.5 | x1.7 | up: +0.33 s per item [0.04, 0.67] |
| same, seed 2 | 17% | 65% | 97% | 24.9 | 16.7 | x1.5 | up: +0.18 [-0.09, 0.45] |
| compositions, seed 1 | 100% | 22% | 20% | 23.6 | 0.27 | x88 | +0.004 s per item [0.002, 0.006] |
| compositions, seed 2 (35 of 60 done) | 100% | 11% | 9% | 26.0 | 0.27 | x95 | +0.003 [-0.0002, 0.006] |
Reading: x90 faster on compositions is real but is what composition means. On new families that are not compositions: x1.5-1.7, transfer hit rate falls (73% first half, 63% second half), transfer programs are worse or equal than scratch ones (cost: 0 cheaper, 20-8 equal, 21-31 worse). Wall time per family goes up with library size in 3 of 4 streams (intervals above 0 in fresh seed 1 and comp seed 1; fresh seed 2 and comp seed 2 include 0); library search is pairwise. Scratch time per family also drifts up (21 to 30 s) because later random families are harder. No exponential, no compounding on non-composed families. "Ultra fast" holds only for compositions.

## 5. Growth fits (cumulative families vs round, main, AICc, lower is better)
seed 1: exponential 33.0 (rate 0.08 per round) < linear 44.3 < saturating 52.3. seed 2: 37.6 / 45.7 / 53.3. The exponential wins because the task source raises the number of compositions per round by x1.5 when success is high (adaptive rule in the curriculum) and the pool of compositions grows with the library. It is the proposal rate, not learning. Under a fixed rate I did not get to run it (NCOMP variation coded, not run).

## 6. Failures diagnosed, with variations
1. ntt not solved in first run: probe cap cut the search before the pair (butterfly + bit-reversal) was tried and the memo marked it done. Variation: remember probe results and do not mark done when cut. Result: ntt solved in all runs.
2. prefixmin: no lesson helps in the first menu (shift fills 0, but min needs a different fill). Variation: lesson L_SHIFTE (edge fill) coded (env VAR2) but NOT run. Divide-and-conquer lesson solved it at cost 3 vs textbook 2 (not cost 2).
3. Flat families cost tb+1: the C search is fixed length. Variation: iterative deepening. Result: 22 of 23 at or below textbook; absdu 3 and ispow2 3 are below my textbook entries (5), so my table was loose there.
4. Teacher only 1 lesson per round: raised to 2. Pairs needed for lists.
5. Remaining blocked at end (main): 5 composites that need a list lesson not yet taught (budget of 12 rounds), plus unfinished lessons: lists need ~8 lessons, 2 per round.
6. Harder families (hard.py): gcd (two registers): with the UMOD lesson 22 of 22 spec-fitting programs are general (e.g. a<-x umod a ... 361 s); without it 0 of 0 (406 s, 1.55e6 candidates): the lesson is needed. Sort by nested loops (comparator network): with the direction-aware compare-exchange lesson 4 programs exact at n=8,16 (5 s); without it 0 of 16 spec... none (39 s). Fast exponentiation, binary search, merge sort by divide and conquer, sieve, matrix power: NOT done (loop3 had no results to coordinate with).
7. BUG (mine): item tables were cached by Python id(); ids are reused after objects are freed, so later runs in one process used stale tables (false accepts/rejects and false audit flags). Found when late audits flagged 8 of 15 runs. Fixed with a unique item serial. All earlier runs and nocomp results were thrown away (runs_old_contaminated/, nc_old/) and redone. All numbers above are post-fix. The first run of each process had been clean (0 wrong).

## 7. Calibration of the judge (calib.py)
2126 candidates that fit widths 2,4,8; 99.6% are general at 16/32/64 (the candidate list is already pre-sorted by cost). Logistic on cheap features, leave-one-family-out: Brier 0.0027 vs 0.0042 base rate, AUC 0.998, but only 9 failures, so weak evidence. Verified-at-small-width is almost always right here, so the judge's extra checks mostly confirm.

## 8. Aid index (1 human, 0.5 teacher, 0 system; coarse and partly by definition)
main round 1 mean 0.83 to round 12 0.67. Per part, round 12: schema grammar 1.0 (never found), op sets 0.77 (teacher gave 14-16 lessons instead of human), instances 1.0, counterexamples 0.5, ladder rule 0.5, families 0.25 (composed by system, but the composition rule is human code). Aid falls only because compositions replace given families and the teacher replaces the human for ops. Grammar, instances, and the rule of composition remain given.

## 9. Limits (plain)
Two seeds are almost identical. Composition counts are driven by the proposal rate. Library = pairs of programs, not inside loops (transfer of step trees is the only inside-loop reuse). Lists have no wide judge (random/adversarial only, n up to 128/512). Real code not attempted here. nocomp seed 2 composition stream was still finishing at hand-back. CPU contention from other jobs inflates wall times but ratios inside one run are fair.
