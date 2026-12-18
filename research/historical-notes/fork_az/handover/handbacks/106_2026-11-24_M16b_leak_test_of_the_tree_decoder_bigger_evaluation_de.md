time: 2026-11-24T13:28:25.084Z
source: agent-aed9a723e578167fe.jsonl
(helper output, saved verbatim; not owner text)

# M16b: leak test of the tree decoder, bigger evaluation, decoder inside the whole-project loop (2026-11-24)
(Written by a helper agent. All numbers come from model/m16b/out/summ3.txt and out/summ_loop.txt. PASS_LINES.md was written before the final runs and never changed.)

## Summary
1. LEAK TEST: I retrained the decoder twice with the same data, seeds and schedule: A = every "result = <formula>" statement removed (shape/relation statements and table rows kept); B = table rows only. Both are leak-free.
2. On 600 eval items, A is 46.4% correct at sizes 8-12 and B is 45.3%. The size<=7 enumerator at equal checks is 8.9%. That is 5x.
3. Loop concepts: A 49.7% vs enumerator 6.7% (7x). Sizes 13-20: A 27.8% (M16 leaky run: 37.3%, but on other items; see table).
4. There is no big leak. On the 268 items both runs did, sizes 8-12: old spec 44.0%, A 38.5%. The old net given A's statements (no retraining) still gets 61% on 100 items vs 63% with all statements.
5. Wrong-spec control FAILS again: it fits 7.0% of 100 items (pass line 2%). M16 had 11.1%.
6. LOOP: decoder as leaf realiser (tried after the exact table lookup fails, plus one sweep over concepts still open at the end). long100 built-and-right: 73.4% with decoder vs 50.3% without (same checker, same 7 graphs). M14 was 50.6%.
7. WRONG = 0 on every root I ran (976 with decoder, 700 without). But layer and long30 ran only on subsets (8 of 57, 4 of 14 graphs), so "0 WRONG on all three full sets" is NOT shown.
8. The rotated-output control keeps 0 of 88 decoder tries (0 of 18 leaf tries, 0 of 498 cut tries).
9. About 100 leaves closed by the decoder on long100 lifted 162 roots, because roots that call a closed concept now build too. Several decoder programs are odd or bloated (examples below).
10. Cost: +12% seconds per graph on long100 (1013 s vs 903 s).

## Part 1-2: leak test and evaluation (600 items, fixed shuffled order of the 1,400; 150 per shard x 4)
Cell = fits all rows % / correct % (correct = equal to the true program on 150 fresh inputs). Source: out/summ3.txt.
| run (n=600 unless noted) | <=4 | 5-7 | 8-12 | 13-20 | all | loops |
|---|---|---|---|---|---|---|
| decoder A (no formula statements) | 91.9 / 90.2 | 79.8 / 78.3 | 48.6 / 46.4 | 28.4 / 27.8 | 58.5 / 57.0 | 52.1 / 49.7 |
| decoder B (tables only) | 94.3 / 92.7 | 75.2 / 73.6 | 46.4 / 45.3 | 26.6 / 24.9 | 56.8 / 55.3 | 46.6 / 44.8 |
| enumerator <=7, equal checks (100 per round) | 34.1 / 33.3 | 7.0 / 6.2 | 8.9 / 8.9 | 3.0 / 3.0 | 12.0 / 11.7 | 7.4 / 6.7 |
| enumerator <=7, 600 per round | 46.3 / 44.7 | 22.5 / 21.7 | 15.6 / 15.6 | 7.7 / 7.7 | 21.2 / 20.7 | 15.3 / 14.7 |
Counts per bucket: 123 / 129 / 179 / 169. Overfit (fits rows but wrong on fresh): A 2.6% of 351 fits.
Checks per concept: A 181, B 194, enumerator 204 (equal). The enumerator results are the M16 runs on the same 1,400 items, reused (same items, same code).

