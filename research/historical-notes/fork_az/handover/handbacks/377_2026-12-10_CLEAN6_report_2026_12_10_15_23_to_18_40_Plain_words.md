time: 2026-12-10T17:37:10.401Z
source: agent-ac04de45617882a80.jsonl
(helper output, saved verbatim; not owner text)

# CLEAN6 report (2026-12-10, 15:23 to 18:40). Plain words.

The Write tool refused REPORT.md, so this message is the full report. Please save it as fork_az/guided/clean6/REPORT.md.

I wrote the pass lines first (clean6/PASS_LINES.md, 15:28). Two later plan changes are written there with their times, before their results. Checkpoints are in clean6/progress.md and milestone lines are in MASTER.md. Nothing is running now.

## Short answer
- **The owner's line (pessimistic error ≤ 0.01%) still fails.** The bound is **0.019%** (at most 2 missed bad pieces out of 10,431), on both the normal and the pessimistic value.
- **The real catch rate is lower than CLEAN5 thought.** On a big fresh batch of 284 faults the old check misses, the new inputs catch **0.849** (low end 0.809). CLEAN5's 0.947 came from only 38 faults and did not hold up.
- **Extractor bug fixed at its source**, in night4/closure.js (backup kept as night4/closure_before_clean6.js).
  - toAlpha2, extracted again, now equals the original on 6,095 inputs.
  - 143 look-alike pieces were extracted again. The fix changes 6 of them (all array cases), and all 6 now equal their originals.
- **Both known miss kinds are now caught**: rare letters that have upper/lower case, and plain arithmetic. This was tuned, so it is information only.
- **Census run again with about 3,000 new inputs per piece: 0 new wrong pieces.** The trusted part is now **10,431 pieces**.

## Pass lines
| line | result | verdict |
|---|---|---|
| E1: toAlpha2 extracted again = original | 0 differences on 6,095 inputs (the old stored piece differs on 12) | PASS |
| E2: 143 look-alikes extracted again, once | old extractor gives the same text for 143 of 143; the fix changes 6; all 6 match their originals | PASS |
| N1: CLEAN5's 2 misses (tuned, info only) | both caught | info |
| N2: 0 false alarms on exact copies | 0 of 2,445 copies | PASS |
| H1: ≥ 300 held-out faults with low end ≥ 0.95 | 284 faults; 0.849, low end 0.809 | FAIL |
| C1: ≥ 99% full result with the new inputs | 10,432 of 10,436 (99.96%) | PASS |
| B1: pessimistic ≤ 0.1% | 0.019% | PASS |
| B2: owner's line, pessimistic ≤ 0.01% | 0.019% | **FAIL** |

## Step 1: extractor bug
- **Cause:** for an imported value, night4/closure.js sometimes copied only the members the code uses.
  - For a JSON array this made `{ forEach: array.forEach }`.
  - That method then runs on an empty object, so the language table stayed empty.
- **Fix:**
  - The members-only copy is now used only when every member is an own field of a plain JSON object.
  - In every other case the whole value is kept.
  - `default` of a JSON file now gives the whole file.
- **Checks:**
  - The unchanged extractor reproduces all 143 stored look-alikes exactly. This shows the re-run is faithful.
  - The fixed extractor changes exactly 6 pieces: toAlpha2, mngen `list`, and 4 validog pieces.
  - All 6 new pieces equal their originals on every input.
  - The 3 trusted validog pieces were already right. Their loose copy was never used.
- **Where the fixed pieces are:**
  - The fixed pieces are in clean6/reunits/.
  - They are listed under "reextracted" in trust_clean6.json and do not change any level.

## Step 2: new inputs
| set | what it is | per piece |
|---|---|---|
| C6 = NEW6 + UNI6 | astral letters with case (Deseret, Osage, Adlam and others) placed inside the piece's own literals; lone surrogate halves; numbers from the code (fractions, signs, exponents, number+unit such as "0.5µs", "1h30m", sums and ratios, dates) | about 1,040 |
| C7 = C6 + REAL7 + PREAL7 | realistic data written fresh with my own word lists: nested JSON, terminal colour codes with parameters, tokens and UUIDs, accents and combining marks, URLs, emails, paths, dates, numbers in text (powers of two, 10-digit numbers), two items in one text, code-like text; also the piece's own literals placed inside these | about 2,000 more |

C7 does not read the referee pools (conf1, conf2, HOLD).

## Step 3: held-out seeded faults
Only fresh units were used. The code was frozen first, and the hashes are in PASS_LINES.md.

| batch | inputs | units | real faults | old check catches | faults the old check misses (CLEAN3 definition) | caught | low end |
|---|---|---|---|---|---|---|---|
| CLEAN5 batch run again (tuned, info only) | C6 | 190 | 967 | 95.7% | 38 | 37 = 0.974 | 0.881 |
| **#1 fresh** (stopped at 16:30) | C6 | 708 | 3,101 | 96.3% | 102 | **79 = 0.775** | 0.696 |
| **#2 fresh** (C7 frozen first) | C7 | 1,526 | 8,979 | 96.4% | 284 | **241 = 0.849** | **0.809** |
| #2, widened (any check finds the fault) | C7 | | | | 322 | 279 = 0.866 | 0.831 |
| #2, only the referee finds the fault | C7 | | | | 91 | 48 = 0.527 | 0.436 |

