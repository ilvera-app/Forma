# MODEL2: which kind of model for which job (2026-12-07/08). Plain report.
Pass lines first: PASS_LINES.md. Catalogue: CATALOGUE.md. Raw outputs: t1_all.txt, t2_out.txt, t3_out.txt, t_rul_out.txt, t3b_out.txt, t4_out.txt.
Machine: CPU only, Idle priority, 2 processes. Downloaded 2.8 GB (UniXcoder, GraphCodeBERT, Qwen3-Embedding-0.6B, SmolLM2-360M); GraphCodeBERT and SmolLM2 deleted unused. Qwen2.5-Coder-0.5B was already on disk (tp1). The PC was busy with other jobs, so my speeds are slow numbers.

## Verdict in one line
One role clearly works: SAME-MEANING RETRIEVAL with a code embedding model (beats words and behaviour, and adds on top of them). Taste and bug judging: NO model signal that beats "shorter" / "longer". The tiny tree model works for "will the engine solve it".

## Results per role
### 1. Same-meaning retrieval (183 questions, 45 groups). My re-run reproduces the old numbers (raw 0.346, words 0.329).
| arm | MRR | vs words (95%) | vs raw+words fusion (95%) |
|---|---|---|---|
| random vectors (control) | 0.007 | | |
| raw behaviour | 0.346 | +0.016 (-0.09..+0.13) | -0.104 |
| words | 0.329 | 0 | -0.120 |
| raw + words (strong simple baseline) | 0.449 | +0.120 | 0 |
| UniXcoder alone (mean pool) | 0.453 | +0.124 (+0.06..+0.19) PASS | +0.004 (not better than raw+words) |
| Qwen3-Embedding-0.6B, last-token pool (its official way) | 0.527 | +0.198 (+0.13..+0.27) PASS | +0.078 (-0.01..+0.17) |
| Qwen3-Embedding-0.6B, mean pool | 0.446 | +0.117 PASS | -0.003 |
| FUSION raw+words+UniXcoder | 0.503 | | +0.054 (+0.02..+0.09) PASS |
| FUSION raw+words+Qwen3 last | 0.514 | | +0.065 (+0.035..+0.097) PASS |
| FUSION raw+Qwen3 last (centred, post-hoc) | 0.534-0.544 | | +0.085..+0.095 |
- T1a PASS and T1b PASS for both. Control passes (random 0.007).
- Honest notes: "last-token" and "centred" were my second look after seeing mean pool; the mean-pool numbers are the pre-declared arm and also pass. Intervals are over 45 groups, wide. Models are trained on public GitHub/npm style code (UniXcoder: CodeSearchNet, public); the pool is public npm code, so some memorising is possible. I did not test private code.
- Cost: UniXcoder ~1 s per function, Qwen3-0.6B ~4 s per function on this busy PC (192-512 tokens, 2 threads). Done once per library function, then cosine is free.
- Gain: +0.05 to +0.09 MRR over the best non-model baseline (raw behaviour + words). This is small in absolute terms (top-1 about 0.34-0.37 of questions). It is the first thing on this PC that beat words without training.
- Not run: GraphCodeBERT (download deleted), CodeBERT, codet5p/jina/CodeRankEmbed (need remote code), bge-code and 4B (too big).

