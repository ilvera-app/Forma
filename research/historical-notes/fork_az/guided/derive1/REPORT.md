# DERIVE1 report (2026-12-09). Plain words. Pass lines were written first: PASS_LINES.md.
Question: can we DERIVE what a new function does (from its structure + known parts), instead of looking up a similar one? Test set: the 5,182 no-twin functions (no stored function behaves the same). Same folds as PRED1 (whole library groups out, near-copies removed). 95% ranges are over library groups.

## What I built (read this first, it matters)
- A partial interpreter (interp.js, my own tree-walker, runs under `node --permission`, the function text is only PARSED, never eval'd). It runs what it knows: string/number/array/object builtins, the helpers and constants that sit in the same unit file, closures, loops, try/catch. Anything else (outside modules, unknown names, `this`) is marked UNKNOWN. UNKNOWN in a branch = stop (policy "abort"; also tried "assume false" / "assume true"). If the result has an UNKNOWN inside, it is not counted as a prediction.
- It uses NO labels and NO other function's behaviour. Nothing is learned. The "table of known parts" is: the engine's own builtins + the code of the unit itself.
- Honest meaning: this is "run the code with a restricted interpreter". What it measures is how much of behaviour is fixed by the code plus a small set of known parts. It is not a learned model and it is not "prediction without reading the code". PRED1 predicted from similarity; this predicts from execution.

## Pass lines and verdicts
| line | result | verdict |
|---|---|---|
| P1: no-twin exact >= 20% and range above PRED1 best (F6 10.3) | derive 92.2% [88.6, 94.5] (all positions); informative positions 92.0 [88.4, 94.4]; PRED1 F6 on same set 10.3 [9.2, 11.5] | PASS (literal line). See caveat above. |
| P2: property accuracy +5 over F4 on no-twin | mean over 7 labels F4 0.787 -> 0.980 (+19.3); every label +6.8 to +37.9 with ranges above 0 | PASS, but labels were read from stored types at understood positions (derived string equals stored string at 99.5% of them; the other 0.5% leak a bit). Not a clean test. |
| C: curve slope per doubling >= 2x PRED1 (+1.4, so >= +2.8) | derive part 0.00 per doubling (flat: it needs 0 libraries); hybrid with lookup fallback +0.01 [-0.01,+0.03]; lookup alone (F2+F4) on no-twin +0.50 [+0.40,+0.59] | FAIL as written. No curve to fit: derivation does not learn from libraries. Log fit beats linear, saturating, exponential for lookup (AIC -88.7 vs -68.7/-86.3/-86.7). |
| Idea 2: type/length constraints raise exact and calibration | exact 10.32 -> 10.10 (struct type), 10.13 (+length), 10.10 (interpreter partial type); AUC .845 -> .845/.842/.845; ECE after Platt .015 for all | FAIL. No gain at all. |
| Idea 3: reconstruct no-twin functions from spec + pieces | 51 of 4,655 (1.1%) verified on 480 and on 200 fresh inputs, from 2 revealed pairs, 100 builtin pieces + 250 library units per fold, up to 3 pieces. 18 used a library unit. Candidates that matched the 2 pairs: 856 (18%), 805 of them failed the 480 check | small; no pass line was set. |

## Table A: exact match on the no-twin functions (all 480 positions, percent, range over groups)
| predictor | no-twin | all functions | has twin |
|---|---|---|---|
| majority constant | 6.6 [5.8, 7.2] | 11.3 | 17.7 |
| PRED1 F6 lookup (recomputed here) | 10.3 [9.2, 11.5] | 26.2 | 47.9 |
| derive, parts level 1 (builtins + unit helpers), abort | 79.6 [74.6, 83.5] | 83.3 | 88.2 |
| level 1, unknown branch = false | 81.7 [76.7, 85.7] | | |
| level 1, unknown branch = true | 81.1 [76.2, 85.1] | | |
| level 2 (+ typed arrays, URL, Buffer, Intl, TextEncoder, atob...) | 84.2 [79.3, 87.7] | 87.9 | |
| level 3 (+ classes, new, prototype), abort  = MAIN | 92.2 [88.6, 94.5] | 93.9 [91.5, 95.6] | 96.3 |
| level 3 hybrid (derive where understood, else F6) | 92.3 [88.6, 94.6] | 94.3 | 96.9 |
| level 3 but only the function text (no helpers, no constants of the unit) | 41.5 [37.5, 45.3] | | |
Controls: shuffled (each function gets another function's derived outputs) 1.9 (no-twin), 4.0 (all): collapses. Leak test: derive uses no labels, so deleting the target's own label cannot change it (true by construction; the fallback is trained on train libraries only).

## Details
- Fidelity: when the interpreter understands a position it is right 99.5% of the time (no-twin 99.2%). It understands 92.7% of the positions of no-twin functions; 92.2% of no-twin functions are understood on 95%+ of positions. Where it does NOT understand, the lookup fallback is right 4.9%. Calibration of the hybrid: "understood" flag AUC 0.95, ECE 0.0007 (two-level, cross-fitted). Raw lookup AUC 0.845, ECE 0.26 (0.015 after Platt).
- Parts curve (the real "growth" here): level 1 -> 2 -> 3 gives 79.6 -> 84.2 -> 92.2 on no-twin. Each group of added parts bought +4.6 and +8.0 points, with zero libraries and zero training. Adding classes was the biggest.
- Why the rest fails (level 3, all 10,109, 693 not fully understood): unknown branch 266 (+52 at load), `.constructor`/`.prototype`-style access 65, loops past the step cap 36+18, `for..of` over unknown 24, slow 17, `Function` 12, outside calls (createHash, exec, apply, from...) ~60, private fields 11, tagged templates 4. Mostly code that depends on things outside the unit.
- Where understood but wrong (48 functions below 90%): `Math.random` (shuffled), strict mode (my interpreter is sloppy: assigning to a string index silently passes where the real run throws "X"), classes that extend Node core classes (EventEmitter fields), module state.
- Order of effect: the gain comes from READING the code, not from library count. With only the function text (no helpers) it falls from 92.2 to 41.5.
- Not done: derived idem/length-preserving labels (need re-runs); type emission from the interpreter (so P2 is not fully clean); guess policies at level 3; synthesis with learned pieces or deeper spec.

## What this says
1. The no-twin wall in PRED1 was a wall for similarity, not for the code: with the code and a small table of parts, 92% of no-twin behaviour is reproduced. Behaviour is almost fully fixed by structure + known builtin parts.
2. That is derivation by execution, not understanding by laws. The laws (type, length) used as constraints on lookup added nothing (idea 2 FAIL).
3. No libraries needed: the curve is flat because nothing is learned. The line "slope >= 2x" is a FAIL as written. The question that matters next is the 8%: parts outside the unit.
4. Reconstruction from spec (idea 3): 1.1% only with a hand-made piece set; the interpreter route is far stronger.

Files: fork_az/guided/derive1/: interp.js (level 1), interp2.js (levels 1-3, src-only), synth.js/synth.py, run_interp.py, evalder.py, constr.py, props.py, curve.py, fail.py, fid.py, base.py; out/interp_*.jsonl, out/*.txt; res_*.pkl; PASS_LINES.md.
