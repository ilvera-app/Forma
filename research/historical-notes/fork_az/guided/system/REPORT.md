# SYS1 REPORT: the full system, built and measured (2026-12-08)
Plain words. Pass lines were written first (PASS_LINES.md). Full tables: out/tables.md. Learning rounds: rounds.md. Architecture: ARCHITECTURE.md. Every number comes from my scripts and can be wrong: check examples in out/ (run_T1_4/ is one explained run).

## One-line verdict
The full system runs end to end and every step leaves a trace. It does NOT beat the best single piece (twin+vote) in a safe way: the pass lines E1, E2, E3 FAIL. With a confidence gate it is honest (wrong commits about 5%) but it delivers only 17% (T1) instead of 39%. Without the gate it matches twin+vote (40.4% vs 38.8%, interval touches 0) but 19% of wishes get a WRONG function. The wrong ones are false friends that no check on the inputs I have can see.

## What was built (python package `system`, folder fork_az/guided/system/)
One command: `python -m system.run --wish "to hex byte" --target T1:4 --noise 0.1 --dk 0.1` (simulated person from a hidden target; writes report.md, piece.js, trace.jsonl, handoff.txt to out/run_*), `python -m system.run --wish "kebab case"` (words only: name search), batch: `python -m system.run --batch T1 --noise 0.1 --dk 0.1 --seeds 0,1,2`, experiments: `python -m system.experiments e2e|ablate|ablateR0|curve|controls`, learning loop: `python -m system.learn`, tables: `python -m system.analyze`.
WIRED (reused, not re-implemented): grow1 data + strict removal + T1/T2 (12,395 pieces; stored answers) and the entropy question rule; prove1 trust.json (quarantine, levels); store1 integrity check (verify_full: 0 problems); pick2 T3 sets; paired bootstrap rule. NEW glue: noisy-human simulator, Bayesian intent loop, picker, tiered verifier, explainer, deliverer, round loop.
STUBS (logged in the trace): learned search guide (zero2 folder not present); decomposition/build (K2 fail); landscape model nets (algo1/str1/str2: real transfer FAIL; only 'near-twin classes' from real rows are used); repo model k4 (taste fail); prover/Lean for real JS (not built); hand-off to e2e (only a written command, never run); plain-words semantic diff of two sources (needs a node sandbox; SYS1 prints counts and source head); generated code was NOT run at all (answers are stored), so the node --permission rule was not needed.
Scope limits (said plainly): the data holds hashed answers on 631 query inputs, not input text, so a real person cannot answer yet; a wish = the target's name words (+10 examples); the simulated person answers the exact output (no A/B/C choice). Judge = the target's answers on unseen test inputs (grow1 rule). Numbers are comparable to grow1, not to a real user.

## End-to-end numbers (3 seeds; 95% by bootstrap over libraries; points)
| setting | T1 success | T1 wrong commit | T2 success | questions | "nothing fits" on unsolvable T1 |
|---|---|---|---|---|---|
| twin+vote alone (grow1 39.2; recreated here, 20 clean examples) | 38.8 [31.3,45.9] | 61.2 (always commits) | 10.4 | 1.5 | 0% |
| SYS1 without learned gate, noise 0 | 40.4 [32.8,47.5] | 18.6 [13.6,23.8] | 8.5 | 4.1 | 74% |
| SYS1 without learned gate, 10% wrong + 10% don't know | 34.6 [27.8,41.0] | 19.7 | 7.6 | 4.1 | 74% |
| SYS1 with gate (4% setting), noise 0 | 16.9 [11.5,22.6] | 5.1 [2.5,7.9] | 1.9 | 2.7 | 95% |
| SYS1 with gate, 10% wrong | 14.3 [9.3,19.8] | 4.6 [2.4,7.0] | 1.7 | 2.9 | 96% |
| SYS1 with gate, 20% wrong | 15.1 [10.1,20.6] | 3.9 | 1.8 | 3.2 | 96% |
| only the 10 examples | 27.1 | 37.5 | 6.7 | 0 | 65% |
Oracle ceiling: T1 45.8%, T2 14.6%. Time: 0.02 s per wish (stored answers; real running of code would cost far more). Shuffled-answer control: 0.0% success (line <= 2%: PASS).
SYS1 (no gate) minus twin+vote, paired: +1.7 [-0.5,+4.0] at noise 0 and +0.3 [-2.4,+3.0] at 10%: no proven gain. With gate: -21.8 [-27.2,-16.2].
Operating curve (the owner picks the risk): gate 2%: T1 9.4 success / 2.5 wrong; 4%: 16.9 / 5.1; 8%: 32.8 / 8.2; 15%: 40.3 / 16.8; none: 40.4 / 18.6. At 10% noise: 6.8/1.2, 14.3/4.6, 22.2/8.1, 29.9/12.6, 34.6/19.7. T2 is much lower throughout (other-repo targets).

