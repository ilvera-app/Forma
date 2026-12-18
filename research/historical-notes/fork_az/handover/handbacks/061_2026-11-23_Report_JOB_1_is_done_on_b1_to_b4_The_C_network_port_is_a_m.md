time: 2026-11-23T21:38:12.552Z
source: agent-a4de74642ce07be26.jsonl
(helper output, saved verbatim; not owner text)

Report: JOB 1 is done on b1 to b4. The C network port is a microbenchmark only. I did not reach 2 hours and only one JOB 2 idea was measured, so there is little new on fewer checks per program.

**JOB 1: full fail-fast check** (all 40 programs per bucket, MS=1e8)
- Base 1500 was really run on all four buckets. The 400 and tiered numbers are derived from per-call check counts, because the search order is fixed and the budget only cuts it.
- I validated the derivation with a real 400 run on b3. It built 8, the same as derived, in 130 s against 164 s derived. Wall times below are estimated sums.

| Bucket | Base 1500 | 400 | Tiered |
|---|---|---|---|
| b1 (size 3-11) | 26/40 built, WRONG 0, 478 s | 26/40, 139 s | 40: 26/40, 23 s |
| b2 (size 12-25) | 14/40, WRONG 0, 620 s | 14/40, 191 s | 320: 14/40, 160 s |
| b3 (size 26-40) | 10/40, WRONG 0, 566 s | 8/40, WRONG 0, 164 s | not run (400 is already not safe here) |
| b4 (size 41-60) | 5/40, WRONG 0, 584 s | 4/40, 163 s | not run |

Programs built by base but not by 400:
- **b3_test_13-25**, size 27: needed 791 checks (one call, 791 total).
- **b3_test_15-24**, size 29: needed 1333 checks in one call, 2179 total.
- **b4_f_h2-27**, size 56: needed 1442 checks in one call, 1493 total.

Budgets that are safe on these 40 programs per bucket:
- **b1:** 40 is safe. Every built program needed 22 checks or fewer.
- **b2:** 320 is safe. The most any built program needed was 281.
- **size 26 and up:** 400 is not safe.
- **b3 and b4:** every program that still builds at 400 needed 126 checks or fewer, apart from the lost ones above.
- **Tiering by size:** the solver does not know the hidden program size, so a size-tiered budget needs a proxy.

**One-shot (top-1 chain with no search)**
- Base already does this: its first stage is k=1.
- Built at k=1: 21 of 26 in b1, 9 of 14 in b2, 2 of 10 in b3. The rest needed k=2 or k=4.
- The cost is in failures, which burn the full budget.

**C hot path** (`toyworld/innovspeed/cbench/`; `fwd.c` is the C code, `ref.ts` the reference that writes `data.bin`)
- The whole 4-layer forward pass is ported to C, built with gcc and `-ffp-contract=off`, with double product and add then a float32 round, in the same order as JS.
- Output is bit-identical: 0 of 9600 floats differ.
- Speed on 16-row forwards: JS 766/s, C -O2 1442/s (1.9x), C -O3 -march=native 3297/s (4.3x).
- It is not wired into the solver. That needs a child process or native addon, so there is no end-to-end number.
- Rough estimate from the round-1 profile (about 60% of time in the network): about 1.4x overall at 1.9x, about 1.85x at 4.3x. The row and wish caches already skip many passes, so the real gain may be lower.

**JOB 2 ideas**
- **Cross-program cache of sub-wish answers by exact fingerprint: dropped.** I logged every search-solved sub-wish in b1 (65) and b2 (231). None appeared in two programs, because wishes carry each program's own example values.
- **Cheap sub-wishes first, capped scored candidates and WebAssembly layer 3: not tried.**

**Honest total:** tuning gives about 4x to 20x on b1 and b2 by failing fast, with no loss on those two. On size 26 and up it loses programs. Solved-program speed improves only about 1.2x (batching) plus perhaps 1.4 to 1.85x from C. The 10,000x gap still needs far fewer checks per program, not faster checks.

**Process notes**
- Another helper killed node processes during my b3 run around 22:10-22:20 (the main session said this had happened). I re-ran b3 and b4 completely.
- `run.ts` now also records per-call check counts and writes its results file after each program, so a killed run keeps its partial results.
- `gen.ts` has a KEYLOG hook guarded by an environment variable (backup in `gen_keylog_backup.ts.txt`).
- I never edited other folders.

Files are in `C:\Users\ilver\Desktop\AI\toyworld\innovspeed\`:
- `LOG.md`
- `derive.cjs`
- `results/baseFB1500_b1_*.jsonl` through `baseFB1500_b4_*.jsonl`
- `cbench/`
