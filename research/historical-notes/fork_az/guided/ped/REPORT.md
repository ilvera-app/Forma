# PED: exact-world pedagogy study (2026-12-07)
This is maths about teaching in a toy world (6 yes/no inputs, 64 input rows). It is NOT a result on real code.
Pass lines were written first: PASS_LINES.md. Code: td.c, td_milp.py, ped2.py, ped3.py, treeenum.c, bits.py, an2.py. Data: res_*.json, res3.json, td_perm.txt.

## Verdict (one line)
Pedagogy PASS LINE FAILED (19% fewer examples, needed 25%); max-bisecting rulings PASS LINE FAILED (1.3x and 1.5x, needed 2x). The teaching-dimension and bits numbers are exact or measured; the idea that a learner who models the teacher gets a big extra gain is NOT shown (19%).

## 1. Teaching dimension (exact)
World H = 27,234 functions (min program size <= 8). TD(f) = fewest examples that leave f the only consistent function. Exact search (branch and bound on the hitting-set), cross-checked on 8 functions by a second exact method (MILP): same answer 8 of 8.
Full run of all 27,234 was too slow (some functions take minutes). I ran a RANDOM SAMPLE: the first 770 of a fixed random order; 769 solved, 1 overflow bug (skipped, f=2540). Not all functions.
- mean 8.40 (95% CI 8.32 to 8.47), median 8, min 6, max in sample 20.
- spread: 6:4, 7:111, 8:367, 9:203, 10:43, 11:38, 12:2, 20:1.
- Simplest functions are the worst: the earlier first run (all 8 smallest, exact) gave TD 20 for the 6 variables and 21 for constants (they have many near twins: 4 rows apart). Only these few are above log2|H| = 14.73.
- Info floor log2|H| = 14.73 bits. A teacher who knows f needs ~8.4 examples on average, below 14.73 because one example can carry more than 1 bit (the label is not a fair coin). So the floor is not a lower bound for a teacher; it is for a blind questioner with 1 bit per answer.
Not hand-checked: why single variables need 20 (the search found many other functions that differ from them in only 4 rows; that is the likely reason, I did not verify it by eye).

