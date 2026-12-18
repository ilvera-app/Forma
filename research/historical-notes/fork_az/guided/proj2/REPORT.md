time: 2026-12-10T14:31:14.146Z
source: agent-accb2270eea92c788.jsonl
(helper output, saved verbatim; not owner text)

# PROJ2 report (2026-12-10, 13:51 to 15:30)

I could not write REPORT.md: the tool refused ("subagents return findings as text"). This message is the full report. Please save it as `fork_az/guided/proj2/REPORT.md`.

- Pass lines were written first, in PASS_LINES.md. Checkpoints are in progress.md. Milestones are appended to MASTER.md section 6.
- No LLM timing was measured.
- All third-party code ran only under `node --permission`: read-only, no child processes, cleared env, network blocked.
- No processes are left running.

## Short answer
- **Whole store:** 313 packages, 5,485 functions. 312 packages done, 1 failed (time-out). 4,839 functions read exact (88%).
- **Issues:** 1,053 behaviour issues in 198 packages. All 1,053 gave the same result when re-run in a fresh process.
- **Most reports are not bugs.** In a random sample of 40 reports, 10 were bugs (25%). That is below my line. The noise is mostly the "duplicate helper" note (D6) and "differs from other packages" (D5): 0 bugs in 28 sampled. The behaviour checks were better: 8 bugs out of 12 sampled.
- **Argument shapes:** 594 functions with 2+ parameters are now fully checked. Before, it was 0.
- **Wishes:** final runs have 0 unintended changes. But my first W1 rule broke one package (1,538 changes); the check caught it and I fixed the rule. A wish fully reached its goal in only 93 of 219 runs.
- **Speed:** edit + verify has a median of 1.2 s per package (max 8.5 s).

