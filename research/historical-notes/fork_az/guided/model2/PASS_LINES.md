# MODEL2 PASS LINES (written BEFORE any result, 2026-12-07)
Models only from official HF repos, plain transformers code (no trust_remote_code). CPU, 2 threads, Idle priority. Source cut at 512 tokens (embeddings) / 768 (LM).

## T1 same-meaning retrieval (night2/a, 183 questions, 45 groups, same candidates and same score as the old report)
Arms: raw behaviour (0.346 expected, I recompute), words (0.329), each embedding model (cosine of mean-pooled last layer, plus one mid layer for the LM), random-vector control, fusion = z-score sum.
- T1a model alone PASS if MRR > words and 95% interval (bootstrap over 45 groups) of the difference is above 0.
- T1b model ADDS if fusion(raw + words + model) beats fusion(raw + words) with interval above 0. (the strong simple baseline is raw+words, NOT raw alone)
- T1c control: random vectors must score < 0.05, else the metric is broken.
- Memorisation flag: pool is public npm code; a good score is NOT proof of understanding.

## T2 taste / improvement (454 verified refactor pairs, 147 repos; after = the human version)
Signal = (mean log-prob per token of after) - (same of before) under Qwen2.5-Coder-0.5B ("naturalness"); also total log-prob; also logistic on antisymmetric [naturalness diff, token diff] and on embedding diff, evaluated with repo-held-out CV (GroupKFold by repo, 5 folds).
- Accuracy counted on pairs where the signal is not tied. Interval = bootstrap over repos.
- PASS (model signal useful) if accuracy >= 63% AND lower bound > 55% AND >= 'shorter' (58%) + 5 points on the same pairs.
- Controls (must all behave): swapped sides give exactly 100 - acc (check); shuffled pairing (after_i vs before_j, j random) should give a different number than real pairing, and the real one must beat shuffled-label CV (labels permuted) which must be within 45-55%.
- Owner-style rulings (x3 RULINGS_1, 127 decisive, my rulings not the owner's): same signal; PASS if >= 70% and beats "shorter" (81-84%) -- expected to fail; reported only.

## T3 bug judging (night4/5 pairs as in x3/bug_pairs.json, eval half = 60 pairs, 25 repos; fix = after)
Signal = naturalness diff (after - before), total logprob diff, embedding-LR trained on the train half (85 pairs).
- PASS alone if >= 65% and lower bound > 55%.
- PASS as helper if "longer" + model beats "longer" (82%) by >= 3 points on the eval half. Otherwise: weights add nothing here.
- Controls: swapped sides, shuffled pairing.
Honest warning: 60 pairs, intervals wide. A "pass" here would only be a lead.

## T4 system-1 (optional, only if time): exact-feature gradient boosted trees vs frozen LLM guess for e3 tasks. Pass line written when data is seen.

## General
Never round a failure into a pass. Report every arm, including failing ones.

T4 note: the first T4 run was done before this line was written (exploratory). Line: GBT AUC >= 0.80 on a held-out seed, >= 0.10 above best 1-2 feature baseline, shuffled-label control 0.45-0.55. The 'frozen LLM guess' arm was NOT run (truth tables are not text an LLM reads; MODEL1 covers LLM guessing on real targets).
