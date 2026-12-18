# PAPERS: outside work for our 4 gaps (2026-12-11, research only, no runs)

Gaps:
- G1 = invent new moves.
- G2 = compounding (growth on growth).
- G3 = the guide transfers to new tasks.
- G4 = works on real code.

Not repeated here: DreamCoder, Stitch, CodeIt, Probe, property signatures, and the basic BUSTLE/CrossBeam/LambdaBeam results (see loop_research/RESEARCH.md).

Numbers:
- [CHECKED] = read from the paper's own full text (Ruler, AbstractBeam, SLACC).
- All other numbers come from abstracts, official pages or search summaries. Check them before quoting.

Every "test" below is a PROPOSAL. Nothing was run.

---------------------------------------------------------------
# Part A: main papers (13)

## A1. Ruler (rewrite rules found automatically) [CHECKED] + Enumo
- What: enumerate small terms. Run each on a fixed set of sample inputs, which gives an output vector (the paper calls it a "cvec"). Terms with the same vector become candidate rules. Equality saturation then removes rules that follow from others, so a small, general set stays.
- Gap: G1 (new moves come from search, not from us). G3: the cvec IS our raw probe fingerprint.
- Numbers (Table 1, own text):
  - Bool, 3 connectives: 28 rules in 0.06 s, vs CVC4's 293 rules in 0.82 s.
  - 4-bit vectors, 3 connectives: 272 rules in 4.3 s, vs 1978 in 372 s.
  - 32-bit vectors, 3 connectives: 188 rules in 630 s, vs 1782 in 1200 s.
  - Overall: about 25x faster, 5.8x smaller. Ruler's rules derive 91-100% of CVC4's rules.
  - Rationals: 50 rules in 18 s.
  - Herbie: Ruler's 50 rules derive all 52 of Herbie's expert rules; Herbie's derive only 42 of Ruler's 50. Accuracy about the same. Herbie added two of Ruler's rules to fix an open bug.
- Lessons for us:
  - When the input space is small (4-bit), the vectors are exhaustive, so every rule is correct by construction.
  - With random samples, wrong rules slip in. Seeding the samples with "interesting constants" fixed that better than more random values.
  - Unsound rules show up as failed merges. This is a free alarm.
- Enumo (OOPSLA 2023; a 2026 arXiv version was not reachable): a small language for steering which terms Ruler enumerates. Per the abstract, Herbie cut its error "significantly more" with Enumo's rules than with Ruler's. Exact numbers not checked.
- Links: https://arxiv.org/abs/2108.10436 ; https://github.com/uwplse/ruler ; Enumo: https://par.nsf.gov/biblio/10510243
- PROPOSAL (30 min):
  - Enumerate all lab terms up to size 4-5.
  - Fingerprint each on our 60 probes, seeded with edge cases (empty, 1 item, all equal, sorted, reversed).
  - Every pair with equal fingerprints is a candidate move. Confirm it with the exact checker. Keep only rules that do not follow from others.
  - Pass line: the mined set recovers at least half of our hand-shaped moves, plus some new ones.

## A2. Isaria (a whole optimizer built from Ruler-mined rules)
- What: mines rewrite rules from a spec of the machine. It finds a phase order for them ("grow" rules first, then "shrink" rules) and runs them with equality saturation. Result: a vectorizing compiler with no hand-written rules.
- Gap: G1, G4.
- Numbers: kernels up to 6.9x faster than existing DSP libraries, close to expert-built compilers (ASPLOS 2024, abstract).
- Link: https://cs.utexas.edu/~sgt/papers/compgen.pdf
- PROPOSAL (30 min):
  - After A1, sort the mined rules into "grow" and "shrink" by their cost change.
  - Run grow, then shrink, on our slow sort programs.
  - Pass line: it reaches a fast program our loop finds today, without the hand skeleton.

