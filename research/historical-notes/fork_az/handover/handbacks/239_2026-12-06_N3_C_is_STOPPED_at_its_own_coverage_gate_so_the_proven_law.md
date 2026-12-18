time: 2026-12-06T03:56:33.983Z
source: agent-a651a0c8622f5a432.jsonl
(helper output, saved verbatim; not owner text)

N3-C is STOPPED at its own coverage gate, so the proven-law idea was not tested on retrieval. No retrieval number is claimed. The full write-up is in C:\Users\ilver\Desktop\AI\night3\c\REPORT.md, with the pass lines in C:\Users\ilver\Desktop\AI\night3\c\PASS_LINES.md (written before any number).

**What I ran**
- The same 183 night2/a test queries and the same 2,238-function pool.
- Each function lifted from its own source text only (no helpers) with a copy of the lw1 lifter.
- 27 fixed laws, tried on string-in and number-in.
- Candidate laws were checked on about 2,000 string and 900 number runs in our own interpreter. They were then proved with the pv4 symbolic engine (copy) and z3. A law counted only if no loop cut limited the domain.

**Coverage (this is the killer)**

| step | 183 test queries | 300 random pool functions |
|---|---|---|
| source lifts | 182 (99%) | 300 (100%) |
| runs with no missing outside name | 79 (43%) | 122 (41%) |
| engine finishes | 48 (26%) | 69 (23%) |
| at least 1 proven law (not "always throws") | 31 (16.9%) | 45 (15.0%) |
| at least 3 proven laws | 14 (7.7%) | 23 (7.7%) |

- **K1 kill line (sample share must be at least 15%):** 15.0%, exactly on the line. Not the killer, but no margin.
- **K2 kill line (at least 40 of 183 queries with at least 2 proven non-trivial laws, in at least 12 groups):** 31 queries in 22 groups. FAIL on the query count, so I stopped as pre-registered.
- **R1 to R5 (retrieval vs word overlap, shuffled, raw behaviour, and fusion with raw):** not run.
- **Main loss:** helpers and constants outside the function's own text, 57% of queries.

**Other findings**
- Only 11 of the 31 provable queries have any law beyond "never throws" or the result type.
- Many of the other laws describe wrong-type input. lodash `sum` on a number returns 0, so it "proves" odd, monotone and non-negative. `clamp` on a string returns the string.
- **Post-hoc, not a pass line, and too small to count:** among the 31 provable queries, same-group pairs had an identical fingerprint in 9 of 12. Different-group pairs did in 28 of 453 (6%). That hints at some signal where coverage exists.
- **Soundness control:** I tried all 27 laws on 106 functions, including laws that fail on samples. That gave 4,167 law checks and 405 proofs, and 0 of the 405 broke on any sample run. I did not run a planted-bug test of the prover.
- **Bug I found and fixed:** the sample check for "idempotent" compared the wrong things, so that law was never tried. After the fix I re-proved all 452 functions. The result is the same, 31 queries.
- **Two cap kills:** 2 of the 452 functions hit my time or memory cap (killed, counted as not provable). I also killed one run that had grown to 4.6 GB.
- **Sandbox:** third-party code was only parsed, then run in our own lw1 interpreter. Node used `--permission` with read-only access and a cleared environment. Idle priority, one process at a time.
- **Untouched and no leftovers:** I did not touch e2e/, pv4/, the Lean kernel or Ilvera OS. No money, no GPU, no downloads. No processes of mine are left running.

**Proposal, untested:** resolve same-file helpers and constants first, then rerun the K2 check. Even then the laws are mostly weak (type, no-throw), and raw behaviour stays the stronger signal.

Everything is in C:\Users\ilver\Desktop\AI\night3\c\ (140 MB in work/).
