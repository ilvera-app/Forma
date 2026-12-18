time: 2026-12-08T00:52:47.916Z
source: agent-a79f1a948f5029598.jsonl
(helper output, saved verbatim; not owner text)

SELF2 final report. Everything is in C:\Users\ilver\Desktop\AI\fork_az\guided\self2\: REPORT.md, MORNING.md, FINAL_ANALYSIS.md, PASS_LINES.md, rounds_norat_v2.md and the rounds*.jsonl logs. Code is s2.py (round loop), analyze.py, analyze2.py and m4.py. I added one line to fork_az\MASTER.md (Live log).

**Verdict**
- The loop is built, checkpointed and resumable, and ran 12 rounds. Each round takes 1-3 minutes per arm.
- Growth comes only from outside pieces. It is log-linear in memory, about +7.2 T1 points per doubling, and not exponential.
- Self-made items add nothing, the need for outside knowledge does not fall, and learning speed falls.
- No invented mechanism passed.

**What was built**
- Each round ingests 800 outside pieces, self-generates, picks with twin+vote, tests on strict held-out sets T1 and T2 (240 targets each), audits, and applies the ratchet.
- Self-generation is verified case-split compositions "f(x) if class(x) else g(x)" of arena members (400 reservoir pieces never used for evaluation).
- Because everything runs on stored outputs, chains that need running code were not done.
- The "outside" pieces are the existing 12.4k grow1 pool, released 800 per round. This stands in for the K1 farm.

**Curve** (outside knowledge only, no ratchet, mean of 3 seeds, 1,400 to 10,200 pieces)

| | round 1 | round 12 |
|---|---|---|
| T1 rebuilt | 17.4% | 36.4% |
| T2 rebuilt | 3.3% | 9.3% |

- Seed sd on T1 is 0.4-1.7 points.
- The best single piece exists for 43.3% of T1 targets but the picker finds it for only 35.4%. The picker gap is 8 points and widens with memory.
- Fits on seed-mean T1:
  - **vs round:** a saturating curve wins clearly (AICc -15.0, holdout error 0.55, ceiling about 41%). The "exponential" fit collapses to a straight line with rate ~0.
  - **vs log2 of memory:** linear is best on holdout. Exponential in log-size has a slightly lower AICc but holdout error 1.27 and an absurd forecast (84% four rounds on), so I rejected it.
- Learning speed (T1 gain per round): +3.1 at first, +0.6 at the end. The second derivative is -0.25 points/round² (95% [-0.38, -0.12]), so speed falls.

**Pass lines** (written before the numbers, nothing rounded)
- **S1, self-generation works:** FAIL. About 1 macro per round, at roughly 0.7-1% of 150 tries.
  - I hand-read 16 macros. About 6 are blends of near-copy functions, about 6 are spurious fits through junk pieces, and 4 are unclear.
- **S2, beats same-size random control:** FAIL. At round 12, T1 targets solved of 240:

| seed | F (macros) | CR (random pieces) | C0 (outside only) |
|---|---|---|---|
| 1 | 85 | 86 | 85 |
| 2 | 88 | 88 | 88 |
| 3 | 89 | 90 | 89 |

- **S3, aid falls:** FAIL. The aid index stays at 0.9997, and reaching the same T1 level needs the same number of outside pieces.
- **S4, audit upper bound at most 1%:** FAIL.
  - With one verify tier, 8 of 15 macros pass the audit (47% wrong).
  - With an added confirm tier, 28 of 34 pass, so 18% are wrong (Wilson 95% [8%, 34%]).
  - Audit columns were never used for acceptance.
  - This matches PROVE1's finding that recorded probes alone miss about 30% of planted faults.
- **S5, invented mechanisms** (bar: +1.0 points with the interval above 0 against the named comparator), all FAIL:
  - M1 targeted fetch: round 8 was -9.2 [-16.4, -2.2]; round 12 was +2.1 [0.0, +4.8].
  - M2 frontier order: +0.0.
  - M3 compounding macros: no second-level macro ever formed.
  - M4 learned picker (self-made tasks, shuffled-label control): +1.2 [-2.5, +5.1] against twin+vote.
  - M5 dedupe/constant gate fetch: -11.2 [-16.7, -6.0], harmful.
  - M6 diversity fetch: -2.5 [-5.9, +1.3].
  - Reading of M5/M6: targets live in popular behaviour classes, so fetching "new" things or dropping copies loses the twins that rebuild targets.
- **S6, exponential claim:** not supported.

**Strict ratchet.** As pre-registered (T1/T2 must not fall, regression loss at most 3), it fails as a design.
- False friends cost 4-6 targets on almost every round, so the rule would roll back 10 of 12 rounds even for plain outside-only data.
- In the v1 run it froze T1 at 32.5% from round 7.
- I did not change the rule after seeing this. The no-ratchet curve is the main one, and the strict verdict is logged each round.
- You need to decide the new rule.

**Intelligence composite** (mean of T1/45.8, T2/14.6, pick accuracy, audit share)
- It rose from 0.636 to 0.786, then flattened as pick accuracy fell from 0.90 to 0.74.
- Not measured in this loop (stubbed): the 183-question retrieval MRR, bug-pair separation by the breaker, and intent-loop questions.
- Other helpers' numbers I only cite:
  - LEARN1: learned models get MRR 0.06-0.09 against 0.33 for plain words.
  - INTG1: about 11 questions, flat as memory grows.

**Limits**
- The outputs of ALGO1, LEARN1, PROVE1, K1, ARENA2, K2, STORE1 and INTG1 were not plugged into the loop (formats differ, or no callable layer); they are only cited.
- The strict ratchet was run only in the v1 run.
- Seeds: 3 for the headline curve and the F/CR/C0 comparison; only 1 for M2, M3, M5, M6 and M4.
- My hand check was my own reading.
- CPU-per-hour numbers cover evaluation cost only, not the original download cost of the pieces.

**Next ideas** (proposals, untested)
1. Close the picking gap (8 points of 43) by training the picker on thousands of leave-one-out tasks from the pool instead of about 70 informative tasks per round.
2. Add a real execution verifier tier before any macro enters, then try real chains in the node sandbox rather than only case-splits.
3. Measure the aid curve with real new domain downloads (the K1 farm) instead of a released pool.
Drop this line if a picker trained on thousands of leave-one-out tasks still adds less than +2 T1 points at 12k.
