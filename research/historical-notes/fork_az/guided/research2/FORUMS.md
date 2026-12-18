# FORUMS.md: popular and practical sources (2026-12-11)

Scope: blogs, forums, talks and podcasts, plus the papers they point to. Web search and fetch only. No code was run.
Gaps: (1) new moves, (2) self-improvement that keeps growing, (3) intuition that transfers, (4) real code.
Every test idea below is a PROPOSAL. None has been tested.
Honesty note: I could not open most HN, Reddit and YouTube pages directly. Search found the papers and blogs those threads point to. Where a forum detail is only reported second-hand, I say so.

---

## A. Sorting and search tricks (our lab domain)

### 1. AlphaDev's sort3 "win" was one deleted mov
- Source: DeepMind blog https://deepmind.google/blog/alphadev-discovers-faster-sorting-algorithms/ ; Justine Tunney's teardown https://justine.lol/sorting ; HN critique (user orlp) as reported by https://analyticsindiamag.com/alphadev-isnt-as-big-as-it-seems/
- Fact: The famous sort3 gain was removing one useless register move. The headline 70% applies to tiny lists. On big lists it was about 1.7%.
- Why it helps: The "new move" was a *deletion* found by exact checking at the instruction level. A cheap "try deleting each step, re-check" move covers much of this.
- PROPOSAL (15 min): Add a "delete one step + re-verify" move to our move set. Count how many lab programs get shorter.

### 2. Plain enumeration beat AlphaDev on a laptop
- Source: Ullrich & Hack, "Synthesis of Sorting Kernels" https://compilers.cs.uni-saarland.de/papers/ullrich_sorting_kernels.pdf ; "Shorter and faster than Sort3AlphaDev" https://arxiv.org/pdf/2307.14503 ; code https://github.com/NeuralCoder3/stoke-sort
- Fact: A* search with smart pruning found all optimal sort kernels for 3 to 5 items. About 100x less search time than AlphaDev, on a normal notebook.
- Why it helps: A good *exact* search plus pruning can beat a learned guide. Our guide should spend effort only where search is too big.
- PROPOSAL (30 min): Run our guide vs plain A* (cost = steps so far + lower bound) on sort3/sort4. If A* wins, the guide is only needed above size 4.

### 3. STOKE: random search with a "how wrong" score
- Source: Morning Paper summary https://blog.acolyer.org/2017/03/30/stochastic-program-optimization/ ; paper https://arxiv.org/abs/1211.0557
- Fact: STOKE makes random edits to assembly and keeps them by a score of (how wrong on tests) + (how slow). It accepts some worse programs on purpose (MCMC). It walks through broken programs to reach better ones.
- Why it helps: Gaps 1 and 2. Allowing temporary wrongness lets search cross "valleys". Our exact checker only says yes/no; a graded "how many tests fail" score gives a slope.
- PROPOSAL (20 min): Give the checker a graded score (fraction of test inputs passed). Let search accept a worse step with small chance. Compare solved count vs strict yes/no.

### 4. vqsort: quicksort + vector sorting network at the bottom
- Source: Google Open Source blog https://opensource.googleblog.com/2022/06/Vectorized%20and%20performance%20portable%20Quicksort.html ; paper https://arxiv.org/abs/2205.05982
- Fact: About 10x faster than std::sort. Small pieces (up to 256 keys) are sorted by a fixed sorting network in a few hundred cycles.
- Why it helps: The best real sorts are a *composition*: a general splitter on top, a fixed branch-free network at the bottom. Good shape for our sub-contracts.
- PROPOSAL (15 min): Add a sub-contract "sort a block of size k by a fixed network" and a "cut-off size" move. See if the system ever picks a hybrid.

### 5. NumPy got 10-17x faster sort from Intel's AVX-512 library
- Source: Phoronix https://www.phoronix.com/news/Intel-x86-simd-sort-2.0 ; repo https://github.com/intel/x86-simd-sort
- Fact: NumPy's sort, argsort and partition now use this. Gains are 10x for float64, about 17x for 16-bit ints.
- Why it helps: Gap 4. A real project accepted a drop-in faster kernel because the contract (same output) was easy to check.
- PROPOSAL (15 min): Pick one sort call in a real Python repo, swap to our best kernel, check same output on random inputs. A first "real code" smoke test.

