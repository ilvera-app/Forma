time: 2026-12-10T08:48:22.259Z
source: agent-a2982fa475de494f6.jsonl
(helper output, saved verbatim; not owner text)

PLAY1: I had to hand back early, at about 09:55, about 35 minutes into the 5-hour time box. The handback was forced before any results from the learned guide existed. No pass line has been judged yet. I have NOT written REPORT.md, because there are no results to report.

STILL RUNNING (detached, BelowNormal priority; they keep going after this handback):
- MAIN run: python pid 8332, writes to fork_az/guided/play1/out_MAIN_s0/
- NONOV control run: python pid 21036, writes to fork_az/guided/play1/out_NONOV_s0/
- Two processes in total.
- Expected time: MAIN about 30 min per round for 6 rounds, so it should finish around 13:00. NONOV about 15 min per round, so around 11:30.
- After each round they save round<r>.pkl and append to log.txt. They also save archive.pkl after rounds 1, 3 and 5.
- I also left a Monitor running (task britcpb2e) that watches these logs. It expires on its own after 30 minutes.

WHAT WAS BUILT (all in fork_az/guided/play1/; nothing else changed except one line added to MASTER.md section 6):
- lang.py: the world. Integer programs over x and y that work at any width. Hand-given aid: leaves x y 0 1 W M; ops not neg add sub mul and or xor shl shr ltu; 4 loop combinators (doubling shift right, doubling shift left, fold over bits LSB-first, fold over bits MSB-first) whose body is a binary op or a block found earlier.
  - Behaviour fingerprint: 464 probe points at widths 4 (all pairs), 5, 6, 8, 12, 16, 32.
  - Proof set: all pairs at widths 4, 5, 6, 8, plus 7,000 random points at widths 12, 16, 32 (about 75k points).
  - Also contains an independent scalar judge.
- enumer.py: vectorised bottom-up search with dedupe by behaviour. Runs at about 80k nodes per second. Archive behaviours can be used as atoms, as calls, or as loop bodies.
- play.py: the archive (all programs per behaviour, cheaper replacements, equivalence checks on the proof set).
  - Novelty play: earlier finds are mixed into each new play, and rare behaviours are kept first.
  - NONOV control: random compositions of random archive parts, keeping a random subset.
- model.py: two-tower part predictor. It is trained on pairs (behaviour, sub-behaviour used in one of its programs).
- run.py: the round loop of play, then learn, then solve. Arms: PLAIN (run once), LEARNED, SHUF, RANDOM, KNN (Hamming nearest, no learning), FREQ (most-used parts, i.e. pure play without learning).
- tasks.py: the held-out test set, 86 tasks.
  - 46 named tasks: the pc/tasks.py tricks with at most 2 inputs, plus loop2/loop3-style tasks (smear, ctz, clz, bitlen, pow, isqrt, prefxorl, popdiff, hamm, revxor, lowmask).
  - 40 random deep compositions (7 to 12 ops).
  - The play archive is forbidden from storing any of these behaviours, so the families are never played with.
- props.py: the forward model (program structure to 6 properties), tested on next-round behaviours.
- analyze.py: all tables, paired bootstrap tests, linear/log/exp fits (AICc), cost per solved task, aid share.
- PASS_LINES.md: written BEFORE any results (L1 to L7).

RESULTS SO FAR (only these exist):
- Judge cross-check: vectorised evaluator vs scalar judge, 24,000 checks, 0 wrong.
- PLAIN at 200k nodes: 35 of 86 solved (25 named + 10 random), 0 judge-bad. It solves the loop tricks parity, popc, invgray, smear, ctz, clz, bitlen, hamm. These are easy by construction, because the fold and doubling loops are given.
- An early probe set without widths 5, 6 and 12 gave 32% false twins (same fingerprint, different on the proof set). After widening the probe set: 0 false twins so far.
- Round 0 play (MAIN and NONOV are identical by design): 15,000 behaviours kept out of 600k nodes. 213 behaviours have 2 or more programs, mean 3.2 programs each. 0 false twins.
- Learned models after round 0: about 4,800 training pairs, loss 2.56 (2 minutes of training).

KNOWN CAVEATS:
- The forbidden-hit counter printed 0 in MAIN round 0, although a separate test shows the forbid logic works (13 hits, 0 test behaviours stored). Treat that counter as unreliable for round 0. Check for leaks after the run with: any FORBID hash among the archive.pkl keys.
- NONOV random compositions do not use block calls (MAIN does).
- The list world was NOT built (integer world only).
- Fast exponentiation and isqrt are only test tasks; I did not attempt them separately.

NEXT STEPS FOR WHOEVER PICKS THIS UP:
1. After the runs finish, run `python analyze.py` and `python props.py out_MAIN_s0` in fork_az/guided/play1/.
2. Judge L1 to L7 from PASS_LINES.md honestly. Look at the example solutions that analyze.py prints before believing any count.
3. Write REPORT.md.
4. MASTER.md section 6 has a start line only (09:50). Add the result line there.

progress.md has the checkpoint.
