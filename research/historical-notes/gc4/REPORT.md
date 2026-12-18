# GC4: c-twin on REAL bugs in the 20 frozen libraries (2026-11-28; saved by main from the helper's text)

## Short answer
- Real bugs found: ctwin 0/16, btwin 0/16 (gap 0.000). L2 FAIL.
- False alarms on clean code: ctwin 3/159 (0.019 ± 0.011) vs btwin 61/159 (0.384 ± 0.039). All 64 checked by hand: none a real new bug.
- Why: 0 of the 16 real fixes is a one-edit slip. Real bugs are missing checks (jsonpointer hasOwnProperty, ngeohash input validation, percentile empty list, leb128 end of input), missing design cases (compare-versions "1.x"/"*"), regex mistakes (tinyduration anchors, querystringify + -> *), statement order (shell-quote isGlob), wrong output format (jsesc "0x-3"), or bug in another function (fast-diff wrapper, ngeohash pole, percentile Number(p)).
- 6 leb128 functions dropped (BufferPipe objects not rebuilt); buggy set 16, clean 159.
- Upper bound without budget/model: 1/16 has any twin that reveals the bug (ngeohash encode), below threshold.
- Junk-input bad behaviour noticed (outside documented use): ngeohash encode_int/decode_bbox accept garbage, suncalc getSetJ(false, {}) loops forever, bboxes_int with string lat >10 s, tinyduration serialize(1e21) -> "PT1e+21M".
- Changes vs gc2: whole-module checker with statement replaced, inputs from own recordings for objects/Buffers, examples = recorded outputs (only 31/181 had README/test examples), judge from in1 facts (self-test passes).
Files: PASS_LINES.md, tasks/real.jsonl, out/summary.txt, out/look_buggy.txt, out/look_clean.txt.
