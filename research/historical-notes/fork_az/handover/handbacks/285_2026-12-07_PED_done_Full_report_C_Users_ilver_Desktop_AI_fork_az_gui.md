time: 2026-12-07T18:53:46.416Z
source: agent-a5c7ff487549f9714.jsonl
(helper output, saved verbatim; not owner text)

PED done. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\ped\REPORT.md (pass lines written first in PASS_LINES.md). This is maths in the toy boolean world (6 inputs, 27,234 functions), NOT a result on real code.

VERDICT: both main pass lines FAILED. Pedagogical learner gives 19% fewer examples (needed 25%). Max-bisect rulings give 1.3x and 1.5x (needed 2x).

1. Teaching dimension (exact, but only a RANDOM SAMPLE: 769 functions solved of 27,234, because some searches take minutes; 1 skipped on a tool overflow bug). Mean 8.40 (95% CI 8.32 to 8.47), median 8, range 6 to 12, plus single variables need 20 and constants 21 (from the exact first run on the 8 simplest). The info floor is log2|H| = 14.73. A teacher who knows f needs fewer, because an example can carry more than 1 bit. A second exact method (MILP) matched on 8 of 8 functions.

2. Literal vs pedagogical (400 targets, best-first teacher, "right" = chance of guessing f >= 0.9, alpha=4, levels 1 to 3 fixed beforehand). Mean examples: random 9.40, prior 9.39, smallest 8.92 (best literal), pedagogical level 1/2/3 = 8.64/7.59/7.19. Level 3 vs best literal: ratio 0.807, CI [0.791, 0.822]. FAIL. Control with a shuffled teacher: level 3 ratio 1.012 (gain gone, good), but levels 1 and 2 keep 6 to 9% there. Noisy teacher (20% random examples): level 3 ratio 0.803, which passes the 10% noise line. Who picks the examples matters about 2.7x (shuffled ~25 examples vs best-first ~9). The learner's cleverness matters about 1.2x. I re-counted one target by brute force and it matched.

3. Taste polytope (7 exact features, 30 random true weights, goal = 90% argmin agreement on 200 held-out functions). Mean rulings, random vs max-bisect: 0% noise 15.1 vs 11.3 (ratio 1.33, CI [0.95, 1.84]); 10% noise 34.1 vs 23.1 (ratio 1.47, CI [0.92, 2.42]). FAIL at both. The CI includes 1.0. Some runs needed fewer than the d-1 = 6 lower bound, because the goal is 90% agreement, not the exact weight. Max-bisect does cut the volume by exactly 1.00 bit per ruling, against 0.70 for a random pair. That does not become 2x fewer rulings for this goal. I found and fixed a double-counting bug after resampling. The buggy first run is kept as res3_v1_buggy.json and must not be used. The particle method is an approximation.

4. Bits per move (uniform prior): example 1.57 bits on average (first 1.21, max 4.52; 9.4 examples to pin f). Hint, which I read as "reveal f on a half-cube of 32 rows": the best of 12 gives 14.42 of 14.73 bits, average hint 11.37, naming costs 3.6 bits. Ruling 1.00 bit (max-bisect) or 0.70 (random). Name 14.73 bits in one move. I did not report noisy ruling bits, because my number there is not a clean volume ratio.

Limits: TD is a sample. One prior (2^-size), one alpha, one teacher type. Not tested: more than 3 levels, other alphas. I did not verify by eye why single variables need 20 examples.

Processes killed, no files outside guided/ped/ changed, disk fine. Large temp files (trees8.bin etc.) deleted; the code regenerates them.

Next ideas: (1) hint plus ruling mixed teaching scripts vs examples only; (2) test the pedagogy gain when the learner's prior is wrong; (3) a stricter taste goal (exact weight or 99%) where bisecting should matter more.
Drop this line if the pedagogy gain stays under 25% with other alphas and levels, and bisect stays under 2x with a stricter goal.
