# ALGO1 progress (one block per round)
## Round 1 (world A, boolean 6 vars; 1970 target behaviours, min size 3..8) - done
- methods: enum (all trees <=8, sampled 400), decomp (extensional e-graph: T = A op B with A,B any behaviour min size <=8, trees from the pool), lawsat (law saturation with 189 directed rules from t4: textbook + from-scratch basis + mined families, size cap min+8), construct (Shannon / ANF / DNF / CNF with random orders), control (shallow twin factory analogue).
- V1 independent re-check of all 197,000 exported variants (stored text re-parsed, row by row): 0 wrong. Candidates generated 2.3M, V0 wrong 0.
- L1 PASS (1970/1970 behaviours with >= 20 verified D2-distinct; cap on export 100/behaviour; raw union mean 434), L2 PASS (1970/1970 with >= 10 D3 shapes).
- L3 FAIL as written: mean subterm-distance new 0.955 vs control 0.916 (+0.039, line was +0.15); new > control in 82.8% of 542 behaviours (line 90%). Count difference is huge though: control makes 3.65 D2-distinct variants per behaviour, new methods 434 (decomp 216, lawsat 211, enum 14, construct 5).
- Cost wins: 42 "DAG nodes < min tree nodes" are leaf-sharing artefacts (a repeated variable counted once). RETRACTED. Round 2 compares unique OP nodes instead.
## Round 2 (world A) - done
- added: MAP-Elites mutation arm (mutate a subterm into any equal-behaviour pool tree), arms test (150 behaviours, 300 steps, same budget): MAP-Elites parent choice 19.9 D3 vs random parent 20.0 (me > rand 43%, me < rand 45%). NO benefit from the novelty search. As production arm it still gives 38.6 D2 per behaviour (from min trees + 15 round-1 variants), 32,648 variants found by nothing else.
- second independent check (numpy evaluator) on 20,000 random exported variants: 0 wrong. V1 on all 197,000: 0 wrong (run again on merged r1+r2 state).
- cost: unique-OP-node count below the exact minimum tree op count: 0 behaviours (fix of round-1 artefact). Pareto (size, depth): 63 behaviours have a variant with smaller depth than every minimal-size form (size +1, depth -1; known rebalancing, not new). size win: 0 (must be 0).
- laws ablation (120 behaviours, same budget): textbook-only 44 rules 194 D2; self-found-only 94 rules 34 D2; none 1.1; both 156 (state cap 250 hits sooner, so "both" < textbook-only is a budget effect).
- exact landscape inside 8 nodes (tight_a.py, no sampling): 39,442 irredundant D2-distinct programs; 614 of 1970 behaviours have >= 20 of them (259 within min+2).
## Round 3 (world B + real pool + store) - see REPORT.md
## Round 3 (world B, real pool, store, audit) - done
- world B (8 bit unary integer): F search <= 3 ops (22,898 loop bodies) -> 241,377 non-trivial loop behaviours; straight-line search <= 3 ops hits 2,486 of them; 900 sampled as targets. 29,285 variants (strict: 22,506 after dropping constant-dressed ones), 0 wrong in V1 (30,775 checked in run). Behaviours with >= 5 variants and >= 3 classes: 891 of 900; with all three algorithmic classes (straight-line, loop, recursion): 157.
- wide judge: only 46% of variants agree with the plurality 16/32 bit behaviour (loops LSB 33%, MSB 51%, straight-line 58%, recursion 77%): most 8-bit-equal algorithms do NOT generalise the same way.
- real pool (g2): 342 behaviour classes (equal on 1863 probes, >= 8 distinct values) with >= 2 structurally different units; 106 with >= 3. Weak tier R0.
- store1 stores built (A: 236,527 units 19 MB, B: 29,285 units 2.9 MB), verify_full clean.
- final audit of the files on disk: 265,727 variants, 0 wrong.
