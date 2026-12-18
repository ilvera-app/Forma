time: 2026-12-06T20:33:31.891Z
source: agent-ac252b51b732d34c3.jsonl
(helper output, saved verbatim; not owner text)

R4 is written: C:\Users\ilver\Desktop\AI\fork_az\research\R4.md. I only read the existing REPORT.md files and ran nothing. I did not open the e2e or pv4 folders beyond their reports. Every number is copied from those reports and not rechecked.

**What the history says**
- **What worked:** every real-data win used the exact judge inside the search (gc1, gc2 T3, dx1, tl1, bt1 restart, jepa1 "guess three, check"). The gc5 rule-checking (9 of 16 real bugs found) is a real but mixed win: it also raises 133 false alarms on 159 clean functions.
- **What failed:** every learned part on top added about 0 to +0.02 (gc1 ranker, nc1 policy, rf1, lp1). Learned parts trained on planted or tiny data all failed on real data.
- **Data size:** the failures sit at dozens of independent examples (16 bugs, 181 functions, 186 roots, 487 pairs). That is a data problem, so the owner is partly right: an arena that makes many examples addresses it.
- **Used wrongly, not refuted:** c-twin (tested on planted one-edit bugs), the rule pickers (trained on planted bugs), self-training l3/t1 (186-root test, noise of about ±5), and J1 (practice rounds never ran).
- **Weak ideas:** transplanting model layers, test-time training, the tiny recursive core, and learning "meaning" from twins.
- **Warnings for the arena:**
  - Toy skill has not carried to real code in ten or more tries.
  - Real fixes are longer than the buggy code in 82% of cases, so a shorter-wins elegance rule rewards the bug unless the judge is complete.
  - Plain finding in memory rebuilds 27%, against under 3% for real building (night2/b). Random chains already score 25%, so many "reused" pieces do nothing.
  - Generic probes show a change in only about 27% of real bug pairs.

**What the arena can use.**
- Reusable: lw1/mg2 interpreter, cp1 recordings, the night2/a pool plus night4 extractor (84.6% verified), dx1/nc1/tl1 search, bt1 restart, f1 zaug, rs1 e-graph, night1 behaviour fingerprints, pv4 on a small slice only.
- Chain to build first: judge, guided search, real-pool tasks, library, fingerprints, e-graph merge.
- Learned net last: it has added about nothing so far.
- Proof as a general reward: no (67 of 181 functions; only 15-26% of the pool).

**The three hypotheses ("A used wrongly, would work with B"), each with a test.**
1. **Self-training plus real-pool tasks plus dx1 repair and restart.**
   - Test: 3 rounds of library growth against a frozen-library control, on 240 strictly held-out targets.
   - Pass: +5 points and more than 2 paired SE over the frozen control; the shuffled-label control stays flat.
   - Kill: round 1 gains +1 point or less.
   - Risk: night3/b growth already slows (+5.6, +5.6, then +2.7 per doubling).
2. **gc5 run-the-rules plus a behaviour-crowd filter as the "breaker" player.**
   - Test: 16 real bugs and 159 clean functions.
   - Pass: at least 6 of 16 found with at most 40 alarms of 159; a random-pool filter control must fail.
   - Second look: the 1,012 bug pairs.
   - Risk: only 16 bugs, and the earlier crowd judge scored 44%.
3. **Elegance only after a strong breaker.**
   - Count first: among bug pairs the generic probes cannot separate, how often the buggy code is shorter (expected about 58% of pairs end up preferring the bug).
   - Pass: the breaker separates at least 50% of the pairs, up from 26.6%.
   - Control: the night8 diff-seeded inputs, which gained nothing.
   - This decides what the arena may use as a reward.

**Drop the fork if:**
- Round 3 of test 1 gains less than +2 points over the frozen control and random chains.
- The breaker stays under 40% and the exhaustive toy domain is too trivial.
- After the whole chain is built, README test F4 (rebuilding held-out real functions) stays below the 27-31% memory baseline.

The file also has the full table of about 40 ideas (toy result, real result, likely real reason, concept or use) and a section on where each combination would repeat a known failure.
