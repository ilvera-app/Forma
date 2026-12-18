time: 2026-12-10T19:53:23.242Z
source: agent-af2f513d013c8eb12.jsonl
(helper output, saved verbatim; not owner text)

# SELF1 report (2026-12-10, 17:34 to 21:00). Plain words.
The tool would not let me write REPORT.md. The full report is here; please save it as `fork_az/guided/self1/REPORT.md`. Nothing of mine is still running. Disk C has 108 GB free. MASTER.md and progress.md are updated.

## One line
- **I built the full self-improving loop:** solve, check, store hindsight, pack blocks, train a neural guide, make its own tasks. 0 wrong answers anywhere.
- **It does NOT compound.** The pre-registered loop (v1) stayed flat: 30 -> 28 of 86 over 12 generations.
- **The best version (v3)** gets its tasks from a separate pool of real-like training tasks. It jumps 30 -> 38 in 2 generations, then stays flat or slips (final 34).
- **The learned guide is the part that really helps.** The learned blocks do not help: the loop without blocks is equal or better in every version.
- **Plain search with a bigger budget matches or beats every loop:** 36 with 10x the budget per task, 39 with 40x.

## What was built (`fork_az/guided/self1/`)
- **World:** the PLAY1/COMBO1 integer world.
  - Inputs x and y, at any width from 4 to 32.
  - Ops: not, neg, add, sub, mul, and, or, xor, shl, shr, ltu, plus 4 loop forms.
- **Held-out set:** the same 86 tasks as PLAY1/COMBO1 (46 named, 40 random deep).
  - Fixed before any training. Its hash `e68c486b...c8fd8c` is in PASS_LINES.md.
  - Held-out behaviours are forbidden in every store.
- **Search (`search.py`):** cost-ordered bottom-up search, Probe style.
  - Each part costs -log2 of its probability.
  - The budget counts primitive row-operations. A block pays for all its inner ops.
  - Held-out budget: 50k per task, the same in every generation.
- **One generation (`loop.py`):**
  1. EVAL: solve the held-out tasks at the fixed budget, with costs from the guide.
  2. WAKE: 500 own tasks, 40k each.
  3. HINDSIGHT: from each search, 3 extra found programs are stored as solved tasks for their own outputs.
  4. ABSTRACT (`abstract.py`): Stitch-like. It finds sub-programs with up to 2 holes that shrink the store most (MDL). A block is kept only if 3 or more tasks use it. No hand-written blocks.
  5. GUIDE (`guide.py`):
     - Input: property signatures of the task's inputs and outputs (46 relations x 4 width groups, plus bit statistics).
     - Model: a small MLP (PyTorch, CPU) that gives a probability for every part.
     - Training data: 50% solved tasks, 50% hindsight.
  6. CURRICULUM: dreams from the grammar, plus mutations and compositions of solved programs. A size knob aims at 20-60% success.
- **Versions:**
  - **v1:** as above. Pre-registered.
  - **v2 (post hoc):** v1 plus 3 changes:
    - Probe reweighting inside the search;
    - a learnability curriculum (sizes up to 16);
    - a label-bug fix.
  - **v3 (post hoc, your suggestion):** v1 plus the label fix. Tasks come from a TRAIN pool of 52 textbook integer functions (`trainpool.py`), separate from the 86, plus CodeIt-style mutations and compositions of their solutions.

## The curve (held-out solved of 86, budget 50k per task)
| run | gen 0 .. 11 | mean of last 3 |
|---|---|---|
| v1 full s0 | 30 33 31 33 33 34 31 32 32 31 32 28 | 30.3 |
| v1 full s1 | 30 33 32 31 30 33 30 31 32 31 32 30 | 31.0 |
| v1 noabs | 30 33 34 32 34 32 34 34 35 36 33 34 | 34.3 |
| v1 nocur | 30 31 35 37 36 35 35 37 35 34 34 34 | 34.0 |
| v1 noguide | 30 30 27 25 23 21 21 20 20 20 20 20 | 20.0 |
| v2 full | 35 33 31 29 34 29 33 30 33 28 30 32 | 30.0 |
| v2 noabs (stopped at gen 5) | 35 31 33 34 32 34 | 33.3 |
| v2 nocur (gen 5) | 35 35 36 34 35 32 | 33.7 |
| v2 noguide (gen 5) | 35 30 31 30 29 28 | 29.0 |
| v2 nohind (gen 6) | 35 28 29 31 29 28 28 | 28.3 |
| v3 real s0 | 30 34 38 38 37 39 35 36 37 33 34 34 | 33.7 |
| v3 real s1 | 30 33 37 35 38 37 37 37 34 37 33 33 | 34.3 |
| v3 realnoabs | 30 34 37 36 36 37 36 38 36 37 37 37 | 37.0 |
| v3 realnoguide | 30 30 27 27 26 24 24 24 23 23 23 23 | 23.0 |
| control F: plain search, 500k per task (10x) | 36 | |
| control F: plain search, 2M per task (40x) | 39 | |