Same 268 items for the old (leaky) spec, A and B (the leak comparison):
| run | 8-12 | 13-20 | all |
|---|---|---|---|
| OLD spec (M16, all statements) | 44.0 | 37.3 | 59.3 |
| A | 38.5 | 34.3 | 57.1 |
| B | 42.9 | 35.8 | 58.6 |
On these 268 items, A is a little below the old spec at 8-12 (38.5 vs 44.0, 12% lower; B 42.9). On 100 other items: old 53.6, A 53.6, old net with A statements at test time 57.1 (8-12). Small samples (n=91 and n=28 at 8-12), so read the sizes as "about the same, maybe a few points lower".

Wrong-spec control (outputs rotated by 7 rows, spec A, 100 items): fits 7.0% (<=4: 15%, 5-7: 9%, 8-12: 7%, 13-20: 0%). As in M16 the hits are mostly near-constant outputs; I did not re-read examples this time.

### Pass lines, part 1-2 (as written in PASS_LINES.md)
| line | result | numbers |
|---|---|---|
| L1 A 8-12 >= 2x enumerator and >= 5% | PASS | 46.4% vs 8.9% (5.2x) |
| L2 A loops >= 2x enumerator and >= 5% | PASS | 49.7% vs 6.7% (7.4x) |
| L3 B 8-12 >= 2x enumerator and >= 5% | PASS | 45.3% vs 8.9% (5.1x) |
| L4 no leak: A >= 75% of old spec at 8-12 (same items) | PASS | 38.5 / 44.0 = 0.88 |
| L5 A at 13-20 >= 2% | PASS | 27.8% |
| L6 overfit <= 10% | PASS | 2.6% |
| L7 wrong-spec control fits <= 2% | FAIL | 7.0% (n=100) |
| L8 >= 600 items for A and B | PASS | 600 and 600 |

## Part 3: decoder in the whole-project loop
What was built (model/m16b): copy of the M14 loop with the M14b checker (aimed questions; M14b files copied as of 10:28, not changed in M14b). Two changes to the loop's own check, as the coordinator asked: (1) literals of every callee (raw bodies, transitively, for the original and the built program) go into the acceptance rows and the final root check; (2) sums and differences of pairs of literals are added to the number edge values. Reason for (2): after (1) alone the one known M14b WRONG (graph d2/layer/heldout/95/51, root f21, differs at x = -10.5 = -(10 + 0.5), a literal in a callee meeting another literal) was still WRONG; with (2) it is 0 WRONG. That graph then costs about 44% more time (244 s vs 169 s). Decoder = spec B net (tables only). It runs on a concept's 80-row table: 6 visible rows, 96 samples x 4 rounds, counterexample rows, accepted only if it fits all 80 rows, then the loop's own check and the judge. At most 30 decoder tries per project. Order: the exact table lookup first, the decoder only when that fails (not before it), and one decoder sweep over concepts still open at the end.

| run | graphs | roots | built | built AND right | WRONG | built but own-check rejected | decoder closed / tried | s per graph |
|---|---|---|---|---|---|---|---|---|
| long100 OFF (decoder off, same checker) | 7 of 7 | 700 | 375 | 352 (50.3%) | 0 | 23 | 0 / 0 | 903 |
| long100 ON | 7 of 7 | 700 | 537 | 514 (73.4%) | 0 | 23 | 100 / 255 (20 in the sweep) | 1013 |
| long30 ON (every 3rd graph) | 4 of 14 | 120 | 97 | 94 (78.3%) | 0 | 3 | 17 / 30 | 252 |
| layer ON (every 6th... indexes by STEP=8) | 8 of 57 | 156 | 107 | 106 (67.9%) | 0 | 1 | 14 / 39 | 174 |
| layer, outputs rotated (control) | 5 | 86 | 0 | 0 | 0 | 0 | 0 / 88 | 294 |
Subset graphs were fixed by index before looking at results (long30: every 4th; layer: every 8th). Per graph on long100, ON beats OFF on all 7 (right roots OFF to ON: 60->77, 54->74, 64->84, 25->86, 56->63, 53->72, 40->58).
M14 numbers on the SAME graphs: layer 62.8% (98 of 156) vs ON 67.9%; long30 66.7% (80 of 120) vs ON 78.3%. M14 on the full sets: layer 64.7%, long30 57.6%, long100 50.6%. Not run: decoder-off on layer and long30; the full layer and long30 sets; union sets.

