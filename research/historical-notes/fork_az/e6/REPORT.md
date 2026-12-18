# E6 report: does "shorter wins" reward the bug? (2026-12-06)

## Short answer
- Yes. On the 1,012 real bug pairs, a shorter-wins rule picks the BUGGY version in 53% of pairs with the old generic probes (function text, characters). With my stronger breaker it is still 36%.
- Pass line (written before): breaker separates >= 50%. Result: **48.1% (487 of 1,012). FAIL**, just under. Not rounded up.
- Kill line (under 40%) is NOT hit. So: not a clean pass, not a kill.
- Hand check: 20 of 20 random new separations are real behaviour differences that touch the changed code. No noise found.
- Rule for the arena: do not use shorter-wins on real code with this judge. Only use it between programs a judge cannot separate AND on small exhaustive domains, or add a stronger judge.

## (1) and (2): old generic probes (1,262 calls; 269 separated = 26.6%, reproduced exactly)
Parent = buggy side, fix = fixed side. Size of the function text (unit = whole extracted file, in brackets).
| group | n | parent shorter: chars | tokens | AST nodes | branches |
|---|---|---|---|---|---|
| NOT separated | 743 | 538 = 72% (83%) | 461 = 62% (69%) | 457 = 62% (76%) | 308 = 41% (54%) |
| separated | 269 | 218 = 81% (85%) | 194 = 72% (76%) | 195 = 72% (78%) | 120 = 45% (54%) |
Equal-size pairs are the rest (branches: 350 equal among not separated).
## (3) Share of ALL 1,012 pairs where shorter-wins picks the bug (not separated AND parent strictly shorter)
| judge | chars | tokens | nodes | branches |
|---|---|---|---|---|
| generic probes | 53.2% (unit 60.7%) | 45.6% | 45.2% | 30.4% |
| E6 breaker | 36.1% (unit 42.2%) | 30.7% | 29.8% | 19.5% |
Shorter-wins picks the fix (not separated) in only 186 pairs (chars) with generic probes, 145 with the breaker.
Why: real fixes mostly add code (80% of separated pairs, parent shorter by chars), so shorter = buggy.

## The breaker (files here: hints.js, harness_e6.js, body.js, run_e6.py, e6_out.jsonl)
Judge = run both versions (fix and parent), same inputs, in the same sandbox as night8 (node --permission, no writes, no child process, empty environment, network blocked, Idle priority, 1 process). A difference counts only if both sides repeat their own answer on fresh copies and differ (error name or value).
Ideas combined (all from source text, no learning):
1. Per-parameter type guesses from how the code uses the parameter (string methods, array methods, typeof checks, arithmetic, `p.prop` chains, destructuring).
2. Objects built from the property names the code reads (each prop alone, all props, random, one missing), with edge values.
3. Literals from the whole function (both versions) and from the changed lines of the file, with variants (+-1, upper case, doubled, padded).
4. Small exhaustive strings over the characters found in the code's literals and regexes.
5. Edge dictionary of 70 values, full product for 2 arguments.
6. Calls twice on the same copy (catches state bugs such as lastIndex).
7. Growth by mutation from inputs that gave a new output pair. This is an output-novelty proxy, NOT real branch coverage (inspector is blocked in the sandbox).
Budget: 6 s and 50,000 inputs per pair. Final: union of generic probes and this search.
| arm | pairs separated |
|---|---|
| generic probes | 269 (26.6%) |
| E6 search alone | 474 (46.8%) |
| union (the breaker) | **487 (48.1%)** |
Which idea found the new ones (first find): small strings 51, dictionary 36, single props 35, random objects 25, literals 20, mutation 17, arrays 15, rest 21 (some pairs are separated by the very first input, 26).
Not separated: 525. Of those, 26 pairs have an extracted unit identical after removing comments and spaces (no input can separate; 1 of them was still marked separated by E6, a possible false hit I did not check). Rate on the other 986: 49.3%. 13 pairs timed out (infinite loop on an input), 3 gave no output, 1 failed to load: all counted as not separated.

## Hand check (hand.txt, random seed 6): 20 of 20 real
Examples: ansi-regex `{onlyFirst:1}` (fix reads the option); chalk "u{" (fix adds code-point escapes); punycode "@@" (fix keeps the part before @); strnum "\n" (fix trims first); filesize `{precision:1}`; qs `throwOnLimitExceeded` (fix throws). Caveat: many differences come from the fix adding a feature or option, so the "bug" is partly a feature change. They are real behaviour differences, but not all are crashes or wrong answers.

## Honest limits
- 48.1% fails the 50% line. I did not tune after seeing the number. More budget, real coverage, or a type-aware generator might pass, but that would be a new test.
- The upper limit is unknown: some fixes may need exact multi-step states or inputs I cannot guess. 26 pairs are provably unseparable.
- Sizes use the function text from night4/pairs_tasks.jsonl (headline) and the whole extracted file (in brackets); both agree in direction. TypeScript parser counts tokens/AST/branches (branches = if, ?:, case, loops, catch, && || ?? ?.).
- Only the 1,012 verified pairs (34% of all bug pairs): closures, this, methods are missing, so this is not all real code.
- Separation says "they differ", not "the fix is right". Which is correct is taken from "fix commit = fixed".
- All my processes are stopped. Disk use under 5 MB. e2e/, pv4/, Lean, Ilvera OS untouched.
