time: 2026-12-10T09:04:47.100Z
source: agent-ac123bc6a3b08ca19.jsonl
(helper output, saved verbatim; not owner text)

AUTO1 final report. Full text with tables is in fork_az/guided/auto1/REPORT.md. Other files in that folder: progress.md, results.md, results_nc.md, runs/ and runs_fix/. A line was appended to MASTER.md.

**One line:** The loop runs 12 rounds, 2 seeds and 9 arms with 0 wrong programs accepted, after I fixed a bug of mine. The teacher takes the solver from 6 to 23 base families. The large counts (about 111 families) are mostly compositions, so reuse and growth are high by construction. On families that are not compositions, the library does not compound.

**Bug found and fixed.** Item tables were cached by Python id(), and ids get reused. Later runs in one process read stale tables, which caused false accepts, false rejects and false "wrong" audit flags. I fixed it with a unique item serial and threw away all earlier grid and speed-test results. Everything below was redone after the fix.

**Pass lines (written first):**
- **P1 (12 rounds, 0 wrong accepted): PASS.** 20 runs, all audits clean.
- **P2a (reuse of at least 30% in later rounds): PASS.** Main reaches 91% in rounds 7-12. That is by construction, because composite families are built from known ones.
- **P2b (cost per new family falls with library size): FAIL.** Library search work per composite rises by about 0.0009 per library item. On non-composed families, wall time per family rises with library size in the seed-1 stream (+0.33 s per item, interval [0.04, 0.67]) and is roughly flat or rising in the others.
- **P3 (lessons per round fall while solves per round do not): PASS but weak.** Lessons were 8 in rounds 1-6 and 6 in rounds 7-12, while solves were 37 and 74. The fall is mostly the 16-lesson menu running out.
- **P4 (teacher beats no-teacher and random by at least 2):** passes against random (58 families vs main's 111). It also passes against no-teacher with all classes posed (68). Against plain no-teacher it is not meaningful: 111 vs 108, because that arm composes integer families. Seeds 1 and 2 give identical numbers, so the interval is degenerate. The teacher's real value is on base families: 6 without a teacher, 23 with.
- **P5 (found cost at or below textbook on at least 70% of families): PASS.** 22 of 23. Only prefixmin misses, at cost 3 vs 2. This needed a fix to the flat-program search, which had always returned programs one op longer than the shortest.

**Arms at round 12 (families solved, seeds 1 and 2):**

| Arm | s1 | s2 | Base solved |
|---|---|---|---|
| human_all (every lesson given at start, reference) | 133 | 132 | 23 |
| main | 111 | 111 | 23 |
| selfinst (self-generated instances) | 111 | 111 | 23 |
| nocegis | 111 | 111 | 23 |
| nofocus | 113 | 109 | 23 |
| noteacher | 108 | 108 | 6 |
| random | 73 | 43 | 23 |
| noteacher_open | 68 | 68 | 6 |
| nolib | 33 | 26 | 23 |

Seeds only change which compositions are drawn, so the two seeds are not independent evidence. Judge focus, counterexample feedback and self-generated instances gave no measurable gain on family counts. Only the library has a big effect.

**Control that separates reuse by construction (real wall and CPU seconds, 60 families per stream, seed library of 7 integer families):**

| Stream | Solved by library compose | Solved by transfer | Wall s per family, scratch only | Wall s per family with library | Speedup |
|---|---|---|---|---|---|
| Non-composed, seed 1 | 15% | 68% | 20.9 | 12.5 | x1.7 |
| Non-composed, seed 2 | 17% | 65% | 24.9 | 16.7 | x1.5 |
| Composed, seed 1 | 100% | 22% | 23.6 | 0.27 | x88 |
| Composed, seed 2 (35 of 60 done) | 100% | 11% | 26.0 | 0.27 | x95 |

- Transfer reuses step trees from library programs, plus one-edit changes, across all loop headers.
- Speed (the owner's concern): the x90 speedup on compositions is real, but it is what a composition means. On new families it is only x1.5-1.7.
- Transfer hit rate falls from 73% to 63% between the first and second half of the stream.
- Transfer programs are never cheaper than scratch programs, and are worse in about half of the cases where both exist.
- There is no exponential or compounding on non-composed families.
- The growth fit favours exponential (AICc 33 vs 44 linear), but only because the curriculum raises composition proposals ×1.5 when success is high. That is the proposal rate, not learning.
- Wall times are inflated by other jobs sharing the CPU; ratios within one run are fair.

**Failures diagnosed, with variations:**
- ntt first went unsolved because a probe cap truncated the teacher's search and the result was memoised as done. Fixed, and ntt now solves.
- prefixmin has no fix in the lesson menu (shift fills with 0, but min needs a different fill). A divide-and-conquer lesson solved it at cost 3. An edge-fill lesson is coded (env VAR2) but not run.
- Harder families:
  - gcd found 22 of 22 general programs with the umod lesson. Without it, nothing fit (0 spec-fitting programs in 1.55e6 candidates).
  - Sort by nested comparator network found 4 exact programs with the direction-aware compare-exchange lesson, and none without it.
  - Not done: fast exponentiation, binary search, merge sort by divide and conquer, sieve and matrix power. LOOP3 had no results to coordinate with.
- Judge calibration is weak evidence: 99.6% of spec-fitting candidates were already general, only 9 failures in 2126 candidates (AUC 0.998).

**Limits:**
- The aid index falls from 0.83 to 0.67, mostly by definition. Schema grammar, instances and the composition rule stay given.
- The library reuses whole programs only. The one exception is step-tree transfer, which was measured separately and not inside the main loop.
- Lists have no wide judge, only adversarial and random checks.
- Real code was not attempted.
- A fixed-rate composition run (NCOMP) is coded but not run.
- I stopped the speed-test seed 2 composition stream at 35 of 60 families.