## A3. STOKE + "Learning to superoptimize"
- What: STOKE makes random small edits to a program (MCMC). Cost = wrong outputs on tests plus run time. It sometimes accepts worse steps, to escape traps. Bunel et al. then LEARN which edit to propose, instead of picking uniformly.
- Gap: G1. Also G3: the learned proposal is a guide per edit, not per task.
- Numbers:
  - STOKE: OpenSSL Montgomery multiply, 16 lines shorter and 1.6x faster than gcc -O3.
  - STOKE: matches or beats gcc/icc -O3, sometimes expert hand code.
  - Bunel: "significantly" better than uniform STOKE on Hacker's Delight (exact table not read).
- Links: https://arxiv.org/abs/1211.0557 ; https://arxiv.org/abs/1611.01787
- PROPOSAL (30 min):
  - Random walk over our small instruction set, starting from the slow sort. Cost = probe errors x 1000 + step count. 10k steps x 10 seeds.
  - Pass line: it finds a faster correct program that our move set does not contain.
  - Then compare uniform edits with edit weights taken from past accepted edits.

## A4. AlphaDev (RL over assembly found faster sorts)
- What: "write a sort in assembly" as a one-player game. AlphaZero tree search plus a small net. Reward = correct and fast.
- Gap: G1. It found new tricks, the "swap move" and the "copy move".
- Numbers:
  - sort3 17 vs 18 instructions; sort5 42 vs 46; sort4 tied at 28.
  - libc++ sort up to 70% faster on short lists, about 1.7% faster on lists over 250k items. Now in LLVM.
- Links: https://www.nature.com/articles/s41586-023-06004-9 ; https://github.com/deepmind/alphadev
- Important follow-up: plain A* enumeration matches it about 100x faster (see B1). So the net was not needed for this size.
- PROPOSAL: see B1 (the cheaper route).

## A5. Hydra + Souper (missed tricks in real LLVM code become general rules)
- What: Souper finds missed small optimizations in real code. Hydra takes one concrete case and generalizes it into a verified rule with conditions. Then it prints C++ for LLVM.
- Gap: G1, G4.
- Numbers: generalizes 75% of the missed optimizations posted on LLVM's issue tracker; all formally verified (OOPSLA 2024).
- Link: https://users.cs.utah.edu/~regehr/generalization-oopsla24.pdf
- PROPOSAL (30 min):
  - Take 10 solved lab tasks where one concrete fix worked.
  - Widen each fix: constants become variables, then test with the probes and the exact checker. Keep the widest version that still holds.
  - Pass line: at least 5 become rules that also solve a held-out task.

## A6. Learned rule order inside equality saturation (Aurora)
- What: equality saturation can blow up. Aurora uses graph RL to choose which rule to fire next (SQL query plans).
- Gap: G3. Picking the next rule is a narrower job than picking a whole program, so it may transfer better.
- Numbers: plans "orders of magnitude" faster than plain equality saturation solvers (abstract).
- Link: https://arxiv.org/abs/2407.12794 (see also B9).
- PROPOSAL (30 min):
  - On 20 tasks, using the rules from A1, compare 3 rule orders: random; by frequency so far; copied from the task with the nearest fingerprint.
  - Pass line: the fingerprint order needs fewer firings on held-out tasks.

## A7. AbstractBeam (library learning inside execution-guided search) [CHECKED]
- What: LambdaBeam plus learned abstractions. Repeated sub-programs from solved tasks become new ops for the search.
- Gap: G2.
- Numbers (own text):
  - Hand-written list tasks: 53.6% vs LambdaBeam 50.2% (fold 1); 39.6% vs 36.0% (fold 2); p < 0.05.
  - Time on tasks both solve: 2.6 s vs 4.6 s.
  - Synthetic tasks: NO gain (52.6% vs 53.8%), and slower (3.6 s vs 1.4 s). The authors blame the shift: the abstractions came from the hand-written tasks.
  - The gain shows only on program lengths that use the abstractions.
  - 10 iterations, 4 GPUs. No per-iteration curve is reported, so it cannot show compounding.
