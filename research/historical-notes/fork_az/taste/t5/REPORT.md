# T5 REPORT: intent and taste with no limit (inventor) - 2026-12-06
Plain words. Pass lines were written first (PASS_LINES.md). Everything below is a PROPOSAL unless a number is shown. Files are in fork_az/taste/t5/. fork_az/work was not changed (boolenum.c is a copy).

## Verdict (one line)
Both tests I ran FAIL their pass lines, mainly because real data is too thin: from 781 real number functions I got only 59 usable real 6-bit tables (24 of them inside the exhaustive size<=10 world). The ideas are still alive; the test must be run on a bigger real set first.

## What I read (web check, search results only, I did not open full papers)
- Library learning: DreamCoder (wake/sleep, abstractions into a library), Stitch (top-down corpus-guided compression, utility = size x uses), LILO (LLM + Stitch + naming), Babble, Leroy. The idea "library grows by compression" EXISTS. Not new.
- AlphaDev (Nature 2023): sorting as a single-player assembly game, reward = correct AND measured speed. "Cost objective inside the game" EXISTS.
- Synquid (PLDI 2016): program from refinement-type spec; also resource-guided synthesis (cost bounds in the type). "Spec with resources, program is derived" EXISTS.
- POET / Enhanced POET: new tasks kept only if "not too easy, not too hard" (minimal criterion), then ranked by novelty. EXISTS.
- From memory (not searched, may be wrong): version spaces and Angluin-style query learning, design by contract (Meyer), Daikon invariants, QuickCheck properties, MDL / Solomonoff prior, CEGIS.
Honest novelty: the single ideas are old. What I did not find is ONE exact world where intent = set, taste = prior learned from survivors, and both are measured together without humans. That glue is the only maybe-new part, and my tests did not show it works.

## The ideas (14). "Exists?" = known line.
| # | Name | One-line meaning | Exists already? | Test (cheapest decisive) |
|---|---|---|---|---|
| 1 | Question-asker | Intent is a set of programs; the system asks the one input that splits the set most; blurry to sharp = questions answered | Yes (version spaces, query learning, active learning) | RUN (test A) |
| 2 | Blur meter | Sharpness of an intent = bits = log2(size of the set); each question must buy bits; compare two intents by bits | Partly (info theory) | A: count bits per question (ran, mean 23 questions for a 331k set) |
| 3 | Predictable answer | Intent + prior gives ONE shortest answer; "predictable" = after k facts the shortest answer is the target | Partly (MDL/Occam) | RUN (A3) |
| 4 | Game intent | Intent = a game: spec player picks inputs, builder must answer; refine = limit spec player's moves | Yes (CEGIS, game semantics) | count counter-examples to pin a target vs idea 1; 1 day |
| 5 | Behaviour + cost cell | Intent = (behaviour set) x (cost box: size, depth, evals); compare = Pareto cells | Yes (Synquid resources, AlphaDev) | exhaustive: how many functions have a different best program under size vs depth (cheap, engine) |
| 6 | Never-change core | Intent = list of laws that must hold (monotone, symmetric...) and nothing else; programs fall out | Yes (properties, Daikon) | how many laws pin a function in the 6-var world; the sense test from fork_az/work already has the laws |
| 7 | Diff intent | Intent = "like program P, but change set D"; compare by the smallest set of rows that differ | Partly (semantic diff) | real bug pairs (1,150 in the pool): is the diff row set short? |
| 8 | Contract graph | Parts promise/need only little; intent refine = tighten one edge; whole = product of edges | Yes (design by contract, interface automata) | needs compose test; weaker, skip for now |
| 9 | Library = language | Words come from compression of what was solved, so the language has no fixed ceiling | Yes (DreamCoder, Stitch) | RUN (test B), not runnable, see below |
| 10 | Taste = prior of survivors | Prior over programs = frequency of sub-terms in what survived selection; shorter code under this prior = more tasteful | Partly (DreamCoder prior, MDL) | test B once data exists |
| 11 | Royalty taste | A word's taste = how much it shortens LATER tasks (future payoff), not today's length | Partly | B variant: learned-by-royalty vs learned-by-count library |
| 12 | Near-twin critic | A critic program hunts the shortest program that differs from yours on the FEWEST rows; taste score = how many near-twins are shorter. This also says "same thing yet differ, and what the difference is" (the differing rows) | I found nothing exact | exact in 6-var world: for each size-9 word find nearest shorter word by Hamming distance; check by eye; 1 day |
| 13 | Mutation-smoothness taste | Elegant = a one-node edit changes behaviour little and predictably (smooth neighbourhood) | Partly (GP neutrality/robustness) | engine: mean row-changes per one-node mutation vs size, vs a random-function control |
| 14 | Edge-of-language tasks | Make new intents the library says almost-but-not-quite (needs 1 new word); keep those (POET minimal criterion) -> library keeps growing | Yes (POET), new in this exact world | B-style loop, 3 rounds; after idea 10 works |

