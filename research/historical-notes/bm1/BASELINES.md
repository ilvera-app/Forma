# BM1 BASELINES

Score = share of items graded 1.0 (exact graders). `+-` = binomial standard error. A gap under 2 standard errors = no difference.
Numbers are produced by `python baselines.py FAM` (see out/baselines_*.json). A system that could not run says so.

## T1 TRANSLATE (JS -> Rust)
Chance level: 0 (open answer)

| system | split | score | n | easy / medium / hard |
|---|---|---|---|---|
| trivial: constant of the return type | dev | 0.000 +- 0.000 | 49 | 0.00 (n=24) / 0.00 (n=11) / 0.00 (n=14) |
| trivial: constant of the return type | test | 0.000 +- 0.000 | 114 | 0.00 (n=47) / 0.00 (n=52) / 0.00 (n=15) |
| lw1 lifter + typed printer (our current best, translator) | dev | 0.388 +- 0.070 | 49 | 0.50 (n=24) / 0.27 (n=11) / 0.29 (n=14) |
| lw1 lifter + typed printer (our current best, translator) | test | 0.254 +- 0.041 | 114 | 0.38 (n=47) / 0.21 (n=52) / 0.00 (n=15) |

## T2 SYNTHESIZE (examples -> program)
Chance level: 0 (open answer)

| system | split | score | n | easy / medium / hard |
|---|---|---|---|---|
| dx1 sketch-and-fill (net + exact search) [recorded run, not re-run] | train | 0.489 +- 0.033 | 229 | 0.68 (n=82) / 0.42 (n=81) / 0.33 (n=66) |
| dx1 sketch-and-fill (net + exact search) [recorded run, not re-run] | dev | 0.356 +- 0.051 | 87 | 0.52 (n=33) / 0.29 (n=34) / 0.20 (n=20) |
| dx1 sketch-and-fill (net + exact search) [recorded run, not re-run] | test | 0.810 +- 0.029 | 184 | 0.86 (n=50) / 0.89 (n=64) / 0.70 (n=70) |
| tl1 think loop (net + exact subgoal probing) [recorded run, not re-run] | train | 0.524 +- 0.033 | 229 | 0.74 (n=82) / 0.43 (n=81) / 0.36 (n=66) |
| tl1 think loop (net + exact subgoal probing) [recorded run, not re-run] | dev | 0.425 +- 0.053 | 87 | 0.64 (n=33) / 0.35 (n=34) / 0.20 (n=20) |
| tl1 think loop (net + exact subgoal probing) [recorded run, not re-run] | test | 0.832 +- 0.028 | 184 | 0.90 (n=50) / 0.89 (n=64) / 0.73 (n=70) |
| tl1 plain sketch baseline [recorded run, not re-run] | train | 0.480 +- 0.033 | 229 | 0.67 (n=82) / 0.41 (n=81) / 0.33 (n=66) |
| tl1 plain sketch baseline [recorded run, not re-run] | dev | 0.333 +- 0.051 | 87 | 0.52 (n=33) / 0.26 (n=34) / 0.15 (n=20) |
| tl1 plain sketch baseline [recorded run, not re-run] | test | 0.772 +- 0.031 | 184 | 0.86 (n=50) / 0.88 (n=64) / 0.61 (n=70) |
| trivial: echo an input of the output type / first shown output | train | 0.013 +- 0.007 | 229 | 0.02 (n=82) / 0.00 (n=81) / 0.02 (n=66) |
| trivial: echo an input of the output type / first shown output | dev | 0.011 +- 0.011 | 87 | 0.00 (n=33) / 0.03 (n=34) / 0.00 (n=20) |
| trivial: echo an input of the output type / first shown output | test | 0.011 +- 0.008 | 184 | 0.00 (n=50) / 0.02 (n=64) / 0.01 (n=70) |
| ORACLE: the true program (not a model) | train | 1.000 +- 0.000 | 229 | 1.00 (n=82) / 1.00 (n=81) / 1.00 (n=66) |
| ORACLE: the true program (not a model) | dev | 1.000 +- 0.000 | 87 | 1.00 (n=33) / 1.00 (n=34) / 1.00 (n=20) |
| ORACLE: the true program (not a model) | test | 1.000 +- 0.000 | 184 | 1.00 (n=50) / 1.00 (n=64) / 1.00 (n=70) |