- Plain reading: library learning gives a small one-time gain, only on tasks like the ones it learned from. This is the same pattern as our "one jump, then flat".
- Link: https://arxiv.org/html/2405.17514v3
- PROPOSAL (30 min):
  - In our bottom-up engine, add each round's top-3 repeated sub-programs as ops.
  - Log candidates-per-solve for each round, on 2 task sets: near and far from the training tasks.
  - Pass line: it keeps falling after round 2 on the FAR set.

## A8. Go-Explore + POET (archives that keep growing)
- What:
  - Go-Explore keeps an archive of coarse "cells". It goes back exactly to a promising cell, then explores from there.
  - POET (Enhanced POET) invents new environments and their solutions together. A solver moves to another environment only when it does better there.
- Gap: G2.
- Numbers:
  - Go-Explore: over 43,000 on Montezuma's Revenge without domain knowledge, about 4x the previous best (preprint).
  - Nature 2021: big gains on all hard-exploration Atari games.
  - Enhanced POET: progress measured by ANNECS (environments that are new, not too easy, and later solved). Exact values not read.
- Links: https://www.nature.com/articles/s41586-020-03157-9 ; https://arxiv.org/abs/2003.08536
- PROPOSAL (30 min):
  - Cell = (probe fingerprint, cost bucket). Each round, pick rarely visited cells, mutate their programs, add any new cells.
  - Pass line: both distinct behaviours AND real task hits keep rising for 10 rounds, against our current loop at the same budget.

## A9. MAP-Elites / novelty search / novelty-lexicase
- What:
  - MAP-Elites keeps the best program per behaviour cell.
  - Novelty search rewards new behaviour only.
  - Novelty-lexicase mixes novelty with lexicase selection (programs are filtered one test case at a time).
- Gap: G2.
- Numbers:
  - Novelty search alone did poorly on program synthesis. Novelty-lexicase beat both novelty search and lexicase (2019).
  - In one 2023 study, lexicase beat MAP-Elites even on MAP-Elites' own score.
- Plain lesson: pure novelty is not enough for code. Keep a task signal in selection.
- Links: https://arxiv.org/abs/1905.09374 ; https://arxiv.org/abs/2311.02283
- PROPOSAL (30 min): the A8 run, but parents are picked by lexicase over probe cases. Pass line: more real task hits than A8 at the same budget.

## A10. SLACC (real-code clones found by input/output behaviour) [CHECKED]
- What: cuts real programs into runnable pieces, runs each on 256 generated inputs, and groups pieces with the same outputs. Works across Java and Python.
- Gap: G4, G3. This is our raw-fingerprint idea, already on real code.
- Numbers (own text):
  - Data: Google Code Jam, 170 Java + 77 Python projects. About 19k Java and 17k Python pieces.
  - Java methods: 15 groups, precision 86.7%, vs HitoshiIO 30.7%.
  - Java statement level: 624 groups, 92.3%.
  - Python: 482 groups, 87.3%, vs 4.6% for a syntax (AST) baseline.
  - Java + Python together: 34 groups, 94.1%.
  - It could run 691 of 885 Java methods (78%). Unsupported: threads, database connections, Python generators, more than 5 arguments.
  - Note: the paper says "66x" more groups in one place and "6x" in another.
- Plain reading: same outputs on about 256 inputs was right roughly 9 times in 10 on real code. About 1 in 5 functions could not be run.
- Links: https://arxiv.org/abs/2002.03039 ; https://github.com/LFWOvO/SLACC
- PROPOSAL (30 min):
  - Take 300 of our 5,485 lifted real functions (proj2). Generate 256 inputs each (seeded with edge cases), fingerprint, group.
  - Hand-check 20 groups and count how many functions cannot be run.
  - Pass line: at least 85% of groups are true same-behaviour groups.

## A11. Trace embeddings (DYPRO, LiGer, Code Vectors)
- What: learn a vector from what the program does step by step, not from its text.
- Gap: G3, G4. Useful only where raw fingerprints fail: partial runs, side effects, inputs that cannot be generated.
- Numbers: Code Vectors: trace-based embeddings nearly 3x the accuracy of syntax-based ones.
- Links: https://arxiv.org/abs/1905.05251 ; https://arxiv.org/abs/1907.02136 ; https://arxiv.org/abs/1711.07163
- Fit: jepa1c already showed that a learned trace embedding only TIES the raw fingerprint in our lab.
- PROPOSAL (30 min): no new run. Use the "cannot run" count from A10. Over 20% means that is where to try a trace embedding; otherwise skip.

