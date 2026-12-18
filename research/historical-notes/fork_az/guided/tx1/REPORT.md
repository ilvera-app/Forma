# TX1: taste from SURVIVAL, with no preset axes (2026-12-07)

## Verdict in one line
FAIL. A score learned only from "did this function body survive a year" has a weak link to fixes (AUC 0.61), BELOW plain size/churn baselines (0.65), adds nothing to them (+0.003), and does NOT transfer to "which side is the fix" (49%, coin) or to refactor-after (55% on unseen repos, coin-ish). No "one taste" found.

## Honest scope
- Mined only 136 of 454 repos (12,709 function versions after leak filter): the PC was at 100% CPU from other jobs and my Idle miners were starved (about 1 repo per minute). I stopped them. Repos are the alphabetical front of bd2 + bd3. Not the full plan.
- Tools: TypeScript parser only; git read-only; nothing run from repos. Window = last 1200 commits per repo; horizon 365 days; moves/renames followed; body-hash = normalised tokens.
- Labels (free, from git): fix365 = next change within a year is a fix (message words, or one of the 1,778 verified bug commits): 1,769. rewrite365 = next change is a refactor (words or the tr/c verified pairs): 831. survive365 = unchanged for a year: 5,577.
- Features, none hand-picked as taste axes: 2^18 hashed bag of node kinds, parent>child pairs, code2vec-style AST paths (with and without API names), API calls, identifier length/style, block shapes, style marks; plus PPM-style 3-gram models over the token stream and over the AST kind stream (survivor model vs changed model, log-likelihood ratio). Taste score T = mean of the 3 z-scores (bag logistic, PPM tokens, PPM AST). All trained on survive365 vs changed only. 5-fold split BY REPO.

## Pass lines (written first in PASS_LINES.md) and results
| line | needed | got | result |
|---|---|---|---|
| T1 fix365 pooled AUC | >= 0.60 | T 0.607 [0.575, 0.636] | pass |
| T1 stratified by size x age | >= 0.55 | 0.538 | FAIL |
| T1 beat best baseline by 0.02 | all-baselines 0.649 | T 0.607 (baselines+T = 0.652) | FAIL |
| T2 rewrite365 AUC / strat / vs baseline | 0.60 / 0.55 / +0.02 | 0.572 / 0.527 / baselines 0.594 | FAIL |
| C1 shuffled labels (inside repo) | 0.47-0.53 | 0.548 fix, 0.539 rewrite | FAIL (control sits above the band: repo effects) |
| C2 size-matched (rank inside size x age bin) | >= 0.55 | fix 0.538, rewrite 0.528 | FAIL |
| X1 refactor "after" scores higher | >= 60%, lower >= 52%, shorter+5 | all 454: 59.5% [53.7, 64.8], shorter 56.7%. Only repos NOT mined (268 pairs, clean): 55.2%. Mined repos (186): 62.9% but those repos were in training, so not valid | FAIL |
| X2 fix side scores higher | >= 60%, lower >= 52% | all 145: 49.3% [40.1, 58.3]; eval half 60: 49.2% [35.2, 61.1]; "longer wins" 82% / 79% | FAIL |
| X3 my rulings (127 decisive) | >= 65% and shorter+5 | T 57.5% [48.8, 66.1]; bag part alone 63.8%; "shorter" 83.1% | FAIL |
Parts: PPM-AST gets 65% on the 60 eval-half bug pairs but 52% on all 145, and PPM-tokens 59% / 55%: noise-level, not claimed.

Other numbers: single baselines on fix365: size 0.64, complexity 0.63, churn so far 0.61, authors 0.57, age 0.57. Survival-trained bag on survive365 itself: 0.69. Training directly on fix labels gives 0.61 (so even a direct fix model beats nothing the baselines lack); on rewrite labels 0.51. Within-repo T: 0.58 fix, 0.56 rewrite.

## Leakage checks
- Exact cross-repo copies of a body (normalised hash) in 2 or more repos: 66 rows removed from train and test. Near copies, forks with edits, and vendored code with small changes: NOT checked (gap).
- vendor, node_modules, dist, third_party, tests, docs paths skipped by path.
- Pair transfer: the 186 refactor pairs from mined repos are contaminated; I report the 268 unseen ones as the true number. X3 pairs come from the night2 pool; repo overlap unknown.
- Time-split inside repo (bonus): NOT done.

## What "taste dimensions" did it find (top weights, hashed, names from a 1,498-function vocabulary)
Toward survival: no semicolons, shallow-ish nodes, single return, 1 param, `Object.keys`, `.slice`, `let`, `for` loops, `export function`, short numeric literals, two comment lines. Toward change: `var`, regex literals, `.replace`, `.test`, `isNaN`, `new Date`, 3+ params, double quotes, `this.` property access, identifier length 5-8.
Plain reading: these look like repo style and kind of job (parsers/regex/dates change a lot; small pure helpers last), not "good code". Style marks (semicolons, quotes) are repo habits.

## Hand check (30 refactor pairs, T change shown)
Style and cleanup commits get a small plus (comma-separated-tokens +0.27, event-target-shim +0.24, chardet +0.19, path-to-regexp +0.18, nodelib +0.53). Perf commits sit near zero or negative (kind-of -0.36, negotiator -0.15, string-width -0.09). Two big misses are not taste: `any` to `unknown` -0.60 (type-only) and "lilconfig to js" -1.85 (file type changed). So T mostly reads "tidiness style", the same thin signal as 'shorter'. I read 30 subjects and scores, not full code.

## Why it fails (plain)
Survival mixes taste with how busy the code area is and how big it is. Size and churn already explain most of the fix signal. After matching on size and age the score falls to 0.53-0.54. Bug fixes are on the longer side (82%), a survival model learns "small and simple lasts", so it points the wrong way on fix pairs.

## Next ideas (proposals)
1. Finish the 318 unmined repos when the PC is free, then repeat with a time split. Cheap to do, the code is ready (mine.js, analyze.py, transfer.py).
2. Use survival as a weight, not a target: survival among behaviour-identical twins only (same job, different body), so size and area cancel.
3. Learn the taste per repo or per job type from that repo's own survivors (test within repo, time ordered), since a global taste seems not to exist.

## Drop this line if
a full 454-repo run with a time split still gives stratified AUC under 0.55 and transfer to fix sides at a coin.

Files: fork_az/guided/tx1/ (PASS_LINES.md, feat_lib.js, mine.js, load.py, analyze.py, transfer.py, transfer_unseen.py, analysis_out.txt via run/analyze.log, transfer_out.txt, run/*.jsonl data).
