time: 2026-12-08T07:51:09.033Z
source: agent-a2d10c6ba58b57aa0.jsonl
(helper output, saved verbatim; not owner text)

# PROVE2 report (2026-12-08). The Write tool refused REPORT.md, so this text is the full report. Please save it as fork_az/guided/prove2/REPORT.md.

## Verdict
- Stored facts are better, but NOT 99.99%. Two pass lines FAIL (planted-fault test S4, third audit S5). I did not round either.
- Good now: 91.7% of G2 units are at T1 or higher and 77.3% are at T2. T2 means equal to the ORIGINAL npm package on about 4,900 inputs. In the audit, 0 of 2,687 T2 units differ from the original on 1,500 new inputs (Wilson upper 95% = 0.14%).
- Still weak:
  - the claim "these two units are the same" (false twins keep showing up);
  - units too slow to check;
  - the verifier is blind to whole kinds of faults (see S4).
- 99.99% needs about 30,000 clean audited units and a better oracle. It does NOT need proofs for everything.

## Pass lines (written first, in prove2/PASS_LINES.md)
| line | result |
|---|---|
| S1 full T1 check of all T0+ and the old pool | PASS (all checked, 0 left) |
| S2 T2 verdict for >= 50% of units | PASS (94% got a verdict) |
| S3 every twin group re-checked on two fresh sets | PASS (all 1,252 groups checked) |
| S4 planted-fault miss <= 0.5% at T1d, <= 0.2% at T2x | FAIL: 54.5% / 54.5% (set A), 52.7% / 52.7% (set B) |
| S5 third audit <= 3 bad of 3,000 (upper <= 0.35%) | FAIL: 73 of 3,200 = 2.28% [1.82, 2.86]. After fixes, audit 3b: 14 of 3,200 = 0.44% [0.26, 0.73], also FAIL |
| S6 >= 90% of units at T1+, and export | PASS: 91.7% of G2 units (T2 77.3%); export/ written |

## S1: full T1 check
- All 10,136 T0+ units were checked (3 shards, about 12 min). 169 failed (1.7%):
  - real clock or random: 144 (some units fail more than one check);
  - time zone: 29;
  - the rest are other kinds.
  They are quarantined. The other 9,967 became T1.
- Old pool, all 2,447 pieces: 58 failed (2.4%).
  - Never-audited half (1,191): 47 failed (3.9%).
  - Already-audited half (1,018): 0 failed.
- Locale: 173 units use locale functions. 45 give different answers under en-US, tr-TR or sv-SE (this machine is en-BE). The 42 of them that were T1/T2 are demoted to T0+ (flag locale_dependent).
- Log: selfcheck/LOG2.jsonl, hash chain checked, 0 broken lines. progress.md has one line per round.

## S2: T2 against the original
- 3,399 npm packages. Tarballs only, install scripts off, deleted after each batch. 0.44 GB downloaded in total, far below the 10 GB budget. Disk C stayed at about 100 GB free. Units ran under node --permission, cleared environment, no network.
- Inputs per unit: 1,863 probes plus about 2,900 new widened inputs. The original's answers are recorded in t2/res_*.jsonl (compressed).
- Results for 14,871 units:
  - match 11,698;
  - vacuous 2,016 (the original throws, or answers almost the same on everything, so no T2);
  - mismatch 5;
  - no result 236 (dependency missing or no fetch).
- The 5 mismatches are 3 Russian stemmers, 1 method that needs `this`, and 1 grapheme counter with a counter that moves. They are demoted to T0+.

## S3: twins
- 1,252 groups (5,463 units) with the same stored fingerprint were re-run on two new sets of 1,500 inputs. 27 groups split (2.2%), 30 units. The second set found 12 that the first missed, so the check is not saturated.
- The gen3 inputs later split 47 more of 1,232 groups (3.8%). Audit 3b found 10 more units. PROVE1 had split 207 of 1,351 (15%).
- Many of these are probe coincidences (e.g. toLowerCase vs a Russian stemmer). For twin claims use class_id in the export, not the stored fingerprint.

## S4: planted faults, 7 new families
- Setup: 700 mutants plus 150 good controls per set. An oracle (big input sets, huge strings, NFD forms, locale shims, a pollution check, an async tick, 600,000 calls) decides what really differs. Mutants it cannot show differ are counted separately. About 645 real faults per set.
- Miss rate (a planted fault is accepted):

| tier | set A | set B |
|---|---|---|
| T1c (R, O, Z, E checks) | 80.7% | 80.8% |
| T1d (+120,000-call stress) | 54.5% [50.7, 58.3] | 52.7% [48.9, 56.5] |
| T2x (+ fresh-process diff vs original, 4,863 inputs) | 54.5% | 52.7% |

- T2x misses by family (set A / set B):

| family | A | B |
|---|---|---|
| huge inputs | 66/66 | 67/67 |
| locale | 99/100 | 98/100 |
| prototype pollution | 99/100 | 98/99 |
| async | 38/99 | 40/98 |
| hash-sparse | 31/91 | 26/89 |
| state after N calls | 17/100 | 12/100 |
| Unicode normalisation | 0/86 | 0/94 |

