# RESEARCH NOTE 2 (2026-11-23, overnight helper, search summaries only)

Caveats from the helper: about 12 web searches, search summaries only (not full papers). (V) = number seen in search text. Some 2026 arXiv IDs came straight from search results: OPEN THEM BEFORE TRUSTING. Not a survey.

## 1. Losing intent on rare inputs
- Socrates (PLDI 2026) https://arxiv.org/html/2604.08792 : asks multiple-choice questions about behaviour instead of single labels; (V) older active learning failed on up to 36% of benchmarks, Socrates solved all. For us: the old program answers questions for free.
- Distinguishing-input active learning (Tiwari et al. 2020) https://arxiv.org/pdf/2006.12638 ; survey https://arxiv.org/pdf/1703.03539 : ask where candidates differ, by information gain.
- Disproving Program Equivalence with LLMs (Allamanis, Yin 2025) https://arxiv.org/abs/2502.18473 : model guesses counterexamples, a run checks them.
- ExPairT-LLM (2025) https://arxiv.org/pdf/2511.10855 : inputs where candidates differ, pairwise tournament; outputs must come from the real program.
- VERT (ASE 2025) https://arxiv.org/abs/2404.18852 : ugly exact oracle (Wasm -> Rust) + clean rebuild checked by property tests and bounded model checking; (V) with Claude-2 property-test pass 31% -> 54%, model-check pass 1% -> 42%; small programs only. Same shape as ours.
- IBM COBOL-to-Java test generation (2025) https://arxiv.org/pdf/2504.10548 : symbolic execution for branch-covering inputs, mocks outside calls.

## 2. Neural-guided top-down / deductive synthesis
- ExeDec (ICLR 2024) https://arxiv.org/abs/2307.13883 : predicts execution subgoals (= split a wish); (V) 2-4x better on new compositions.
- REGISM (2025) https://arxiv.org/html/2503.08738v3 : WARNING: repeated execution-guided retry gives much of the gain, not the subgoal guidance. We must compare our learned picker against run-and-retry.
- LambdaBeam (NeurIPS 2023) https://arxiv.org/abs/2306.02049 , CrossBeam (2022): learned bottom-up search with lambdas; partner for filling leaves.
- NGDS (ICLR 2018) https://arxiv.org/abs/1804.01186 : witness functions + learned score; (V) 68% of tasks from one example vs 16-33% neural-only, about 10x faster. No newer work found on LEARNING witness functions (possible gap; unverified).

## 3. Parallel / diffusion generation with validity
- Mercury Coder (2025) https://arxiv.org/abs/2506.17298 : (V) 1109 / 737 tok/s on H100, up to 10x faster than speed-tuned autoregressive (company-measured). Text-level.
- Dream-Coder 7B (2025) https://arxiv.org/html/2509.01142v1 : (V) HumanEval 82.9 vs 86.6 for its autoregressive base; parallel costs a few points.
- Empirical study of diffusion LLMs for code https://arxiv.org/html/2509.11252v2 (details unverified).
- DINGO (NeurIPS 2025) https://arxiv.org/abs/2505.23061 : exact regular-constraint decoding for diffusion; (V) up to +68 points on math/JSON.
- CFG-constrained diffusion decoding (ETH 2025) https://arxiv.org/abs/2508.10111 .
- TWISTER (2026) https://arxiv.org/pdf/2609.35609 : step-wise constraints distort probabilities over valid paths (warning; we check after each level, not inside a step). ID unverified.

## 4. Whole-repo translation / migration
- RustRepoTrans (2024-25) https://arxiv.org/abs/2411.13990 : (V) Claude-3.5 pass@1 74.3% -> 43.5% when repo context is needed; up to 94.8% of failures are compile errors.
- CRUST-Bench (2025) https://arxiv.org/pdf/2504.15254 : 100 C repos to safe Rust (numbers unverified).
- DepTrans (2026) https://arxiv.org/html/2604.02852 : dependency order; (V) 7 of 15 industrial projects buildable (buildable, not equal behaviour).
- Google int32->int64 migration (FSE 2025) https://arxiv.org/abs/2501.06972 : (V) 39 migrations, 74.45% of changes by the LLM, about 50% less time; works because each change is small and test-gated.
- Pattern: accuracy collapses with size when the model must hold the whole repo; holds when each step is small and gated.

## 5. Taste separate from correctness
- Themis (2026) https://arxiv.org/pdf/2605.00754 : quality reward models 600M-32B (unverified).
- GRPO with code-quality reward (2025) https://arxiv.org/abs/2506.02211 : (V) separate quality reward kept correctness, shorter code rated better.
- Semantics vs readability (2025) https://arxiv.org/pdf/2511.19130 : (V) readability does not track correctness: taste must never overrule the kernel.
- MetaLint (2025) https://arxiv.org/abs/2507.11687 ; SACTOR (2025) https://arxiv.org/abs/2503.12511 (unverified).

## Helper's ranked test ideas
1. Distinguishing-input loop vs random testing at equal budget (covered by core1_fix / core1_fix2).
2. Run-and-retry baseline vs learned split picker (REGISM warning). -> test splitter_vs_retry
3. ExeDec-style compositional generalisation of the split model.
4. Oracle questions about properties (Socrates style) vs random examples.
5. Size curve: rebuild toy repos of 10 to 10,000 moves; accuracy vs size (compare RepoMod-Bench 91% -> 15%); taste score never changes pass/fail. -> test sizecurve
