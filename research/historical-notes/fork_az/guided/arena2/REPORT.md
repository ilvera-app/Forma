# ARENA2: self-reconstruction on real members (2026-12-08)

## Short answer (final, 2026-12-08, after the CPU fix)
FAIL. The arena makes almost no new pieces and the held-out count does not move at all. Pass lines (PASS_LINES.md, written first, not moved):
- P1 (M3 >= frozen + 12 targets): FAIL. M3 = frozen = 56 of 240 (0 targets).
- P2 (M3 > random-shape macros): FAIL (equal, 56 = 56).
- P3 (M3 > random real members): FAIL (equal).
- P4 (reach at depth <= 3 doubles from round 1 to 3): FAIL. 77 -> 78 -> 78.
- P5 (hand check): FAIL (see below).
- KILL (round 1 gain <= +1): hit, gain 0.
- L (learned prior beats random prior by 5): FAIL (see part C).

## Per-round table (S0 = 400 real members, 257 arena members, 240 held-out, picker with 2 twin questions)
| round | arena rebuilt (of 257) | reach <=1 / <=2 / <=3 | new macros | held-out rebuilt: frozen / macros / random-shape / random real members |
|---|---|---|---|---|
| 1 | 77 | 72 / 76 / 77 | 5 | 56 / 56 / 56 / 56 |
| 2 | 78 | 73 / 77 / 78 | 0 (5 were repeats) | same pieces as round 1, so same result (not rerun) |
| 3 | 78 | 73 / 77 / 78 | 0 | same (not rerun) |
Without the picker (plain shortest wins): 53 in every column. No held-out target changed in any condition (0 of 240 differ from frozen).
Of the 77 round-1 successes: 42 are only text around x (colour codes, quotes), 30 are one twin piece, 5 are real compositions.

## Mid memory (S0 = 1,000), 80 held-out targets only
Arena round 1: 94 of 257 rebuilt, 4 macros. Held-out (first 80 targets): frozen 22 / macros 22 / random-shape 22 / random real 22. Same: no gain.
Memory 2,447 NOT run (arena at that size is about 40 times slower). Argument only, not measured: at full memory a macro of member m is a copy of m, which is already a piece.

## Part C (prior from frontier tasks), S0 = 400
Small budget = 6,000 pairs per target (about 19% of the 30,869 of the big search). On the 257 arena members the small search solves 77, the same as the big one, so the frontier (big yes, small no) is 1 task. Nothing to learn from. Held-out, same small budget: big search 56; random prior 54 and 51; prior from frontier 54; prior from all successes 53; shuffled prior 55 and 53. Learned prior = random prior. FAIL. Also: the expensive search is not needed here; the cheap one finds the same.

## Hand check
All 5 macros (not 20, only 5 exist): real: case:kebab(lodash:words(x)) for kebabCase. Doubtful or luck: takeRight = toArray(last(x)); lodash:reverse = Lowercase(uniqWith(x)); numericString = if voca:isNumeric then URL check else const; toInt = if to-milliseconds then parseInt. About 1 of 5 real, 4 of 5 odd. No gained held-out target exists to check.

## Honest reading
Self-reconstruction of real members from the rest of a small memory mostly finds twins and text wrappers. Real compositions are about 2% of members, and they repeat from round to round, so macros do not compound and add nothing the search could not already find. The only thing that helped in this whole study is the twin picker (full memory 62 -> 68 of 240; S0=400 53 -> 56). Notes: the held-out and arena parts ran at Normal priority (BelowNormal/Idle were starved by other jobs); an earlier arena set A (unique-tail members) gave 6 macros and was dropped.

## What was built (fork_az/guided/arena2/)
- asearch.js: BUILD search (night3/b copy) with per-target pools, macro pieces with provenance, 2-question twin picker, per-target conditions (frozen / macros / random-shape control / random real members) sharing one base search.
- drv2.py, rounds.py, analyze.py, partc.py (prior from frontier: written, NOT run), mk.py, mk2.py, find1.py. Design: memory S0 = 400 random real members; arena members outside S0 and outside the 240 held-out. Reason: with full memory a macro of member m is just a copy of m (already a piece).

## Measured
1. Picker (python, full memory 2,447, 240 held-out, strict removal): single best piece 62 of 240 (25.8%); with 2 twin questions 68 (28.3%). So the picker gives +6. This is a real, small gain.
2. Arena round 1, set A (328 members, the "tail" of the old target list; 229 alive): 32 solved. Only 6 new macros. Python check: this set is hard (full-memory single-twin 8.6% vs 30% for the 240 held-out) because the old list fills big libraries first.
3. Arena round 1, set B (257 random members from any library, S0 = 400): 77 solved (30%), reach by size of program: 72 with <=1 piece, 76 <=2, 77 <=3. Look inside the 77: 42 are only text around x (colour codes, quotes), 30 are one twin piece, and just 5 are real compositions of 2 to 3 pieces (e.g. case:kebab(lodash:words(x)); lodash:takeRight = toArray(last(x)) looks like luck). New macros: 5 (0 identical to an S0 piece). Macros agree with their member on 99.8% of 1,863 inputs.
4. Hand check (all macros, not 20, because there are only 5 or 6): about 2 of 5 look like real rebuilds (kebabCase; isHexadecimal = validator.isHexadecimal(head(x))); the others are odd programs (if numeric then URL-check ...). 14 of 20 not reachable: FAIL.

## What this says (partly argument, partly measured)
- Self-reconstruction yield of real compositions is about 2% of members (5 of 257). Round 1 therefore adds about 5 pieces to 400 (1%). A +5 point (12 targets) gain from that is not plausible; kill line (round 1 gain <= +1 point) would very likely be hit, but I did NOT measure it, so I do not claim it.
- Reach does not compound at round 1: depth <=3 is 77 of 257. Doubling (P4) needs rounds 2 and 3, not run.
- A member that is easy to rebuild from the others is exactly a redundant member, so its macro adds little. This is my argument, not tested (the RMALL ceiling condition was not run).
- Missing-knowledge list (d): 180 of 257 set-B members were not rebuilt; not analysed further.

## Not done
Held-out F0/M1/RC1/RM1, rounds 2 and 3, frontier prior test (partc.py), 20 gained-target hand check. No numbers invented for these.

## Next (proposal)
Run when the PC is free: ARENASET=B python -B rounds.py 1 3 400 (resumes; arena round 1 and 5 macros are saved in out/state_s1B.json), then analyze.py 1, then partc.py 1. About 3 hours at normal CPU.
