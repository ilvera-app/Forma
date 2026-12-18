# Learned splitter: test report (toy world, 2026-11-22)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## The question
Can a small learned model pick the split (instead of searching), with about 1 proposal per wish, without getting worse when programs get bigger?

## Answer in one line
In this toy world: yes. The model picked 1 split per wish, solved 100% of the 7, 8 and 9 part wishes, with 4-7 checks instead of the search's 99-164 checks (median). 0 wrong programs. All 5 pass lines passed.

## What was built (all in toyworld/splitter/)
- dump.ts: same language and same search as engine.ts (x, y, 0..3, add, if; wrap at 256; library = 66 pieces of up to 4 parts). Makes training data: for each wish, ALL splits the search proves work at the shallowest depth. Training uses only wishes from programs of up to 6 parts (307 wishes, plus loose versions and their child wishes = 10,555 training wishes). 74 wishes of 5-6 parts held back (val6). Test: 300 random wishes each of 7, 8, 9 parts (never trained on).
- splitter.py: model and generator.
  - Model: tiny network (8,197 numbers, jax on CPU, about 2 minutes training). For each of the 132 possible splits (add with a known piece, or if with a known piece as condition) it looks at simple facts about the child wishes (how many different numbers, depends only on x or only on y, straight-line fit, ...) and gives a score.
  - Generator: level by level; all open wishes of one level get their proposal at the same time. A wish is finished only by an exact check: a known piece matches every cell it cares about.
  - Variants: (a) k=1, no going back; (b) k=2, 4, 8 side by side; (c) k=1 with fallback to engine search.
  - Non-learned rule for comparison ("children with the fewest different numbers").
- verify.ts: checks every returned program with BOTH core.ts evaluators (behavior, behavior2).
- PASS_LINES.md: written before the test was run. Language: the exact engine.ts language.

## Results [TESTED]
Checks counted as in engine.ts: 1 per wish looked at + 1 per split tried.

| wishes | k=1 solved | k=1 checks (median) | k=1 rounds | k=8 solved | engine checks (median / mean) | engine depth | rule (not learned) solved |
|---|---|---|---|---|---|---|---|
| 6 parts (held back) | 74/74 | 4 | 1 | 74/74 | 11 / 33 | 1 | 77% |
| 7 parts | 300/300 | 4 | 1 | 300/300 | 136 / 120 | 1 | 11% |
| 8 parts | 300/300 | 6 | 2 | 300/300 | 99 / 1,045 | 1 | 54% |
| 9 parts | 300/300 | 7 | 2 | 300/300 | 164 / 776 | 1 | 14% |

- Wrong programs: 0 of 4,189 (all variants, both evaluators; also 0 with a third evaluator in Python).
- k=2/4/8 also 100% but cost more checks (9, 13, 21 at 9 parts). Fallback never needed on 7-9 parts.
- Extra test AFTER the pass lines (not part of them), 300 wishes each: 10 parts k=1 300/300, median 6 checks (engine 1,278). 11 parts k=1 299/300, median 9 (engine 1,840); k>=2 300/300; with fallback 300/300, mean 25 checks (engine mean 4,373). 0 wrong of 2,517.

## Pass lines
1. 0 wrong programs: PASS (0 of 4,189).
2. k=1 solve rate on 9 parts within 5 points of 6 parts: PASS (100% vs 100%).
3. With fallback, checks at 9 parts at most 1/5 of the engine: PASS (median 7 vs 164, mean 6.4 vs 776).
4. k=1 median rounds at 9 parts at most engine depth + 1: PASS, just on the line (2 vs 1+1).
5. k=8 solves at least 99% of 9 parts: PASS (100%).

## Real examples
1. Solved, 9 parts (row x=0: 1 6 11 16, other rows 2 8 13 18): 2 rounds, 7 checks (engine 619): `if (if x then 0 else 1) then (y + 1) else (if (if y then 1 else y) then (y + 3) else 2)`. Hand check x=7, y=3: wish 6, program 6.
2. Solved, 8 parts: 2 rounds, 6 checks (engine 23): `if (if x then 0 else 1) then (3 + 3) else ((x + y) + 3)`.
3. Failed: the only k=1 failure, 11 parts. Picked "add (x+1)"; after 5 levels one piece was still not a known piece -> "can't" (not wrong). k=2 found: `if (x + x) then (if (if y then 0 else 1) then (x + 1) else (x + x)) else (if (if y then 1 else y) then (2 + 3) else (3 + 3))`.
- Non-learned rule failure on a 7-part wish ("add 1", child not buildable in time); learned model solved it: `if (if x then 1 else x) then (if y then y else x) else 1`.

## Honest limits
- Toy world small and easy for a splitter: 132 possible splits per wish, about 15 work in training. Test wishes need only 1-2 levels (3 at most). Deeper trees not tested.
- The model gets HAND-MADE facts about the child wishes; these do much of the work. It does not look up whether a child is a known piece (that would be hidden search), but it computes all 132 children to score them (cheap, not counted as checks).
- Programs correct but NOT small: 9-part wishes -> about 16-part programs (7: 9.4, 11: 19.9); about 1 level more than the shallowest. Taste not trained.
- Test wishes are new, but their child wishes can equal small training wishes.
- A generator bug found in the first test run (k=8: 2 false "can't" at 9 parts: a split pointing only to already-checked wishes was not looked at again). Fixed and re-run; pass lines unchanged; k=1 numbers unchanged.

## TESTED vs PROPOSAL
- TESTED: everything in Results and examples (engine.ts toy language, sizes 7-11).
- PROPOSAL: deeper trees, bigger language, a learned model without hand-made facts, real code with symbolic wishes.
- Proposed next step: smaller library (up to 3 parts) so trees must be 3-5 levels deep; check k=1 still holds; add "prefer small programs" to the training target.

## Re-run (CPU, about 5 minutes, in toyworld/splitter)
`node dump.ts`; `python splitter.py train`; `python splitter.py run test`; `node verify.ts test`; extra: `node dump.ts extra`, `python splitter.py run extra`, `node verify.ts extra`; examples: `python examples.py`.
