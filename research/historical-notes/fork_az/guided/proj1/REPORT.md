time: 2026-12-10T12:51:06.992Z
source: agent-a10450091f3014583.jsonl
(helper output, saved verbatim; not owner text)

# PROJ1 report (2026-12-10, 13:32 to 13:50)

The tool would not let me write REPORT.md ("subagents return findings as text"), so this message is the full report. Please save it as `fork_az/guided/proj1/REPORT.md`.

- Pass lines were written first, in PASS_LINES.md at 13:35.
- Checkpoints are in progress.md. Milestones are added to fork_az/MASTER.md section 6.
- I changed nothing outside proj1 except those MASTER.md lines. No processes are left running.
- **No LLM timing was measured.** Nothing here shows "faster than an LLM".

## Short answer
The pipeline runs end to end on 6 real packages (212 functions).
- **Reading is exact:** 210 of 212 functions give the same output as the real code.
- **Re-emitted code is exact:** 100%.
- **Edits are safe:** 0 unintended changes, and the check caught both faults I planted on purpose.
- **It is fast:** each edit plus the full check takes 4-10 s per package.
- **The weak part:** the wish only reached its goal fully in 2 of 6 packages.

## Verdicts
| line | what | result | verdict |
|---|---|---|---|
| P1 | ≥ 5 packages end to end | 6, plus 1 extra (mr-case) | PASS |
| P2 | read exact (lifted form == real code on all 2,486 inputs), ≥ 90% per package | 210 of 212. Lowest: nano-string-utils 36/38 (94.7%) | PASS |
| P3 | emitted JS == lifted form, 100% of exact functions | 210 of 210 | PASS |
| P4 | ≥ 3 real confirmed issues; 0 reported "confirmed" that the real code does not show | 6 bug-like issues in 4 of 6 packages. Every hit was re-checked on the real outputs: 0 not shown | PASS |
| P5 | 0 unintended changes after the edit | 0 in all 6. Planted faults: 526 and 1,325 caught | PASS |
| P6 | wish really done: the targeted check gives 0 hits after the edit | 0 in 2 of 6 (nano, casetext). Not 0 in the other 4 | **FAIL** |
| P7 | edited emitted JS and edited real source == edited lifted form | 100% for both | PASS |
| P8 | edit + verify < 60 s per package | 4.0-10.1 s | PASS |
| P9 | read and check times | read 3.0-7.9 s, check 0.4-1.4 s | report only |

## 1. Read
Each function was lifted, then run three ways: lifted form, emitted JS and real code. Inputs: 480 stored + 200 fresh + adversarial = 2,486 after removing duplicates.

| package | functions | exact | emitted JS == lifted form | read s | check s |
|---|---|---|---|---|---|
| nano-string-utils | 38 | 36 | 36 of 36 | 4.5 | 0.7 |
| @oxog/strkit | 50 | 50 | 50 of 50 | 7.9 | 1.2 |
| @thirteen-13/string-utility | 52 | 52 | 52 of 52 | 3.9 | 1.4 |
| casetext-transformer | 28 | 28 | 28 of 28 | 5.0 | 1.0 |
| @lacspace/case | 23 | 23 | 23 of 23 | 3.0 | 0.5 |
| polycase | 21 | 21 | 21 of 21 | 3.5 | 0.4 |

- **The 2 not exact** are nano pluralize and singularize.
  - Our lifted form refuses lookups of `__proto__` and `constructor`, for safety.
  - On those inputs the real pluralize returns an object, or a function for "constructor". That is a real bug, found because the lifted form refused.
- **Shared helpers found in the call graph:**
  - lacspace `words`: 22 callers
  - polycase `tokenize`: 21 callers
  - oxog word splitter `L`: 8 callers

## 2. Checks across the whole package
Every hit was re-checked on the real code's outputs, run under `node --permission`.

