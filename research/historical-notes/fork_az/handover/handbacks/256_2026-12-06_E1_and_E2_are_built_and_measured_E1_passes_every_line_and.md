time: 2026-12-06T20:54:06.043Z
source: agent-a8c15091f3dafb0ba.jsonl
(helper output, saved verbatim; not owner text)

E1 and E2 are built and measured. E1 passes every line, and the E2 world and judge pass. The sense test fails as written: with the size-7 budget I fixed beforehand, neither generator meets both the 95% agreement line and the 10% sensible line.

Everything is in C:\Users\ilver\Desktop\AI\fork_az\work\. REPORT.md has the pass-line table, PASS_LINES.md was written before measuring, and progress.md is a short log. Code: numeng.c, boolenum.c, sense.c, check_bool.py, check_sense.py, lwcheck.mjs. I did not touch e2e/, pv4/ or the Lean kernel, and lw1/mg2 were only read. Output is 16 MB.

**E1 engine (C, gcc -O3, size-indexed, behaviour dedupe)**
- **Speed:** number world (int8 wrap, 32 inputs) runs 13.6M evals/s to size 11 and 15.1M/s to size 12. The int32 variant runs 5.7M/s. All PASS (line was ≥5M).
- **Duplicates at size 11:** 82.05% dropped (438,170 new of 2,441,030 candidates). PASS (line was ≥80%).
- **Reproducible:** two runs and a -O0 build give the same checksum. The boolean dump is byte-identical across runs. A commutative-pruned run stores the same set. PASS.
- **Boolean world:** 20.6M evals/s to size 12. PASS.
- **Exact lw1 cross-check:** the number-world programs (1000, sizes 5-11) and boolean-world functions (1000) were lifted from JS and run in lw1. 0 disagreements. PASS.
- **Caveat:** speed was measured on short runs (under 1 s, one thread, Idle priority).
- **Difference from R5:** my int32 replica finds 272,784 new behaviours at size 11, not R5's 377k, because the language details differ.

**E2 boolean world (6 variables, one u64 per function)**
- **Exhaustive:** bottom-up search finds the shortest program for all 27,234 functions of min size ≤ 8. PASS.
- **Independent check:** a separate Python dedupe search gives equal per-size counts for sizes 1-10, and the min-size map is equal for all 331,590 functions. Raw tree enumeration with no dedupe matches for sizes 1-6. On a 1000-function sample, per-assignment Python evaluation equals the native word in all 1000. 0 mismatches. PASS.
- **Ladder (functions by minimal size):**

| Size | New functions |
|---|---|
| 1 | 8 |
| 2 | 6 |
| 3 | 45 |
| 4 | 105 |
| 5 | 420 |
| 6 | 1,620 |
| 7 | 4,505 |
| 8 | 20,525 |
| 9 | 54,738 |
| 10 | 249,618 |
| 11 | 663,834 |
| 12 | 2,932,476 |

  The world is rich, not trivial. Brute force at size ≤ 8 is only 27k functions, so hard tasks need sizes 11-14.

**Sense test (10,000 compositions per run)**
- **False "contradictory":** 0 in all 4 runs. Every 2-SAT model (3,607 to 4,847 per run) satisfies the direct semantics. PASS.
- **Run A (original generator, size ≤ 7 budget):** agreement 95.23% (barely passes), but only 6.71% sensible (fails the 10% line). It has 36% ill-typed and 33% contradictory.
- **Run B (generator tuned after seeing A):** 12.08% sensible (passes), but agreement 90.50% (fails). The misses are mostly "solver says unrealized at size ≤ 7, but a size-8 program exists".
- **Budget-8 runs (post-hoc, labelled as such):** 100% agreement, which is trivial because both paths then search the same set. Sensible is 8.0% for A and 15.1% for B.
- **Crude generator:** about one third of the "sensible" results are a single atom, not a real composition. With a combinator at the root, the sensible share is 4.5% (A), 8.2% (B) and 10.7% (B8).
- **Other checks:** the compiled fast path matched direct semantics on every composition (0 mismatches over 20,000). A third Python implementation matched the C brute force on 100 compositions. I looked at 30 examples by eye and they look right. The clash verdicts in the 6 contradictory ones I could not fully verify by eye. The exact 2-SAT result is not confirmed by a second solver.
- **S0 limit:** map, filter, fanout and inverse are rejected as ill-typed, so the type gate is only a syntax check in this world.

**Proposed fixes (untested as a pass)**
- Raise the fast budget to 8 or higher.
- Build compositions with at least one real combinator, no single atoms.
- Draw fewer clashing random rows.
