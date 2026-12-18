time: 2026-11-24T10:37:39.246Z
source: agent-a1431ae5c955620e7.jsonl
(helper output, saved verbatim; not owner text)

REPORT m14b (aimed edge questions in the loop's own generator). Time ran out on the big sets: only layer ran in full.

SUMMARY
1. What changed (copy of m14, m14 untouched; new file model/m14b/ts/edgegen2.ts, srv.ts patched):
   - The loop's OWN generator now asks string LENGTHS c-2..c+2 for every whole-number literal (0..200), fixed lengths 0..16, 20, 24, 32, 40, 48, 64 and 100, and string-literal lengths +-1. They are crossed with other inputs.
   - It also asks subnormals (5e-324, 1e-323, 1.5e-323, 2e-323, 1e-310, 2.2e-308, 2.3e-308, 4.4e-308 and others, plus their float neighbours), subnormals scaled by each literal, and the old v2 neighbours. These are crossed with other inputs.
   - Table rows used to accept leaves/cuts: 80 rows, now 25% edge1 q1, 20% edge questions v2, 25% aimed (the rest random). Before it was 35% and 35%.
   - The loop's final root check: the 4000 random questions plus a scale pool that now includes subnormal magnitudes, and the new edge and aimed questions with the literals of the old body and the candidate.
   - The judge's sets were never used by the generator.
2. LAYER (58 graphs, the full set, same settings): 1,114 roots, 704 built and right = 63.2% (m14: 721 = 64.7%, so -1.5 points). WRONG 1 (m14: 4). 0 WRONG is NOT reached, so the line stays FAIL. Re-judge with another seed: 0 differences. Roots built but rejected by the loop's own check: 15 (m14: 8). The 3 m14 string-length and subnormal WRONGs on layer are gone: 95/7 now has 21 of 21 right (m14 had 20 of 21).
3. long100, union4, union10, union20: NOT finished. The PC was shared with other jobs (about 650-1,450 s per graph). I stopped them to stay inside the 90 minutes. Only the first graphs by index finished. These are small subsets, not the sets. long30 was not run. The P5 control was not re-run (m14's ctrl.jsonl copied, unchanged).
4. The 1 WRONG left on layer is a new family: a callee's literal is invisible to the root's questions (see below). I did not fix it. A fix I propose but did not test: take literals from the inlined body (with callees expanded), in both the table rows and the final check.

TABLE (m14b vs m14 on the SAME graphs)
| set | graphs run | roots | built (m14b) | built+right m14b | built share m14b | WRONG m14b | m14 on same graphs: built+right, share, WRONG |
|---|---|---|---|---|---|---|---|
| layer | 58 of 58 | 1114 | 720 | 704 | 63.2% | 1 | 721, 64.7%, 4 |
| long100 | 2 of 7 (first by index) | 200 | 125 | 121 | 60.5% | 0 | 116, 58.0%, 0 |
| union4 | 1 of 8 | 92 | 63 | 62 | 67.4% | 0 | 57, 62.0%, 0 |
| union10 | 2 of 6 | 384 | 243 | 242 | 63.0% | 0 | 237, 61.7%, 2 |
| union20 | 1 of 3 | 390 | 244 | 242 | 62.1% | 0 | 244, 62.6%, 0 |
| long30 | not run | - | - | - | - | - | whole set: 242 right, 57.6%, 1 WRONG |
(m14 whole-set numbers for reference: layer 64.7%, long100 50.6%, union4 66.9%, union10 61.5%, union20 63.4%.) In the subsets m14b is not lower than m14 on the same graphs. The only share drop seen is layer, -1.5 points.
Subset totals over long100, union4, union10 and union20: 1,066 roots, 0 WRONG for m14b. m14 on the same graphs had 2 WRONG, both in union10. Re-judge differences 0 everywhere. This does not show 0 WRONG on the full sets.

EVERY WRONG LEFT (1)
- Graph d2/layer/heldout/95/51, function 21, found by the judge at set judge3, input [-10.5].
  - Original: f21(x) = -1 * f8([], x), where f8(l, y) = y - f6(l, "a") and f6(a, b) = f4(a, b) - 10.
  - Built: f6([x], "a") - x. It passes the loop's own check but differs at x = -10.5.
  - Cause: the literal 10 is inside the callee f6, so -10.5 is not a neighbour of any literal in the root's own body or the candidate. The loop's questions never asked it. The family is "neighbours of literals inside callees". This is not a string-length or subnormal error.

OTHER NOTES
- Every number comes from a script; I looked at the 95/51 case by hand and the diff is real (the built and original bodies differ).
- Cost: with the loaded PC, wall time per graph was about 1.5-3x m14's (the larger final check plus other jobs on the machine). I did not measure the check cost alone.
- I started and killed only my own processes; no "Ilvera OS" involvement.

FILES (C:\Users\ilver\Desktop\AI\model\m14b\)
ts/edgegen2.ts (new aimed generator, checker pool), ts/srv.ts (patched: rootRows2 and finish), out/final/layer.jsonl (58 graphs), out/final/long100.jsonl (2), union4.jsonl (1), union10.jsonl (2), union20.jsonl (1), logs A/B/C/D/E1/E3/F.log, sim_*.jsonl and ctrl.jsonl (copied from m14, not new), sched.sh (queue helper). summ14.py was not re-run; it expects full sets. The numbers above come from a small script over the jsonl files.
