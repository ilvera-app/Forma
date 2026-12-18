# PED pass lines (written BEFORE any result). Exact boolean world only: maths about teaching, NOT a result on real code.
World H = 27,234 functions of 6 booleans with min program size <= 8 (64 inputs).
P1 Teaching dimension TD(f) = min examples making f the only consistent function in H. Exact (IDA* hitting set). Report distribution, mean, max vs log2|H|=14.73. No pass/fail; the check is that the exact search finishes for all f and a brute check on 200 random f (verify the found set is unique-consistent and no set one smaller works by a second method) agrees.
P2 Literal vs pedagogical. Teacher = best-first (argmax of literal posterior of f after the example; ties random). Learner "right" at step k when its chance of guessing f >= 0.9.
   PASS if the pedagogical learner (best level of 1,2,3, alpha fixed 4, chosen BEFORE seeing, no tuning on results; all levels reported) needs >= 25% fewer examples (mean, paired, 95% bootstrap CI of the ratio must stay below 0.75) than the BEST literal learner (random / smallest / prior 2^-size).
   CONTROL: same learners with shuffled teacher (random inputs). Pedagogical gain should vanish there (ratio CI includes >= 0.9). If gain stays under shuffle, the gain is not from teacher modelling: not a pass.
   NOISY teacher: with prob 20% the teacher gives a random input instead. Report only; pass line for noise: pedagogical still beats best literal by >= 10%.
P3 Taste polytope. 7 exact features. Learner = particle posterior on the sphere of weights. Goal: argmin program (feature-equal) of centre weight = argmin of true weight on >= 90% of 200 held-out functions. 30 random true weights per condition.
   PASS: max-bisecting pair needs >= 2x fewer rulings (mean ratio random/bisect, bootstrap CI lower bound >= 2) at 0% AND at 10% noise. Lower bound reference: d-1 = 6 (cone in R^7). If bisect needs fewer than 6 that is fine (goal is 90% agreement, not exact weight) but must be reported.
P4 Bits per move reported for example, hint (one subcube: fix 1 variable, reveal f on 32 inputs; my reading of "input class"), ruling, name. Descriptive; no pass line.
Kill rule: any number I cannot hand-check on examples is not reported as a result.
