# M4c loop3: the model loop + the best no-oracle search merged (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session read out/final_summary.txt: matches.)

## Summary
1. loop3 = loop2 + E29b inverse search inside the loop (root 8 s, small children 0.5 s, last try 2 s) + time cuts (fail cache by table, easiest first, shorter failing tries).
2. Big 40 at 45 s: 22/40 (loop2 16, M4 12, old builder 9), 0 WRONG; faster (23.8 s vs 31.7 s mean).
3. 164 big test programs: 74/164 = 45% built (E29b alone 63), but 1 WRONG (a float edge -1e-16 the loop's checker missed; the judge caught it). Pass line L1 (0 WRONG) FAILED.
4. Buckets 3-11 22/24, 12-25 12/24, 26-40 11/24: not worse than loop2 anywhere, 0 WRONG.
5. 120 s cap gives nothing more on big 40 (22).
6. 21 of the 22 big builds used the inverse search: the hand-written search does most of the work (= old track; see DRIFT 2).
7. Thinker1 ranker not built in (time).
Pass lines: L2 L3 L4 L5 PASS, L1 FAIL.

## Files (model/loop3/)
loop.ts (MODE=loop|invonly|whole), inverse.ts, common.ts (scale probes), cuts.ts, head.ts, PASS_LINES.md, run_final.sh, sumf3.ts, out/final_summary.txt.
