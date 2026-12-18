# M5: thinker v1 on the real concept graphs (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session read runs/summary_heads.txt: matches.
MAIN-SESSION NOTE: on pooled held-out CUT the "match features only" model scores 64.7%, ABOVE the full graph transformer (63.9%). So on CUT the network/graph context adds nothing yet; the gain over baselines comes from the features.)

## Summary
1. Thinker v1 (numpy graph transformer, typed edges, zoom views) trained by denoising (damage mix) on the REAL concept graphs + 56 extra repo graphs; heads CUT, REALISE, NK, CONFIDENCE, ADD, CHILD-SPEC, REUSE, CHILD-TABLE.
2. vs baselines: CUT 63.5% (frequency 33%), REALISE 88% (47%), child statements F1 79% (66%).
3. Graph context: +1.8 points pooled (pass line 5: FAIL); on REPO graphs +5 to +9 on CUT (context helps where there is real structure); on toy ~+1.
4. REUSE (call an existing concept): top-1 callee 71%, but precision stuck ~0.7 at every threshold (needs 0.9): FAIL. Reason: callees are unique by statements for only 42% of calls (70% with tables): the model sits at that ceiling.
5. CHILD-TABLE (which small column each child computes): exact 41.9% (frequency 38%), composes 49.2%, top-3 checked 60.2%. Bank holds the true child only 65.5% of the time (hand-written bank, <= 3 nodes).
6. Pass lines: P2 P3 P5 PASS; P1 P4 P6 P7 P8 FAIL.
7. Limits: small template data; bank hand-written; checker = evaluator, not Lean; no binders.

## Files (model/thinker1/)
feats1.py, net1.py, model1.py, train1.py, eval1.py, tabhead.py, tab/cols.ts, gen/gen_more.ts, runs/ (full_s0.npz, tab_full_s0_head.npz, summary_heads.txt), PASS_LINES.md.
