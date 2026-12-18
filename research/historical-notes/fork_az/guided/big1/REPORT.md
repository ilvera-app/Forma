# BIG1: the big combination (2026-12-08). Plain report.
Pass lines were written first: PASS_LINES.md. All code and raw outputs are in this folder (build_*.py, run1-6.py, an*.py, *.pkl, *.log). Nothing was run outside the rules (CPU only, BelowNormal, no money, other folders not touched).

## One line
Hundreds of weak signals put into ONE table and ONE joint model do NOT give an "is A better than B" judge for human taste. On human choices everything collapses to length (and length has the opposite sign in bug fixes and in refactors). On verified outcomes (which tied piece is really right) the only thing that works is the behaviour-agreement signal (battery vote, about 60% top-1), and code text adds nothing on top of it.

## What was built
Unified table of pairwise judgements, A vs B, exact or human label:
| source | pairs | groups | label |
|---|---|---|---|
| R refactor (human chose "after") | 454 | 147 repos | human commit |
| B bug (fix = after) | 1,012 | 186 packages | real fix commit |
| K my rulings (not the owner's) | 127 | 86 | my A/B (test-retest 92.5%) |
| V verified outcomes | 6,474 pairs (from 1,232 wishes, 727 libraries; 87 of the wishes are frozen T1/T2) | target library | EXACT: both pieces agree with the wish on its 20 examples; one agrees with the target on the 1,232 hidden inputs (>=99%), one does not |
Feature panel per program: 382 exact text measures (size, structure, operators, API counts, naming, constants, token-shape n-grams, style/info). For V also 7 behaviour measures (vote, twin count, battery vote, plurality, own distinct, own modal share, battery ok) that use only outputs the system can ask for, never the target's hidden answers. Embeddings (Qwen layer-6, UniXcoder) for R, K and 145 of B only.
NOT built (reported NOT RUN, not counted): efficiency pairs (only 87 exist), repo-consistency pairs, real-human intent evidence (BR1 does not exist; BR2 is a simulated person), trace-net predictions (str2/str3), trust level, V pieces embeddings. So the panel is "382 + 7", not 1000. Honest: the owner's "hundreds" is met only for text measures.
Leak rules: all CV grouped by repo / package / target library; training pairs dropped when a piece or group matches a test group; wish libraries of test wishes never in training; V hidden labels never used in features. Weak spot: my own V wishes (E) only exclude the same package, easier than the official T1/T2 exclusion; the frozen test uses T1+T2 only.

## Pass lines
| line | needed | got | result |
|---|---|---|---|
| D1 data | V >= 3,000 pairs, >= 100 libraries | 6,474 pairs, 727 libraries | PASS |
| J1 joint beats "shorter" on R, leave-source-out, >= 65% | | joint LR 46.4, HGB 52.4, MLP 52.5 (leave-source-out); best any protocol 62.2 [56.4, 67.7] (own-source LR); "shorter" (tokens) 56.9 [48.5, 64.2] | FAIL |
| J2 joint beats length-only (same training) by >= 5 on a human source | | letter: B leave-source-out LR +20.1 [14.9, 24.8] over a length model. But that length model has the WRONG sign (28%), and the joint model is itself 48%. Against the fair length baseline (trained inside the source) every human source is below or equal: joint LR -12.4 / -27.0 / -30.7, joint-with-own-training +3.4 [-6.5, 15.7] on R, +2.8 [1.4, 4.3] on B (HGB), +1.6 on K | technical pass, worthless; real test FAIL |
| J3 shuffled control 45-55 for every arm | | many single shuffles fall outside (K HGB 85.0, R LEN 63.9). Cause: when one feature (length, vote) is very strong, a random sign gives either 85 or 15. Mean over 30 shuffles: 47.7 to 51.6 for flexible arms (LEN on B and K only 45.4-47.5 with huge spread) | FAIL as written; the 30-shuffle mean is fine |
| T1 train only on V, test on human: lower bound > 50 and beat length-only | | R: LR 48.3, HGB 47.7, MLP 50.9; B: 48.4, 43.2, 46.4; K: LR 55.9 [47.0, 64.7], HGB 65.4 [57.5, 73.5] but a length model trained on V gets 70.9 on K | FAIL |
| V1 verified picks, T1+T2 ambiguous wishes (87), joint >= 85% and >= twin+vote +2 | | best 60.3 [49.4, 69.7] (boosted trees, context-centered); twin+vote 53.5 [45.6, 61.2]; difference +6.8 [-0.8, +13.7]. CV on all 1,232 wishes: best 59.9 [56.2, 63.8] vs battery-vote alone 60.2 [56.5, 63.8] | FAIL (both parts) |
| S1 listwise or set beats pairwise by >= 2 | | listwise 46.5, set-of-candidates 45.5 vs pairwise 57.9-59.9 (small nets, 12 epochs, maybe under-trained) | FAIL |
| A1 family carries info beyond length (>= 2, interval above 0) | | see tables | only 2 cases, see below |

## Tables
Accuracy %, 95% bootstrap over groups, ties 0.5. n: R 454, B 1,012, K 127, V pairs 6,474.
### Fixed rules (no learning)
| rule | R | B | K | V |
|---|---|---|---|---|
| shorter (tokens) | 56.9 [48.5, 64.2] | 28.1 | 83.9 [77.4, 89.9] | 54.4 [52.6, 56.2] |
| longer (tokens) | 43.1 | 71.9 [67.9, 75.7] | 16.1 | 45.6 |
(Old report says 58%/56.7 for R; my version counts ties 0.5. Same thing.) "Longer = fix" 75.9% on B (old: 82-85% on its smaller sets).
### Models, three ways of training (own source / joint with everybody / leave-source-out)
| protocol | arm | R | B | K | V |
|---|---|---|---|---|---|
| own source only | LEN (3 length features) | 58.8 [50.1, 66.0] | 75.2 [70.9, 79.7] | 85.0 [78.7, 90.8] | 55.1 [53.1, 56.8] |
| own source only | LR 382 features | 62.2 [56.4, 67.7] | 75.0 | 86.6 [80.2, 92.6] | 61.5 [59.2, 63.9] |
| own source only | boosted trees | 57.5 | 78.1 [73.7, 82.4] | 84.3 | 60.5 |
| own source only | MLP | 57.6 | 68.2 | 77.2 | 64.6 [61.9, 67.1] |
| joint (all other sources + own training part) | LR | 52.1 | 54.3 | 80.3 | 57.3 |
| joint | boosted trees | 55.7 | 69.4 | 82.7 | 59.0 |
| joint | multi-task MLP (shared body, source heads) | 56.3 [50.5, 62.4] | 63.7 | 78.7 | 62.1 [59.7, 64.5] |
| leave-source-out | LR / HGB / MLP | 46.4 / 52.4 / 52.5 | 48.3 / 33.4 / 47.7 | 54.3 / 59.1 / 48.8 | 52.6 / 53.0 / 54.0 |
Reading: joint is WORSE than own-source on every human set, because the length sign flips between sources (bugs want longer, refactors and my rulings want shorter) and a shared model cannot follow without knowing the source. On V (verified) text features give +6 over length (61.5 vs 55.1, paired +6.4 [4.1, 8.7]); multi-task MLP 64.6. This is real but it is a "which piece looks like a good generic piece" prior (naming family), not taste, and it does not transfer to human sets.
### Embeddings (human sources only, repo-grouped CV; B only 145 pairs)
| arm | R own | K own | B own | R from B+K |
|---|---|---|---|---|
| length | 56.8 | 85.8 | 82.8 | 51.5 |
| Qwen layer-6 difference | 58.0 [51.2, 65.3] | 85.0 | 62.8 | 60.0 [53.5, 66.2] |
| UniXcoder difference | 48.8 | 81.1 | 63.8 | 48.6 |
| panel (382) | 60.0 [54.6, 66.3] | 84.3 | 78.3 | 47.9 |
| Qwen6 + panel | 61.5 [55.8, 67.2] | 86.6 | 80.7 | 52.2 |
Best number for refactors anywhere: 62.2 (LR own-source) and 61.5 (Qwen6+panel). Below the 65% line, and the interval always contains the length baseline. Qwen layer-6 trained on bugs and rulings gives 60.0 on refactors: same lead MODEL2 found, still a lead only.
### Verified picks (V): top-1 right rate among tied candidates, 1,232 ambiguous wishes, library-grouped 5-fold CV
| arm | top-1 % | vs twin+vote |
|---|---|---|
| random pick | 41.3 [39.5, 43.1] | |
| shortest | 48.5 | |
| twin+vote (my re-implementation on the pool inputs) | 54.5 [51.4, 57.2] | - |
| battery vote only (SYS2 self-check idea) | 60.2 [56.5, 63.8] | +5.7 |
| LR pairs: length only | 48.9 | -5.6 |
| LR pairs: text only (382) | 55.2 [51.1, 59.2] | +0.7 [-2.1, 3.4] |
| LR pairs: behaviour only (7) | 59.9 [56.2, 63.8] | +5.4 [3.7, 7.1] |
| LR pairs: text + behaviour | 57.9 | +3.4 |
| boosted trees point, text + behaviour | 58.6 | +4.1 |
| listwise net / set-of-candidates net | 46.5 / 45.5 | -7.9 / -8.9 |
Frozen T1+T2 (train only on E wishes, test 87 ambiguous wishes, 72 libraries): random 44.4, twin+vote 53.5, battery vote 58.9, LR behaviour 55.0, boosted trees context-centered 60.3 [49.4, 69.7]; every learned arm's interval against twin+vote includes 0 (best +6.8 [-0.8, +13.7]). Shuffled controls land from 25 to 55 (single draws, bimodal for the same strong-feature reason).
Context conditioning (centering each feature inside the wish) helped boosted trees on the frozen test (49 to 60) but is one run on 87 wishes: a lead only.
### Which families carry information beyond length (linear model, joint protocol, accuracy and delta vs the joint length model; V and B are where anything shows)
| family | V (verified) | B (bugs) | R | K |
|---|---|---|---|---|
| naming (identifiers) alone | 58.3 (+4.2 [2.4, 5.8]) | 44.4 | 48.5 | 71.7 |
| structure + length | 56.9 (+2.8 [0.9, 4.6]) | 51.3 | 53.7 | 81.9 |
| operators + length | 57.1 (+3.0 [0.9, 5.0]) | 50.7 | 53.3 | 77.2 |
| token-shape + length | 56.6 (+2.5 [0.5, 4.6]) | 51.6 | 50.0 | 73.2 |
| constants, API, style/info, size | no gain or loss | | style+length on R +4.4 [-1.8, 11.6] | all below length |
| ALL 382 | 57.4 (+3.3 [1.2, 5.3]) | 56.4 | 53.4 | 82.7 |
| ALL minus naming | 57.1 | | | 77.2 |
Dropping any ONE family from ALL changes V by -0.3 to +0.7: the families are redundant with each other (any of naming, structure, operators, token-shape carries the same V signal). B and K numbers in this table are against a length model that mixes signs, so only V and the partial correlations are meaningful.
Partial correlation of the out-of-fold score with the label, length (3 features) regressed out: V +0.18 [0.13, 0.22] (naming 0.15), B +0.08 [0.01, 0.16], R 0.00 [-0.09, 0.09], K +0.43 [0.30, 0.55]. K is my rulings built from rewrite operations (inline, earlyElse...); those operations change counts and naming together, so I read the K number as the operations leaking in through non-linear length, not as taste (accuracy did not rise above length: 82.7 vs 85.8).
Behaviour family on V (the one that does the work): behaviour only 59.9 vs length 48.9. Text adds nothing on top (57.9 text+behaviour).

## Ceiling and power
- Noise ceiling: K only (my test-retest 92.5%). Length gets 85-86%, best learned 86.6%: gap to ceiling about 6 points, not closed by anything. R and B labels are commit actions, no test-retest exists, so their ceiling is unknown (a refactor commit is not a judgement of "better"; only 58% are shorter).
- Power: R 454 pairs / 147 repos: half-width about +-7 points, so a gain under about 8 over "shorter" cannot be seen. B +-4, K +-7, V pairs +-2.5, frozen picks (87 wishes) +-10. So: the 65% line on R could be missed by 3 points of luck; but the best point (62.2) and every control agree with "no big signal".
- V picks: the exact label ceiling is 100%; best 60%. Many wishes have large copy families (mean 260 tied) where right and wrong pieces look alike in text.

## Honest conclusion
1. Combining hundreds of weak text signals does NOT make a non-trivial "more positive" judge. On the 3 human sets: best 62.2% on refactors (line 65), bugs and rulings equal length. Everything not length is within noise of length.
2. Nothing learned from exact verified outcomes transfers to human choices (T1 FAIL, 48-56%).
3. On verified picks the combination reaches about 60% top-1 (line 85%). The part that works is behaviour agreement (battery vote), which is an existing SYS2 idea; text adds nothing to it; the deep shapes (listwise, set) did not beat the simple pairwise one here.
4. Length is the master variable and its SIGN depends on the job (fix: longer; tidy: shorter). A judge needs to know the job first. That is the one clear finding: the "context" (what are we doing) is the missing input, not more measures.
5. Data shape: pairwise differences were best; context-centering helped one arm once (lead only).
6. Not tried (fair to say): a trained code model fine-tuned on the pairs (only frozen embeddings were used, only for human sets), repo-style surprise, trace-net outputs, efficiency, real-human intent evidence. The negative result is for the 382+7 measures and frozen embeddings, not for every possible signal.