### 2. Taste / improvement (454 verified refactor pairs, 147 repos; target = the human "after")
Pre-declared signal: "after is more natural" (more likely under the code LLM, comments removed).
| signal | accuracy (95% over repos) |
|---|---|
| after more natural (mean log-prob per token) | 40.9% [35.6, 46.8]: WRONG direction, not a pass |
| total log-prob | 43.8% [36.5, 51.1] |
| shorter (fewer non-space chars, comments off) | 52.3% [43.6, 60.3] (old report: 58%, different counting) |
| shorter (fewer tokens) | 54.5% [46.6, 61.6] |
| LR on length + naturalness, repo-held-out | 51.2% |
| LR on Qwen2.5-Coder-0.5B layer-6 difference vector, repo-held-out | 59.7-60.2% [53.4, 65.9]; labels-permuted control 45-48% |
| same, last layer | 57.7-60.2% |
| LR on UniXcoder difference | 47.7-48.8% (nothing) |
- T2 line (>= 63%, lower > 55%, and +5 over 'shorter' 58%): FAIL. Best is 60.2% [54.9, 65.4]. It is above coin and above its permuted control, and above 'shorter' counted my way (52-55%), but not over the line and not over the old 58%. A lead at most, not a result.
- Reading (after the fact): refactored code is LESS predictable per token (59% flipped), likely because removing repeated boilerplate removes the easy tokens. Flipped number is post-hoc: do not use as a pass.
- Controls: swapped sides = exact complement (checked by assert); shuffled pairing gave 48.6% vs real 40.3% (so the real pairing does matter a little: the pair-specific drop is real, but it points the wrong way).
- Rulings (127 decisive, MY rulings, not the owner's): total log-prob 84.3%, shorter 83.5-86.5%, naturalness 51%, Qwen vector LR 84-86%, LR with length 87.4% vs length-only 85.0%. Nothing beyond "shorter". The 84% for total log-prob is just length (long code has lower total log-prob). Not a pass.

### 3. Bug judging (60 eval pairs, 25 repos; and 145 all pairs with repo-held-out CV). Fix = after.
| signal | acc |
|---|---|
| LONGER = fix (baseline) | 81.4% on eval 60; 84.7% [77.9, 91.0] on all 145 |
| after more natural | 54.9% [44.2, 64.9] eval; 59.3% [51.6, 66.9] all 145 |
| total log-prob (after higher) | 37% (anti, it is length again) |
| LR on Qwen vector diff, CV | 64-65% [55, 75]; permuted control 47-52% |
| LR on UniXcoder vector diff, CV | 65-66% [57, 75]; control 44% |
| LR naturalness + length | 78.6% (below length alone 84.1%) |
| LR vector + length (one LR) | 66-68%: the vector drowned the length feature; a bad test, stacking not done |
- T3 FAIL: alone line (>= 65%, lower > 55%): UniXcoder 66.4% [57.6, 75.0] on all-145 CV passes the number but not on the eval half (not tested there) and it is far below "longer". Helper line (beat longer by 3): FAIL (nothing beat 82-85%). Weights add nothing proven here. The permuted control in the LR with length sat at 63% [54, 73]: that control is itself off its line, so the length-based LR numbers are not clean.
- A small, real lead: vector difference predicts the fix at about 65% without using length (the control is at chance). It is a weak second opinion at most.

### 4. System 1 (small trees) on arena tasks (exact boolean world, train seed 1: 6,000 tasks, test seed 2, no shared function: 2,286 tasks). Label: engine minimal size <= 8.
| model | AUC |
|---|---|
| gradient boosted trees, all exact features (popcount, influence, Walsh spectrum, shifts) | 0.951 |
| trees, popcount + influences | 0.933 |
| trees, popcount + support count | 0.867 |
| trees, Walsh spectrum only | 0.769 |
| popcount rule / logistic | 0.48-0.49 (nothing) |
| trees on shuffled labels (control) | 0.430 |
- Pass line (written after the first run, so exploratory): AUC >= 0.80 and +0.10 over best 1-2 feature baseline: gain over the two-feature baseline is +0.084 (0.951 vs 0.867): NOT quite +0.10, so by my own line this is a near miss, though it is over 0.80. Cost: milliseconds. The frozen-LLM arm was NOT run (truth tables are not text; MODEL1 covers LLM guessing). Test tasks come from the same random-tree generator; real code was not tested.

## Table: use X for role Y
| Role | Use | Confidence | Gain over non-model baseline | Cost |
|---|---|---|---|---|
| Memory / same-meaning retrieval | Qwen3-Embedding-0.6B (last-token) fused with raw behaviour + words; UniXcoder as the cheap second | MEDIUM (one data set, 45 groups, public code) | +0.07 MRR (0.449 -> 0.514-0.54) | 1-4 s per function once |
| Intent front end (request words -> function) | Qwen3-Embedding is the natural candidate | UNTESTED here (tp1 earlier: names beat embeddings for templated requests) | ? | |
| Taste scoring | nothing. Qwen layer-6 vector diff is a lead at 60% | LOW; fails the line | about +2 over old 'shorter' | 1-3 s per pair |
| Naturalness likelihood as taste | do not use: wrong direction, mostly length | HIGH that it fails | none | |
| Bug judging | nothing beats "longer" (82-85%). Vector diff 65% is a weak lead | MEDIUM that weights add nothing | none | |
| "Will the engine solve it" (system 1) | small boosted trees on exact features | MEDIUM (toy world only) | AUC 0.95 vs 0.87 | milliseconds |
| Guess / propose | MODEL1's job (not duplicated) | | | |
| Proof tactic guess | not run. jepa1: plain Qwen top-3 + Lean check gave 0.15 -> 0.65. Kimina 1.7B and ReProver byT5 are the next to test, needs Lean setup | | | |
| Execution-aware (CWM) | only a 32B model exists in the listing: not usable here | | | |
| Explainer | not tested | | | |
Where weights add nothing: taste, bug judging beyond length, vulnerability classifiers (wrong language).

## Limits (plain)
- 60 bug pairs and 45 retrieval groups are small. Intervals are wide.
- Rulings are mine, not the owner's.
- Qwen2.5-Coder-0.5B scored cleaned text cut at 256 tokens (comments removed by a simple pattern, not a parser). Long functions are cut.
- The strong-baseline "raw+words" fusion is my z-score sum; a trained fusion might narrow the gain.
- I did not run the LM on the retrieval pool (too slow on this busy PC), nor GraphCodeBERT.

## 3 best next ideas
1. Put Qwen3-Embedding in the memory step and re-run the rebuild/coverage test; the coverage wall is where retrieval gains should show.
2. Try the Qwen layer-6 vector difference on MORE refactor pairs and the owner's own rulings (60% is a lead, not a result).
3. Test Kimina-Prover 1.7B / ReProver byT5 on the Lean T5 set with a Lean check (jepa1 shows the check does the heavy lifting).

## Drop this line if
Retrieval gain vanishes on unseen libraries (fresh functions), or the +0.07 does not carry into the rebuild test.
