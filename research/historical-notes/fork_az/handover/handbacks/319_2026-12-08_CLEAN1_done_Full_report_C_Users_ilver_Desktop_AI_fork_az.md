time: 2026-12-08T02:08:24.122Z
source: agent-ac4660fa5876f8aaf.jsonl
(helper output, saved verbatim; not owner text)

CLEAN1 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\clean1\REPORT.md. Raw tables are in results.md and the hand check is in handcheck.md, both in the same folder. grow1, prove1 and g2 were not touched (I used copies).

**Verdict (plain)**
- On T1 the audited growth curve is still about +5 to +6 points per doubling with twin+vote. It does not collapse. On T2 it is small, +1.5 to +2.2 per doubling, so there the real gain is below 3.
- Removing the quarantined units changes nothing. Not quarantined vs all: 38.8 vs 38.5 at all, slope +7.1 vs +7.0. The 5-7% bad or flaky units did not make the old curve.
- Audited-only memory is much lower, 32.1 vs 38.5 at all (variant b_D below). This is memory loss, not error removal. 1,191 of the 2,447 old pieces were never audited by PROVE1, and they are the most useful pool. A random subset of the same size loses only 1.5.
- Copies are not proven to be the cause. The smallest audited memory (T1+, one piece per related-copy family, audited only, 3.4k pieces) reaches 22.3. A random 3.4k subset of all pieces reaches 26.1. The gap is -3.9 [-8.6, +0.7], so the interval includes 0. The old slope minus this memory's slope is +2.0 [0.4, 3.8].
- The strict audited memories also cover only about 1.5 doublings (pools end at 3.4k-4k), so their slopes are less certain.

**Setup**
- Memory is now widened behaviour classes (probe row + 1,154 fresh answers). That gives 10,285 new classes plus the 2,447 old pieces.
- Variants: a = all; b = not quarantined; c = T1+; d = T1+ with one piece per related-copy family (families = same class, or source overlap above 50%).
- For b, c and d, K = unaudited old pieces kept, D = dropped.
- Control = a random subset of all pieces at the same size.
- Targets, strict removal and sizes are as in grow1: same 240 T1 + 240 T2 targets, sizes 600, 1.2k, 2.4k, 5k, 10k, all. I used 8 draws per size and 2 at all.
- Check: all-pieces find at all gives 33.8, same as grow1. Twin+vote at all gives 38.5 vs grow1's 39.2.

**T1, twin+vote (rebuilt % at all, oracle, slope per doubling with 95% interval)**

| variant | pool | at all | oracle | slope | random same size |
|---|---|---|---|---|---|
| a all | 12651 | 38.5 | 45.8 | +7.0 [5.3, 8.6] | - |
| b_K not quarantined | 11945 | 38.8 | 45.8 | +7.1 [5.4, 8.9] | 37.4 |
| b_D audited only | 10780 | 32.1 | 38.3 | +6.0 [4.6, 7.4] | 37.0 |
| c_K T1+ with old kept | 5215 | 33.1 | 37.5 | +6.5 [4.7, 8.3] | 30.5 |
| c_D T1+ audited only | 4051 | 25.6 | 28.7 | +4.9 [3.0, 6.7] | 27.6 |
| d_K one per family, old kept | 4210 | 24.6 | 28.7 | +5.3 [3.3, 7.0] | 28.5 |
| d_D one per family, audited only | 3382 | 22.3 | 26.2 | +5.0 [3.1, 6.7] | 26.1 |

- The same table for find and vote is in results.md. d_D find slope is +4.1 [2.4, 5.8].
- T2 twin+vote at all: a 11.5, b_K 10.0, b_D 10.2, c_D 5.8, d_D 5.6. Slopes: a +2.2 [1.4, 3.1], b_D +2.2, c_D +1.5, d_D +1.5 [0.5, 2.7].
- Fresh-checked T2 (also right on the 1,154 fresh inputs) is about 1 to 1.5 points lower: 10.0, 9.2, 9.2, 4.6, 4.2 for a, b_K, b_D, c_D, d_D.

**Pass lines (written first, in PASS_LINES.md)**
- P1 PASS: b_D slope +6.0 [4.6, 7.4].
- P2: not triggered on T1. It is triggered on T2, where the gain per doubling is below 3.
- P3 passes only in a narrow sense: a minus d_D = +2.0 [0.4, 3.8]. Quarantine alone explains nothing (-0.2 [-0.9, 0.6]). Copies cannot be separated from "smaller pool".
- P4 FAIL: audited vs random same size at all, twin+vote T1. Results by variant:
  - b_D: -4.9 [-10.7, -0.4], clearly worse than random.
  - c_D: -2.0, d_K: -3.9, d_D: -3.9. These are below my -1 line, but the intervals include 0, so not proven worse.
  - b_K: +1.3 and c_K: +2.7, both fine.
- P5 PASS exactly at the 70% line (hand check, my reading, 20 per variant at all):
  - a 15/20, b_D 15/20, c_D 14/20, d_D 14/20 real independent twins.
  - Flags are probe coincidences (different job, same answers), Node path ports and library forks. The copy filter does not remove these.
- P6 MIXED: audited memory does not clearly remove false friends.
  - T1 twin+vote 2.4k to all, lost/gained: a 5/42, b_K 7/38, b_D 1/38, c_D 1/2, d_D 1/2.
  - 5k to all: a 6/20, b_K 2/19, b_D 2/10. Counts are small.
- P7 PASS: picker gap (oracle minus twin+vote) at all is a 7.3, b_K 7.1, b_D 6.2, c_D 3.1, d_D 4.0. The audited gaps are smaller because small pools have lower ceilings. Picker gain over find at all: a +4.7, b_D +5.0, d_D +2.3.

**Limits**
- The unaudited old pieces were not audited tonight (needs node runs).
- T1 targets are old pieces with no fresh answers, so fresh questions help only on T2.
- Families use source overlap only. Same repo, author or dependency links across different classes are not used.
- BUILD, repair, K2 and embeddings were not run.
- No processes of mine are left running. One run ended with two of my processes sharing a different cache file each, so there was no cache race.
