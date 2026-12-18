# X3: is taste learnable at all? (2026-12-07) Short plain report

## Verdict in one line
X3 FAILS. The teacher (me) is very consistent (92.5%), but what I "prefer" is almost only "shorter". A model with 10 code features does no better than the one-word rule "shorter" (+0.6 points), and on real bug pairs it points the WRONG way (says the fix is the fix only 26% of the time; "longer wins" gets 81%).

## Pass lines (written before, not changed: guided/g1/PASS_LINES.md)
| line | needed | got | result |
|---|---|---|---|
| test-retest (40 pairs, sides swapped, shuffled, separate pass) | >= 85% | 37 of 40 = 92.5% (both-decisive: 29 of 31 = 93.5%) | PASS (see caveat 1) |
| 5-fold CV of the fitted model (127 decisive pairs) | >= 70% | 82.0% [75, 89] (without the machine rewrites: 70.9% [61, 80]) | PASS on the first number only |
| CV at least +10 over best single feature | +10 | +0.6 [-4.9, +5.8] vs best single feature = "shorter" (81-84%) | FAIL |
| transfer to "which side is the fix", eval half (60 pairs, 25 repos) | >= longer + 5 | taste model 25.8% [14, 39]; longer 80.8% [68, 91] | FAIL (model is below a coin, it anti-predicts) |
G1 drop rule "CV within 5 points of best single feature": MET. So drop this line as a taste learner.

## What I did (in order, blind)
1. 150 behaviour-identical pairs, all from TRAIN packages (md5 of package name mod 3 != 0; eval half never shown to the teacher). Equal on 450 old probes and on 254 edge-battery inputs (pd/doms2.json) and on a random-word control battery, run twice (stable), sandbox: node --permission, no writes, no child process, empty env, network blocked, Idle priority, 1 process.
   - 75 real twins from night2/a / t3 clusters (I hand-picked same-job members from the clusters: 105 passed the battery, I used 75).
   - 20 twins from the hand-named night2/a groups (t1 members).
   - 41 refactor-style rewrites from night3/a (mild ops only: early-else, negIf, ternary/if, deMorgan, inline ...). Each re-checked on the edge battery: 57 of 58 equal (1 marker never ran).
   - 14 boolean law pairs from t4 D1000, written as JS and checked on all 16/8/4 input rows.
   Each function used in at most 2 pairs. Code shown to the teacher: comments stripped, spaces collapsed, no package names, side A/B random.
2. Rulings written BEFORE any feature: RULINGS_1.tsv, sha256 b801a5a4...ea40 (RULINGS_1.sha256, written before feats.py existed). Result: A 78, B 49, either 23 (all 14 boolean pairs = either). Reasons of the 127 decisive: shorter 66, other 30, reuses known concept 12, clearer name 10, fewer branches 4, no duplication 2, no magic constant 2, faster 1.
   Re-ruling: 40 random pairs, sides swapped, new order, new ids (RETEST_SHEET.md, RETEST_RULINGS.tsv), done without opening the first rulings. 3 differences (R03, R12, R13: one either-vs-B, two lodash-vs-chain-of-replace cases).
   OWNER_30.md is ready for the owner (30 pairs, plain words, answer A / B / either). I did NOT show him my rulings. Map to pair ids: owner30_map.json (keep it away from him).
3. Features (feats.py, pure Python, no third-party code): size (tokens), chars, nesting depth, branches, constants (all and distinct), duplicate 5-token pieces, distinct names, reuse (calls of idioms that appear in >= 40 of the 6,845 pool functions), steps. Bradley-Terry = logistic regression on feature differences, no intercept, standardized, C=1. 5-fold CV repeated 30 times; also a grouped version (no function shared across folds): same numbers (81.3%).
4. Transfer: model fitted on all decisive twin pairs, applied to the 60 eval-half bug pairs (night4/5, breaker-separable, 145 usable pairs from pd/p3). Fix = after side. Also shown for the 85 train-half pairs and all 145: 12% and 18% (so the same wrong way everywhere).

