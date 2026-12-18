# SOL2 PASS LINES (written 2026-12-09 BEFORE any SOL2 number; only a 10-task smoke test of the code had been run)
World: integer U8/B4/T3 (exact, all inputs enumerated). Test: the same 240 held-out random expressions as EXP1/EXP2 (test5.pkl), motif 120, 40-trick list, 8 hard tricks.
Equal TOTAL nodes: 300k per task for every arm (engine evals + python evals + lookups + hashes; improver moves are charged too). 2 seeds = 2 starting nets (net_s0, net_s1), as EXP2. Every program is checked by the exact numpy evaluator AND by the independent scalar judge (world_value); named tricks also by the wide judge.
Baseline arms (EXP2 code, re-run here as control first): E2D+DIST (EXP2 main, 134/129). Best known cost per task = min over every arm ever run on that task (EXP2's 7 arms + all SOL2 arms + long runs); for tricks = textbook cost.
Controls: C1 reproduction of E2D+DIST (improver off) must give 134/129 +-3; C2 SOL2 with the diversity pick turned off (always improve the best); C3 shuffled-judge stop (random stop times with the same mean budget).

A. ANYTIME IMPROVER
 A1 gap to best known, SOL2 (improver on) <= EXP2-main gap - 0.5 ops, on tasks both solve, both nets, at equal 300k nodes.
 A2 solved count of SOL2 >= EXP2-main count - 3 on both nets (improvement must not cost solves).
 A3 judge: trained on the tuning set only; on the 240 its predicted headroom is within +-1 of the real gap (real = cost at a checkpoint minus best known) for >= 85% of checkpoints; stopping by judge (predicted gap + 1 sigma < 0.5) saves >= 30% of the improvement nodes at <= 0.2 ops mean loss vs running to the end (trace simulation, 2 nets).
 A4 the curve (size vs nodes, to 600k) is reported with a fit (linear / log / saturating) and intervals; no gate.
B. INFINITE WAYS = DIVERSITY
 Structural class = programs are the same class if equal normal form (assoc/comm/de Morgan/sub->add-neg, not/neg parity) OR equal operator multiset (connected components). Also counted: only programs not derived by a law step (no law ancestor) and only competitive ones (cost <= best+2).
 B1 >= 3 distinct classes among competitive, law-free programs for >= 50% of solved tasks (both nets).
 B2 best-known-or-best-found program lies in a class different from the first solution's class (and is strictly cheaper than the best of the first class) on >= 15% of solved tasks.
 B3 diversity feeds improvement: SOL2 (diversity pick) beats C2 (no diversity pick) by >= 0.2 ops gap or >= 5 more tasks improved over first solution, paired 95% bound above 0, on both nets.
C. INVENTION = ABSTRACTION LEARNING
 C0 diagnose why macros hurt (branching vs bad selection vs not used): reported with numbers, no gate.
 C1 invented abstractions (MDL-compressed from the landscape of TRAINING tasks only, pruned by measured effect on a tuning set) raise held-out count by >= +8 at equal nodes vs no-library, paired bootstrap lower bound > 0, on both nets.
 C2 >= 1 of the 8 hard tricks (parity popc rev clp2 flp2 invgray absdu selnz) found strictly + width-general in >= 2 of 3 runs (runs: net s0, net s1, hand+mix), 16M nodes, with the library on.
 C3 report plainly: the invented abstractions in words, how many tasks reuse each, whether they reinvent popcount step / bit smearing / mask-select / swap-bits; 40-trick count and 240 count; cost vs textbook.
D. DEEP UNDERSTANDING
 D1 >= 95% of explanation claims re-verified true by the independent exact check (claims about sub-term behaviour tables, law-chain steps, cost numbers).
 D2 fact reuse (mined proven sub-behaviours used as search atoms / MITM right side): +5 solved on the held-out 240 at equal nodes, bound > 0, on at least one net.
E. LOOP (solve -> improve -> diversify -> compress(sleep) -> re-solve), >= 8 rounds, 2 seeds, plus no-sleep control
 E1 held-out count (240, 300k) at round 8 >= round 0 + 15 on both seeds.
 E2 beats the no-sleep control by >= 10 at round 8 on both seeds.
 Also reported: gap to best known, tricks found, library size, linear/exponential/saturating fits with intervals (exponential only if it wins AICc and >= 50% of refits), aid index (share of laws/atoms/abstractions from outside vs invented).
A line not met is FAIL; no rounding. Deviations are listed in REPORT.md.
