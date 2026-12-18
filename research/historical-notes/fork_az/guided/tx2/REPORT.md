# TX2: can we DISCOVER the dimensions of taste from data? (2026-12-07)

## Verdict in one line
NO, not shown. We found stable "ways identical programs differ", but they do NOT predict what humans chose in the 454 refactors better than "shorter" or better than random directions. No "many dimensions" gain. All designs here are proposals, tested once.

## Pass lines (written first: PASS_LINES.md)
| line | needed | got | result |
|---|---|---|---|
| D1 data | >= 800 groups, >= 150 packages | 1,497 groups (1,255 night3 rewrite groups, 242 pool twin groups, 96 of them with the pd edge-battery check), 562 packages, 7,024 within-group pairs; test packages removed | PASS |
| S1 stability, two disjoint halves of packages | >= 7 of top 10 match (cos >= 0.7) | 6 of 10 (cos .98 .89 .95 .92 .82 .55 .83 .67 .69 .61). Control (shuffled columns) 0. The top-10 SPACE is stable (principal cosines .79 to .99) | FAIL by 1 (single directions turn and mix) |
| P1 per direction (top 100) | >= 3 predictive (lower CI > 50% and Holm p < .05) and best >= 60% | Best 62.0% [56.3, 67.1]. With a shuffle that flips each pair alone: 4 predictive. With the correct shuffle that flips whole repos (pairs in a repo are not independent): 1 predictive (direction 70, Holm .02). Direction 89 (60.7%) and 27 (60.0%) fail (Holm .09, .26) | FAIL (the 4 only appears with the weaker shuffle) |
| P2 joint model, k=30 | beat "shorter" and "shorter + 30 random" by >= 3, lower bound > 0 | discovered 55.7% [50.1, 61.3]; "shorter" 57.8% [49.9, 64.7] (all 454 pairs, ties count half; 59.5% on the 373 non-ties); diff -2.2 [-12.8, +10.2]; vs random 30: +4.7 [-1.4, +11.2]. shuffled-sign control 45.8% (inside 45-55, control behaves) | FAIL |
| P3 more dimensions | acc(100) - acc(10) >= 3 (CI > 0) AND beat random at k=100 by >= 3 | 10: 46.8%, 30: 55.7%, 100: 57.7%, 300: 56.8%. 100 vs 10 = +10.9 [+1.6, +21.1] (only because k=10 sits BELOW a coin). Random k=100: 60.1%, so discovered minus random = -2.5 [-8.0, +3.2] | FAIL. Plateau: about k=30 to 100, about 57%, then flat |
| H hand check, 10 best directions x 5 pairs | >= 7 with a clear plain name that is not size | 5 clear names, 5 not (see below) | FAIL |
Overall: S1, P1, P2, P3, H all fail. The drop rule (P1 and P2 and P3 all fail) is MET: drop unsupervised discovery from identical-behaviour variation as a route to taste.

## Other controls (all on the same repo-held-out folds, 20 repeats of 5-fold)
- Joint model on k=30: ICA 59.5% [53.7, 64.9]; between-program PCA 56.0%; random 50.9%. k=100: ICA 56.3%, between-program 57.9%, random 60.1%. All within noise of "shorter" (57.8%).
- "shorter + discovered 30" 60.6% vs "shorter + random 30" 55.7% (+4.8 [-1.0, +11.2]); vs "shorter" alone +2.7 [-5.8, +13.3]. Not significant. Same story at 100 and 300.
- The 100 directions: average held-out accuracy 50.2% (a coin). The best of 100 (62%) is only a little above the best of 100 random directions (57.8%) and ICA/PCA controls (60%, 59.6%): picking the best of many is partly luck. Family-wise 95th percentile of the best-of-100 under the repo shuffle: 60.7%; best was 62.0%.
- Sign is learned only on train repos. No direction was oriented using test repos.
- Discovery from real twins only (593 pairs): best direction 59.1%, joint k=30 55.7%. From machine rewrites only (6,431 pairs): best 58.9%, joint k=30 55.8%. Same.
- The two sources do NOT share directions: top-10 of night3 rewrites vs top-30 of real twins, best cosine 0.50 then 0.24 and lower. So most "dimensions" found are fingerprints of our own rewrite machine (extra parentheses, bare nested blocks), not human style.

