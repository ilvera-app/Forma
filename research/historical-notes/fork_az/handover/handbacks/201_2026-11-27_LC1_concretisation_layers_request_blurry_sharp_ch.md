time: 2026-11-27T22:35:17.853Z
source: agent-a8d9a3586f4d420ae.jsonl
(helper output, saved verbatim; not owner text)

# LC1: concretisation layers (request -> blurry -> sharp, checked)

## Summary
1. Built 408 requests over the 20 frozen libraries: 354 clear (225 hand-written, 129 from frames with noise) and 54 ambiguous. Gold = kind, functions, intent facts, and checked L3 statements.
2. Four blur levels, each predicted from the previous one by a small model. Models use tp1 encoder vectors, name features and the project graph; L3 is compiled and checked against the recordings.
3. Tested on held-out libraries (4 folds, 5 libs held out each time). Two runs. v1 is the pre-registered setup. v2 has fixes made after I saw v1, so v2 is less clean.
4. Functions (L1) and facts (L2) work well. Given the gold kind and scope, L1 picks the exact function set 0.94 (v1) / 0.95 (v2). Given gold functions, L2 gets the exact fact set 0.92. Both beat word overlap and name matching.
5. End to end (each level fed the model's own previous level): L1 exact 0.85 / 0.88, L3 F1 0.79 / 0.84. Both runs beat every baseline at these.
6. L3 claimed 0 false "keep" statements: nothing the project violates was promised as kept. A separate check of the gate found 2 leaks in v1 and 0 in v2. The v2 fix was picked after seeing the v1 leaks.
7. FAILS: (a) "keep" claims on things the user asked to change: 7.6% (v1) and 5.1% (v2) of requests, line is 3%. (b) The question's options contain 2 or more gold readings in only 12% (v1) / 23% (v2) of asked cases, line is 70%. (c) v1 false-question rate 0.110 (line 0.10) and v1 precision 0.56 (line 0.60) both miss. (d) For L0 kind, plain word-count logistic (0.927) beats my encoder model (0.864 v1, 0.904 v2). The encoder adds ~1 point at L1 and 0 at L2.
8. Requests were written by one AI author, not real users. Treat all numbers as a first test.

## Per-level table
Pooled over 4 folds of held-out libraries. TF = teacher-forced (level gets the GOLD previous level). Casc = cascade (level gets the model's own previous level). Pass lines were written first in lc1/PASS_LINES.md.

| item | v1 | v2 | best baseline | pass line | verdict |
|---|---|---|---|---|---|
| L0 kind (5 classes) | 0.864 | 0.904 | template 0.850; bag-of-words 0.927 | >=0.85 and > template | pass (v1 only +1.4 pts over template; bag-of-words is better than both) |
| L0 scope (one/some/all) | 0.896 | 0.901 | 0.754 | >=0.85 | pass |
| L1 functions exact, TF | 0.938 | 0.955 | name match 0.763; word overlap 0.616 | >=0.75, > both | pass |
| L1 functions exact, Casc | 0.853 | 0.876 | 0.743 | >=0.65 | pass |
| L2 fact set exact / F1, TF | 0.915 / 0.946 | same | template 0.686 / 0.814; word overlap 0.845 / 0.927 | >=0.75 / >=0.85 | pass |
| L2 F1, Casc | 0.856 | 0.880 | word overlap 0.819 | none | - |
| L3 statement F1, TF | 0.974 | 0.974 | template 0.872; word overlap 0.960 | >=0.90 | pass |
| L3 statement F1, Casc | 0.788 | 0.838 | name match 0.733 | >=0.70 | pass |
| L3 exact statement set, Casc | 0.686 | 0.726 | template 0.50 | none | - |
| L3 "keep" claims the project violates | 0 of 955 | 0 of 957 | template 1 (v1), 0 (v2) | 0 | pass |
| Gate negative control (all 116-146 no-crash claims, audit half) | 2 leaks of 146 | 0 of 116 | - | 0 | v1 FAIL; v2 pass, but picked after seeing the leaks |
| "keep" on something the user wants changed, Casc | 27 = 7.6% | 18 = 5.1% | template 14 = 4.0%; word overlap 6 = 1.7% | <=3% and < template | FAIL both |
| Question recall (54 ambiguous) | 0.926 | 0.796 | always-ask 1.0 (but asks on every clear one) | >=0.70 | pass |
| Question false-question rate (354 clear) | 0.110 | 0.073 | - | <=0.10 | v1 FAIL (just); v2 pass |
| Question precision | 0.562 | 0.623 | always-ask 0.13 | >=0.60 | v1 FAIL; v2 pass |
| Options hold >=2 gold readings, asked cases | 0.12 | 0.23 | - | >=0.70 | FAIL both |

Other numbers:
- Options hold >=1 gold reading (all 54): 0.57 (v1), 0.57 (v2). The model's silent top guess is one of the gold readings in 0.33 (v1) / 0.46 (v2). So asking is needed, but my options are often not the right ones.
- Per fold L1 cascade exact (v2): 0.80, 0.93, 0.88, 0.90. False-question rate by fold (v2): 0.06, 0.00, 0.05, 0.19.
- Weak libraries, L1 kind+functions right end to end (v2): leb128 0.39 (same function names in two files), shell-quote 0.61, querystringify 0.61, suncalc 0.67, ngeohash 0.74. Hand-written vs generated: 0.79 vs 0.79.
- Ablation, L1 exact TF (v2): full 0.955; no encoder vectors 0.944; no project graph 0.958; neither 0.887. L2 exact is 0.915 in every variant, so the encoder adds nothing there.
- Negative control sensitivity, no-crash claim needs at least N recorded cases: N=10 gives 2 leaks of 146; N=30 gives 1 of 130; N=60 gives 0 of 116 (46 left unchecked); N=100 gives 0 of 97. Zero crashes in 60 cases only bounds the crash rate to about 5%.
- Other gate checks: 1,382 to 1,410 examples inside L3 statements were found in the recordings (0 missing). All 181 same-output claims match an intact recording. 116 of 139 facts are confirmed; the rest are listed as "project breaks it" or "checker refuted".

## 5 examples (v2, request -> L0..L3)
1. **"port it but fix the get bug with prototype keys"** (jsonpointer). Correct.
   - L0: fix a bug, one function.
   - L1: fix `get`.
   - L2: bug jp.proto (get must not return inherited keys).
   - L3: KEEP `get` gives the same output as today on 854 recorded inputs, except the bug input. CHANGE you asked for: today `get({}, "/constructor")` returns a function; this must be fixed.
2. **"speed up getPosition"** (suncalc). Correct.
   - L0: faster, one function.
   - L1: perf `getPosition`.
   - L2: its rules (azimuth at noon, bad input, ...).
   - L3: KEEP same output on 903 recorded inputs. GOAL (faster, cannot be checked from recordings). KEEP rule sc.azimuth_noon, 1500 trials, 0 failures. KEEP rule sc.badinput, 3 trials, 0 failures.
3. **"decode returns a wrong number on truncated bytes, fix it"** (leb128). Half right.
   - L0: fix a bug, one function.
   - L1: it picked only `unsigned decode`; gold is unsigned and signed decode.
   - L2: bug leb.truncated.
   - L3: CHANGE you asked for: input `80` gives "0" today and should throw. KEEP same output on 458 recorded inputs except the bug input.
4. **"port it but make empty lists an error instead of undefined"** (percentile). Wrong kind.
   - L0: it read this as safe (no crash); gold is fix.
   - L1: `percentile` is right.
   - L2: no named rule.
   - L3: no-crash claim NOT CHECKED (too few cases). KEEP same output except crashes.
5. **"make decode safe"** (ngeohash, ambiguous). Asked, with p=0.98.
   - Question: "I am not sure what you mean. Which one? (A) make `decode` never crash. (B) make `decode_bbox`, `decode_bbox_int`, `decode`, `decode_int` never crash. (C) make `decode` faster, same results."
   - Gold readings: decode, decode_bbox, or decode_int. A and B are good. C is a wrong option.
   - Missed ask: "keep behaviour exactly but no panics in get" (p=0.07, not asked). The two gold readings are "turn the crash into a normal error" and "make get(null) return undefined".

## Limits
- All 408 requests were written by one AI author. 225 hand-written, 129 from frames with noise, 54 ambiguous by design. Gold is what that author meant. Real users may be harder.
- v2 changes were made after I saw v1, and the question options were adjusted after reading the v1 questions. The v2 ask-threshold came from out-of-fold scores on the training libs only. The no-crash support floor (60) was chosen after seeing the leaks.
- A gold bug was found and fixed before v1 final: 5 leb128 requests mapped "unsigned encode/decode" to the signed functions. The recorded numbers use the corrected gold.
- "Checked" means: recorded cases (cp1/rec, with the lock hash verified), the in1 intent checker verdicts from earlier real runs, and the audit half of the recordings. I did not re-run Node on fresh inputs. The no-crash domain is the most common argument-kind shape among non-crashing recorded calls, which stands in for the intended domain. PERF and CHANGE statements are GOAL / needs-spec and are never called verified.
- Only L0..L3 as data. Nothing was proven formally; verified levels stay at "tested".
- L0 kind: plain bag-of-words beats the encoder. The encoder adds almost nothing at L1 and nothing at L2. The kind ambiguity ("improve X" = fix, safe, or change) is not modelled, so the model only offers faster / safe / keep as other readings.
- The CPU stayed above 85% from other jobs the whole time. My one process ran at Idle priority and waited at most 45 s per check, then went on. Never more than one process of mine at a time. No GPU, money or Ilvera OS touched.

## Files
Folder C:\Users\ilver\Desktop\AI\lc1\ (only new folder used):
- `PASS_LINES.md`, written before the runs, with an amendment note for v2.
- Data: `reqs_hand.py`, `reqs_amb.py`, `build_reqs.py`, `data/requests.json` (408 requests with gold L0..L3, checked statements), `data/emb.npz`.
- Code: `proj.py`, `levels.py` (levels, L3 compiler and checker), `feats.py`, `models.py`, `embed.py`, `run_cv.py`, `show.py`, `ablate.py`.
- Results: `out/results_v1.json`, `out/results_v2.json`, `out/preds_v1.json`, `out/preds_v2.json`, `out/amb_examples_v1.json`, `out/amb_examples_v2.json` (questions, gold readings), `out/examples_v2.json` (plain-words L0..L3 for 5 requests), `out/ablation.json`.
- Logs: `cv1.log`, `cv2.log`, `abl.log`, `show.log`.
- `explore1.py` is a scratch probe and not part of the pipeline.

## Re-run
Needs `tp1/` and `cp1/rec/`. From the lc1 folder, run each at Idle priority with `OMP_NUM_THREADS=2` and `HF_HUB_OFFLINE=1`:
1. `python build_reqs.py` rebuilds the requests with gold.
2. `python embed.py` encodes texts (about 3-8 min under load).
3. v1: `LC1_MING=10 python run_cv.py` (about 3 min). It writes out/results.json; copy it to results_v1.json.
4. v2: `LC1_V2=1 LC1_MING=60 python run_cv.py` writes out/results_v2.json.
5. `LC1_V2=1 LC1_MING=60 python show.py "port it but fix the get bug with prototype keys" "speed up getPosition"` prints plain-words L0..L3.
6. `python ablate.py` runs the ablation.
(In PowerShell use `$env:LC1_V2='1'; $env:LC1_MING='60'`.)