The six checks are hand-written and the same for every package:
- D1: a function returns an odd type on a few inputs.
- D2: a function throws on rare inputs where similar functions return.
- D3: a function loses non-ASCII letters while a similar function keeps them.
- D4: running twice gives a different result: f(f(x)) != f(x).
- D5: a function disagrees with most same-name functions in other packages.
- D6: a helper with the same name has different code.

These are the issues I judge to be real bugs. All are confirmed on the real code.

| package | function | problem | example |
|---|---|---|---|
| nano-string-utils | dotCase, pathCase | drop non-Latin letters, while kebabCase and camelCase keep them | dotCase("日本") = "" |
| nano-string-utils | pluralize | a special key returns a function | pluralize("constructor") = a function |
| @thirteen-13/string-utility | toCamelCase | drops accented letters | "emèrc éfac" → "emRcFac" |
| casetext-transformer | toStretchedCase, toZalgoCase | split emoji into broken halves | "𝒳" → two broken halves |
| polycase | headerCase | running twice changes the result on ß and ligatures | "ﬁ" → "FI", then → "Fi" |
| mr-case (extra) | textToPascal, textToKebab | drop non-Latin letters, while toPascal and toKebab keep them | textToPascal("日本") = "" |

- **Not counted as bugs:** oxog and lacspace hits are on functions with 2 or more parameters (our harness passes only 1 argument), or on rare characters (the ﬁ ligature).
- **False alarms seen:**
  - thirteen-13 getFirstLine and getLastLine (D3): they return one line by design.
  - extractTLD (D1).
- **D5, other packages:** 3-19 functions per package differ from the majority of other packages.
  - Mostly these are style choices, for example keeping or dropping "?" in camelCase.
  - A few look like bugs. Example: nano titleCase turns "emèrc éfac" into "EmèRc éFac", while 33 of 53 other packages give "Emèrc Éfac". The edit fixed that one.

## 3. The edit: one wish per package, chosen by the rule written first
**"Unicode" wish** (for packages with letter-loss bugs): make letter handling Unicode-aware.
- The rewrite on the lifted form: `[a-z]`, `[A-Z]` and `\w` become Unicode letter classes, with the u flag added.
- `split('')` becomes a split by whole characters, so emoji stay in one piece.
- Spec: nothing may change on inputs that contain only ASCII.

**"Helper" wish** (for packages with no letter-loss bug): change the shared word helper's contract so that words are NFKC-normalized (ligatures and full-width characters become plain).
- Spec (the BLUR1 rule): a caller may change only on inputs where the helper's value changed. This is traced while the code runs.

| package | wish | predicted affected | really changed | unintended | emitted / patched real == edited form | target hits before → after | edit+verify s |
|---|---|---|---|---|---|---|---|
| nano-string-utils | Unicode | 15 | 12 | 0 | 36/36, 36/36 | 686 → 0 | 5.1 |
| @thirteen-13/string-utility | Unicode | 18 | 17 | 0 | 52/52, 52/52 | 161 → 4 | 5.4 |
| casetext-transformer | Unicode | 19 | 14 | 0 | 28/28, 28/28 | 76 → 0 | 6.7 |
| @oxog/strkit | helper v1 (normalize the output) | 8 | 8 | 0 | 50/50, 50/50 | 50 → 60 (worse) | 10.1 |
| @oxog/strkit | helper v2 (normalize the input) | 8 | 8 | 0 | 50/50, 50/50 | 50 → 24 | 9.7 |
| @lacspace/case | helper v1 | 22 | 22 | 0 | 23/23, 23/23 | 32 → 148 (worse) | 4.2 |
| @lacspace/case | helper v2 | 22 | 22 | 0 | 23/23, 23/23 | 32 → 12 | 4.0 |
| polycase | helper v1 | 21 | 21 | 0 | 21/21, 21/21 | 69 → 153 (worse) | 5.1 |
| polycase | helper v2 | 21 | 21 | 0 | 21/21, 21/21 | 69 → 26 | 5.0 |
| mr-case (extra) | Unicode | 13 | 13 | 0 | 17/17, 17/17 | 677 → 0 | 2.0 |