## Pass lines
| line | needed | got | result |
|---|---|---|---|
| E1 T1 noise 0 | success >= 39.2 with paired interval above 0 AND wrong <= 5% | 40.4 [diff -0.5,+4.0] with 18.6% wrong; or 16.9 with 5.1% wrong | FAIL |
| E2 T1 10% noise | success >= 35 and wrong <= 5% | 34.6 / 19.7 or 14.3 / 4.6 | FAIL |
| E3 verification removes >= 90% of wrong commits | | 24.6% (noise 0), 13.0% (10%): checks remove 3.8-7 points of wrong commits (T1, T2), the trust gate about 0 | FAIL |
| E4 honest "nothing fits" >= 80% | | 95-96% with gate (but at -22 points success); 74% without gate | PASS only with the gate |
| E5 each component's paired contribution | interval excludes 0 | see next table | mixed |
| E6 learning loop | >= 3 rounds, T1 gain >= 2 with interval above 0 over frozen parts | memory growth gives the gain; learned parts do not | FAIL for learning (see below) |

## Ablations: which components matter (clean version: without the learned gate; R0 minus ablation, T1, points, [95%])
| removed | noise 0 success | noise 0 wrong commit | 10% noise success | 10% noise wrong commit | verdict |
|---|---|---|---|---|---|
| questions (examples only, +checks) | +6.4 [+3.5,+10.0] | +0.3 [-3.3,+3.5] | +4.3 [+1.4,+7.8] | -2.1 [-5.8,+1.0] | matters (more success) |
| questions but give 20 examples instead | +1.9 [+0.5,+3.6] | +1.0 | +1.5 [-0.8,+3.8] | +1.7 | small; questions = 20 examples |
| picker (twin question + vote) | +0.4 [0.0,+0.9] | 0.0 | 0.0 | -0.3 | does not matter here |
| near-twin class rule + early stop | -0.4 [-1.7,+0.7] | +5.8 [+3.1,+8.8] | +1.0 | +6.1 [+3.1,+9.3] | HARMFUL: early stop makes 6 points more wrong commits (4.1 vs 8.9 questions) |
| name words | +1.8 [-0.5,+4.2] | -1.7 | +2.6 [+0.8,+4.6] | -2.1 [-4.2,-0.1] | small help at noise |
| check questions (3 fresh inputs) | +0.1 | -3.8 [-6.4,-1.5] | +0.1 | -2.4 [-4.4,-0.8] | matter: fewer wrong commits (T2: -7.2) |
| trust gate (quarantine) | -1.0 [-2.3,0.0] | +0.4 | -1.1 [-2.4,0.0] | +1.1 | about nothing (7% bad units rarely picked) |
| all verification | -0.8 [-2.6,+0.7] | -2.8 [-5.7,-0.1] | -0.7 | -1.5 [-3.7,+0.4] | removes 13-25% of wrong commits, not 90% |
The ablation of the version WITH the learned gate is in out/tables.md; it is confounded (the gate is refitted for each arm), do not read it as component value. Interactions: the gate and the early stop interact (gate removes most of the wrong commits that early stop makes, at the price of success); questions and checks both reduce wrong commits but neither touches false friends that agree on every probe input.
Why the wrong commits stay: 131 of 240 T1 targets have no correct piece in memory (54%). For about 45 of them (18.6% of all wishes) a false friend fits every answer the person can give; 20 more checks cut it only from 19.2% to 16.7% wrong. The pool inputs cannot separate them; only the hidden test inputs (edge and nasty cases) can.

