# Pass lines for taste2 (written 2026-11-23 BEFORE the final run; not to be changed after)

Question: taste as refinement rounds. Round 0 = safe raw-A model (k=1, widen). Rounds 1..R: top levels first (round r = subtrees at depth r-1 of the current program),
try a smaller re-split of each subtree, keep it only if it builds exactly (kernel-checked) AND is strictly smaller (or same size and shallower).
Same 1200 test wishes (test10..15) as splitter_v2 / taste1. Reference = round 0 (raw-A with widening).

Each variant (proposer) is judged on its own:
0. WRONG = 0 after every round: both core.ts evaluators (verify.ts) AND an independent numpy evaluator. Any wrong = FAIL.
1. SOLVE: solve rate after every round is EQUAL to round 0 (same wishes solved; nothing lost). Anything else = FAIL.
2. SIZE: by round 3, mean parts/best at the shallowest depth <= 1.05 (round 0 is about 1.20).
3. DEPTH: mean (levels - d*) after round 3 <= 0.25.
4. CHECKS: total checks (round 0 + all rounds up to round 3), mean per wish <= 4x the round-0 mean.
5. Monotone: size never grows from round to round (guaranteed by the accept rule; verified).
Report also (no pass line): rounds 0,1,2,3,5 table, "can't", comparison with taste1 rows (raw T3, raw-C k=2) at equal total checks.
