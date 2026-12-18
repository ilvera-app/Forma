# TP2 PASS LINES (written BEFORE the final runs, 2026-11-27)

Question: does a reasoning core that STARTS from transplanted Qwen2.5-Coder blocks beat the SAME core from random init, on libraries it never saw?

## Fixed set-up (not changed after seeing final numbers)
- 181 functions, 20 libraries. Held out by LIBRARY always (no node of a test library is ever in training; the PCA / surgery also use train nodes only).
- Main test = 5-fold CV grouped by library (every function is tested once, 181 tested). Extra: the official lp1 split (14 train / 6 test libraries).
- PRIMARY targets (9, chosen now by size, not by result): in_has_fact, b_throws_often, b_bool, b_str, b_const_out, sk_type_ok, sk_gate_pass, sk_prove_ok, b_str_shorter_eq.
  Other targets (in_bug, b_num, b_list, ...) are trained but only listed, because they have too few positives.
- Arms, same data, same steps, same seeds, same lr rule: TRANSPLANT, RANDOM init, SCRAMBLE (transplanted weights with entries shuffled: same scale, no structure), MLP floor (no blocks).
- Hyper-parameters (lr, steps) are chosen ONCE per arm on an inner validation split of TRAIN libraries only, never on test libraries.
- Metric: AUC (threshold-free, main) and accuracy (also shown, next to the majority-class accuracy). SE = paired bootstrap over LIBRARIES (cluster), 300 resamples, seeds averaged first.

## PASS (needs ONE of A or B; plus gate G)
- G (gate, must hold or the whole thing is "no learning"): the best arm beats the majority-class accuracy on >= 5 of 9 primary targets, and mean AUC > 0.60.
- A: TRANSPLANT beats RANDOM by more than 2 SE in AUC on >= 2 of the 9 primary targets (in the main CV test), and is not worse by > 1 SE on any primary target where it is not better.
- B (data efficiency): TRANSPLANT trained on 50% of the train libraries has mean primary AUC >= RANDOM trained on 100% (difference > -1 SE of the mean-AUC difference).

## FAIL / not shown
- If neither A nor B holds: "transplant does NOT beat random init here". Reported as such. Also reported if SCRAMBLE or MLP floor equal TRANSPLANT (then the gain, if any, is not from the structure of the weights).
- Wins on a single target, or only on the official split but not on the CV test, are NOT a pass.
- Round curve (accuracy / AUC by refinement round 1,2,3) is reported; "rises round by round" is claimed only if round 3 > round 1 by > 2 SE on mean primary AUC.
