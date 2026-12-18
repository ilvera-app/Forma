# PRED1 pass lines (written BEFORE any result, 2026-12-09)
Data: g2 verified units (single string input, 1,863 probe inputs; each unit same answer as original export on all). Sample 480 probe inputs (160 each from the old example set, test set, fresh set; fixed seed) with real outputs recorded under node --permission.
Split: leave-library-out folds. Library group = connected components over (same package, same repo, same repo owner, same author, dependency link either way). After that, any test function whose source 4-gram overlap (containment either way) with ANY training function is > 0.5 is dropped from the test side (near-copy). Leak test: score again with the target's own label/behaviour removed (own row in the neighbour table must not matter) -> must equal.
Task A (output on held-out inputs, zero-shot from storage form only): exact match rate and per-type partial credit (type match, length bucket, char similarity).
 A1 PASS if best form beats best of {majority constant, nearest-by-name} on exact match by >= 3 points with 95% interval (over libraries) above 0.
 A2 control: shuffle form->behaviour pairs across functions: must fall to baseline level (within 1 point).
 A3 upper bound: running the original = 100% (checked).
 A4 few-shot: nearest behaviour fingerprint on k revealed (input,output) pairs, k=0,1,2,4,8,16,32; PASS if gain k=8 over k=0 >= 10 points.
Task B (properties + behaviour class): predict output type, pure/det, idempotent, length-preserving, case-invariant, trim-invariant, shrinking, throws-often, plus "which stored behaviour class" (top-1/top-5) for functions whose class has a member in another library group.
 B1 PASS per label if balanced accuracy beats the majority/prior by >= 5 points with interval above 0; B2 class top-1 PASS if >= 2x name-nearest and >= 10%.
Calibration: AUC of confidence for "correct" and ECE; PASS if AUC >= 0.70 and ECE <= 0.08.
Data efficiency: accuracy vs number of training library groups (6 sizes, 5 draws); fit linear-in-log, saturating, exponential with bootstrap intervals; "compounds" means a faster-than-log fit wins by AIC AND the slope per doubling does not fall with size. Otherwise stated as NOT compounding.
Task C continual: stream library groups in 8 stages; arms: plain fine-tune, surprise-weighted, replay buffer, replay+sleep (consolidation + fresh-input audit); forgetting = accuracy drop on earlier stages; forward transfer = accuracy on stage t+1 before training on it. PASS if replay arms forget >= 50% less than plain AND forward transfer > 0 with interval.
Honest rule: any line missed is reported as FAIL.
