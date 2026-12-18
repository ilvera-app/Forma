# PASS LINES (written BEFORE any result), fork Arena path J, 2026-12-06
A miss is a FAIL. No rounding. Data: night2/a/data.pkl, 3,343 pool functions (same pool as taste/t3: >=300 valid of 450 text probes, >=3 distinct outputs). Equal output = equal hash. Seeds fixed in code.
Twin(q,m) = m agrees with q on >=90% of the probes where q is valid (m must be valid there too).

## J-A  NEGOTIATION (intent as a dialogue: Doer proposes, Asker only judges and gives one counterexample)
Target t hidden. Doer holds candidates = pool minus t's package family. Asker accepts a proposal if Twin(t,proposal).
Targets: 300 random pool functions that HAVE at least one twin among the candidates ("achievable"); also report share achievable.
Doer ranking (same for all strategies): score = (#revealed (x,t(x)) pairs matched exactly, then #candidates it twins ("centroid/popularity")). Proposal = best score.
Strategies (1 round = 1 proposal; max 30 rounds):
 N  negotiation: asker reveals ONE random probe where proposal differs from t (and t(x)).
 Q  best question (strong baseline): doer proposes, then picks x with max output entropy among its top-100 candidates; reveals t(x).
 R  random probe revealed.
 P0 no information: proposals in popularity order only.
Lines (all must hold):
 JA1 N accepted within 10 rounds for >= 80% of achievable targets.
 JA2 mean rounds N <= 1.5 x mean rounds Q (judging is nearly as good as asking the best question).
 JA3 mean rounds N <= 0.7 x mean rounds P0 (the dialogue really adds something over popularity).
Early kill: if P0 accepts on round 1 for >= 60% of targets, the test is trivial: report as KILL.
Hand check: 10 accepted dialogues printed with names.

## J-B  WORLD BANDIT / failure-driven practice (which world to ingest next)
Worlds = package families. Family split 50/50 per seed: query families (never ingested) and world families (ingestible). Budget = 600 functions of ingested worlds (a world is taken whole; stop when the next does not fit; skip ones that do not fit).
Metric: coverage = share of query functions with a twin in memory (on queries NOT seen by the strategy).
Strategies: random order (mean of 20 draws); biggest-first; novelty-greedy (pick world with most functions not twinned by current memory, per function cost; needs no queries; STRONG SIMPLE BASELINE); failure-driven (queries arrive in a stream of 20 per step, up to 200 seen; ingest the world covering the most currently-uncovered SEEN queries per function cost; ties -> novelty); oracle greedy on all queries (upper bound, only to check headroom).
10 seeds. Evaluated on query functions not in the seen stream.
Lines: JB1 failure-driven beats the best of {random, biggest, novelty-greedy} by >= 3 points coverage mean AND in >= 8 of 10 seeds. JB2 failure-driven beats random by >= 5 points.
Early kill: oracle <= random + 3 points => no headroom, report KILL.

## J-C  THE WORLD TEACHES ITS OWN RULER (predict minimal program size without searching)
Data: fork_az/work2/bool10.bin: 331,590 six-variable boolean functions with exact minimal size (ops and/or/xor/not, leaves x0..x5,0,1), sizes <= 10.
Train ONLY on sizes <= 8 (27,234 functions) -> test on held-out sizes 9 vs 10 (all size-9 and an equal random number of size-10; ranking AUC of "is size 10").
Baselines (simple, no learning beyond logistic regression): popcount entropy log2 C(64,pop); ANF term count; number of essential variables; logistic regression on these three.
Learned: gradient boosting on structure features (sorted Walsh spectrum, cofactor distances per variable, symmetry counts, ANF terms by degree, popcount, essential vars) trained as regression of size on <=8, applied to 9/10 (extrapolation).
Lines: JC1 learned AUC >= 0.70. JC2 learned AUC >= best baseline AUC + 0.05. Control: shuffled labels AUC in 0.45-0.55.
Second line (no extrapolation): random 80/20 split of all sizes, R^2 learned >= baseline LR R^2 + 0.05 (reported, JC3).
Early kill: if best baseline AUC >= 0.90 the task is trivial -> KILL (no headroom).