## A12. MLGO (a learned guide inside a real compiler, in production)
- What: a small learned policy replaces LLVM's hand-written inlining rule. It is trained by RL on a large code base, then used on other code.
- Gap: G3, G4. It shows that a small guide CAN transfer across real projects when its job is narrow (one decision type).
- Numbers: 3-7% smaller code than LLVM -Oz on software it was not trained on; 6.3% on Fuchsia; in production. A register-allocation policy gave 0.3-1.5% more queries per second.
- Links: https://arxiv.org/abs/2101.04808 ; https://research.google/blog/mlgo-a-machine-learning-framework-for-compiler-optimization/
- PROPOSAL (30 min):
  - Shrink our guide's job to ONE decision type (for example "which child contract next") with fixed features.
  - Train on half the task families, test on the other half.
  - Pass line: it beats the plain facts guide on the unseen families.

## A13. Getafix (fix patterns learned from real human fixes, in production)
- What: takes past human fixes and generalizes them by anti-unification (pieces that differ become holes), grouped bottom-up. A simple ranking picks the fix for a new bug. No net.
- Gap: G1, G4. Moves are mined from real code history.
- Numbers: exact human fix ranked first 12-91% of the time, depending on bug type. Top-5 fixes covered 526 of 1,268 bugs. Used at Facebook.
- Link: https://arxiv.org/abs/1902.06111
- PROPOSAL (30 min):
  - Take the real bug/fix pairs we found in proj3/proj4. Anti-unify the before/after pairs into patterns.
  - Hold out 20%. Pass line: a mined pattern fixes at least 1 in 4 held-out bugs, checked by our verifier.

---------------------------------------------------------------
# Part B: small but interesting (12; 2023-2026 preprints, workshop papers, theses, small venues)

## B1. Synthesis of Sorting Kernels (Ullrich and Hack, CGO 2025, Distinguished Paper)
- What: plain A* enumeration with pruning that keeps the best answer, plus a few unsafe cuts, for AlphaDev's sort kernels. No net.
- Gap: G1. Invention by smart search, no learning.
- Numbers: about 100x faster than AlphaDev, on a notebook. Enumerates ALL correct length-3 kernels. Proves the shortest length-4 kernel has 20 instructions. Beats the best known kernel at larger lengths. Other synthesis tools did not get past length 3.
- Link: https://compilers.cs.uni-saarland.de/papers/ullrich_sorting_kernels.pdf
- PROPOSAL (30 min):
  - Toy register machine (mov, cmp, cmov). A* over programs; the heuristic = number of probe input orders not yet sorted. Exact checker at the end.
  - Pass line: an optimal sort3 is found in under 30 min on our CPU. This gives an invention baseline that any learned guide must beat.

## B2. CHOMPY (conditional rewrite rules, Ruler line, 2026)
- What: mines rules that hold only under a condition ("if x > 0 then ..."). Uses implications between conditions to drop repeated rules. There is an LLM mode, but the enumerate-and-filter mode needs no LLM.
- Gap: G1. Many of our clever moves are conditional (sorted input, no duplicates).
- Numbers (repo README, not peer-reviewed): enumerate+filter derives 71.1% of Caviar's rules (1,574 rules) and 57.1% of Halide's. Enumeration alone: 13.3% and 3.6%.
- Links: https://repositum.tuwien.at/handle/20.500.12708/230508 ; https://github.com/ninehusky/chompy
- PROPOSAL (30 min): extend A1. Also fingerprint terms on probe SUBSETS (sorted inputs only, distinct inputs only). Keep the pairs that are equal only on a subset, as rules with that condition. Pass line: it recovers at least one known conditional move (for example "on sorted input, dedup = adjacent dedup").