- v2 starts at 35 because Probe reweighting alone adds +5 at gen 0.
- The full numbers are in `curve.csv`.
- The plot is `curve.png`. Top row: tasks solved. Bottom row: search work on the tasks solved at gen 0.

## Search work per solve
This is measured on the tasks solved at gen 0 (geometric mean).
- **Every guided run:** a one-time drop of 5-6x at generation 1 (951 -> 150-300).
- **After that:**
  - v1 full: flat to rising (x1.035 per generation).
  - v3 real: flat (x1.015 per generation).
  - v3 realnoabs: keeps falling slowly, x0.94 per generation (150 -> 71 over 10 generations). This is the only steady fall I saw.
- **Without the guide** (the noguide arms), work rises every generation: 951 -> 3,700-4,000.

## Pass lines
PASS_LINES.md was written before the runs. The v2 and v3 addenda were written before their own runs.

| line | v1 (pre-registered) | v2 (post hoc) | v3 (post hoc) |
|---|---|---|---|
| (a) held-out rises (last >= gen 0 + 3, and slope interval above 0) | FAIL. Last 28 (s0) and 30 (s1); slope -0.15 [-0.60, 0.30] | FAIL. 35 -> 32 | FAIL. Last 34 and 33 do reach 33, but the slopes are -0.01 [-0.44, 0.39] and +0.09 [-0.36, 0.51] |
| (b) full beats every ablation (mean of last 3) | FAIL. 30.3 loses to noabs 34.3 and nocur 34.0; beats noguide 20.0 | FAIL. 30.7 at gens 3-5 loses to noabs 33.3 and nocur 33.7; beats noguide 29.0 and nohind 29.3 | FAIL. 33.7 loses to realnoabs 37.0; beats realnoguide 23.0 |
| (c) growth shape | Flat. The exponential fit "wins" only because of the drop in the last generation. Not super-linear | Flat to falling | Saturating: a fast rise for 2 generations, then flat or slipping. Not super-linear |
| (d) 0 wrong | PASS | PASS | PASS |
| (e) guide beats FREQ and KNN on validation (>= 2/3 of generations) | PASS (11/11, both seeds) | PASS (8/11) | PASS (11/11 and 10/11) |
| vs control F (36 at 10x, 39 at 40x) | Loses | Loses | Peak 38-39 equals plain search at 40x; final 33-34 loses |

- **Post hoc, not a declared full arm:** v3 realnoabs would pass (a). Its last generation is 37 and its slope is +0.38 [0.10, 0.70]. Its shape is saturating, not compounding.
- **(d) details** (`audit.py`, `audit.txt`):
  - 14 runs, 163,563 stored programs: 0 row mismatches, 0 failures of the independent judge, 0 held-out leaks.
  - 4,395 held-out solutions over all generations. Every one passed the proof set and the scalar judge; 0 were rejected.
  - The proof set is all inputs at widths 4, 5, 6 and 8, plus 7,000 wide points.
  - v3 real s1 and v3 realnoguide were audited a few generations before they ended.

## Ablations: what each part did
- **GUIDE (neural, property signatures): the one part that clearly works.**
  - Without it, every version falls (20, 23, 29). With it, search work drops 5-6x at once.
  - On its own validation tasks it beats frequency and nearest-neighbour in every generation.
  - On held-out programs it is WORSE than nearest-neighbour (`diag_shift`):
    - v1: log2-likelihood per part -5.56 vs KNN -5.08;
    - v3: -5.43 vs KNN -5.08.
  - So it learns the system's own task world, and that is not the held-out world.
- **BLOCKS (abstraction): no help in any version.**
  - noabs is equal or better than full in v1, v2 and v3.
  - The blocks are shallow, for example `(add x $0)`, `(xor x $0)`, `(shr x $0)`, and loop-of-loop pieces.
  - The library grows to 60+ blocks, and each block widens the search.
  - On held-out (last generation): 14-25 solutions contain a block, but only 2-5 blocks are used by 3 or more held-out tasks.
- **CURRICULUM (own tasks):**
  - In v1, plain random tasks (nocur 34.0) beat the edge curriculum (30.3). This is partly by construction: the 40 random held-out tasks come from a similar random-program generator.
  - The v2 learnability curriculum did not help.
