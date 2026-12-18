time: 2026-12-10T11:18:19.497Z
source: agent-a217baeaa57bc4f56.jsonl
(helper output, saved verbatim; not owner text)

# SPLIT1 REPORT (2026-12-10, 09:54-12:25). Short, plain words.
REPORT.md was refused (sub-agents may not write report files), so this hand-back is the full report. Folder: C:\Users\ilver\Desktop\AI\fork_az\guided\split1\
- PASS_LINES.md (written first) and progress.md (3 checkpoints + final).
- Code: split.cpp, growth.cpp, plus BLUR1's core.h/synth.h copied for the X8 baseline. Nothing outside split1 was changed except one milestone line appended to MASTER.md section 6.
- Logs: main_u16r/x8r/u16l/u16b.log, abl.log, probe_f3.log, probe_beam.log, growth1.log, growth2.log (growth1_crashed.log is kept).
- Summaries: sum_logs.py, sum_diag.py.
- Nothing is still running. Disk C has 112 GB free.

**Question:** can an exact factor test against a library find how a big wish splits into parts?

**The test:** T = f(g(x)) for some f exactly when g(a) = g(b) always implies T(a) = T(b).

**Method ("factor-peel"):**
- Try every library function g. Keep those that pass and lose information (fewer distinct values).
- Take the ones that lose the most first, step, and repeat.
- Finish when the rest is one library function, or two (meet in the middle).
- Library = all behaviours with up to 3 operations (U16: 1,232; X8: 6,961 two-input + 1,203 one-input).