### 6. pdqsort: branchless partition via "write the result, then move"
- Source: https://github.com/orlp/pdqsort ; BlockQuicksort paper https://arxiv.org/abs/1604.06697
- Fact: Compare items to the pivot and store the 0/1 results in a buffer first. Then move items in a second pass. No branch depends on a comparison. Big speedups for numbers.
- Why it helps: Gap 1. "Split one loop into compute-flags + use-flags" is a reusable new move, not specific to sorting.
- PROPOSAL (20 min): Add a "split loop into two passes over a flag array" rewrite. Test if it gets used on partition and filter tasks.

### 7. Rust's new std sorts (ipnsort, driftsort, glidesort)
- Source: write-ups https://github.com/Voultapher/sort-research-rs ; glidesort https://github.com/orlp/glidesort
- Fact: Rust's std sort was replaced by these. The authors say ipnsort has "no novel algorithmic parts". Gains came from careful combination and branch-free merges.
- Why it helps: Gaps 1 and 4. Most real wins are new *combinations* of known moves. A library of good parts plus combining may be enough.
- PROPOSAL (15 min): Count how many of our best found programs are just new combinations of existing library parts. If most are, focus on combination, not new primitives.

### 8. Branchless binary search and the Eytzinger layout
- Source: Algorithmica https://en.algorithmica.org/hpc/data-structures/binary-search/ and https://en.algorithmica.org/hpc/data-structures/s-tree/ ; Khuong & Morin https://arxiv.org/abs/1509.05053
- Fact: Changing the *data layout* (breadth-first order) makes search up to 6-8x faster than std::lower_bound on big arrays. The code barely changes.
- Why it helps: Gap 1. A whole class of moves we may not have: change the data, not the code.
- PROPOSAL (20 min): Add a "re-lay-out the array" move for our search tasks. Measure steps or cache misses on our machine model.

### 9. Sorting networks: SAT solvers proved optimal depth
- Source: https://arxiv.org/abs/1412.5302 ; https://arxiv.org/abs/1310.6271
- Fact: An off-the-shelf SAT solver proved optimal depth 8 for 11 and 12 inputs. A trick: first fix the first layer (symmetry), which shrinks the search hugely.
- Why it helps: The exact checker can also prove "no better exists". Then search knows when to stop. Symmetry breaking is a cheap pruning win.
- PROPOSAL (20 min): In our sort search, fix the first step up to symmetry. Measure search-node count before and after.

---

## B. Superoptimizers and e-graphs (finding new moves)

### 10. Souper found about 7,000 missed LLVM optimizations
- Source: Regehr blog https://blog.regehr.org/archives/1146 ; paper https://arxiv.org/abs/1711.04422
- Fact: Souper takes small pieces of real compiled code and asks a solver for a shorter equal one. Example find: LLVM missed that "x times an even number is never odd".
- Why it helps: Gaps 1 and 4. Harvest small pieces from real code, find better versions with an exact check, turn them into rules. A no-LLM path to new moves on real code.
- PROPOSAL (30 min): Take 50 small expressions from our lab programs. Brute-force any shorter equal expression up to size 4. Each find is a candidate new rewrite rule.

### 11. Hydra turns one specific find into a general rule
- Source: https://users.cs.utah.edu/~regehr/generalization-oopsla24.pdf
- Fact: Hydra generalized 75% of missed optimizations posted in the LLVM issue tracker. It turns fixed numbers into symbols, finds a side condition, and every result is formally verified.
- Why it helps: Gap 2. A one-off find is a single jump. A generalized rule applies everywhere. This is exactly "compounding".
- PROPOSAL (25 min): For each specific improvement our system finds, try replacing constants with variables and re-verify. Count how many become general rules usable on other tasks.

