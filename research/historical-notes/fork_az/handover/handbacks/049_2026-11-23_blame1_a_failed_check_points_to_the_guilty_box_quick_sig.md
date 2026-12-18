time: 2026-11-23T20:33:54.061Z
source: agent-aa91d19bdd09bb272.jsonl
(helper output, saved verbatim; not owner text)

# blame1: a failed check points to the guilty box (quick signal, 2026-11-23)

## Summary
1. Built it in toyworld/blame1 (copy of combo1; only sketch.ts and run.ts changed). Nothing else was touched.
2. How it works: when the built program fails on a counterexample (cex), the sketch is NOT thrown away. The cex row is added to the root wish and replayed down the tree. Each node gets its new sub-wish (the cex row derived down by the same move).
3. A node whose leaf or move cannot take the new row is the GUILTY box. Its inputs are right, its output is wrong. It becomes a hole carrying the new row, and it is re-proposed first (forced try). The old way rebuilt the whole sketch from scratch.
4. Also in the review loop: a node whose kids all meet their own specs but which fails its own spec is picked first, deepest first. It never fired in these runs (badPick = 0).
5. Big bucket (26-40), 10 programs: old 1, blame 1. Difference 0, so the line (>= 2) is NOT met. I did NOT run the full 40 big.
6. 12-25, first 10: old 4, blame 4. Same programs.
7. 12-25, all 40 (extra run): old 15, blame 17. That is +2, inside the known noise (about +-3 programs). Not proof.
8. 0 WRONG everywhere (every built program was right on the judge).
9. The guilty box was found in 7 of 7 cex rounds on the 40 mid. But the fix was a complete replacement only 1 of 8 times. So "blame helps" is NOT shown. "Blame finds a guilty box" IS shown.
10. Main limit: a cex happens rarely (7 times in 40 mid, once in 10 big). Most failures are "out of time" or "review rounds used up" before any program is built. So the idea has little room to help until more programs get built.

## Tables
Same caps (20 s, 1500 checks, review rounds 30, fix 3), edge questions fix2+edge on in both, 1 process each, run in parallel.

| bucket | arm | built | WRONG | can't (by reason) | mean ms | fix tries / accepted |
|---|---|---|---|---|---|---|
| 26-40, first 10 | old | 1/10 | 0 | out of time 8, rounds used up 1 | 19078 | 426 / 98 |
| 26-40, first 10 | blame | 1/10 | 0 | out of time 8, rounds used up 1 | 19076 | 504 / 123 |
| 12-25, first 10 | old | 4/10 | 0 | no legal move 1, out of time 2, rounds used up 3 | 10694 | 375 / 69 |
| 12-25, first 10 | blame | 4/10 | 0 | out of time 3, rounds used up 3 | 10325 | 346 / 63 |
| 12-25, all 40 | old | 15/40 | 0 | rounds used up 17, out of time 2, no legal move 6 | 6458 | 1470 / 278 |
| 12-25, all 40 | blame | 17/40 | 0 | rounds used up 14, out of time 3, no legal move 6 | 6440 | 1589 / 321 |

(The 12-25 first-10 rows are the same programs as the first 10 of the 40.)

Guilty-box counters, blame arm:

| run | cex rounds | guilty box found | box fix tries | fix gave a complete subtree | programs built that had a cex |
|---|---|---|---|---|---|
| big 10 | 1 | 1 | 4 | 2 | 1 of 1 (st_1-8, which old also built) |
| mid 10 | 1 | 1 | 1 | 1 | 1 of 1 |
| mid 40 | 7 | 7 | 8 | 1 | 1 of 5 programs with a cex |

- "Fix tries until done" did not drop. Total fix tries on the mid 40 were 1470 (old) vs 1589 (blame). The cex rounds are too few to see an effect.
- "Fix at the guilty box accepted": the fix was always accepted, because it is forced. It was a complete replacement in only 1 of 8 mid-40 tries (2 of 4 on big, 1 of 1 on mid-10). The other fixes left open holes (shown as `?` or `?!`).

## 2 blame traces (mid 40)
1. b2_f_m-5, hidden `[{a: div(n,n), b: cat(s,cat(s,""))}, {a: n, b: s}]`. Round 1 built a program that was wrong on a new input. The cex was replayed down the sketch. Guilty: one number box at depth 2, whose old leaf gave the wrong value on the cex row. The box was re-proposed with the cex row in its sub-wish and became `div(add(mul(mod(n,n),n),n),n)`. It was complete (DONE). The next round built the program and the judge said right.
2. b2_f_m-31, hidden `lget([{a:n,b:""},{a:n,b:"-"}], floor(mul(mul(n,0.5),n)), {a:n,b:"-"})`. Cex 1: guilty is a string box at depth 1. Its fix was `sat("-", floor(llen(if(lt(2,n), [], lcat(?!, [])))))`, which still has an unsolvable hole `?!`, so it stayed open. Cex 2: guilty is a list box at depth 8 (22 rows now). Its fix was again open (a hole inside `filter`). The program was not built ("review rounds used up"). This shows the weak point: finding the guilty box works, but the re-proposed box often cannot be completed.

## Limits
- The guilty box is found by replay. A node is guilty if its move or leaf cannot take the new row. A node that cannot be replayed drops everything below it. This is my design, not tested elsewhere.
- Guilty boxes were often at depth 0-1 (the top). Then "fix the guilty box first" is almost the same as "rebuild the top".
- Holes (no legal move) still use the old size-based blame. Only the cex path and the "bad node, kids fine" rule are new.
- Samples are small. The first 10 of each bucket, plus the mid 40 once, single run each. Noise is about +-3 programs, and results depend on timing.
- The full 40 big was not run because the signal line was not met.
- Pass call: the idea is NOT shown to help. 0 WRONG holds in all runs here.
- All my processes finished (the .done markers exist). No installs, no other folder edited.

## Files (C:\Users\ilver\Desktop\AI\toyworld\blame1\)
- sketch.ts: new rewish / cont / review / toHole, pick() with BLAME=1.
- run.ts: calls gen.cont when config has "blame":true (run with env BLAME=1).
- configs/old.json, configs/blame.json: the two arms.
- signal.sh: `sh signal.sh <bench> <n> <tag>` runs both arms in parallel.
- sm.cjs: `node sm.cjs b2 _m40` prints the table lines.
- results/: old_s10_b3, blame_s10_b3, old_s10_b2, blame_s10_b2, old_m40_b2, blame_m40_b2 (.jsonl; rows have a `bl` field with counters and traces), smoke/*.log.
