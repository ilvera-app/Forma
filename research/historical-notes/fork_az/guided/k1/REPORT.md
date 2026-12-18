# K1: world knowledge that grows steadily (2026-12-07)
Plain words. Numbers come from my scripts (farm/farm.py, farm/ratchet.py, farm/worker.py); files in this folder. Pass lines were written first: PASS_LINES.md.

## Short answer
- I built a knowledge farm and ran it on a NEW source: PyPI python packages (a new language world). It works end to end and is safe, but it is SLOW and the yield is LOW.
- Y1 (>= 2,000 verified new units): **FAIL**. I got 243 verified units (196 different in behaviour from the old pool + npm) from 600 package names, 430 wheels, 69 MB, 39 minutes of run time. I stopped there on purpose: the yield per package was falling.
- Y2 (>= 30% new behaviour classes): **PASS** (51% of python units have best agreement < 90% with any npm/old piece; 40% < 70%). Control npm-vs-old: 63% / 51%. So python is not more novel than npm; it is a bit less.
- Y3 hand check: 26 units read; all are the real function they claim (0 stubs, 0 wrappers of a missing thing). About 5 of 26 are trivial (e.g. return a small dict). Some work on a list in real life and are only run on text here. PASS, with that said.
- R1 (no drop with python added): **PASS** (62 of 240 before, 62 after).
- R2 (growth, +3 targets): **FAIL**. Python adds +0 rebuilt targets. 196 random npm pieces add +0 too (61.6 +- 1.3), so python is "as useful per piece" as npm: not at all, at this size.
- R3 (leak hand check of new rebuilds): nothing to check (0 new rebuilds).
- Controls: C1 old-only = 62/240 = 25.8% (matches night3/b). C2 shuffled examples = 2 (about 1%). OK.

