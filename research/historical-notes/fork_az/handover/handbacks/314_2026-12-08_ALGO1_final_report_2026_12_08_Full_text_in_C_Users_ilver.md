time: 2026-12-08T01:19:09.031Z
source: agent-ac52b74eab63d14eb.jsonl
(helper output, saved verbatim; not owner text)

ALGO1 final report (2026-12-08). Full text in C:\Users\ilver\Desktop\AI\fork_az\guided\algo1\REPORT.md. Pass lines are in PASS_LINES.md and were written before any result. Per-round notes are in progress.md. Dataset for LEARN1 is in export/ (README.md explains every file). Stores are in store_A and store_B.

WHAT WAS BUILT
- World A (boolean, 6 variables): the exact engine's tree table (4.95M trees up to 8 nodes), with all trees kept per behaviour. 1,970 target behaviours (min size 3 to 8).
- Methods in world A:
  - enum: sampled trees from the table.
  - decomp: T = A op B for any behaviours A, B of min size up to 8, found by a C scan.
  - lawsat: law saturation with 189 directed rules (textbook, t4 self-found, mined).
  - MAP-Elites and random-parent mutation.
  - construct: Shannon, ANF, DNF, CNF.
  - control: a shallow twin factory analogue.
- World B (8-bit integer functions), 900 target behaviours, five algorithm classes:
  - straight-line search up to 3 ops.
  - LSB and MSB loops.
  - recursion on x>>1.
  - nibble divide-and-conquer and two-table forms.
  - full table.
- Real pool (g2 units, read only): behaviour classes counted only, weak tier R0.
- Both worlds are ingested into store1 (A: 236,527 units, 19 MB; B: 29,285 units, 2.9 MB). verify_full is clean.

RESULTS
- L1 coverage PASS: all 1,970 behaviours have 20 or more distinct verified programs. The raw mean is 451 per behaviour; the export keeps 100. In the strict exact reading (all programs up to 8 nodes, no sampling), 614 behaviours still have 20 or more.
- L2 shapes PASS: all 1,970 behaviours have 10 or more distinct shapes.
- L3 diversity vs the shallow control FAIL as written. Mean distance is 0.954 vs 0.916 (+0.038; the line was +0.15). New was above control in 79.7% of 542 behaviours (the line was 90%). After the fact, shape-erased distance is 0.897 vs 0.822 (+0.075), still short. The real difference is count: control gives 3.65 distinct programs per behaviour, new methods give 451. My line was badly chosen and I did not turn it into a pass.
- Many new variants are large and look like obfuscations. Export carries size and cost columns so LEARN1 can filter.
- L4 correctness PASS: 0 wrong of 265,727 exported variants, re-read from disk and re-checked on the complete domain with a different evaluator. The 95% upper bound on the error rate is about 1.1e-5. Each check is a proof for that variant.
- L5 PASS: law saturation gives 186 D3 shapes per behaviour and decomp gives 160, against 9.6 for enum. MAP-Elites mutation gives 37.
- MAP-Elites did NOT beat random parent choice: 19.9 vs 20.0 D3 over 150 behaviours, 43% better and 45% worse. The novelty search gives no gain.
- L6 cheaper forms: none found.
  - 0 behaviours have fewer unique operator nodes than the exact minimum.
  - 63 behaviours have a form with 1 less depth for 1 more node (known rebalancing).
  - Round 1's 42 "DAG wins" were leaf-sharing artefacts and are retracted.
- L8 world B PASS: 891 of 900 behaviours have 5 or more variants in 3 or more classes. 157 have all three real algorithm classes (straight-line, loop, recursion). V1 found 0 wrong of 30,775 checked.
  - After dropping constant-dressed programs there are 22,506 variants, 25 per behaviour.
  - The wide judge (16 and 32 bit) shows only 46% of variants agree with the most common wide behaviour. By class at 16 bit: LSB loops 33%, MSB loops 51%, straight-line 58%, recursion 77%. Equal at 8 bit is not the same algorithm.
  - World B has only constant shifts, so the saturating vs masked shift check is empty there.
- Real pool: 342 behaviour classes have 2 or more structurally different implementations (322 across 2 or more packages, 106 with 3 or more). This is weak tier R0 (equal on 1863 probes only). A hand look at 6 pairs found at least one pair that is not equal in general (lodash upperFirst vs underscore.string capitalize).

AID INDEX (proxy; this helper has no training loop)
- About one third of new variants depend on human knowledge: the textbook rules, plus the construction schemes and loop templates.
- Ablation over 120 behaviours: textbook rules alone 194 variants per behaviour, self-found rules alone 34, no rules 1.
- The rest comes from exact search with checking.

NOT DONE
- Decomposition (K2/ARENA2 style) and mutation+verify on real code.
- DAG search for cost wins.
- Hand check of world B loop variants.
- No growth curve, because there is no learning here. The raw mean grew from 434 to 451 behaviours-variants between rounds 1 and 2.

NEXT IDEAS
1. Keep only variants within +4 nodes of the exact minimum, and give LEARN1 pairs with a "how they differ" label. The 100-per-behaviour export is mostly large obfuscations.
2. DAG enumeration with behaviour dedupe at 8 to 10 unique nodes, to look for cheaper forms.
3. Raise the 342 real-pool classes to a stronger tier by fuzzing, then decompose to build alternatives proven by execution.

FILES
- C:\Users\ilver\Desktop\AI\fork_az\guided\algo1\REPORT.md
- C:\Users\ilver\Desktop\AI\fork_az\guided\algo1\PASS_LINES.md
- C:\Users\ilver\Desktop\AI\fork_az\guided\algo1\progress.md
- C:\Users\ilver\Desktop\AI\fork_az\guided\algo1\export\ (README.md, A_*.csv/jsonl, B_*.csv/jsonl, R_real_classes.jsonl)
- C:\Users\ilver\Desktop\AI\fork_az\guided\algo1\w\ (code)
- Result JSONs: round1_results.json, round2_results.json, round3_B_results.json, round3_B_strict.json, tight_results.json, pareto_r1_r2.json, ablation_laws.json, real_pool_results.json, audit_final.json (all in guided\algo1\)
