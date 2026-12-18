time: 2026-11-25T00:26:42.281Z
source: agent-af8778a96c0e54e20.jsonl
(helper output, saved verbatim; not owner text)

Summary: no-pool right went from 130 to 162 of 186 (12 layer projects) and from 182 to 230 of 274 (15 check projects). WRONG stayed 0 in every run. All work is in model/innov/e127/ (copy of e123, other folders only read). One process at a time, OMP_NUM_THREADS=2, Idle priority. I did not run the final config on the check set, so 230/274 is the last check-set number (E132).

New LOG.md lines: E127, E128, E129, E130, E131, E131b, E132, E132b, E133, E134. After each experiment I sent a short message to "main" with the checked numbers.

Numbers per step. I re-ran the E123 baseline on the check set here and got 185 built / 182 right / 0 WRONG, as logged before. The 12-set baseline of 130 is the earlier E123 value.

| Step | 12 set (186 roots) | Check set (274 roots) |
|---|---|---|
| E123 start | 130 | 182 |
| E127 edge split | 133 | 209 |
| E128 hard decoder sweep | 145 | 219 |
| E131 NR=160 rows per root | 151 | 227 |
| E132 affine leaf | 155 | 230 |
| E134 strong sweep (HK=600 HR=10 HMAX=80) | 162 | not run |

Top 3:
1. **E127, edge split cut (tryEdgeCut in e127/ts/srv.ts, EDGECUT=1).**
   - It cuts into "if EDGE then const else child". The edge tests are empty, length 1, 0/1, <0, NaN and a bool input.
   - The edge rows must give one constant output, and the child table is the remaining rows.
   - It is a hand rule, not learned, but deterministic and cheap. On the check set it gave +27 right (182 to 209).
2. **E128, hard decoder sweep (HARD=1, dec.py realise(hard=True)).**
   - Only concepts still open at the end get 300 samples x 6 rounds, a temperature schedule of 0.8/1.2/1.6, and a cap of 40 per project.
   - It gave +12 on the 12 set and +10 on the check set. About 35% of the hard tries were accepted.
   - Cost is roughly +70% wall time.
3. **E131, NR=160 rows per root instead of 80.**
   - In E129, 15 of the 37 failures were "built, fits the 80 rows, own check finds differences". With 160 rows, built-but-not-right on the 12 set fell from 12 to 1.
   - It gave +6 on the 12 set and +8 on the check set, and it was faster.
   - E132's affine leaf (x*a+b fitted, exact on all rows) added +4 and +3.

Negative or neutral results: E130 (depth cap 9: no gain), E133 (affine side in the edge cut: -3, left off), and the both-sides edge variant (srv2.ts: identical to E127).

E129 failure list in plain words, from the 22 open concept tables of the 12 set. These are read by hand from the first 8-12 of 80 rows, so they are guesses, and no fix was tried:
- 15 roots are built and fit the table but fail the wider check. There is no counterexample round back from the own check. More table rows fixed most of them.
- Sign of zero: the output is -0 or 0 depending on the signs of the inputs, and NaN/Infinity in gives NaN out.
- Hidden float constants (6*y, len*3.333, 0.375).
- Piecewise sign (x/2 for x>=0, -x/2 otherwise).
- A string result of the form "second argument if some string test, else empty".
- Bool leaves that test a number and a string together.
- List plus string tables that scan the list.
- Counters like length divided by k.
- Tables stuck at tree depth 5-6, but raising the depth cap did not help.

Config for the best run: `EDGECUT=1 AFFLEAF=1 HARD=1 NR=160 NG=80 HK=600 HR=10 HMAX=80 bash e127/go.sh TAG STEP` (STEP=5 gives the 12 set, STEP=4 the check set).

Files: C:\Users\ilver\Desktop\AI\model\innov\e127\ts\srv.ts (tryEdgeCut, tryAffineLeaf, MAXD), dec.py, diff14.py, go.sh, summ.py. The open-concept dumps are out/open129.jsonl and out/open129.txt.
