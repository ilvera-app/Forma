time: 2026-12-10T15:36:48.891Z
source: agent-a1acbe050aa86b65a.jsonl
(helper output, saved verbatim; not owner text)

# PROJ3 report (2026-12-10, 15:31 to about 16:55)

The Write tool refused REPORT.md, so this message is the full report. Please save it as `fork_az/guided/proj3/REPORT.md`.

- The pass lines were written first, in PASS_LINES.md at 15:35. Checkpoints are in progress.md. Milestones are in fork_az/MASTER.md.
- All third-party code ran only under `node --permission`: read-only, no child processes, cleared env, no network.
- At most 1 python and 1 node ran at a time, at BelowNormal priority. My jobs left nothing running.
- proj2/ was not changed. Disk C still has 109 GB free.

## Short answer
- **Precision:** with the rules I wrote down first, only 45% of reports were real bugs. That is a FAIL. I then changed 4 rules after looking at that sample. A new sample of 60 then gave **65% real bugs** (39 of 60). D5 and D6 are now notes, not issues.
- **Guard:** it works. It rolled back 55 rule edits that made other checks worse, and it blocked 12 search edits. In the final accepted edits there are 0 rises and 0 changes outside the allowed inputs.
- **Wishes by search:** the goal was reached in **76% of the runs that had something to fix** (138 of 181). With the rule alone it was 38% (68 of 181).
  - This is round 2.
  - Round 1 gave 68%. After seeing round 1, I fixed a bug in my code and changed 3 other things. All 4 are listed below.
- **Weak spots:** W1 (Unicode letters) reached its goal in 3 of 21 runs. W3 (NFKC) reached it in 0 of 16.
- **Fix once, apply everywhere:** reusing fixes found elsewhere fixed 85 functions with no new search. 10 of these got their fix only from another package. Only 2 of the 85 were truly extra: their own run had not fixed them.
- **Time:** a package run (edit, guard, search and verify) takes 3.0 s at the median and 42 s at most.

