# Research notes: big programs from wishes (web only, 2026-11-23)
Verified = I saw the arXiv page. Numbers I did not see are marked UNVERIFIED.

## 1. Tree / syntax diffusion
- Tree Diffusion (Kapur, Jenner, Russell; arXiv 2405.20519; ICLR 2025). VERIFIED.
  What: noise = small random subtree swaps on the syntax tree; a model learns to undo them (edit place + new piece), always grammar-legal. A value net guesses edit distance to the goal; beam search (beam 64, 5000 expansions) uses it. Runs the program after each edit (execution feedback), so it can debug.
  Size: trained on programs of at most 8 primitives, 512-token limit. Domains: 2D shapes (CSG2D) and TinySVG only. No variables, loops, strings.
  Number: beats CSGNet-style autoregressive + REPL Flow on nodes needed; exact % only in a figure I could not read (UNVERIFIED).
  Fit: no text, grammar-legal moves (good). But it is edit-based, and small. Not shown to scale to 26-40 nodes. Its "edit" move would need a kernel-check of each edit.
- DiffuCoder (arXiv 2506.20639). VERIFIED it exists. Text masked diffusion, 7B. Text output -> breaks our rule. Only useful idea: order of filling is free, not left-to-right.
- Syntax-aware diffusion code LM (arXiv 2508.01473): only saw abstract. Text. Does not fit.
- I found NO paper showing diffusion on trees beyond tiny programs. Honest gap.

## 2. Beating top-down commitment
- CrossBeam (arXiv 2203.10452). Bottom-up search: a net picks which already-built pieces to combine, sees run results. Shown on strings and logic; explores much less space than older search. Fits: pieces are checked by running; learned from data; no text. Size numbers UNVERIFIED.
- LambdaBeam (arXiv 2306.02049). CrossBeam plus lambdas/higher-order. DeepCoder-style list domain; beats neural, symbolic and LLM baselines (per abstract). Fits like CrossBeam.
- ExeDec (arXiv 2307.13883, ICLR 2024). Predicts the next sub-goal as an output value, step by step, using execution. Reports 2x-4x gain in compositional generalization vs Transformer. VERIFIED abstract; length curves UNVERIFIED. Fits well: this is close to our witness idea, but the sub-goal is a learned VALUE guess, not a derived rule. Compare to our PROSE witnesses.
- AbstractBeam (arXiv 2405.17514). Library learning + bottom-up beam; shortens programs so search is shallower. Says search growth with length is THE limit. Fits (library is learned from data).
- DreamCoder / Stitch / LILO (LILO arXiv 2310.19791, ICLR 2024). Learn reusable pieces from solved programs; a big program becomes a short program over big pieces. LILO beats DreamCoder on 3 domains (exact points UNVERIFIED; one third-party site says +33 on REGEX). LILO uses an LLM for names: skip that part. Stitch itself is non-neural, fast compression. Fits: data-driven, kernel can still check.
- Write-Execute-Assess (arXiv 1906.04604, older). Policy + value net + SMC search, runs partial programs. Value net helped there. Counter-point: Improved Tree Search / MCTS (arXiv 2303.07166) found a learned value gave NO gain. So value nets are not a sure win.
- Execution-guided ARC synthesis (arXiv 2507.15877, 2025). Tree search over instruction steps with execution. Only title-level read.
- Repair / draft-then-fix: older "Neural Program Synthesis with a Differentiable Fixer" (arXiv 2006.10924). Tree Diffusion is the modern form of repair. Little else solid found (UNVERIFIED gap).
- LLM PBE (Li and Ellis, arXiv 2406.08316, NeurIPS 2024): fine-tuned models are good in-distribution, weak out of distribution. Matches our finding: more data/size does not fix big programs.

## 3. Accuracy that does not fall with size
- Found no paper that claims this. Papers say the opposite: hierarchical neural program synthesis (arXiv 2303.06018) shows token-by-token accuracy falls fast with length; BUSTLE solves none over 40 tokens; Learned Garbage Collector (arXiv 1809.04682) says candidates grow exponentially with length. 
- Closest: methods that make length SHORT by abstraction (AbstractBeam, DreamCoder, Stitch) or split by sub-goal (ExeDec, hierarchical 2303.06018). I.e. flat accuracy comes from shrinking the problem, not from a better picker.

## Ranked: 3 ideas for a small CPU test
(All are proposals, untested.)

### 1. Library of big pieces (Stitch-style) -> the picker chooses from pieces
Why first: a 35-node program may be ~8 library pieces. Depth drops, so top-down commitment hurts less. Cheap, no GPU, uses our own solved small programs.
Build: take the built/checked programs (size<25). Find repeated sub-trees (Stitch or a simple frequent-subtree count). Add the top K (e.g. 30) as new single moves in the DSL, each kernel-checked once as a lemma. Re-run the same big-wish set with same picker budget.
Measure: % of size 26-40 wishes built, wrong count, time per wish. Also average node count of the solved programs in new vocabulary.
Pass line: built rises from 12-18% to at least 30% with 0 wrong, with the same time limit. If it stays under 20%, drop it.

### 2. Bottom-up fallback (CrossBeam-lite): build values from the leaves, join pieces
Why: it does not commit to the root idea. Pieces are checked by running them on the wish table; keep the ones whose outputs match part of the target (partial credit per row/field).
Build: on wishes where the top-down tree fails, run a small bottom-up enumerator (observational equivalence dedupe on the example inputs), scoring pieces by how close their output is to the target (a small learned score, or just match count first). No learned net in v0.
Measure: of the failed big wishes, how many does it solve in the same CPU budget; overlap with top-down successes.
Pass line: solves at least 15% of the wishes top-down failed on (so union above 30%), 0 wrong.

### 3. Sub-goal as a value (ExeDec) vs witness rule, plus "draft then repair" with the kernel
Part A (ExeDec): train a tiny model to predict, for a failing wish, the intermediate output table of the next step (one value per example), instead of picking the root idea. Check the sub-wish by solving it; the join is kernel-checked.
Part B (repair, the cheap diffusion form): when top-down gets stuck, keep the failed partial tree, mark the hole whose sub-wish is hardest (most examples unsatisfied), delete and re-propose ONLY that subtree (Tree-Diffusion-style edit, size of change < 2 pieces). Each edit is a kernel-legal move.
Measure: built % on big wishes; steps used; compare to restart-from-scratch with equal budget.
Pass line: repair gets at least 10 points more built than restart at equal budget, 0 wrong.

Order cost: 1 is easiest (days, no training), 2 next, 3 needs a small training run.
Warning from the papers: learned value guidance sometimes gives no gain (arXiv 2303.07166); test with and without the value score.