## B3. Knuth-Bendix completion for equality saturation (arXiv 2026)
- What: uses classic completion to add missing rules to a rule set, so that rewriting gives one answer.
- Gap: G1. It also makes rule sets from Ruler-like mining tidier.
- Numbers: abstract claims faster optimization and missed optimizations found; no figures read.
- Link: https://arxiv.org/abs/2610.01246
- PROPOSAL (30 min): run completion on the rules from A1. Count rules added. Pass line: at least one added rule shortens a lab solution.

## B4. Synthesizing Halide's rewrite rules (Newcomb et al., OOPSLA 2020 + 2021 PhD thesis)
- What: proves an existing hand-written rule set and synthesizes new rules for a real compiler.
- Gap: G1, G4.
- Numbers: found 4 wrong rules and 8 that could loop forever. Synthesized rules beat the hand fix in 5 bug fixes and helped an engineer in 4 more. Fewer peak memory use in compiled code; compile time about the same.
- Links: https://inst.eecs.berkeley.edu/~cs294-260/sp24/papers/verifying-halide-trs.pdf ; thesis: https://digital.lib.washington.edu/researchworks/items/4796e3e1-cc51-4a96-bbaa-ea176e0cfc3e
- PROPOSAL (30 min): audit our own hand moves the same way. Check each with the exact checker on the full small input space; look for loops between moves. Pass line: a clean list of the hand moves that are wrong or loop.

## B5. Minotaur (SIMD superoptimizer for LLVM, OOPSLA 2024, Distinguished Paper)
- What: searches for faster vector code in real LLVM programs, with every rewrite proved by Alive2.
- Gap: G1, G4.
- Numbers: 7.3% mean speedup on GMP (max 13%); 1.5% / 1.2% mean on SPEC CPU 2017 (max 4.5%). Several found rules were added to LLVM.
- Link: https://arxiv.org/abs/2306.00229
- Lesson: on real, already tuned code the wins are small and must be proven. Plan our real-code pass lines in single-digit percents.
- PROPOSAL (30 min): none for now. Use its numbers to set realistic speed pass lines for the "make faster" wish on real code.

## B6. Guided equality saturation (Koehler et al., POPL 2024)
- What: a human gives a few "sketches" (rough target shapes with holes). Saturation runs from checkpoint to checkpoint.
- Gap: G1, G2. A sketch is very close to our child contract: "the result must look like this".
- Numbers: unguided failed within 1 hour and 60 GB; guided did the same optimizations in seconds with under 1 GB, using up to 3 sketches. In Lean 4, proofs in under a second instead of minutes.
- Links: https://eprints.gla.ac.uk/308331/1/308331.pdf ; code: https://github.com/Bastacyclop/egg-sketches
- PROPOSAL (30 min): use our contract split as the sketches. Saturate with the A1 rules toward each child contract in turn, and compare with one-shot saturation. Pass line: the split solves tasks that one-shot saturation cannot finish within the same memory.

## B7. Oriented metrics for bottom-up synthesis (arXiv 2511.02491, 2025)
- What: instead of "same outputs or not", it measures HOW FAR a program's outputs are from the goal, with a distance that respects one-way operations. It then prunes and orders the search by that distance.
- Gap: G3. A graded fingerprint distance, not just equal / not equal.
- Numbers: more than 10x faster than the best previous solver on string and bitvector tasks (abstract).
- Link: https://arxiv.org/abs/2511.02491
- PROPOSAL (30 min): in our search, order candidates by fingerprint distance to the target (for example the number of probe outputs already right, plus how close the rest are). Pass line: fewer candidates per solve than the current order on 20 tasks.

## B8. ExeDec (ICLR 2024) + REGISM (2025 critique)
- What:
  - ExeDec first predicts the NEXT intermediate output (a subgoal), then writes code for that step. It runs it, and repeats.
  - REGISM removes the subgoal step and just retries with execution feedback.
