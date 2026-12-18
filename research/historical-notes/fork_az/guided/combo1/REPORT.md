time: 2026-12-10T12:31:23.442Z
source: agent-a3145686d8edc7f9b.jsonl
(helper output, saved verbatim; not owner text)

# COMBO1: final report (2026-12-10, 12:18 to 13:32)

The tool would not let me write REPORT.md, so the full report is here. Please save it as `fork_az/guided/combo1/REPORT.md`. I added the milestone line to `fork_az/MASTER.md` section 6 and the final checkpoint to `progress.md`. Nothing is still running.

The pass lines were written before any results: `PASS_LINES.md` (v1 at 12:26, addendum v2 at 12:40, addendum v3 at 13:21, each before its own runs). Everything used PLAY1's 86 held-out tasks, proof set, scalar judge and 200k budget. Nothing outside `combo1/` was changed; PLAY1's plain cache was only read.

## One line
- **Dreaming did not clearly beat PLAY1.** The goal-directed version solved 51 and 48 of 86 at the last round (PLAY1 best: 49). It stayed flat over 6 rounds.
- **Fast leftover helps.** It adds +2 to +8 tasks over the join alone. It is the only one of the four pieces that pays.
- **Surprise:** a library of plain random small programs beat every played library. This started as a control and was then tested on its own, after seeing the other results.
  - Over 6 rounds it grew 48 -> 55 (seed 0) and 49 -> 55 (seed 1).
  - The slope is above 0 in both seeds.
  - The growth is log-shaped, not exponential.
- 0 wrong answers anywhere. 0 test fingerprints in any library.

## What was built (`combo1/`)
- **`cslp.c`:** FAST1's straight-line engine (`fslp.c`) plus 3 ops: shl, shr, mul.
- **`combo.py`, four finders.** Lookups and search nodes count 1 each. Work that is not nodes (the C engine, ranking, scans) is charged as CPU time x 73,697 nodes/s, the measured plain-search speed.
  - **J1:** PLAY1's archive join: T = part xor/add/sub plain node.
  - **J12:** J1 plus a pair table (part op part). This is the two-step join.
  - **FL (fast leftover):** the C engine searches T = small program over {x, y, 1, W, M, part}.
  - **KL (kernel + label):** factor test on the target, then every same-kernel part is tried as the input of a small search.
- **Arms:** PLAIN, J1, J12, J1FL, J1KL, ALL (J12 100k + FL 60k + KL 40k).
- **`rounds.py`:** 6 rounds, equal play CPU (30 s per round), 2 seeds. Play modes:
  - GOAL: dreaming about the unsolved targets.
  - GOAL2: dreamt parts are tagged to their wish and tried first.
  - NONOV and NOV: PLAY1's random play and novelty play.
  - GSHUF and GSHUF2: dreaming about shuffled targets (control).
  - RLIB (post hoc): 15k random programs added per round.

## Main table: ALL arm, solved of 86 per round (rounds 0 to 5)
| run | by round | library size | slope r1-5 [95%] | best fit |
|---|---|---|---|---|
| GOAL s0 | 48 49 49 48 48 51 | 15k -> 63k | +0.30 [-1.0, 1.6] | exponential (noise) |
| GOAL s1 | 49 50 51 48 48 48 | 15k -> 62k | -0.70 [-1.7, 0.3] | linear |
| GOAL2 s0 | 48 48 47 48 48 48 | -> 47k | +0.1, interval contains 0 | linear |
| GOAL2 s1 | 49 51 49 49 50 50 | -> 55k | -0.1, interval contains 0 | log |
| GSHUF s0, GSHUF2 s0 | 48 in every round | | 0 | - |
| NONOV s0 | 48 48 48 49 48 48 | -> 89k | 0 | log |
| NONOV s1 | 49 48 48 48 47 47 | -> 89k | -0.3 | log |
| NOV s0 | 48 48 48 49 49 50 | -> 89k | +0.50 [0.18, 0.82] | exponential |
| RLIB s0 (post hoc) | 48 50 53 53 55 55 | -> 90k | +1.20 [0.30, 2.10] | log |
| RLIB s1 (post hoc) | 49 52 52 54 54 55 | -> 90k | +0.80 [0.28, 1.32] | log |

- Round 0 is the same 15k novelty library for every run.
- Cumulative CPU per solve rises in every run: from 1.8 s to 12-14 s (RLIB: 9.3 s).
- Wall time to solve all 86 tasks: about 66-75 s (about 0.8 s per task).

## Ablations at the last round (solved of 86)
| run | J1 | J12 | J1FL | J1KL | ALL |
|---|---|---|---|---|---|
| GOAL s0 | 50 | 50 | 52 | 50 | 51 |
| GOAL s1 | 44 | 44 | 50 | 44 | 48 |
| NONOV s0 / s1 | 44 / 44 | 45 / 45 | 49 / 49 | 44 / 44 | 48 / 47 |
| RLIB s0 / s1 | 53 / 51 | 53 / 51 | 55 / 56 | 54 / 51 | 55 / 55 |

- **FL:** J1FL - J1 = +2 to +8. The 95% interval is above 0 in 9 of 10 runs.
- **J12:** +0 to +1. The pair table costs about 12k nodes.
- **KL:** +0 (once +1). It finds passing kernels on only a few tasks; most tasks are not "a function of one lossy part".
- ALL is often 1-3 below J1FL, because the fixed split gives FL only 60k instead of 80k.

