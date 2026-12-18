# M3 thinker pass lines (written BEFORE any held-out evaluation of the trained model; not to be changed afterwards)

Data: concept graphs = programs of work/layers2 (binder-free core programs; one concept per tree node: type, 6-row table, derived facts).
TRAIN = 2500 programs (sizes 3-14, layers2 train seed 100000). HELD-OUT test = 400 programs (sizes 3-9, seed 500000, no program shared with train);
val = 250 programs (seed 300000) used only to watch training. Test is evaluated with fixed noise: collapse level p in {0.3, 0.6, 1.0}, rows blurred 20%, statements dropped 50%.
CUT candidates for a concept = every cut layers2 can generate (all ops, all var/constant/hole choices; avg ~390 per concept on test).
"Checker accepts" = the evaluator re-composition test of layers2 (hole contracts derived by inversion, op run forward on all 6 rows must give the concept table). It is NOT the Lean proof (too slow for 1.4M candidates).

P1 CUT (old cut is the answer): top-5 >= 2.0 x the frequency baseline (prior of op:pattern given type, from train) on held-out concepts that have the old cut among candidates.
P2 CUT top-1 >= 1.3 x the old linear model (layers2 style, features without the checker's forward score).
P3 CHECKER IN LOOP: share of held-out concepts whose top-1 proposal is accepted by the checker >= 70%.
P4 ADD (dropped statement restored): top-1 proposed statement is TRUE on the table >= 1.3 x frequency baseline precision@1.
P5 REALISE (small concept, one operation): top-1 >= 1.3 x frequency baseline.
P6 CONFIDENCE: AUC of "top-1 cut accepted" >= 0.75; and accepted-rate among the 50% most confident concepts is >= the overall accepted-rate + 5 points.
P7 A second round (checker's last verdict fed back as input, when top-1 was rejected) must not lower the accepted share (>= round 1).
Report only (no line): exact-match-to-old top-1, per size, graph (attention) ablation: model with no edges (all relations = "other").
Any line missed is reported as FAILED.

## Note added before the final held-out (test) run (the lines above are unchanged)
A 1000-step debug run was scored on VAL only (not test). It showed the old linear model WITH the checker's forward-consistency score as a feature
("linf", the layers2 way) gets top-1 accepted ~99%, which the no-forward models cannot match: that score is the checker's verdict on each candidate.
So a second thinker variant "thinker_fwd" (same network, candidate features include the forward score) is trained and reported next to "linf".
P1, P3, P4-P7 are judged on the main no-forward thinker AND on thinker_fwd; P2 is judged against "lin" (no forward) for the main thinker and against "linf" for thinker_fwd (>= 1.0 x, i.e. not worse, plus top-5 >= 1.0 x).
