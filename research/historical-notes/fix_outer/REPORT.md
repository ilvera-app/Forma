# fix_outer: outer names + library functions rebuilt from behaviour (2026-11-23 night, 75-min blocker helper)
(Written by a helper agent; saved by the main session. Small first step, NOT a solved blocker. 2 WRONG found by the helper by hand after its own tests passed them.)

## Summary
1. Repo source not on disk, so outer names could not be split into constants / imports / repo functions (77.7% of functions use one of them).
2. Library/global functions rebuilt from behaviour only (native function asked as a black box): 37 tried, 9 built 0 WRONG (includes, startsWith, toUpperCase, Math.abs, Math.ceil, Number.isNaN, isFinite, isInteger, Object.hasOwn), 28 can't (search size/time limit: trim, split, Math.max with NaN, Object.keys, padStart...).
3. 42 calling functions (hand-written, real-shaped): 20 right, 2 WRONG, 20 can't. 0 WRONG NOT shown.
4. The 2 WRONG: test strings never contained "/" or the right letters, so "includes" looked like "endsWith". Weak test alphabet = the known lesson: questions must come from the constants (pivot/edge questions), not random strings.
5. Examples: Math.abs = if(lt(0,x), x, sub(0,x)) (NaN, -0, Infinity match); Number.isFinite = lt(x, add(x, Infinity)).
6. Missing: ordered records (Object.keys), number to string, parseInt, JSON, Date, Map/Set, Promise, regex, split; a ranker / zoom instead of plain enumeration.

## Files (fix_outer/)
synth.js, lib.js, targets.js, run_lib.js, calls.js, classify.js, results/.