## Verdicts
| line | what | result | verdict |
|---|---|---|---|
| S1 | packages processed ≥ 95% | 312 of 313 (number-theory-2 timed out after 34 min) | PASS |
| S2 | read exact ≥ 80% | 4,839 of 5,485 = 88.2% (the failed package counts as not exact) | PASS |
| S3 | every issue shown again by the real code in a fresh process | 1,053 of 1,053 | PASS |
| S4 | bugs ≥ 50% in a 40-report random sample | 10 bugs, 24 style, 6 false alarms = 25% | **FAIL** |
| A2 | ≥ 30% of multi-parameter functions fully checked | 594 of 1,278 (46%) | PASS |
| A3 | issues from shaped calls confirmed | 82 of 82 | PASS |
| W-a | 0 unintended changes | final: 0 in all 219 runs; the first W1 run had 1,538 | **FAIL** as written (caught and fixed) |
| W-b | every planted fault caught | 4 of 5 (W1's plant landed where it changed nothing); an extra W1 plant was caught (330) | **FAIL** as written |
| W-c | wish reached (0 target hits) in ≥ 70% of runs | 93 of 219 = 42% | **FAIL** |
| W-d | JS emitted from the edited IR == edited IR | 1,300 of 1,301 (1 miss in string-fn, not diagnosed) | **FAIL** (one miss) |
| W-e | median edit + verify < 30 s | 1.2 s | PASS |

## 1. Scale: read and check the whole store
| measure | value |
|---|---|
| packages | 313 (312 done, 1 failed) |
| functions | 5,485 |
| lifted | 5,009 |
| real code ran | 5,407 |
| read exact (all 2,486 inputs) | 4,839 |
| emitted JS == IR | 4,837 of 4,839 (2 misses in string-fn, not diagnosed) |
| units crashed or too slow | 31 |
| wall time | 43 min for 312 packages. Median 2.3 s, 90% under 8.7 s, max 421 s (decimalish). Plus 34 min lost on the failed package |

The worst reads were @oxog/string (0 of 28), @safelytyped/core-types (0 of 14), chrono-node (0 of 12) and spacetime (0 of 8).

**Issues by kind.** They were found on the real outputs. Each witness was re-run in a new process.

| kind | what | reports | re-run same | on exact functions |
|---|---|---|---|---|
| D1 | odd return type on a few inputs | 104 | 104 | 85 |
| D2 | throws where similar functions return | 43 | 43 | 27 |
| D3 | loses non-ASCII letters that a similar function keeps | 74 | 74 | 74 |
| D4 | running twice changes the result | 270 | 270 | 240 |
| D7 (new) | output has a broken half of an emoji | 113 | 113 | 108 |
| D8 (new) | throws on '' | 60 | 60 | 56 |
| D9 (new) | "ßa" becomes "SSa", or a wrong final σ | 389 | 389 | 369 |
| D5 | differs from most same-name functions in other packages | 619 | 614 (stored == real) | – |
| D6 | same helper name with different code (a code note) | 1,520 | – | – |

- Some reports are on functions with 2+ parameters that were called with 1 argument: 52 of D1, 25 of D2, 130 of D4 and 26 of D8.
- "Re-run same" only shows that the real code really does this. It does not show that it is a bug.

**Precision.** I drew 40 random reports (seed 7, fixed before looking) and labelled them myself.

| label | count | examples |
|---|---|---|
| bug | 10 | capitalize("ßa") = "SSa"; titleCase("emèrc éfac") leaves "é" small; toKebabCase("tab\there") = "tabhere"; mirrorString splits emoji into broken halves; upperFirstOnlyAll("") throws while 10 similar functions return |
| style | 24 | 15 are D6 code notes; also "keeps ../ in constant case" and isUpperCase('日本') = false |
| false alarm | 6 | ext(ext(x)) differs, but running twice makes no sense for ext; a vector normalize compared with a string normalize; final σ after a CJK letter (my check is wrong, Unicode keeps σ there); humanizePercentage('') given a string |

I split the sample by detector after labelling (not planned before):
- The behaviour checks (D1-D4, D7-D9) had 12 reports: 8 bugs, 1 style, 3 false alarms.
- D5 and D6 had 28 reports: 0 bugs.
- 12 is a small sample.

## 2. Argument shapes (functions with 2+ parameters)
Shapes are read from the IR only:
- default values and typeof checks
- property reads and destructuring
- methods called on the parameter, and arithmetic on it
- Array.isArray, and calling the parameter as a function
- the parameter being passed to a helper: the helper's own evidence is used, up to 3 levels deep
- literal arguments at call sites inside the package

The first argument also uses its type: numbers, arrays or objects instead of strings.

| measure | value |
|---|---|
| multi-parameter functions that were lifted | 1,278 |
| every extra parameter got at least 1 inferred value | 708 |
| IR == real code on every shaped call | 1,237 |
| **fully checked** (all parameters inferred, exact, real code returns on ≥ 50% of calls) | **594** (before: 0) |
| exact with 1 argument but not exact with shapes | 1 (a reading gap the shapes revealed) |
| new issues on shaped calls | 82 (D7 53, D1 22, D2 7), all re-run the same |
| time | 574 s for 312 packages |

570 functions got no value for at least one parameter, because the code gives no hint. They are not fully checked.

## 3. Wishes turned into rules (catalogue of 5)
Each wish has three parts: a check that finds hits, a rewrite on the IR, and a spec of what may change.
- "Flag" in the table means the allowed changes are traced while the code runs (the BLUR1 rule).
- Wishes W1-W4 edit only "text-like" string functions. W5 edits all string functions.

| wish | check | rewrite | may change only |
|---|---|---|---|
| W1 Unicode letters | D3 | [a-z], [A-Z], \w → Unicode classes + u flag (also the flags of new RegExp) | inputs that are not pure ASCII |
| W2 grapheme-safe split | D7 | split('') and Array.from(s) → split by whole characters | where that split differs (flag) |
| W3 NFKC words | D4 on NFKC inputs | the shared word helper gets NFKC-normalized input | where the helper's value changed (flag) |
| W4 ß / final σ | D9 | single-letter toUpperCase → titlecase table (ß→Ss, ﬁ→Fi, ǆ→ǅ); final σ→ς only when the function made a new word-final σ | where the new mapping differs (flag) |
| W5 empty-input safe | D8 | if the old code throws on '', return '' | input '' where the old code threw |

| wish | packages | functions really changed | unintended | target hits before → after | reached 0 | time median / max |
|---|---|---|---|---|---|---|
| W1 | 27 | 117 | 0 | 17,436 → 6,949 | 8 of 27 | 1.6 / 8.1 s |
| W2 | 62 | 16 | 0 | 4,143 → 3,470 | 3 of 62 | 1.1 / 8.3 s |
| W3 | 16 | 83 | 0 | 390 → 226 | 0 of 16 | 1.2 / 5.0 s |
| W4 | 103 | 371 | 0 | 836 → 95 | 71 of 103 | 1.2 / 8.5 s |
| W5 | 11 | 75 | 0 | 56 → 0 | 11 of 11 | 1.4 / 6.0 s |

**Planted faults:**
- Caught: W2 118, W3 462, W4 17, W5 126.
- W1: 0 on the package the rule picked (indodev). Its regexes were all a-zA-Z or had the i flag, so the plant changed nothing.
- An extra W1 plant on nano-string-utils was caught (330).

**What went wrong:**
- **My first W1 rule broke toPascalCase in @wc-toolkit/cem-utilities (1,538 changes on ASCII inputs).**
  - The code uses `new RegExp(/re/, "g")`. The "g" replaces the literal's flags, so the u flag I added was lost and `\p{L}` became plain text.
  - The 0-unintended check caught it at once. I fixed the rule and re-ran.
  - The first run is kept in out/wish_W1_first_run_cem.json.
- **W2 rarely reaches its goal.** Most broken emoji come from code it does not touch: charAt loops, s[i], slice, regexes without u. Only 24 functions had something to rewrite.
- **W3 never reaches 0.**
  - Other problems remain, such as accents written as a separate mark.
  - In one package (indodev toCamelCase), "é" written as e + accent now gives "" instead of "e". That is within the spec, but worse.
- **"Within spec" is not the same as "good".**
  - Some W1 runs made their own target worse: casetext 76→77, naturali 10→12.
  - Other checks got new hits, for example razomy D4 +62.
  - dsh-scaffold redactText now hides more of "useςr+tag@x.io".
  - The spec only says WHERE a change may happen, not that the change is right.
- **Loopholes found in the first test look, fixed before the full run:**
  - W4 had put ς into HTML tag builders and into a compressor's output.
  - Fix: wishes edit only text-like functions, and ς is added only when the function itself made a new word-final σ.

## 4. Totals
| measure | value |
|---|---|
| packages | 313 (312 done) |
| behaviour issues reported (D1-D4, D7-D9) | 1,053 in 198 packages, plus 82 from shaped calls |
| shown again by the real code | 100% |
| how many are real bugs | behaviour reports: about 2 in 3 (8 of 12 in a small sample). All reports including D5/D6: 25% |
| time for the whole store | read + check 43 min; shapes 9.6 min; all 219 wish runs 6.1 min; plus 34 min lost on the failed package |
| edit + verify per package and wish | min 0.2 s, 25% 0.8 s, median 1.2 s, 75% 2.0 s, 90% 3.6 s, max 8.5 s |

## Hand-written parts
| part | what it is |
|---|---|
| Checks D1-D9 | D1-D6 from proj1. D7, D8, D9 are new. The "text-like" filter was added after the first test look |
| shapes.js | the evidence rules and the lists of values to try |
| The 5 wishes | the rewrite rules, the specs, and a titlecase table of 135 letters made from Python's Unicode data |
| Wish choice | a wish runs where its check has hits on exact functions. W3's helper is the most-shared helper whose name contains word/token/split/chunk/part |
| Planted faults | one per wish |
| Sample labels | the 40 labels are my own judgment |

## Deviations and mistakes
- **Changed after the first test look, before full results** (all written in progress.md):
  - the text-like filter
  - the final-σ rule
  - shapes that follow parameters into helpers, run as a separate pass
- **Changed after full results:**
  - the W1 new-RegExp fix
  - a W3 helper-name bug: the rule read the IR prefix instead of the name, so the first runs skipped every package
  - which package the planted faults run on
  - The first results are kept.
- **Time limit per function lowered from 60 s to 15 s** for packages 251-313, after one package stuck for 20 min. A function over the limit counts as not exact.
- **I broke the 2-process rule.** When I stopped the first chain at 15:00, its shell went on to run args.py and wish.py while the new scale ran. That was 4 processes for about 14 min. The results use the same code and were kept.
- **One sample was drawn too early.** An early summary run wrote a sample from only 196 packages. I deleted it without looking and drew it again on all packages.

## Files
All in C:\Users\ilver\Desktop\AI\fork_az\guided\proj2\
- **Notes:** PASS_LINES.md, progress.md
- **Code:** scale.py, args.py, wish.py, summ.py, shapes.js, pipe.js (with the wishes), check.py (with D7-D9), common.py, title.json
- **Copied lifter:** lift.js, ireval.js, norm.js, emit.js, box.js, rx.js, nm/
- **Results in out/:**
  - scale.jsonl, args.jsonl, wish.jsonl, wish_plant.jsonl, wish_plant_first.jsonl, wish_plant_extra_W1_nano.json, sample40.json
  - per package: read.json.gz, check.json, args.json
  - About 2 GB in total; C: still has over 100 GB free.

## Next steps (proposals, untested)
1. Show D5 and D6 as notes, not issues (0 bugs in 28 sampled).
2. Make W2 also cover charAt and s[i] loops, or say plainly that it cannot.
3. Add one more check to every wish: "no other check gets worse". That would have stopped the W1 and W3 runs that made things worse.
