time: 2026-12-06T06:08:29.255Z
source: agent-ae8edd99e0e72d31f.jsonl
(helper output, saved verbatim; not owner text)

N4 is finished. The closure extractor works. The pool passes both pass lines, and the real bug pairs fail both. Full report: C:\Users\ilver\Desktop\AI\night4\REPORT.md. Pass lines written first: night4\PASS_LINES.md.

**What it does.** Given a JS/TS function in a repo or package (optionally at a git commit), it builds one self-standing file. The file holds the function plus the same-file helpers, constants and classes it needs. It also pulls in same-package imports across files, transitively, and start-up code that fills shared tables. The report for each function lists external packages, IO modules, host globals, use of `this`, mutated shared state, and the failure cause if extraction fails.

**How it was checked.** The original function is run inside its real module (the whole original files are loaded). The extracted file is run on the same ~1,260 fixed calls. Both runs go under `node --permission`, with no writes, no child processes, a cleared environment and the network blocked. Same result on every call counts as VERIFIED. "Strict" means no external package, no IO module and no host global.

| line | result | verdict |
|---|---|---|
| P1: pool extracted and verified (line 80%) | 1,893 of 2,238 = 84.6% | PASS |
| P2: pool strict and verified (line 50%) | 1,473 = 65.8% | PASS |
| P3: pairs, both sides extracted and verified (line 60%) | 1,012 of 2,970 = 34.1% | FAIL |
| P4: pairs, both sides strict and verified (line 35%) | 680 = 22.9% | FAIL |
| P5: units that disagree with the original (line 1%) | 0.2% in pool, 0.2% in pairs | PASS |
| P6: hand check of 10 pool and 10 pair extractions | 0 wrong found | PASS (small sample) |

Both sides of a pair extract (before running) in 1,445 pairs, or 48.7%. Of the 1,893 verified pool units, 1,402 are "informative" (at least 10 non-throwing calls and at least 3 distinct outputs). The rest agree mostly on errors, so their check is weaker.

**Why the pairs fail, by cause (5,940 sides, all counted as failures):**
- Nested closure uses the outer function's argument: 1,024, plus 36 captured locals.
- Class method, getter or constructor: 783.
- Function uses `this`: 616 (11 more are `exports` methods that use `this`).
- Repo folder not on this PC: 226 sides (113 pairs). This is not an extractor fault.
- Extracted fine but not checkable here: about 830. Of these, 586 need an npm package that is not installed (the repos have no `node_modules` and I did not download), 118 are functions the original only creates inside an uncalled function, and 72 need child_process, net or worker modules, which the sandbox blocks.
- Unresolved names, exports not found, import cycles and similar: about 340.

Roughly two thirds of the misses are functions that cannot stand alone by nature (closure, `this`, method) or cannot be checked here.

**Pool misses (329 of 2,238):**
- `this`: 89 (3 more are `exports` methods).
- Captured argument: 81.
- Closure too big (lodash and moment, cap of 600 items): 60.
- Unresolved global: 21.
- `__dirname`: 15.
- Export form not understood: about 20.
- Import cycle: 8.
- Function not found in the package: 7.

**Disagreements, all read by hand:**
- **Pool 2097 (parse-imports-exports):** an `Object.assign(exports, ...)` inside a bare `{ }` block is missed. This is an extractor bug, not fixed.
- **Pool 2889 (zod):** the extractor does not copy a start-up write to `globalThis`.
- **Pool 3582 (js-joda):** the cause is unexplained. The closure is large (161 items).
- **Pool 6744 (js-kit):** the function uses real random numbers, so 2 of 1,262 calls differ.
- **Pair 270 (consola):** the function writes `global[...]`. My check runs the unit and then the original in one process, so the second run sees changed global state. This is a weakness of the check.
- **Pair 2258 (underscore toArray):** one call needs `_.iteratee`, which the library adds at start-up.
- **Not disagreements:** one pool unit fails to load (parse-json, not explained). 11 pool originals could not be loaded for the check.

**Hand check.** I read 10 pool and 10 pair extractions against their sources and found none wrong. Some contain harmless extra unused exports. It is a small sample.

**Honest caveat.** I changed the extractor about seven times after seeing pool disagreements, so the pool numbers are tuned on the pool. The pairs were first seen after most of those fixes. A first pairs run gave about 33% of pairs with both sides verified, and the final run gave 34.1%, so the pair failure is not caused by tuning.

**Safety.** Third-party code ran only under the sandbox. Everything stayed inside `night4/` and I made no downloads. Disk C has 110 GB free. All my processes are stopped. `e2e/`, `pv4/` and the Lean kernel are untouched. Existing code was only read, never changed.

**Files (all in C:\Users\ilver\Desktop\AI\night4):**
- REPORT.md
- PASS_LINES.md
- closure.js (extractor)
- harness.js (sandbox runner)
- run_all.py
- analyze.py
- analyze_pairs.py
- mk_tasks.py
- dump_inputs.py
- pool_results.jsonl
- pairs_results.jsonl (one row per side, with causes and run summary)
- units\pool\
- units\pairs\ (the extracted files)
