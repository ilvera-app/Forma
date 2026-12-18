time: 2026-11-28T04:44:25.597Z
source: agent-ac631558fa4083315.jsonl
(helper output, saved verbatim; not owner text)

GC1 is done. The new translator scores 0.667 on test, up from 0.254. The learned ranker added nothing, so it did not earn its place. Both pass lines that matter for "AI" failed: L3 (ranker) and L4 (wrong-claimed).

**Results** (bm1 grader, ± binomial SE)

| arm | dev (n=49) | test (n=114) | test claimed | test wrong-claimed |
|---|---|---|---|---|
| a: old translator | 0.388 ± 0.070 | 0.254 ± 0.041 | 29 | 0 |
| b: fixed order, K=2 (TRANSLATOR) | 0.816 ± 0.055 | 0.667 ± 0.044 | 80 | 4* |
| b: random order, K=2 | 0.820 ± 0.055 | 0.667 ± 0.044 | 80 | 4* |
| c: learned ranker, K=2 (WITH-AI) | 0.837 ± 0.053 | 0.667 ± 0.044 | 80 | 4* |
| b fixed / c, K=3 | 0.837 / 0.837 | 0.667 / 0.667 | | |

- **New translator vs old, test:** +0.412, paired SE 0.046.
- **Ranker vs search without it, test K=2:** +0.000, paired SE 0.000, against both fixed and random order. On dev it was +0.020 ± 0.020.
- **Why the ranker can't help:** items have only 1.1 to 1.6 candidates on average. The first candidate is already right in 133 of the 138 train items that print at all, so there is almost nothing to put in order.
- **\* The 4 wrong-claimed answers:** all 4 match every private grader row (38 to 39 rows each, 0 bad; I checked after test was final). The grader's anti-cheat gave them 0 because three output strings ("abc", "123", " x ") appear inside my shared Rust helper code, for example a digit table. The official score stays 0.667. Counting rows only it would be 0.702, but that is not official. Answers claimed with actually wrong behaviour: 0.

**Step 1 (gc1/FAILURES.md):** the old translator never printed a wrong answer.
- Train: 49 right, 114 unsupported construct, 0 lift fails, 0 compile errors, 0 wrong rows, 0 timeouts.
- Dev: 19 right, 30 unsupported.
- Top refusals were `x[i]` reads (28), regex (18), string methods, and types it could not work out.

So the main work had to be making candidates exist at all:
- **Candidate printer:** `gc1/ts/gprint.mjs`, with helper code in `rt2.mjs` and a small regex engine in `rt_re.mjs`. The lw1 code was copied, not edited.
- **Moves:** about 13 kinds of choice points, such as what an out-of-range read gives, Unicode vs ASCII case, powf vs powi, and which type to pick when unknown.
- **Checker during search:** rustc plus the 3 prompt examples plus 80 rows I made by running the prompt's JS on my own inputs. No private rows were read during search.

**Pass lines (gc1/PASS_LINES.md, written before any new dev/test number)**
- L1, old translator reproduces bm1 numbers: PASS.
- L2, translator beats bm1's best by more than 2 SE: PASS.
- L3, ranker beats search without it by more than 2 SE: **FAIL**.
- L4, wrong-claimed at most 3% of test: **FAIL** as written (4/114 = 3.5%). The cause is the anti-cheat hitting my helper code, not wrong outputs.
- L5, settings frozen on dev, test run once: PASS. Two changes were made after seeing dev checks: a fix for a borrow error on `a[i] = f(a)`, and a list version of the "undefined text" move. Dev numbers are slightly optimistic; test is clean.
- L6, looked at real outputs: PASS. Five right ones (asciiTrim, validateTime, decodeEscapes, isLetter, _escapeKey), and the wrong ones (2 compile errors and 3 with all rows wrong, all correctly not claimed; 28 not printable).
- L7 (SE on every number) and L8 (CPU and file rules): PASS. I used 2 workers at Idle priority, with timeouts of 90 s per rustc, 10 s per exe and 200 ms per JS call. No gc1 processes are left running, and nothing outside gc1/ was edited.

**Limits**
- The jump from 0.25 to 0.67 is hand-written translator work, not AI. The search loop itself barely matters.
- Results are at TESTED level only (replay, no proof).
- Still not printed: try/catch, `match()`, objects/Map/Set, member writes, encodeURIComponent, sort, functions used as values.
- Two easy fixes I did not make, to keep test clean: strip those output-like strings from the helper code (would clear the false anti-cheat hits), and add more moves so the ranker has real choices to order.

Files are in C:\Users\ilver\Desktop\AI\gc1:
- REPORT.md
- FAILURES.md
- PASS_LINES.md
- ts\gprint.mjs
- ts\rt2.mjs
- ts\rt_re.mjs
- ts\gen.mjs
- ts\selfrows.mjs
- lib\check.py
- arms.py
- out\arms_dev.json
- out\arms_test.json
