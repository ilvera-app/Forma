time: 2026-11-23T20:30:34.395Z
source: agent-a01aec4ae6363f162.jsonl
(helper output, saved verbatim; not owner text)

# meet1: build from both ends (bottom-up pieces meet the top-down wish) (2026-11-23)

## Summary
1. Made toyworld/meet1 (copy of combo1). New flag in config: "meet":{"maxSz":10,"evals":8000,"ms":250}. Nothing else edited.
2. Bottom-up side: grows pieces in size rounds 4..10 (neg/floor/slen/not/llen, all binary ops, if-then-else). It keeps one piece per value table on the wish rows, so it is deduped by values.
3. Pieces are indexed by value-table fingerprint. An open sub-wish whose rows are all exact values is matched by one lookup. Wishes with "any" or condition rows still scan the list.
4. A match closes the sub-wish. Then the normal checks, the questions (fix2+edge) and the final judge run as before.
5. QUICK SIGNAL: meet does NOT beat base. Big 10: base 2, meet 1. Mid 10: base 4, meet 3. 0 WRONG in all four runs.
6. Because the rule (meet beats base by >= 2 on big) failed, I did NOT run the full 40 big + 40 of 41-60.
7. Every meet was a small piece: size 2-5 only, none above 5. The big 8-12 node pieces never matched a sub-wish. Base already closes the same small things, so the bigger bank adds nothing.
8. Cost: a bigger bank costs time. Bank building was about 3.0 s per program on big (base 0.4 s), and memory rose from 467 MB to 684 MB. With a full 1500 ms cap per bank it was far worse: every bank hit the cap, and none of 3 test programs were built.
9. Reading: sub-wishes in these programs are not "a value table of a small term of the inputs". They have condition rows, or need pieces (map/lcat/filter) that bottom-up does not enumerate. So the two ends do not meet at size 8-12.
10. Not a pass. Dead as built; it is an untested hope only for a different bottom-up (lambda bodies, map sources).

## Quick signal (10 programs each, same caps MS=20000 BUDGET=1500, fix2+edge both)
| bucket | config | built | WRONG | can't by reason (time / no legal move / too deep / no way) | mean ms | meets | meet sizes | mean bank ms | max rss MB |
|---|---|---|---|---|---|---|---|---|---|
| big 26-40 | base | 2 | 0 | 3 / 4 / 1 / 0 | 16,753 | 0 | - | 388 | 467 |
| big 26-40 | meet | 1 | 0 | 5 / 4 / 0 / 0 | 21,520 | 43 | 2:1, 3:30, 4:8, 5:4 | 2,966 | 684 |
| mid 12-25 | base | 4 | 0 | 3 / 3 / 0 / 0 | 9,860 | 0 | - | 89 | 418 |
| mid 12-25 | meet | 3 | 0 | 4 / 1 / 0 / 2 | 8,848 | 19 | 3:16, 4:1, 5:2 | 692 | 611 |
"meets" = sub-wishes closed by a bottom-up match (counted per search try, repeats included). The meet counts come from the 10-program runs; the base rows have 0 because the match counter only counts in meet mode.
Bank size: up to about 3,200-3,900 pieces per bank (base 400-550). The size cap of 8000 pieces-made was hit in 32 of 32 and 49 of 49 banks on the 3 test programs; in the 10-program runs capped counts were not summarized separately.
Earlier smoke with the big cap (40000 evals, 1500 ms): 0 of 3 built, bank about 1.1 s each, rss up to 875 MB.

## 2 examples of a meet
1. b2_f_m-1 (size 21, built, right): sub-wish of type record {a:num, b:str}, 16 rows, depth 2, closed by a size-3 piece rec(a=3, b=t). Another at depth 4 (type num) by a size-5 piece div(1, sindex("", s)).
2. b2_f_m-9 (size 21 hidden: lcat([sat("-",n), sat("a",n)], ...)): str sub-wishes at depth 2 to 7 closed by size-3 pieces sat("-", n) and sat("a", n). Program not built (the rest of the tree failed).
Both are pieces the old hand bank could already make. No example of a big (8+) piece meeting a sub-wish exists.

## Limits
10 programs per cell (noise about +-1 to 2, so the meet-vs-base gap is also inside noise; it is a no-signal, not a proof of harm). One config of caps (8000 evals, 250 ms per bank). Index only for wishes whose rows are all exact; others scan. Meet only hits sub-wishes in the root scope; piece sets are per scope (lambda variables get their own bank). Memory numbers are process rss, not the bank alone. Base rows use basee (= combo1 edge config, fix2+edge).

## Files (toyworld/meet1/)
gen.ts (meet switch, index, MEET counters, MEETLOG=1 prints each meet), run.ts (config meet, extra row fields meetN/meetSizes/meetDepths/bankMs/rssMB), configs/meet.json and configs/basee.json, sig.sh (the quick signal), sm.mjs (summary: `node sm.mjs _q`), results/*_q_*.jsonl, smoke/*.log. Run: `node run.ts meet b3 0 1 10 _q` (NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules). Other folders untouched. My runs all finished; no process of mine left (other node.exe in the list are not mine)."