## Learning loop (rounds.md; 5 rounds of 2.3-3.6 CPU minutes, about 1.4 min wall; limit was 25 min)
Memory grows only by outside ingestion (2,000 -> 12,395 pieces), plus self-made entries (experience wishes from the memory itself; vocabulary word->piece, confidence model). T1 at gate 4%: 1.7 -> 6.9 -> 2.9 -> 6.9 -> 15.4 (about +5 per doubling overall, log-linear as in grow1, not exponential; 5 points cannot separate shapes). Learned parts vs frozen round-0 parts at the same memory: +1.6 [+0.3,+3.0], -1.4 [-2.4,-0.4], -1.1 [-3.0,+0.5], +2.5 [-0.4,+5.6]: no steady gain. Ratchet (my proposed rule): round 1 kept, rounds 2-4 rolled back (regression set lost 16, 11, 5 targets; the round-4 delta +5.1 [+2.5,+7.8] was refused only because 5 > 3 targets were lost: false-friend noise again). The memory itself was NOT rolled back (outside data); only the learned parts were. Aid index (new pieces from outside / all new items) 0.80 -> 0.98, rising, not falling; verified self-made PIECES: 0 (comp1/self2 saw the same). Composite 0.545 -> 0.627 (flat, then up with memory). Learning speed per CPU hour 0.60, -0.10, 0.25, 0.79 (noisy, tied to memory size). "Missing knowledge" requests: In round 4, 187 of 1,200 experience wishes had a correct piece in memory but the system abstained (57 -> 187 over the rounds, because the gate is stricter than the memory is complete); the list is built each round, but not saved to a file (only the count is in rounds.json). Expert iteration of a search guide: not possible (zero2 absent).

## What is missing for the owner's goal (plain)
- Intent from vague words: words alone fix little (name words add +2.6 only at noise). Real person untested; input texts and live code running are missing in this data.
- Taste: nothing built (all earlier tries FAIL).
- Writing new logic: only finding (best 40%); decomposition and learned guide do not exist.
- Breadth: text, one-argument JS functions only.
- Safe verification of false friends: the weak point of the whole system (wrong commits 19%).
- Compounding: none (aid index does not fall).

## NEXT 5 builds, ranked
1. False-friend breaker for the check step: choose check inputs from the edge/breaker battery (pd, e6) instead of random pool inputs; pass line: wrong commits without gate from 19% to <= 10% at equal success. This is the biggest lever (the gate gives up 22 points to buy safety).
2. Real input texts + live sandbox run (node --permission, closure extractor) so a real person can use `system.run` and answers can be computed on new inputs; then a small real user test.
3. Remove the harmful early stop and re-tune the question budget; learn the gate on more experience (E 1,200 -> 10,000 wishes, more libraries) and add features from the check results; owner chooses the operating point (curve above).
4. Targeted knowledge fetch from the "missing knowledge" list (187 wishes per round): outside ingestion is the only thing that grows the score (+5 per doubling).
5. Wire zero2 (learned guide) and the main-line hand-off (e2e, read-only) when they have results; add composition only if K2/comp1-style tests show gain.

## Files
fork_az/guided/system/: ARCHITECTURE.md, PASS_LINES.md, REPORT.md, rounds.md, system/*.py (memory, engine, evaluate, pipeline, experiments, learn, learn_models, analyze, explain, deliver, run), out/ (tables.md, results_*.json, rounds.json, logs, run_T1_4/), chain.sh. Nothing outside this folder was changed except one line appended to fork_az/MASTER.md section 6. No process left running.
