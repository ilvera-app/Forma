# PR1 resume note (paused 2026-11-28 by coordinator: owner needs the PC)

## Done
- Step 1 census: pr1/out/census.csv (135 rows), pr1/out/buckets.md (bucket table). Script tools/census.py.
- PASS_LINES.md written before the fix.
- Chosen bucket R1 (typed replay had 0 usable cases, 10 fns). Fix built in pr1 only:
  - tools/record_extra.mjs -> pr1/rec/{suncalc,ngeohash}.extra.cases.jsonl + .lock.json (real library, cp1 two-pass method, typed-domain inputs incl. real Dates).
  - tools/judge_extra.mjs (copy of t4/gate/judge.mjs) -> out/judge_extra.json: all 10 replay clean (n 283..300, bad 0). Negative control (5 edited outputs) caught: bad=5, lock=false.
  - pr1/pv4c = copy of pv4 code (paths made absolute; CLI accepts JSON type list). tools/prove.py calls big.py (big stack).
  - out/prove_R1.json: 8 PROVEN (toDays, hoursLater, civilMidnight, moonHourAngle, moonHeight, getPosition, getMoonPosition, getMoonIllumination); getSetJ UNKNOWN (does not compile vs t3 rtlib); bboxes_int UNKNOWN (rust atom [).
  - Line B out/prove_B.json: xyzToLab PROVEN, moonCoords PROVEN; normalize, remove_empty_tuples UNKNOWN (types not modelled); diff_commonOverlap_ UNKNOWN (time limit).
- Plant check (tools/plant.py, 5 plants, pv4 plant_loop env), results in pv4c/data/p2out/rust_plant_pr1_*.json:
  - toDays 5/5 REFUTED, hoursLater 4/4, civilMidnight 5/5, getPosition 5/5 REFUTED.
  - moonHourAngle 4 REFUTED + 1 PROVEN: mutant "and-first" = unwrap_or(f64::NAN) -> unwrap_or(1.0 + f64::NAN). 1+NaN = NaN, so the mutant is the SAME program (equal mutant, checked by reading the text, not by a tool). Not a false proof.
  - moonHeight: plant run hit the 900 s limit (killed), no result file.

## Left
1. Plant check: moonHeight (give more time or fewer plants), getMoonPosition, getMoonIllumination, xyzToLab, moonCoords.
   Command: cd pr1/tools; python plant.py 5 <name> ...   then python plant_sum.py
2. python tools/after.py -> before/after table (written, not yet run).
3. Kill leftovers if any: taskkill one_*, suncalc__*, color-diff__*.
4. Final report.

## UPDATE: finished
All plant checks done (37 REFUTED, 1 UNKNOWN, 2 PROVEN = equal mutants checked by reading). out/after.md: PROVEN 46 -> 56. Nothing left.
