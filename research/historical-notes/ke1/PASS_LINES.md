# KE1 PASS_LINES. Written BEFORE the final runs. Never changed after.

Corpus for the library: solved programs (accepted by the checker, train projects only, from l3/out/cand_r1-r4) + real training programs (w2/data2 old_real2, old_realcall) + widened-language programs (syn1, syn_all2, syn_w2a). Random generated programs (old_g2a, old_g2b) are rewritten but not used to choose concepts. Held-out items are never used to choose concepts.
A library concept = a typed program piece with holes, found by compression (own simple Stitch-style search). It is only kept when a behaviour check (node, core1 evaluator) shows: not the identity of an input, not a constant, no unused input, no node that can be removed without changing behaviour.

PASS (all must hold; a miss is FAIL for KE1 as a whole, never rounded):
K1 LIBRARY: >= 30 concepts, each used by >= 5 different programs of the corpus AFTER rewriting (counted on the full rewritten corpus).
K2 SIZE: total node count of the mining corpus (solved + real + widened) falls >= 20 percent after rewriting with the library.
K3 FACTS AND LAWS: every concept that the core1 evaluator can run has a table and mined facts; >= 5 laws proven in Lean (kernel accepted, standard axioms only); every planted false law rejected.
K4 VALUE, sampling proxy: the net trained on the rewritten corpus (+ concept tokens, replay of original data, same start net, same steps, same batch, same learning rate schedule) scores on the sampling proxy (same items, same sampler, K 96, R 4) at least +3.0 points above the control (same start, same steps, original data), AND the gain is larger than the spread of two control runs (two training seeds) on the same proxy. WRONG (accepted but not equal to the true function) = 0 in all runs.
K5 VALUE, 12-layer loop: loop right (treatment) > loop right (control) by more than 5 roots of 186 (the noise measured in L3), WRONG 0. If the loop is not run, K5 is FAIL (not run).
K6 EXPORT: library file + document for nc1 written; a round trip test: each concept expanded back to base tokens gives the same program as the original (all concepts, 0 mismatches).
K7 WAKE-SLEEP: after one more round (solve again with the library, compress again): library grows by >= 5 concepts (or the corpus gets >= 3 percent smaller again) AND the sampling proxy of round 2 >= proxy of round 1 (no fall). If the second round is not run, K7 is FAIL (not run).

Noise rule: the proxy has 600 items; one standard error is about 2 points. A gain below +3.0 or below the control spread is a FAIL even if it is positive.
