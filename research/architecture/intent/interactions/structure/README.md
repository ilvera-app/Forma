# Chapter 4 · When identical behavior hides a different cause

13 December 2026 · [Frozen cases](protocol.md) · [Results](results.json) · [Run log](report.txt) · [Pinned history](structure.sqlite) · [Previous witness](../witness.json)

**Decision.** Allow a source-based check to close a combination question only for a declared, fully represented decision. Retain the source identity, input assumptions, counterexamples and scope of the answer. Where semantics are missing, leave the question open.

## What changed

The earlier search observed 2,048 identical replies from two systems. The same interventions were replayed on two generated Python implementations. Both reproduced the full earlier transcript digest. One had 20 independent pairs. The other added a failure that required changing one particular member of every pair. The two programs differed on the [separating intervention](../witness.json).

The [analyzer](analyze.py) received the source and an ordered domain of Boolean reads. It received no reference groups, traces, expected group sizes or judge. It translated assignments, negation, conjunction and disjunction into Boolean formulas. The fixtures included intermediate wires, shuffled names and an irrelevant dependency that canceled. Grouping was discovered by solving for a true output, looking for strictly smaller true subsets, then excluding supersets of each recovered minimal group.

Before doing this, the analyzer asked Z3 whether adding inputs could undo a true result. If so, it saved the two assignments and withheld closure. At the end it asked whether any assignment could make the translated expression disagree with the proposed summary. An unsatisfiable result establishes equivalence within the translation. A changed source or domain invalidates the stored result. This checks an expression under supplied assumptions. It cannot verify that an external producer supplied the correct input boundary or that an arbitrary application has no side effects.

## Measurements

| Source | Recovered groups | Solver checks | Analysis seconds | Concrete validation runs |
|---|---:|---:|---:|---:|
| Original pairs | 20 | 45 | 0.349 | 60 |
| Additional 20-way condition | 21 | 47 | 0.355 | 81 |
| 80 disjoint pairs | 80 | 165 | 2.426 | 240 |
| Additional 80-way condition | 81 | 167 | 2.683 | 321 |
| 12 overlapping groups | 12 | 29 | 0.484 | 108 |
| Singleton plus 4,096-way condition in 8,192 inputs | 2 | 8 | 2.244 | 4,099 |
| Flask decision | 2 | 8 | 0.018 | 8 |

All generated sets matched the reference. Each was executed alone and with every single member restored. These 4,909 validation runs are separate from discovery. The largest case spent another 1.236 s in validation. On the first two programs, outcome sampling took 0.119 and 0.130 seconds and left coverage open. Source analysis took longer and settled that question. A solver check can perform substantial internal search. The 2^80 possible one-per-pair choices describe the candidate space, not a measured acceleration.

## Existing software

The [checkout test](flask_check.py) read Flask's SessionInterface.should_set_cookie from revision 2c1b30d0503cfb064f1cb252e6614a06915a362a. Given the three Boolean field reads, the analyzer found two sufficient conditions. A modified session is sufficient by itself. A permanent session also qualifies when refresh on every request is enabled. All eight assignments agreed with execution using Flask's session implementation. The first attempt failed a file-origin assertion because the import path pointed outside the checkout. After fixing the path the full suite passed. No upstream files changed.

All eight negative controls withheld closure. The compensating example returned true for input 0 alone and false with inputs 0 and 1 together. The other controls covered an external call, unknown reference, missing source, malformed syntax, an unsupported conditional, a failed baseline and exhausted budget. The negative controls test specific failure paths. They cannot establish general soundness of the Python translator.

## Architectural boundary

The prototype uses a hand-written translator and Z3. It has not learned this operation. Six programs were generated from known groups. The real method was selected manually, and its three reads were supplied. No system has independently found the right code for a user request. Keep this as a verification candidate for later chapters. For Chapter 4, the next question is how a goal selects which decision matters. A correct description of what software does cannot supply what the user wanted.

Run `python -B evaluate.py` from this folder with the local Python and Z3 installation and the Chapter 2 field environment. [Runner](evaluate.py) · [Fixture producer](programs.py) · [Analyzed source snapshots](sources.json). The history is copied from the preceding challenge, extended, closed and checked after reopening. No decision grants permission.
