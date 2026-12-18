# K4 pass lines (written 2026-12-07 BEFORE any score was computed)
Idea: "consistency with its own repo" as taste. Everything below is a PROPOSAL until the lines are met.
Nothing is trained on pair labels. Scores are fixed programs (no weights fitted to the answer). So no train/test split is needed; for bug pairs I also report the "eval half" (md5(repo) mod 3 == 0, as in night5).
Model for a function = built from the OTHER code of the same repo at the PARENT commit (the function's own text is cut out of its file). Same model scores both sides of a pair.

## Scores (fixed definitions)
Per side, lower bits = more consistent with the repo.
- NGRAM (primary): bits per token, order-3 Witten-Bell language model on tokens (names seen < 2 times in the repo become a shape token).
- Dimensions (each = mean over pattern groups of mean bits of that group's events, repo counts, add-0.5 smoothing):
  idiom (language feature choices), format (quotes, semicolons, brace, indent, width), errors (throw/try/guards/returns), naming (casing shape, length, name reuse, verb), structure (size/nesting/params/branches vs the repo's function distribution).
- Decisive pair = scores differ (> 1e-9) on that dimension. Ties are dropped and counted.

## (a) 454 verified refactor pairs (repo-held-out by construction)
PASS if NGRAM-repo: after more consistent in >= 62% of decisive pairs, repo-bootstrap 95% CI lower >= 55%, AND >= +4 points over the GLOBAL model (same score, model from all other repos).
Controls (must look like a coin or worse): (1) swapped sides (= 100 - x, shown for completeness), (2) model from a random other repo (needs <= 55%), (3) "shorter = after" (57-58% known), (4) coin 50%.
Also: if repo model does not beat "shorter" by >= 4 points, say "adds nothing over shorter".
## (b) real bug pairs (1,012 verified in night4; the 146 night5-usable; eval half)
PASS if fix more consistent in >= 62%, CI lower >= 55%. Baseline "longer = fix" 82% (night5). To count as ADDING something: among pairs where "longer" is wrong (fix shorter or equal) the score must still be > 55% with CI lower > 50%. Otherwise: "no signal beyond length".
Also note: taste and fixing pointed opposite ways before (X3); a high number here that is just "bug fixes add code" is not taste.
## (c) time
For repos with >= 40 JS/TS commits and >= 6 files: 5 snapshots (20..100% of commits); per-snapshot mean NGRAM bits per token of each file against a model of the other files of the same snapshot with EQUAL training size (random 20k tokens). PASS: bits fall with time in >= 62% of repos (sign test p < 0.05), AND the fall is bigger than in a CONTROL (same repo, snapshots in shuffled time order -> must be ~50%; and files scored against the model of a random other repo should not fall).
## (d) which dimensions carry signal
A dimension "carries signal" if on refactor pairs: >= 58% decisive with CI lower > 50% AND beats the same dimension under the global model by >= 2 points. Everything else is reported as "no signal".
## Hand check
30 random pairs, plain words: do I agree with the score's direction? Report the agreement count.
## Drop
(a) <= 55% or same as global model => "house style adds nothing; taste is not local convention" for refactors.