- **The check works as a safety net.** Helper wish v1 made the targeted problem WORSE: full-width digits like "１２３" got glued to letters. The check showed this at once, and v2 was better. Ordinary tests usually miss this kind of mistake.
- **Hits left after v2:** mostly a different bug, ß becoming "SS" in title case. The leftover hits containing ß: lacspace 12 of 12, polycase 26 of 26, oxog 20 of 24.
- **thirteen-13's 4 leftover hits** are the getFirstLine/getLastLine false alarms. By the written line this is still FAIL.
- **Planted faults** (can the "0 unintended" check fail?):
  - A regex rewrite that also changes ASCII behaviour: 526 unintended changes caught.
  - A helper change with the value trace switched off: all 1,325 changes caught.
- **Agreement with other packages** (480 stored inputs; lower is better):

| package | before | after |
|---|---|---|
| nano | 518 | 510 |
| thirteen-13 | 555 | 554 |
| casetext | 414 | 424 (worse) |
| helper-wish packages | unchanged | unchanged |

  So the edit does not, in general, make a package agree more with other packages.
- **Where the edits are:**
  - Readable patched source per function in `out/<pkg>/patched/*.js`. Example: `/[^a-zA-Z0-9]+(\w)/g` became `/[^\p{L}\p{M}0-9]+([\p{L}\p{M}\p{N}_])/gu`.
  - JS emitted from the edited lifted form: `*.emitted.js`.

## Hand-written parts
| part | what it is |
|---|---|
| emit.js | turns the lifted form back into JS, plus a small runtime. About 200 lines, general, not per package |
| Checks D1-D6 | the checks and their thresholds |
| Changes after the first look (written in progress.md) | D3 siblings must share a name role (e.g. both *Case); letters are compared via upper().casefold(); hits on functions with 2+ parameters are labelled, not counted |
| The two wishes | Unicode about 30 lines, helper about 15 lines, plus the text rules for patching the source. There is no step that reads a wish in plain words: I turned each wish into rules |
| Wish choice | followed the written rule, with one change written down before results: "the most-shared helper" became "the most-shared helper that returns a word list", because oxog's most-shared helper is a locale lookup |
| "Bug-like" labels | the table in section 2 is my own judgment from looking at the examples |

## Limits
- Every function was called with ONE string argument, so functions with more parameters are only partly tested.
- A "package" here is the store's per-function slices of the bundled package, with helpers copied into each slice. The edit patches every slice. It is not a patch to the package's own repo files.
- "Exact" means the same output on 2,486 inputs. It is not a proof.
- nano pluralize and singularize were not edited because they are not exact. pluralize does have `[a-z]` regexes, so for that 1 function the edit is incomplete.
- The Unicode wish also changes validators: isAlphanumeric("日本") goes from false to true. That follows the wish, but a developer might want validators left out.
- **No LLM was timed.** The 4-10 s is machine time after the wish rules exist. It does not include my roughly 20 minutes writing the rules, which were reused across packages.

## Files (all in C:\Users\ilver\Desktop\AI\fork_az\guided\proj1\)
- PASS_LINES.md, progress.md
- Code: common.py, pipe.js (the node --permission worker), emit.js, read.py, check.py, verify.py, d5_after.py, summary.py
- Copied from lift2: lift.js, ireval.js, norm.js, box.js, rx.js, nm/acorn
- Results in out/:
  - per package `out/<pkg>/`: read.json, check.json, edit_<wish>.json (and the _PLANT runs), new_<wish>.json, emitted/, patched/
  - out/summary.md
- Disk: out/ is 64 MB; C: has 110 GB free.

## Next steps (proposals, untested)
1. Call functions with their real argument shapes, taken from types or call sites, so functions with more parameters get checked too.
2. Add a small "wish → rules" step, so the owner can state the wish and the system picks the rewrite.
3. Fix the second bug the checks found (ß → SS) with the same loop: wish, edit, check.
