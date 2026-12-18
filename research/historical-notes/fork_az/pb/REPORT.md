# PB REPORT: can the arena teach itself to rebuild held-out real functions? (2026-12-07)

## Short answer
NO. Round 1 hit my kill line, so I stopped. Pass lines were in PASS_LINES.md (written before any number).
- Frozen memory: 67 of 240 held-out targets rebuilt (27.9%).
- After arena round 1 (61 new pieces + learned policy): 66 of 240 (27.5%). Difference: -1 target (-0.4 points, 95% range over libraries -1.9 to +0.9).
- Kill line was "round 1 gain <= +1 point". It is -0.4. FAIL.
- Rounds 2 and 3, the random-library control and the shuffled-credit control were NOT run (the kill rule says stop). So L1, L2, L3 are not shown, not "partly". The learning loop did not help at round 1.

## What was built (all in fork_az/pb/)
- psearch.js: night2/b BUILD search, copied (night2/b not touched). Adds: library pieces, policy tie-break, task proposer, exact gate. Same sandbox (node --permission, no writes, no children, env cleared, network blocked). RAM about 0.4-0.7 GB, Idle priority, 1 process.
- Proposer: pipe f.g, fallback (throws / falsy), wrap (text before/after), wrap before the input, small input and output changes (lower, first word, reverse ...). Hidden witness always known. Weights follow the policy (pieces and pairs that succeeded before).
- Gate (exact): same output twice, not constant, not identity-like, >= 30 informative outputs and >= 8 distinct, behaviour not equal to any pool or library function (81-input signature), not seen before, NOT solved by the cheap solver (single piece / piece with text around it), and solved by the full solver (rebuild rule on the 1,232 unseen inputs; the plan said about 1,400, the real number in night2/b is 1,232).
- Success -> new piece in memory (cost like one piece) and policy counts (pieces, chain pairs, predicates), used as a tie-break among equal-cost programs and as proposer weights.
- Leak control: every new piece and success carries its provenance (all pool functions inside it, including the hidden witness). For each target only pieces and counts with provenance clear of that target's removed set are used (same strict removals as night3/b). Script check: 0 leaks over 22 library uses in results.
- Targets: the same 240, k = 20, strict job3.json. drv.py runs it, analyze.py compares (paired, bootstrap over libraries).

## Sanity check of the base
Frozen BUILD 67/240 here vs 72/240 in night3/b; NN 62 vs 64. Slightly lower because I fixed a list of 249 functions as banned (the ones night3/b banned for slowness at some point) so all conditions use the same set. This is the baseline for all comparisons.

## Arena round 1 (what the arena did)
396 proposals, 250 solver runs, 2,212 s. Fate: trivial 88, cheap-solved 80, same as a pool function 56, solved but wrong on unseen 60, unsolved 47, admitted 63 (61 new distinct pieces), repeat 2. Admitted: 31 pipe, 22 fallback, 10 small changes. Wrap tasks are never admitted (the cheap solver gets them). 106 different pool pieces appear in admitted tasks; at most 3 tasks share one. Only 6 of 63 found programs are text-identical to the witness; the rest are look-alike substitutions (another library's twin).
Gate on vs gate off (diagnostic, 73 solver runs, different random seed, no library change): gate off admitted 40, of which 26 (65%) are trivial (text around one piece, or a single existing piece); gate on admitted 0 of those. So the gate does its job. It is the same finding as e3.
Collapse watch: I only ran 1 round, so no per-round trend. Round 1 itself was diverse (list above).

## Why no gain (what I see, not proven)
- Only 7 of 240 targets chose a program that touches a new piece. One was gained, none helped otherwise.
- Gained 1 (is-decimal): top programs are validator:isOctal(head(x)) etc. using 3 new pieces. No leak by provenance. It fits 1,232 unseen inputs, but the program looks like luck, not a real rebuild of the idea. Counted as 1.
- Lost 2 (lodash mapKeys, b4a byteLength): the policy tie-break changed which equal-cost programs vote; the vote then got a few unseen inputs wrong (98%, 96%). So the policy did harm, not good.
- New pieces are compositions the solver could already find by itself with level-2 search. They only saved a step (cost 1 instead of 2). The memory is 2,447 pieces; 61 new ones is 2.5%.
- Same lesson as e3: the learned part does no better than what search already does.

## Finding vs building
- Finding (retrieval) is still the whole result: NN 62 vs BUILD 67. The arena added no new finding or building.
- Building by the loop itself: 0 solid targets. 1 odd one.
- Hand check (L4) on gains: only 1 gain, and it is doubtful.

## Limits
- Only round 1 and only 1 seed of the arena. Round 2/3 might behave differently, but the kill line was written for this reason and I did not change it. Library after 3 rounds would be about 180 pieces (7%), so a +5 point jump is very unlikely from this loop.
- The policy is a tie-break only; a stronger learned guide (net) was not tried.
- Equal-compute controls (random library, shuffled credit) were not run.
- Banned set fixed from night3/b; 2 targets differ from the old run by tie noise anyway.
- Numbers come from my scripts (analyze.py). I looked at the 3 changed targets by eye, not at every success.

## Next (proposal, untested)
Drop "library from own successes" as the lever. If continuing, the only thing that grew results in night3/b was more REAL functions (+2.7 points per doubling at the end). The arena's own tasks do not add real functions.

## Files
PASS_LINES.md, psearch.js, box.js, pc.py, prep.py, drv.py, gateoff.py, analyze.py, base.json, run.log, out/ (eval_frozen.jsonl, eval_L1.jsonl, arena_L_r1.json/.out, arena_L_r1_gateoff.json, state_L.json, alive.json, banned_extra.json).
Run: python prep.py; python drv.py eval frozen none none; python drv.py arena L 1 learned 3000 2700 250; python drv.py eval L1 L@1 learned; python analyze.py frozen L1
