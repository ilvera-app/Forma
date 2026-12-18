# CLEAN4 progress (checkpoints)
## 10:35 checkpoint 1
- Read CLEAN3 REPORT/PASS_LINES/progress/code and LIFT1 REPORT. PASS_LINES.md written first (10:30).
- Running (2 jobs, BelowNormal, each = python driver + 1 node worker under node --permission):
  - job A: aud_run4.py, step 2 audit of 2,900 never-audited trusted-2 pieces (1,344 packages, shuffled order) vs ORIGINAL; tarballs deleted per chunk.
  - job B: twin_run.py, step 1: all 1,210 classes with 2+ delivered members (5,297 pieces) x full adversarial set (1,891) + per-class literal strings.
- Written, waiting for a free slot: env.js/env_run.py (step 3: repeat/reverse/interleave/other-process/builtin snapshot; TZ=Pacific/Kiritimati run; tr-TR locale run), aud_sil.py + tst.js + shim.js (step 4: 400 silent pieces vs original on typed values + package test files).
- Found: TZ env var works for node from python; LANG/LC_ALL do NOT change the ICU locale on Windows, so the locale run forces the default locale inside the sandbox (like PROVE2 localechk, extended to Intl constructors).
## 10:57 checkpoint 2
- twin run sped up (after 3 time-outs on long inputs the rest are marked not-judged); ~88% done. Partial: many NEW split classes (html unescape, stripTags, titleCase, isEmail, singularize, md5/environment hash ...).
- Audit of trusted pieces: 1,082 of 2,900 done. FIRST WRONG piece inside the trusted part: c0010/106.js string-kit unicode.width: flag emoji (two regional indicators) original says 2, stored says 4. Counted (k=1). With k=1 the honest 0.1% bound needs ~4,150 new clean audits, more than the 2,900 planned: A2a will very likely FAIL.
## 11:05 checkpoint 3
- STEP 1 DONE: 1,210 classes with 2+ delivered members; 1,205 full result (99.6%). Split: 64 classes (35 NEW), 951 members, 107 odd-one-out pieces (0.78% of delivered; 83 inside trusted-2). 17 more classes differ only by time-outs (not counted). out/an_twin.txt, out/twin_split_clean4.json.
- Step 3 env run restarted after a bug in MY check (NaN !== NaN flagged every piece as changing builtins; now Object.is). Running hist -> tz -> loc.
## 11:29 checkpoint 4
- Audit: 2,083 of 2,900. Wrong so far inside trusted part: 2 (c0010/106 string-kit unicode.width differs on flag emoji; c0157/145 keys-converter slow on 1 adversarial input, original not - may be a timing flake, still counted). Partial honest bound 0.21% (pess. 0.26%): 0.1% NOT reachable with 2,900 new audits once k>=1.
- Env hist run: 4,200 of 13,653; 0 pieces fail so far (repeat/reverse/interleave/other-process/builtins). Positive control c0002/249 NOT caught by these (its regex state only leaks when a call stops part-way) -> added "poison" run (pass-lines note 11:15); poison logic checked on a copy of the control's loop: it does show the leak.
- Step 4 prep: LIFT1 IR exact on 870 of 1,932 silent pieces, but only 258 of these give 3+ different answers (others are as silent as the original). Silent audit (400 pieces, typed values + package tests) waits for the audit slot.
## 12:04 checkpoint 5
- STEP 2 audit DONE: 2,900 trusted pieces vs original; 2,891 with a result; 8 WRONG: 1 differs (string-kit unicode.width on flag emoji), 7 "stored piece over 2 s on one long input where the original was not". Honest bound with CLEAN3 method: 0.38% (pess. 0.48%); naive 0.24%. A2a/A2b FAIL. A re-check of the 7 slow ones (timing both sides, 3 rounds, 10 s cap) is prepared (slow_run.py); it will be reported apart and does not change the count.
- Env hist done (13,653); tz run going, then loc, then poison. Silent audit (400 pieces) running.
## 12:34 final
- Step 1 T1 PASS (64 split classes, 35 new, 107 odd-one-out = 0.78%). Step 2: 2,900 audits, 8 wrong (1 real diff, 7 timing flukes per re-check) -> honest bound 0.38% (pess. 0.48%) FAIL. Step 3: 110 pieces quarantined (94 locale, 11 builtins, 3 aborted-call incl. control, 2 interleave); TZ 0; E2 missed by planned checks, caught by added check. Step 4: outside witness 16% (O1 FAIL), with IR 56%, 0 counter-evidence. Step 5: 3 methods agree on 39.8% of delivered; 0.01% needs a full census with residual catch >=0.78.
- trust_clean4.json written. REPORT.md write refused: full report in hand-back. Nothing running.
