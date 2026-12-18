time: 2026-11-23T04:35:50.282Z
source: agent-a678f94a84cb5bc79.jsonl
(helper output, saved verbatim; not owner text)

# scale1: does the learned splitter's skill rise with more data and a bigger model? (CPU, about 80 min wall)

## 10-line summary
1. More DATA helps a little on single steps. Big-node top-1 (true tables, A) for split1's model (W2) went 71.9% (D1) -> 73.8% (D2) -> 76.5% (D3). On derived child wishes (B) it went 68.9 -> 71.9 -> 75.4%. Held-out nodes come from test programs of size 26-40.
2. More MODEL helps almost nothing. At D2 the 69k, 274k and 986k models are within 1 point of each other (big nodes pooled 74.0 / 73.1 / 73.6, SE 0.9). At D3, W3 (1M) equals W2 (76.1 vs 76.1).
3. The size head gets better with data. Big-node size error on A: 8.9 -> 8.2 -> 6.6 nodes (W2).
4. WHOLE PROGRAMS DO NOT RISE. Built on the 40 fixed big programs: W2xD2 7, W3xD2 5, W1xD3 7, W2xD3 6, W3xD3 6 (of 40, i.e. 12-18%). The same model re-run (W2xD2 again) gave 10, so run-to-run noise (20 s wall cap, shared PC) is about +-3 programs.
5. On the 60 core1 hidden programs: 76.7-80.0% built, 0 WRONG in all five models. split1 v1 had 81%.
6. Only 11 different big programs were ever built across all runs, and 3 of them by every model. The failures are "out of time" (about 22-28 of 40) and "no legal move" (about 6-8). A bit better single-step skill does not fix the first-move problem on big programs.
7. The curve is still rising at the largest point (+3 points big-node top-1 from D2 to D3), but it is slow: about 5 points per 10x data, and about 1 point per 10x params.
8. The honest guess (NOT measured) for 30-100x more data: big-node top-1 about 82-84%, so about +6 to +8 points. Whole-program skill: unknown, and our measurement says it did not move.
9. Pass lines (written before the final runs, not changed): PASS 5 of 10 (P2, P3, P5, P6, P8), FAIL 5 (P1 by 0.4 points, P4, P7, P9 for the best-by-top-1 model, P10).
10. Verdict for the money decision: a GPU run is NOT shown to be worth it for building big programs from this model and these features. It would very likely give a few more points per step, but nothing here shows that this turns into more built programs.