## Comparing play modes (ALL arm, last round, paired, 95% bootstrap)
- GOAL - NONOV: +3 [0, 7] in seed 0, +1 [-2, 5] in seed 1.
- GOAL - GSHUF: +3 [0, 7]. GOAL - NOV: +1.
- RLIB - NONOV: +7 [2, 13] in seed 0, +8 [3, 14] in seed 1.
- RANDLIB control (56k random programs, built once): ALL 53.
- RLIB's gain over round 0 (seed 0) is split: 4 named tasks (abs, absdu, avgc, clearrun) and 3 random ones.
- Caveat, partly by construction: the random held-out tasks come from the same random-program generator that RLIB uses.

## Pass lines
| line | result | verdict |
|---|---|---|
| P1: ALL (GOAL, last round) >= 55 in both seeds | 51, 48 | FAIL. RLIB reaches 55, 55, but that arm was chosen after seeing results, not declared. |
| P2: a piece helps (>= +2 over J1 in both seeds) | FL +2/+6, J12 +0/+0, KL +0/+0 | FL PASS; J12 FAIL; KL FAIL |
| P3: rounds rise, and GOAL beats NONOV and GSHUF by >= 3 | GOAL slopes include 0; GOAL - NONOV +3/+1; GOAL - GSHUF +3 | FAIL (GOAL2 also FAIL). RLIB's slope is above 0 in both seeds (post hoc). |
| P4: faster than linear | CPU per solve rises everywhere; exponential never wins together with falling CPU | FAIL |
| P5: aid index rises | 0.284 -> 0.280 (s0), 0.269 -> 0.281 (s1) | FAIL (falls in seed 0) |
| P6: 0 wrong | every claimed solution passed the proof set and the scalar judge, in all runs and all arms | PASS |
| P7: no leak | 0 held-out fingerprints in every library | PASS |

## Hard leftovers (10x budget: plain 1M + FL 600k + KL 400k; libraries R0 and RLIB s0)
- **rev:** not solved at 10x. It was solved once in a normal run (NOV s0, round 5): rev = A86317 + M, where the stored part equals rev + 1. Checked.
- **pow, isqrt, min, max, cmp, sdiv2:** not solved.
- **addovf:** solved at 10x with the RLIB library by J12 at 171k nodes: `(xor A31819 (ltu (not y) y))`. It is not inside the normal ALL split (J12 gets only 100k there).
- **clearrun:** solved.
  - FL at 10x on R0: `(and x (sub x A6396))`.
  - In normal runs: GOAL s1 rounds 2-5, RANDLIB and RLIB, e.g. `(xor A67631 x)`.
- **absdu (normal):** solved by RLIB (J12).
- **absdu without a compare op:** not found by the system.
  - The libraries keep only the cheapest program for each behaviour, so the borrow bit is stored as `(ltu x y)` and an ltu-free version is never stored.
  - With the textbook borrow piece b HANDED IN (by construction), the C engine composes absdu in 4 more ops in 0.6 s: `(mul (sub x y) (sub (xor 1 b) b))`.
  - That program is 22 ops in total and passes the proof set and the judge.
- **Other new solves of tasks PLAY1 never solved:**
  - FL: rnd99_5, rnd99_27, rnd99_28.
  - J12: ltmask (GOAL s0, round 1 only).
  - RLIB / RANDLIB: rnd99_0, rnd99_9, rnd99_11, rnd99_29 (by KL), rnd99_39.

## What this means
1. The fast leftover is the combination that pays: FAST1's engine finishes T = small(part) for any op, not only for xor/add/sub.
2. At equal CPU, dreaming about the targets did not beat random play. It kept parts that look like T (bits agree, the remainder is simple), and those are not the parts the tasks need.
3. Many small, ordinary parts (random 1-7 op programs) help more than rare or target-shaped ones. This agrees with PLAY1, where almost all useful parts were cheap round-0 ones.
4. The solve count rises with a growing random library, but slowly (log), and CPU per solve rises. This is lookup growth, not compounding.

## What is by construction, and honest notes
- PLAIN is constant (33). Every arm contains plain. A test task cannot be a single stored part (forbidden).
- GOAL and GOAL2 play see the unsolved test targets. That is test-time search, given the same play CPU as the controls.
- FL and the other non-node work are charged by CPU time. The Windows CPU clock moves in 15.6 ms steps (about 1,150 nodes), and machine load changes the charge. This is why some arms move by 1-3 between rounds with no change to the library.
- The RLIB question (v3) and the libraries used for the hard leftovers were chosen after seeing the v1/v2 results. This is declared in addendum v3.
- Round 0 play is deterministic, so both seeds start from the same library. They differ only from round 1.
- **Deviations:**
  - Short analysis and test processes (seconds each) sometimes ran as a 3rd process.
  - The FL plan was widened once after an 8-task smoke test of the code, before any full run. This is declared in the pass lines.
  - `hard.py` skipped the J12 step for absdu without a compare op, because the shared plain prefix contains ltu.

## Files (`fork_az/guided/combo1/`)
- Plans and notes: `PASS_LINES.md`, `progress.md`, `analysis.txt` (all tables).
- Code: `combo.py`, `rounds.py`, `analyze.py`, `hard.py`, `cslp.c`, `cslp.dll`, `rate.py`, plus copies of PLAY1's `lang.py`, `enumer.py`, `play.py`, `tasks.py`, `ref_tasks.py`.
- Outputs:
  - `out_R0_s0/`, `out_R0_s1/`
  - `out_GOAL_s*/`, `out_GOAL2_s*/`, `out_GSHUF_s0/`, `out_GSHUF2_s0/`, `out_NONOV_s*/`, `out_NOV_s0/`, `out_RLIB_s*/`
  - `out_RANDLIB_GOAL_s0/`
  - `hard.out`, `hard.pkl`, `hard_rlib.pkl`
- Disk C has 110 GB free.

