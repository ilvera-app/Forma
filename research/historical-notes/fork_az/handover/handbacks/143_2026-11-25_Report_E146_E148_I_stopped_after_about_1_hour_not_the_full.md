time: 2026-11-25T03:52:54.722Z
source: agent-a73d2f2b12cba2886.jsonl
(helper output, saved verbatim; not owner text)

Report E146-E148. I stopped after about 1 hour, not the full 2, because I ran out of cheap ideas. All code and results are in model/innov/e146/. No other folders were edited. One process at a time at Idle priority. No Ilvera OS.

NEW LOG LINES (appended to model/innov/LOG.md)
- E146: tables for the no-table methods.
  - I re-read the classes with the r9 recorder (e146/rec146.ts): 60 runs of 4-10 calls each, state observers recorded after every call.
  - e146b.py then builds (state-before, args) -> (result, state-after) tables.
  - All 3,532 train real L0 method items had no table. 2,984 (230 classes) were re-read. 548 could not be (no probe).
  - Of the 2,984:
    - 2,429 give a constant answer (2,227 of them have fewer than 8 distinct rows; mostly locale strings).
    - 249 are pure in (state, args).
    - 131 depend on state only.
    - 97 change state.
    - 78 only fail or were never called OK.
    - 16 have hidden state.
  - Only 90 methods (104 tables, 30 of them state-after tables) have at least 8 distinct rows inside the 24 sorts.
  - The realiser (long_m3_D3, K300 HR6) gave 56 table-only fits (35 not identity or constant, many look accidental, e.g. 'mod p2 0') and 48 open. 0 are exact-checked, because none is re-runnable on the real code.
- E147: re-run check of E144's typed-subset table fits.
  - e147.py narrows the sorts per item. It checks on 2x250 fresh random inputs plus E145-style literal-aimed inputs, against the real function.
  - Of the 429 table fits:
    - 233 are refuted by random inputs and 8 by aimed inputs.
    - 38 closures were not tested.
    - 2 had a bad sort.
    - 148 survive (39 are identity or constant, 109 are other).
  - Of the 109, 68 have 2 or fewer distinct output values (degenerate: wrong-type domain, e.g. standardDeviation fed a number is constant NaN). Only 41 have varied outputs, and many of those are disguised identity ('map p0 id'). Real ones include squareNumber, cubeNumber and initial (slice 0 -1).
- E148: all typed signatures per any/union function, not just the best one.
  - It adds only 102 items (+12%). 56 are table-only; 28 survive the real-function check.
  - After removing disguised identity, about 6 genuinely new functions remain (sum x2, product, reverse, appearance order).

TOP 3 FINDINGS
1. Re-reading gives tables to 2,984 methods, but 81% (2,429) are plain constant answers. Only 3% (90) are big and typed enough to try, and none is proven. The no-table share is mostly a data fact (locale strings, getters), not a modelling gap.
2. E144's 429 table fits are mostly wrong. 56% are refuted by the real function, and only 41 survive with varied outputs. Table-only fits on typed subsets must not be counted as fits. The real-function check is cheap (under 1 minute for 429), so it should be standard.
3. Splitting any/union functions by type signature is not the way (+12% items, about 6 real). The proposals are untested: the type-erased guard view with a FAIL class (E145b), or a literal-aware constant sort for the 81% constant methods.

Caveat: the recorder pools used only 60 runs per class, so some state effects may be missed.
