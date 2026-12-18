time: 2026-12-10T16:59:44.766Z
source: agent-a563f3c6fee53288f.jsonl
(helper output, saved verbatim; not owner text)

# PROJ4 report (2026-12-10, 16:37 to 18:00): frozen PROJ3 on new, held-out packages

The Write tool refused REPORT.md, so this message is the full report. Please save it as `fork_az/guided/proj4/REPORT.md`.

## Short answer
- I froze PROJ3's code first. The hashes are in FROZEN.sha256. I checked them again at the end, and all files are unchanged.
- I wrote PASS_LINES.md before fetching anything.
- Test data: 150 NEW npm packages with 2,403 functions. They were chosen by a fixed search rule and a seeded pick. None of them are in the store.
- **Precision: 58% real bugs (35 of 60). FAIL.** The line was 60%, so it missed by 1 report. PROJ3's tuned number was 65%.
- **Wish goal reached: 82% (163 of 198 runs) with rule + search. PASS.** With the rule only it was 57%. PROJ3's tuned numbers were 76% and 38%.
  - This set is easier than PROJ3's. W4 (ß and sigma) is 90 of the 198 runs, and its rule alone reaches the goal in 91% of them.
  - Without W4 and W5, the goal is reached in 64 of 98 runs = 65%.
- 0 changes outside the allowed inputs. 0 guard rises. In all 77 search edits, the emitted JS gives the same results as the edited IR.
- **Transfer:** PROJ3's fix pool alone, with no new search, fixed 78 of 415 held-out functions with hits (19%). For broken emoji (W2) it fixed 68 of 104 (65%).
- **Warning about "new":** 1,309 of the 2,403 functions (54%) behave exactly like some store function on the 1,863 probes. The packages are new, but they are often the same small helpers (capitalize, reverse).

## Pass lines
| id | line | result | verdict |
|---|---|---|---|
| H1 | ≥ 60% bugs in a 60-report sample, seed 5005 | 35 bug, 6 style, 19 false alarm = 58.3% | **FAIL** |
| H2 | goal reached ≥ 70% (runs with hits), rule + search | 163 of 198 = 82.3% | PASS |
| H3 | rule only, same runs | 113 of 198 = 57.1% | reported |
| H4 | changes outside A in accepted edits | 0 | PASS |
| H5 | guard rises in accepted edits | 0 | PASS |
| H6 | emitted JS == edited IR | 77 of 77 | PASS |
| H7 | fixed by PROJ3's pool alone | 78 of 415 (19%). Only 2 of these were not also fixed by their own run | reported |
| H8 | time per package | see section 5 | reported |
| H9 | ≥ 100 qualifying packages | 150 | PASS |

## 1. New data
- **Search:** npm search with 8 fixed terms, 2 pages each, found 3,173 names.
- **Dropped:**
  - 261 already in the store
  - 764 the store builder had already tried
  - 255 by the bad-name rule
- 2,126 names were left. I shuffled them with seed 4040.
- I tried 1,576 of them in that order. 150 gave at least 5 usable functions. I built the functions with the store's own tools.
- Most of the others gave 0 usable functions. Reasons: ESM-only packages, missing dependencies, classes, or not string functions. 60 failed to download.
- The 150 packages have 2,403 functions. 2,280 were read exactly (95%).
- There were 504 behaviour reports. All 504 gave the same result when re-run in a fresh process.

## 2. Precision (H1)
| check | bug | style | false alarm |
|---|---|---|---|
| D9 | 15 | 2 | 8 |
| D7 | 8 | 2 | 4 |
| D3 | 7 | 0 | 0 |
| D4 | 3 | 1 | 1 |
| D2 | 1 | 1 | 5 |
| D1 | 1 | 0 | 1 |

**Bug examples:**
- capitalize("ßa") = "SSa" (12 times)
- camelCase("日本") = "" or "本"
- reverse splits an emoji
- maskString keeps half an emoji
- titleize("ﬁ") = "FI"
- superlative("__proto__") returns {}
- decamelize("ẞ") run twice gives "ss"

**False alarm examples:**
- reverse only moved a sigma (7 times)
- array or 2-argument functions given one string: arrayRemoveMutable, stripSuffix, countSubstr, mode, formatMessage
- rotateHue run twice rotates more, which is correct

**Precision by kind of function:**
- Functions that behave like a store function: 24 bugs of 41 (59%).
- Truly new behaviour: 11 bugs of 19 (58%).

The labels are my own judgment. They are saved in out/sample60_seed5005_labelled.json.

## 3. Wishes (H2-H6)
| wish | runs | rule only | rule + search | target hits: before → rule → search |
|---|---|---|---|---|
| W1 Unicode letters | 23 | 2 | 2 | 9,888 → 4,273 → 4,155 |
| W2 whole characters | 67 | 19 | **62** | 5,407 → 2,546 → 496 |
| W3 NFKC | 8 | 0 | 0 | 141 → 112 → 108 |
| W4 ß / sigma | 90 | 82 | 89 | 548 → 19 → 2 |
| W5 empty-safe | 10 | 10 | 10 | 13 → 0 → 0 |
| **all** | **198** | **113 (57%)** | **163 (82%)** | |

- I skipped 27 W3 runs because the package had no shared word helper. PROJ2 and PROJ3 used the same rule.
- The guard rolled back 37 rule edits and blocked 12 search edits.
- **By function:**
  - Functions that behave like store functions: 229 of 262 fixed (87%).
  - Truly new ones: 94 of 122 fixed (77%).
