# night1/a pass lines (written before any probe output was seen)
All ideas are PROPOSALS.

## T1 "distinction mind": a function = WHICH situations it tells apart (no syntax, no output format)
Pool: every string-callable export of every npm package found in the project's node_modules (run under node --permission,
no writes, no child processes, no network modules). One fixed generic probe set (base strings x pokes), same for all.
Ground truth: concept groups below (by package/export name, fixed now). A query counts only if its group has a member from
another package in the pool. Same-package functions and source copies (token 4-gram jaccard > 0.8) are removed from the ranking.
Removed: constant functions and functions throwing on > 98% of inputs.
Arms: D = bit vector (is f(b)==f(poke b); is f(a)==f(b) on fixed random pairs; f(x)==x; throws(x)), similarity = correlation.
 O = share of inputs with identical raw output. T = output-type histogram. S = source text token 4-gram jaccard. SHUF = D with bits permuted per function.
Score: per query, rank of best same-group member; MRR and top-5.
Lines: P1 D top-5 >= 0.50.  P2 MRR D - SHUF > 0.  P3 MRR D - S > 0.  P4 MRR D - O > 0.
(P2-P4: 95% bootstrap interval over concept groups must be above 0.) Anything else = FAIL for that line. All four needed to call the idea supported.

## T2 "scratch on a symmetry": near-laws of the BUGGY version point at the real bug
Data: clean real bugs (bd2, bd3) where an export of a changed file takes a string. Detector sees only the parent (buggy) version.
Truth: inputs where parent and fix outputs differ (error messages ignored). Usable bug: that share is > 0 and <= 0.5.
Laws per poke k: f(poke x)==f(x); f(poke x)==poke(f x); throws(poke x)==throws(x); f(f x)==f x.
Near law: >= 50 applicable pairs, holds >= 0.95 and < 1.0, f has >= 5 distinct outputs. Flagged inputs = violators, strongest law first, top 10.
No near law = detector scores the base rate (random guess).
Arms: base = share of all inputs that differ (random pick). CHEAP = 10 inputs with the rarest kind of output (throw/undefined/NaN/empty/type), random ties.
Lines: Q1 mean(hit@10 - base) > 0.  Q2 mean(hit@10 - CHEAP) > 0.  (95% bootstrap over repos above 0.) Need >= 10 usable bugs, else "not enough data".