## Numbers (analysis_out.txt, analysis_norewrite_out.txt)
- "shorter" alone: 83.5% on 127 decisive pairs. On the 41 rewrites it is 100% (rewrites only make code longer: not a real test). On the 86 real twins it is 75.6% (pool 74%, members 80%).
- Best single feature chosen on training folds: "shorter" (tokens or chars). "Reuses known concept" alone: 45% (below a coin). Branches, depth, names, steps: 54-60%.
- Full model weights (standardized): size -1.2, branches -1.5, depth -0.6, steps +0.2, reuse +0.2, the rest near 0. It is "shorter, fewer branches", nothing else.
- Without the machine rewrites: the model 70.9% is WORSE than "shorter" 75.6%.
- Transfer eval half: taste model says-fix 25.8%; "longer = fix" 80.8% (brief says 82% on all); bigger-by-tokens 75%. The semantic-diff tool was 47% in pl (a coin), not recomputed.

## What this means for taste (plain)
- The teacher is NOT inconsistent. So the test-retest line is passed. But what is being kept is one simple habit: write it shorter, avoid ugly nesting and tricks. That is already known and already known to be wrong as a guide for fixing bugs ("shorter wins" rewards the bug).
- The 10 exact features add nothing over "shorter". So for this teacher, taste is learnable only as "shorter". Nothing deeper (names, reuse, branches) shows up.
- "Reuses a known concept" does NOT predict my rulings (45%). It does not predict what the world picked (t1) either.
- A model of "what a developer likes" has the opposite sign from "which side is the fix". Taste and correctness are different things, and taste can not be used to find fixes.

## Caveats (not rounded away)
1. The teacher is me, one model, not the owner. High test-retest shows my policy is stable ("shorter, unless the short one is cryptic or obfuscated"). It does not show that humans agree. The policy took shape while I was ruling (around X028-X043), so early rulings are less sure. The retest was done in the same session by the same mind; I did not open the first rulings, but I can not claim a clean blind. A real test is the owner's 30 (OWNER_30.md): if his answers differ from "shorter", that is the useful result. Not run.
2. Rewrites are machine-made and mostly obfuscation; they inflate the CV (82% vs 71% without). The 14 boolean pairs were all "either" and carry no signal.
3. Hand picking of twins was done from 240-330 character excerpts of the clusters; some pairs may differ in job (they pass the edge battery; I judged them same job, no formal check of all 150).
4. "Steps on probes" was NOT measured. I used a static proxy (loops and calls). Same for "reuse gain": it is a count of known idiom calls, not an MDL gain.
5. 127 decisive pairs, 90 independent groups: error bars are about +-7 points. Eval bug half is 60 pairs / 25 repos. The bug fix label is noisy (pd: 13 of 20 clear fixes).
6. Pair choice and rulings were mine; sides were randomized by seed, so "A" is not special (A 78 / B 49 comes from my choices of the shorter side, not from the order).

## Good for later
- Only one real way to test taste: the owner's 30 rulings (OWNER_30.md) against "shorter".
- If the owner = "shorter", then taste adds nothing to the arena and we drop it. If he differs in a systematic way, refit with his rulings and rerun transfer (analyze.py, one file change).

## Next ideas (3)
1. Run OWNER_30.md with the owner (10 minutes) and score it against "shorter" and against my rulings.
2. Make the bug-fix signal exact instead of taste: fix = the side that handles the breaker inputs the other side fails (pd difference set), not a code-style score.
3. Use taste only as a tiebreak among behaviour-identical candidates, never as a judge of fixes.

## Drop this line if
The owner's 30 rulings also reduce to "shorter" (then taste has no content beyond size), or if the owner's test-retest is under 85%.

## Files (fork_az/guided/x3/)
pairs_full.json (150 pairs with sources), RULE_SHEET.md, RULINGS_1.tsv + RULINGS_1.sha256, RETEST_SHEET.md, RETEST_RULINGS.tsv, retest_map.json, OWNER_30.md, owner30_map.json, feats.py, analyze.py, analyze_norew.py, analysis_out.txt, analysis_norewrite_out.txt, bug_pairs.json (145 usable; eval flag), run_members.py, run_pool2.py, verify_edge.py (edge check of rewrites), mkpairs_*.py, build_pairs.py, picks2.py. No process left running; nothing outside fork_az/guided/x3 changed (night3/a was only read).
