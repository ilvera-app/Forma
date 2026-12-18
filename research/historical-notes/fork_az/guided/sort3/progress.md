# SORT3 progress
- 23:13 PASS_LINES.md written before any run.
- 23:20 cycle 1 (gap 1): lift number -> parameter + split with parameter map derived by checks. Median v8 3/3 sub-quadratic (quickselect), search v6p 2/3 binary search. v7 0/3 both.
- 23:24 cycle 2: C check: median exp 1.01, search exp 0.09, 0 wrong. Language additions (params, while, zeros table): Python == C.
- 23:28 cycle 3 (gap 2): random edits with the new parts: nothing appears. Hand-added group-by-value table move: counting sort / table dedup (linear only for values <= 16n). [POST-HOC] part order derived too.
- 23:30 cycle 4 (gaps 3/4): 4 rounds expert iteration: one jump (tries to best 106 -> 9), then flat. Combos mixed.
- 23:35 cycle 5: [POST-HOC] wide-value shape; cost-aware ranking (drop). Concept ladder: growing library reaches round-3 tasks 3/3 vs frozen 1/3 vs loop alone 0-1/3; tries per task not falling.
- 23:41 DONE. Report in hand-back (and REPORT.md if allowed).
