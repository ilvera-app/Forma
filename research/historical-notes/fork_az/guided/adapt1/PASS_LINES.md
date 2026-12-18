# ADAPT1 PASS LINES (written 2026-12-09 BEFORE any adapt1 number)
Idea: M25 test-time adaptation. Inside ONE search the guide net changes (last layer + bias, 65 numbers, trained online) using verified sub-results found so far in THIS search. Exact boolean world W1 (zero3 engine, 60,000 nodes, mixed expansion). Code in adapt1/ (copy of zero3 engine; nothing else changed).
Guides: LATE = zero3 F0 net at round 24 (47/60 at size 14). EARLY = zero3 F0 round-1 net (weak, ~30/360 hard). The round-8 net was never saved (only round 1 and 24), so EARLY stands in for "early round". 
Hits (proposal, not proven useful): the 6 stored values closest in Hamming distance to the target (all exactly evaluated) plus all their ancestors (the sub-terms they are built from) = positives; random other stored values = negatives. Update every k nodes (k = 2k, 5k, 10k): a few logistic steps on the last layer, then the whole open frontier is re-scored (cached hidden layer). Reset after each task unless the arm says carry-over.
Arms: FROZEN (baseline); TTT_true; TTT_shuf (same number of random nodes called hits: control); TTT_surprise (step weight larger when a hit had a low guide score); DIST (guide + fixed bonus for Hamming distance to target; control: is it only the HAND trick?); KNN (cheap variant: guide minus beta * Hamming distance to nearest hit value, re-ranks frontier every k); CARRY (adapter kept across tasks) + forgetting test.
Test sets: SET_E = 60 tasks, EARLY guide, sizes 9-11 (20 each, drawn from the zero3 test); SET_L = all 120 tasks size 13-14, LATE guide. Equal nodes 60,000 per task for all arms. Seeds: 2 (seed changes the task draw for SET_E and the adapter random draws; SET_L has the same tasks, adapter draws differ). All solutions re-checked by the independent judge.
Intervals: paired bootstrap over tasks (95%).
- P1 (main): best TTT_true arm solves >= +10 of 60 more than FROZEN on SET_E, lower bound > 0, in BOTH seeds.
- P2: on SET_L the same arm is >= FROZEN (point difference >= 0) in both seeds.
- P3: TTT_true beats TTT_shuf by >= +5 on SET_E (otherwise the gain is not from the hits).
- P4: cost: adaptation time per node reported; if arm needs > 1.5x wall time per node of FROZEN, it is reported as costing budget (no pass/fail, a note) .
- P5 carry-over: reported only: gain vs reset, and drop on earlier band (sizes 9-10 after carrying through size 13-14) vs FROZEN; any drop of >= 3 of 30 = forgetting.
- DROP: best TTT_true gain < +3 on SET_E in either seed -> stop and report as not working.
- Nothing is called a pass unless the number says so; "partly" is a fail.
