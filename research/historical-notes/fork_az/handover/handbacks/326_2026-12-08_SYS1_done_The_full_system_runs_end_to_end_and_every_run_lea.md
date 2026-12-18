time: 2026-12-08T07:33:30.076Z
source: agent-a02025b13d76df44d.jsonl
(helper output, saved verbatim; not owner text)

SYS1 done. The full system runs end to end and every run leaves a trace. It does NOT clear the pass lines E1, E2 and E3. Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\system\ (REPORT.md, ARCHITECTURE.md, PASS_LINES.md, rounds.md, out/tables.md). I appended two lines to fork_az/MASTER.md section 6 (a start line and a done line). No process is left running.

WHAT WAS BUILT
- Step 1: ARCHITECTURE.md has one diagram in text, a component table, and a table marking each arrow WORKING, WEAK or MISSING.
- Steps 2-4: python package `system` in system/system/.
  - One run: `python -m system.run --wish "to hex byte" --target T1:4 --noise 0.1 --dk 0.1`. It writes report.md, piece.js, trace.jsonl and a handoff.txt to out/run_*. Words only: `--wish "kebab case"`.
  - Batch evaluator: `python -m system.run --batch T1 --noise 0.1 --dk 0.1 --seeds 0,1,2`.
  - Experiments: `python -m system.experiments e2e|ablate|ablateR0|curve|controls`. Learning loop: `python -m system.learn`. Tables: `python -m system.analyze`.
- Wired by reuse: grow1 data (12,395 pieces, strict removal, T1/T2), the grow1 question rule, prove1 trust levels, the store1 integrity check (0 problems), pick2 T3 sets.
- New glue: noisy-human simulator, Bayesian intent loop, picker, tiered verifier, explainer, deliverer, round loop.
- Explicit stubs, logged in traces:
  - zero2 learned guide (the folder is absent)
  - decomposition (K2 failed)
  - landscape nets (only near-twin classes from real rows are used)
  - k4 repo model
  - prover/Lean for real JS
  - e2e hand-off (a command is written, never run)
  - plain-words diff of two sources (counts and source head are printed instead)
- No generated code was run: answers are stored, so node --permission was not needed.
- Scope limits:
  - The data holds hashed answers, not input text, so a real person cannot use it yet.
  - A wish is the target's name words plus 10 examples.
  - The simulated human gives the exact output.
  - The judge is the grow1 rule (unseen test inputs), so numbers compare to grow1, not to a real user.

END-TO-END RESULTS (3 seeds, 95% intervals by bootstrap over libraries, points)

| setting | T1 success | T1 wrong commit |
|---|---|---|
| twin+vote re-created inside SYS1 (grow1 reported 39.2) | 38.8 | 61.2 (always commits) |
| SYS1 without the learned confidence gate, noise 0 | 40.4 [32.8, 47.5] | 18.6% |
| SYS1 without gate, 10% wrong answers | 34.6 | 19.7% |
| SYS1 with gate (4% setting), noise 0 | 16.9 | 5.1% |
| SYS1 with gate, 10% wrong answers | 14.3 | 4.6% |

- Gain over twin+vote without the gate (paired): +1.7 [-0.5, +4.0] at noise 0 and +0.3 [-2.4, +3.0] at 10%. Neither is proven above 0.
- With the gate the difference is -21.8 [-27.2, -16.2].
- Oracle ceiling is 45.8% on T1. T2 success is 1.7-1.9% with the gate and 7.6-8.5% without it.
- The shuffled-answer control gives 0.0% success, which passes (line was 2% or less).
- Other settings, all in out/tables.md:
  - the full operating curve (gates at 2/4/8/15/30%)
  - the 0/10/20% noise rows
  - sec/wish (0.02 on stored answers)
- Honest "nothing fits" on unsolvable T1 wishes: 95-96% with the gate, 74% without it.

PASS LINES (written before results)
- E1 FAIL: 40.4% success comes with 18.6% wrong commits, and the gain over twin+vote has no interval above 0. The safe version gets only 16.9%.
- E2 FAIL: 34.6% success with 19.7% wrong, or 14.3% success with 4.6% wrong.
- E3 FAIL: the verification tiers remove 24.6% of wrong commits at noise 0 and 13.0% at 10% noise. The line was 90%.
- E4 PASS only with the gate.
- E5 mixed (table below).
- E6 FAIL for learning (see learning loop).

ABLATIONS (without the gate, R0 minus ablation on T1; the gated version is in out/tables.md but is confounded because the gate is refitted per arm)
- Questions: they matter. Removing them costs 6.4 [3.5, 10.0] points of success at noise 0.
- Check questions: they matter. Removing them adds 3.8 [1.5, 6.4] points of wrong commits at noise 0 on T1, and 7.2 on T2.
- Picker (twin question plus vote): no effect, +0.4 [0.0, 0.9].
- Trust gate: about 0.
- Name words: +2.6 [0.8, 4.6] success at 10% noise, nothing at noise 0.
- Near-twin class rule with early stop: HARMFUL. It adds 5.8 [3.1, 8.8] points of wrong commits and saves questions (4.1 vs 8.9).
- Why wrong commits stay: 131 of 240 T1 targets have no correct piece in memory. For about 45 of them a false friend fits every answer the person can give. Twenty checks cut wrong commits only from 19.2% to 16.7%. Only the hidden test inputs (edge and nasty cases) separate them.

LEARNING LOOP (5 rounds, 2.3-3.6 CPU minutes each, about 1.4 minutes wall, limit was 25; rounds.md)
- Memory grew only by outside ingestion, 2,000 to 12,395 pieces.
- T1 at the 4% gate went 1.7 → 6.9 → 2.9 → 6.9 → 15.4. That is about +5 per doubling, log-linear, not exponential.
- Learned parts vs frozen parts at the same memory: +1.6, -1.4, -1.1, +2.5 points. No steady gain.
- Ratchet (my proposed rule): round 1 kept, rounds 2-4 rolled back. The regression set lost 16, 11 and 5 targets, which is false-friend noise. The round-4 delta of +5.1 [+2.5, +7.8] was refused only because 5 targets were lost against a limit of 3. Only the learned parts were rolled back; memory was not.
- Aid index rose from 0.80 to 0.98, so it is not falling.
- Verified self-made pieces: 0.
- Composite went 0.545 → 0.627, flat then up with memory.
- Learning speed per CPU hour was 0.60, -0.10, 0.25, 0.79, so it tracks memory size.

STILL MISSING FOR THE OWNER'S GOAL
- Intent from vague words (real person untested, no input text).
- Taste.
- Writing new logic (finding reaches about 40%; no decomposition or learned guide).
- Breadth.
- Safe detection of false friends, which is the weak point of the whole system.
- Compounding.

NEXT 5 BUILDS, RANKED
1. False-friend breaker for the check step: use edge/breaker battery inputs (pd, e6) as check inputs instead of random pool inputs. Target: wrong commits without the gate fall from 19% to 10% or less at equal success.
2. Real input texts plus a live node --permission sandbox, then a real-person pilot.
3. Remove the harmful early stop, learn the gate on much more experience (10k wishes), and let the owner choose the operating point.
4. Fetch packages from the "missing knowledge" list (outside memory is the only thing that grows the score).
5. Wire zero2 and the e2e hand-off when they have results.

If the owner's question is "can it deliver safely at 39%?": no, not yet.