### 12. Ruler: e-graphs that *invent* rewrite rules
- Source: https://github.com/uwplse/ruler ; paper https://arxiv.org/abs/2108.10436
- Fact: Ruler enumerates small terms, groups equal ones (checked on sample inputs, then proven), and keeps a small, non-overlapping rule set. Its rules could replace expert-written rules in the Herbie tool.
- Why it helps: Gap 1, directly. A recipe for growing our move set with no human and no LLM.
- PROPOSAL (30 min): Enumerate all terms up to size 3 over our list primitives. Group by output on 20 random inputs. Each equal pair is a candidate rule. Check them with our exact checker.

### 13. Cranelift uses e-graphs in production (Wasmtime)
- Source: Chris Fallin blog https://www.cfallin.org/blog/2026/04/09/aegraph ; slides https://cfallin.org/pubs/egraphs2023_aegraphs_slides.pdf
- Fact: A real compiler that runs untrusted WebAssembly uses an "acyclic e-graph". It removes the "which pass runs first" problem. Simpler and cheaper than full e-graphs.
- Why it helps: Gap 4. Proof that e-graph rewriting is safe and fast enough for real use. Their trick: apply rules once, eagerly, no full saturation loop.
- PROPOSAL (20 min): Keep all equal forms of a program in one shared store instead of choosing one rewrite at a time. Then pick the cheapest at the end. Compare result quality.

### 14. Herbie: e-graphs to fix float math, with thousands of users
- Source: https://fpbench.cs.washington.edu/doc/1.5/tutorial.html ; egglog paper https://arxiv.org/abs/2304.04332
- Fact: Herbie rewrites float formulas to be more accurate. Its hand rules were *unsound* and caused real bugs, later fixed with egglog analyses.
- Why it helps: Warning for gap 1. Invented rules must be re-checked by the exact checker every time. Never trust a rule set.
- PROPOSAL (15 min): Audit: re-check every rule in our current move set on 1,000 random inputs plus edge cases (empty list, duplicates, negatives).

---

## C. Program repair and genetic improvement without LLMs (real code)

### 15. Genetic improvement made MiniSAT up to 2x faster
- Source: https://discovery-pp.ucl.ac.uk/10097404/1/blot_eurogp_2020.pdf ; https://discovery.ucl.ac.uk/id/eprint/1419638/1/Petke_2014_EuroGP.pdf
- Fact: GI copies, deletes and swaps lines in a real, expert-tuned C++ SAT solver. It got up to 2x faster on new problems of the same kind. Simple local search did about as well as fancy GP.
- Why it helps: Gap 4. Real projects can be improved with only line-level edits plus tests. Also: plain first-improvement local search is a strong baseline.
- PROPOSAL (30 min): On one small real Python file with tests, do line delete/copy/swap edits, keep only test-passing faster ones. Report kept edits.

### 16. GenProg: 55 of 105 bugs fixed for about $8 each, but many fixes were fake
- Source: https://web.eecs.umich.edu/%7Eweimerw/p/weimer-icse2012-genprog-preprint.pdf ; overfitting discussion https://wikipedia.com/wiki/Automatic_bug_fixing
- Fact: Later study: 104 of 110 "passing" GenProg patches were overfitting (they passed weak tests but were wrong).
- Why it helps: Gap 4 warning. With weak tests, search finds cheats. Our exact checker is the real defense; on real code we need strong contracts.
- PROPOSAL (15 min): Take 10 of our solved tasks. Re-check each found program with only 3 tests vs full checker. Count how many "3-test passers" are wrong.

### 17. Prophet: learn what correct patches look like, then rank
- Source: http://people.csail.mit.edu/rinard/paper/popl16.pdf
- Fact: A small log-linear model learned from past human fixes ranks candidate patches. It fixed 15 of 69 real bugs vs 11 for hand rules. Features are about the code shape, not the project, so it transfers across projects.
- Why it helps: Gap 3. A tiny guide trained on simple, project-independent features can transfer.
- PROPOSAL (25 min): Train our guide on "edit-kind + local context" features only (no task ids). Test on an unseen task family. Compare to current guide.

