time: 2026-11-27T20:24:54.947Z
source: agent-a35df9fa1e36a3bc2.jsonl
(helper output, saved verbatim; not owner text)

## SG1 REPORT (second hand-back): the surgeon is finished; the comparison runs are NOT measured and nothing below is a pass.

## Summary
1. The surgeon finished (resumed from iteration 1 with a shorter schedule). Cores of 8 sizes exist as masks in out/surgery_f3_E10.pt: 32.6M, 25.5M, 14.0M, 13.6M, 6.6M, 3.0M and 1.2M block parameters at width 128. Parameters are summed over 14 layers.
2. The "restore cuts that hurt" rule worked, but it is blunt. It undid every cut from iteration 3 on, so careful cutting stopped at 45% of the core-part parameters. The three smaller cores (22%, 10%, 4%) are FORCED cuts by importance with no restore. The step-by-step check is in surgeon_f3.log and surgeon_f3b.log.
3. The knowledge check did not drop even for the 4% core. Scores:

| core (share of parameters kept) | knowledge score (mean AUC) | share of unpruned score |
|---|---|---|
| unpruned (100%) | 0.671 | 1.00 |
| 80% | 0.674 | 1.004 |
| 45% | 0.699 | 1.04 |
| 22% | 0.682 | 1.02 |
| 10% | 0.674 | 1.01 |
| 4% | 0.688 | 1.03 |

4. So the check is insensitive. It is a ridge probe on 56 train and 40 validation texts per task, and the donor's early layers carry most of it. The surgeon's "95% kept at under 30% of the parameters" line is met on paper, but it proves little. A trained-core size curve is needed to answer the size question.
5. transplant vs random vs scrambled, the size curve, the round curve, the data curve, the final core and the e2e smoke test are NOT MEASURED. I ran out of turns before the runs finished.
6. A tuning job is running in the background: `python run_all.py tune transplant,random,scramble,mlp`, log in sg1/tune.log. It picks lr per arm on train folds only and writes out/best_cfg_f3.json. It may not survive after I stop.
7. As you said, scrambled weights equalled transplant in tp2 at width 128. The SCRAMBLE arm is built in, and T2 in PASS_LINES.md is the key line. A wider core (256-384) is not built; run_all.py only reads SG1_D, and basis_f3_E10.pt has bases up to 256.

## Files (C:\Users\ilver\Desktop\AI\sg1\)
- PASS_LINES.md was written before any run. The wide set, embeddings and calibration are as in my first report.
- The surgeon script and its logs are surgeon.py, forced.py, surgeon_f3.log and surgeon_f3b.log.
- Importance maps (Taylor first-order gradient scores of heads and neurons) are in out/importance_f3_E10_it1.pt, written after iteration 1.
- Other files are core.py, train.py, run_all.py, analyze.py, core_api.py and speedtest.py.

## Re-run from here (one process at a time, free RAM above 4 GB; it was 9.9 GB when I stopped)
1. `python run_all.py tune transplant,random,scramble,mlp`. This is running now.
2. `python run_all.py main transplant,random,scramble,mlp 0,1,2 0,1,2,3,4`. Size index 0 is 1.2M, 1 is 1.2M, 2 is 3.0M, 3 is 13.6M and 4 is 32.6M. Indexes 0 and 1 pick the same core; use one of them.
3. `python run_all.py data transplant,random 0,1 2`
4. `python run_all.py final 2`
5. `python analyze.py 3`, which writes out/results_f3.md.
6. e2e smoke test with core_api.py and tp2/data/pooled.npy layer 10 (index 1); not written as a script yet.
7. For a wider core: `SG1_D=256 python run_all.py ...`. Note that the surgery and the best_cfg file are tied to width 128, so redo the tuning at the new width.

## Limits
- Unchanged from my first report: small code test fold, lemma-name-only premise choice, "corrupted" means edited not proven false, and no RoPE with one token per node.
- Single primary split only (surgery on folds 0-2, test fold 3). No replication.
- Estimate only, not measured: a GPU would allow the full 32M core with many seeds, larger calibration sets for a sharper surgeon check, and a bigger donor.
