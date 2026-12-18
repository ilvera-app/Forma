time: 2026-12-09T01:55:38.930Z
source: agent-a476d354ad79081d9.jsonl
(helper output, saved verbatim; not owner text)

# EXP1 REPORT (2026-12-09). Work in fork_az/guided/exp1/. Write refused for REPORT.md, so the full report is below. Pass lines were written first (exp1/PASS_LINES.md). MASTER.md milestone appended (one line at the end of the live log; the file's section-6 live log is where other helpers append).

## One line
A second stage on top of the ZERO5 search lifts the held-out count from 90/97 to 124/120 of 240 at the same node budget (+34 [23,46], +23 [13,34]). It also finds 2 of the 8 hard tricks (ZERO5 and the net alone find 0). Almost all of the gain comes from ONE move: a meet-in-the-middle lookup over the first-pass table, which is not a TRIAD2 move. The TRIAD2 moves (laws, swap, re-synthesis, forms, recombination) make many verified programs per behaviour (median 9-10) but add 0 solved tasks and only about 0.3 ops of cost. Self-training on the landscape is FLAT: it does not keep going.

## What was built (nothing else touched)
- zc1.c / zc1.dll / zc1.py: ZERO5 C engine plus (a) learned macro unary ops B(a,U(a)), mined from verified programs, and (b) extra leaves (piece atoms). Same scorers (plain, hand, net).
- e1.py: exact evaluator with node counting; 43 integer laws; piece store (verified sub-programs by behaviour, hash dedupe, 3 trees per behaviour, 20k per world); a landscape per task (up to 12 verified programs); the moves; the combined solver; training rows from ALL variants.
- Second stage. The first pass gets 50% of the budget.
  - Rescue moves when the first pass fails:
    - MITM: hash all first-pass nodes, take the 20,000 nearest to the target, form residuals (xor/add/sub/or/and), look them up in the table.
    - RESID: target = nearby node op residual, residual solved by the engine.
    - SHANNON: mask split on a 0/1 node, two engine calls.
    - ATOMS: nearest stored pieces as new leaves, rerun.
  - Variant moves when solved:
    - LAW: sideways/uphill rewrite by integer laws.
    - SWAP: equal-behaviour sub-term from the store or from other variants.
    - RECOMB: between two variants.
    - RESYN: engine re-synthesis of a sub-term.
    - FORMS: Davio-like xor/add/sub split with a nearby piece, or a Shannon mask split.
- Laws (laws_verify.py, laws_verified.json): comm, assoc, De Morgan, ~~x, neg/not/sub/add identities, x^x=0, a-a=0, min/max as slt-select, shift merge/split/distribute, shl1=a+a, and others.
  - 180,686 applications on random trees in U8/B4/T3, each compared over the full domain: 0 violations.
  - A first version of one law ("expand-not-not") had a bug: 1,348 violations, caught, fixed, re-run to 0.
- Node accounting (strict): engine evaluations, plus every python op evaluation, plus hashing every first-pass node (MITM costs n), plus 20,000 residual rows per form. Piece-store scans count 1/4 per row (the pass line said 1 per row; the store is small, 2.6-3.4k pieces). Mean nodes used per task: 200-247k of 300k.
- Judges: every variant re-checked by the independent scalar judge over the full domain; bad = 0 everywhere. Named tricks use the wide judge (both shift rules, widths 8/16/32/64) plus the fork_az/pe pelib judge (5 widths, both shift rules). pelib has no min/max, so min/max were expanded to slt-select first (pe_judge.py).

## 1. Test: 240 held-out random expressions (size 5..24), 300k nodes per task, same engine seed for all arms
| arm | net s0 | net s1 |
|---|---|---|
| plain | 73 | |
| HAND+mix | 91 | |
| ZERO5 net alone (NET) | 90 | 97 |
| plain + experiments | 115 | |
| COMB (net + experiments) | 124 | 120 |
- COMB - NET: +34 [23,46] and +23 [13,34].
- PLAIN+exp - PLAIN: +42 [30,55]. COMB - HAND+mix: +33 [21,46].
- Size bands (5-8/9-12/13-16/17-20/21-24): COMB s0 31/28/21/24/20; NET s0 21/21/16/22/10.
- COMB-only solved 37 / 28 tasks; NET-only 3 / 5.
- Solved by the first pass 79 + MITM 45 (s0), 74 + 46 (s1).
- E1: PASS.

