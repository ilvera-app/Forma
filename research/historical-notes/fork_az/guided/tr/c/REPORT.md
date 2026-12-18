# TR-C: taste from real "refactor / perf / cleanup" commits (2026-12-07)

## Verdict in one line
Data PASS: 454 real before/after pairs, same behaviour, 147 repos. Prediction FAIL: "after" is only slightly shorter (58%), and a model on exact features does NOT beat "shorter" by 5 points. Real human improvement actions do not show one clear taste axis.

## Pass lines (written before: PASS_LINES.md, not moved)
| line | needed | got | result |
|---|---|---|---|
| D1 data | >= 300 pairs, >= 50 repos | 454 pairs, 147 repos (robust subset 308 pairs, 135 repos) | PASS |
| D2 purity (30 read by me) | >= 24 | 26 real "same job, human tidied it"; 4 are type-only edits (TS types erased; no real change) | PASS (26/30) |
| C "shorter" dominant: >= 65%, repo-bootstrap lower >= 55% | | 58.3% of 367 pairs where tokens differ, CI [48, 67] (87 ties) | NOT dominant |
| M1 model lower bound > 50% | | best model (C=0.03) 58.9% [52.8, 64.3] | pass, but see M3 |
| M2 model >= best baseline + 5 | | "fewer tokens" 56.7% [49.3, 64.0]; model 58.9%: +2.2 | FAIL |
| M3 shuffled-label control 45-55% | | 55.0% [50.2, 59.6] (edge of the line; control itself sits above a coin) | FAIL (borderline) |
So M fails. No taste model here. Checked again on a cleaner subset (semicolon-only edits removed, at most 5 pairs per repo, 308 pairs, 135 repos): model 58.1% [51.8, 64.5], "fewer tokens" 57.1% [51.4, 63.3], control 51.9%. Same story: +1 point.

## What I did (plain)
1. Mined 454 local git histories (bd2 50 + bd3 404 repos, all already on disk, no download). Commit subject matches refactor|cleanup|simplif|perf|optimi|tidy|dedup|readab|speed up|faster|inline|reduce|avoid and NOT fix|bug|add|feat|support|... Same named function before and after, text differs after removing comments and spaces. 4,659 candidates, 334 repos.
2. Dropped functions that use `this`/`super`, took up to 5 per repo (first wave 1,060 pairs) then all the rest (wave 2, 1,800 pairs): 2,860 pairs tried.
3. Breaker: night4 closure extractor on the exact file at each commit, then fork_az/pd harness5 on night4 inputs + pd edge battery (2,216 calls), node --permission, no writes, no child process, empty env, network blocked, Idle priority, 2 processes.
   PRESERVING = both sides extract and load, same result hash on ALL 2,216 calls (and same idempotence column), both informative (>= 10 non-throwing calls, >= 3 distinct outputs).
   Funnel of 2,860 pairs: extract fail 806, no run 246, outputs differ 378, same but uninformative 976, PRESERVING 454. (378 pairs = 13% differ on some probe: real behaviour changes under a refactor message, which is why the check matters.)
4. Features (exact, from the code): tokens, nodes, branches, loops, nesting, duplicated text, built-in vs helper calls, regex, identifier length, const/let, a crude loop-based step proxy. fork_az/guided/eff was not used; no real step counter, so "efficiency" is only a static proxy. Honest gap.

## (a) How many
454 pairs, 147 repos. Top repo only 28 pairs. File: pairs_verified.jsonl (before, after, commit, message, probes).

## (b) Which axes move (after vs before; share of pairs where the axis moved that went DOWN; CI is repo bootstrap)
- Fewer regex literals: 79% of 24 moved. Fewer built-in calls: 65% of 113 (not more). Fewer total calls: 62% of 143. Fewer returns 64%, fewer short names 63%, fewer let/var 61% (more const), loop-step proxy lower 61% of 49, deeper nesting lower 60%.
- Tokens shorter: 58% of 367. Branches fewer: 58% of 92. Nodes: 55%.
- Longer identifiers: 62% of 362 moved (naming gets longer, not shorter).
- Duplicated text goes UP in 59% of 150 (after has MORE repeated pieces; inlining and unrolling, not dedupe).
- Robustness and behaviour: equal by construction (that is the filter). Idempotence equal. So robustness cannot be an axis here.
- Most single axes are small (50-65%) and their intervals touch 50%. Nothing is a strong law.

