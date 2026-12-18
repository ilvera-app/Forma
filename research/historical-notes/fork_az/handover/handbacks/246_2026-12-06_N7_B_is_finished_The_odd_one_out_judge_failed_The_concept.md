time: 2026-12-06T07:00:49.765Z
source: agent-a566b163b1c12c4b7.jsonl
(helper output, saved verbatim; not owner text)

N7-B is finished. The odd-one-out judge failed. The concept saturation test shows no flat part yet, but more data helps only a little. The full report is in C:\Users\ilver\Desktop\AI\night7\b\REPORT.md, and the pass lines I wrote before any number are in PASS_LINES.md in the same folder.

**1. Odd-one-out judge for bugs: FAIL.**
- It failed the early kill line. Pairs with at least 3 twins and a usable crowd call: 26 (the line was 40; it did have 18 repos against a line of 15). Everything below is therefore exploratory, with no verdict.
- Twin coverage is the same wall night5 found. 43 of 146 pairs have any twin, 37 have at least 3, and 26 have a crowd call. Only 25 pairs get an answer.
- The judge ("fix agrees with the crowd, parent is the odd one out") is right on 11 of 25, which is 44% (95% CI over repos 21-67%).
- The baseline "fix = longer version" gets 92% (CI 80-100%) on those same 25 pairs. The judge is 48 points worse (CI -76 to -19).
- A looser twin rule (similarity at least 0.7, at least 2 twins) gives the same picture: 50% for the judge against 86% for the baseline.
- Hand check:
  - The judge and the baseline disagree on 16 pairs. The judge is right on only 2 of them, and one of those 2 is a type-only edit that is not a bug fix.
  - I read the diffs of 11 of the 14 pairs where the judge is wrong. In all 11 the odd one out is the fix. Eight of them add a guard or special case, and 3 are bigger rewrites.
  - The crowd copies the common simple version, which has the same bug.
- The random-crowd control almost never gives an answer, so it does not count as a control.
- I did not extend the pairs with the night4 extractor. The other verified pairs throw or are identical on the generic probes, so there is nothing to extend, and the twin pool is unchanged.

**2. Concept saturation (night2/a, 6,845 functions, 26 hand-named groups with at least 4 members).**
- **Examples per concept (passes):** retrieval score (MRR) with behaviour matching goes 0.110 at 1 example, 0.172 at 2, and 0.224 at 3. The gain from 1 to 3 is +0.114 (CI 0.073-0.158). Words show the same direction. Random decoys give only 0.001-0.004, so it is not just more tries. Groups have 4 to 8 members, so nothing is known beyond 3 examples.
- **Memory size:** a bigger candidate pool makes finding the right function worse with this score. For behaviour matching with 3 examples, MRR is 0.403 at a quarter of the pool, 0.315 at half, and 0.224 at the full pool.
- **Number of distinct concepts:** not tested cleanly as its own axis. In a nearest-neighbour memory, extra concepts only add wrong neighbours, which is the memory-size effect above.
- **Coverage (the share of functions that have a behaviour twin in a random memory of N functions):** it keeps growing, about +6 points per doubling, with no flat part. For functions that can have a twin, it goes from 17.7% at 500 functions to 41.6% at all 6,845. Going from 3,000 functions to all of them adds +7.0 points (CI 6.3-7.8). The "saturated" line is not met.
- **Twin quality:** my hand check of 24 random twin pairs (one reader) found 6 clearly the same meaning, 2 related, and 16 not. A giant cluster of 750 junk twins inflates the curve. Without it coverage is lower (30.4% at the full pool), but the same growth shows. Real same-meaning coverage is clearly lower than these curves.
- **Extrapolation (functions that can have a twin, with the giant cluster):**

  | Model | At 2x data (13.7k functions) | At 5x data (34k functions) |
  |---|---|---|
  | Saturating curve, bootstrap range | 0.52 (0.48-0.55) | 0.65 (0.60-0.69) |
  | Power law | 0.54 (0.49-0.58) | 0.72 (0.67-0.77) |
  | Plateau model (fits the data best) | 0.46 | 0.48 |
  | Plateau model, without the giant cluster | 0.35 | 0.37 |

  The two curves I wrote down before the run fit badly at the ends, so I added the plateau model. The bootstrap ranges show only sampling noise. The models disagree by more than those ranges, so nothing beyond about 2x the data is known. The data cannot tell a plateau from slow growth.
- **Not tested:** real rebuild (writing code from a twin), concepts beyond small popular npm helpers, other languages, and big functions. There are only 26 groups, so the error bars are wide.

**Safety.** No third-party code was run this round. I only read stored night5 probe outputs and the night2/a data, with no downloads and no writes outside night7/b/. CPU use was low priority and one thread. All my processes have ended. e2e/, pv4/, the Lean kernel and Ilvera OS are untouched. Disk C has about 110 GB free.

Other files in C:\Users\ilver\Desktop\AI\night7\b\: t1_run.py, t1_an.py and t1_head.py (twins and judge), t2_run.py and t2b.py (saturation tests), t1_res.pkl, t2_res.pkl, the logs, and twin_handcheck.txt (the 24 hand-checked twin pairs).
