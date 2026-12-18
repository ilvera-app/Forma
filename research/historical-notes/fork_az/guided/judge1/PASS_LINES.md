# JUDGE1 pass lines (written 20:40, BEFORE the first judge run)

Task: "same behaviour, new code". The judge gets the OLD function (inside its package) and a NEW version and says SAME, DIFFERENT or CAN'T JUDGE.
Nothing is declared by hand per function. Third-party code runs only in w.js under `node --permission` (read-only files, no child processes, cleared env, network modules blocked).

## Benchmark (frozen before any judge run)
- File: out/bench.json, sha256 e6adfc72b49cc7b276cbd130b87cd1aa49862cc8784fd30184b5b8a4a10d4ed1, 4,173 changes.
- Functions: the 428 REAL1 census functions with 2+ answers; 412 load in the sandbox AND their exact text is found in a package file (16 not found are out).
- Split by package, seed 7: 70% of packages DEV, 30% HELD. S twins: split by S package, seed 8. A twin pair whose two packages fall on different sides is MIXED (reported separately, never tuned on).
- BAD: up to 10 automatic mutants per function (18 operator kinds, round-robin, seeded): 3,278. Hard twins from S: pairs with the same output on the 480 stored inputs but different source: 323 differ somewhere on the 2,486 stored inputs (BAD), 15 do not (UNKNOWN).
- GOOD: up to 6 meaning-preserving rewrites per function (terser pretty / rename / minify with keep_fnames, if-swap, ternary, for->while, De Morgan, != -> !(==), commute ==, reorder constant declarations, inline constants): 1,494.
- C twins: pairs of different C functions with the same 64-input census fingerprint: 60 (UNKNOWN; reported, no line).
- The new version is the package with the function text replaced in its file (load hook, no file written). If the new process does not show the patched text, the item is "unbuildable" and listed, not counted.

## Comparison rules (declared)
Per call, compared as one string: return value (deep: type, -0, NaN, key order, class name, Map/Set/Date/RegExp/typed arrays, holes; function values compared by arity only),
thrown error (constructor name + message; V8 messages that quote source text, like "x is not a function", have the quoted text removed), timeout,
Promise result (awaited 150 ms), arguments after the call (mutation), the log of calls to callback inputs, and one level of probing
(a returned function is called on 5 fixed inputs; a returned object's methods, up to 8, are called on 3 fixed inputs).
Math.random is reseeded before every call, Date is frozen.

## Judge budget (declared)
- At most 600 calls per version per judgement: phase A <= 300 inputs from the OLD text only (type guessed from usage, mined literals, edge values, generic mix), phase B <= 300 difference-seeking inputs (literals that differ between old and new, novelty-guided mutation of phase-A inputs). 300 ms per call.
- Old runs in two fresh processes on the same call sequence. Inputs where the two old runs disagree are flaky and ignored.
- DIFFERENT only with a witness: an input where both old runs agree and new disagrees. A witness that rests on a timeout is re-run with a 3 s timeout.
- CAN'T JUDGE when: old does not load / function not found; more than 25% of inputs flaky; old shows fewer than 2 different outcomes over all inputs and no witness (no signal).
- Otherwise SAME.

## Ground truth (offline oracle)
- Oracle = at least 10x the judge: about 6,000+ calls per version (judge families with 8 other seeds, deeper random values, small exhaustive strings over mined characters, 3,000-step difference search; for S items also the 2,486 stored inputs). Cap 120 s per version; capped items are marked.
- Truly DIFFERENT = a confirmed witness from judge or oracle. Run on every item the judge does not call DIFFERENT.
- BAD items that no oracle separates are "maybe equivalent". They are counted in NEITHER misses NOR catches. I hand-check a seeded sample of 20 and report the share that is truly equivalent.
- A GOOD item with a confirmed witness is hand-checked: if the rewrite really changed behaviour (rewriter bug), it is removed from the GOOD set and listed; if the difference is a judge artifact (flakiness, timing, names), it counts as a false alarm.
- S hard twins whose stored difference does not reproduce in my harness and that the oracle cannot separate: listed, not counted.

## Metrics (reported for DEV and HELD; pass lines judged on HELD only, once)
- Miss rate on truly-different mutants = judge SAME / (truly different and judged), with exact 95% (Clopper-Pearson) upper bound.
- Miss rate on truly-different hard twins (separately).
- False-alarm rate on GOOD (judge DIFFERENT with no real behaviour change).
- CAN'T JUDGE share, with reasons.
- Seconds per judgement (median, p95).

## Pass lines (toy-level target, HELD only)
- L1: 0 misses on held-out hard twins (S stwin_diff, HELD). MIXED pairs reported with the same line, separately.
- L2: mutant miss-rate 95% upper bound <= 1.0%. Note: with about 600 held mutants even 0 misses gives an upper bound near 0.6%, so the owner's example of 0.5% cannot be reached on this held-out size; I also report against 0.5%.
- L3: 0 false alarms on held-out GOOD changes.
- L4: CAN'T JUDGE share <= 10% of held-out items.
- L5: median <= 10 s and p95 <= 60 s per judgement.
Any change after seeing a result is marked [POST-HOC]. A FAIL stays a FAIL.
