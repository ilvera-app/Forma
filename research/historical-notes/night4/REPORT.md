# N4: closure extractor (2026-12-06)

## Short answer
- The extractor works. It takes a JS/TS function and builds one self-standing file: the function plus the helpers, constants, classes and same-package imports it needs (also across files), with a list of what it could not include.
- Pool (a): **PASS** on both lines. Real bug pairs (b): **FAIL** on both lines (34% and 23% against 60% and 35%).
- Pass lines were written first: `PASS_LINES.md`. Nothing was moved after the numbers.

## Numbers (own scripts; I read examples, see "hand check")
Check = run the original function inside its real module (whole original files loaded) and the extracted file on the same ~1,260 fixed calls. Same result on all calls = VERIFIED. All third-party code ran only under node --permission (no write, no child process, cleared env, network blocked).

| line | what | result | verdict |
|---|---|---|---|
| P1 | pool: extracted and VERIFIED, of 2,238 | **1,893 = 84.6%** (line 80%) | PASS |
| P2 | pool: strict (no external package, no IO module, no host global) and VERIFIED | **1,473 = 65.8%** (line 50%) | PASS |
| P3 | 2,970 bug pairs: BOTH sides extracted and VERIFIED | **1,012 = 34.1%** (line 60%) | **FAIL** |
| P4 | pairs: both sides strict and VERIFIED | **680 = 22.9%** (line 35%) | **FAIL** |
| P5 | units that disagree with the original, of units where both load | pool 4 of 1,898 = 0.2%; pairs 4 sides (2 functions) of 2,065 = 0.2% (line 1%) | PASS |
| P6 | hand check 10 pool + 10 pair extractions | 0 wrong found | PASS (small sample) |

Other pair numbers: both sides extract (before running) 1,445 = 48.7%. At least one side verified 1,049.
Of the 1,893 pool units, 1,402 are "informative" (>= 10 calls that do not throw, >= 3 different outputs); the rest agree mostly on errors, so their check is weaker. 19 units have a few random/time calls that I removed from the compare (original differs from itself).

## Why the pairs fail (by cause, 5,940 sides; not rounded)
| cause | sides | note |
|---|---|---|
| nested closure uses the outer function's argument (captured) | 1,024 + 36 local | cannot run alone by nature |
| class method / getter / constructor | 783 | needs an instance |
| function uses `this` | 616 (+11 in exports) | needs an owner object |
| repo folder not on this PC | 226 (113 pairs) | not an extractor fault |
| extracted OK but NOT checkable | ~830 | 586 external npm package not installed here (repos have no node_modules; I may not download), 118 original creates the function only inside an uncalled function, 72 needs child_process/net/worker (blocked), rest small |
| unresolved name / export not found / import cycle / other | ~340 | see results.jsonl |
So about 2/3 of the misses are "not a free-standing function by nature" (closure/this/method) or "cannot check here" (missing packages). They are not hidden: they are counted as failures.
Pool misses (329 of 2,238): this 89+3, captured arg 81, closure too big (lodash/moment, cap 600 items) 60, unresolved global 21, __dirname 15, export form not understood ~20, import cycle 8, not found in package 7.

## Disagreements (all read by hand)
- pool 2097 parse-imports-exports: an `Object.assign(exports, ...)` inside a bare `{ }` block is missed. Extractor bug, not fixed.
- pool 2889 zod `config`: a start-up line sets `globalThis.__zod_globalConfig`; extractor does not copy writes to globalThis. Limit.
- pool 3582 js-joda: big closure (161 items, 43 start-up lines), cause not found. Unexplained.
- pool 6744 js-kit: uses real random numbers; 2 of 1,262 calls differ. Random, not a bug.
- pair 270 consola: function writes `global[...]`; the check ran the unit first and the original second in one process, so the second sees changed global state. Check weakness.
- pair 2258 underscore toArray: one call needs `_.iteratee`, which the library adds at start-up (mixin). Limit.
- Also 1 pool unit fails to load (parse-json 288, not explained) and 11 pool references cannot load (missing files/captures).

## Hand check (read the extracted file next to the source)
Read 10 pool and 10 pair units (random picks, then some with start-up code and several files). All correct: right helper, constants and cross-file pieces, order kept (e.g. a const defined after the function), no missing or wrong piece. Extra unused exports appear in some (harmless). Not a big sample.

## What the extractor does (files in night4/)
`closure.js` (extractor, parses text only), `harness.js` (sandbox runner), `run_all.py` (driver), `mk_tasks.py`, `dump_inputs.py`, `analyze.py`, `analyze_pairs.py`.
Results: `pool_results.jsonl`, `pairs_results.jsonl` (per side: report, causes, run summary); extracted files: `units/pool/`, `units/pairs/` (first 400k chars).
Report per function: externals, builtins, IO modules, host globals, uses_this, mutates_state, start-up statements added, files, entries, causes.
Handled: function declarations/expressions/arrows, object methods, TS (types stripped), ESM and CommonJS, `exports.x =` styles, Babel/TS compiled files (`__esModule`, `.default`), re-exports, JSON files, start-up statements that fill shared tables (called/mutating statements), UMD/IIFE wrappers (nested decls), strict mode, and the reference (original) built from git for the old commit.
Not handled (counted as failure with the cause): captured arguments, class methods, `this`, __dirname/import.meta, dynamic require/import, import cycles, `module.exports` used at run time, writes to globalThis, giant closures.
Reuse (read-only): night2/a data.pkl/fp.jsonl/probes2/split logic (held-out 2,238), night3/d pairs.json and harness style, bd2/bd3 repos via `git show`, tsmeasure TypeScript. e2e/, pv4/ and the Lean kernel untouched.

## Safety / limits
Idle priority, 1 process at a time, node --max-old-space-size 700/1500. No downloads, no writes outside night4/. All my processes are stopped. Disk C 110 GB free. I changed the extractor several times after seeing pool disagreements (7 fixes: exports aliases, start-up calls, strict mode, `this`, interop, etc.), so the pool numbers are tuned on the pool; the pairs were first seen after most fixes (a first pairs run showed 33% both-verified; the final run 34.1%), so the pair fail is not caused by tuning. Known weakness: the check uses fixed junk-ish probe calls; a function that only throws on them is checked weakly (see "informative").
