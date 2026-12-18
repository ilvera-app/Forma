# INV5 pass lines (written 14:06, before any run)

Code copied from guided/inv4 (inv4 untouched). New: sub5.py (general sub-goals), gen5.py (gen4 + sub5 + bad-input finder judge),
killfind.py (bad-input finder), take(L, I) part. Same oracle, lift variants, probes, bounded check, C correctness check.

ONE schedule for every task (same as inv3/inv4): round r: size cap S = 5 + r, width W = 2^r. Cap 900 s for every task
(may be cut by my 60-minute budget; any cut is reported). Flags for every task in the main runs: SUB=1 RAND=1 FIND=1.

Goal 1 GENERAL SUB-GOALS (sub5.py). Settings fixed for all tasks, set now:
- if-chain 2 deep (as before), up to 2 open branches per partial law; up to 4*W partial laws; up to 2*W distinct open
  branches solved per variant per round; 20 s per top open branch.
- An open branch (or a recursive sub-target) is filled by, in this order, smallest first:
  (a) any pool term (lists, filters, F-calls in the pool) equal to the wanted output on the branch's probes;
  (b) a "slot" part with a number sub-goal: F(L, ?) (as inv4) or take(L, ?) (first ? items of L), L any pool list,
      ? solved by the inv4 number solver (pool number, or one inverse of +, -, //2);
  (c) cat of 2 pieces (sub-goal depth limit 2, same for all tasks): one piece is a pool term or a slot part, the other
      piece is the rest of the wanted output, solved recursively as its own sub-target with the same (a)(b)(c).
      For a slot part as the FIRST piece, ? is the LONGEST prefix it can give on each probe (generic rule, chosen now).
- HAND BIAS declared now: take(L, I) is a new part. I add it because my analysis says ksmall with repeated values needs
  "the first m copies of the pivot", which no old part can build. It is used for every task.
- Filter of an open list is NOT a filler (only filter terms already in the pool).
PASS = ksmall found (worst growth <= slow growth - 0.3) with 0 wrong; AND median, sort and search still found by the
same code (any improving law, 0 wrong).

Goal 2 GENERIC BAD-INPUT FINDER (killfind.py), replaces the 4 fixed killers; the own-rule killer and the 150 s watchdog stay.
- For a law: start from 4 normal shapes + 4 random inputs at n=256; 40 generations of mutation (swap two items, copy one
  value onto another place, reverse a piece, move a value up/down), 24 mutants per generation, keep the 8 inputs with
  most steps. Inputs go through the task's input domain (T.pre). Then the best input is stretched to n=512 and 1024
  and climbed 20 more generations at each size. Finder growth = log(steps1024/steps256)/log 4 on the climbed inputs.
- Random programs: 3 seeds inside the climb (cost), 10 seeds for every reported step count / growth.
- Judge worst growth = max(normal 4 shapes at 512/2048/8192, own-rule killers, finder growth). Finder runs only on
  laws that already improve on the other shapes (it can only make the worst larger).
Diagnostic (sort laws written by hand, only to test the finder): pivots a[0], a[n//2], a[n//4], a[rand(0,n)].
PASS = finder alone gives growth >= 1.7 for a[0], a[n//2], a[n//4] (rediscovers killers) AND <= 1.3 for a[rand(0,n)].

Goal 3 (if time): new tasks dedup of a sorted list / top-k largest / merge, same code, no setting changed.

Every change after seeing a result is marked [POST-HOC]. Any FAIL is reported as FAIL.
