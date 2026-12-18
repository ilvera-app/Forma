# PASS LINES (written BEFORE the final run; not changed afterwards)
Written 2026-11-22 before any final run. Each line must hold in FINAL_RUN.txt, or it is reported as FAILED.

P1. Every test module in readr/tests is read; every exported function is either recorded (cases) or gets a visible "can't" with a reason. No exported function is silently skipped.
P2. Every function in the "must refuse" set (outside world: console, fs/import of a library, network, Date, Math.random, locale, process, module state, hidden global tricks) is refused, 0 run silently. Each refused one shows the reason.
P3. No function in the "must record" set is refused (0 false refusals).
P4. Original against itself (TS replay of the same module, fresh load): 0 mismatches over all recorded cases.
P5. Original against itself, recorded twice from scratch: the two wish files are byte-identical (deterministic).
P6. Hand-written Python ports (at least 10 functions, written by me): 0 mismatches.
P7. Mutants: at least 90% of automatic TypeScript mutants are caught. Every survivor is looked at by hand and listed as "same behaviour" or "real miss".
P8. Every named trap kind has at least one mutant and it is caught: off-by-one, wrong string method, reversed compare, surrogate-pair slicing, -0.
P9. Must-fail controls: naive Python ports (e.g. len() on emoji, Python round, s[::-1]) give more than 0 mismatches.
P10. Wish values survive a JSON round trip: -0, NaN, +-Infinity, lone surrogates, emoji keep their exact bits/code units (checked by a test).
P11. The whole final run takes under 20 minutes CPU on this PC.
