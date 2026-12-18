# SPLIT1 progress

## Checkpoint 1 (10:30)
- Folder fork_az/guided/split1. Copied BLUR1 core.h + synth.h (used only for the X8 flat baseline = BLUR1's blur search). Own code: split.cpp (factor-peel, chains, given, flat, true-path diagnostic), growth.cpp (curriculum).
- PASS_LINES.md written first (09:58).
- Library: all distinct behaviours with <= 3 ops. U16 unary: 1,232 (137 bijective). X8: 2-input 6,961, unary 8-bit 1,203.
- Bug fixed: BLUR1 blur crashed when linked into my program (AVX alignment under MinGW); fixed with -Wa,-muse-unaligned-vector-move. No result came from the crashing build.
- First look (small runs, not final): the factor test finds the right KERNEL (which inputs get merged) very well: on the true path the true cut is usually the coarsest passing kernel and only 1-16 distinct kernels pass. But 50-120 different library functions share that kernel (relabelings), and bijective parts lose nothing so the test cannot see them. Search dies on labels and bijective parts, not on kernels.
## Checkpoint 2 (10:55)
- U16 random chains, factor-peel: 2 parts 8/8, 4 parts 6/8, 8 parts 0/8, 16 parts 0/8; flat end-only 7/8, 1/7, 0/8. 32 parts: chain generator did not finish in 19 min (killed). 0 wrong.
- X8 random chains: 8/8, 5/8, 0/8, 0/7 (BLUR1 blur flat: 8/8, 0/8, 0/8). Failures end in < 1 s: search runs out of options (dead ends), not out of time.
- Ablation: most-collisions first is best (lossy 4: 6/8 vs 3/8 least, 5/8 random; lossy 8: 3/8 vs 1/8, 1/8). Beam 3 = beam 10. Kernel dedupe: no gain. Pair steps with small bijections: +1 at random 4, nothing at 8.
- Diagnostic: about half of random parts are bijections on the values they meet (invisible to the test).
- Running: probes (leftover search, beam over all ties), main grid continues (X8 32, lossy, bijective).
## Checkpoint 3 (11:40)
- Probes: leftover search (6 x 2 s) adds nothing (random 4: 6/8, 8: 0/8; lossy 4: 6/8, 8: 2/8). Beam 200 with 60 s: lossy 4 6/8, lossy 8 2/8, random 8 0/8. More search does not help: it is not a budget problem.
- True-path diagnostic (sum_diag.py): random U16 240 steps: 118 invisible (bijective); lossy steps: median 74 passing functions but only 4 kernels; true kernel coarsest in 94/122; median 14.5 functions share the true kernel (labels).
- Growth run 1 crashed (bad_alloc) in round 5: my verify built one tree by grafting, which blows up when parts use prev twice. Rounds 0-4 printed before the crash (held K3+K5 solved 0, 3, 4, 4, 4 of 16). Fixed: verify now runs the part programs one after another on all inputs. Growth restarted from scratch (growth1.log; crashed log kept as growth1_crashed.log). Main grid results were not affected (no run hit the blow-up; all verified).
- Earlier: run_main.sh (main grid) and run_abl.sh (ablations), 2 processes, BelowNormal.

## Final (12:25)
- Done. Growth seed 1: held-out 0,3,4,4,4,4,4 of 16; leak 0; control 0; ceiling 8. Seed 2: 1,2,2,2,3,3,3; leak 1; control 1; ceiling 8. REPORT.md write was refused for sub-agents; the full report is in the hand-back to main and in MASTER.md section 6 (one line).
