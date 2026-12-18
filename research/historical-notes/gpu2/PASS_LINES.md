# G2 PASS_LINES. Written BEFORE the final runs (grid + whole-project). Never changed after.

Why: G1 showed loss falls with model size but is FLAT with data, and the factory mix was worse than real-only (held loss 1.64 vs 1.44; no-pool loop right 64-93 vs 103-109 of 186).
G2 = fix the DATA (real-like factory, call tokens, distillation) and test again.

Data used in the final runs ("G2 mix", fixed composition, sub-sampled 25% / 50% / 100% for the three data sizes D1 < D2 < D3):
real items (G1 real, both spec variants) + real items WITH project-function calls (d2 train graphs) + real-like factory items (factory2: size mix = real mix, rows made by the loop's own edge-question generator, 75% real-derived programs, deduped, hold-out by structure) incl. factory items that call library functions.
Distillation pairs (cl122, TRAIN projects only = layer projects whose index is not a multiple of 5) are added only in the separate "distill" run.
Test sets: held-out token loss = G1 heldval set (same set as G1, loss 1.44 real-only m4, 1.458 real-only m3). Whole project = E127/E123 no-pool setup (hand pool OFF, CUTINV, LEAFS, LCATCUT, call head, DEC_MAX 200, ORMEMO=1), 12 layer projects (every 5th), 186 roots, learned decoder = my torch net.
Model sizes: m1 H128 L2, m2 H256 L3, m3 H512 L3 (same as G1). Equal training steps in all cells (same B, same steps), so compute differs only by model size.

## Lines
L1  held-out loss of m3 at D3 < 1.40.  (G1 best real-only: m3 1.458, m4 1.441.)
L2  loss falls with DATA: for m3 AND m2, loss(D1) > loss(D2) > loss(D3), every step >= 0.005. Any break = FLAT, reported as FLAT.
L3  loss falls with MODEL size at D3: m1 > m2 > m3, every step >= 0.02.
L4  the factory part helps: m2 at D3 beats m2 trained on the real parts only (same steps, no factory items) by >= 0.01 held-out loss.
L5  call head: teacher-forced on real call items from graphs NOT in training: call-node accuracy >= 30% and false-call rate <= 2% (E120 head: 32% / 1.2%).
L6  whole-project no-pool, m3 at D3 with call head: right > 109 of 186 (task line, E114a) AND right >= (baseline in the same harness with the old numpy net_B + head2) + 5. WRONG = 0 in EVERY run (one WRONG = FAIL).
L7  call head in the loop: right with call head >= right without it (same net, CALLHEAD off).
L8  distillation: whole-project right with the distilled net >= right of the same net without distillation + 5 (E114a noise was +-4..9; less than +5 = NO GAIN).
Noise: whole-project counts move by +-4 with decoder seeds (E114a, E120). A difference smaller than that is called noise, never a pass.
