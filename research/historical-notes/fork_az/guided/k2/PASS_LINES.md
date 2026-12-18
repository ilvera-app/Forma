# K2 pass lines (written BEFORE any result, 2026-12-07)
Set: night3/b/job3.json, 240 strict held-out targets, k=20, same unseen inputs, same REBUILT rule (>=99% all, >=95% informative).
Baseline: night3/b res3.jsonl BUILD = 72 (30.0%); FIND 64.
Method K2 = backward decomposition (residual tables; depth<=3; structure split; case split), program must fit all 20 examples.
- K1: K2 rebuilt >= 82 (BUILD + 10).
- K2: hand check of 20 K2-only successes (not solved by BUILD): >= 70% real compositions (no copy, no constant wrapper, no near relative).
- K3 controls: forward-only chains at equal time must be <= K2 - 7; shuffled-example outputs ~0; random decomposition (random g, not residual-guided) <= half of K2 gain over BUILD.
- Early kill: after first 60 targets (by tid), if K2 solves <= 1 target BUILD+FIND did not, stop and report failure.
Controls run on a subset if time is short; said plainly in the report. A fail is a fail.

## Added 2026-12-07 on request of coordinator (growth question). Written before any composition number; the single-piece oracle curve was already computed (oracle_single.py) when this was written.
- Oracle = a program exists in memory subset that is correct on unseen inputs (>=99% all, >=95% informative), picker ignored.
- Sizes for compositions: 600, 1,200, 2,447 (same random subset of old memory in my search and in numpy). 5k/10k compositions: NOT run if too slow; then "not decided".
- COMPOSITION-NEW = a composed program (chain, structure, case split, deeper) is correct on a target where NO single piece of the same subset is correct.
- G-line: composition grows faster than single pieces if COMP-NEW(2447)/COMP-NEW(600) >= 2 x SINGLE(2447)/SINGLE(600) AND COMP-NEW(2447) >= 10 targets (of 240).
  Otherwise: "composition adds little / growth capped by memory". Chains that are just "single piece + a no-op piece" do not count (they are counted only where no single piece works).