### 18. Getafix (Meta): learns fix patterns by anti-unification
- Source: https://engineering.fb.com/2018/11/06/developer-tools/getafix-how-facebook-tools-learn-to-fix-bugs/ ; https://arxiv.org/abs/1902.06111
- Fact: Getafix takes many before/after fixes and finds the common pattern with "holes". It builds a tree from specific to general patterns. Deployed at Meta for null bugs.
- Why it helps: Gaps 1 and 2. A no-LLM way to turn many successful edits into a reusable move with holes.
- PROPOSAL (30 min): Collect our successful rewrite steps. Anti-unify pairs (find the common tree, put holes where they differ). Each pattern that appears 3+ times becomes a new move.

### 19. Sapienz: search-based testing in production at Meta
- Source: https://engineering.fb.com/2018/05/02/developer-tools/sapienz-intelligent-automated-software-testing-at-scale/
- Fact: Since 2017, search finds short crashing input sequences in the Android app. It optimizes three goals at once: short, high coverage, finds crashes.
- Why it helps: Gap 4. A checker that searches for counterexamples (not just runs fixed tests) is practical at scale.
- PROPOSAL (20 min): Add a small "counterexample hunter" that mutates inputs to break each found program. Feed breaks back as new tests.

### 20. Coccinelle: semantic patches in the Linux kernel
- Source: https://coccinelle.lip6.fr/impact_linux.html ; LWN https://lwn.net/Articles/698724
- Fact: Patch-shaped rewrite rules, written by people, have made over 6,000 kernel commits. 59 rules live inside the kernel tree.
- Why it helps: Gap 4. Real projects accept rule-based rewriting when rules look like patches. Our learned moves could be printed in this form for humans to read.
- PROPOSAL (15 min): Print 5 of our learned moves as "- old / + new" patch rules. Check if a human can read them.

---

## D. Tiny models that reason (intuition)

### 21. TRM: 7M parameters, 45% on ARC-AGI-1
- Source: https://arxiv.org/abs/2510.04871 ; ARC Prize report https://arxiv.org/abs/2601.10904
- Fact: One 2-layer net, applied again and again. It updates a hidden "scratch" state, then the answer, up to 16 times. Beats many big LLMs on ARC. Adding layers made it worse (overfit).
- Why it helps: Gap 3. A small guide that *revises its own guess several times* can beat a bigger one-shot guide.
- PROPOSAL (30 min): Let our guide score a step, then re-score with its own last score and the checker's feedback as extra input, 3 rounds. Compare pick accuracy vs one shot.

### 22. HRM's real secret was the outer "refine again" loop
- Source: ARC Prize analysis https://arcprize.org/blog/hrm-analysis
- Fact: The fancy two-level design gave little. A plain transformer did about as well. The main gain came from the loop: predict, ask "am I done?", refine again. Also from training on the test tasks' examples.
- Why it helps: Gaps 2 and 3. Don't build fancy guide shapes. Build the loop.
- PROPOSAL (15 min): Ablation. Swap our guide for a plain small model but keep the loop. If results hold, the loop is what matters.

### 23. CompressARC: 76K parameters, no pretraining, 20% on ARC-AGI-1
- Source: blog https://iliao2345.github.io/blog_posts/arc_agi_without_pretraining/arc_agi_without_pretraining.html ; https://arxiv.org/abs/2512.06104
- Fact: Trains a fresh tiny net per puzzle, only on that puzzle, to make the shortest description. About 20 minutes per puzzle on one gaming GPU.
- Why it helps: Gap 3. "Shortest description" is a task-free score. It works on new tasks with no prior data.
- PROPOSAL (20 min): Add a tie-break: among programs that pass, prefer the shortest (fewest nodes). Check if shorter programs transfer better to bigger inputs.

### 24. ARC Prize 2025: "refinement loops" are the winning pattern
- Source: https://arcprize.org/blog/arc-prize-2025-results-analysis
- Fact: Top entries all loop: generate many candidates, score against examples, refine, repeat. Winner (NVARC) 24% on ARC-AGI-2 at $0.20 per task. Test-time training is where task learning happens.
- Why it helps: Gap 3. Training the guide a little *on the new task itself* (test-time training) is the standard way to transfer.
- PROPOSAL (25 min): On a new task, first solve the easy sizes, then fine-tune the guide for a few steps on those solutions, then try the hard size. Compare to no fine-tune.

