time: 2026-12-07T16:08:58.869Z
source: agent-a7bf138c923099840.jsonl
(helper output, saved verbatim; not owner text)

PI (arena B: planter vs finder) is finished, and it FAILED. The early kill line was hit. Full report: C:\Users\ilver\Desktop\AI\fork_az\pi\REPORT.md. Pass lines were written first in PASS_LINES.md in the same folder.

**Main result.** On 470 held-out real bug pairs (90 repos, split by repo, never seen by finder or planter), the finder after 4 self-play rounds found 22.5% within 8 queries. The E6 breaker found 18.7%, so the relative gain is +20.1% (95% CI +8.8% to +35.8%). At 32 queries it was 29.2% vs 24.0%, +21.4%.

**Why this is not a pass.** The learning did nothing.
- A finder that does not learn (one query from each strategy in turn, random inside each strategy) gets 22.4%, which is +19.4% over E6.
- A finder trained on shuffled data gets 22.4%.
- Finder minus the no-learning finder is +0.1 points (CI -0.8 to +1.1) at 8 queries.
- Random-boundary alone is not better than E6 (+3.5%, CI -8.4% to +17.3%).
- The gain over E6 comes from mixing strategies in random order instead of E6's fixed order, not from self-play.
- Real held-out success at 8 queries by round: 21.5, 21.3, 21.3, 21.3, against 22.4 for round 0. The round-2 kill rule is hit, and P2 (shuffled control flat) fails.
- On held-out planted bugs the learned finder (53.9%) is below plain round-robin (58.4%).

**Planter side.** Of 3,496 planted bugs (a random part of a 7,904 pool; I stopped there because the PC was busy), 1,477 were valid, 1,890 showed no difference on any input, and 129 did not load.
- Only 15% of the 542 real train-repo fixes are a small single edit of a kind the planter can plant. The rest are bigger rewrites.
- Of the valid plants, 63% have a kind that is at least 2% of real fixes. Only 8.9% have the exact same abstract token edit as some real fix.

**Hand check.** I read 20 random held-out pairs where the finder's chance was at least 50%. All 20 are real behaviour differences. Six of the 20 are one side throwing a TypeError on a guessed input while the other returns a value. A few labels are noisy (humanize-duration language functions, a semver rewrite, a vfile-location rename).

**Limits.**
- The ceiling is 39.6%: only 186 of the 470 pairs can be separated by any input in the E6 stream.
- The E6 baseline here is the native order of the E6 search stream only.
- The CI is wide, about ±14 relative points.
- More planted bugs or new strategies would be a new test.

**Safety.** All third-party code ran under node --permission with no writes or child processes, a cleared environment, and network blocked. Everything ran at Idle priority with 2 processes. My processes are stopped. I changed nothing in e2e/, pv4/, night*/, Lean or Ilvera OS. The pi folder is 200 MB and disk C has about 110 GB free.
