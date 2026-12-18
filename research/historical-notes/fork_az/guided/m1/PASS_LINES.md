# M1 PASS LINES (written BEFORE any result), 2026-12-07
Data: fork_az/work2/bool10.bin (copy only, read-only): 331,590 six-variable boolean functions, exact min size <= 10. Anything below is a PROPOSAL until a line passes. A miss is a FAIL. No rounding.
Structures defined in MATH.md: (S) spectral code SC(f) = per-level sorted |Walsh| profile (invariant under variable renaming, input negation, output negation); (I) intent cubes = ternary partial truth tables, refinement = meet, entropy of the world set under taste prior mu(f)=2^-size(f); (T) taste field = tropical defect D(t)=sum over nodes (size(node)-minsize(behaviour(node))), descent over textbook-law rewrites.

## M1-A  does the code predict minimal size? (J-C line was AUC 0.70; J-C boosting 0.623, linear 0.654)
Test = size 9 vs size 10 (all size-9, equal random size-10, seed 5). Train = sizes <= 8.
ORBIT-AWARE: every train function whose SC-group (same SC value = superset of its NPN orbit) also appears in test is DROPPED from train. Also a second split: GroupKFold(5) on SC-group over sizes 3..10, scored on the size 9/10 members of held-out folds.
Models on SC (+ANF level profile): boosting regressor, kNN. Baselines (strong simple): (b1) J-C 40 structure features boosting, (b2) linear regression on entropy/ANF terms/essential vars (J-C 0.654), (b3) boosting on SC-free classic counts. Control: shuffled train labels.
 MA1 AUC(SC model) >= 0.70 on split 1 AND on split 2.
 MA2 AUC(SC model) >= best baseline + 0.03 on both.
 MA3 shuffled control <= 0.55.
Early kill: SC AUC < 0.60 on split 1 => stop A, report FAIL.

## M1-B  is the code a class function, and are near-twins near?
 MB1 SC equal on 100% of 20,000 random orbit mates (random perm + input negations + output negation) of random world functions (this is a theorem; a failure = bug).
 MB2 Near-twin: pairs of world functions whose truth tables differ in exactly 1 row (sampled 5,000): median L1 distance of SC <= 0.5 x median L1 SC distance of random pairs. Control: same with SC shuffled across functions.
 MB3 Nearest neighbour in SC space (excluding the same SC-group, 3,000 queries): mean |size difference| <= 0.7 x mean |size difference| of random pairs.
 Report (no line): how many distinct tables share one SC value (collision), number of SC groups.

## M1-C  intent as cubes / sets, refinement, questions
 MC1 (exact, 0 violations): cube image under pointwise and/or/xor/not equals cube Kleene lift (brute force on 3-var world, all 3^8 cubes) ; meet is commutative, associative, idempotent on 20,000 random cubes.
 MC2 (exact, 0 violations): refinement monotone: along 20,000 random refinement chains the world set size never grows, and N(I)=N(I,row=0)+N(I,row=1) always.
 MC3 Question asker: target = function of size 8, 9, 10 (100 each). Questions asked = rows revealed until the consistent world set has exactly 1 function. Strategies: max information gain (uniform prior), max information gain under taste prior mu, random row, fixed order. Line: best info-gain strategy mean questions <= 0.8 x min(random, fixed order).
 MC4 Taste prior helps: on targets sampled from mu (500 targets), mu-gain mean questions <= 0.9 x uniform-gain mean questions.

## M1-D  taste field descent vs plain rewriting
Task: target f of min size 6..9 (random, seed fixed); start = random equivalent program built from the minimal program by random inflating law steps (size up to 18), kept only if size >= min+3. Moves = every sound single-step application of the 44 textbook laws (t4/textbook_bool.txt; direction used only if RHS variables are inside LHS variables) at any position. Success = reaches a program of size = exact min size. Budget = 300 expanded states, same for all.
Strategies: P plain best-first by size (t4 style, STRONG BASELINE); T best-first by taste energy E = D(t) + 0.01*size (D uses exact table sizes of subterm behaviours, size <= 10 known, unknown contributes 0); G greedy descent on E (sideways moves allowed, 300 steps); R random-walk control (300 steps, remember best); T6 = T but table known only for behaviours of min size <= 6 (small memory).
 MD1 T success >= P success + 5 points (200 tasks).
 MD2 T beats R by >= 20 points.
 Report T6, G. HONEST NOTE: E uses the exact world table as an oracle for subterms; a pass shows the FORM of taste (local tropical defect) helps, not that it is learned.

## AMENDMENT (written after seeing that SC has only 119 distinct values over the 331,590 functions, BEFORE any model was run)
SC takes only 119 values, so the "drop train groups seen in test" rule would remove nearly all training data. Because SC is invariant under renaming and negation, leakage from variable-renamed duplicates cannot help an SC model anyway. So: split 1 (train sizes <= 8, test 9 vs 10) is run WITHOUT dropping (primary) and also WITH dropping (reported). Split 2 (GroupKFold by SC group, held-out groups unseen) is the orbit-aware split and is the one that counts for MA1/MA2 together with split 1. Extra report: AUC of the "class-mean oracle" (predict the mean size of the SC group, fitted on ALL data) = upper bound of any model that sees only SC.