- The weak spots are the same as in PROJ3: W1 reached its goal in 2 of 23 runs, and W3 in 0 of 8.
- **Examples I checked by hand:**
  - maskString("emoji 😀") used to keep half the emoji. It now gives "***ji 😀".
  - titleize("ﬁ") was "FI" and is now "Fi".
  - reverseBytes now works on whole characters. It now throws on one emoji input. The old function gives the same result when each emoji counts as one character, so the check accepts it.

## 4. Transfer of PROJ3's fix pool (H7)
| wish | functions with hits | fixed by the pool alone | also fixed by own run |
|---|---|---|---|
| W1 | 53 | 0 | – |
| W2 | 104 | 68 | 68 |
| W3 | 64 | 2 | 0 |
| W4 | 194 | 8 | 8 |

- The pool helps where the same code shape repeats, like emoji-safe slice and length.
- The guard blocked 39 W3 tries.

## 5. Time (H8)
| step | median | max |
|---|---|---|
| fetch + build functions, per qualifying package | 2.9 s | 18.9 s |
| read + checks, per package | 2.0 s | 83.9 s |
| one wish run (rule, guard, search, verify) | 2.3 s | 40.5 s |
| read + checks + all wish runs, per package | 4.4 s | 153.6 s |

## 6. EXTRA runs (labelled, done after sections 2-5 were written down)
**(a) W3 run on the output of W4**
- New code for this: pipeC.js (a copy of pipe.js that can start from W4's final code) and chain4.py.
- I checked the start code: its outputs equal W4's final outputs in every case (0 mismatches).

| set | W3 runs | reached, W3 alone | reached, W4 then W3 | W3 target hits |
|---|---|---|---|---|
| held-out | 8 | 0 | 3 | W3 alone: 141 → 108. Chained: starts at 64, ends at 46 |
| store (PROJ3's runs) | 15 | 0 | 7 | W3 alone: 389 → 199. Chained: starts at 87, ends at 74 |

- 0 changes outside A. 0 guard rises.
- Honest reading: the gain comes from W4 removing the ß hits first. W3's own edits add little.
- Weak point: W3's rule check uses a "changed" flag. W4's title-case code also sets that flag. So in the chained run, W3's rule check is weaker.

**(b) Group reports by cause**
- I grouped reports by the check and the kind of special character in the witness input.
- **Held-out:** 504 reports fall into 21 groups. 11 groups cover 90% of reports. The top 3 are broken emoji (100), ß (100) and sigma (94).
- **Store:** 667 reports fall into 26 groups. 11 groups cover 90%.
- **The 35 bugs in the sample are about 8 different problems:**
  - ß title case: 12
  - split emoji: 9
  - CJK letters dropped: 6
  - final sigma: 3
  - ﬁ: 2
  - 3 single bugs
- Reports whose function got an accepted search fix: 77, in 16 groups (by check and fix kind).
- A group is one kind of problem. Each function still needs its own fix.

## Mistakes and deviations
- **No frozen file was changed.** All hashes match at the end. I found no bug in the frozen code.
- **New driver scripts** (not frozen): build4.py, read4.py, wish4.py, prop4.py and summ4.py.
  - They only change where the data is read from.
  - read4 is a copy of PROJ2's scale step, without the D5/D6 notes.
- **Process count:** while building and reading, 2 chains ran at once. Each chain was a mostly idle Python driver plus 1 node worker. That is 2 workers, but 4 processes if you count the drivers. My total CPU use stayed low (machine total about 16-28%).
- **Tarballs** were only held in memory, never written to disk. Each package was unpacked in its own folder, which was deleted afterwards. work/ is empty.
- **The "same behaviour as the store" check** was decided before I saw any results. It is reported, not used to drop packages.
- **Safety:** all third-party code ran under node --permission (read-only, no child processes, cleared environment, no network), at BelowNormal priority.
- **State at the end:** proj2/ and proj3/ were not changed. Disk C has 109 GB free. None of my processes are still running.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\proj4\)
- **Notes:** PASS_LINES.md, progress.md, FROZEN.sha256. REPORT.md was refused, so this message is the report.
- **Frozen code:**
  - check.py, wish3.py, search.js, pipe.js, pipeP.js, prop.py, common.py
  - lift.js, ireval.js, norm.js, emit.js, box.js, rx.js, shapes.js, title.json, nm/
  - pool/fixes.jsonl, pool/wish3.jsonl
  - g2tools/
- **New code:** build4.py, read4.py, readloop.sh, wish4.py, prop4.py, summ4.py, label4.py, look4.py.
- **EXTRA code:** pipeC.js, chain4.py, group4.py.
- **Results in out/:**
  - cand4.json, build4.jsonl, units4.jsonl, read4.jsonl
  - per package: <slug>/read.json.gz and <slug>/check.json
  - sample60_seed5005.json and sample60_seed5005_labelled.json
  - wish4.jsonl, fixes.jsonl, summ4.txt
  - prop4.jsonl, pool4.json
  - chain4_held.jsonl, chain4_store.jsonl, group4_held.txt
- **units/:** 12 MB of extracted functions.

## Proposals (untested)
1. **D9:** skip reports where the output only reorders the input's characters (reverse, sort).
   - This would remove 8 of the 19 false alarms. Precision would then be about 35 of 52, roughly 67%.
   - Choosing this after seeing the sample is tuning again, so it needs another fresh held-out set.
2. **D2:** do not report throws for functions with 2 or more parameters when they are called with only 1 argument.
3. Make "W4, then W3" the default order. Check this on a fresh set.
4. When drawing the next held-out set, drop functions that behave exactly like store functions. Then the test is really on new code.
