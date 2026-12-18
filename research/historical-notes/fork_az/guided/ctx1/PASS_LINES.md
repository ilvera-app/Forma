# CTX1 pass lines (written 2026-12-07 BEFORE any context or pair result; nothing moved after)
All of this is a PROPOSAL test. The "ruler" for hand checks is me (a model), not a human. Said plainly.
Data: bd3/repos (404 git repos) + bd2/repos (50). Third-party code never runs outside node --permission (no write, no child, empty env, no net).

## Q1 CONTEXT (observable? learnable?)
Features per repo from PUBLIC SIGNALS ONLY (no quality judgement): npm keywords + description, README head, dependency names, directory layout (src/lib/bin/test/benchmark dirs),
code signals counted over the source files at HEAD: worker_threads/cluster/async-await/Promise/stream, assert/invariant/throw, eval/new Function/'unsafe', regex literals per KB, exports/public API size, bit operations per KB, Math.* per KB, DOM/React words, crypto words.
Two VIEWS: DECLARED (keywords, description, README, deps) and CODE (code signals, layout). Clustering: k=6 fixed before the run (k-means on standardised features; also report k=4..8 stability).
Q1a STABILITY: mean Adjusted Rand Index between clusterings of 30 bootstrap resamples (80%) and the full clustering >= 0.60.
Q1b TWO-VIEW AGREEMENT: NMI(cluster from DECLARED view, cluster from CODE view) above the 95th percentile of 1000 shuffles. (Shows context is a real thing in the repos, not an artefact of one feature group.)
Q1c SIZE: >= 4 clusters with >= 20 repos each and no cluster over 50% of repos.
Q1d HAND CHECK: 20 random repos (stratified over clusters): I read name + description + keywords + cluster label. >= 15/20 (75%) "label is a sensible description of what the package is for". Misses listed.
Q1e NAMED-RULE CONTROL: a plain keyword/dependency rule labeller (written before the run, 7 names: server/IO, parsing/format, math/numeric, CLI/util, UI/data-structure, security/crypto, core/low-level) is compared with the clusters: report ARI. No pass line (fact).

## Q2 DO CHOICES DIFFER BY CONTEXT?
Mining: no-merge commits, subject matches refactor|cleanup|clean up|simplif|perf|optimi|tidy|dedup|readab|speed|faster|inline|reduce|avoid|shorter and NOT fix|bug|feat|add|support|revert|bump|release|docs|typo|test|merge|lint|ci.
Pair = same named function (unique name, not anonymous) before/after in one commit, source differs after token normalisation.
PRESERVING = night4 closure + the night4 harness copy: both sides extract (status ok), both run, >= 10 non-throwing calls, >= 3 distinct outputs, and IDENTICAL result hash on ALL 1,262 probe calls (errors equal when both throw). Nothing at 85%.
D1 DATA: >= 300 preserving pairs from >= 50 repos, else FAIL for per-context statistics (say the real number). A context is TESTABLE only with >= 30 pairs from >= 8 repos; others are reported as too few, never merged in silently.
D2 PURITY: hand read of 20 random preserving pairs: >= 16 are really "same job, human tidied/optimised it" (not a hidden fix or feature).
Axes (after minus before): tokens, branches (if ?: && || ?? case), loop statements, nesting depth, duplicated 6-token pieces, distinct built-in method calls and their count (built-ins use), probe steps (instrumented loops+calls on the 1,262 probe calls; GROWTH CLASS is NOT measured here: no per-function size generators, said plainly), robustness (non-throwing calls: equal by construction in preserving pairs; reported only on the near-preserving set).
Q2a per axis and per testable context: median change with repo-cluster bootstrap 95% interval; "moves" = interval excludes 0.
Q2b DIFFERENCE BY CONTEXT: for each axis, statistic = between-context spread of the share of pairs where the axis fell; permutation test (context labels permuted across REPOS, 2000 times). PASS = at least one axis, among the 8 axes, with Holm-adjusted p < 0.05. Otherwise: "no evidence the direction differs by context" (also if only because of too few pairs: say which).
Q2c COMMIT-TYPE MIX: perf-type vs simplify-type share per context, same permutation test (p < 0.05).
Q2d SIMPLE-DOMINANCE CHECK: share of pairs where after is shorter; repo-bootstrap lower bound >= 55% needed to say shorter is the common direction.

