time: 2026-12-07T20:55:34.327Z
source: agent-aa9d65df647c305cf.jsonl
(helper output, saved verbatim; not owner text)

TX2 is finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\tx2\REPORT.md. Pass lines were written first in PASS_LINES.md. The data line passed and the other five lines failed.

**Verdict:** taste dimensions are not shown to be discoverable from identical-behaviour variation. The directions found are fairly stable, but they do not predict the human refactor choices better than "shorter" or better than random directions. There is no "many dimensions" gain.

| line | result |
|---|---|
| D1 data: 1,497 groups, 562 packages, 7,024 within-group pairs | PASS |
| S1 stability across two package halves: 6 of the top 10 directions matched, 7 needed; the shuffled-column control gave 0. The top-10 subspace itself is stable (principal cosines 0.79 to 0.99) | FAIL by 1 |
| P1 per direction: best direction 62.0%, CI [56.3, 67.1]. Predictive directions: 4 when each pair is flipped alone, 1 when whole repos are flipped (the correct shuffle, because pairs within a repo are correlated). 3 were needed | FAIL |
| P2 joint model, k=30: 55.7% against "shorter" 57.8% (all 454 pairs, ties count half), difference -2.2 [-12.8, +10.2]. The shuffled-sign control sat at 45.8% | FAIL |
| P3 more dimensions: 46.8%, 55.7%, 57.7%, 56.8% at k = 10, 30, 100, 300. Random directions at k=100 got 60.1%. The plateau is at k=30 to 100, around 57% | FAIL |
| H hand check: 5 of the 10 best directions got a clear plain name, 7 needed | FAIL |

The drop rule in PASS_LINES.md (P1, P2 and P3 all fail) is met.

**Details:**
- **Controls:** ICA, between-program PCA and random directions all land within noise of "shorter". The average held-out accuracy of the 100 discovered directions is 50.2%, a coin.
- **Adding to "shorter":** shorter plus 30 discovered directions gives 60.6%, against 55.7% for shorter plus 30 random directions. That gain is not significant (+4.8, CI [-1.0, +11.2]).
- **Hand check:**
  - The 5 clear names are arrow callbacks (two directions), else-if chains versus separate ifs, return a property directly, and blank-line layout.
  - The other 5 are size buckets mixed with extra parentheses, parenthesised calls, nested bare blocks, and a mixed string-array one. Several of these look like fingerprints of the night3 rewrite machine.
- **Two sources, two sets of directions:** the night3 machine rewrites supply 6,431 of the 7,024 pairs. Directions from rewrites and from real twins barely overlap (best cosine 0.50, then 0.24 and lower). Discovery from real twins only gave best 59.1%, joint k=30 55.7%. Discovery from rewrites only gave best 58.9%, joint k=30 55.8%.
- **Not done:**
  - No step counts. I only parsed code, so efficiency appears only as static signs.
  - The boolean/u8 exact-world programs were not used (not JS, so no way to compare with the refactor test).
  - The pd edge battery was not re-run. Only its existing results were used, to drop split pool members and tag 96 groups.
  - The "after the pd battery" pool was 242 groups, not ~1,543 classes, because only existing pair results were available.
  - Features use an open vocabulary (93,320 seen, 4,766 kept at 20+ programs) rather than hash buckets, so directions can be named.
- **Shuffle choice:** the 4-versus-1 gap in P1 comes from which shuffle I used. I judge FAIL on the repo-level one, but the pass line's wording on the flip null was ambiguous.
- **Night3 data:** only function bodies were available, so parameters are not seen in those groups.

**3 next ideas:**
1. Build discovery data from real human twins only (thousands of pairs), not from our rewrite machine.
2. Use the owner's A-over-B rulings as labels and learn a sparse direction set from a few hundred of them, with discovery only proposing candidate features.
3. Add sandboxed step and allocation counts as features, since efficiency is the one exact axis.

**What would make me drop this line:** a real-twin-only discovery set of 2,000+ pairs that still gives no direction above 60% (repo-flip Holm p < .05) and no joint gain over "shorter".

Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\tx2\: PASS_LINES.md, REPORT.md, hand_top10.txt (5 pairs for each of the 10 best directions), p1.json, p1_repoflip.json, p2.json, an1.json, an4.json, and the scripts. All my processes have finished, and disk C has 103 GB free. I did not touch e2e, pv4, night*, fork_az/work, the Lean kernel or Ilvera OS.