## ALERT found by the ratchet (not rounded)
With ALL memory (old 2,447 + 9,707 npm from G2 + 196 python) the held-out count goes **down**: 57 of 240 instead of 62. 12 targets lost, 7 gained. Why (looked at all 12): a new, DIFFERENT function agrees with all 20 examples, is shorter, and wins the tie, then fails some unseen inputs (agreement 0.80 to 0.99). Examples: trim-whitespace:trailing beats trim-right; unicode-titlecase:isTitlecase beats underscore:isFinite. So: more memory + "20 examples, shortest wins" gives MORE FALSE FRIENDS. Memory growth only helps if the picking step can tell near-twins apart (ask one more question / use the best-question asker, run the 1-2 best distinguishing inputs). This is the real limit of the flywheel, more than the download. (This also touches G2's own G1 line: its raw count at full memory may be lower than at 2,400. I did not change G2 files.)

## Research (what I read; rest is from my own knowledge and marked ESTIMATE): SOURCES.md
Read: hugovk top-pypi-packages (15,000 projects, monthly, free); tc39/test262 page (50,000+ test files, runners for Node/Python); Rosetta Code copyright page (GFDL: not compatible with most software licences); crates.io data policy search (1 request/s, daily DB dump, needs a real user agent); Exercism python track (MIT, example solution + tests per exercise).
Best sources by my judgement: (1) PyPI pure wheels: no new toolchain, new language, same fingerprint. (2) Exercism/Rosetta/MDN: tiny (~hundreds of behaviours) but exactly specified: good as gold test set, not as growth. (3) test262 / CPython tests: verifier, not new functions. (4) crates.io / Go: need a compiler here, few text functions. (5) competitive-programming sets: huge, but few distinct behaviours and stdin programs. (6) Stack Overflow dumps: no tests, most do not run. Lean/Mathlib is a different kind of knowledge.

## What I built (all new files in k1/; nothing else touched)
- farm/farm.py: resumable (chunks.done), rate limited (4 threads, 0.15 s), wheel unzip only (no install, no scripts), size caps, stops at 6 GB or disk C < 20 GB, STOP file, deletes scratch after each round.
- farm/worker.py: static closure extractor (python ast: function + same-module helpers + stdlib imports; rejects external names, async, global), runs inside a sandbox: python -I -S -B, cleared env, audit hook (no writes, no reads outside the package/python folder, no sockets/ctypes/subprocess), Windows job object (1 process, 1.5 GB), watchdog. Same 1,863 probe inputs and same answer serializer + hash as the JS pool, so python and npm pieces are comparable. VERIFIED = unit gives the same answers as the original function in its module on ALL inputs and is deterministic. Quality gate: >= 20 non-error answers, >= 3 distinct.
- farm/ratchet.py: re-measures the 240 held-out targets (night3/b strict removal; python pieces with same family name/author/repo/deps or near-copy also removed), controls C1/C2, size-matched control, growth curve, novelty, and the ALERT list. One line per run in ratchet.log.
- Licence, version, author, repo, deps are stored per unit (data/pypi/*.jsonl, *_meta.json). Mixed: MIT/BSD/Apache mostly, some LGPL/GPL (docutils, num2words): flagged; code is only kept as local research data, not redistributed.
- Safety held: no install scripts, sandbox as above, no personal data in any request (generic user agent), Idle priority, one worker + the farm (2 processes), ratchet runs separately; downloads deleted (scratch is empty; data is 3.9 MB). Never touched e2e, pv4, night*, g2 files, Ilvera OS. My processes are finished.

## Numbers (yield, diversity, cost)
| thing | value |
|---|---|
| names tried / wheels (pure) | 600 / 430 |
| download total | 69 MB (budget 6 GB: 1%) |
| functions run | 988; dead (no text behaviour) 574; duplicate behaviour 124; weak 33; differs from original 7; unit-load bug 6 |
| verified stored units | 243 (0.4 per name); 196 not identical in behaviour to any old/npm piece (47 = 19% exact overlap) |
| run time | 39 min compute (Idle priority, shared PC) = about 375 stored units/hour; first 300 names (rank order): 170 units; next 300 (text-keyword order): 73 units. The keyword order did NOT help (more duplicates). |
| new classes per 1,000 units | about 510 (agreement < 90%), 400 (< 70%); npm vs old: 630 / 510 |
| cost per stored unit | 2.4 min, 0.28 MB. Per unit that rebuilt a new target: no such unit (0). Per new class (<90%): about 5 min. |

## Steady-state design (PROPOSAL for the daily part; DESIGN.md)
Loop: pick next sources -> fetch (rate limited) -> extract -> sandbox run -> fingerprint -> verify -> dedupe by behaviour -> store unit + licence + provenance -> delete downloads -> ratchet (re-measure held-out, alert on: old-only control != 62+-4, shuffled > 5, DROP vs last run, any new rebuild failing hand check).
On this PC: a Windows scheduled task (NOT created, needs the owner's yes) every 4 h: `python fork_az/guided/k1/farm/farm.py 6 60` then `python fork_az/guided/k1/farm/ratchet.py`, Idle priority, about 25 minutes. Start by hand: same command. Stop: create the empty file fork_az/guided/k1/STOP (ends after the current round) or close the window; run again to resume.

## How far can knowledge grow on this PC (ESTIMATE, not measured)
- Python top-15k: about 0.2 to 0.4 units per name, falling with rank: maybe 3,000 to 4,500 more units, about 20 to 40 hours of Idle compute. Disk: tiny (units + fingerprints: ~20 MB per 1,000 units); downloads about 10 GB over the whole run, deleted each round.
- So raw "pieces" can grow to maybe 15,000 to 20,000 with npm + python. But the ratchet says the held-out score at that size is NOT higher with the current picking rule (57 vs 62). The flywheel is limited by picking (telling near-twins apart), not by download or disk.
- Most text-to-answer functions are already in the npm pool; python adds new classes at 40-50% but they are mostly not the ones the held-out targets need.

## Verdict (one line)
The farm works and is safe, but this first python run failed its size line (243 of 2,000) and added +0 rebuilt targets; and the ratchet found that more raw memory with a 20-example "shortest wins" rule gives 57 instead of 62 (false friends), so the next step is the picker, not more downloading.

## 3 best next ideas (proposals, untested)
1. Fix the picker before growing: among pieces that fit the 20 examples, ask the 1-3 inputs where the top pieces disagree most (the best-question asker), then pick. Re-run the ratchet: target 62 -> >= 70 at 12k pieces. If this works, the farm becomes a real flywheel.
2. Widen what counts as a unit for python: functions taking numbers, lists, or 2 args with probe inputs of the right type (574 of 988 functions were dead only because the input was not text). Could multiply yield by 3 to 5 for the same download.
3. Add small, exact sources as GOLD sets instead of growth: Exercism + MDN + CPython test expectations (hundreds of behaviours with expected outputs): use them as a second held-out set so the ratchet cannot be fooled by the npm pool.

## What would make me drop this line
If idea 1 (better picker) does not lift the 12k-piece count above the 2,447-piece count, more memory is not the lever and the farm should stop at npm-size.