## Pass lines
| id | line | result | verdict |
|---|---|---|---|
| P1 | ≥ 60% bugs in a 60-sample, seed 3003, rules as written first | 27 bug, 13 style, 20 false alarm = 45% | **FAIL** |
| P1b | the same with the v2 rules (changed after the P1 sample), new seed 4004 | 39 bug, 6 style, 15 false alarm = 65% | PASS, but only after changing the rules |
| P2 | sample reports shown again by the real code | 60 of 60. All 667 v2 reports: 667 of 667 (PROJ2's fresh-process re-run) | PASS |
| G1 | the 219 runs re-run with the guard | 55 rule functions rolled back (44 W1, 10 W3, 1 W2). 12 search edits blocked. 0 whole runs blocked | reported |
| G2 | accepted edits where a check rose | 0 | PASS |
| S1 | goal reached ≥ 70% with rule + search | runs with hits: 138 of 181 = 76.2%. All 219 runs: 176 of 219 = 80.4%. Round 1: 68.0% and 73.5% | PASS in round 2 only, after the changes |
| S2 | changes outside A in accepted edits | 0 (9 candidates were rejected for this in round 1) | PASS |
| S3 | guard rises in accepted edits | 0 | PASS |
| S4 | rule-only vs rule + search, same runs and same rules | 37.6% vs 76.2% | reported |
| S5 | each wish's planted fault is rejected | 5 of 5. Each changed between 30 and 1,237 outputs outside A | PASS, but 3 plants had to be changed to land |
| S6 | emitted JS == edited IR | 135 of 135 search edits | PASS |
| F1 | extra functions fixed by applying fixes everywhere | 85 fixed by reuse; 2 truly extra | reported |
| F2 | changes outside A in accepted reused edits | 0 | PASS |
| T1 | median edit + search + verify per run < 60 s | 3.0 s (max 42.3 s) | PASS |

## 1. Precision
D5 and D6 are now notes. There are 2,139 notes, and they are not counted as issues.

| rules | behaviour reports |
|---|---|
| PROJ2 | 1,053 |
| PROJ3 v1 (written first) | 791 |
| PROJ3 v2 (made after the v1 sample) | 667 (D1 37, D2 43, D3 64, D4 202, D7 113, D8 34, D9 174) |

**v1 changes (made before any sample):**
- D4 only on functions that keep the input's letters.
- D9 uses the real Unicode final-sigma rule (a cased letter must come before the sigma).
- D8 only on text-like functions.

**v1 sample (seed 3003): 27 bug, 13 style, 20 false alarm = 45%. FAIL.** The false alarms were:
- D1 "returns undefined on the empty string": 7 of them.
- D9 where the function only moved a sigma (reverse, initial, hyperlink).
- D9 on sponge or inverted case, where "SS" is the normal upper case of ß.
- D3 on escapers, a word stemmer and a percent decoder.

**v2 changes (made AFTER seeing the v1 sample):**
- D1 ignores the empty input ''.
- D3 needs a lost non-ASCII letter, and the output must not be an ASCII escape of it.
- The D9 sigma part needs a capital sigma in the input.
- The D9 "SS + small letter" part only runs on title-like functions (at most one capital per word on lowercase inputs).

**v2 sample (seed 4004, new): 39 bug, 6 style, 15 false alarm = 65%.**

| check | bug | style | false alarm |
|---|---|---|---|
| D9 | 12 | 1 | 2 |
| D4 | 11 | 3 | 3 |
| D3 | 8 | 0 | 1 |
| D7 | 4 | 2 | 4 |
| D1 | 2 | 0 | 4 |
| D2 | 1 | 0 | 1 |
| D8 | 1 | 0 | 0 |

Bug examples:
- pascalCase("ßa") = "SSa"
- sentenceCase("ﬁ") = "FI"
- pascalCase("日本") = "" (the Chinese/Japanese letters are dropped)
- stripHtmlTags("<<a href=\"x\">y</a>>") = "<y>" (stripping is not complete)
- pluralize("__proto__") returns an object
- maskEmail keeps half of an emoji

False alarm examples:
- a bank-card masker given an emoji
- darkenHex run twice darkens more, which is correct
- parseLiteral("null") = null, which is correct
- reverse moves a sigma

**Most bugs share 3 causes:** ß or ﬁ in title case, Chinese/Japanese letters dropped, and half emoji. So the 39 bug reports are far fewer different problems.

The labels are my own judgment. They are kept in out/sample60_v1_seed3003.json and out/sample60_v2_seed4004.json.

## 2. No-regression guard
After an edit, no behaviour check (D1-D4, D7-D9) may get more hits, and the wish's own target may not rise. If something rises, the edited functions are rolled back one at a time.
- **Rule edits rolled back:** 55 functions (W1 44, W3 10, W2 1). No whole run was blocked.
- **Example:** W1 on @razomy/string-case made non-ASCII letters survive. But D4 went from 40 to 102 hits and D9 from 9 to 19, because new "ß → SS" problems became visible. In wordkit-lite, D4 went from 0 to 23.
- **Search edits blocked:** 12. For example enc-utils swapBytes: D3 went from 44 to 48.
- **Note:** some rises are old problems that the edit made visible, not new bugs. The guard is strict and blocks both the same way.

## 3. Wishes by search
For each function the rule left with target hits, I wrote a spec:
- outside the allowed inputs A, the old output must stay the same;
- inside A, the wish's check must pass.

Then the search tries small local edits in the IR.

**The edit library is hand-written, with 14 edit kinds:**
- treat a string as whole characters in one call: charAt, at, slice, substring, substr, split(''), s[i] and s.length
- add the u flag to one regex
- add caseless letters (like Chinese) to regex letter classes
- use title case on one toUpperCase call
- NFKC normalize at the input, at the output, or before a split
- change NFD to NFC

**How the search runs:**
1. It tries all edit sites at once, then the sites of one kind, then single sites.
2. Then it adds up to 4 more sites, one at a time, keeping the best few.
3. Then it tries "all sites minus one".
4. Then it removes sites that are not needed.

Each candidate is first checked on a small subset of inputs. Only then is it run on all 2,486 inputs, also run twice in a row.

**W2 also checks the result against a "whole-character answer":** the old function is run with each emoji replaced by one private-use character, and then the emoji is put back.

**Reuse:** I could not reuse the combo1, fast1 or blur1 code. Those engines search 8-bit integer programs in C, not string code. I reused their ideas: a small, fast search on the part that is left over, and a cheap filter first.

**Round 2 (final), runs with target hits:**

| wish | runs with hits | rule only | rule + search | target hits: before → after rule → after search |
|---|---|---|---|---|
| W1 Unicode letters | 21 | 3 | 3 | 14,038 → 9,803 → 9,486 |
| W2 whole characters | 62 | 3 | **55** | 4,143 → 3,470 → 352 |
| W3 NFKC | 16 | 0 | 0 | 390 → 235 → 200 |
| W4 ß / sigma | 72 | 52 | **70** | 423 → 51 → 7 |
| W5 empty-safe | 10 | 10 | 10 | 30 → 0 → 0 |
| **all** | **181** | **68 (37.6%)** | **138 (76.2%)** | |

38 runs had 0 target hits under the new rules. If those count as reached, the rate is 80.4% of all 219 runs.

- 135 functions got a search edit, and 127 of them reached 0 hits.
- Most edits are small: 77 have 1 site, and 98% have 7 sites or fewer.
- Edits used most: cpGet 75, cpLen 64, slice 47, title 33, charAt 27, substring 11.
- Examples:
  - reverseString: split('') now splits by whole characters.
  - getMiddleCharacter: s[i] and s.length now count whole characters.
  - capitalize: "ßa" now gives "Ssa" (was "SSa"); "ﬁ" now gives "Fi" (was "FI").
  - toSlug: "emèrc éfac" now gives "emèrc-éfac" (was "emrc-fac").

**Changed after the round 1 results:**
1. **Bug fix:** my site finder skipped code inside `exports.f = ...` blocks. Because of this, many W2 functions had 0 edit sites.
2. W4's allowed set now also includes capital ẞ. The code lowercases it to ß, so its correct fix had looked like a change "outside A".
3. W1 got one more edit: caseless letters (Chinese, Japanese and similar) next to \p{Ll} and \p{Lu} in regex classes. The PROJ2 rule turned [a-z] into \p{Ll}, which still drops those letters.
4. Partial fixes must now also pass the full outside-A check.

Round 1 gave 123 of 181 (68.0%). Round 2 gave 138 of 181 (76.2%). Both results are kept.

**Why W1 and W3 stay low:**
- **W3:** its D4 hits mostly come from ß (which is W4's problem), on inputs that also contain an NFKC character. They cannot be fixed inside W3's own allowed inputs. NFKC on the input does fix the ﬁ part ("FI" becomes "Fi").
- **W1:** many functions lose letters through code the library does not cover, for example regexes built from strings. Other W1 fixes were blocked by the guard.

**Planted faults (S5):**

| wish | planted fault | outputs changed outside A |
|---|---|---|
| W1 | lowercase and uppercase letter classes swapped | 1,237 |
| W2 | length counted in UTF-8 bytes | 98 |
| W3 | NFKD instead of NFKC | 93 |
| W4 | Turkish upper case | 30 |
| W5 | trailing spaces cut (trimEnd) | 126 |

All 5 were rejected. My first W1, W3 and W4 plants did not land:
- the plant only ran on fixes that fully reached the goal;
- the W4 plant only touched long strings;
- the W1 plant changed nothing on lowercased input.

I changed them until they landed.

## 4. Fix once, apply everywhere
Each accepted search edit became a pattern: the edit kind plus the shape of the code it changes. The pattern was tried on every exact function in the store that has target hits for the same wish. The same spec and the same guard were used.

| wish | patterns | functions tried | pattern matched | fixed by reuse | fixed only from another package | truly extra |
|---|---|---|---|---|---|---|
| W1 | 3 | 63 | 2 | 0 | 0 | 0 (2 blocked by the guard) |
| W2 | 65 | 108 | 73 | 52 | 10 | 0 |
| W3 | 2 | 115 | 115 | 2 | 2 | 2 |
| W4 | 4 | 165 | 55 | 31 | 0 | 0 |

- 85 functions were fixed without any new search. 83 of them were also fixed by their own search. So reuse reaches the same result more cheaply, but it rarely fixes anything more.
- The 2 extra fixes are in packages where W3's rule could not run: @samline/string uniqueSlug and @theinternetfolks/mate Mate.toUpper.
- Accepted reuses changed 0 outputs outside A. The guard blocked W3 reuse 62 times: NFKC on the input makes other checks worse there.
- Example: one whole-character split fix from underscore-functions also fixed reverse in @kitiumai/utils-ts and mirrorString in @thirteen-13/string-utility.

## 5. Time (per package-and-wish run, 219 runs)
| part | median | max |
|---|---|---|
| whole run (rule, guard, search, verify) | 3.0 s | 42.3 s |
| runs that used search (113 runs) | 4.0 s | 42.3 s |
| search, per function | 0.08 s | 5.3 s |
| guard | 0.6 s | 38.5 s |

- Search candidates tried per function: median 5, max 111.
- All 219 runs took about 17 minutes.
- Applying fixes everywhere took about 5 minutes for the whole store.

## Hand-written parts
- The check rules D1-D9, with the v1 and v2 changes, and the "text-like" and "title-like" tests.
- The edit library (14 edit kinds) and the allowed inputs A for each wish.
- The planted faults.
- The 120 sample labels.

## Mistakes and deviations
- Precision passed only with rules I changed after seeing the first sample.
- The wish search passed only in round 2, after one bug fix and 3 changes made after seeing round 1.
- 3 of the 5 planted faults had to be changed before they landed.
- The W2 check counts whole code points, not whole graphemes. A family emoji may still get its parts reordered, but no emoji is cut in half.
- The guard is strict: it also blocks edits that only reveal old problems.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\proj3\)
- **Notes:** PASS_LINES.md, progress.md. REPORT.md is not written because the tool refused it: this message is the report.
- **Code:**
  - check.py (v1 and v2 rules)
  - prec.py, sample.py
  - wish3.py (rule + guard + search driver)
  - search.js (edit library)
  - pipe.js (worker with the search mode)
  - pipeP.js (worker copy used for reuse, plants and looks)
  - prop.py, plant.py, look.py, summ3.py, dump.py
- **Results in out/:**
  - issues3.jsonl (v1), issues3v2.jsonl (v2)
  - sample60_v1_seed3003.json, sample60_v2_seed4004.json (with labels)
  - wish3.jsonl and summ3_round2.txt (final); wish3_round1.jsonl and summ3_first.txt (round 1)
  - fixes.jsonl, fixes_round1.jsonl
  - pool.json, prop.jsonl
  - plant3_W2W3W4W5.json, plant3.json (W1 and W5)

## Proposals (untested)
1. Run W3 on the code after W4 has run. Most W3 leftovers are ß problems that W4 already fixes. I did not do this: the search worker always starts from the original file.
2. Let the guard tell a new bug from an old bug that just became visible.
3. W1: add edits for regexes built from strings (new RegExp("...")) and for checks on character-code ranges.
4. Group bug reports by cause, so that 20 "ß → SS" reports become 1 issue.
