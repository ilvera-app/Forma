time: 2026-12-08T15:45:27.809Z
source: agent-a5acef2220de2fd63.jsonl
(helper output, saved verbatim; not owner text)

FETCH1 is finished. Steering the fetch by the missing-knowledge list did not beat random fetching of the same size.

All files are in `C:\Users\ilver\Desktop\AI\fork_az\guided\fetch1\`. The full report is `REPORT.md`, and `results.md` has every table with intervals. I added one line to `fork_az/MASTER.md` section 6 for the start, the farm stop and the final result. Nothing is running.

**Main result.** At equal pieces (1,508 each), the steered arm (S) minus the random arm (R) is +0.7 [-1.3,+2.7] on T1 and -0.7 [-3.3,+2.0] on T2. The pass line was +2.0 with the interval above 0, so F1 FAILS.

| line | result |
|---|---|
| F1 S-R (T1 or T2, needed +2.0, interval above 0) | FAIL |
| F2 leak clean | not testable, because F1 failed (leak numbers are below) |
| F3 S vs name-only (needed +1.0, interval above 0) | FAIL: T1 +0.7 [-1.4,+2.7], T2 +1.0 [-1.3,+3.4] |
| F4 strong-twin coverage S-R (needed +2.0, interval above 0) | FAIL: T1 +0.8, T2 -0.4, T3 +0.5, all intervals include 0 |

- **More knowledge helps the usual way.** 1,500 to 2,000 new pieces add about +1.5 to +2 points, pooled over T1+T2+T3. S at 2,000 pieces gives +1.9 [+0.9,+3.0] over old memory. R at 1,508 gives +1.5 [+0.6,+2.5]. That is the log-linear line, and steering does not change it by any size I can see.
- **Steering is cheaper per piece, not more useful per piece.** S needed 0.22 MB per piece against 0.66 for R and 0.93 for popularity. It yields 0.56 pieces per package against 0.32 for R. Extra rebuilt targets over old memory (of 880): S 17, name-only 13, R 14, popularity 1. At equal pieces the target gains are not different.
- **Popularity was the worst arm.** It fetched big framework packages. Not pre-registered, but S beat it at equal download size by +1.5 [+0.5,+2.6] pooled.
- **Coverage of the missing wishes is small.** The first 2,000 steered pieces close about 4.5% of the 3,760 missing experience wishes; R closes 3.2% at 1,508. That would be a 100k-piece job, not 2k.

**Leak check (clean).**
- The steering code reads only `wishes.json`. Missing wishes were counted against non-test memory, test-family wishes were dropped, and neighbour pieces from test libraries were removed.
- Strict removal dropped pieces tied to a test target at 20.8% for S, 27.1% for R, 11.4% for name-only and 27.1% for popularity. S did not pull in more test relatives than random.
- Deleting same-name pieces from old and new memory lowered every arm by about 6-7 points, including old memory alone. S-R stayed T1 +0.4 [-1.6,+2.4] and T2 -2.4 [-4.9,+0.1], so S does not live on same-name copies more than R.
- I read 40 flipped targets by name only, not code. 36 gained and 4 lost. S: 20 gained, 2 lost. R: 16 gained, 2 lost.

**What was run.**
- **Ingest.** 14,064 packages from a pool of 68.6k unseen npm packages. 6,573 pieces verified; 5,991 passed T1 (8.9% quarantined). 2.75 GB downloaded against the 8 GB cap, disk never below 99 GB, about 2 hours of wall time.
- **Check and evaluation.** The G2 farm code was copied. The PROVE2 T1 check was run inline, plus a widened class key. Evaluation used frozen T1 (240), T2 (240) and T3 (400), strict removal applied to the new pieces too, the twin+vote picker, and a paired bootstrap over libraries.

**Limits.**
- **Smaller budget than asked.** It was not 3,000 per arm. Final arm sizes: S 2,000, name-only 1,892, R 1,508, popularity 1,002. Yields collapsed, so I set caps and a stop rule in amendments written before any result. Main pairs use equal pieces: S-R at 1,508 and S-N at 1,892.
- **Low power.** With 240 targets per set the noise is about ±2 points. A true +1 point steering gain would not show.
- **Metadata gap.** npm returned 429 (rate limit) when I fetched package metadata too fast. Metadata covers only 27k of the 68.6k pool, so packages without it are ranked by name only in S, which can only weaken S. Popularity has no download count for scoped packages (treated as 0).
- **Pieces not audited.** The new pieces got only the PROVE2 T1 check. There was no gen3 audit, no comparison against the original package, and no independent error-rate audit. The 99.99% target does not apply to them.
- **My scripts.** Every number comes from my scripts. The hand check was of names only.

**Untested ideas** (REPORT.md has them): steer by popular behaviour classes instead of missing words, probe small packages before fetching, or fetch big and cheap (steering is about 2.5x cheaper per piece), 20-40k pieces for about +10 points.

I did not touch e2e, pv4, night*, g2, k1, prove2, system2, the Lean kernel or Ilvera OS. The package downloads were deleted after extraction.
