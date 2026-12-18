# M3: the thinker v0 (THE MODEL, part 2) (2026-11-23 night)
(Written by a helper agent; saved by the main session. Main session read results_thinker_test.json: matches.)

## Summary
1. A graph transformer in numpy (own forward/backward, Adam, gradient check 2e-8), 0.88M params, heads ADD / CUT / REALISE / CONFIDENCE, trained by DENOISING (mix of damage types) on 2,500 train programs; tested on 400 held-out.
2. Data: INTERIM graphs from layers2 programs (the model/spec graphs were not ready in time), binder-free toy programs only.
3. CUT: 88.1% of top-1 cuts accepted by the checker (pass line 70%: PASS); but vs the old linear model only +1 point (65.8 vs 64.4 top-1 old cut): pass lines P1, P2 FAIL.
4. ADD (next statement): 97.8% top-1 vs 66.8% frequency. REALISE: 69.1% vs 21.3%. PASS.
5. CONFIDENCE works: AUC 0.92; top half by confidence accepted 99.0%; visible give-up when low.
6. A second round after a checker reject: 88.1% -> 92.9% accepted.
7. Variant with the checker's forward score as input: 99.9% accepted at top-1, 72.8% exact old cut.
8. HONEST: the graph EDGES did nothing (no-edges ablation within 1 point): graph context is not shown to help yet. Child specs come from inversion, not a learned head. Checker = evaluator test, not Lean.
9. Not done: REUSE head, child-spec head, real model/spec graphs, end-to-end with the tiny1 realiser on big 40.

## Files (model/thinker/)
PASS_LINES.md, net.py, thk.py, feats.py, train.py, eval.py, baselines.py, dump.ts, thinker.npz, thinker_fwd.npz, results_*.json.
`python train.py 35 thinker 96`; `python eval.py thinker test`.
