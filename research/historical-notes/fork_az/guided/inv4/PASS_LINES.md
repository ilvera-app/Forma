# INV4 pass lines (written before any run)

Code copied from guided/inv3 (inv3 untouched). Same oracle, lift variants, probes, bounded check, C correctness check.
New code: sub.py (sub-goal solver), gen4.py (inv3 gen.py + sub-goals + rand + killer judge).

ONE schedule for every task (same as inv3, no per-task setting): round r: size cap S = 5 + r, width W = 2^r.
Sub-goal settings are tied to W only: the if-chain solver keeps up to W open branches per round; the number solver
tries the 4*W smallest number terms as the known side of x+y / x-y / y-x. Same 900 s cap for every task.

Judge (all goals): C growth, n = 512, 2048, 8192, WORST over 8 shapes = 4 normal (sorted, reversed, all equal, random)
+ 4 killer shapes (n//2-1, n//2, n//2+1, (n+1)//2). Programs with rand are run with 3 seeds; steps are averaged per
shape and n (expected steps) before the growth is computed. Improving = worst growth <= slow program growth - 0.3.
Then 0 wrong in final.correctness (about 70,000 inputs for sort/median/ksmall, about 22,000 for search).

1. MEDIAN VIA SUB-GOALS. When the if-chain solver has a branch it cannot fill from the pool, that branch becomes its own
   target (the probes where it is taken + the outputs there). It is solved by: a pool term, or F(L, ?) where L is any pool
   list and ? is a number sub-goal (the numbers that make F(L, q) give the wanted output on each probe), solved by a
   pool number term or by inverting one number part (+, -, //2) once.
   PASS = median found with worst growth <= 1.15 within 900 s, 0 wrong; AND sort (<= 1.25) and search (<= 0.35) still
   found by the same code, 0 wrong. Note: with killer shapes in the judge, "found" for median/sort needs goal 2 parts.
   I will also report the run WITHOUT killer shapes (normal 4 shapes, no rand) so goal 1 is measured on its own.
2. KILLER-PROOF PIVOTS. Judge = normal + killer shapes (above). New generic number part rand(i, j) = random number in
   [i, j), drawn once per call. Median of 3 items: added only if the grammar can build it from existing parts.
   PASS = sort worst expected growth <= 1.2, median <= 1.15, on all 8 shapes, 0 wrong.
3. KSMALL with the sub-goal solver: report what is found (PASS = worst growth <= slow growth - 0.3, 0 wrong).

Every change after seeing a result is marked [POST-HOC]. Any FAIL is reported as FAIL.

Added before any run (implementation constants, same for every task): the if-chain solver lists up to 4*W partial
laws (at most one open branch each) plus "the whole law is one open branch"; at most W distinct open branches are
solved per variant per round; each open branch gets at most 20 s (HOLE_SEC). Flags: SUB (sub-goals), RAND (rand part),
KILL (killer shapes in the judge). Goal-1-alone run: SUB=1 RAND=0 KILL=0. Full system: SUB=1 RAND=1 KILL=1.
