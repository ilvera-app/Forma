# SELF1 pass lines (written 2026-12-10, before any loop run)

Calibration done before this file (only these):
- plain search (gen-0 grammar, uniform costs) on the held-out set at 50k: 30 of 86 (t_plain50k.out). Used only to pick a budget with room above.
- one 3-generation smoke run with 40 tasks per gen (deleted; code check only). Its held-out numbers: 30, 29, 31.

## Held-out set (fixed, never trained on)
- The 86 tasks of PLAY1/COMBO1 (46 named + 40 random deep compositions, same construction code, copied in heldout.py).
- sha256 over (name, probe row) of all 86: `e68c486bd8795064e2e532be4466a4e5a7d0f92e2b7d0ca0e3838e43c9c8fd8c`
- Held-out behaviours are FORBIDDEN in every training store (curriculum tasks, hindsight, corpus). Nothing from held-out searches is stored or trained on.
- Training tasks are only self-made (dreams from the grammar, mutations, compositions of solved programs). No hand-written task pool. No hand-written blocks: gen 0 = the PLAY1 base ops only.

## Fixed compute
- Held-out: 50,000 primitive row-operations per task (a library block charges its inlined op count), same every generation.
- Training: 40,000 per curriculum task, 500 tasks per generation.

## Arms (same code, same budgets)
- FULL: all parts.
- NOABS: no abstraction (library stays the base ops).
- NOGUIDE: corpus frequency instead of the neural guide.
- NOCUR: tasks = random base-grammar programs of size 2-8 every gen (no edge knob, no mutation/composition of library programs).
- NOHIND: no hindsight programs stored (if CPU allows).
- FROZEN gen-0 = generation-0 numbers (plain). Control F: frozen gen-0 with a much larger per-task budget (500k and, if it fits, about the loop's total compute divided by 86).

## Pass lines
- (a) Held-out rises at fixed compute: FULL runs >= 6 generations (gen 0..5+), its last generation solves >= gen-0 + 3, AND the least-squares slope of solved vs generation is > 0 with a 95% bootstrap interval (over tasks) above 0.
- (b) FULL beats every ablation: mean held-out solved over the last 3 generations of FULL is strictly higher than that of NOABS, NOGUIDE, NOCUR (and NOHIND if run). Also reported: FULL last gen vs control F.
- (c) Growth shape: fit log, linear, exponential (AICc) to FULL's held-out curve and to mean search work per solve on tasks solved at gen 0. Report the winner honestly. Super-linear only if the exponential fit wins AND its rate is > 0.
- (d) 0 wrong: every held-out solution passes the proof set + scalar judge; every stored program is re-checked at the end (recomputed row + independent scalar judge).
- (e) Guide: NN log-likelihood on validation solved tasks (this gen's, not trained on) beats FREQ and KNN in >= 2/3 of generations >= 1.

## Addendum v2 (18:04, AFTER seeing v1 generations 0-4; these are post-hoc design changes)
Seen before writing: v1 full 30,33,31,33,33; noabs 30,33,34; nocur 30,31,35; noguide 30,30,27. v1 curriculum knob stuck at 4 (rate never > 0.6); library filled with loop-of-loop blocks.
v1 keeps running unchanged and is reported as the pre-registered test.
v2 (loop2.py) changes, all arms:
1. Edge curriculum by learnability: a pool of 6x candidates (sizes 2-16), tasks picked with weight r(1-r) of their (source, size) bin (r = decayed past solve rate).
2. Bug fix: a solved task whose behaviour was first stored as hindsight is now labelled a task.
3. Probe-style in-search reweighting (productions inside the best partial matches get cheaper, up to 3 restarts, same budget). Chosen on SELF-MADE tasks only (t_probe.py: 150 base dreams, plain 54 vs probe 64 at 40k). Then seen once on held-out in a 2-gen smoke (gen 0 = 35/86 with probe).
v2 arms: v2full, v2noabs, v2noguide, v2nocur, v2nohind, 12 generations, seed 0. Same pass lines (a)-(e) apply to v2 separately; v2 gen 0 (plain+probe) is its own frozen baseline.

## Addendum v3 (19:45, AFTER seeing v1 (12 gens, flat) and v2 (falling); coordinator suggestion)
Diagnosis seen before writing: guide beats FREQ/KNN on self-made tasks but is worse than KNN on held-out (distribution shift).
v3 (loop3.py) = v1 loop + label fix, but the task supply is anchored to a REAL-LIKE TRAINING POOL (trainpool.py):
52 textbook integer functions written by SELF1 at ~19:45 after seeing results (tasks only, no programs), families chosen
to be different from the 86 held-out (one, lowrun, was equal to a held-out behaviour and is removed automatically).
Honest caveat: several pool tasks share CONCEPTS with held-out ones (e.g. borrow = -(x<y), topmask, satsub). That is the point
of a train split, but it means gains are not "from nothing".
Each gen: all unsolved pool tasks + mutations/compositions of solved real-anchored programs (CodeIt style); gen 0 fills with base dreams.
Guide data 50% real-anchored solved tasks, 50% hindsight. Same budgets (50k held-out, 40k train, 500 tasks/gen).
Seen once on held-out in a 3-gen smoke with 60 tasks/gen: 30, ?, 35 (gen 2).
Arms: v3real, v3realnoabs, 12 gens, seed 0. Pass lines (a)-(e) apply to v3 separately, with v1 full as an extra comparison.
v2 ablations are stopped at gen 6 to free CPU (reported at matched generations).
