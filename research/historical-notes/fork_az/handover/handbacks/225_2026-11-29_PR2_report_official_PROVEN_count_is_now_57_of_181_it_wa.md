time: 2026-11-29T11:12:17.203Z
source: agent-a60bdd37359155377.jsonl
(helper output, saved verbatim; not owner text)

## PR2 report: official PROVEN count is now 57 of 181 (it was 46)

No false proofs. The Lean kernel is unchanged: work/Kernel.lean and worldmodel/Kernel.lean are still sha a109d06941d54fd4. Nothing is left running and no `one_*` processes are left.

### Counts (run11 → run12 → run13, same one command `bash e2e/migrate.sh all`)
| | run11 | run12 (PR1 fixes) | run13 (+ step 4) |
|---|---|---|---|
| PROVEN | 46 | 56 | **57** |
| typed (replay clean) | 72 | 82 | 82 |
| gate pass | 101 | 110 | 110 |
| refuted | 8 | 7 | 7 |
| crates build / tests | all / 0 fail | all / 0 fail | all / 0 fail |

Per library in run12: suncalc proven 12 → 21, color-diff 5 → 6, ngeohash typed 9 → 10. run13 adds compare-versions tryParse.

### Step 1: PR1's two fixes merged into e2e (done)
Every changed e2e file has a backup (`mind_before_pr2.py`, `config_before_pr2.json`, `SUMMARY_before_pr2.md`, `out_before_pr2/`, `cache/baseline_before_pr2.json`, `training/decisions_before_pr2.jsonl`).
- **Extra recordings:** copied to e2e/rec_extra with their hash locks. The lock checks the recording sha and the library source sha. The new e2e/js/judge_extra.mjs replays them and adds the results to the t4 judge results.
  - Negative test: I changed one byte in a recording. The lock said false and 0 cases were used.
- **Prover call:** the new e2e/pv_glue.py runs pv4/rust_p2.py with a big stack and passes types whole (as a JSON list).
  - pv4's files on disk are not changed. The glue rewrites 3 path/argument lines in memory and gives UNKNOWN if a line is not found.
  - The cache key is new, so old wrong-call results are not reused. An old PROVEN is kept only when the text is the same and no type has a ",".

### Step 2: prover built against the t4 helper library (done, but +0 proven)
- The t4 library is built as e2e/runtime/rt4 (sha ee2cc724447b59e1). It is the same file the crates use. Before this, the prover's test exe was built against t3's library, so it was not testing the shipped code.
- The 6 P1 functions and getSetJ now compile. None got proven; each stops at a deeper prover gap:
  - untilde: closure.
  - ngeohash decode and decode_bbox: the prover cannot parse the dict table.
  - querystringify decode and encode: type Nul<str>.
  - range-parser parse: returns a record with a Vec inside.
  - getSetJ: time limit, also with callee summaries at 300 s.
- I added exact models for f_not_lt/gt/le/ge. No proof used them yet.

### Step 3: run12 plus plant check (done)
e2e/SUMMARY_run12.md has the before/after table and the step-4 section. Logs are e2e/run12.log and e2e/run13.log. Plant files are pr2/out/plant_*.log and pr2/out/plant_run12.txt.

All 10 new PROVEN functions were plant-checked through the same glue: toDays, hoursLater, civilMidnight, moonHourAngle, getPosition, getMoonPosition, getMoonIllumination, moonCoords, xyzToLab, moonHeight.
- 49 plants: 45 REFUTED, 2 UNKNOWN, 2 PROVEN.
- Both PROVEN plants are the same program. I checked by reading the code:
  - moonHourAngle: `unwrap_or(NaN)` became `unwrap_or(1.0 + NaN)`, which is still NaN.
  - moonHeight: sin became cos inside `azimuth()`, and moonHeight never reads azimuth.

Two small changes that are not PROVEN losses:
- content-type isTypeValid went from BOUNDED to UNKNOWN (solver timeout on 1 of 38 goals).
- ngeohash bboxes_int is now typed clean, but the prover never tried it: the per-library time budget was used up.

### Step 4: one value with two types → Rust enum (first slice, +1)
I wrote the expected count in pr2/PASS_LINES.md before building: +1. Result: +1.
- t4 already prints Uni<num|str> as a Rust enum. The prover could not handle it.
- The new e2e/pv_uni.py lets the prover treat `Num(x)` as JS number x and `Str(s)` as JS string s. This works for return types only.
- It also treats js_parse_int as the same unknown function as JS parseInt. That is an assumption. I checked it against node on 111,226 strings (all strings up to 4 characters over 18 tricky symbols, plus long digit runs): 0 mismatches (pr2/pi/).
- The cache now retries an "unsupported" UNKNOWN made by an older glue version.
- run13: compare-versions tryParse is PROVEN (300 tests, 0 differ).
- Plant check on tryParse:
  - 3 automatic plants: 1 REFUTED, 2 UNKNOWN. One of the UNKNOWN changes the radix from 10 to 10.5, which is the same program.
  - 3 hand plants on the enum (swap the branches, empty string, number written as text): all 3 REFUTED.

New trusted-base items (glue, t4 library, f_not models, reused PROVEN cache, extra recording locks) are listed in pr2/TRUST_ADD.md. The Uni model and the parseInt assumption are described in e2e/pv_uni.py and pr2/PASS_LINES.md.

### Things you should know
- My first run12 start used WSL bash, which could not find the files, so nothing ran. Its only effect was deleting training/decisions.jsonl. That file has a backup and the real run rebuilt it. I renamed that log to run12_wsl_false_start.log and reran with Git bash.
- The PC seems to have slept overnight during the plant check. The civilMidnight plant time reads "37992 s" because of that; its results are fine.

### Next (proposal)
The other 18 functions in this bucket fail earlier, in the t4 type step ("type clash"). Making the printer emit enums there is the next piece of PLAN_95 step 2.

### Files
- e2e: mind.py, pv_glue.py, pv_t4helpers.py, pv_uni.py, js/judge_extra.mjs, rec_extra/, runtime/rt4/, SUMMARY_run12.md, SUMMARY_run13_table.md
- pr2: PASS_LINES.md, TRUST_ADD.md, tools/ (prove.py, plant.py, compare.py, patch_mind.py), out/, pi/
