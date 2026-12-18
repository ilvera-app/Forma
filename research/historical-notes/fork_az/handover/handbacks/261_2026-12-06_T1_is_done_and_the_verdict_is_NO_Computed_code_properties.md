time: 2026-12-06T21:23:40.276Z
source: agent-a6304c8a2e00e2333.jsonl
(helper output, saved verbatim; not owner text)

T1 is done, and the verdict is NO. Computed code properties do not predict which of two same-behaviour functions the world picked, beyond simple baselines. The test is also thin by my own pass lines. The full report is fork_az/taste/t1/REPORT.md, and the pass lines were written first in PASS_LINES.md.

**Data**
- I used 87 decisive twin pairs (one package has at least 3x the npm downloads) from 18 groups of night2/a, with 172 packages queried.
- The label is "more npm downloads wins". I also used package age and number of versions as side signals.
- Features were token count, size with helpers, AST size, compressed size, branches, loops, distinct built-in calls, helper calls, throws-less, handles-more, crowd agreement on rare inputs, and time per call.
- Error bars come from a bootstrap over groups, and random label flips gave 49–51% for every feature.

**Pass lines**
- D1 (at least 25 groups) failed: 18 groups.
- D2 (at least 80% of pairs really the same job) failed: I read 30 pairs and about 22 were the same job, so roughly 79%. The weakest group is json_parse.
- P2 failed: the combined logistic model (leave-one-group-out) scored 59% [44,71]. The best simple baseline, "more versions wins", scored 66% [56,77]. The difference is -7.5 points [-22,+6].

**What predicts selection**
- Package age (65%) and number of versions (66%) predict the winner as well as or better than any code feature. On near-equal-popularity pairs, "older wins" is 77%.
- Three features passed the letter of P1 (interval above 50% on all pairs, and at least 55% on both controls), but the first two of them are explained away:
  - **More loops win, 63%:** this falls to 49% when lodash is removed.
  - **Bigger size with helpers wins, 62%:** this falls to 51% without lodash. Lodash is 26 of the 87 winners, with tiny own source and big helpers.
  - **Smaller own source wins, 66% [56,74]:** this holds at 64% [50,74] without lodash, but it is no better than package age, and the helper-inclusive size points the other way. So shortness is not shown to be elegance. The R4 warning is neither refuted nor confirmed.
- Throws-less and handles-more lean the right way at 59%, but the intervals include 50%.
- Crowd agreement on rare inputs (53%) and branch count show nothing.
- Cost (time per call, 53%) shows nothing: faster code was not what the world picked.

**Limits**
- Download count mostly measures who depends on a package (array-flatten has 310M downloads because express uses it), not a real choice between twins. The registry metadata cannot remove that.
- I could not use later-version rewrites or re-export/copy signals: there are no local multi-version data, and the registry gives no dependents.
- I built a local dependents count (localdeps.json) but did not use it.
- The hand-check was one reader (me), and about 20 features were tested in both directions, so one or two intervals above 50% are expected by chance.

**3 best next ideas (untested proposals)**
1. Compare inside one package: an old function against its later rewrite, or two exports with the same job. Popularity, age and brand then cancel. This needs old tarballs, which are not allowed now.
2. Use a cleaner "someone chose" signal: cases where a popular package swapped its own helper for another, found in dependency history.
3. Make the twins by proof (the prover rewrites a function in behaviour-preserving ways) and test whether the system prefers the one with proved lower cost. That needs no popularity label.

**Drop this line if** a re-run with at least 40 groups and a within-package label still shows no code feature above package age. Then crowd selection is a dead label source, and taste must come from proved cost and structure.

**Safety:** I fetched only npm registry metadata. Third-party code ran only under node --permission, one process at a time at idle priority, and nothing is left running. Outputs are a few MB.

Files are in C:\Users\ilver\Desktop\AI\fork_az\taste\t1\:
- REPORT.md
- PASS_LINES.md
- analyze.out
- results.txt
- pairs.json
- npm.json
- cost.json