| line | result | numbers |
|---|---|---|
| Q1 WRONG = 0 over all roots of layer + long30 + long100 | NOT MET as written (0 WRONG on all roots run, but layer and long30 were subsets) | 0 of 976 roots (decoder on), 0 of 700 (off) |
| Q2 long100 >= 55.6% | PASS | 73.4% (7 of 7 graphs) |
| Q3 layer >= 64.7% and long30 >= 57.6% | NOT TESTED as written (subsets only); on the subsets, higher than M14 on the same graphs | layer 67.9% (8 graphs), long30 78.3% (4 graphs) |
| Q4 ON higher than OFF on long100, WRONG(ON) <= WRONG(OFF) | PASS | 73.4% vs 50.3%; 0 vs 0 |
| Q5 rotated control: decoder keeps <= 5% of tries | PASS | 0 of 88 (and 0 of 18 leaf, 0 of 498 cut) |
Not as written means: do not count it as a pass.

Examples of decoder-closed concepts (out/final/dec_exprs.log, only logged for the long30/layer/rot runs, 31 programs; sizes 3-22 nodes, 9 with map/fold/filter): map(x, q -> rec{a: q, b: "-"}); map(x, q -> sat(q, 1)); list(num, llen(lcat(x, x)), 3); mod(x, x) (a child that is 0/NaN); llen(lcat(lcat(x,x), lcat(x,x))) (= 4 * len x, bloated); one 22-node program with a long chain of lcat of empty lists (dead parts). Some are right-but-ugly, some match a table only by accident of the 80 rows; the root check and the judge decide, not the shape.

## Limits (plain)
- The big loop gain is mostly a chain effect: 100 closed leaves unlocked 162 more roots (roots that call them). It is not 162 decoder wins.
- long100 is only 7 graphs, the same ones as M14. layer and long30 are subsets (8 and 4 graphs), no decoder-off run there. A full-set run is needed for Q1 and Q3.
- The decoder runs after the exact lookup; "before" the lookup was not tried.
- Leak test: statements are one source of leak; the table-derived features in the spec vector (output compared to input columns) are allowed by the task but still could favour simple forms. The nets were stopped at epoch 3 of 6 like M16, so they are mid-training.
- Wrong-spec control still fails (7%, line 2%).
- Eval order overlaps M16's first items; A/B results are from one run each (no seeds repeated).
- m14b was still partial when I copied it; I did not touch its files.

## Files (model/m16b/)
PASS_LINES.md, prep2.py (leak-free spec vectors), train.py (retrain), out/net_A.npz, out/net_B.npz (+ .json), gen.py (modes A, B, controlA), dec.py (decoder as realiser), diff14.py, run14.py (hooks), ts/srv.ts and ts/edgegen2.ts (checker: dcheck/daccept/tab, callee literals, pair sums), summ3.py, summ_loop.py, sched*.sh, out/summ3.txt, out/summ_loop.txt, out/gA_*.jsonl, gB_*.jsonl, gcA_0.jsonl, gAi_0.jsonl, out/final/{off,on}_long100_*.jsonl, on_long30, on_layer, rot_layer, dec_exprs.log.

## Re-run
cd model/m16b; set NODE_PATH=C:\Users\ilver\Desktop\AI\tsmeasure\tools\node_modules and PYTHONIOENCODING=utf8; PY = Python312 python.
1. python prep2.py (needs model/m16/out/train.pkl and tr_*.jsonl), then python -u train.py 6 out/net_A.npz 512 ZA 3 and python -u train.py 6 out/net_B.npz 512 ZB 3 (about 30 min each).
2. Eval: python -u gen.py out/net_A.npz A out/gA_i.jsonl 96 4 1.0 i/4 600 for i = 0..3 (same for B with out/net_B.npz B; control: net_A controlA 0/1 100; old net: out/net_old.npz A). Enumerator results are copied from model/m16 (enum_*.jsonl). python summ3.py.
3. Loop: DEC_NET=out/net_B.npz DEC_MAX=30 python -u run14.py long100 i 4 out/final/on_long100_i.jsonl (i = 0..3); without DEC_NET for the decoder-off run; STEP=n takes every n-th graph; ROT=1 rotates outputs. python summ_loop.py.

