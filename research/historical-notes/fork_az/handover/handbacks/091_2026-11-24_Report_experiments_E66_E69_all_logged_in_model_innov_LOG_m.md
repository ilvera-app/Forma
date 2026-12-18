time: 2026-11-24T07:32:25.512Z
source: agent-a98e106f56fd59c73.jsonl
(helper output, saved verbatim; not owner text)

Report: experiments E66-E69, all logged in model/innov/LOG.md. Scripts are in model/innov: e66.ts (also E67, E66b), e68.ts, e69.ts, s66.js (summary), outputs in t/e66*, t/e67*, t/e68*, t/e69*, t/bud*. I ran this for roughly 1.7 hours of the 2.5 planned, so not the full loop.

New LOG lines, in short:
- E66 (recursive zoom): on the E60 sample (198 parents, 30 unsolved by G3), zoom closes 12 of 30, all at depth 1. A wrong-wish control (child wish rotated 7 rows) also closes 6, so 6 are clean wins. 5 of the 30 are budget-only: every true child is in the lists and the 3000-check walk ran out. 13 of 30 are blocked because the child is a map/fold/let/filter/call-over-constants. The item machinery has no item for binder concepts (their scope differs), so zoom cannot start there. The wish is oracle (the child table is known); inversion was not used.
- E66b: those 5 budget-only parents with 60000 checks instead of 3000: 3 of 5 solve. The 2 list parents with 3 slots still fail.
- E67 (fresh files 1, 3, 4, every 6th parent, stopped early at 404 parents): G3 alone solves 307 (76.0%), lower than the 84.5% on the E60 sample. Of the 97 unsolved, zoom closes 34 and the control closes 20, so 15 are clean (+3.7 points). 13 are budget-only. About 40 are 'noitem' (map/fold/filter/let/rec/list children with no item).
- E68 (real graphs): only 45 real parents have child parts (13 graphs, all train; 0 of the 215 held-out). The unchanged toy-trained walk solves 30 of 45 (67%). Zoom adds 3 (control 0). The sample is tiny and boolean-heavy (and/or/eq/lt, sizes 5-34), so it neither confirms nor contradicts the toy picture. Three more items crashed on NaN/undefined in the table and are not counted.
- E69 (wild idea, case-split zoom): for 24 truly missing children (excluding 8 pass-through slots), a child = if(b, c1, c2) built from pool columns of size <= 6 fits 4 (17%). The control fits 0 of 24. Single-column agreement is below 50% of rows for 13 of the 24. The child column is oracle, so this was not run end to end.

Top 3:
1. The binder gap is the main blocker. Zoom cannot represent map/fold/let/filter children as their own items (about 40 of 97 in E67, 13 of 30 in E66). Fixing scoped items for binder concepts is the precondition for any further zoom gain.
2. Recursive zoom works where the child is an ordinary concept: +15 clean parents on 404 (+3.7 points) with a wrong-wish control, at about 1200-3000 checks. The control is not clean, because it solves 20 of 97 on repeated rows, so I report the difference.
3. Budget and order: 13 of 97 misses (E67) and 5 of 30 (E66) have every true child in the lists. 3 of the 5 in E66 solve with more checks, so a better combo order is cheap gain. The 76% toy share on fresh files is also lower than the 84.5% quoted from the E60 sample.

Caveats: G3 run times vary a lot, and the E67 sample was stopped early. The real-graph run (E68) is too small to count as evidence either way.
