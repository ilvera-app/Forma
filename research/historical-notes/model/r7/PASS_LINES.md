# R7 PASS LINES (written BEFORE the final runs; never changed)

Setup: 46 runtime primitives (56 typed variants) of node (String 20, Array 9 x element type num|str, Math 10, Number 3, Object 3).
Real set: the same 64 readable functions of R6 (es-toolkit + just). R6 built 6 of 64.

Lines:
P1. For EVERY primitive: the Python mapping (jsrt7.py) equals the JavaScript runtime on >= 2,000 AIMED inputs and >= 4,000 RANDOM inputs,
    bit-exact (value; NaN, -0, undefined, and "throws" all count as distinct outcomes). A primitive with any difference is either FIXED
    and re-checked, or MARKED UNSAFE (named reason + example). Marked-unsafe primitives are removed from the decoder vocabulary and from the builder.
    PASS = every primitive is in exactly one of SAFE / UNSAFE, SAFE ones have 0 differences on the final run. Report how many differed at first run.
P2. Each primitive is READ as a black box (calls to node only): a concept file with statements measured from behaviour and an aimed table.
    Its evaluator is the runtime call itself. Scan script prints 0 hits for: imports of the original repos' source in READ/BUILD code.
P3. The decoder is fine-tuned from net_B with the new tokens on toy data that uses them. On FRESH toy items (different seed) with primitives,
    the fine-tuned decoder (K=96, R=4, same checker as m16c) solves >= 40% (exact fit + fresh check), and on FRESH old-style items (no primitive) it is
    not worse than net_B by more than 5 points. Both numbers shown.
P4. Real migration, same 64 functions: claimed built >= 18 (3x R6's 6). WRONG = 0: claimed built but the generated Python (or the program) differs from the
    original JavaScript on ANY of >= 3,000 FRESH inputs (random seeds, no source literals), bit-exact incl. -0, NaN.
    Also shown: how many built programs the aimed check rejected (not hidden), and a built/proven/tested-only/WRONG/open table with a reason for every open one.
P5. Every claimed built program prints to Python, the module loads and runs; a print failure counts as not built.
P6. Black box: READ and BUILD code never open the original source text of a function (scan prints 0 hits). The checker may call the function.
P7. Report has: 10-line summary, tables, 5 real before/after pairs, limits, files, re-run.
P8. At most 2 processes at once; all mine stopped before the final reply; nothing outside model/r7 changed.
Words: PASS only if met as written; otherwise FAIL. No "partly".