**Honesty notes:**
- **Batch #1 is not used for the bound.** It measured C6. I looked at its misses (nested JSON, colour codes, JWT tokens, a combining mark with case, 10-digit numbers) and then built C7. That makes #1 tuning for C7.
- **Only batch #2 counts for the bound.**
- **Time-out artifacts are now removed by the runner itself.** It times both sides again whenever one side timed out.
  - On CLEAN5's batch its verdicts agree with CLEAN5's runner. The only exceptions are 3 catches that were time-outs.
  - 22 catches in batch #2 came from this re-time rule. I looked at examples: they are real slow faults (original 0-1 ms, faulty copy 2.4-4.3 s, in all 3 rounds).
- **One runner bug, found and fixed before freezing:** a time-out with a fraction crashed 22 slow units. It is now rounded to a whole number.
- **What C7 still misses:** mostly kinds that only the referee's realistic pools show. Examples are a cut regex class, one string dropped from a list, push vs unshift, and a deleted statement.
- **Plan changes, all written down before their results:**
  - Batch #1 was stopped early.
  - Batch #2 used 1,600 units with 9 faults per unit; 1,526 of them produced faults.
  - Batch #2 had a clock stop at 19:05. It finished at 18:32, so the stop was not needed.

## Step 4: census again
| census | new inputs per piece | full result | wrong |
|---|---|---|---|
| NEW6 + UNI6 | about 1,040 | 10,436 / 10,436 | 0 |
| REAL7 + PREAL7 | about 2,000 | 10,432 / 10,436 | 0 (see below) |

- **One difference was checked again:** c0114/3.js, `@agrora/decimal` createInfo, on input '9672486822'.
  - That input asks for a 96 GB array.
  - Run alone in its own process, the original fails the same way ("Array buffer allocation failed") on a later run.
  - So the difference depends on memory, not code, and the piece is not wrong. To be careful, I still took it out of the trusted part.
- **4 pieces got no result:** 2 crashed, 1 package could not be fetched, and 1 is flaky on both sides. They are also out of the trusted part.
- **New trust file: clean6/trust_clean6.json.**
  - W2 = 10,431 (the trusted part).
  - W2u6 = 5 (no clean result).
  - Q5 = 1 (toAlpha2, kept as wrong).
  - All other levels are as in CLEAN5.

## Step 5: honest bound (same method as CLEAN5)
k = 1 wrong piece found (toAlpha2). N = 10,431.

| catch rate used | c | bad pieces at most (F) | missed at most | rate | ≤ 0.01%? |
|---|---|---|---|---|---|
| #2, normal | 0.849 | 3 | 2 | 0.019% | no |
| **#2, pessimistic (low end)** | **0.809** | 3 | 2 | **0.019%** | **no** |
| #2 widened, normal / pessimistic | 0.866 / 0.831 | 2 / 3 | 1 / 2 | 0.0096% / 0.019% | yes / no |
| #1 (C6), normal / pessimistic | 0.775 / 0.696 | 3 / 4 | 2 / 3 | 0.019% / 0.029% | no |

- **What it takes to pass:** with k = 1, the low end of the catch rate must be at least 0.865. With about 300 faults, that means a measured rate of about 0.90 or more.
- **Assumptions (same as CLEAN5):**
  - Seeded faults behave like real ones.
  - Two 95% steps are stacked, so the joint confidence is about 90%.
  - Faults in the same unit are counted as separate faults.

## What is left (proposals, not tested)
- **Raise the catch rate from 0.85 to about 0.90 or more.**
  - The misses are mostly realistic-data kinds.
  - One option is a larger realistic pool from a source other than the referee, for example literals taken from a different sample of the store.
  - Then: freeze it, run a fresh batch, and run the census again. That takes about 2.5 h.
- **Not covered by this work (unchanged from CLEAN5, still reported apart):** twin claims, hidden state, and the silent 14%.

## Files (all in fork_az/guided/clean6/)
- **Plan and record:** PASS_LINES.md (with frozen hashes, timed changes and the final verdict table), progress.md.
- **Trust:** trust_clean6.json.
- **Extractor:**
  - closure6.js (the fix) and closure_old.js (unchanged copy, for the reproduction check).
  - re_extract.py, scan_loose.py, and reunits/ (the 6 fixed pieces).
  - The source fix is in night4/closure.js, with backup night4/closure_before_clean6.js.
- **Inputs:** gen6.py, gen7.py.
- **Seeded faults:**
  - mut6.py, mut7.py, mutrun6.js, mutrun7.js, mutgen.js (copy), box.js.
  - an_mut6.py (set C7=1 for C7), cmp_runner.py, tune7_an.py.
  - The mutant files are in mut/.
- **Census:**
  - aud_run6.py, aud_run7.py, aud5.js (copy).
  - an_census6.py (environment options CEN, STR, MUT, NOTWRONG), mk_trust6.py.
  - one_check.py and one_call.js (re-check with each side in its own process).
- **Tables (out/):**
  - an_mut6_held6.txt, an_mut7_held7.txt, an_census7.txt.
  - aud_census6_A.jsonl, aud_census7_A.jsonl.
  - mut_held6_*.jsonl, mut_held7_*.jsonl, mut_c5all.jsonl, mut_tune*.jsonl.
  - reext_*.json, loose.json, held6_selected.json.

## Safety and resources
- **Third-party code** ran only under `node --permission` (read only, no child processes, cleared environment, no network). The extractor re-runs ran the same way.
- **CPU:** BelowNormal priority and at most 2 workers; CPU stayed at about 10-25%.
- **Processes stopped:** I stopped only my own processes, found by their command line.
- **Clean-up and disk:** the drivers deleted all tarballs and work folders, and none are left. Disk C has about 110 GB free.
- **Outside clean6/** I changed only night4/closure.js (backup kept) and MASTER.md.
- **MASTER.md slip:** one milestone line in MASTER.md wrongly says "0 wrong so far?" with a question mark. I added a corrected line right after it.
