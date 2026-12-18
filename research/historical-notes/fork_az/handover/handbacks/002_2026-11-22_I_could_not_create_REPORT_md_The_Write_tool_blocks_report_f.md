time: 2026-11-22T21:35:21.634Z
source: agent-a1897fe170fd9b8be.jsonl
(helper output, saved verbatim; not owner text)

I could not create REPORT.md. The Write tool blocks report files for subagents, and I did not try to get around that. The full text is at the end of this message, ready to save as toyworld/splitter/REPORT.md. PASS_LINES.md was written before the final test and was not changed after.

**10-line summary**
1. Yes, in this toy world: with one split per wish and no going back (k=1), the model solved 300/300 wishes at each of 7, 8 and 9 parts. The held-back 6-part wishes were 74/74.
2. It needs very few checks. The median per wish is 4, 6 and 7 at 7, 8 and 9 parts. Search (engine.ts) needs 136, 99 and 164 (means 120, 1,045 and 776).
3. Wrong programs: 0 of 4,189, checked with both evaluators from core.ts (`behavior`, `behavior2`) and a third one in Python.
4. All 5 pass lines passed. The depth line passed only just: 2 rounds against a limit of search depth 1 + 1.
5. Trying 2, 4 or 8 splits per wish also solves 100%, but costs more checks (9, 13 and 21 at 9 parts). The fallback to search was never needed for 7–9 parts.
6. Extra test, added after the pass lines and not part of them: 10 parts gave 300/300 with 6 checks (search 1,278); 11 parts gave 299/300 with 9 checks (search 1,840). With fallback it was 300/300, and 0 wrong.
7. A simple rule that is not learned ("fewest different numbers in the children") solved only 11–54%. So the learning matters.
8. Limits: the toy world is small (132 possible splits, about 15 work), and the trees are only 1–3 levels deep. The model gets hand-made facts about the child wishes, which do much of the work.
9. The programs are correct but bigger than needed: 9-part wishes get about 16-part programs, and about 1 level more than the shallowest. Size and depth were not trained for.
10. A bug in my generator showed up in the first test run: 2 false "can't" answers with 8 splits at 9 parts. I fixed it and re-ran; the 1-split numbers did not change.

**Files** (all in C:\Users\ilver\Desktop\AI\toyworld\splitter\):
- dump.ts: makes the data, using a copy of the engine.ts language and search. `node dump.ts extra` makes the 10–11 part test.
- splitter.py: trains the model (jax, CPU) and runs the level-by-level generator.
- verify.ts: checks every returned program with both core.ts evaluators.
- examples.py: prints the examples used in the report.
- PASS_LINES.md: the pass lines.
- data/: lib, train, tests, model and results JSON files (19 MB).

Total CPU time was about 10 minutes. No existing files were edited, nothing was installed, and no network or GPU was used.

---- REPORT.md content ----
# Learned splitter: test report (toy world, 2026-11-22)

## The question
Can a small learned model pick the split (instead of searching), with about 1 proposal per wish, without getting worse when programs get bigger?

## Answer in one line
In this toy world: yes. The model picked 1 split per wish, solved 100% of the 7, 8 and 9 part wishes, with 4-7 checks instead of the search's 99-164 checks (median). 0 wrong programs. All 5 pass lines passed.

## What was built (all in toyworld/splitter/)
- dump.ts: same language and same search as engine.ts (x, y, 0..3, add, if; wrap at 256; library = 66 pieces of up to 4 parts). It makes the training data: for each wish, ALL splits the search proves work at the shallowest depth. Training uses only wishes from programs of up to 6 parts (307 wishes, plus loose versions of them and their child wishes = 10,555 training wishes). 74 wishes of 5-6 parts are held back for checking (val6). Test: 300 random wishes each of 7, 8, 9 parts (never trained on).
- splitter.py: the model and the generator.
  - Model: a tiny network (8,197 numbers, trained on CPU with jax, about 2 minutes). For each of the 132 possible splits (add with a known piece, or if with a known piece as the condition) it looks at simple facts about the child wishes (how many different numbers, depends only on x or only on y, straight-line fit, and so on) and gives a score.
  - Generator: level by level. All open wishes of one level get their proposal at the same time. A wish is finished only by an exact check: a known piece matches every cell it cares about.
  - Variants: (a) k=1 = 1 proposal per wish, no going back; (b) k=2, 4, 8 proposals per wish, tried side by side; (c) k=1, and if it fails, run the normal engine search.
  - Also a rule that is NOT learned, for comparison ("pick the split whose children have the fewest different numbers").
- verify.ts: checks every returned program with BOTH evaluators of core.ts (behavior and behavior2).
- PASS_LINES.md: written before the test was run.
- Language used: the exact engine.ts language (not the richer contract.ts one).

## Results [TESTED]
Checks are counted the same way as in engine.ts: 1 per wish looked at + 1 per split tried.