## What was made
- New data: 9 shards, 400k records, seeds 20000+, sizes 3-11 (40k), 12-25 (160k), 26-40 (200k, tolerance 3). Gen output was verified with data1's verify.ts: 0 replay / evaluator / type failures; 1 dead part found in about 2.3k sampled programs (shard n_c2). There is 0 overlap with the test programs. 1,238 of 22.5k new programs equal an old train program (small ones; harmless).
- Sample counts (A + B samples, as split1 builds them): D1 = 50k (random part of D2), D2 = 202k (data1 train as is), D3 = 550k. D3 is a bit under the asked 600-800k because the size 26-40 generator was slower than probed.
- Models: W1 H=80 (69k params), W2 H=192 (274k = split1's architecture), W3 H=400 (987k). Same loss, features and training code as split1. 12 epochs for every run (equal steps per example), batch 256, cosine learning rate. These are retrained models, not split1's saved one. W2xD2 gives A top-1 82.8%, split1 had 82.5%.
- Held-out: all 16 data1 test shards (18.6k samples; A 10,138 and B 8,487; big nodes = 1,642 A and 843 B). Never trained on.
- Node size classes by node size: small 2-5, mid 6-12, big 13+.

## Training time and single-step accuracy (top-1 / top-4, %)
| model | params | train samples | train min* | A all | B all | A small | A mid | A big | B small | B mid | B big | A big top-4 | size err big A (nodes) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W1xD1 | 69k | 50k | 0.5 | 80.3/98.1 | 77.5/96.6 | 89.1 | 64.4 | 70.3 | 85.2 | 61.8 | 66.7 | 98.1 | 9.91 |
| W2xD1 | 274k | 50k | 1.1 | 81.2/98.2 | 78.7/97.0 | 89.9 | 65.1 | 71.9 | 86.2 | 62.9 | 68.9 | 98.5 | 8.87 |
| W3xD1 | 987k | 50k | 2.0 | 81.6/98.2 | 79.1/96.9 | 89.9 | 65.9 | 73.3 | 86.2 | 63.6 | 70.7 | 98.5 | 8.43 |
| W1xD2 | 69k | 202k | 2.3 | 82.3/98.3 | 79.9/97.1 | 90.2 | 66.7 | 74.8 | 87.0 | 64.1 | 72.4 | 98.4 | 8.78 |
| W2xD2 | 274k | 202k | 4.3 | 82.8/98.7 | 80.6/97.5 | 90.8 | 68.2 | 73.8 | 87.6 | 65.8 | 71.9 | 98.5 | 8.19 |
| W3xD2 | 987k | 202k | 19.2 | 82.6/98.6 | 80.8/97.4 | 90.9 | 67.3 | 74.1 | 87.8 | 65.7 | 72.8 | 98.5 | 7.54 |
| W1xD3 | 69k | 550k | 19.3 | 83.4/98.7 | 80.7/97.6 | 91.0 | 68.6 | 76.2 | 87.5 | 65.9 | 73.0 | 98.8 | 7.24 |
| W2xD3 | 274k | 550k | 30.1 | 84.0/98.8 | 81.9/97.8 | 91.3 | 70.3 | 76.5 | 88.1 | 68.0 | 75.4 | 98.9 | 6.56 |
| W3xD3 | 987k | 550k | 41.8 | 83.6/98.7 | 81.7/97.6 | 91.2 | 69.0 | 76.1 | 88.3 | 66.7 | 75.3 | 99.0 | 6.37 |
| controls | | | | | | | | | | | | | |
| W2xD3s (D2 + 165k small-size samples only) | 274k | 367k | 16.5 | 83.5 | 81.2 | | | 75.3 | | | 74.3 | 99.0 | 7.83 |
| W2xD1 x4 epochs (48) | 274k | 50k | 9.2 | 79.2 | 76.7 | 87.9 | 63.7 | 69.0 | 83.9 | 61.5 | 68.1 | 97.1 | 8.85 |

*Wall minutes on a shared PC, with 3-5 jobs at once (compare only roughly). Test sample standard error: about 1.1 points (A big), 1.5 (B big), 0.3-0.4 (all). Top-4 is near its ceiling (98-99%) at every point and barely moves. Top-1 is the part that moves.
- Control W2xD1 x4: more epochs on D1 make it WORSE (overfit, train-part 95.5%). So D1 at 12 epochs is not "undertrained", and the D1 -> D2 gain is real.
- Control W2xD3s: D2 plus extra data of sizes 3-25 only (the same range as D2) gets 75.3% on big A, against 73.8% at D2 and 76.5% at D3. So about 1.5 of the 2.7 points are plain "more data", and the rest may come from adding programs of the test size range.
- Which big nodes are hard (W2xD2, A big): `lcat` is 46% of big nodes and 93% right; `if` is 50% right (63% for W3xD3); `map` 35%; `lget` 34%; add/sub/mul about 30-50%. The overall big-node number is carried by the easy `lcat`. The `if` and `map` stay weak and improve slowly.

## End to end (v1 settings: MS=20 s, BUDGET=1500, k = 1,2,4, same wish building as split1)
Fixed subsets: 40 of the 653 test programs (every 653/40-th, sizes 26-40) and 60 of core1's 180 hidden (every 3rd). The models run were the 5 that were trained by then (W2xD2, W3xD2, W1xD3, W2xD3, W3xD3). W2xD2 and W1xD3 are not the top 3 by top-1; they were still run, which is more than the asked 3 models.
| model | big 40: built | WRONG | can't (time / no legal move / too deep) | hidden 60: built | WRONG |
|---|---|---|---|---|---|
| W2xD2 | 7 (17.5%) | 0 | 26 / 7 / 0 | 47 (78.3%) | 0 |
| W2xD2 re-run (same model) | 10 (25.0%) | 1 | 21 / 8 / 1 | not run | |
| W3xD2 | 5 (12.5%) | 0 | 28 / 7 / 0 | 46 (76.7%) | 0 |
| W1xD3 | 7 (17.5%) | 0 | 23 / 7 / 3 | 47 (78.3%) | 0 |
| W2xD3 | 6 (15.0%) | 1 | 22 / 8 / 4 | 46 (76.7%) | 0 |
| W3xD3 | 6 (15.0%) | 0 | 25 / 6 / 3 | 48 (80.0%) | 0 |
- No upward trend; everything is inside the run-to-run noise (W2xD2 alone gave 7 and 10). Own-wish failures: 0 in every run.
- The one WRONG of W2xD3 (the other WRONG was in the W2xD2 re-run) is the known kind: a control character "\u0000" edge input that no question used (size 39, lcat/if program).
- The same easy programs get built every time (11 different built in total, 3 by all models).

## Trend (fits in fit.py; all on pooled A+B top-1 for big nodes unless said)
- W2 vs data: 50k 70.9 -> 202k 73.1 -> 550k 76.1. Slope about 4.9 points per 10x data. W1: 69.1 -> 74.0 -> 75.1. W3: 72.4 -> 73.6 -> 75.9 (about 3.2 per 10x).
- Vs params at fixed data: D1 +2.9 per 10x params; D2 -0.3; D3 +1.7 (W1 to W2). Joint fit: top-1 = 40.6 + 4.9*log10(data) + 1.3*log10(params), rms residual 0.7. The data term is about 4x the size of the params term. Mid nodes: about 4.4 per 10x data, 1.4 per 10x params. All nodes: 2.9 and 1.0.
- Still rising at the largest point? Yes: W2 +3.0 (D2 -> D3), W3 +2.2, W1 +1.2, with no sign of flattening in this range. But it is only 3 points on a log axis, and top-1 has a ceiling: 3.6% of distinct wishes have 2 labels, and about 17% of non-leaf records of size 2-5 have another correct idea (data1 measurements).
- Honest extrapolation (A GUESS, NOT MEASURED; from log-linear and error-power-law fits that agree): from W2xD3 (76.1% big pooled, 83.0% all), 30x more data (about 16M samples) gives big about 81-83%, all about 86-87%. 100x gives big about 83-86%, all about 87-89%. Adding 30-100x params on top adds only about 1 more point. The power-law fit says error shrinks only as data^-0.08 on big nodes. No measured link exists from single-step top-1 to built programs: on our grid the built count stayed flat while top-1 rose 5 points. So "30-100x more" would probably be worth a few points of single-step skill; whether it moves "built on big programs" is unknown and would need the first-move problem (or the search cap) fixed in the same step.

## Pass lines (toyworld/scale1/PASS_LINES.md, written before the final runs, unchanged)
| line | result |
|---|---|
| P1 W2 big A top-1 +5 points D1 -> D3 | FAIL: +4.6 (71.9 -> 76.5) |
| P2 W2 big B +5 points | PASS: +6.5 (68.9 -> 75.4) |
| P3 W2 overall top-1 D1 < D2 < D3 each +0.5 | PASS: 80.1 < 81.8 < 83.0 |
| P4 at D2: W3 beats W1 by 3 and W2 by 1 on big | FAIL: W3 73.6 vs W1 74.0 vs W2 73.1 |
| P5 size error of W2 big A down 10% | PASS: -26% (8.87 -> 6.56) |
| P6 W2 big +2 points D2 -> D3 | PASS: +3.0 |
| P7 best model builds 4 or more big programs than W2xD2 (7) | FAIL: best is 7 (W2xD2, W1xD3), 6 for W2xD3 / W3xD3 |
| P8 no model more than 1 WRONG on the 40 big | PASS (W2xD3: 1, others 0; the W2xD2 re-run had 1) |
| P9 best model on hidden 60 at least 78% with at most 1 WRONG | FAIL for the best-by-top-1 model W2xD3 (76.7%); PASS for W3xD3 (80.0%), W2xD2 and W1xD3 (78.3%). Ambiguous: stated plainly as mixed, not a clean pass |
| P10 money line: P1, P2, P4, P6 and P7 all pass | FAIL (P1, P4, P7 fail). The second branch (parts rise, whole programs do not) is what was seen |

## Limits (plain)
- Subsets: 40 big programs is small (one program = 2.5 points; noise about +-3). The end-to-end part has a 20 s wall cap on a shared PC, so caps hit differently each run. The W2xD2 re-run showed 7 vs 10.
- Only W2xD2 got the extra re-run. No seeds were repeated for training (one seed per model). Differences below about 1 point in top-1 are noise (SE 0.9-1.5 on big pooled).
- D3 is 550k samples, not 600-800k, and D3 adds programs of the test size range (26-40); the D3s control says about half of the D2 -> D3 gain is not from that.
- 12 epochs for every run (not the 25 epochs of split1's 10-minute run). W2xD2 matches split1's accuracy anyway. The 1M model may want a different learning rate; not tuned.
- The model and features (16 rows, hand features) are split1's; a different design could scale differently. Test programs are same-generator programs, so these accuracies are about this random-program family only.
- Whole-program numbers use the hand bank, k, and the time cap of split1 v1 (the known bottleneck from split2: first move at the root of big wishes). That is probably why the built count does not move.
- Training-time column is wall time under load, not a clean benchmark.

## Files (toyworld/scale1/)
PASS_LINES.md, gen_new.sh, dump.ts (split1 dump with a data dir switch), train.py, run.ts (split1 run.ts with scale1 paths, 60-of-180 hidden), run_e2e.sh, waiter.sh, summ.ts, table.py, fit.py, confuse.py, leak.ts, ov.js, chainA.sh, out/ (new shards, verify results, model_*.json, metrics_*.json, train logs; 475 MB), feat/ (2.2 GB, rebuildable; total under 3 GB), results/ (e2e rows, summaries). Not edited: any other folder. All processes ended (checked 0 running). Nothing else was touched.

## Re-run
`cd toyworld/scale1; sh gen_new.sh` (about 12 min with 4 processes), then `DDIR=out/ node dump.ts <shard> feat/<shard>` for n_a0, n_b0-3, n_c0-3 and `node dump.ts test_<i> feat/test_<i>` for i = 0-15. Training: `python train.py <name> <H> <D1|D2|D3|D3s> 12`, for example `python train.py W2D3 192 D3 12` (H = 80 / 192 / 400). End to end: `sh run_e2e.sh <name> <nprocs>` (needs out/model_<name>.json), then `node summ.ts <name>`. Tables: `python table.py`, `python fit.py`.