**Setup:**
- Worlds: U16 = one 16-bit input; X8 = two 8-bit inputs (BLUR1's world).
- Parts = random 3-op pieces.
- Every final program is checked on all 65,536 inputs.
- 20 s per chain, 8 chains per row.

## One line
No. The factor test finds well which inputs a cut merges (its "kernel"), but not the cut itself. Two walls:
1. Parts that lose nothing (bijections, about half of random parts) are invisible to it.
2. About 15 different library functions merge exactly the same inputs (same kernel, different output values, called "labels" below). The test cannot tell them apart.

So split-finding still dies at 8 parts. 0 wrong programs anywhere.

## Main results (solved exactly / chains)
| family | 2 parts | 4 parts | 8 parts | 16 parts | 32 parts |
|---|---|---|---|---|---|
| U16 random parts, factor-peel | 8/8 | 6/8 | 0/8 | 0/8 | not run (generator did not finish in 19 min) |
| U16 random, flat end-only search (same chains) | 7/8 | 1/8 | 0/8 | - | - |
| X8 random, factor-peel | 8/8 | 5/8 | 0/8 | 0/7 | not run (generator did not finish in 11 min) |
| X8 random, BLUR1 blur flat (same chains) | 8/8 | 0/8 | 0/8 | - | - |
| U16 lossy-only parts (best case) | 8/8 | 6/8 | 2/8 | 2/8 | not run |
| U16 bijection-only parts (worst case, predicted) | 8/8 | 1/8 | 0/8 | - | - |
| split GIVEN (by construction) | 8/8 | 8/8 | 8/8 | 8/8 | - |

- BLUR1 on its own chains got 10/10, 6/10, 3/10.
- Most failures end within 1-6 s: the search runs out of options, not out of time.
- When it works, it is fast: two 16-part lossy chains (48 ops) were solved exactly in 4.9 s and 6.3 s.

## Why it fails (looking at the real chain: what the test sees at each true cut)
| | U16 random | X8 random | U16 lossy-only |
|---|---|---|---|
| true steps | 240 | 240 | 176 |
| true part loses nothing (test blind) | 118 (49%) | 136 (57%) | 0 |
| library functions passing at a lossy cut (median) | 74 | 20 | 73 |
| distinct kernels among them (median) | 4 | 2 | 3 |
| true kernel is the coarsest passing | 94/122 | 82/104 | 114/176 |
| functions sharing exactly the true kernel (median / max) | 14.5 / 126 | 11 / 136 | 11.5 / 121 |
| cuts with only one such function (no label doubt) | 21/122 | 19/104 | 30/176 |

- The kernel part works: about 1,232 choices shrink to a few kernels, and the right one is usually ranked first.
- But a kernel does not fix the output values. One wrong label means the next true part is no longer in the library, and that branch dies.
- By construction (stated in the pass lines): on BLUR1's own chains, where each part re-reads x, the test is fully blind. The pair (g(x), x) never merges two different x, so every g passes. I did not measure a solve rate there.

## Ablations (lossy 4 / lossy 8 / random 4 / random 8)
| variant | l4 | l8 | r4 | r8 |
|---|---|---|---|---|
| most collisions first, beam 10 (default) | 6/8 | 3/8 | 6/8 | 0/8 |
| least collisions first | 3/8 | 1/8 | 3/8 | 0/8 |
| random order | 5/8 | 1/8 | 1/8 | 0/8 |
| beam 3 | 6/8 | 3/8 | 4/8 | 0/8 |
| one function per kernel | 6/8 | 0/8 | 4/8 | 0/8 |
| + 2-part steps through small bijections | 6/8 | 1/8 | 7/8 | 0/8 |
| + search on the leftover (6 x 2 s) | 6/8 | 2/8 | 6/8 | 0/8 |
| beam 200, 60 s | 6/8 | 2/8 | - | 0/8 |

The brief's "most collisions first" is the best order. More search does not help.

## Growth (U16 curriculum)
- Hidden pool: 16 parts of 4-5 ops, none in the start library.
- Training: 1-, 2- and 3-part chains from the pool. A part found by search inside a solved, all-input-checked task is added to the library.
- Held-out: 8 chains of 3 parts + 8 of 5 parts, never trained on.

| round | seed 1: learned / held-out solved (of 16) | seed 2: learned / solved |
|---|---|---|
| 0 | 0 / 0 | 0 / 1 |
| 1 | 6 / 3 | 4 / 2 |
| 2 | 8 / 4 | 5 / 2 |
| 3-6 | 8 / 4 | 5 / 2-3 |
| leak check (held-out's own parts switched off) | 0 | 1 |
| control (same number of random 4-5-op behaviours) | 0 | 1 |
| ceiling (all 16 pool parts given) | 8 | 8 |

- Time per solved held-out task did not fall: 5.6-6.2 s and 3.9-6.2 s. The library grew only 0.4-0.6%.
- Learning stops after round 2.
- Even with perfect learning (ceiling), only 8 of 16 are solved. The split method is the limit, not the learning.
- By construction: held-out chains share the pool with training, so learned parts helping is expected.

## Verdicts
| line | result | verdict |
|---|---|---|
| P1: >= 80% at 4 parts AND >= 50% at 8 | 75%, 0% | FAIL |
| P1 big: >= 50% at 16/32, linear time | 0/8 at 16; 32 not generated | FAIL |
| P2: >= 2x flat at 8 parts | 0 vs 0 | FAIL (at 4 parts better: 6/8 vs 1/8 U16, 5/8 vs 0/8 X8) |
| P3: families kept separate | lossy best, bijective dies at 4, X8 like U16 | reported |
| P4: ranking | most collisions best | PASS (comparison) |
| P5a: held-out rises, ends >= 20 points over control | seed 1 +25, seed 2 +13, both seeds +19 | FAIL (seed 1 alone passes) |
| P5b: time falls | flat | FAIL |
| P5c: leak check | drops to 0 and 1 of 16 | done |
| P6: 0 wrong | 0 wrong everywhere | PASS |

## Honest limits and mistakes
- Tiny worlds, random 3-op parts. Nothing says this carries to real code. 8 chains per row is a small sample.
- The "irreducible" filter is weak: no neighbour pair, and not the whole chain, may equal a <= 3-op function. Some found programs are shorter than nominal (e.g. 5 ops for a nominal 12).
- The flat baseline hits its 4M-entry cap after about 10-14 s.
- 32-part chains could not be generated under the filters; I stopped those generators. There are no 32-part numbers.
- My split-GIVEN lookup is slow at 16 parts (20-50 s, a plain scan). It is by construction anyway.
- Bug 1 (fixed): BLUR1's blur crashed when linked into my program (AVX alignment under MinGW). Fixed with -Wa,-muse-unaligned-vector-move. No result came from the crashing build.
- Bug 2 (fixed): the growth run crashed out of memory. My checker built one big tree, which blows up when parts use the previous value twice. The checker now runs the parts one after another on all inputs. Growth was rerun from scratch; rounds 0-4 of the crashed run match the rerun. The main-grid runs used the old checker, but none of them hit the blow-up, and every solve was checked on all inputs.

## What this means (proposals, untested)
1. Keep the factor test as a KERNEL finder. It shows where information is lost, usually at the right place.
2. The missing pieces are the labels and the parts that lose nothing. Outside information supplies exactly these: recorded intermediate values (BLUR1 traces), names/types of intermediate values, or contracts. A kernel plus one recorded value per merged group would fix the labels.
3. Split-finding from end behaviour alone is still unsolved in these worlds. Big programs fast still need given structure, as BLUR1 found.
