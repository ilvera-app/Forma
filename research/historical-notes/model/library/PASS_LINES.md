# PASS_LINES (M6 concept library). Written BEFORE the final runs (use.ts final on the held-out graphs). Never changed after.
Set from development runs on TRAIN graphs only (dev: 80/20 split of train units; dev2: fit on small toy programs, test on big train toy programs: dev2 gave tile coverage 19.5%, concept coverage 9.9%, size 5.7% smaller, meaning beat syntax-only by about 3 points). The example target "held-out coverage >= 30%" was NOT reachable in development, so the line below is lower on purpose.

Discovery
- D1. Library fitted on train only has >= 30 concepts, each with >= 2 operations and >= 3 distinct units.
- D2. >= 99% of the occurrences taken into the library pass the three own checks (V1 fresh inputs, V2 own aimed table, V3 own statements).
- D3. Control: planted WRONG merges (a member whose template is mutated so that it really differs) are all rejected by V1/V2 (100%).
Laws
- L1. 0 false laws accepted: every planted false law (confirmed false by the oracle) is rejected by the checker (100%) and by Lean (0 accepted); and no accepted law is refuted by the oracle.
- L2. >= 20 library concepts have >= 1 law (proven or tested; label shown).
- L3. >= 5 library concepts have >= 1 law PROVEN in Lean (the Lean subset is numbers, text, lists of numbers only: most library concepts use records/lengths/map and stay "tested").
Use (held-out graphs, library from train only)
- U1. Tile coverage (share of operation nodes inside a verified library concept) >= 15%.
- U2. Concept coverage (share of operation nodes at which a verified library concept starts) >= 7%.
- U3. Graph size (nodes) is >= 4% smaller after re-description (library cost not charged; reported with and without).
- U4. Meaning-matching covers more than syntax-only matching (tile coverage strictly higher).
- U5. 0 verified matches later found wrong (every used match passes V1+V2+V3).
- U6. Laws help the checker: on held-out matches whose written form differs from the stored form and has a Lean form, count those proven by a PROVEN library law (same-meaning form, proven on train) that a direct Lean proof of the same instance does not get within the same limit. Pass if >= 1; if no such case exists it is reported as FAIL, not as pass.
A failed line is reported as FAIL.