Rank by cheapest decisive test: (1,3) done; 12 and 5 and 13 are pure engine runs (hours, no real data needed, exact); 7 needs the bug pool; 9-11 and 14 need MORE REAL DATA first; 4, 6, 8 are lowest value.
How intent and taste connect (idea 10 + 3): intent = a set; taste = a prior over that set; the shortest-under-prior member is the predictable answer; the prior is re-learned from what survived. That is the whole bridge; only A3 touched it.

## Test A: ask the best question (real targets, exact engine copy)
Real data: re-ran 853 packages, 2,826 number functions (sandbox, node --permission, no write/child/net) on x=0..63. 781 gave numbers. Tables from true/false output or output bits 0..5 (see PASS_LINES). Distinct tables left: 59 (most functions are identity/non-integer). I looked at examples: bytes.parse = identity (dropped), acorn isIdentifierChar/isIdentifierStart (bool tables, found in two packages, counted once), kurkle/color b2p (bit tables): they look right. Exact world S = 331,590 words of size <= 10 (matches fork_az/work count).
| line | needed | got | result |
|---|---|---|---|
| A0 early kill | >= 100 real tables in S, size>=3 | 24 (post-hoc wider set: 69) | FAIL |
| A1 split vs random | <= 0.70 | 0.513 (split 23.4 vs random 45.6 questions). Control (size-matched random): 0.551 | passes, but control is the same: it is plain information math, not about real intent |
| A2 every real target in <= 24 | <= 24 | max 34 | FAIL |
| A3 predictability, 8 random rows | real >= control + 10 pts | real 22.1%, control 17.6%, +4.5 pts, n=24 | FAIL |
Test A = FAIL (as written). Notes: 35 of the 59 real tables are NOT in S at all (size > 10), so the most interesting ones cannot be tested by this exact set. Only 24 targets: +4.5 points is inside noise. Sorted-row order needs 56 rows (almost all 64): row order matters, a good question is worth ~2.4x.

## Test B: library from compression vs random library
B0 early kill: >= 300 real tables. Got 59 (post-hoc wider set 242, still below). FAIL, stopped. Also found: the pass line "budget 9 with 12 library words as leaves" cannot run: the engine stores 4.6M words already at size 8 and hits the memory cap (cap 30M, my own rule) so the run would be void. Not run. Fix is a proposal: budget 7-8, 6 library words, or a top-down search instead of full enumeration.
Test B = FAIL (not run), no result for or against idea 9-11.

## What would fix it (proposal, untested)
1. Much more real material: the pool has 8,536 functions; most take strings/arrays. Make 6-bit tables from string predicates with 6 hand-free features (is-empty, has-digit...) or use 2-3 numeric args (3 bits + 3 bits). That could give a few thousand tables.
2. Rerun A with all real tables in a size<=12 set (3.9M words, fits in RAM) so more real targets are inside.
3. Then B on the larger set.

## 3 best next ideas
1. Idea 12 (near-twin critic): exact, cheap, directly answers "same yet different, what is the difference", needs no real data.
2. Idea 13 plus 5 (smoothness and cost cells as taste signals): pure engine runs; check if they pick a different winner than size and agree with eye.
3. Enlarge real tables (fix 1 above), then rerun test A with size<=12 and test B at budget 7-8.

## Drop this line if
- With a few thousand real tables, A3 (real more predictable than size-matched random) stays near zero, and the learned library is no better than a random library of the same size. Then "intent = set + learned prior" adds nothing over plain size.
- Every taste signal (smoothness, cost cell, royalty) just equals program length on real data (then taste = MDL, no new idea).
