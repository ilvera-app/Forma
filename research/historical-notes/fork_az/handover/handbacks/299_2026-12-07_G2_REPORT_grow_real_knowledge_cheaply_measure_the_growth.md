time: 2026-12-07T22:46:56.199Z
source: agent-a62cb54b69905c4c7.jsonl
(helper output, saved verbatim; not owner text)

# G2 REPORT: grow real knowledge cheaply, measure the growth curve (2026-12-07)
(Write tool refused REPORT.md, so the full report is here. Work is in C:\Users\ilver\Desktop\AI\fork_az\guided\g2\. PASS_LINES.md was written before any number.)

## Short answer
- Memory grew from 2,447 to 12,559 real functions: 10,112 NEW pieces with different behaviour from each other. Each is a standalone file giving the same answers as the original on all 1,863 probe inputs. Target was 20,000: **U1 FAIL**. I stopped after 175 chunks (14,000 of the ~25,000 ranked names tried) because the shared machine was slow. Budget was not the limit: 3.7 GB downloaded of 12 GB; disk stayed above 90 GB.
- More memory helps and the curve does NOT flatten up to 12.5k. Best-single-piece rebuilt on the same 240 held-out targets, strict removal: 25.8% (old 2,447) -> **33.8%** (all 12.5k). That is **+7.9 points; line was +8, so G1 FAIL by 0.1.** 95% range over libraries: +2.9 to +13.0.
- Hand check shows much of that is not real. Of the 29 newly rebuilt targets only **17 are real independent twins**. 6 are copies under another package name (ports, forks, bundled copies). 6 are lucky matches on odd targets (the target is not really a text function). With those 12 removed the full number is about 28.8%, which is +3 over 25.8%. **G3 FAIL**: 12 of 20 sampled are clean (16 if I accept copy-family ones). The old 62 were not audited the same way, so the true gain is somewhere between +3 and +8.
- New pieces are weaker per piece than the old ones. 10,000 NEW pieces alone give 25.8%, the same as the old 2,400. My reading, not proven: the old pool was hand-picked from text-heavy twin-rich libraries, and the new one is a long tail.
- BUILD (glue search) at big memory: NOT measured. At 12.5k it needed 26 min just to load, then crashed out of memory at 3 GB. At 5,000 pieces only 2 of 12 targets finished in the time I had.

## Pass lines and verdicts
| line | wanted | got | verdict |
|---|---|---|---|
| U1 size | >= 20,000 verified different units | 14,871 verified, 10,112 different new (12,559 with old) | FAIL |
| U2 units are what they claim | >= 18 of 20 | 20 of 20 (I read the start of each file) | PASS |
| C1 old memory reproduces night3/b | within 1.5 pts | 12.7 / 17.9 / 22.4 / 25.8 vs 11.9 / 17.5 / 23.1 / 25.8 (largest gap 0.8) | PASS |
| C2 shifted example outputs | about 0% | 0.8% old, 1.7% all | PASS (see note) |
| G1 FIND at largest >= 25.8 + 8 | 33.8% | 81/240 = 33.8% vs 62/240 = +7.9 | FAIL by 0.1 |
| G2 BUILD at largest +8 | needs BUILD | not run at largest size | NOT MEASURED |
| G3 >= 17 of 20 genuine | 17 | 12 clean (16 counting copy-family) | FAIL |
| G4 plateau: say where | | none seen up to 12.5k | stated |

Note on C2: my first control left some examples unchanged and gave 11.7%. That was my bug: the unchanged example found the twin. I changed it to a shift by 1 to 19 places and re-ran. The pass line did not change.

## 1. Memory growth (throughput and yield)
How it worked:
1. Names came from the old keyword search list (night2/a names.json). Rank is npm popularity inside each keyword; I have no true "dependents" list. I removed every package already in the three old pools.
2. Per chunk of 80 names I fetched tarballs plus dependencies straight from the npm registry. No install scripts ran, and package folders were deleted after each chunk.
3. I listed exported one-text-input functions using the same probe code as night2/b, and fingerprinted them on 1,863 inputs.
4. Each function was extracted with night4/closure.js into one file. I kept only units with no external package, no io module and no host global.
5. Each kept unit was run alone under node --permission (no write, no child process, cleared env, network blocked). It was kept only if its answers matched the original on all 1,863 inputs.

