time: 2026-12-06T03:42:09.867Z
source: agent-af00ca87695a4cfcf.jsonl
(helper output, saved verbatim; not owner text)

N2-B is a FAIL: gluing memory pieces rebuilds about 31% of held-out functions from 20 examples, but plain finding gets 27%. Real building beyond finding is under 3%. Full report: C:\Users\ilver\Desktop\AI\night2\b\REPORT.md. Pass lines are in PASS_LINES.md in the same folder, written before any result.

**Setup.** Memory is 2,447 real npm functions (465 packages) that take one text input, indexed only by behaviour. There are 240 held-out targets from 150 libraries. For each target I removed its library, same-family and same-repo libraries, dependency-linked libraries, and near-copy source (about 35 functions per target). It counts as rebuilt if it agrees on at least 99% of about 1,400 unseen inputs and at least 95% of the interesting ones (not a throw, not the input, not the usual answer). Third-party code ran only under node --permission (no writes, no child processes, cleared environment, network modules blocked), and I deleted nothing.

**Results at k=20 (240 targets)**

| Method | Rebuilt |
|---|---|
| Identity or usual answer | 0% |
| Random chains (100,000 tries) | 25.0% |
| Nearest neighbour (best single piece) | 26.7% |
| Nearest neighbour with vote | 25.8% |
| Chains only | 27.9% |
| Vote with no program ("blend") | 27.1% |
| **BUILD** (chains, constant text before/after, "if piece says yes use A else B", fitting programs vote) | **31.2%** |
| Ceiling: any single memory piece that works | 32.1% |

With 10 and 5 examples (100 targets each), BUILD gets 33% and 31%, nearest neighbour 27% and 28%. The number of examples hardly matters.

**Pass lines**
- P1 (BUILD at least 15%): pass, 31.2%.
- P2 (BUILD at least 10 points above nearest neighbour): fail, +4.6 (+5.4 over the voting version).
- P3 (BUILD rebuilds at least 10% of what nearest neighbour misses): 10.2%, a bare pass. After a strict rerun that removed relatives of the target (done after I saw the results), it drops to 8.0%, a fail.
- P4 (BUILD at least 3x random): fail, 75 vs 60, only 1.25x. Random chains do well because many pieces act as "do nothing", so a random chain is often "twin plus nothing".
- P5 (hand check, at least 70% of build-only successes real): fail.

**Hand check of the 18 targets BUILD rebuilt and nearest neighbour did not**
- 3 are trivial text wrapping, such as "/"+x.
- 5 are plain finding (a twin or a vote of twins).
- 4 look like they used a close relative of the target (same author or helper); all 4 are lost in the strict rerun.
- 1 uses a copy of node's own path code.
- 6-7 are really built. Examples: isJSON as "does json3.parse throw", a jsonify.parse patch for number-looking input, an iconv canonicalizer as cramcase(to-constant-case(x)), and jsep getMaxKeyLen as size(lastKey(x)). Two are approximate (isFullWidth 99.6%, isPathValid 99.0%).

**Why it stops here.** Finding already gives 27% because npm has many twins (case converters, escapers, colour codes). For 117 of the 240 targets no program fit all 20 examples. For another 49 a program fit but was wrong on unseen inputs.

**Novelty.** None of this is new. Behaviour-sampling retrieval (Podgurski and Pierce 1993), test-driven code search, library sampling in Trio and Presyn, FrAngel and SyPet component synthesis, and observational-equivalence enumeration all exist. My own twists (throws/unchanged/truthy of any memory function as a gate, voting, the vote-with-no-program blend) added nothing. The web check was quick and does not prove absence.

**Limits**
- Only single-text-input, stateless functions.
- Slow functions were skipped per run, and ban lists were not saved between chunks, so some pieces were missing.
- 1-4 of about 2,400 functions changed behaviour during a run (state leak), and I did not remove them.
- The strict rerun and the hand check are mine, after the results.
- One run was killed from outside (exit 15) and restarted; finished results were kept.
- The machine was shared with other jobs.
- I once sent a stray `rm /tmp_err.js` that the safety check blocked; it ran nothing and deleted nothing.

**Next, untested.** Don't build more glue search. The gap is that for about two thirds of targets nothing in memory is close. First measure a memory growth curve (600, 1,200, then 2,400 pieces) to see whether the rebuilt rate rises. Then check whether a "repair the nearest piece" step helps on the targets where a piece is right on about 80% of inputs.

All files are in C:\Users\ilver\Desktop\AI\night2\b\: PASS_LINES.md, box.js (sandbox), search.js, run.py, select.py, score.py, hand.py, oracle.py, strict.py, funcs.jsonl, job.json, res.jsonl (main runs) and res_strict.jsonl.
