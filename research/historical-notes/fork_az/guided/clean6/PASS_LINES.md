# CLEAN6 pass lines (written 2026-12-10 15:28, BEFORE any CLEAN6 result)
Owner's line (fixed): stored knowledge at most 0.01% wrong, PESSIMISTIC bound. Each line says plainly PASS or FAIL.
Words as CLEAN5. "trusted part" = level W2 in clean5/trust_clean5.json (10,436 pieces). New file only: clean6/trust_clean6.json. prove2/, clean3/, clean4/, clean5/ files are never changed.

## Step 1: extractor bug at its source
- The bug: night4/closure.js builds a "members only" copy of an imported value: `{ forEach: (array)["forEach"] }`. For an array (or any member that is not an own property) this detaches the method and the copy is wrong.
- Fix: a "members only" import is used only when every member is an OWN property of a plain object (JSON object, or object literal export). Otherwise the whole value is kept. Same for `default` of a JSON file.
- Fixed copy: clean6/closure6.js (the original night4/closure.js gets the same patch only after the checks below pass; a backup is kept).
- E1 PASS if the fixed extractor re-extracts c0075/78 (toAlpha2) and the new piece matches the original package on all C6 inputs (0 differences).
- E2 PASS if all 133 look-alike pieces (loose member pattern) are re-extracted once with the fixed extractor and every piece whose text changes is checked against its original package: 0 wrong among trusted pieces. Pieces with unchanged text are reported as unchanged.

## Step 2: close the 2 known miss kinds ("NEW6")
- (a) rare characters: astral letters that HAVE upper/lower case (Deseret, Osage, Adlam, Old Hungarian, Warang Citi, Medefaidrin), astral marks and digits, lone halves, mixed into the piece's own literals (start/middle/end, every char replaced) and in a common class UNI6.
- (b) numbers: numeric strings built from the code's own numbers (incl. BigInt literals and digit runs inside string literals) plus a small fixed set: fractions, signs, exponents, long decimals, number+unit literal ("1.5ms"), two parts ("1h30m"), simple sums/ratios ("3/4", "2*3"), times and dates.
- C6 = C5 + NEW6 + UNI6. N2: 0 false alarms on exact copies (PASS line).
- N1 (information, tuned): C6 catches the 2 CLEAN5 held-out misses.
- The generator (gen6.py) and the fault runner (mutrun6.js) are FROZEN before the new held-out batch; their sha256 is written below before that run starts.

## Step 3: new held-out seeded faults
- New seed (20261210+66 units, 2066 mutants), trusted units never used by CLEAN3 or CLEAN5 seeded faults, never looked at for tuning. Same fault maker as CLEAN5 (mutgen.js, unchanged).
- Faster runner, same verdict: per fault, sets run in order OLD -> ADV, LIT -> HOLD and C6 parts; it stops early only where the verdict can no longer change.
- Time-out artifacts removed at the source: any difference where one side times out is re-timed (3 rounds, 10 s cap, swap order, the census slow rule); it counts only if both finish and differ, or the fault is slow by the rule. A fault whose whole set runs over budget with no per-input answer counts as NOT caught (pessimistic).
- Measure: faults the OLD check misses, CLEAN3 definition (ADV/LIT/HOLD find it). Target n ~300. Report point and one-sided 95% low end (beta, as CLEAN5). H1 PASS if n >= 300 and low end >= 0.95 (goal from the task); the bound below uses whatever the real number is.

## Step 4: census again with the new inputs
- NEW6 + UNI6 over all 10,436 trusted pieces vs ORIGINAL npm packages (CLEAN5 driver, fixed slow rule, node --permission). Any difference on a string = WRONG -> quarantine Q6.
- C1 PASS if >= 99% of the trusted part gets a full NEW6 result.

