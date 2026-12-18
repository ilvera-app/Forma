# BM1: real hard-task benchmark (2026-11-28)
2,058 items, 5 families, split by source (repo / generator / Mathlib module). `grade.py --check` PASS (re-run by main). Exact graders, controls pass.

| family | test n | best existing system on test | trivial |
|---|---|---|---|
| T1 translate JS->Rust (44 repos, replay vs real JS) | 114 | lw1+printer 0.25 (dev 0.39), TESTED | 0 |
| T2 examples -> program | 184 | tl1 0.83 / dx1 0.81 (recorded; dev only 0.33-0.43, test likely in-distribution) | 0.01 |
| T3 same or not + counterexample | 128 | none of ours; random testing 0.92 | 0.50 |
| T4 find the bug input (planted mutants, real repos) | 66 | none of ours | 0.50 |
| T5 Lean goal -> Mathlib lemma | 129 | none of ours; name overlap 0.15 | 0-0.12 |

Caveats: T3 mostly solvable by fuzzing (hard part = trap family); T4 uses planted bugs, not the 19 in1 bugs; T2 has only 5 generator families.
Files: PASS_LINES.md, BASELINES.md, grade.py, tasks/t1..t5.
