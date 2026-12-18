# readr: READ for real TypeScript modules (2026-11-22)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. READ works on one .ts file or a module folder (re-exports, internal helpers in other files): finds exported functions, reads types with TypeScript 5.9.3, runs them in node, writes one wish file per module.
2. Kinds: number, boolean, text, lists, tuples, records, literal types, null/undefined/optional. Records thrown errors and input mutations. Exported constants recorded too.
3. Outside world refused with a reason, never run silently: 20 of 20 (console, Date, Math.random, fs, fetch, locale, process, timers, libraries, module state, hidden tricks).
4. Final run, 35 modules: 104 functions, 40,170 cases, 0 false refusals. Original vs itself 0 mismatches. Two fresh recordings byte-identical.
5. Hand-written Python ports (53 functions, 11 files): 0 mismatches on 19,910 cases. Naive Python versions all caught (29-326 mismatches each).
6. Mutants: 792 of 919 caught (86.2%). Pass line P7 (90%) FAILED.
7. 29 survivors belong to `fib` in t23 (refused, so not checkable). Without t23: 788 of 886 (88.9%), still under 90%.
8. All 127 survivors looked at by hand: 96 behave the same as the original (reasoned, not proven), 29 the refused fib, 2 real misses.
9. Found a real bug in the helper's own test code: fib(-0) first stores -0 as the answer for 0 (JS Map treats -0 and 0 as one key) = hidden state, so fib is refused. Added a fresh-copy run check for functions that change a module object. fib moved to "must refuse" in tests/EXPECT.json; added t25_memo2 (truly pure cache, recorded). Pass lines not changed.
10. 10 of 11 pass lines PASS; P7 FAILS. Final run 15.7 minutes wall time (limit 20).

## Format (FORMAT.md)
- Wish file: {"format":"readr-wish/1", "functions":[...], "values":[...], "cant":[{name, reason, found_by}], "skipped", "type_errors"}. Every exported name in exactly one list.
- Function: name, file, params (name, type, optional), returns, cases [{"in":[VALUE...], "out":OUTCOME}], dropped_hang, dropped_big, notes.
- VALUE: number {"n": 16 hex digits} (IEEE bits big-endian; NaN 7ff8000000000000; -0 8000000000000000); text {"s": [UTF-16 code units]}; {"b"}, {"a":[..]}, {"r":{field: V}} (missing optional field absent), {"null":true}, {"undef":true}.
- OUTCOME: {"ret":V} (absent for void), or {"throw":{"user":{name, message as units}}}, {"throw":{"engine":"TypeError"}} (name only), {"throw":{"value":V}}; plus "mut":[[argIndex, value after]]. Compared as canonical JSON (every bit and code unit); output record field order not compared.
- Python mapping (driver detail): str with surrogatepass, None = null (or undefined if types never mention null), readr_rt.JSError / EngineError / UNDEF.

## Pass lines (FINAL_RUN.txt)
P1 every export recorded or refused PASS. P2 must-refuse refused PASS 20/20. P3 no false refusals PASS. P4 original vs itself PASS (40,172 checks, 0). P5 byte-identical recordings PASS 35/35.
P6 hand Python ports PASS (53 functions, 19,910 cases, 0). P7 mutants >= 90% FAIL (86.2%). P8 every trap kind caught at least once PASS. P9 naive controls fail PASS (9 files). P10 exact round trip PASS. P11 time PASS (15.7 min).
Refusals: 18 by code scan before running; 3 while running (sneakyNow: Function constructor via computed name; tagged, isFirstTime: module objects changed, caught by run-order check).

## Mutants (made / caught)
off-by-one 363/325; wrong string method 55/40; reversed compare 95/91; surrogate-pair slicing 19/7; -0 55/19; logic 47/44; arithmetic 97/89; other methods 60/52; nullish 21/18; text constants 91/91; true/false 16/16.
Real misses: t12 formatDuration `h > 0` -> `h > 1` (needs 1-2 hours; random inputs never hit it); t15 lastIndexOfAny `i >= 0` -> `i >= -1` (only differs when search characters contain the text "undefined").
Judged equivalent: +0 where never -0; code-point loop mutant on lists; slice/substring/substr/charAt/at with never-negative arguments; floor vs trunc on never-negative values; |0 vs ^0; unreached loop limits; isPrime 1e7 limit; shifted word counts with same ranking; trim vs trimStart inside an emptiness test.
Input maker improved before the final run in general ways (function's own constants before special values; 2-decimal money numbers; [0,-0] and [NaN,1] in lists; text "-0", " true ", "undefined", long digit strings): earlier trial 87.4%.

## Traps found
- Python is not JavaScript (each caught by a naive control): strip()/\s whitespace differs (\x1c-\x1f, \x85 count; ﻿ does not); toFixed rounds exact half up vs Python half-to-even; round() half-to-even; float() is not Number(); % differs; division by 0 raises; `0 - x` loses -0; set never matches two NaN; fsum changes sums; Python ints do not wrap at 32 bits; str(number) differs; upper() on the first UTF-16 unit of 𐐨 differs.
- JS Map treats -0 and 0 as one key (fib bug). vm time limit per call costs about 5 ms on Windows -> batches. s.repeat made a 117 MB wish file -> outcomes over 400,000 characters dropped and counted.
- TypeScript checker: `undefined` has no declaration; `declare const process` inside the module = outside world. Function constructor by computed name passes the scan; run-time guard catches it.

## TESTED vs PROPOSAL
- Tested (CPU): everything above.
- Not tested: a builder writing code from the wish alone (ports written with the TS code in front: P6 shows the checker accepts correct ports, not that the wish suffices); real repos; Unicode version differences node vs Python; callbacks, generics, classes, Map/Set, dictionaries, async (refused "not handled yet").
- Proposals: an input type for time spans; count mutants of refused functions as "not checkable".

## Honest limits
Cases are tests, not proof (2 real misses). Hidden-state check is tests only. Not recorded: output field order, aliasing (same object twice), getters, array holes, engine error messages, hang/too-big outcomes (counted only). Allowed-globals list is hand-written. Sandbox finds outside use; it is not security.

## Files and re-run (readr/)
read.js, analyze.js, sandbox.js, gen.js, codec.js, replay.js, py_replay.py, readr_rt.py, mutate.js, show.js, check.js, run_all.sh, env.sh, FORMAT.md, PASS_LINES.md, FINAL_RUN.txt, tests/ (t01-t25, m16_cart, m17_text, r01-r10, EXPECT.json, ports/*.py, ports/jsnum.py, ports/naive/*.py), out/.
All: `sh /c/Users/ilver/Desktop/AI/readr/run_all.sh` (about 16 minutes). One module: `cd readr; . ./env.sh; node read.js tests/t01_strutil.ts out/t01.wish.json; node show.js out/t01.wish.json '*' 10; node replay.js out/t01.wish.json tests/ports/t01_strutil.py`.