## Step 5: honest bound (same method as CLEAN5)
- k = all wrong pieces found (CLEAN5 census 1 + CLEAN6 new). c = held-out catch rate of C6 (point; pessimistic = one-sided 95% low end). F = largest number of bad pieces with P(find <= k) >= 0.05; missed = F - k; rate = missed / size of the post-census trusted part.
- B1 PASS if pessimistic <= 0.1%. B2 (owner's line) PASS only if PESSIMISTIC <= 0.01%.

Never round a fail into a pass. Lines are not changed after results; any later change is written below with its time.

## Frozen hashes (written before the held-out run)
- 15:38 gen6.py FROZEN (input generator for NEW6/UNI6; used by census and held-out): sha256 18cababc7bccde65e9820724e16a6b5fc586cc9a690991afe9a4542b1d206339. (clean5/gen5.py unchanged: 594bb2f3...f2f1d; mutgen.js = clean5 copy: 3981084d...b221.)
- 16:00 FROZEN before the new held-out batch: mutrun6.js 96506fbebb4bc12a5cc6d2462d69aff706bb3dcee2b78d7051ea4bf5b549409a; box.js a5aa4dc30f255a4c1ff4e8edb41e73434f0dfaea5c3be91bcff32ec7c4eb7ad4 (only change vs clean5: guard time-out rounded to a whole number, after a runner error on 22 units in the runner cross-check); mut6.py 4dcfcec6b51763295a406913684dbc6874cf15a0f68e14fea1f39fad57b9c1ce; gen6.py unchanged (18cababc...). Held-out command: mut6.py held 2400 6 W 2 (NU raised from ~1500 to 2400 for margin, decided before any held-out result). Runner cross-check on CLEAN5's held-out batch: per-set verdicts agree 100% with CLEAN5's runner where both ran a set.

## Later change (16:14, after interim held-out #1 results; written before any C7 result)
- Interim held-out #1 (C6, frozen): about 0.76 on ~29 CLEAN3-def faults (236 units). The misses need realistic structured data (nested JSON, ANSI codes with parameters, tokens, combining marks, 10-digit numbers, code-like text); only the referee pool finds them. Looked at the examples: real faults, not artifacts.
- Held-out #1 is stopped at about 16:45 (partial; reported as measured, it is the C6 held-out number).
- C7 = C6 + REAL7 (common, gen7.py, written fresh with own word lists and seed 77; it does NOT read the referee pools) + PREAL7 (the piece's own literals inside JSON/ANSI/URL/CSV/combining-mark contexts). Runner mutrun7.js = mutrun6.js + one more stage (REAL7, PREAL7) after NEW6/UNI6.
- C7 is shaped after seeing held-out #1, so held-out #1 is now TUNING for C7. Only a NEW held-out #2 counts for the bound: seed 20261210+77, units not in CLEAN3/CLEAN5/held-out #1 selections (all 2,400 excluded), mutgen seed 2077, NU 2000, PER 9 (more faults per unit to save time; decided now).
- Census again with REAL7+PREAL7 over the trusted part (aud_run7.py). The bound uses C7's held-out #2 number if the C7 census covers >= 99% of the trusted part; else C6's held-out #1.
- 16:24 amendment (before any C7 result): held-out #1 runs slower than planned (~20 units/min), so it stops at ~16:30, and held-out #2 uses NU 1600 (not 2000), PER 9.
- 16:36 C7 FROZEN before held-out #2 and census7: gen7.py 4c682356202d5dbc1db05ad07eddc8e662b02ffa86813510909d57af0b138db1; mutrun7.js fcd6844af471d277fd585bfd990164eb6a59269d16f19b5fc1d9b0e24a501e2c; mut7.py f8f8d871bd855b384f03ca444c71384a60976d5ceffd5afcaa0b0997eb533829; aud_run7.py 1fbfe4dd6d5f173b6a7f4bdddd3e9fbc4052a18312885f8e99e89edf5c7098b0; box.js a5aa4dc3... unchanged; gen6.py unchanged. Tuning info (held-out #1 miss units, tuned): C7 catches 15 of the 23 C6 misses (v1 13; v2 added power-of-two number edges, two items in one text, extended ISO years, the piece's numbers as character codes). 0 false alarms on 21 copies.
- 16:46 time rule for held-out #2 (set now, by the clock only): both workers are stopped at 19:05 whatever the count; the number is reported on the units finished by then. (Interim seen: 12/14.)

## Results (18:35) — lines unchanged, verdicts
| line | result | verdict |
|---|---|---|
| E1 toAlpha2 re-extracted with the fixed extractor = original | 0 differences on 6,095 inputs (old stored piece: 12) | PASS |
| E2 143 look-alikes re-extracted once | old extractor reproduces 143/143; fix changes 6 (all array cases); 6/6 match originals | PASS |
| N1 (info, tuned) CLEAN5's 2 held-out misses | both caught by C6 | (info) |
| N2 0 false alarms on exact copies | 0 of 708 (#1) + 0 of 1,526 (#2) + 0 of 190 + 21 | PASS |
| H1 held-out >= 300 old-missed faults, low end >= 0.95 | #2 (C7): 284 faults, 241 caught = 0.849, low 0.809 | FAIL |
| C1 >= 99% full result on the new inputs | NEW6: 10,436/10,436; C7: 10,432/10,436 (99.96%) | PASS |
| B1 pessimistic <= 0.1% | 0.019% | PASS |
| B2 owner: pessimistic <= 0.01% | 0.019% (2 missed of 10,431) | FAIL |