- **HINDSIGHT:** a small help. v2 without hindsight was lower (28.3 vs 30.7 at matched generations).
- **PROBE reweighting:** a one-time gain. +5 at gen 0 (35 vs 30), and +10 of 150 on self-made tasks.
- **REAL-LIKE TRAIN POOL (v3): the biggest single gain.**
  - +8 within 2 generations, against about +3 in v1.
  - Tasks gained: clearrun, eq, flp2, gray, ispow2, times7, rnd99_4, rnd99_6, rnd99_8.
  - Tasks lost: sign and popdiff, sometimes ctz, clz and carry. The guide makes loop parts expensive, so loop tasks get lost.
  - Caveat: I wrote the 52-task pool after seeing the v1 and v2 results. Some pool tasks share concepts with held-out tasks, for example borrow = -(x<y), topmask and half. That is what a train split is for, but the gain is not "from nothing".

## Examples (v3 real, gen 5, all verified)
- **times7:** `(K7 (K7 (K7 x)))` = x+x+x+x+x+x+x. It uses block K7 = `(add x (add x $0))`, learned from pool tasks like mul3.
- **gray:** `(K2 (K13 x))` = x xor (x>>1). Block K13 = `(shr x 1)` was learned from the pool task "half".
- **flp2:** `(K15 (dr.or (K13 x)))` = x and not(smear(x>>1)).
- **ispow2:** `(shr 1 (not (fb.sub x)))`. No block here: the guide made this loop cheap.

## What compounded and what did not
- **Did not compound:**
  - the held-out count (flat, or a 2-generation jump and then flat, in every version);
  - the library (more blocks, no gain);
  - the guide's transfer to held-out tasks.
- **One-time gains only:**
  - the guide (work divided by 5-6 at generation 1);
  - Probe (+5);
  - the real-like train pool (+8 within 2 generations).
- **One slow, steady gain:** in v3 realnoabs, search work per solve falls x0.94 per generation. That is too slow to matter, and the full loop does not show it.
- **Why, in plain words:**
  - The loop packs and learns its OWN imagination.
  - What it learns fits its own tasks very well; the guide wins there in every generation.
  - But it does not carry over to the held-out tasks.
  - More generations only add more of the same kind, so growth stops.
  - Real-like tasks help at once, but by a fixed amount, and that amount is used up within 2 generations.

## Honest notes and deviations
- **v2 and v3 are post hoc.** I designed them after seeing v1. This is declared in the PASS_LINES addenda.
- **v2 ablations stopped early:** at generation 5-6, to free CPU for v3. They are compared at matched generations.
- **Budget:** it counts primitive row-operations, and loop ops count as 1 even though they cost more CPU.
- **CPU:**
  - I used about 12 cores or fewer, at BelowNormal priority.
  - One reading showed the whole machine near 100% (my runs plus Chrome).
- **Download:** I installed matplotlib with pip (a released library) to draw the plot.
- **Calibration before PASS_LINES:** plain search at gen 0 solves 30/86 at 50k.
- **Bookkeeping:** progress.md once said 4,795 held-out solutions; the correct number is 4,395. The later line in progress.md corrects it.

## Files (`fork_az/guided/self1/`)
- Plans and logs: PASS_LINES.md, progress.md.
- Results: analysis.txt, curve.csv, curve.png, audit.txt, diag_shift_full_s0.txt, diag_shift_v3real_s0.txt, evalself_full_s0.out, ctlF_500k.out, ctlF_2M.out (plus their json), t_plain50k.out.
- Code:
  - Core: grammar.py, search.py (with Probe), abstract.py, guide.py, heldout.py, trainpool.py.
  - Loops: loop.py (v1), loop2.py (v2), loop3.py (v3).
  - Tools: analyze.py, audit.py, ctlF.py, diag_shift.py, eval_selfmade.py, t_plain.py, t_probe.py.
  - Copies: lang.py, tasks.py, ref_tasks.py.
- Runs: `runs/<arm>_s<seed>/` (log.txt, hist.pkl, state.pkl), and `runs/*.out`.

## Next steps (proposals, untested)
1. **Drop blocks, or keep only proven ones.** Keep a block only if it lowers search work on a held-out-like validation split. Here blocks only added branching.
2. **Train the guide on many real tasks.** The guide is the lever, and its problem is the gap between its own tasks and real tasks. Use real code from LIFT (functions with their contracts and traces), not self-made dreams. The 52-task pool gave +8 at once; a much bigger real pool is the clear next test.
3. **Keep plain search as a fixed share of the budget** (for example 30%). Then the guide cannot lose the loop tasks (sign, ctz, clz and popdiff were lost in most runs).
4. **Measure compounding by search work per solve** on a real-like validation stream, not by the solved count. That is the only place a slow, steady fall (x0.94 per generation) showed up.