### 25. icecuber (ARC 2020 Kaggle top): plain brute force over a DSL
- Source: discussed in https://arxiv.org/abs/2112.00848 and https://arxiv.org/abs/2210.09880
- Fact: Brute-force search over hand-written grid functions, built as a graph of transformations, got about 20% on the hidden ARC test. No learning at all. (Sources disagree if it was 1st.)
- Why it helps: Baseline reality check. A good move set plus brute force is a strong floor. The guide must beat this.
- PROPOSAL (15 min): Run pure breadth-first search with our current move set and a fixed time budget. Report solved count next to the guided version.

---

## E. Self-improvement that keeps growing (open-endedness)

### 26. DreamCoder and Stitch: libraries that grow
- Source: https://arxiv.org/abs/2006.08381 ; Stitch https://arxiv.org/abs/2211.16605
- Fact: DreamCoder loops: solve tasks, find repeated pieces in solutions, add them as new library functions, retrain the guide. New functions are built from old ones, so the library deepens. Stitch does the "find repeated pieces" step 1,000-10,000x faster.
- Why it helps: Gaps 1 and 2. This is the textbook recipe for compounding. One jump then flat often means no new library entries are being added between rounds.
- PROPOSAL (30 min): After each round, find the most common subtree in all solutions (size 3+) and add it as one new move. Run 5 rounds. Plot solved count per round. Flat vs rising tells us if this is the missing piece.

### 27. Absolute Zero: one model proposes tasks and solves them
- Source: https://arxiv.org/abs/2505.03335
- Fact: The proposer gets reward 1 minus solve rate, and 0 if the solver always fails. So it is paid for tasks that are hard but still solvable. Tasks come in 3 kinds: given program+input find output; given program+output find input; given examples find program. A code runner checks all.
- Why it helps: Gap 2 (new tasks keep coming at the right difficulty) and gap 3 (running code as practice, which matches our "running beats reading" finding).
- PROPOSAL (25 min): Make the system propose new list tasks by mutating old ones. Keep only tasks it solves 20-80% of the time. Train on those. Check if the "one jump then flat" curve keeps rising.

### 28. Darwin Gödel Machine: keep an archive, not just the best
- Source: Sakana blog https://sakana.ai/dgm/ ; https://arxiv.org/abs/2505.22954
- Fact: Keeps all past agent versions. The best final agent's family line passed through weaker versions. Removing the archive (keeping only the best) did worse. (It uses an LLM; the archive idea does not need one.)
- Why it helps: Gap 2. "One jump then flat" is a classic sign of greedy keep-only-best.
- PROPOSAL (20 min): Keep top-10 *different* programs per task instead of one best. Restart search from random archive members. Compare rounds-to-flat.

### 29. POET and Go-Explore: stepping stones
- Source: Uber AI blog https://www.uber.com/us/en/blog/poet-open-ended-deep-learning/
- Fact: POET grows a set of environments with paired agents. It regularly tries each agent on other environments, because a solver from one task is often the key to another.
- Why it helps: Gaps 2 and 3. Cheap transfer test: try every solved program as a starting point for every unsolved task.
- PROPOSAL (15 min): For each unsolved task, start search from each solved task's program. Count new solves.

### 30. Kenneth Stanley: "Why Greatness Cannot Be Planned"
- Source: MLST episode #038 https://metacast.app/podcast/machine-learning-street-talk-mlst/MGAGpUxs/038---professor-kenneth-stanley---why-greatness-cannot-be-planned/CmuEojmE
- Fact: Main idea: chasing one score can block you from reaching it. Novelty (doing new things) finds stepping stones.
- Why it helps: Gap 2. Add a novelty bonus so the system explores new kinds of programs, not just better scores.
- PROPOSAL (20 min): Add a bonus for programs whose output pattern on test inputs is new (never seen before). Compare how many distinct working programs we find.