| number | value |
|---|---|
| chunks / names asked | 175 / 14,000 |
| packages looked at (new) / fetched incl. dependencies | 22,221 / 68,992 |
| exported text functions found | 29,613 (21,796 different behaviours in-chunk) |
| extracted (strict) | 15,133 |
| verified | 14,871 (98.3% of extracted; 154 differ, about 100 fail to load) |
| different behaviours across all chunks | 10,112 (405 equal an old piece's behaviour) |
| libraries | 2,694 new (old 465) |
| packages with at least one unit | 3,399 of 22,221 (15%) |
| download | 3.67 GB |
| kept on disk | units 98 MB, fingerprints 224 MB |
| time | fetch 1.9 h, list+fingerprint 1.6 h, extract 0.8 h, verify 0.1 h; about 5.8 h wall (parts overlap) |
| cost per different piece | about 2 s, 0.36 MB |

- Yield per package looked at fell slowly: 0.76, 0.65, 0.60 verified units (first, middle, last third).
- Why functions were lost (extractor causes): external package 1,654; captured argument (closure) 1,452; not found in package text 1,275; unresolved name 717; uses `this` 351; closure too big 263; host global 249; export not found 151; import cycle 95; dynamic import/require 115; import.meta 60.
- My mistakes: chunk c0003 ran twice at once and one copy lost its packages. Chunk c0015's packages were lost when I restarted the job. Dependencies are the latest version, not the one the package wants.

## 2. Rebuilt curve (FIND = best single piece on the 20 examples, shortest source on ties)
Setup: 240 targets, k=20, 20 random memory draws per size. Strict removal as night3/b: same library/family, dependency links both ways, same repo, same author, same repo owner, shared dependency, near-copy source. Mean removed per target is now 82 (was 54). No cut after results.

| memory size | old pieces only | random from ALL (old+new) | NEW pieces only |
|---|---|---|---|
| 300 | 12.7 (sd 1.6) | 5.1 (1.1) | 2.5 (0.6) |
| 600 | 17.9 (1.9) | 9.0 (1.5) | 5.1 (1.7) |
| 1,200 | 22.4 (1.3) | 13.1 (1.6) | 7.5 (1.7) |
| 2,400 | 25.8 (all 2,447) | 19.2 (1.1) | 12.0 (1.5) |
| 5,000 | - | 24.7 (1.6) | 18.4 (1.9) |
| 7,500 | - | 29.1 (1.6) | 22.9 (1.0) |
| 10,000 | - | 32.0 (1.0) | 25.8 (0.3) |
| all (12,476 after removals) | 25.8 | **33.8** (81/240) | 25.8 |

- sd is the spread over 20 random memories, not over targets. At the largest sizes the draws overlap the full memory, so sd is small.
- Per doubling in the mixed memory: +3.9, +4.1, +6.1, +5.2, then about +7. It speeds up. The mix starts with few old pieces (about 19% at full size), so the early points are low.
- Full vs old memory on the same targets: 29 targets gained and **10 lost**. The losses are ties. A shorter piece also fits all 20 examples, wins the tie, and is wrong on unseen inputs. More memory means more wrong "fits".
- Fits on the mixed curve (7 points): log-linear 5.3 x log2(n) - 39.8 (chi2 3.8); saturating L(1-exp(-(n/t)^b)) with L = 46%, t = 7,400, b = 0.6 (chi2 1.7). **The data cannot tell them apart.** Log-linear says 48% at 100k pieces; the saturating fit says about 46% at any size.
- NOT known: the curve beyond 12.5k; whether the long tail keeps giving twins; how much survives the hand audit; the ceiling of FIND.
- Cost per extra piece: about 2 s and 0.36 MB to make; FIND costs nothing (seconds in numpy). Gain per 100 extra pieces: old pieces 0.44 points (600 to 2,394), new pieces 0.18 points (2,400 to 10,000).

## 3. Is the growth real? (I read all 29 newly rebuilt targets, target source vs chosen piece source)
- **17 real twins** (independent code, same job). Examples: xss escapeQuote by escapeDoubleQuotes; fnv1a by another FNV-1a; regexp-quote, es5-ext regExp.escape and escape-regexp-component by other regex escapers; es-toolkit isJSON by isJson; underscore.string stripTags by stripHtml; iconv canonicalize by normalizeKey; path-browserify isAbsolute; is-decimal by isDigit; sinh; RegExp wrapper; hi-base32 encode; voca reverse; crc32; js-yaml loadAll by another yaml parser; ramda inc by underscore-contrib inc.
- **6 copies under another name** (same code family; my near-copy filter only compares source text):
  - to-constant-case by @theinternetfolks/mate toConstant (same code, compiled)
  - lz-string by a lz-string port
  - pluralize singular and isSingular by plurly
  - change-case split by open-string-case
  - validator isFullWidth by the fork valiqra
- **6 lucky matches on odd targets**: ramda complement; get-east-asian-width isFullWidth and isWide (they take code points); flow-parser replaceInArray (needs 3 arguments); json5 parse (matched by an eval); xml-naming nmToken (matched by a similar regex). By the rebuilt rule they count; by hand they do not.
- "Growth is just near-duplicates?" Not mainly. Only 405 of 10,112 new pieces equal an old piece's behaviour, and near-copies of the target's source were removed. But copy-family twins pass any source filter, and they are about 20% of the gain.
- All 29 are listed in gained.json.

## 4. BUILD at big memory (night2/b search, unchanged except a loader for unit files)
- BUILD cost grows with the square of memory. At 2,400 pieces it took about 25 s per target on a free machine.
- At 12.5k: 26 min to load (machine at 100% CPU from other jobs, mine at idle priority), then crash out of memory at 3 GB on task 0. Not run. I did not raise memory above my rule.
- At 5,000 random pieces on a fixed 12-target subset: 2 of 12 finished in 1 hour.

| target | 5k memory | night3 at 2.4k |
|---|---|---|
| tid 87 | BUILD no, FIND yes (906 s search) | BUILD yes, FIND yes |
| tid 147 | no / no | no / no |

- That is too small to say anything. **G2 is NOT MEASURED.** night3/b says BUILD adds about 3 to 4 points over FIND at 2,400. Nothing here shows it grows with memory.

## 5. Unreached targets (159 of 240 not rebuilt at full memory)
Labels are rough: regex on the source plus test outputs, one reader.

| what they need | targets |
|---|---|
| more than one argument or option (callbacks such as lodash mapKeys, xss options) | 55 |
| plain text function, nothing close in memory (best piece < 90% on unseen inputs) | 45 |
| a close piece exists (>= 90% on unseen inputs) but not exact (small edit, other cases) | 39 |
| uses `this` / needs an owner object | 13 |
| throws on text; wants a number, array or object (type) | 4 |
| curried or native wrapper | 3 |

- Best piece on unseen inputs: >= 90% for 67 targets, 80 to 90% for 14, below 80% for 78.
- I found no async targets with this label. State and closure show up inside the 2+ argument and `this` rows.
- Reading, not proven: about a third are almost right (repair or extra questions; night3/b found repair weak), a third need more than one input (the arena must learn argument shapes and types), a third have no close piece.
- Targets of other shapes (two arguments, numbers) were NOT added to memory. The targets are text only.

## Limits
- 12.5k, not 20k. Candidate order is a keyword popularity rank, not true dependents.
- FIND only for the full curve. BUILD only 2 targets at 5k.
- Hand checks are one reader (me). The old 62 were not re-audited.
- Verification is "same answers on 1,863 text probes", not night4's 1,262 multi-argument calls.
- The 76 functions that change behaviour in a shared process (28 at 5k) are dropped, as before.
- Tie-breaking by shortest source is part of FIND and costs 10 targets at large memory.

## Verdict (one line)
More real memory raised best-single-piece rebuilding from 25.8% to 33.8% at 12.5k pieces (+7.9, line +8 missed by 0.1) with no flattening yet, but hand reading shows only about +3 of that is clean independent twins, so real knowledge grows at roughly 4 to 5 points per doubling at best, and the new pieces are 2 to 4 times weaker per piece than the old ones.

## 3 best next ideas (proposals, untested)
1. Ask a few extra questions where tied pieces disagree and prefer the simplest piece. night3/b got 60 to 66 with 3 questions. This removes the 10 tie losses and many lucky matches.
2. Grow memory from twin-rich areas developers write all the time (case, escape, regex, encoding, color), not a random long tail. Old picked pieces were worth 2 to 4 times more each.
3. Extend units to two-argument and number functions (the 55 + 4 unreached targets). Add a copy-family filter (ports, forks, bundled copies) to keep growth honest.

## What would make me drop this line
If the hand-audited growth falls below 2 points per doubling after 10k pieces, or if copy-family and lucky matches grow faster than real twins, then more memory is not the way. Go to repair and questions instead.

## Files (fork_az/guided/g2/)
- Docs and numbers: PASS_LINES.md, chunks.jsonl (per-chunk numbers), growth_find.json and growth_find.txt, gained.json, unreach.json.
- Pipeline: pipe.py (fetch, extract, verify), dump_g2.js, verify.js, box.js, cand.py, cand2.py.
- Analysis: prep.py, growth2.py, boot.py, fit.py, unreach.py.
- BUILD: mkbuild.py, runb.py, search_g2.js, sc5k.py.
- Data: units/ (14,871 verified standalone units), data/ (fingerprints and package metadata).

Safety: third-party code ran only under node --permission. Network was used only for npm registry metadata and tarballs, plus keyword search metadata for the candidate list (cand.py, cand2.py). No changes to night*/, e2e/, pv4/, the Lean kernel or Ilvera OS. My processes are stopped. Helper files patch1.py, patch2.py and dbg.py are leftovers of my edits; the work/ folder is empty.