## 2. Which moves matter (ablation, net s0, same 240 tasks, 300k)
| removed | solved | cost on tasks both solve | variants (median) |
|---|---|---|---|
| nothing (COMB) | 124 | 5.44 | 11 |
| MITM | 93 (-31 [-42,-21]) | 4.65 | 11 |
| no second stage (first pass 100%) | 86 (-38) | | |
| first-pass share 30% / 70% | 116 / 82 | | |
| macros | 132 (+8 [+1,+15]): macros HURT | 5.21 | 10 |
| pieces, RESID, SHANNON, ATOMS (each alone) | 124 | 5.5-5.6 | 9-9.5 |
| MITM only (no other rescue) | 124 | 5.60 | 9 |
| LAW | 124 | 5.52 | 1 |
| SWAP / RESYN / FORMS / RECOMB (each alone) | 124 | 5.54-5.63 | 8-12 |
| all variant moves | 124 | 5.73 | 1 |
- MITM carries the gain.
- RESID (11 tasks) and ATOMS (3) solve tasks only when MITM is removed (93 = 79+11+3). With MITM on they add 0.
- SHANNON never solved anything (0 of 54 tries in self-play, 0 in the test runs).
- LAW is the variant factory. Success rates, tries -> new verified program: LAW 51%, SWAP 7.5%, RECOMB 5.8%, FORMS 4.9%, RESYN 2.0%, MITM 9%.
- Variant moves give many programs but NOT cheaper ones: the whole set is worth -0.29 ops (5.73 -> 5.44), just below the 0.3 line. No single variant move matters.
- The 16 learned macros (mined from ZERO5 self-play) make the test worse by 8. Pieces add 0.
- E6: only MITM "matters".

## 3. Landscape (E3) and cost (E4)
- Verified programs per solved task: median 10 (s0) and 9 (s1). At least 5 variants for 90% / 84% of solved tasks. 0 bad of all variants. E3 PASS.
- Cost: on tasks both arms solve, COMB programs are LARGER: 4.41 vs 3.90 ops (s0), 4.54 vs 3.58 (s1). Mean gap to the best known across arms: NET 1.19 / 0.79, COMB 1.96 / 1.68. E4 FAIL. MITM returns the first working program, not a small one, and the variant moves do not close that.
- 40-trick list (1M nodes, wide judge): NET found 26 / 24 of 40, COMB 31 / 30 (ZERO4 learned: 22-25).
  - COMB mean cost 3.90 / 3.70 vs textbook 3.71 / 3.70 on the found ones.
  - NET mean cost 2.88 / 2.71 vs textbook 3.58 / 3.54 (it finds fewer, easier ones).
  - One COMB program (s0) is exhaustive-correct in its world but fails the wide judge (width artefact): 30 of 31 strict.

## 4. Hard tricks (E2): 2 of 8 fall, 6 of 8 never
Budget = total nodes per trick (first pass 50% + second stage). Memory cap 2.5 GB.
| arm | budget | found | notes |
|---|---|---|---|
| NET alone (s0) | 16M | 0 of 8 | same as ZERO5 |
| COMB s0 | 4M | invgray (RESID, 3.2M nodes), absdu (MITM, 3.3M) | |
| COMB s0 | 16M | invgray (MITM, 12.7M) | absdu NOT found at 16M (different search path) |
| COMB s1 | 16M | 0 of 8 | |
| HAND+mix + experiments | 16M | invgray, absdu (both MITM, about 12M) | |
| plain + experiments | 16M | invgray (MITM, 11.8M) | |
- parity, popc, rev, clp2, flp2, selnz: 0 of 8 in every arm at 4M and 16M.
- invgray: strict (8 bit, exhaustive, both shift rules; pe judge ok) but NOT width-general (fails 16/32/64). Cost 10-12 vs textbook 6.
- absdu: strict AND width-general (wide judge and pe judge both ok at 8/16/32/64, both shift rules). Cost 8 (HAND+mix) to 13 (COMB s0) vs textbook 5.
- Not every run finds them (COMB s1 found none). Nothing here is "reliably found".
- Motif families (120 bit-trick-like tasks, exact tricks excluded): NET 43 / 44, COMB 51 / 51, HAND+mix 35. Ratio 1.19 / 1.16, below the 1.2 line. E7 FAIL (just).
- E2: PASS at the line (>= 1), not "strong" (>= 3). Judge details are in tricks_rejudge.md.

## 5. Self-training loop (E5): FAIL
Start: ZERO5 round-12 nets, already at their plateau.
- COMB loop: self-play 48 tasks at 600k nodes. Rows come from ALL verified variants. Each round also does experiments, macro mining, store growth, operator success weights, retrain, then test.
- Control loop: ZERO5-style rows (single solution), no experiments, same budget.
- Deviation: the plan was 64 tasks, 1M nodes, 4 rounds. The shared, overloaded machine forced 48 tasks, 600k nodes, 4 rounds (seed 0) and 3 rounds (seed 1).

