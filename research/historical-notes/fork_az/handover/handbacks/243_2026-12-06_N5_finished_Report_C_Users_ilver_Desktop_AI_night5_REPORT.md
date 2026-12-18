time: 2026-12-06T06:29:19.313Z
source: agent-a061c7a4ea92fafbf.jsonl
(helper output, saved verbatim; not owner text)

N5 finished. Report: C:\Users\ilver\Desktop\AI\night5\REPORT.md (pass lines written first: night5\PASS_LINES.md).

Short answer: early kill K1 FAILED. There were 146 usable pairs against a line of 150, from 69 repos (line 30, met). A first run gave 129. I fixed a TypeScript loader mistake of mine and it rose to 146, still under the line. The crowd-pull line K2 also FAILED: 43 pairs have a twin, line 100, so crowd pull is "not tested".

Counts
- 1,012 verified pairs come from 186 repos (263 repos overall).
- Of those, 574 were not informative (the function mostly throws on the generic probes) and 292 behave the same on every probe. That leaves 146 usable pairs.
- The usable pairs are mildly clustered: at most 7 pairs per repo.
- Test split by repo: 58 pairs from 27 repos. Error bars are wide.

Exploratory numbers (my pass lines said to stop at K1; I ran them anyway, labelled exploratory, no verdicts)
- The baseline "the fix is the longer version" is right on 81.7% of 142 answered pairs (CI 74-89). On the test repos it is 82%.
- No behaviour signal beats it:
  - fewer throws: 54%
  - more idempotent: 62% on 13 pairs
  - more distinct outputs: 50%
  - agrees with the pool: 64% on test but 51% on train
  - model on behaviour signals without length: 42% on test, below the shuffled-control 97.5th percentile of 67%
  - model with length added: 75%, worse than length alone (difference CI -14 to -2 points)
- One train-only signal (fewer undefined/NaN outputs, 82% on 17 pairs) did not hold on test (1 pair). I treat it as noise.
- Hand check: I read 6 pairs where the fix is shorter, not the 20 the line asked for, so the hand-check line is not met. Some "fixes" are really rewrites, and one fix (http-errors) throws more than the parent. The labels are noisy.

Crowd pull (exploratory)
- Of the 146 usable pairs, 43 (30 repos) have a twin among the 7,979 pool functions.
- The fix moves toward the twin consensus in 16 pairs and away in 17, with 10 ties. That is a 48% toward-share (CI 29-69).
- A random-pool control gives 42%, so the real share is not above it. No pull seen, but there are too few pairs to exclude a small effect.

Conclusion: nothing found, no breakthrough. Generic probes only show a behaviour change in about 14% of verified pairs. The suggested next step is to use the failing tests' own inputs as probes. That is a build, not run here.

Safety: all third-party code ran under node --permission with no writes or child processes, cleared environment, network blocked. Idle priority, one process at a time. No downloads. Disk C was about 110 GB free. No stray processes are left. I changed nothing outside night5/ and did not touch e2e/, pv4/, the Lean kernel or Ilvera OS.
