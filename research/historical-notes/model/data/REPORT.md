# M7: the data engine + a generative child-spec head (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session read out/verify2_result.json (3,151 graphs, 147,308 concepts, 0 failures) and out/final_summary.json: match.)

## Summary
1. DATA ENGINE: 3,151 verified concept graphs, 147,308 concepts (train 134,115 = 12x the old train set); every graph re-realises exactly; every concept has mined statements (622,773) and an aimed table.
2. Far more varied: 75,224 distinct concept behaviours (old 3,891), 15,309 signatures (old 224); 21% of concepts bigger than 8 nodes (old 2%); 9,871 library-concept instances (concept-level self-play).
3. Data pass lines A1-A4 all PASS. Fresh re-check of 212,986 statements: 0.14% refuted (statements are tested, not proven).
4. GENERATIVE child-spec head (token model over core ideas + value-aware reranker): GENERATES child columns instead of picking from a hand list; every proposal checked by composing to the parent.
5. vs the old hand bank on small parents: top-1 exact 30.9% vs 19.1%, top-1 composes 38.7% vs 22.0%; within 81 checked tries about equal (58.1 vs 58.3); on big parents the bank still wins (32.0 vs 45.3).
6. Head and bank together compose in 73.4% of small items (post-hoc).
7. Safety: 1,544 accepted proposals re-checked by an independent evaluator: 0 failures; shuffled control accepted 0.
8. Head pass lines B1 B2 B3 FAIL (58.1 vs 60; beyond-bank 17.8 vs 20; top-1 vs thinker1's numbers), B4 B5 PASS.
9. Limits: still random-program based (not real code); no lambdas in the head vocabulary; children max 6 nodes; weak on the old toy set (shift).

## Files (model/data/)
PASS_LINES.md, ig.ts, gen2.ts, common2.ts, verify2.ts, stats2.ts, items.ts, bank.ts, tok.ts, head.ts, run_all.sh, out/ (d2_train_*.json, d2_heldout_*.json, model_final.json, final_summary.json). `sh run_all.sh`.
