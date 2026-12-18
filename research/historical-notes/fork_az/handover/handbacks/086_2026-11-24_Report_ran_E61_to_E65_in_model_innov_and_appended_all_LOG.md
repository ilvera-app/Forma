time: 2026-11-24T06:33:53.902Z
source: agent-abb0400b5bfe01645.jsonl
(helper output, saved verbatim; not owner text)

Report: ran E61 to E65 in model/innov/ and appended all LOG lines to model/innov/LOG.md. Several of my interim messages were wrong. LOG lines E61b and E63b correct them, and the corrected numbers are below.

LOG lines (the full text is in model/innov/LOG.md):
- E61 (laws as moves): the law lcat(x,[])=x fires on 27 of the 200 parents. All 27 children equal their parent on the 40 rows, and there were 0 false fires. All 27 were already solved by G3, so it adds 0 solved parents. I first reported "180/200"; that was wrong.
- E61b (correction): the earlier join of "unsolved" with "pass-through" used (file, cid), and those ids repeat across graphs. Redone by line index, 8 of the 31 unsolved parents are pass-through. Four generic constant laws close 5 of them: if(true,a,b)=a, if(false,a,b)=b, or(a,false)=a and cat(a,"")=a. All 5 verified on the rows, with 0 false fires, so solved parents go from 169 to 174/200 (87.0%).
  - Two more are conditional. f6("",x)=x is a repo function law that would need mining (175). floor(x)=x needs "child is an integer" as a spec statement (177). Neither is tested.
  - Each rewrite leaves a strictly smaller child. It is a toy-generator pattern: the generator emits literal conditions, and real code rarely does.
- E62 (learned call chooser): a logistic regression on 14 features, trained on 217 train slots, keeps the true repo call in the top 10 for 85% of held-out slots and in the top 20 for 94%. Random order gets 53% and 68%, cost order 65% and 82%. After type filter and dedup there are only about 39 candidate calls per slot. The test has only 34 slots and the train set 55 positives, so the result is small and thin, and I did not run it end to end.
- E63 / E63b (what the 31 unsolved are): 8 are pass-through (see E61b). The other 23 are truly missing a child:
  - 9 miss a big composed child (12 or more nodes: map, if, let, lcat).
  - 7 miss a small concept over nested list chains (llen, lget, slen, fold or call over map/filter).
  - 4 miss a record with a big field.
  - 3 have an empty slot list (list-of-record types, N=0).
  - My first claim that half the gap is constants was wrong. The toy world has a closed vocabulary of 26 literals, and the ones I counted sat inside inlined function bodies.
- E64 (constants and caps): harvesting constants from the table (differences, ratios, common prefix) covers 68% of the literals of missing children. Raw table values cover 25%. Real code has open constants, so harvesting is untested there. Raising the call-argument and record-field caps rescued 1 of the 31. Removing the 400-column cut on call columns rescued 0 of the 31 (a negative control). The remaining gap is not a generation cap.
- E65 (wild, measurement): in an average child, a third of the rows are don't-care. Those cases are mostly if, and and or branches. The big missing children need all rows. Proposal, untested: hand each missing child to the loop as its own item with a partial table (needed rows only).

Top 3:
1. Close pass-through parents with generic laws (E61b). It is honest, because the child is strictly smaller. It is small (169 to 174), and the 27 lcat parents it also covers were already solved.
2. A learned scorer picks the call columns (E62). It beats the controls at top 10 and top 20. It is the safest cost cut, but it needs more training data and an end-to-end run.
3. The real remaining gap is big composed children, 23 of the 31, where all table rows matter. The builders should treat them as their own items, using the partial-wish idea from E65. This fits the zoom idea, and it is the next thing to build.

Scripts are in model/innov/: e61b.ts, e62.ts and e62_fit.py, e63.ts, e64.ts, e64b.ts, e65.ts. Outputs are in model/innov/t/.
