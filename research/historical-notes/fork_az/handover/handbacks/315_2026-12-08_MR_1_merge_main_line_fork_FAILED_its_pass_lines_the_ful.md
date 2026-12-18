time: 2026-12-08T01:34:56.413Z
source: agent-a6b20502af7b0de7a.jsonl
(helper output, saved verbatim; not owner text)

MR-1 (merge main line + fork) FAILED its pass lines; the full report is in C:\Users\ilver\Desktop\AI\fork_az\guided\mr1\REPORT.md and the lines I wrote before running are in PASS_LINES.md. The breaker and edge battery do not make the recordings meaningfully stronger. They did find one new real port bug.

**Run:** 170 of 181 functions, 905 JS mutants (6 per function, planter kinds plus bool_flip, ret_undef, drop_stmt, incdec). Everything ran under node --permission (no writes, no child process, cleared env, network blocked). I did not touch e2e/, cp1/, pv4/ or Lean. My processes are stopped.

| view | mutants | recordings (a) kill | missed by (a) | breaker+edge kill of missed | (d) minus (a) | control kill of missed |
|---|---|---|---|---|---|---|
| after "equivalent" removal | 776 | 96.1% | 30 | 21 (70.0%) | +2.7 pts | 12 (40.0%) |
| raw, nothing removed | 905 | 82.4% | 159 | 21 (13.2%) | +2.3 pts | 12 (7.5%) |

- **P1 (breaker+edge kill >= 25% of missed):** not passed. The 70% after removal is circular, because a mutant counts as equivalent only if the new inputs failed to kill it. I hand-checked 30 of the 129 removed mutants and only about 5 are truly equivalent. About 4 are infinite loops that replay skips, 5 are leb128 functions my loader cannot replay, and about 16 are real gaps no input set reached. The true figure is near the raw 13.2%.
- **P2 (adds >= 5 points):** fail. +2.7 after removal, +2.3 raw. The replay-only group alone gets +4.2 after removal and +3.3 raw, also under 5.
- **P3 (control kills less than half):** fail. Control killed 12 of the mutants the recordings miss and breaker+edge killed 21, so control is 57% of them.
- **Replay-only group:** the graph holds 80 exact-not-PROVEN functions, not 66. The 66 is 133 exact minus 67 PROVEN, and some PROVEN ones are not exact. I ran 78 of the 80.

**Original replays on the new inputs (Rust crates against the real JS):**
- **Dynamic crate:** 146 functions, 318,592 cases, 1 mismatch.
- **Typed crates:** 96 functions, 68,399 cases, 0 mismatches. My first typed pass gave 15 false failures, all DECODE errors from the old typed decoder, and they vanished with the e2e judge_extra decoder.
- **Of the 133 exact functions:** none change to not-exact.
- **The one real new bug:** jsesc hexadecimal on input [9007199254740994, undefined]. JS gives "20000000000002" (checked in node), the dynamic Rust gives "20000000000000", so the number-to-hex conversion loses the low digits above 2^53. That function was "unresolved" in the dynamic replay, so it is not in the 133, and its typed version passes. Official counts do not change.

**Limits that make this a weak test (all in the report):**
- **Budget cut:** the machine sat at 100% load, so I cut the budget three times. Breaker averaged 1,274 inputs per function, not 50,000, and was 1.2 s CPU, not 6 s. Edge battery averaged 871. There were 6 mutants per function, not 12. A full-budget run might kill more; I did not test it.
- **Hang-flagged mutants:** 28 of the 159 recording-missed mutants have a hang flag, and replay skips hangs, so they count as survivors.
- **Not covered:** the exact prover cannot take JS mutants, so I did not use it. Inputs containing functions are dropped. Eight functions are excluded because the original already differs from its own recording in my loader (leb128 x6, shell-quote getVar and module.exports). Two shell-quote functions (matchAll, expandAnsiC) hung on a state-dependent loop and were not measured, and 1 of the 181 is not covered because same-name functions share an output file.