## What I did (plain)
1. Data: night3/a rewrites (original + up to 4 accepted rewrites; body only, so parameters are not seen) and night2/a pool twin classes (same 450 probes; members that the pd edge battery split were removed). Packages that are also tr/c repos removed. The exact-world boolean/u8 programs from fork_az/work were NOT used (not JS, no way to compare with the refactor test). Honest gap. I did not re-run any batteries.
2. Features (fx.js, TypeScript parser only, nothing run): open vocabulary, 93,320 distinct features seen; 4,766 kept (seen in >= 20 programs): node kinds, parent-child and grandparent chains, AST path contexts between nearby leaves, API/method names, literal kinds, early-exit / else-if / ternary / loop shapes, allocation signs (array/object/new/builtin that copies, in loop), nesting depth, size buckets, name statistics, comments, blank lines. log(1+count), scaled by column spread. No step counts (code not run): efficiency only as static signs. Honest gap. Plain list vocabulary instead of hash buckets, so each direction can be named.
3. Directions: PCA (truncated SVD) of within-group differences (300), plus ICA on the top 100. Sign of a direction is arbitrary, so it is learned on train repos.
4. Test: 454 refactor pairs (147 repos), grouped by repo.

## Hand check of the 10 best directions (file hand_top10.txt has 5 pairs each)
Clear plain name (5): 
- 27: arrow-function callbacks with a body that returns a call; else after return.
- 15: same family (arrow callbacks, snake names).
- 25: else-if chain vs plain separate ifs ("remove else after return"; the strongest pairs are exactly that).
- 42: return a property/object directly, fewer && and loops with return inside (loop to builtin style).
- 97: one blank line vs two (layout only).
Not clear or machine fingerprint (5): 70 and 89 (size buckets mixed with extra parentheses), 32 (parenthesised calls, long lines), 12 (bare nested blocks, parenthesised negation: our rewrite machine), 20 (string arrays, element access, fewer deep property chains: mixed).
None of the 10 is "shorter"; but none beats "shorter" as a group either.

## Honest answer to the owner's question
The idea is fine, the data does not support it yet: the directions that vary inside identical behaviour are mostly (a) our own rewrite machine and (b) size/layout bits. A few (else-if chain, arrow callbacks, return directly) look like real human style and are readable in plain words, but each is only about 57-62% and none passes the multiple-test line except direction 70 (which is an unclear mix). The 454 pairs (147 repos) are too few and too weak: even the "shorter" rule is only 58% there with CI 50 to 65.

## 3 best next ideas
1. Build discovery data from REAL human twins only (many real refactor pairs, thousands), not from our rewrite machine; then the directions are human by construction.
2. Do not guess the sign: use the human choice itself (the owner's rulings, A over B) as the label and learn a sparse direction set supervised on a few hundred rulings (taste = what he picks), with discovery only to propose candidate features.
3. Add real step counts and allocation counts (sandboxed) as features; efficiency is the one axis that is exact.

## What would make me drop this line
If a real-twin-only discovery set of 2,000+ pairs still gives no direction above 60% with repo-flip Holm p < .05 and no joint gain over "shorter". The drop rule in PASS_LINES.md is already met on the current data.

Files: fork_az/guided/tx2/ (PASS_LINES.md, build.py, fx.js, prep.py, an1.py, an2.py, an3.py, an4.py, hand.py, hand_top10.txt, p1.json, p1_repoflip.json, p2.json, an1.json, an4.json). Seeds fixed (20261207). Own processes: all finished. Disk C 103 GB free.