- Gap: G3. This is "split the intent" in learned form; the test is whether splitting helps on NEW combinations.
- Numbers: ExeDec 2-4x higher accuracy than a plain model on new combinations; about equal on familiar ones. REGISM often matches or beats ExeDec, except on longer programs and new concept combinations.
- Links: https://arxiv.org/abs/2307.13883 ; https://arxiv.org/abs/2503.08738
- Lesson: splitting helps most exactly where length or composition is new.
- PROPOSAL (30 min): on held-out combo tasks, compare our loop with the contract split vs without it, at the same budget. Pass line: the gap grows with program length.

## B9. MCTS-GEB (2023) + Omelette (Cambridge MPhil thesis, 2022)
- What: tree search (MCTS-GEB) or RL (Omelette) decides the ORDER in which rules grow the e-graph, so memory does not blow up.
- Gap: G3.
- Numbers: not read.
- Links: https://arxiv.org/abs/2303.04651 ; https://www.cl.cam.ac.uk/~ey204/pubs/MPHIL_P3/2022_Zak.pdf
- PROPOSAL: covered by the A6 test.

## B10. "Library Learning Doesn't" (NeurIPS 2024 MATH-AI workshop) + follow-ups (2025, EACL 2026)
- What: checks whether "library learning" systems really reuse their library. They are LLM systems, but the lesson is general.
- Gap: G2. It is a warning about how to measure.
- Numbers: library functions were almost never reused. The accuracy gains came from self-correction and extra compute, not from the library.
- Links: https://arxiv.org/abs/2410.20274 ; https://arxiv.org/abs/2504.03048
- PROPOSAL (30 min): for our sort3/sort4 concept library, count how often each concept is used in later solutions. Re-run with the library removed but the same compute. Pass line: concepts used in at least 3 later tasks, and a real loss when removed.

## B11. Informed down-sampled lexicase selection (Evolutionary Computation, 2023/2024)
- What: each round, test programs only on a small, DIVERSE subset of test cases, chosen from population statistics.
- Gap: G2 (more search per budget), and it keeps specialists alive.
- Numbers: beat random down-sampling on standard program-synthesis benchmarks with two GP systems; exact figures not read.
- Link: https://arxiv.org/abs/2301.01488
- PROPOSAL (30 min): in A8/A9, score each program on 10 probes chosen to disagree most across the population, not all 60. Pass line: same task hits with less than half the run time.

## B12. Prospective compression (arXiv 2605.09985, 2026)
- What: argues that library learning should pick parts for FUTURE tasks, not only compress past ones. People seem to do this.
- Gap: G2. Our "one jump, then flat" fits compressing the past.
- Numbers: human study, no code numbers.
- Link: https://arxiv.org/abs/2605.09985
- PROPOSAL (30 min): score candidate library parts by how many UNSOLVED tasks they bring closer (fingerprint distance, B7), not by compression of solved ones. Compare with plain compression over 5 rounds.

---------------------------------------------------------------
# Not found
- No 2025-2026 system without an LLM that clearly shows compounding on code.
- No paper with per-round curves that keep rising. AbstractBeam reports none, and B10 shows such gains often vanish under a fair check.
- The newest assembly superoptimizers (for example SuperCoder 2025) use LLMs, so they are out of scope.

# Top 3 tests (ranked)
1. **A1 (+ B2): mine moves with probe fingerprints.** Directly attacks G1. It uses our checker and fingerprint, it is cheap, and the pass line is clear. Ruler's own text shows that exhaustive small inputs give correct-by-construction rules, and our probe world is small. It feeds A2, A6, B3 and B6.
2. **A10: SLACC-style fingerprint on 300 real functions.** The first real-code step (G4), and it checks whether our best transfer signal (G3) survives outside the lab. SLACC got about 87-94% precision on real code. About 1 in 5 functions could not be run, so we count that too.
3. **A8 + A9: Go-Explore archive keyed by fingerprint, with lexicase parents.** The cleanest G2 test. Log per-round curves on near and far tasks, plus the B10 reuse check, so a one-time jump cannot pass as compounding.
- Quick side check: B1 (A* sort3, 30 min). It sets the invention bar that any learned guide must beat.