- Reason: the checks only run short inputs, on this machine's locale, in plain loops. Huge strings, other locales, global side effects and "after the event loop turned" are never seen. A diff vs the original does not help when it uses the same kind of inputs.
- Tuned checks, added AFTER seeing set A, so these numbers are optimistic (code in deepchk.js):
  - a pollution check, an async tick, a locale sweep;
  - a diff vs the original on huge strings, NFD forms and locale shims.
- Miss with the tuned checks (T1e / T2y): 18.4% / 7.5% on set A, 17.0% / 5.9% on set B. Still FAIL against 0.2%. What is left is hash-sparse faults (about 28 of 90) and state after more than 120,000 calls.
- Control: 3 (A) and 1 (B) of 150 "good" units were rejected. All 4 had already been found bad in S1, so false reject on truly good units is 0 of 146. The control list was dirty.

## S5: third audit
Setup: new generator gen3 (grammar-based: dates, numbers, URLs, unicode, long strings, cross-unit literals), random permutation order instead of reverse, random schedule, new zones.
- **Audit 3** (zones Lord_Howe / Chatham / Sao_Paulo): 3,200 units from T1+ drawn after S1-S3.
  - 73 bad = 2.28% [1.82, 2.86]. By level: T1 4.8%, T2 1.8%.
  - Classes: false twin claims 45; too slow on long inputs 21; differs between runs (time zone with date-like inputs, real clock) 11; state or replay 4. Classes overlap.
  - Earlier twin and flaky examples: isWeekend and getDaysInMonth (zone), camelCase twins, countOccurrences vs khount.
  - PROVE1's residual 0.16% was too low because its inputs had no dates, numbers, URLs or long strings.
- **Fix:** the gen3 check on ALL 13,740 T1+ units (about 70 min). Result:
  - 27 quarantined (flaky or zone);
  - 67 demoted to T0+ (too slow);
  - 47 twin groups split (class_id).
  This is trust3.json.
- **Audit 3b** (3,200 NEW units, new seeds, zones Kathmandu / Caracas / Marquesas, new order and schedule). It uses the same grammar as gen3, so it is not fully independent.
  - 14 bad = 0.44% [0.26, 0.73]. By level: T1 0.6%, T2 0.4%.
  - Classes: 10 false twin claims, 4 too slow in the real-clock run.
  - Wrong or flaky unit answers: 0 of 3,200 (upper 95% 0.12%).
- trust_final.json = trust3 plus the 14 findings of 3b. Its residual error is NOT audited.
- Sample sizes for a 95% upper bound:
  - 0.1% needs about 3,000 audited units with 0 bad.
  - 0.01% needs about 30,000 with 0 bad. The T1+ pool has only 13,740 units, so 0.01% cannot be shown by sampling it.
  - The rate is now 0.44%, above both targets. Fix first, then re-audit.

## What 99.99% needs, and what it does not
- Needs:
  1. An oracle for "correct". Here it is the original package, so T2 on varied inputs (done for 77%).
  2. Several independent input generators, because each one hides different errors.
  3. A verifier that also runs huge inputs, other locales, side-effect checks and after-event-loop checks.
  4. Twin claims checked on varied inputs, or dropped.
  5. A clean audit of about 30,000 units.
- Does not need: Lean or SAT proofs for the units. The unit answers already equal the originals. The errors sit in the relations (twins), the time limit, and the verifier's blind spots.
- Honest limit: units without an original on npm, or with a missing dependency (about 6%, no verdict), can only reach T1.

## Not done / limits
- The 243 python units were not re-checked (PROVE1 status kept: 237 T1, 6 quarantined).
- The gen3 and twin steps were not run on the old pool. Its levels are only in export/trust_old_pool.json (2,284 T1, 105 T2, 58 Q).
- T1 only means "same as itself on many inputs". Only T2 means "same as the original".
- Planted-fault set B used new seeds but the same 7 families, and it ran after I tuned the checks on set A.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\prove2\)
- Plan and log: PASS_LINES.md, progress.md.
- S1 and S2: t1all.py, round.py, t2full.py, difforig2.js.
- S3: twins.py, localechk.py.
- S4: mutate_gen3.py, mutrun2.js, mutverify.py, deepchk.js, analysis3.py, mut_summary_A.json, mut_summary_B.json.
- S5: gen3.py, audit3.py, audit3_an.py, audit3_result.json, audit3b_result.json.
- Trust files: fix_trust.py, final_trust.py, trust2.json, trust3.json, trust_final.json.
- Export: export/trust_prove2.json, export/trust_old_pool.json, export/README.txt. It has the same layout as prove1/trust.json; trust.py works on it unchanged.
- Nothing in prove1, e2e, pv4, night*, g2, store1 or the Lean kernel was changed. No processes are left running.
