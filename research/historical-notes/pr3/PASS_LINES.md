# PR3 pass lines (each written BEFORE building that bucket)

Baseline: e2e run13 = 181 functions, 57 PROVEN. Census of the 124 others: pr3/census_run13.md (typing 99, prover 25).
Rule for every bucket: pass = the new PROVEN functions come out PROVEN in the official e2e run, every one plant-checked
(pv4 plant method + 3 hand plants for new constructs), 0 false proofs, no run13 PROVEN function lost.

## Bucket B1: prover time limits (13 functions already typed + replay clean, prover said timeout / time limit)
content-type parameterValue, unescapeQuotedPairs, isTypeValid; fast-diff diff_commonPrefix, diff_commonSuffix, diff_commonOverlap_;
ngeohash encode_int, decode_int, decode_bbox_int, neighbor_int; range-parser parsePos; suncalc getSetJ, refineMoonCross.
Fix (proposal): longer limits only (no proof rule changed): process limit 240 s -> longer, solver per-goal limit, engine time limit;
then, if still stuck, find where the time goes per function.
Expected: +3 to +6 (guess; pv4 once had isTokenValid/unescapeQuotedPairs PROVEN with more time).
B1 update (written before its result): plain longer limits were tried on diff_commonPrefix: 4.5 GB RAM after 27 min, killed (over the limit).
New fix: e2e/pv_abs.py "string-observer abstraction" = before a solver check, replace every non-string term that reads a string
(Length(s), s1 == s2, s[i]) by a fresh symbol; unsat after that => unsat before (generalisation). Not unsat => the old check runs unchanged.
Expected unchanged: +2 to +5 of the 13.

## Bucket B2: small missing printer rules (written BEFORE proving)
strip-json-comments isEscaped (Boolean(x)), stripWithWhitespace (replaceAll with a /g regex). Both now typed and replay clean
(t4 judge: 474 and 35 locked cases, 0 differ). Prover needs: string loop invariant (isEscaped), regex replace model (B2a).
Expected: +1 to +2.

## Buckets B3 + B4 (prover gaps found by pr2: Nul<str>, closure) - NOTE: written after a direct prover try, BEFORE the official e2e run
B3: querystringify decode, encode (try/catch closure shape, Nul<str> result, URI functions). Direct pv_glue: both PROVEN.
B4: jsonpointer untilde (replace with a proven callback, regex constants). Direct pv_glue: PROVEN.
Expected in the official run: +3. Pass = PROVEN there + plants (pv4 method + 3-4 hand plants each) all caught or same program.

## Buckets B5-B7 (written BEFORE their official e2e runs; B5/B6 direct prover try already PROVEN)
B5 cross-file literal import (compare-versions validate: imports the semver regex). Direct: PROVEN.
B6 printed helpers parseFloat / replace(str,str) (tinyduration parseNum). Direct: PROVEN.
B7 call-site specialisation in the type step (a Date function called with a number gets a number copy):
   suncalc solarDayTransit (typed; extra typed-domain recordings added: 300 cases), moonTransit (typed, judge 50 clean).
Expected official: +2 (validate, parseNum) +0..2 (solarDayTransit, moonTransit). Same plant rule.

## Bucket B8 (num.toString(radix), toUpperCase/toLowerCase models) - written BEFORE the official run; direct try PROVEN
jsesc hexadecimal. Expected official: +1.

## Result of the full run all1 (pr3/out/run_all1.log, e2e/SUMMARY.md): PROVEN 65 (+8). No run13 PROVEN lost. 0 false proofs in plants.
