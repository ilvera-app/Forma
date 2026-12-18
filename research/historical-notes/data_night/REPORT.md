# D1: night data set from many sources, layered (2026-11-25 night)
(Written by a helper agent; saved by the main session. Main session counted out/train.jsonl 78,986 + held.jsonl 7,250 and read spotcheck_run3.json: 2,000 re-run, 0 wrong; r9 and rules have no re-run checker.)

## Summary
1. 166 more public repos cloned and READ (138 gave concepts): real concepts 4,818 -> 10,540.
2. Every concept at 8 blur levels (exact table -> kind and shape only); each level only drops detail.
3. ~5,300 DERIVED facts mined (not literally stated) and checked on 12 fresh input sets: consequences, length relations, same-as another concept, idempotent, round trips, ranges, involution, sign, monotone, symmetry, must-fail. Labelled tested.
4. Plus 343 Lean-proven laws, 446 useful rules, 53 primitives, 124 real classes.
5. 86,236 items (78,986 train, 7,250 held-out by whole repo: 29 of 202 repos).
6. Spot check 2,000 items: 0 wrong on the final build (earlier builds had 1 and 2 wrong, which were fixed: not blind).
7. Limits: only 14% of concepts could be re-run (plain functions); rescue pairs 0 (all were from held-out projects); items have no program `expr` (real code), so training needs a reader for tables-only items.
Files: data_night/ (README.md, out/train.jsonl, out/held.jsonl, py/, reader/).
