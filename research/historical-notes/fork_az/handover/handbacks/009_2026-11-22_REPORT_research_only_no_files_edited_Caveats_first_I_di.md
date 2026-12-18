time: 2026-11-22T23:12:12.034Z
source: agent-a552ce4f9a140effb.jsonl
(helper output, saved verbatim; not owner text)

REPORT (research only; no files edited). Caveats first: I did NOT read VISION.md or COMBINED_ARCHITECTURE.md (only RESEARCH_NOTE.md), so "how it helps" is matched to the design as briefed. I did about 12 searches and read search summaries only, not full papers. Numbers marked (V) were in search text; "unverified" means I saw no figures. Some arXiv IDs in the 2026 range (26xx/27xx/26-09) came straight from search results; open them before trusting them.

TOPIC 1. Losing intent on rare inputs (examples/oracle specs)
1. Socrates (PLDI 2026) https://arxiv.org/html/2604.08792 . Asks the user multiple-choice questions about behaviour ("when input is X-like, output relates to input like Y") instead of labelling single inputs. (V) Older active-learning methods failed on up to 36% of benchmarks; Socrates solved all. Help: our wishes can be refined by questions about the OLD program, answered by running it. The old program is the oracle, so questions are free.
2. Distinguishing-input active learning (Tiwari et al., 2020) https://arxiv.org/pdf/2006.12638 and survey https://arxiv.org/pdf/1703.03539 . Pick inputs where two candidate programs differ; pick by information gain, cluster inputs. Help: after a split is kernel-checked, ask "find an input where the rebuilt part and old part differ". That is the standard fix for rare-input loss. Numbers: unverified.
3. Disproving Program Equivalence with LLMs (Allamanis, Yin 2025) https://arxiv.org/abs/2502.18473 . LLM guesses counterexamples; a plain run checks them; false ones are dropped. Numbers: unverified. Help: cheap counterexample proposer; the checker keeps it honest.
4. ExPairT-LLM (2025) https://arxiv.org/pdf/2511.10855 . Makes inputs, finds where candidates differ, ranks by pairwise tournament. Caution: it notes LLM-made outputs can be wrong, so outputs must come from the real old program. Numbers: unverified.
5. VERT (ASE 2025) https://arxiv.org/abs/2404.18852 . Compile old code to WebAssembly, lift to a correct-but-ugly Rust "oracle", check the LLM's readable Rust against it by property tests and bounded model checking. (V) With Claude-2: property-test pass 31% to 54%, model-check pass 1% to 42%. Weakness: small programs (about 36 lines for pointer-heavy). Help: same shape as ours (ugly exact oracle + clean rebuild). Shows bounded checks scale only to small pieces, so check per small wish.
6. IBM COBOL-to-Java test generation (2025) https://arxiv.org/pdf/2504.10548 . Symbolic execution makes test inputs for the old code, mocks outside calls. Numbers: unverified. Help: branch-covering inputs instead of random ones.

TOPIC 2. Neural-guided top-down / deductive synthesis
1. ExeDec (ICLR 2024 oral) https://arxiv.org/abs/2307.13883 . Model predicts the next execution subgoal (what the intermediate output should look like), then a second model writes that step. (V) Same as baseline on in-distribution; 2x to 4x better on new compositions. Help: closest match to "split a wish into smaller wishes". Test: does the split model generalise to new combinations of wishes.
2. REGISM (2025) https://arxiv.org/html/2503.08738v3 . Ablation: repeated execution-guided synthesis gives much of the gain, not the subgoal guidance. Help: warns us that our "learned split picker" may be less important than "run, look, retry". Include that baseline.
3. LambdaBeam (NeurIPS 2023) https://arxiv.org/abs/2306.02049 and CrossBeam (2022). Bottom-up search with a learned picker over values, with lambdas and loops. (V) Beats neural, symbolic and LLM baselines on integer-list tasks (exact numbers not seen). Help: bottom-up is a good partner for top-down: leaves of the wish tree can be filled by search.
4. NGDS (ICLR 2018) https://arxiv.org/abs/1804.01186 . Old but still the reference: deductive search (witness/inverse functions) plus a learned score. (V) 68% of tasks from ONE example vs 16-33% for neural-only, about 10x faster. Help: best proof that kernel-exact splits plus a learned chooser works. I found no newer work on LEARNING the witness functions (unverified; a gap we could own).