## T3 EQUIVALENCE
Chance level: 50% (balanced)

| system | split | score | n | easy / medium / hard |
|---|---|---|---|---|
| feature classifier (logistic, text-distance/length features, trained on train) [verdict accuracy; free counterexample] | dev | 0.543 +- 0.059 | 70 | 0.84 (n=32) / 0.11 (n=28) / 0.80 (n=10) |
| feature classifier (logistic, text-distance/length features, trained on train) [verdict accuracy; free counterexample] | test | 0.508 +- 0.044 | 128 | 0.82 (n=44) / 0.32 (n=59) / 0.40 (n=25) |
| feature classifier (gradient boosting) [verdict accuracy; free counterexample] | dev | 0.600 +- 0.059 | 70 | 0.50 (n=32) / 0.61 (n=28) / 0.90 (n=10) |
| feature classifier (gradient boosting) [verdict accuracy; free counterexample] | test | 0.477 +- 0.044 | 128 | 0.61 (n=44) / 0.36 (n=59) / 0.52 (n=25) |
| trivial: always "same" | dev | 0.500 +- 0.060 | 70 | 0.00 (n=32) / 0.96 (n=28) / 0.80 (n=10) |
| trivial: always "same" | test | 0.500 +- 0.044 | 128 | 0.00 (n=44) / 0.93 (n=59) / 0.36 (n=25) |
| trivial: random verdict (expected) | dev | 0.500 +- 0.060 | 70 | 0.50 (n=32) / 0.50 (n=28) / 0.50 (n=10) |
| trivial: random verdict (expected) | test | 0.500 +- 0.044 | 128 | 0.50 (n=44) / 0.50 (n=59) / 0.50 (n=25) |
| random testing, 200 inputs, no AI (strong no-AI baseline) | dev | 1.000 +- 0.000 | 70 | 1.00 (n=32) / 1.00 (n=28) / 1.00 (n=10) |
| random testing, 200 inputs, no AI (strong no-AI baseline) | test | 0.922 +- 0.024 | 128 | 1.00 (n=44) / 1.00 (n=59) / 0.60 (n=25) |
| ORACLE: label + counterexample from the generator (not a model) | dev | 1.000 +- 0.000 | 70 | 1.00 (n=32) / 1.00 (n=28) / 1.00 (n=10) |
| ORACLE: label + counterexample from the generator (not a model) | test | 1.000 +- 0.000 | 128 | 1.00 (n=44) / 1.00 (n=59) / 1.00 (n=25) |

## T4 BUG
Chance level: 50% (balanced)

| system | split | score | n | easy / medium / hard |
|---|---|---|---|---|
| feature classifier (logistic, length/operator counts, trained on train) [verdict accuracy] | dev | 0.588 +- 0.084 | 34 | 0.40 (n=15) / 0.70 (n=10) / 0.78 (n=9) |
| feature classifier (logistic, length/operator counts, trained on train) [verdict accuracy] | test | 0.500 +- 0.061 | 66 | 0.50 (n=28) / 0.46 (n=26) / 0.58 (n=12) |
| feature classifier (gradient boosting) [verdict accuracy] | dev | 0.500 +- 0.086 | 34 | 0.53 (n=15) / 0.30 (n=10) / 0.67 (n=9) |
| feature classifier (gradient boosting) [verdict accuracy] | test | 0.424 +- 0.061 | 66 | 0.46 (n=28) / 0.46 (n=26) / 0.25 (n=12) |
| trivial: always "no bug" | dev | 0.500 +- 0.086 | 34 | 0.40 (n=15) / 0.70 (n=10) / 0.44 (n=9) |
| trivial: always "no bug" | test | 0.500 +- 0.061 | 66 | 0.32 (n=28) / 0.73 (n=26) / 0.42 (n=12) |
| generic-law fuzz: "bug" iff shown function throws / returns NaN on 300 typed random inputs (no reference) | dev | 0.529 +- 0.086 | 34 | 0.47 (n=15) / 0.70 (n=10) / 0.44 (n=9) |
| generic-law fuzz: "bug" iff shown function throws / returns NaN on 300 typed random inputs (no reference) | test | 0.500 +- 0.061 | 66 | 0.32 (n=28) / 0.73 (n=26) / 0.42 (n=12) |
| ORACLE: differential test against the hidden reference (not a model; needs the original) | dev | 1.000 +- 0.000 | 34 | 1.00 (n=15) / 1.00 (n=10) / 1.00 (n=9) |
| ORACLE: differential test against the hidden reference (not a model; needs the original) | test | 1.000 +- 0.000 | 66 | 1.00 (n=28) / 1.00 (n=26) / 1.00 (n=12) |

