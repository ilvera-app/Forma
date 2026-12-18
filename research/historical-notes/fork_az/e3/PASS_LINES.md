# E3 PASS LINES (written BEFORE any main run; 2026-12-06)
World: boolean (6 vars, 64-row truth table, ops not/and/or/xor, size = node count) and number world (x, 0-3, neg abs add sub max mul, int8 wrap, 32 inputs). Same ops as work/boolenum.c and work/numeng.c.
Loop: 20 rounds. Each round the proposer makes 300 tasks (each with a hidden witness program), at most 60 are admitted, the solver learns library functions from admitted tasks it solves (3 new per round, cap 30), the proposer adapts to its reward.
Solver = bottom-up enumeration with behaviour dedupe + library functions as size-1 leaves. Node budget B (counted in evals). Calibrated ONCE on a separate calibration set (not the held-out set) so plain enumeration solves roughly 25-45% of it. B is then fixed.
Solve rate of a task = fraction of budgets {B/4, B/2, B, 2B} that find it (one deterministic enumeration run).
GATE (all must hold): witness re-evaluates to the target (deterministic); behaviour never admitted before and not in held-out set (exact table equality); true minimum size >= 3 (not constant, not x_i, not not x_i; exact minimum from table); not hard-codable (boolean: at least 4 rows differ from the majority output; number: at least 8 of 32 rows differ from the most common output); solve rate strictly between 0 and 1 (found by 2B but not by B/4).
Gate OFF = admit the first 60 proposals, no checks. RANDOM = random-grammar tasks, uniform size 3..12, no gate, no adapting. Also RANDOM+GATE as reference.
Proposer reward (main): learnability = 1 - rate if 0<rate<1 else 0 (AZR style). Secondary reward: rate itself ("solve reward"). Main judgement uses the main reward. Secondary is reported only.
Held-out set: FIXED, 300 distinct functions (boolean) / 300 (number) from random programs of size 5..12, min size >= 4, own seed, never admitted in any condition (blocked). Held-out solve rate = fraction found by the current solver at budget B.
3 seeds per condition. A line "passes" only if it passes in ALL 3 seeds. Numbers per round are computed on admitted tasks.

Lines (first 5 rounds = rounds 1-5, last 5 = rounds 16-20):
L1 diversity does not shrink: for each of (a) novel fraction = admitted behaviours not seen before (earlier rounds or earlier in the round) / admitted, (b) entropy of min-size over admitted tasks, (c) MAP-Elites cells filled per round: mean(last 5) >= 0.90 x mean(first 5).
L2 trivial: fraction of admitted tasks with true min size <= 2: mean over rounds < 5% and no round above 10%.
L3 held-out solve rate rises: mean(last 5 rounds) >= round-0 value + 0.05 (5 points absolute) AND mean(last 5) >= peak - 0.05 (no collapse after a peak).
Gate ON must pass L1, L2, L3 (boolean world; number world reported the same way).
Gate OFF (main reward): "gate matters" if at least one of L1, L2, L3 fails in at least 2 of 3 seeds. If gate OFF passes all, the report says the gate is not needed in this setting.
Solver comparison (reported, no pass line moved): final library solver (gate ON) vs plain enumeration vs random-library (same size, random subtrees of random programs) at equal node budget B and 2B on the held-out set; mean over 3 seeds, paired by seed. Report as is.
No line changed after seeing numbers. If I must change anything it goes into REPORT.md as a labelled deviation.

## B fixed after calibration (calibration set seed 777, before any main run)
Boolean B = 1500 evals (plain solves 31.3% of calibration set). Number B = 1000 evals (plain solves 30.7%). Solver runs to 2B. Nothing else changed.
