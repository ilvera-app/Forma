# N6 pass lines (written BEFORE any result)
Data: night2/a prepare(): 6,845 functions, H = output id per probe (0 = junk/throw), train = S['tr'] (3,000), test = night2/a/test.pkl TQ (183 queries, same candidates as N2-A).
Label: B_j = (H_j>0) 1,262-bit "useful answer" profile. Predictor: ridge from source words + graph features (train only). Predicted profile P.
Arms (MRR, 95% bootstrap over concept groups): REAL = cosine of true profiles (ceiling of this target); PRED; SHUF = predictor trained on shuffled labels; W2 words (N2-A, 0.329); FUSE = words + PRED (z-scores added).
K0 early kill: REAL MRR < 0.20 -> stop, target too coarse; report FAIL.
P1: PRED MRR >= 0.20 and PRED - SHUF has lower CI > 0.
P2: PRED - W2 lower CI > 0 ("meaning predicted from code beats words").
P3: FUSE - W2 lower CI > 0 (useful extra signal).
T2 (curriculum): predictor trained on the smallest 1,500 train functions (by source length) vs random 1,500; evaluated on queries whose source is above test median length.
  Pass: small-trained MRR >= random-trained MRR - 0.01 AND small-trained - SHUF lower CI > 0. Else FAIL.
Hand check: read 10 PRED top-1 hits and 10 misses before writing the verdict.
Anything else = FAIL. No lines moved after numbers.
