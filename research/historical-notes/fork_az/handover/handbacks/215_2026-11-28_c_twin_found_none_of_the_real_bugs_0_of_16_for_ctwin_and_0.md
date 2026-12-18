time: 2026-11-28T15:28:59.977Z
source: agent-aff9ee878c1aa350b.jsonl
(helper output, saved verbatim; not owner text)

c-twin found none of the real bugs: 0 of 16 for ctwin and 0 of 16 for btwin. The gap is 0.000 ± 0.000.

One thing you need to do: the tool refused when I tried to write gc4/REPORT.md, because subagents may not write report files. Please save the "REPORT.md content" section at the bottom of this message as C:\Users\ilver\Desktop\AI\gc4\REPORT.md. All the data files it points to are already in gc4/.

**Short plain report for the owner:**
I tested the bug finder on the real bugs found earlier in the 20 libraries. It found none of the 16 (0 of 16), with or without the AI part. The reason: none of these real bugs can be fixed by changing one small piece of code. They need a new check, a regex change, or two lines swapped. On clean code the AI part raised only 3 false alarms out of 159 functions; without it, 61. I checked every alarm by hand: none is a real new bug.

**Main numbers** (budget 200 calls, gc2's frozen threshold 2.5):

| set | btwin (no learning) | ctwin (frozen Qwen) | ctwin − btwin (paired) |
|---|---|---|---|
| Buggy: real bugs found | 0 / 16 = 0.000 ± 0.000 (8 claims, all wrong) | 0 / 16 = 0.000 ± 0.000 (3 claims, all wrong) | +0.000 ± 0.000 |
| Clean: false alarms | 61 / 159 = 0.384 ± 0.039 | 3 / 159 = 0.019 ± 0.011 | −0.365 ± 0.039 |

- **Set sizes:** 18 buggy functions were fixed in PASS_LINES before any run. 6 leb128 functions (read, readBn, write, signed and unsigned) failed the sanity check and were dropped from both arms. Their recorded inputs are BufferPipe class objects, which the codec rebuilds as plain objects. Two of them were buggy, so the buggy set is 16 and the clean set is 159.
- **Upper bound, no budget and no model:** only 1 of the 16 has any twin that differs on an input where the code is really wrong. That is ngeohash encode(0.1, "false", 29), which returns a hash silently (in1's gh.badinput). Those twins have delta −12 to 1.7, all below the threshold. grade.py prints 2 of 16; the second one, jsesc with {numbers:false}, is a bad option value and not in1's bug, so my judge rule was too loose there.

**Every claim on the buggy set was wrong; the original is right on each input:**
- tinyduration parse("P0.5YT0.5M", junk config) throws "Multiple fractions specified", which is correct per ISO.
- jsonpointer get(doc, "") returns the whole document, which is correct.
- jsesc twice: the escaping output is correct.
- shell-quote parse("beep --boop=\"$PWD\"") with a function env gives ["beep","--boop="], which is correct.
- ngeohash neighbor("j", [2]) and neighbors(" ") are junk inputs.
- percentile getPsValue(0, list) returns list[0], which is correct.
- percentile with fn = "c" throws TypeError, which is reasonable.

**Every miss, and why no twin can fix it.** None of the 16 fixes is a one-edit change from the gc2 twin list:
- **Missing checks:**
  - jsonpointer get: needs a hasOwnProperty check.
  - ngeohash encode: needs input validation.
  - percentile: needs an empty-list check.
  - leb128: must throw at end of input; the decode wrapper has 0 twins.
- **Missing design cases:** compare-versions satisfies does not handle "1.x" or "*" ranges.
- **Regex mistakes:**
  - tinyduration: the pattern has no anchors, and it sits at module level outside the function.
  - querystringify: the key part needs `+` → `*`.
- **Statement order:** shell-quote sets isGlob before the escape check; its best twin has delta 2.5, exactly at the threshold, not above it.
- **Wrong output format:** jsesc writes "0x-3" instead of putting the sign before the prefix.
- **Bug lives in another function:**
  - fast-diff diff is a 3-line wrapper (0 twins).
  - ngeohash neighbor needs a polar null.
  - percentile needs `p === 0` → `Number(p) === 0`, and the twin list only has `=== → !==`.

**Claims on clean functions, all 64 checked by hand:**
- **ctwin's 3 are noise:**
  - suncalc deltaT: one coefficient changed.
  - suncalc moonCoords: one constant changed.
  - ngeohash bboxes: junk second argument.
- **btwin's 61 are noise:** in each, the original does what its docs say, for example is_surrogate_pair_start(0xD800) = true and the CIEDE2000 aHpF rule.
- **Real bad behaviour, all on junk input outside the documented use, not new bugs inside it:**
  - ngeohash encode_int(546, …) returns a hash (same cause as in1's gh.badinput).
  - ngeohash decode_bbox accepts a string that is not a geohash.
  - suncalc getSetJ(false, {}, …) loops forever (a = {} makes the loop bounds NaN; checked at 10 s).
  - ngeohash bboxes_int with a string latitude runs more than 10 s.
  - tinyduration serialize({minutes: 1e21}) gives "PT1e+21M", which is not valid ISO.

**What I changed from gc2 to make it run on real code:**
- **Twins:** same edit list and site rules; the target is found by its span in the real file.
- **Checker:** loads the whole library module with the target statement replaced. Hard limits: 200 ms per call, 2 s per module load, 1500 s per process. An output is [return value, arguments after the call].
- **Inputs:** gc2's hand input list "b", plus values from each function's own recording for argument types it cannot make. Both arms use this list, because gc2's learned input model "c" cannot make object or Buffer arguments. So the gap measures only the learned twin choice (gc2's "ctwin_b").
- **Examples:** real libraries ship no 3 intended examples per function, so the 3 shown examples are recorded outputs of the original code. Only 31 of 181 functions got README/test examples; the rest got fuzz inputs, often junk, and some examples show the bug itself (ngeohash encode).
- **Model:** same model and scoring windows.
- **Judge:** rules written from in1's facts; every in1 bug input gives FIND in its self-test.

**Pass lines:**

| line | result |
|---|---|
| L1 numbers with SE and paired gap | PASS |
| L2 "c-twin finds real bugs" | FAIL (0 of 16) |
| L3 every find, miss and claim looked at | PASS |
| L4 kind of bug | 0 of 16 fixes are one-edit slips |
| L5 rules | PASS |
| L6 sanity check | PASS, 6 functions dropped and listed |

For L5: OMP 2 threads, Idle priority, at most 2 GC4 processes, no GPU, no network, nothing edited outside gc4/, no GC4 processes left. The jepa1 Python jobs on the PC belong to another session; I did not touch them. The PC slept twice during the model run; no results were lost. The model run crashed once on a lone surrogate in an example header; I fixed it and resumed.

**Limits:** 16 functions is small, so "0 of 16" is exact for this method on this code, not a general rate. The judge only knows in1's facts, but I read all 11 buggy-set claims by eye and none breaks another intent.

Files are in C:\Users\ilver\Desktop\AI\gc4\:
- **Plan and code:** PASS_LINES.md, build4.mjs, find4.mjs, codec.mjs, twins4.mjs, ev4.mjs, loader4.mjs, t4g.py, lm4.py, judge4.mjs, selftest_judge.py, grade.py, hangcheck.mjs
- **Tasks:** tasks/real.jsonl
- **Results:** out/twins.jsonl, out/run.json, out/lm.json, out/claims.json, out/judged.json, out/summary.txt, out/look_buggy.txt, out/look_clean.txt
- **Logs:** logs/ (run.log, lm.log, lm2.log, judge_selftest_out.json)

---
## REPORT.md content (save as gc4/REPORT.md)

# GC4: c-twin on REAL bugs in the 20 frozen libraries (2026-11-28)

## Short answer
- **c-twin finds 0 of the 16 real-bug functions. The no-learning btwin also finds 0 of 16.** Paired gap 0.000 ± 0.000.
- **False alarms on clean code:** ctwin 3 of 159 (0.019 ± 0.011); btwin 61 of 159 (0.384 ± 0.039). Paired ctwin − btwin = −0.365 ± 0.039.
- I checked all 64 claims on clean functions by hand. **None is a real new bug inside the documented use.** A few point at real bad behaviour on junk input (listed below). The input that triggers them is junk, and the twin is not a fix.
- **Why it fails: the real bugs are not one-edit slips.** For 0 of the 16 functions is the real fix one of the gc2 twin edits. The fixes are new checks, regex changes or reordered statements. The model cannot prefer a twin that does not exist.
- Line L2 (PASS_LINES): **FAIL**. c-twin does not find real bugs.

## Table (budget 200 node calls per function, gc2 frozen tau = 2.5; ± = binomial SE)
| set | n | btwin (no learning) | ctwin (frozen Qwen) | ctwin − btwin (paired) | mean calls b / c |
|---|---|---|---|---|---|
| BUGGY: real bugs found | 16 | 0/16 = 0.000 ± 0.000 (8 claims, all wrong) | 0/16 = 0.000 ± 0.000 (3 claims, all wrong) | +0.000 ± 0.000 | |
| CLEAN: false alarms | 159 | 61/159 = 0.384 ± 0.039 | 3/159 = 0.019 ± 0.011 | −0.365 ± 0.039 | 75 / 8 |

- **Dropped by L6** (the shown code did not reproduce its 3 recorded examples): the 6 leb128 functions read, readBn, write (signed and unsigned). Their recorded inputs are BufferPipe class objects, and the codec rebuilds them as plain objects. Two of these (readBn ×2) were BUGGY, so BUGGY is 16, not 18.
- **Upper bound,** with no budget limit and no model: on 1 of the 16 BUGGY functions, some twin differs from the code on an input where the code is really wrong. That function is ngeohash encode(0.1, "false", 29): the lon "false" is not a number, and the code still returns a hash silently (in1 gh.badinput). The 4 twins there have model delta −12 to 1.7, so all are below tau, and btwin runs out of budget before it reaches them.
  - grade.py prints 2/16. The second one is jsesc(12, {numbers:false}). The original returns undefined there, because numbers:false is not a valid option value. That is not in1's bug, so my judge rule was too loose on that one.

## Every claim on BUGGY, looked at (all are wrong claims: the original is right on the input)
- **tinyduration parse** (btwin and ctwin): twin "drop !" (delta 3.4), input ("P0.5YT0.5M", junk config). The original throws "Multiple fractions specified". That is correct: ISO allows a fraction only on the smallest unit.
- **jsonpointer get** (both arms): twin "1 → 0" (delta 3.2), input (doc, ""). The original returns the whole document, which is correct (RFC 6901).
- **jsesc** (ctwin): twin "drop !" (delta 4.3), input = an array with a lone surrogate. The original output is correct escaping.
- **jsesc** (btwin): twin "&& → ||", array input with {numbers:false}. The output is correct.
- **shell-quote parse** (btwin): twin "+ → *", input ("beep --boop=\"$PWD\"", env = function returning undefined). The original gives ["beep","--boop="], which is correct.
- **ngeohash neighbor / neighbors** (btwin): junk inputs ("j", [2]) and (" "). These are outside the domain.
- **percentile getPsValue** (btwin): (0, list) returns list[0], which is correct.
- **percentile** (btwin): fn = "c" (not a function) throws TypeError, which is reasonable.

## Every miss on BUGGY: what the real bug is, and why no twin can fix it
| function | real bug (in1) | real fix | one-edit twin? | what happened |
|---|---|---|---|---|
| compare-versions satisfies | "1.x" and "*" ranges wrong or throw | new wildcard / padding logic | no | 55 twins pass the examples, max delta 1.6, none above tau; btwin finds 1 differing input, and it is not a bug input |
| fast-diff diff | stack overflow on lone surrogates | guard the surrogate helpers (other functions) | no | diff is a 3-line wrapper: 0 twins |
| jsesc | negative hex/binary/octal gives "0x-3" | put the sign before the prefix (new code) | no | 4 twins above tau; they change other branches |
| jsonpointer get | returns inherited constructor; raw TypeError on null | add a hasOwnProperty check / a null check | no | the only claim is the correct get(doc, "") |
| leb128 decode ×2 | truncated bytes give "0" | throw at end of input (in readBn) | no | decode is a 1-line wrapper: 0 twins; readBn dropped (L6) |
| ngeohash encode | lat/lon out of range or NaN give a hash | add input validation | no | the only bug-showing twins are below tau |
| ngeohash neighbors / neighbor | polar cell is its own neighbour | return null at the pole (new code) | no | 2 twins pass the examples, deltas −5 / −16 |
| percentile | empty list gives undefined; p = null gives undefined | add an empty check; `p === 0` → `Number(p) === 0` | no (twin list only has `=== → !==`) | no twin above tau |
| tinyduration parse | junk around a duration is accepted | anchor the regex (module-level pattern, outside the function) | no | wrong claim (above) |
| shell-quote parse / parseInternal | escaped `\*` reported as glob | move the isGlob line after the escape check | no | 206 twins pass the examples, max delta 2.5 (= tau, not above) |
| querystringify parse / stringify | "=v" parsed as {v:""} | regex `+` → `*`, or skip empty keys | no (regex edit) | max delta −5.5 |

What real bugs are instead (examples):
- **Missing checks:** jsonpointer get has no own-property guard; ngeohash encode never validates; percentile has no empty-list check; leb128 does not stop at end of input.
- **Missing cases in the design:** compare-versions does not handle partial and wildcard ranges.
- **Regex mistakes:** tinyduration has no anchors; querystringify needs 1+ key chars.
- **Statement order:** in shell-quote, isGlob is set before the escape check.
- **Wrong output format:** jsesc puts the sign after the number prefix.
- **Bug lives elsewhere:** in fast-diff, the recursion comes from the surrogate helpers; the public diff is a wrapper.

## Claims on CLEAN, checked by hand (all 64; full list in out/look_clean.txt)
- **ctwin's 3 are noise.** In each case the original is the published formula or correct code:
  - suncalc deltaT: twin changes a coefficient 1.494119 → 0.494119 (delta 4.9).
  - suncalc moonCoords: twin changes 538841 → 538840 (delta 3.1).
  - ngeohash bboxes: junk second hash.
- **btwin's 61 are noise as bug claims.** In each one, the original does what its code and docs say on the input, and the twin is just a different program. Most inputs are junk, for example objects passed where numbers are expected. Examples:
  - is_surrogate_pair_start(0xD800) = true.
  - toAlignment("C") = 99 ('c' = center).
  - aHpF with C1·C2 = 0 returns h1 + h2, which matches the CIEDE2000 reference (Sharma).
  - get_bit; ensure_valid_lon(255) = −105.
- **Real bad behaviour these claims point at,** all on junk input (outside the documented domain). None is a new bug inside the domain:
  - ngeohash encode_int(546, 0, NaN) returns a hash for latitude 546. Same root cause as in1's gh.badinput (no input check).
  - ngeohash decode_bbox("1neighbors_int…") returns a box for a string that is not a geohash.
  - suncalc getSetJ(false, {}, …) loops forever. I checked: it still runs at 10 s. a = {} makes the loop bounds NaN, so it never stops. It is an internal helper; getTimes always passes numbers.
  - ngeohash bboxes_int with a string latitude runs more than 10 s (huge step count).
  - tinyduration serialize({minutes: 1e21}) gives "PT1e+21M", which is not a valid ISO duration.

## What was changed from gc2 (needed for real code)
- **Twins:** same edit list and site rules as gc2 twins.mjs; the target is found by its span in the real file.
- **Checker (ev4.mjs):**
  - runs the whole library module with the target statement replaced;
  - 200 ms per call, 2 s per module load, process timeout 1500 s;
  - an output is [return value, arguments after the call], so twins that only change a mutated argument can be seen;
  - clock and Math.random are pinned like the cp1 recording.
- **Inputs:** gc2's hand list "b" for number, string, bool and list arguments. Other argument types (objects, Buffers, undefined) take values from the function's own locked recording. gc2's learned input model "c" cannot make these types, so both arms use list b. The gap therefore measures only the learned twin choice (gc2 "ctwin_b").
- **Examples:** real libraries ship no 3 intended examples per function, so the 3 shown examples are recorded outputs of the original code.
  - Preferred sources, in order: README/test harvest, then the library's own calls, then the fuzz tiers. Uninformative outputs (undefined, null, "") come last. in1's bug inputs are never used.
  - Only 31 of 181 functions got README/test examples; the rest got fuzz inputs, often junk (for example encode(119.4, "false", 29)).
  - This is weaker than gc2's documented examples. It also means some examples show the buggy behaviour itself; ngeohash encode is one.
- **Model (lm4.py):** same model and the same scoring windows as gc2. The window starts at the statement, so it includes the function's name. Lone surrogates in the header are written as escapes; one crash on this was fixed, then the run resumed.
- **Judge (judge4.mjs):** rules written from the in1 facts. Self-test: every in1 bug input gives FIND, and a normal input gives NOT (logs/judge_selftest_out.json).

## Pass lines
- **L1** numbers with SE and paired gap: **PASS** (table).
- **L2** "c-twin finds real bugs": **FAIL**. 0 of 16 finds.
- **L3** every find, miss and claim looked at: **PASS** (above; out/look_buggy.txt, out/look_clean.txt).
- **L4** kind of bug: 0 of 16 fixes are one-edit slips (table above).
- **L5** rules: **PASS**.
  - OMP 2 threads, Idle priority, at most 2 GC4 processes at a time, no GPU, no network, nothing edited outside gc4/, no leftover GC4 processes.
  - The jepa1 Python jobs seen on the PC belong to another session; I did not touch them.
  - The PC went to sleep twice during the model run. No result was lost.
- **L6** sanity: **PASS**. 6 functions were dropped and are listed above.

## Limits (plain)
- The sets are small: 16 real-bug functions. "0 of 16" is exact for this method on this code, not a general rate.
- The judge covers in1's facts. A claim on a BUGGY function that broke a different, unwritten intent would be missed by the judge. I read all 11 BUGGY claims by eye, and none does.
- The examples are recorded fuzz, not documentation (see above). Better examples would help the twin screen. They cannot create the missing fix twins.

**Files (gc4/):**
- PASS_LINES.md, build4.mjs, find4.mjs, codec.mjs, twins4.mjs, ev4.mjs, loader4.mjs, t4g.py, lm4.py, judge4.mjs, selftest_judge.py, grade.py, hangcheck.mjs
- tasks/real.jsonl
- out/: twins.jsonl, run.json, lm.json, claims.json, judged.json, summary.txt, look_buggy.txt, look_clean.txt
- logs/