### 31. FunSearch: evolve only the small key function
- Source: https://www.nature.com/articles/s41586-023-06924-6 ; https://en.wikipedia.org/wiki/FunSearch
- Fact: Keep a fixed skeleton (e.g. greedy loop). Evolve only the small "priority" function. Use islands; periodically kill the worst half of islands and reseed. (LLM inside; the skeleton and island tricks do not need one.)
- Why it helps: Gaps 1 and 2. Smaller search space for new moves; islands keep diversity.
- PROPOSAL (20 min): Fix a sort skeleton, search only the comparison/selection part. Run 4 islands with reseeding. Compare to one population.

### 32. Karpathy's autoresearch: keep or reset, overnight
- Source: https://www.datacamp.com/tutorial/guide-to-autoresearch ; https://thenewstack.io/?p=22817055
- Fact: Agent edits, trains 5 min, keeps change if score improves, else git reset. About 700 tries over 2 days gave about 20 kept changes that stacked. Rule: a tiny gain that adds ugly complexity is not kept. Critics: mostly tuning, not new ideas.
- Why it helps: Gap 2. Stacking needs a simplicity rule, or clutter blocks later gains. Also a warning: keep/reset loops mostly find tweaks.
- PROPOSAL (15 min): Add a size penalty to our keep rule (gain must beat X per added node). See if more rounds keep stacking.

---

## F. Useful background talks

### 33. Lilian Weng, "Why We Think"
- Source: https://lilianweng.github.io/posts/2025-05-01-thinking/
- Fact: Two ways to spend thinking time: many tries in parallel, or revise one try step by step. Easy problems prefer revise; hard ones a mix (from Snell et al.).
- Why it helps: Gap 3. Pick sampling vs revising per task difficulty.
- PROPOSAL (20 min): Split budget: N parallel searches vs 1 search with N revisions. Compare on easy vs hard tasks.

### 34. Sasha Rush, "Speculations on Test-Time Scaling"
- Source: slides https://srush.github.io/awesome-o1/o1-tutorial.pdf ; talk https://simons.berkeley.edu/events/speculations-test-time-scaling-richard-m-karp-distinguished-lecture
- Fact: Frames reasoning as search plus a learned verifier that scores *steps*, not just final answers.
- Why it helps: Gap 3. Our sub-contract checks are already step scores. Training the guide on step results (not just task success) gives far more signal.
- PROPOSAL (15 min): Count training signals: per-task success vs per-sub-contract pass. If the guide uses only task success, switch to sub-contract labels.

---

## Not found (honest)
- No relevant Cloudflare or Jane Street blog posts on these topics. Jane Street has a compiler podcast (Signals & Threads ep. 4, https://signalsandthreads.com/compiler-optimization/), nothing on synthesis.
- Could not reach the actual HN/Reddit threads or YouTube transcripts (Two Minute Papers, Yannic Kilcher, Computerphile, Better Stack). Only second-hand reports.

---

## Top 5 most promising (ranked)

1. **Library growth each round (#26 DreamCoder/Stitch, with #18 Getafix holes and #11 Hydra generalize).** Most direct fix for "one jump then flat" (gap 2) and also gives new moves (gap 1). Test: add the most common solution subtree as a new move each round, plot 5 rounds.
2. **Self-proposed tasks at the right difficulty (#27 Absolute Zero).** Keeps fresh practice coming. Matches "running code beats reading code" (gap 3). Test: mutate tasks, keep those solved 20-80%.
3. **Rule invention by enumerate-and-group (#12 Ruler, #10 Souper).** A no-LLM, exact-checked way to invent moves (gap 1). Test: enumerate size-3 terms, group by outputs, verify pairs.
4. **Refine loop + test-time training for the guide (#22 HRM analysis, #21 TRM, #24 ARC Prize).** The evidence says the loop matters more than the model shape (gap 3). Test: 3-round re-scoring and a quick per-task fine-tune on easy sizes.
5. **Archive and stepping stones, not keep-best (#28 DGM, #29 POET).** Cheap to add and directly attacks flat curves (gap 2). Test: top-10 diverse archive, and start unsolved tasks from every solved program.

Also keep two baselines in every test: plain A* or brute force (#2, #25), and a weak-test check for fake solutions (#16).
