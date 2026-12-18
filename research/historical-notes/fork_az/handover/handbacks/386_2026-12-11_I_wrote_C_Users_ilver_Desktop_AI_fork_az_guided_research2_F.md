time: 2026-12-11T10:31:25.856Z
source: agent-a6254f0c2ef9c19e2.jsonl
(helper output, saved verbatim; not owner text)

I wrote C:\Users\ilver\Desktop\AI\fork_az\guided\research2\FORUMS.md. It has 34 entries in six groups: sort/search tricks, superoptimizers and e-graphs, repair and genetic improvement without LLMs, tiny reasoning models, open-endedness, and two background talks. Each entry has a link, a plain fact, why it might help our gaps, and a 15-30 min test marked PROPOSAL. None of the tests has been run.

**Limit on sources:** I could not open the actual Hacker News or Reddit threads, or any YouTube transcripts. What I have from those is second-hand, through articles that quote them, and the file says so. Most facts come from the blogs and papers those threads point to. I found nothing relevant from Cloudflare. From Jane Street I found only a compiler podcast.

**Top 5, ranked:**
1. **Grow a library of moves each round** (DreamCoder and Stitch, plus Getafix pattern-matching and Hydra rule-generalizing). This is the standard fix for "one jump, then flat" (gap 2), and it also creates new moves (gap 1). Test: each round, add the most common subtree in all solutions as a new move, run 5 rounds and plot how many tasks get solved.
2. **Let the system make its own tasks, at the right difficulty** (Absolute Zero). The task-maker is paid 1 minus the solve rate, and 0 if the task is never solved. Its tasks also mean running code (predict output, find input, find program), which fits our "running beats reading" result (gap 3). Test: make new tasks by changing old ones, and keep only those solved 20-80% of the time.
3. **Invent rules by listing small terms and grouping equal ones** (Ruler, Souper). This needs no LLM, and our exact checker verifies every new move (gap 1). Souper found about 7,000 missed LLVM optimizations this way.
4. **The refine loop matters more than the model's shape** (ARC Prize's HRM analysis, TRM at 7M parameters, ARC Prize 2025 results). In the HRM analysis, a plain transformer did about as well; the "predict, check, refine again" loop and training on the task itself drove the score (gap 3). Test: let the guide re-score its pick 3 times, and fine-tune it quickly on the easy sizes of a new task.
5. **Keep an archive, not just the best** (Darwin Gödel Machine, POET). The DGM's best final agent came from a line that passed through weaker versions. Test: keep the top 10 different programs per task, and start unsolved tasks from every solved program.

**Surprising facts:**
- AlphaDev's famous sort3 gain was one deleted useless instruction. Plain A* search later found all optimal sort kernels for 3 to 5 items, using about 100 times less search time, on a laptop.
- 104 of 110 "passing" GenProg patches were fake: they passed weak tests but were wrong. On real code, weak tests invite cheating.
- Herbie's hand-written rewrite rules were unsound and caused real bugs. Any rule we invent must be re-checked by the exact checker.
- Changing only the array layout (Eytzinger order) makes binary search up to 6-8 times faster on big arrays. That is a kind of move we may not have yet.

Every test should also be run against two baselines: plain A* or brute-force search, and a check with only 3 tests to catch fake solutions.
