# combo1: one builder with switchable parts (harness + smoke + first library signal) (2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session checked: 4 bench files x 40 programs; library signal files: base 2/10 built, lib 1/10, 0 WRONG: match.)

## Summary
1. Harness in toyworld/combo1: one runner, a config file switches each part; standard row per program (built / WRONG / can't+reason / checks / ms).
2. Benchmark: 4 fixed lists x 40 programs: sizes 3-11, 12-25, 26-40 (= scale1's 40), 41-60 (fresh, never trained on).
3. Parts: draft (top / sketch from diffuse1 snapshot), review (rounds, fixes), library (learned from train shards, Stitch-style, top 120), bottom-up (deeper bank up to 11 nodes), value (placeholder / bigwish1's), questions (q3 / fix2 / edge / fix2+edge), cache.
4. Grid runner, factorial config maker and summary with main effects + pairwise INTERACTIONS work (tested with 1 process only).
5. Smoke: every flag changes behaviour; 0 WRONG in all 18 smoke runs (except the old q3 question set: the known "\u0000" case).
6. Library signal on 10 big: base 2, lib 1, 0 WRONG: NO signal. On 40 mid (12-25): base 14, lib 16: inside noise.
7. Library pieces mostly copy the generator's habits; learned-piece-of-any-size is propose1's job.
8. Bug found and fixed during smoke: library slot placeholders not replaced.
9. Pass lines: H2 H3 H5 H7 PASS; H1 FAIL (q3 config's known WRONG), H4 not as written (1 process), H6 FAIL (no library signal).
10. The full grid is NOT run yet (CPU full). Nothing here says which combination is best.

## Run a grid
`cd toyworld/combo1; node mkfactorial.ts lbr LBR` (letters D sketch, R review, L library, B bottom-up, V value, Q edge questions); `node grid.ts lbr 4 b1,b2,b3,b4 40`; `node summ.ts lbr`.

## Files
gen.ts, model.ts, sketch.ts, lib.ts, run.ts, grid.ts, mkfactorial.ts, summ.ts, bench/, configs/, plug/, results/, PASS_LINES.md.
