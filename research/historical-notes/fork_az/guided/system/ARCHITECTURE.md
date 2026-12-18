# SYS1 ARCHITECTURE (2026-12-08). The full system = many components together. Plain words.
Status words: WORKING = measured in a report; WEAK = exists, small/uncertain gain; MISSING = does not exist; STUB = a placeholder in the program that logs "stub".
All numbers are copied from reports (path given). Nothing here is new evidence. New evidence: REPORT.md.

## 1. The picture (one diagram)
```
 OWNER / simulated human
   |  WISH = a few words (+ some examples)
   v
[1 INTENT] ---- asks 1 question at a time (best-question asker; noisy human OK; "don't know" OK) 
   |  output: INTENT = cube (table of input -> output the human confirmed) + brief (words)
   |<--- reads ---- [2 KNOWLEDGE] memory of verified real functions (12,395 pieces) + trust levels + near-twin classes (landscape)
   v                         ^
[3 FIND/BUILD] twin+vote picker; (decomposition STUB; learned search guide STUB)
   |  output: candidate piece + the other pieces that agree with the intent so far
   v
[4 VERIFY] tiers, cheap -> costly, stop at first failure:
   T0 trust gate (prove1: quarantined/flaky/false twin pieces never used)
   T1 recorded/exhaustive: piece fits all the human's answers
   T2 widened/differential: near-twins disagree on a fresh input -> ask human (twin question)
   T3 human check: 3 fresh inputs, human says right/wrong (noisy)
   T4 prover/Lean: only exact finite laws; for real JS = NOT AVAILABLE here (stub, logged)
   |  output: VERIFIED piece with a trust level, or "nothing fits" (honest)
   v
[5 EXPLAIN] plain words: what was asked, what was picked, the near-twin differences, the trace
   v
[6 DELIVER] code file + report.md + trace.jsonl; optional hand-off: JS -> Rust translate+prove (e2e, READ-ONLY, only the written command line; NOT run by SYS1)
   v
[7 LEARN] log outcome: verified wish->piece entries; failures -> "missing knowledge" requests;
          retrain the commit-confidence model (expert iteration); ratchet with frozen T1/T2/T3
   '--------------------> back to [2 KNOWLEDGE]  (memory grows ONLY by outside ingestion (AID) or verified self-made pieces)
```

## 2. Component table
| # | name | job | interface | what exists (path, measured quality) | stubbed in SYS1 | missing |
|---|---|---|---|---|---|---|
| 1 | Intent asker | turn words + answers into a cube; ask best next question | `system/intent.py` (Python); in: wish words, answer function; out: posterior over pieces, list of (input,answer) | grow1/harness.py entropy_pick; taste/t3 best-question asker (2.6 vs 19.4 random questions, exact world); g3 noisy human loop (97-99% right at <=20% wrong, ~12 questions, sim only); m1 cubes (exact) | real person; plain-words question text for real inputs (inputs are hashed ids in this data); open-question typing | intent from vague words (words -> spec adds nothing: ph); taste |
| 2 | Knowledge store | memory of verified real functions as behaviour rows + trust | `system/memory.py`; files grow1/H.npy, LEN.npy, prep.json; prove1/trust.json; store1/store.py (integrity check, read-only) | G2/grow1 12,395 pieces; store1 2.6x smaller, hash-chained; prove1 trust: T0+ 11,349 / T1 2,848 / T2 46 / quarantined 871; residual error T1 0.16% [0.03,0.92] | landscape model (algo1/str: boolean+string toy worlds; real transfer FAIL) -> SYS1 uses only 'near-twin classes' from real rows; repo model k4 (taste FAIL) not used | breadth: multi-arg, objects, state, async, other languages |
| 3 | Finder / picker | choose the piece | `system/find.py` | grow1: twin+vote 39.2% T1 (find 33.8%, oracle 45.8%) | decomposition (K2 FAIL: 9 new, 0 real); learned guide (zero2: folder not present at build time -> hook reads zero2/progress.md if it appears) | writing new logic (building ~3-7%) |
| 4 | Verifier (tiered judge) | stop wrong commits | `system/verify.py`; prove1/trust.py allowed() | prove1: planted-fault miss 31% (probes) -> 0.10% with original+9,000 inputs; g3 checks fixed 18 of 21 wrong first commits; lean1 0/78 false accepted (boolean laws only) | prover/Lean for real JS (not built); original-package differential (needs node + packages; not run per wish) | exact tier for real code |
| 5 | Explainer | say what differs, in words | `system/explain.py` template; pl semantic diff (40/40 true) | pl/pd exact diffs in toy + real text pools | plain-words diff of two real sources needs node sandbox: SYS1 prints counts + source heads instead | which side is the fix (pl cannot) |
| 6 | Deliverer | write code + report | `system/deliver.py` | -- | handoff to e2e/migrate.sh JS->Rust: a command line is written, never executed | typed Rust for 81 of 181 bench functions (main line) |
| 7 | Learner / ratchet | grow memory, retrain, keep only good rounds | `system/learn.py`, `rounds.md` | self2 (12 rounds: +7.2 per doubling log-linear; macros no gain); pick2 leak rule; comp1 (no compounding) | expert-iteration of a search guide (zero2) | compounding: none measured |
| 8 | Main-line translator/prover (e2e, pv4) | JS -> Rust + PROVEN | e2e/migrate.sh (READ-ONLY) | 181 fns: exact 133, typed 99, PROVEN 69 | not run by SYS1 | typing step (81 untyped) |
| 9 | Closure extractor (night4/closure.js) | stand-alone code of a piece | -- | 84.6% of pool run alone | not run per wish (stored outputs used) | -- |