## T5 MATH (Lean lemma)
Chance level: 0 open; about 1/13 closed mode

| system | split | score | n | easy / medium / hard |
|---|---|---|---|---|
| closed mode (13+ candidates): random candidate | dev | 0.054 +- 0.031 | 55 | 0.06 (n=16) / 0.04 (n=24) / 0.07 (n=15) |
| closed mode (13+ candidates): random candidate | test | 0.124 +- 0.029 | 129 | 0.14 (n=22) / 0.11 (n=70) / 0.14 (n=37) |
| closed mode: candidate whose name words overlap the goal most | dev | 0.091 +- 0.039 | 55 | 0.00 (n=16) / 0.17 (n=24) / 0.07 (n=15) |
| closed mode: candidate whose name words overlap the goal most | test | 0.147 +- 0.031 | 129 | 0.18 (n=22) / 0.10 (n=70) / 0.22 (n=37) |
| closed mode: ORACLE known closing lemma (from the Mathlib proof, not a model) | dev | 1.000 +- 0.000 | 55 | 1.00 (n=16) / 1.00 (n=24) / 1.00 (n=15) |
| closed mode: ORACLE known closing lemma (from the Mathlib proof, not a model) | test | 1.000 +- 0.000 | 129 | 1.00 (n=22) / 1.00 (n=70) / 1.00 (n=37) |
| open mode: one fixed popular lemma name | dev | 0.000 +- 0.000 | 55 | 0.00 (n=16) / 0.00 (n=24) / 0.00 (n=15) |
| open mode: one fixed popular lemma name | test | 0.000 +- 0.000 | 129 | 0.00 (n=22) / 0.00 (n=70) / 0.00 (n=37) |


## Notes (read before using any number)
- T2: the dx1 / tl1 rows are RECORDED runs of the existing systems on the same dx1 proxy items (shown rows = the 6 visible rows; same checker). Not re-run. We could NOT verify that the net never saw programs like the test family ("layer"); 81-83% on test vs 36-43% on dev (family "self") shows families differ a lot. Treat T2 test as in-distribution for these systems.
- T3: random testing with 200 inputs scores 92% on test (100% on dev): T3 mostly asks "run both and compare". Only the "trap" family (difference only when one argument equals one constant) defeats it (60% on hard). T3 measures reasoning only for models WITHOUT a way to run code.
- T3/T4: the difficulty label is built from how many inputs differ, so it correlates with the answer. It is not shown in `--view`. Per-difficulty verdict scores are for analysis only.
- T1: "lw1 lifter + typed printer" = our existing translator (printed Rust adapted to the fixed `solve` signature). It prints 32% of items; every printed one passed the grader on the first run (a pass is level TESTED, not PROVEN).
- T4: the oracle needs the hidden original; it is not a model. In1 real bugs (19) are not included (needs the in1 shim).
- T5: closed mode has 13-16 candidates (true lemma + 12 same-field lemmas whose names overlap the goal most). A distractor can also close the goal; Lean decides. Open mode (no candidates) is the real task; a fixed popular lemma scores 0.
