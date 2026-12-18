# Rounds 2-5 (2026-12-06): wild ideas, all proposals. No breakthrough.
| id | idea | result |
|---|---|---|
| N2-A | twin-trained encoder (487 pairs) | FAIL: 36% = untrained 36% = shuffled 34%; word overlap 43% |
| N2-B | build from behaviour memory | FAIL: 31% vs finding 27%; real building ~3-7% |
| N2-C | proof soil / fog proof | FAIL: 0.3% repeats; fog closed 0/35 hard goals (sound) |
| N3-A | twin factory | running at time of writing |
| N3-B | memory growth + repair | growth real but slowing (12/17.5/23/26% at 300/600/1200/2400); repair FAIL (2/240) |
| N3-C | proven-law fingerprints | stopped: only 17% of functions have any proven law |
| N3-D | 10 new ideas | none tested; kill line: only 57-62 runnable bug pairs |
| N4 | closure extractor (build) | WORKS: 85% of pool functions standalone+verified; bug pairs 34% (fail line 60%) |
| N5 | test-free bug judge, crowd pull | FAIL: only 146 usable pairs; "longer = fixed" 82% beats every behaviour signal; no pull |
Pattern: coverage walls (helpers, this/closures, proofs only 15-26% of functions, generic probes show a change in 14% of bug pairs); behaviour signals are weak; memory/finding scales with size but slowly.