| wishes | k=1 solved | k=1 checks (median) | k=1 rounds | k=8 solved | engine checks (median / mean) | engine depth | rule (not learned) solved |
|---|---|---|---|---|---|---|---|
| 6 parts (held back) | 74/74 | 4 | 1 | 74/74 | 11 / 33 | 1 | 77% |
| 7 parts | 300/300 | 4 | 1 | 300/300 | 136 / 120 | 1 | 11% |
| 8 parts | 300/300 | 6 | 2 | 300/300 | 99 / 1,045 | 1 | 54% |
| 9 parts | 300/300 | 7 | 2 | 300/300 | 164 / 776 | 1 | 14% |

- Wrong programs returned: 0 of 4,189 (all variants, both evaluators; also 0 with a third evaluator in Python).
- k=2, k=4 and k=8 also solve 100%, but cost more checks (9, 13 and 21 at 9 parts). So k=1 is enough here.
- The fallback (c) was never needed on 7-9 parts (k=1 never failed there).
- Extra test, added AFTER the pass lines and not part of them, 300 wishes each:
  - 10 parts: k=1 solved 300/300, median 6 checks (engine median 1,278).
  - 11 parts: k=1 solved 299/300, median 9 checks (engine median 1,840). k=2 and up solved 300/300. With fallback: 300/300, mean 25 checks (engine mean 4,373). 0 wrong of 2,517.

## Pass lines (from PASS_LINES.md)
1. 0 wrong programs: PASS (0 of 4,189).
2. k=1 solve rate on 9 parts within 5 points of 6 parts: PASS (100% vs 100%; 7 and 8 parts also 100%).
3. With fallback, checks at 9 parts at most 1/5 of the engine: PASS (median 7 vs 164, mean 6.4 vs 776).
4. k=1 median rounds at 9 parts at most engine depth + 1: PASS, but just on the line (2 vs 1+1).
5. k=8 solves at least 99% of 9 parts: PASS (100%).

## 3 real examples
1. Solved, 9 parts. The wish (sample cells): row x=0 is 1 6 11 16, the other rows are 2 8 13 18. The model's program took 2 rounds and 7 checks (engine: 619 checks): `if (if x then 0 else 1) then (y + 1) else (if (if y then 1 else y) then (y + 3) else 2)`. Hand check of cell x=7, y=3: the wish says 6, the program gives 6.
2. Solved, 8 parts. The wish: row x=0 is all 6, then 8 13 18 23 and so on. The model's program took 2 rounds and 6 checks (engine: 23): `if (if x then 0 else 1) then (3 + 3) else ((x + y) + 3)`.
3. Failed: the only k=1 failure, an 11-part wish. The model first picked "add (x+1)". After 5 levels, one piece of the wish was still not a known piece, so it said "can't" (not a wrong program). With k=2 it found: `if (x + x) then (if (if y then 0 else 1) then (x + 1) else (x + x)) else (if (if y then 1 else y) then (2 + 3) else (3 + 3))`.
- Also, a failure of the rule that is not learned, on a 7-part wish: the rule picked "add 1", and the child wish could not be built in time. The learned model solved the same wish: `if (if x then 1 else x) then (if y then y else x) else 1`.

## Honest limits
- The toy world is small and easy for a splitter: only 132 possible splits per wish, and in training about 15 of them work. The test wishes need only 1-2 levels of splitting (3 at most). Deeper trees were not tested.
- The model gets hand-made facts about the child wishes. These facts do much of the work. It does NOT look up whether a child is a known piece (that would be hidden search). But it does compute all 132 possible children to score them. That is cheap, but it is not free, and it is not counted as checks.
- The programs are correct but NOT small: 9-part wishes get programs of about 16 parts on average (7 parts: 9.4, 11 parts: 19.9). The model also uses about 1 more level than the shallowest. Taste (small programs) was not trained.
- The test wishes are new, but their child wishes can be the same small wishes as in training. That is normal for this method, but it helps the model.
- I found a bug in my generator during the first test run: k=8 showed 2 false "can't" at 9 parts, because a split that pointed only to wishes already checked was not looked at again. I fixed it and ran the test again. The pass lines were not changed, and the k=1 numbers did not change.
- The numbers come from my scripts. I looked at the examples above by hand, and verify.ts checks every program again with the 2 core.ts evaluators.

## TESTED vs PROPOSAL
- TESTED: everything in "Results" and "3 real examples" (toy language of engine.ts only, sizes 7-11).
- PROPOSAL (not shown): that this works for deeper trees, a bigger language, a learned model without hand-made facts, or real code with symbolic wishes.
- Proposed next step: make the library smaller (for example up to 3 parts), so trees must be 3-5 levels deep, and see if k=1 still holds. Also add "prefer small programs" to the training target.

## How to re-run (CPU only, about 5 minutes)
Run these in toyworld/splitter:
- `node dump.ts`
- `python splitter.py train`
- `python splitter.py run test`
- `node verify.ts test`
- extra test: `node dump.ts extra`, then `python splitter.py run extra`, then `node verify.ts extra`
- examples: `python examples.py`