TOPIC 3. Parallel / diffusion generation with validity
1. Mercury Coder (2025) https://arxiv.org/abs/2506.17298 . Diffusion code model. (V) 1109 tok/s (Mini), 737 tok/s (Small) on H100, claimed up to 10x faster than speed-tuned autoregressive models at similar quality. Company-measured. Help: speed is real; but text-level.
2. Dream-Coder 7B (2025) https://arxiv.org/html/2509.01142v1 . (V) HumanEval 82.9 vs 86.6 for its autoregressive base (Qwen2.5-Coder-7B); LiveCodeBench 21.4%. Distilled d3LLM: 2.88 tokens per step at 79.7. Help: cost of going parallel is a few points.
3. Empirical study of diffusion LLMs for code https://arxiv.org/html/2509.11252v2 . Unverified details. Read before designing.
4. DINGO (NeurIPS 2025) https://arxiv.org/abs/2505.23061 . Exact constrained decoding (regular rules) for diffusion models by dynamic programming per block. (V) Up to +68 points over unconstrained on math/JSON. Limit: only optimal within a block.
5. CFG-constrained diffusion decoding (ETH, 2025) https://arxiv.org/abs/2508.10111 . Same for context-free grammars. Help: syntax validity for parallel fill-in, if we ever need text.
6. TWISTER (2026) https://arxiv.org/pdf/2609.35609 . Says step-by-step constraints distort the model's probabilities over valid paths. Help: a warning for our "check every split" idea in one parallel round. Our design avoids this by checking after each level, not inside a step.
7. Diffusion on Syntax Trees is already in RESEARCH_NOTE; I found no newer tree-level diffusion with numbers.

TOPIC 4. Whole-repo translation / migration
1. RustRepoTrans (2024-25) https://arxiv.org/abs/2411.13990 . 375 tasks. (V) Claude-3.5 pass@1 falls from 74.3% to 43.5% when repo context is needed; up to 94.8% of failures are compile errors for some LLMs.
2. CRUST-Bench (2025) https://arxiv.org/pdf/2504.15254 . 100 C repos to safe Rust with test-based checks. Best numbers not seen (unverified).
3. DepTrans (2026) https://arxiv.org/html/2604.02852 . Follows dependency order. (V) 145-instance benchmark; on 15 industrial projects it got 7 to a buildable state. Buildable, not equal behaviour. Help: translate in dependency order, matches our top-down tree.
4. Google int32-to-int64 migration (FSE 2025) https://arxiv.org/abs/2501.06972 . (V) 39 migrations, 74.45% of code changes by the LLM, about 50% less time, 595 changes, 93,574 edits. Works because each change is small and test-gated. Help: shows small checked steps scale.
5. Airbnb Enzyme to RTL: about 3,500 test files in 6 weeks vs 18 months estimated (company blog; no accuracy figure). RepoMod-Bench and RepoTransBench are already in the note.
Pattern: accuracy collapses with size when the model must hold the whole repo; it holds when each step is small and gated.

TOPIC 5. Taste separate from correctness
1. Themis (2026) https://arxiv.org/pdf/2605.00754 . Reward models, 600M to 32B, trained on preferences for readability, efficiency, security, apart from correctness. Numbers unverified. Help: separate taste judge as a small model.
2. GRPO with code-quality reward (2025) https://arxiv.org/abs/2506.02211 . (V) A quality-analyzer reward separate from the test reward kept test correctness and gave shorter code that human experts rated better.
3. Semantics vs readability (2025) https://arxiv.org/pdf/2511.19130 . (V) Readability does not track correctness; neat code can be wrong. Help: confirms taste must never be allowed to overrule the kernel.
4. MetaLint (2025) https://arxiv.org/abs/2507.11687 . Idiom checks learned from linter-like rules. Details unverified.
5. SACTOR (2025) https://arxiv.org/abs/2503.12511 . Idiomatic C-to-Rust with static analysis plus an FFI check. Unverified numbers.

TOP 5 TESTS FOR THE TOY WORLD (ranked)
1. Distinguishing-input loop. After each checked split, search for an input where old program and rebuilt part differ (edge values, branch-covering, plus a small model that proposes). Design: plant 20 rare-input bugs in toy rebuilds; measure how many the loop finds vs random testing at equal run budget.
2. Run-and-retry baseline vs learned split picker (REGISM warning). Design: same toy tasks, three systems: learned picker, random picker + execution feedback, picker with no feedback; compare solved rate at equal budget.
3. ExeDec-style compositional generalisation. Design: train the split model on wish combos up to depth N, test on unseen combos of the same wishes; compare with a no-subgoal model (expect 2x to 4x gap, per ExeDec).
4. Questions to the oracle instead of examples (Socrates style). Design: give wishes only as a few examples; let the system ask "does property P hold on all inputs?" answered by running the old program; count how many ambiguous wishes get fixed with at most 5 questions vs 5 random examples.
5. Size curve with level-by-level checking. Design: rebuild toy repos of 10, 100, 1,000, 10,000 moves with (a) whole-view and (b) zoom tree + gate each level; plot accuracy against size and compare to the RepoMod-Bench drop (91% to 15%); add a separate taste score trained apart, and confirm it never changes a pass/fail.
