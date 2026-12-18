time: 2026-12-08T00:22:46.573Z
source: agent-a2f96892beb20ff05.jsonl
(helper output, saved verbatim; not owner text)

INTG1 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\intg1\REPORT.md (pass lines first in PASS_LINES.md, same folder). Plain summary:

VERDICT: Understanding grows with the LOG of memory, not linearly. About +5.5 points of wishes-with-a-near-twin per DOUBLING (R2 = 1.00 on 8 sizes). Questions do not fall. Intent entries did NOT help. The "nothing fits" honesty is not good enough.

DATA: 14,732 G2 units (10,291 behaviour classes), each fingerprinted on 1,863 probes plus the 254-input edge battery. The edge run was under node --permission. There is NO 20k size: G2 has no more units. Sizes run 600 to 14,132. Strong twin = 98% on probes and edge inputs. Target family and near copies are removed. 400 test targets, 200 dev targets.

CURVE (strong coverage, 95% range; near-90% coverage):
- 600: 21.2 [17.9, 24.7]; near-90 44.9
- 1,200: 27.2 [23.2, 30.9]; near-90 50.0
- 2,400: 32.5; near-90 54.0
- 5,000: 38.4; near-90 59.0
- 10,000: 43.8; near-90 62.4
- 14,132: 46.5 [41.8, 51.0]; near-90 64.5
- Fit: 5.51 points per doubling [4.71, 6.36]. Gain per 1,000 units falls from 9.9 to 0.65, so it is NOT linear in size.
- Good-Turing works. The share of units in one-unit clusters (72, 66, 59, 53, 49%) predicts the share of targets with no twin (73, 68, 62, 56, 54%).
- Distinct clusters grow almost linearly with memory, but each new one is a rare wish.
- The log line only extrapolates (60% at about 76k units, 90% at about 3.3M). Not measured.

LOOP (targets that have a twin; 10% wrong answers unless stated):
- Sizes: 1.2k, 2.4k, 5k, 10k, 14.1k.
- Right at 0% noise: 92.2, 92.7, 90.5, 96.8, 91.3%.
- Right at 10% noise: 92.2, 93.9, 90.5, 95.2, 87.0%. Wrong: 7.8, 6.1, 9.5, 4.8, 13.0%.
- Questions: 11.1, 10.6, 11.7, 10.8, 11.3. Slope per doubling 0.09 [-0.64, 0.87].
- Each % rests on only 62 to 95 targets (about +-7 points).
- Control with an always-wrong human: 0% right.

NOTHING FITS (rule tuned on dev targets only):
- On targets with no twin it says "nothing fits" in 67, 68, 70, 61, 64% of cases. The line was 80%. FAIL.
- It commits wrongly in 30-39% of them. The g3 always-commit rule is 100% wrong by construction.
- False "nothing fits" on targets that do have a twin: 3-10%. PASS.

FALSE FRIENDS (per the coordinator's message): commit to a near-twin that is not a strong twin.
- With a twin in memory, the rate is 7.8, 2.4, 7.4, 3.2, 11.6% across the five sizes.
- Trend is +0.95 points per doubling [-1.5, +3.4]. Not conclusive either way.
- The extra max-disagreement question does NOT prevent it: +0.3 points [-1.1, +1.6] pooled, at a cost of 1.85 extra questions.
- 26-31% of no-twin targets end on a near-twin commit.
- The fix would be an edge-battery question aimed at the committed pair. Not tested.

ENTRIES (fingerprint, 8 defining inputs, 17 tested laws, nearest twin and difference, cluster id, concept name):
- Built for all 14,732 units (8,557 clusters) in fork_az/guided/intg1/entries/entries_all.jsonl.
- Questions vs raw units: -1.0, -4.1, -2.2, -2.4, +1.0% of raw, every 95% range contains 0. E1 FAIL, E2 FAIL.
- Shuffled entries HURT: +1.6 to +2.0 questions and -5 to -9 points right. Random entries gave no gain. So the entry content is real but adds nothing over raw names plus behaviour.
- Plain-words difference sentences were built for only about 220 units; all 14.7k was too slow on the busy PC.
- Builder test E4 PASS: ingesting in 3 batches or 1 batch gives the same sha256 on all 14,732 units.
- Builder code and README: intg1/entries/entries.py and entries/README.md.

PASS LINES: C1, C2 (log law), C3 (0.0% with shuffled targets), N2, E4 and the control PASS. Q1, Q2, Q3, N1, N3, E1, E2 and the hand check FAIL (12 of 20 honest). E3 could not be tested because entries gave no gain to compare against.

HAND CHECK (hand_sessions.txt): 8 right commits read well, and 4 true "nothing fits" were honest. 3 false "nothing fits" when a twin existed, and 5 commits on no-twin targets (2 near-twins, 3 non-twins). The 20 are not random; I set quotas.

CAVEATS:
- Simulated human only. Request = the target's own name words.
- 150 targets at 10k and all, 250 elsewhere; one library draw per size in the loop (coverage has 10).
- Near-copy check covers only the first 600 twins per target.
- Right-rate here (87-97%) is below g3's 97-99% because this pool is harder and a twin is not guaranteed.

3 BEST NEXT IDEAS (untested):
1. Fill the tail on purpose: when it says "nothing fits", ask for the missing function and add it with its entry. Measure coverage vs number of repairs.
2. Test composition (g after f) of memory units on the no-twin targets (decomposition K2). It is the only idea here that could beat the log line.
3. Fix honesty with an edge-battery question for the committed pair (false friends) and a rule that is not a majority of 3 checks (false "nothing fits").

WOULD DROP THIS LINE if composition covers under 5% of the no-twin targets and curated repairs do not beat the log curve.

MACHINE RULES: Idle priority, at most 2 python workers, node only under --permission (no writes or children), network blocked. G2, night*, e2e, pv4 and the Lean kernel untouched; Ilvera OS untouched. My processes are ended. Disk C has about 90 GB free.
