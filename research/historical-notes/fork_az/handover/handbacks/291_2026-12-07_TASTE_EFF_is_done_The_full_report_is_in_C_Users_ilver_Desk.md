time: 2026-12-07T20:05:05.774Z
source: agent-abf28e9bebd782131.jsonl
(helper output, saved verbatim; not owner text)

TASTE-EFF is done. The full report is in C:\Users\ilver\Desktop\AI\fork_az\guided\eff\REPORT.md, and the pass lines were written first in PASS_LINES.md. The short version follows.

**Verdict:** efficiency can be measured exactly enough to be a taste axis, but growth-class differences between real twins are rare. Plain speed gaps (2x or more) are common. The test of "more efficient asymptotically = what a reader calls better" could not be run as asked.

**What I built:** one sandboxed profiler with two modes. It ran under node --permission with no writes, no child processes, a cleared environment, no network and per-call time limits. It ran one process at a time at Idle priority.
- **Step counter:** deterministic, from a source rewrite. Its blind spots are regex backtracking, native code (JSON.parse, btoa) and for-in key collection.
- **Wall clock:** calibrated, with a bootstrap for confidence.
- **Classes:** constant, log, sqrt, linear (n log n merged on purpose), quadratic, cubic, exponential.
- **Exact boolean search:** in C, every circuit up to 7 gates.

**Profiler controls:**

| line | result |
|---|---|
| S1: constant dummies not classed higher | pass, 0 of 8 in both modes |
| S2: accuracy on 29 synthetic functions (I wrote 29, not 30) | pass with a caveat, below |
| S3: shuffled sizes | pass, class survives in 4.5% of shuffles on average (max 9%) |
| S4: determinism | pass, step counts identical 29/29 synthetic and 143/143 real; wall class same on two runs 28/29 synthetic and 139/143 real |
| S5: steps vs wall agree on real functions | pass, 125/139 = 90% |

- **S2 caveat:** the main mode scored 29/29 against my labels. One label was wrong, so it is 28/29 against measured truth: q_slice_loop (slice in a loop) is linear in V8, but my step counter prices slice as a copy.
- **Not fully blind:** I ran a pilot first, then tuned the harness and the 3-microsecond gate, and my declaring regex "wall mode only" in an_synth.py came after seeing the pilot.

**Real twins (how many contain different growth classes):**
- **Clean sets:** there are 13 clean twin sets, 38 functions and 45 pairs, identical on all 2,206 inputs (8 probe domains plus the pd edge battery). Of 171 pair-shape comparisons, 10 were flagged in 4 pairs. I read them all and none was real; they were counter blind spots or noise.
- **Refactor rewrites:** I took 80 random pairs of the 472 old/new pairs that were identical on 1,000 or more inputs. 42 could be profiled, and 285 pair-shapes were compared. 2 pairs were flagged and neither was real.
- **Loose auto-twins:** I took 40 random pairs from the 184 pd "clean" pairs, many of which are not really the same job. 9 pairs showed a class difference in both wall runs. 5 are real:
  - upperCaseFirst (constant) vs capitalize (linear, because it spreads the whole string).
  - normalizeSpace (quadratic on text with many spaces inside: 0.3 ms at n=512, 157 ms at n=8192) vs trimString (linear).
  - pathe extname vs path-browserify extname.
  - quote vs valibot _stringify (microseconds).
  - restoreObject vs assertWrap (not the same job).

  4 of the 9 are noise.
- **F2 hand check:** FAIL. Only 15 flagged pairs existed to check, and 5 were real, against a line of 16 of 20.
- **Plain answer:** 0 of 87 clean pairs differ in growth class, and about 4 real of 40 loose pairs do. Every real one needed an adversarial input shape.
- **Constant factors:** common. Of 154 pair-shapes above 20 microseconds, 45 have a gap of 2x or more in both wall runs, in 8 of 13 sets. 17 have 5x or more, and 4 have 10x or more (all native vs hand-written base64). Run-to-run noise reached 2.4x.

**Exact worlds:**
- **Boolean:** 20 classic functions on 3-4 variables, with cost axes (tree ops, depth, DAG ops).
  - **Checks:** all 22 front points were verified on all rows with 0 wrong. The textbook was covered 20/20 (B2 pass), but only at 7 gates; at 6 gates two functions were not covered.
  - **Cheaper than the textbook:** 14 of 20 are strictly cheaper than my textbook form. Many of my textbooks were naive, and the cheaper forms are known simplifications, so nothing new was found.
  - **Trade-offs:** only 2 of 20 (2-bit >=, and a?b:(c^d)) have a real multi-point front.
  - **Control:** classics have mean min tree size 4.2 versus 4.6 for random tables with the same number of ones. They are barely simpler than random.
- **Bit tricks:** 45 distinct programs from t2 and pe, judged with the pe masked-shift judge. 16 fail the judge (known shift and width artefacts), 23 equal a textbook, 5 are trade-offs (the min/max forms use a mul, and addovf has fewer ops but a higher weighted cost), 1 is worse, and 0 are strictly better. No new bit trick. My first script wrongly said "strictly better" for lowzero; I fixed it.

**Taste ruling (an assumption, not a result):**
- **Who ruled:** I ruled 45 hand-named pairs blind, from the code only. I am a model, not a human. The hashes are in rulings.sha. I also ruled a 20-pair loose sample, and all 20 were ties.
- **R2 line (FAIL, not testable):** only 3 pairs had both a real class difference and a blind ruling, and all 3 were ties, so 0/3 agree. The line needed 30.
- **Substitute test, not the asked one:** my rulings against plain speed. Among pairs with a gap of 2x or more, 15 of 18 agree and 3 are ties, with 0 disagreements. At a gap of 1.2x or more it is 23 agree, 1 disagree, 12 ties. This is biased, because I already know which libraries are fast.

**3 best next ideas:**
1. Use the axis (class, constant factor, worst input shape) with adversarial inputs (spaces inside text, long repeats, whole-string spread) as a bug-style probe. All real finds were of this kind.
2. Fix the counter blind spots so the deterministic number matches wall clock, then have the owner rule 30 real pairs to test the taste claim with a human.
3. Widen the boolean world to 5 variables and use (tree, depth, DAG) as an arena score. Only 2 of 20 classics have a real trade-off today.

**Drop this line if** a 100+ hand-named-set test still shows under 2% robust class differences, and human rulings on 30 speed-gap pairs agree with "faster is better" no better than a coin flip.

**Safety:**
- **Limits:** Idle priority, 1 process at a time, node heap cap 2 GB, and disk C stayed above 100 GB free. There were no downloads and no money was spent.
- **What I left alone:** I changed nothing in Ilvera OS, e2e/, pv4/, night*/, fork_az/work or the Lean kernel (all read only). My own processes are stopped.
- **One refused action:** an attempt to run a debug job outside the sandbox was refused by the permission system and was not retried.

Everything else (scripts, raw results, rulings files) is in C:\Users\ilver\Desktop\AI\fork_az\guided\eff\.