## 3. Data flow for the owner's flow, and arrow status
| arrow | status | evidence |
|---|---|---|
| WISH -> INTENT (questions, noisy human) | WORKING in simulation only | g3 97-99% right, ~12 questions; real person untested |
| WISH words alone -> intent | WEAK | ph: name 0.289 vs spec 0.004; vague words alone rarely fix a function |
| INTENT -> FIND (memory lookup) | WORKING | grow1 33.8% find, 39.2% twin+vote, oracle 45.8% (T1) |
| FIND -> BUILD (compose/decompose new logic) | WEAK / not working | K2 FAIL, comp1 no compounding, building ~3-7% |
| guide (learned search) -> FIND | MISSING (zero2 in progress) | no result yet |
| FIND -> VERIFY tiers (trust, recorded, twin, check) | WORKING | prove1, g3 L3 (18 of 21), grow1 P5 |
| VERIFY -> exact proof for real JS | MISSING (only on main-line bench: 69 of 181) | -- |
| VERIFY -> EXPLAIN | WORKING for exact/toy; WEAK for real | pl 40/40 |
| DELIVER -> main-line JS->Rust | EXISTS separately, not wired by SYS1 (read-only hand-off command) | e2e/SUMMARY.md |
| LEARN: outside ingestion -> KNOWLEDGE | WORKING, log-linear +5 to +7 per doubling (T1), flat-ish on T2 | grow1, self2, clean1 |
| LEARN: self-made verified pieces -> KNOWLEDGE | WEAK/none: 0 new targets | comp1, arena2, self2 |
| LEARN: retrain picker/guide by expert iteration | MISSING on real code (picker lookup was a leak: pick2) | pick2 |
| LEARN: ratchet | proposal; strict rule rolls back 10 of 12 rounds (false friends) | self2 |
| KNOWLEDGE -> intent from taste | MISSING | x3, tx1-3, model2 |

## 4. Honest scope of the SYS1 build
- World: the stored-output world of grow1 (each piece = hashed answers on 631 query inputs + unseen test inputs). The "hidden target" is a held-out real function; the simulated human answers from it. The final judge = target's answers on unseen test inputs (>=99% / >=95% on informative ones). This is the same judge as grow1, so numbers are comparable (twin+vote 39.2%, oracle 45.8% T1).
- Everything that is a stub says so in the trace ("STUB: ...").