## Q3 PREDICTION (repo-held-out)
Task: given a pair in random order, pick the 'after' side. Features = exact differences (Q2 axes, antisymmetric, no intercept), logistic regression, 5-fold CV grouped by REPO (repeat 20), context taken from the held-out repo's own signals (observable).
Models: GLOBAL taste; CONTEXT taste (per-context weights, ridge-shrunk to the global weights, shrink strength chosen inside training folds); SHORTER (tokens); COIN (50%); SHUFFLED-CONTEXT control (context labels permuted across repos, same fitting).
PASS (all): context model lower 95% repo-bootstrap bound > 50%; context model >= global + 3 points; context model >= SHORTER + 3 points; shuffled-context control within 45-55% or not above global + 1 point. Any miss = FAIL of "context-conditioned taste predicts better", said in those words.

## Q4 QUALITY-BRIEF LANGUAGE + WORKED EXAMPLES (exact worlds)
Worlds: boolean circuits (fork_az/work / fork_az/pe judge style). Cost axes: TREE ops (size, no sharing), DAG ops (shared sub-circuits = memory/reuse), DEPTH (parallel latency), plus NOTS (negation count) and XOR count where useful as 'provability/simple primitive set' axes.
5 classic functions (3-4 variables): majority-3, full-adder carry+sum (sum), mux (2:1), parity-4, equality-of-2-bit.  Exact fronts by exhaustive DP/search; every front member checked on ALL rows.
Q4a every front member correct on all rows: 100% (hard line).
Q4b control: textbook form written before the search is weakly dominated by some front point for 5/5.
Q4c BRIEF EFFECT: 3 briefs (server hot path = depth first, then DAG ops; systems core = minimal op set and fewest distinct primitives / smallest tree, no XOR; small utility = simplest tree). Claim "same cube, different best program" counts for a function only when the 3 briefs give >= 2 DIFFERENT programs (different truth-table-equal circuits, not renamings). Reported as a count out of 5 with each case printed. If all briefs pick the same program for a function it is reported as "no difference".
Q4d the brief language is a PROPOSAL (syntax + meaning); only the worked examples are tested.

## ADDENDUM written 2026-12-07 ~20:50, after the first 177 pairs went through the sandbox run (only the YIELD was seen, no axis, no context result)
Seen: about 75% of tasks fail extraction (uses this, captured params, anonymous exports), only ~10% of the rest are informative on the probes, and 3 of 38 runnable pairs are identical.
So D1 (>= 300 preserving pairs) will almost certainly FAIL; it stays a hard line and the real number is reported.
Two extra tiers are declared NOW, before any axis or context result, so that statistics are possible. They are WEAKER and always labelled:
- Tier P = the strict preserving set of this file (pass lines unchanged).
- Tier PL (P-loose) = same, but >= 5 non-throwing calls and >= 2 distinct outputs, identical hash on ALL probe calls. Labelled "loose".
- Tier M (message tier) = every mined pair (subject matches, <= 8 files, unique function name, text differs) WITHOUT a behaviour check. It may hide fixes or features. D2' purity: hand read of 20 random M pairs, need >= 14 (70%) "same job, tidied or sped up"; the real purity is printed next to every M result. M results never count as "behaviour-preserving".
- The Q2/Q3 pass lines are applied to tier M (large N) and, where N allows (>= 30 pairs from >= 8 repos per context), to P and PL. Where N does not allow, the line is reported as NOT TESTABLE, not as pass.
- Context labelling for the pairs: v2 clustering (README boilerplate removed), plus v1 and k=4 as sensitivity. Q1a is reported for v1, v2 and k=4/5; a pass line met only by one of them is said so.
