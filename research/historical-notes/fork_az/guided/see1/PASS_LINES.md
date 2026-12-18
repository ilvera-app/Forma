# SEE1 pass lines (written 2026-12-07 BEFORE any model result). All designs are PROPOSALS.
Idea: "compilation training": learn what code DOES by seeing it run (interpreter = free exact teacher).
Seen before writing: briefs and old reports only. No SEE1 number.

## Part 1: exact worlds (own generators in exact.py: boolean 6-var, 5 ops; u8 one-variable arithmetic, 9 ops)
Model reads the program TREE (no names). Target = full truth table (64 bits) / outputs on 32 fixed inputs (256 bits).
Aux target = value of every subtree (the "trace"). Train on small programs (<= 15 nodes); test on held-out small and on LARGER (21-31 nodes).
Controls: C0 constant predictor (per-bit majority from train), C1 nearest neighbour by tree SHAPE (variables masked, copy its table),
C2 nearest neighbour by token bag, C3 same model trained on SHUFFLED outputs.
- KILL (first): at LARGER sizes, per-bit accuracy must beat the best of C0,C1,C2 by >= 0.05, in BOTH worlds, else stop part 1 as FAIL and say so.
- E1: held-out small programs: exact-match of full table > best control, 95% CI (bootstrap over programs) lower end > 0.
- E2: LARGER programs: exact-match > best control, CI lower end > 0.   (exact-match is the strict one; per-bit is reported too)
- E3: shuffled-output model (C3) must be ~ C0 (else the test leaks).
- E4 (info, not pass): does the aux trace help? (difference with CI)
- "Memorises tree shapes" is declared if E1 passes but E2 fails.

## Part 2: real functions (night4 units that run alone: no external package/io/host, verified; ~1,411)
Calls: the same 1,262 fixed probes. Actual outputs re-recorded (first 160 chars) under node --permission (no writes, no child process, clean env, network blocked).
Targets (ladder, each its own head): H1 throws?; H2 output type (10 classes); H3 output equals input?; H4 length vs input (4 classes);
H5 first-char class (6); H6 value class for bool/number (5). Rich = all 6 heads right at once.
Input = the probe (type, length, char classes, ...). Code = name-free graph (night2/a graphs), small GNN, from scratch, CPU.
Split: families (packages) are held out. Folds are made from groups of linked families so that every question group sits in ONE fold. Train only on other folds.
Baselines on held-out: B1 copy input (output type/equals-input guessed as if echo), B2 majority class given input kind, B3 nearest neighbour in word space (TF-IDF of source) then take its recorded output class for the same probe.
- P2-KILL: head H1 (throws?) accuracy must beat B2 by >= 0.02. else part 2 stops.
- P2a: Rich-joint accuracy and mean head accuracy beat the BEST of B1,B2,B3, CI (bootstrap over families) lower end > 0.
## Part 3: same-meaning retrieval (night2/a questions that have query and a positive inside the same fold, all candidates inside that fold)
Arms re-scored on the SAME restricted candidates: W words (TF-IDF own source), RAW raw behaviour (night2 formula), Z = cosine of encoder code vector,
PP = cosine of the PREDICTED behaviour profile (model applied to the 1,262 probes), UN = same, untrained, SH = same, trained on shuffled outputs,
FUS = RAW + Z (and RAW + PP): z-score each per query, add, no tuning. FUS-SH = RAW + same from the shuffled model.
Score = MRR; CI = bootstrap over concept groups (10,000); trained arms: 3 seeds averaged.
- R1: Z or PP beats W, lower CI of diff > 0.      - R2: Z or PP beats RAW, lower CI > 0.
- R3: Z or PP beats UN and SH, lower CI > 0.       - R4: FUS beats RAW, lower CI > 0, AND FUS beats FUS-SH, lower CI > 0.
Anything not met is FAIL. No rounding up. Hand-check of 10 hits and 10 misses is written in the report.