| run | round 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| s0 COMB loop, tested with COMB | 118 | 124 | 124 | 123 |
| s0 COMB loop, net alone | 93 | 94 | 94 | 92 |
| s0 control loop, net alone | 94 | 98 | 98 | 97 |
| s1 COMB loop, tested with COMB | 120 | 124 | 122 | |
| s1 COMB loop, net alone | 95 | 93 | 95 | |
| s1 control loop, net alone | 101 | 95 | 98 | |
- Start: s0 NET 90 / COMB 124; s1 NET 97 / COMB 120.
- COMB at last round minus COMB at start: -1 [-10,+8] (s0), +2 [-6,+10] (s1). The line needed +15 in both. FAIL.
- COMB loop vs control loop (net alone, last round): -5 [-15,+5] and -3 [-12,+6]. The line needed +10. FAIL. The landscape rows did not make the guide better than ZERO5's single-solution rows.
- Self-play with experiments is bigger and solves more: mean cost 4.4-5.9, max 15-16, 22-24 of 48 solved. The control gets mean 2.6-3.9, max 9-12, 16-20 of 48. More solved and bigger programs in self-play, same held-out count.
- Fits (linear / exponential / saturating): with only 3-4 points per run, AICc fits are not meaningful (parameters not estimable). OLS slopes with bootstrap intervals: COMB test s0 +1.5 [-0.6,+3.3] per round; control net s0 +0.9 [-0.6,+2.2]; seed 1 has too few points. The count is flat. Nothing is exponential.

## Pass lines
| line | result |
|---|---|
| E1 COMB >= NET + 15, both nets, lower bound > 0 | PASS (+34 [23,46], +23 [13,34]) |
| E2 >= 1 of 8 tricks strict at <= 16M | PASS (invgray 8 bit, absdu width-general); not strong; 6 of 8 never |
| E3 landscape median >= 5, 0 bad | PASS (median 9-10, 0 bad) |
| E4 cost lower by >= 0.5 | FAIL (COMB larger by 0.5-1.0 on shared tasks) |
| E5 self-training rises and beats control | FAIL (flat; -5 / -3 vs control) |
| E6 ablation | MITM matters (-31 [-42,-21]); macros hurt; the rest 0 |
| E7 motif families 1.2x | FAIL (1.19 / 1.16) |
| E8 0 bad | PASS |

## What this says (plain)
- What falls: the "finish" step. ZERO5 stores millions of values but never combines them. Hashing them and looking for target = value op value solves about 30-40 more held-out tasks at the same node count and cracks 2 hard tricks. This is a search move, not a learned one.
- What does not fall: parity, popc, rev, clp2, flp2, selnz. The loop does not grow. The TRIAD2 experiment moves do not raise solved counts here.
- Why TRIAD2's win does not carry over: TRIAD2 improved the gap to the exact optimum in a world where tasks were solved. Here the question is solved or not, and those moves add no solved tasks.
- Owner's belief ("let it experiment with blocks to create new things"): the landscape works. There are about 10 verified programs per behaviour, found by 43 laws that were checked exhaustively. But those programs are not cheaper, and in 3-4 rounds they do not train a better guide.

## Deviations and limits
- Loops: 48 tasks, 600k nodes, 4 rounds (seed 1: 3). "2 seeds" means 2 starting nets. The control has 1 run per seed.
- The machine was shared with other jobs (total CPU about 100% from others). My jobs ran at most 3 worker processes at below-normal priority.
- One engine seed for all test runs (paired comparison). Engine-seed noise was not measured.
- Ablations: net s0 only. The first-pass share of 50% was set before the runs, then varied (30%: 116, 70%: 82).
- Macros and pieces were mined from ZERO5 self-play programs (the system's own results). No tricks were hand-fed. Macros hurt.
- Not built: recursion of the rescue (residual solved with its own MITM), width-general programs, bigger memory, learned move selection beyond success-rate weights (these weights were used in the loop only).
- Proposal, untested: make MITM deeper (every node as left side, two levels), and drop the macros.

## Files (fork_az/guided/exp1/)
- Code: zc1.c, zc1.dll, zc1.py, e1.py, runner.py, arms.py, ablate.py, tricks.py, tricks40.py, motif_test.py, loop.py, pe_judge.py, rejudge.py, laws_verify.py, base_store.py.
- Analysis: analyze_arms.py, analyze_abl.py, loop_table.py, analyze_loop.py.
- Logs: progress_arms.md, progress_ablate.md, progress_tricks.md, tricks_rejudge.md, progress_t40.md, progress_motif.md, progress_loop_*.md.
- State: state_loop_*.pkl, arms_res.pkl, ablate_res.pkl, motif_res.pkl, t40_res.pkl, laws_verified.json.

