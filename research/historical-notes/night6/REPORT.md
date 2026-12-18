# N6 round 2: wild ideas + 1 quick test (2026-12-06)

## Short answer
- 12 new ideas written (IDEAS.md). All are proposals.
- Web check (1 search): "code -> behaviour / run traces" is already known at big-LLM scale (TRACED, CodeExecutor, Meta CWM). So not new to the world. Only our small CPU version is untested.
- I picked 2 tests: T1 "predict a behaviour profile from code, use it as meaning" and T2 "small functions first". Pass lines were written first (PASS_LINES.md).
- T1 died at its first early-kill line. REAL result: the true profile alone (which of the 1,262 probes give a useful answer) finds twins with MRR 0.036 (line was 0.20). Raw outputs give 0.346, words 0.329. This label is far too coarse, so a predictor of it cannot help, even if perfect. FAIL.
- Because K0 failed, I ran nothing else: T2 NOT tested (not a pass, not a fail). No hand-check of hits (none run).
- Data: night2/a saved questions (183, same candidates as before). No third-party code was run this round. No downloads. No other processes left.

## What it says
- "Useful or junk" per probe is not meaning. Meaning needs the actual outputs, and those cannot be guessed from code without a real model of what the code does.
- Code -> exact behaviour is the hard part, and this simple (word + graph, linear) predictor was never reached.

## Best ideas left (untested, my view)
- 4 (laws that are tested, not proven) and 9 (differences between cousin functions as the repair vocabulary): both use real running, no guessing from code.
- 6 (30 smart probes instead of 1,262): cheap, makes memory faster and smaller.
- 7 (saturation curve) is cheap and would tell if memory can ever be "full".

Files: night6/IDEAS.md, PASS_LINES.md, t1.py (run from night2/a).