## 2. Literal vs pedagogical learner (400 random targets, same targets all runs)
Teacher = best-first (picks the example that most raises a literal learner's belief in f; ties random). Learner "right" = its chance of guessing f >= 0.9. Pedagogical = Shafto-style recursion, alpha=4, levels 1,2,3 (set before looking). Literal: random consistent, smallest program, prior 2^-size.
Mean examples needed (best-first teacher): random 9.40, prior 9.39, smallest 8.92 (best literal), pedagogical level1 8.64, level2 7.59, level3 7.19.
Ratio to best literal (smallest), 95% bootstrap CI: L1 0.969 [0.957,0.980]; L2 0.851 [0.836,0.866]; L3 0.807 [0.791,0.822].
- Pass line (>= 25% fewer, CI upper < 0.75): **FAIL**. Best is 19.3% fewer. Versus the prior-only literal learner it is 23% fewer (0.766), still not 25%.
- Control, shuffled teacher: level3 ratio 1.012 [0.987,1.037]: gain gone (good, the gain comes from modelling the teacher). Levels 1 and 2 keep 6 to 9% gain even there (0.939, 0.913), so some of their gain is not teacher modelling.
- Noisy teacher (20% random examples): level3 0.803 [0.786,0.819]. Noise line (>= 10%) passes. Gain does not shrink with noise.
- Under the shuffled teacher everyone needs ~25 examples; best-first teacher needs ~9. So WHO picks the examples matters about 2.7x, the learner's cleverness about 1.2x.
Hand check: target 1465, first example leaves 10,857 functions; I counted again by brute force in python: 10,857. Same.
Not tried: more than 3 levels, other alpha, other thresholds (0.5 threshold gives 0.822 for level 3, same story).

## 3. Taste polytope
7 exact features (size, depth, branches, distinct variables, duplicate subterms, constants, distinct operators). Checked on x0 AND x1 by hand (rows match). Programs: all trees up to size 8 (757,876 at size 8; 3,164 functions have >= 3 different feature rows; 200 held out, rest used for rulings). Features divided by their spread. True weight = random direction, 30 of them. Learner = 4,000 particles on the sphere, centre = mean. Goal: argmin program of centre = true argmin on >= 90% of 200 held-out functions.
Rulings needed (mean over 30; ratio random/bisect with 95% CI):
| noise | random pair | max-bisect pair | ratio | CI |
|---|---|---|---|---|
| 0% | 15.1 (median 11) | 11.3 (median 12) | 1.33 | [0.95, 1.84] |
| 10% | 34.1 (median 23.5) | 23.1 (median 14) | 1.47 | [0.92, 2.42] |
- Pass line (>= 2x at both noise levels): **FAIL** at both. CI includes 1.0 (no proven gain at all). Bisect was better on 14 and worse on 14 of 30 at 0% noise.
- Lower bound reference d-1 = 6. Many runs needed fewer than 6 (min 1 ruling), because the goal is 90% agreement on held-out functions, not the exact weight. Goal is easy for some weights. Mean is about 2x the lower bound.
- Volume per ruling (noiseless only): max-bisect cuts the volume by exactly 1.00 bit per ruling (half). Random pair 0.70 bit per ruling (0.89 in the first 5). So bisecting really is better per ruling, but that does not turn into 2x fewer rulings for this goal.
- Noisy bits per ruling not reported (my number there is not a clean volume ratio). Ceiling at 10% noise is 1 - H(0.1) = 0.53 bit.
- Bug found and fixed on the way: first version double counted evidence after resampling; it made noisy bisect look worse than random (73 vs 41). Fixed run is the one above; old run kept as res3_v1_buggy.json (do not use). The particle method is an approximation.

## 4. Bits per teaching move (best-first teacher, 400 targets, uniform prior)
| move | bits delivered | channel cost to say it | note |
|---|---|---|---|
| example | 1.57 mean (first 1.21, best 4.52); mean 9.4 examples to pin f; 14.73/9.4 | 6 bits for which input + 1 label | can exceed 1 bit |
| hint (my reading: f revealed on a half-cube, e.g. x0=1, 32 rows) | best of 12 hints: 14.42 of 14.73; average hint 11.37; two best hints 14.73 | log2 12 = 3.6 bits to name it | one hint nearly names the function; hand check f=1465: 10 functions left (x0=1 half), 8 (x0=0 half) |
| ruling | 1.00 (max-bisect), 0.70 (random pair) about the weights | 1 bit answer | tells taste, not function |
| name | 14.73 (uniform code); size code 15.04 for the sample | the whole code is the move | all in one move |
Plain reading: hints are the best bits per move, a name is the same but costs the most to say, examples are 1.6 bits each, rulings at most 1 bit. A hint is 32 labels at once, so it is not cheap in raw data (35.6 raw bits).

## What I think this says (labelled proposals, not proven)
- A teacher who chooses examples helps a lot (2.7x). A learner who models the teacher adds ~20%, below the 25% line.
- Teaching taste by A/B rulings: choosing the pair well does not clearly beat random pairs for this goal.
- No test on real code. Weak points: only one prior (2^-size), alpha fixed at 4, one teacher type, 30 weights, one hidden-weight family, TD is a 769-function sample.

## Honest limits
TD not full world. One overflow bug in the TD tool on 1 function (skipped). Thresholds (0.9) were fixed before; other thresholds give the same story. Held-out accuracy at 0 rulings for a random weight is 0.14, so goal is not trivial but is easy for some weights.

## 3 next ideas
1. Teacher moves = hints (half-cube reveal) plus rulings; measure a mixed teaching script against examples only.
2. Test the pedagogy gain with a teacher that is itself noisy about the learner's prior (wrong prior) to see if the 19% survives.
3. Taste goal on a stricter target (the exact weight, or 99% agreement) where bisecting should matter more.

## Drop this line if
The pedagogy gain stays under 25% with other alphas and levels, and bisect stays under 2x with a stricter goal: then the "lesson = code word" idea adds nothing over plain good examples.
