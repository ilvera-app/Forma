# ALGO1 pass lines (written 2026-12-08 BEFORE any ALGO1 number)
Worlds: A = boolean, 6 variables, ops not/and/or/xor, consts F/T, behaviour = 64-bit truth table (exact, complete domain).
        B = 8-bit unary integer world (256 inputs), later round.
Real pool functions (method 3 on real code): NOT planned tonight unless time is left; if not done it is reported as NOT DONE.
"Distinct" is measured at three levels (all reported, the line uses D2):
 D1 = AC-canonical tree text (and/or/xor flattened and sorted).  D2 = D1 after removing double negation (not not x) = "normal-form distinct".
 D3 = D2 with variables erased (shape only).  A variant is a "verified algorithm" only if it passes tier V1 (below).
Verification tiers: V0 = engine word equals target. V1 = independent Python row-by-row evaluator of the STORED TEXT (re-parsed) equals target on all 64 rows (complete domain = exact).
 V2 (world B only) = also random+boundary at 16/32/64 bit under both shift rules.
LINES (round budget: <= 25 min each, several rounds):
 L1 coverage: >= 500 behaviours (world A) with >= 20 distinct (D2) verified algorithms each.
 L2 shape diversity: >= 300 behaviours with >= 10 distinct D3 verified algorithms.
 L3 diversity vs control: for the same behaviours and the same number of variants per behaviour (10), mean pairwise structural distance
    (1 - Jaccard of canonical subterm sets) of NEW variants >= control mean + 0.15, and per-behaviour paired: new > control in >= 90% of behaviours.
    Control = shallow twin factory analogue: minimal program + 1-3 random single-node shallow rewrites (commute, reassociate, double negation, one-step De Morgan, one-step distribute).
 L4 correctness: 0 wrong variants in the independent re-check (V1) of ALL exported variants, and 0 in a second independent check with a different evaluator (C-compiled recheck or numpy) on a random 20k sample. Audit is complete-domain, so the error bound for "stored fact wrong" is 0/N with 95% upper bound 3/N.
 L5 methods: every method reports its own yield (new D2 variants per 1000 candidates) so we can see which method matters; at least one of {laws-saturation, decomposition, mutation/MAP-Elites} must beat plain enumeration (<= size 8, all trees) in mean D3-distinct per behaviour.
 L6 cheaper forms: a cost win = DAG op count (hash-consed) strictly below the exact minimal TREE size. Report count. Each win must be re-verified, and a hand check of >= 5 (sharing wins are KNOWN technique; label "known: sharing", not "new algorithm").
 L7 export: stable documented files in export/, updated every round, readable without our code (jsonl/csv + README).
 L8 world B (if reached): >= 100 behaviours with >= 5 distinct algorithms across >= 3 different classes (straight-line / loop / recursion / table).
Never round a miss into a pass. Controls: random program-per-behaviour baseline (L3), enumeration baseline (L5).
