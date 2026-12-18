# T3 pass lines (written BEFORE any result). All designs are proposals.
Data: night2/a/data.pkl (behaviour fingerprints; text-input probes = first block of columns, ~450 inputs) + night7/a/laws.jsonl (45 tested laws).
Pool = functions that do NOT throw on >=300 of the text probes and give >=3 different outputs (one-text-input functions).
Behaviour class = identical output (or throw) on all text probes. Same class = nothing in our probe set can tell them apart.
Counting: a function is "consistent" with an example row if it gives that output on that input. A law is applied only when the target has it known (holds / violated); a candidate with that law unknown is NOT removed (lenient).

## Early kill (look first)
K1: pool < 1000 functions -> stop, report.
K2: with 20 random example rows the MEDIAN consistent set is still > 25% of the pool -> examples cannot pin things down, stop B.
K3: max-disagreement on the first 30 targets needs no fewer questions than random (ratio < 1.2) -> stop and report FAIL.

## Part A (targets: 300 random pool functions, 10 random draws each, paired)
A1 curve: report median/mean consistent set size at k=1..20 examples.
A2 LAW vs EXAMPLE: 3 examples + 5 random known laws of the target gives a median set size <= 0.5 x the set size of 8 examples.  PASS = laws are worth more than examples (per item). Also report laws-only j=1..20.
A3 RELATION: 3 examples + 1 relation to a random reference function (agreement bucket <25%, 25-75%, 75-<100%) gives median size <= 0.5 x that of 4 examples.  PASS if so.
Coverage note: share of pool targets with >=5 known laws (a limit, not a pass line).
Each of A2/A3 is judged alone. FAIL = FAIL, no "partly".

## Part B (>=100 targets; I use 300 random pool classes; family-held-out prior)
Question = "what does f give on input x?". Candidates = behaviour classes. Cap 60 questions.
Policies: random (mean of 5 seeds per target); max-disagreement (min expected size of remaining set, adaptive); weighted (same but counted by prior mass); hybrid (mix of count and mass); fixed-list (non-adaptive best questions, strong simple baseline); shuffled control (max-disagreement computed on a table whose output columns were shuffled across candidates, so choice carries no information).
Prior of a class = 1 + number of distinct package families that hold that behaviour, with the target's own family removed (held out).
Guess = consistent class with highest prior mass.
Metrics: Q_unique = questions until only the target's class remains; Q_top = questions until the guess is the target's class; Q_90 = questions until the guess agrees with the target on >=90% of all text probes.
PASS B1: Q_unique mean ratio random / max-disagreement >= 2.0 AND the 95% paired-bootstrap lower bound >= 1.5.
PASS B2: same for Q_90.
Shuffled control must NOT pass B1 (ratio < 1.3), else the test is broken.
INFO (own line): weighted/hybrid vs max-disagreement on Q_top, PASS if ratio >= 1.2 with lower bound > 1.0.

## Part C
List 10 classes with >=2 functions from >=2 different package families and different source text, with >=20 distinct outputs (non-trivial), picked by seed. Hand-read source. Labels: SAME (same on all ordinary text), CLOSE (differs on odd corners or options), DIFFERENT.
PASS C: >=8 of 10 SAME. Also report how many classes in all are trivial.