## (c) Is "shorter" dominant?
No. 58% of decisive pairs, interval [48, 67]. Perf commits often make code longer (unrolled loops, hoisted constants, caches); style commits shorten it. Several other axes move as much as length: fewer calls, fewer regexes, fewer let/var, longer names.

## (d) Predicting the after side on held-out repos
Antisymmetric features (difference), random side order, logistic regression, 5-fold leave-repo-group-out, 454 pairs: 58.9% [52.8, 64.3] at the best setting, 53% at weaker regularisation (so even that is fragile). Baselines: fewer tokens 56.7%, fewer nodes 53%, fewer branches 51.5%, fewer loop steps 51%, more built-ins 46%. Shuffled labels 55.0% (so a few points of the 58.9 may be luck). Biggest weights: more const, fewer templates, fewer declarations, fewer loop steps. All weak.

## Hand check (30 random, plain words)
Typical: remove a closure for speed; hoist a regex; skip validation for the default encoder; var to const; rename a parameter; drop semicolons; rewrite else-if chains; unroll a binary search; use charCodeAt for speed. 26 are real tidy or speed edits of the same job. 4 are type-only (any to unknown, TS to JS) and mean nothing for taste. Also: 2-3 pairs only look the same on my probes (e.g. cookie validation skipped for default encode, big-integer trim) and could differ on inputs I do not test. "Same behaviour" = equal on 2,216 probes, not proof.

## Part 1: what I read (honest)
Fetched this session: CodeReviewer abstract (arXiv 2203.09095: 3 tasks, change quality estimation / review comment generation / code refinement, 9 languages); Wikipedia on cyclomatic complexity (strongly correlated with size, Hatton: same predictive power as lines of code, studies controlling for size are inconclusive); RefactoringMiner README (detects ~40 Fowler-type, 58 API-change refactorings, supports JS/TS, no JS precision numbers yet). The rest below is from my memory, NOT fetched this session: Fowler catalogue, code smells, SOLID/patterns, Clean Code, ESLint rule sets, mutation testing and test smells, Buse-Weimer / Scalabrino readability (human-rated readability models: small, rated by volunteers, weak transfer), RefDiff, learned quality models. Where the signal lives (a map, proposal):
- Free real signal, ranked: (1) commits tagged refactor/perf/cleanup with verified same behaviour (this test); (2) review comments + the code change they caused (CodeReviewer, Gerrit/GitHub; needs text-to-edit pairing, not tested); (3) linter rules and their auto-fixes (ESLint prefer-const, no-var, prefer-template, eqeqeq: exact, rule-based, "taste" in a cheap form; matches what I saw: var to const); (4) RefactoringMiner-type labels (named refactoring, not "better"); (5) benchmarks/perf commits (needs real step counts).
- Weak validity: cyclomatic/lines correlate; readability models trained on human ratings of small snippets.
- This test says: the part of taste that is exact and cheap is a handful of lint-like rules (const, no regex, fewer calls, longer names), each small. Not one "better" direction.

## Next 3 ideas
1. Split by commit message kind (perf vs refactor vs style) and by the first word; perf pairs with a REAL step count (guided/eff) should show a clean axis (steps down) that the mixed pool hides. Needs only the step counter.
2. Learn per-kind rules from linter autofixes (ESLint --fix before/after on all repos): huge, exact, no human labels, easy to hold out by repo.
3. Use review-comment datasets: pair "comment says X" with the edit; test if the edit class is predictable from the comment text (language, not code features).

## Drop this line if
Perf-only pairs with real step counts also stay at about 55-60% for every axis, and lint-fix pairs show the same flatness. Then "taste from real improvement actions" is not a learnable thing at function level and should be handled as owner rulings only.

## Files (fork_az/guided/tr/c/)
PASS_LINES.md, mine.js (miner), cand.jsonl (4,659 candidates), sel.json/sel2.json (tried), run_c.py + doms_c.json (breaker), *_results.jsonl (per-call hashes), verify.py, pairs_verified.jsonl (454), feat.js, analyze.py, analysis.txt, analysis_clean_cap5.txt, hand30.txt (30 pairs).
Caveat: wave 2 took all pairs with no per-repo cap, so a few repos are larger (max 28 of 454); the cap-5 check agrees. Scratch (units, todo, cwd) deleted. My processes ended. Nothing in e2e/pv4/night*/Lean or Ilvera OS touched.
