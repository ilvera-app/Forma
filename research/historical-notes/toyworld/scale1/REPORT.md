# scale1: does the learned splitter rise with more data and a bigger model? (2026-11-23, CPU, about 80 min wall)
(Written by a helper agent; saved by the main session. Main session re-ran table.py (matches the table below) and read all 5 e2e summaries (match). Looked at the one WRONG: built program writes b:"" instead of b:t when t sorts before " " (e.g. "\u0000"); no question used such an input = the known control-character edge.)

## Summary
1. More DATA helps single steps a little: W2 big-node top-1 (A) 71.9% (50k) -> 73.8% (202k) -> 76.5% (550k); B 68.9 -> 71.9 -> 75.4. About +5 points per 10x data.
2. More MODEL helps almost nothing: 69k / 274k / 986k params within about 1 point (about +1.3 points per 10x params).
3. Size head improves with data: big-node size error 8.9 -> 6.6 nodes (W2).
4. WHOLE BIG PROGRAMS DO NOT RISE: built of 40 (size 26-40): W2D2 7, W3D2 5, W1D3 7, W2D3 6, W3D3 6. Same model re-run: 7 vs 10, so noise about +-3.
5. Hidden 60 (core1): 76.7-80.0% built, 0 WRONG in all models.
6. Only 11 different big programs were ever built; failures are mostly "out of time" (22-28 of 40) and "no legal move" (6-8).
7. Curve still rising at the largest point, but slowly. Guess (NOT measured) for 30-100x data: big-node top-1 about 82-86%.
8. Pass lines (written before the final runs): PASS P2 P3 P5 P6 P8; FAIL P1 (by 0.4), P4, P7, P9 (mixed), P10 (money line).
9. VERDICT: a GPU run is NOT shown to be worth it for building big programs with this model and these features. Better single steps did not turn into more built programs.

## Single-step accuracy (top-1 %, test = 16 data1 test shards, 18.6k samples, never trained on)
| model | params | train samples | A all | B all | A big | B big | size err big A |
|---|---|---|---|---|---|---|---|
| W1D1 | 69k | 50k | 80.3 | 77.5 | 70.3 | 66.7 | 9.91 |
| W2D1 | 274k | 50k | 81.2 | 78.7 | 71.9 | 68.9 | 8.87 |
| W3D1 | 986k | 50k | 81.6 | 79.1 | 73.3 | 70.7 | 8.43 |
| W1D2 | 69k | 202k | 82.3 | 79.9 | 74.8 | 72.4 | 8.78 |
| W2D2 | 274k | 202k | 82.8 | 80.6 | 73.8 | 71.9 | 8.19 |
| W3D2 | 986k | 202k | 82.6 | 80.8 | 74.1 | 72.8 | 7.54 |
| W1D3 | 69k | 550k | 83.4 | 80.7 | 76.2 | 73.0 | 7.24 |
| W2D3 | 274k | 550k | 84.0 | 81.9 | 76.5 | 75.4 | 6.56 |
| W3D3 | 986k | 550k | 83.6 | 81.7 | 76.1 | 75.3 | 6.37 |
Controls: W2D1 at 48 epochs WORSE (79.2 A all; overfit) so D1 was not undertrained. W2D3s (D2 + 165k extra small-size samples) 75.3 A big: about half the D2->D3 gain is plain more data.
Top-4 is 98-99% everywhere (near ceiling). Hard big nodes: `if` 50% (63% W3D3), `map` 35%, `lget` 34%, arithmetic 30-50%; `lcat` (46% of big nodes) 93% carries the average.

## End to end (split1 v1 settings: 20 s cap, budget 1500, k=1,2,4)
| model | big 40 built | WRONG | can't time / no move / too deep | hidden 60 built | WRONG |
|---|---|---|---|---|---|
| W2D2 | 7 | 0 | 26/7/0 | 47 | 0 |
| W2D2 re-run | 10 | 1 | 21/8/1 | - | |
| W3D2 | 5 | 0 | 28/7/0 | 46 | 0 |
| W1D3 | 7 | 0 | 23/7/3 | 47 | 0 |
| W2D3 | 6 | 1 | 22/8/4 | 46 | 0 |
| W3D3 | 6 | 0 | 25/6/3 | 48 | 0 |
WRONG cases: control-character edge input ("\u0000") no question used.

## Fit
top-1 (big pooled) = 40.6 + 4.9*log10(data) + 1.3*log10(params), rms 0.7. Error shrinks about data^-0.08 on big nodes. No measured link from single-step top-1 to built programs.

## Limits
40 big programs (1 program = 2.5 points, noise +-3). One training seed per model. 12 epochs everywhere; 1M model not tuned. split1's hand features (16 rows) and search; a different design could scale differently. Same-generator programs only.

## Files and re-run (toyworld/scale1/)
PASS_LINES.md, gen_new.sh, dump.ts, train.py, run.ts, run_e2e.sh, summ.ts, table.py, fit.py, confuse.py, leak.ts, out/ (shards, models, metrics; 475 MB), feat/ (2.2 GB, rebuildable), results/.
`sh gen_new.sh`; `DDIR=out/ node dump.ts <shard> feat/<shard>`; `python train.py W2D3 192 D3 12`; `sh run_e2e.sh <name> <nprocs>`; `node summ.ts <name>`; `python table.py`; `python fit.py`.
