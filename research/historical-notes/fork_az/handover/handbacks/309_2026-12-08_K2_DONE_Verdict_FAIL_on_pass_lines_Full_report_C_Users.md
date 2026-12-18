time: 2026-12-08T00:22:57.583Z
source: agent-abc9d5ac50fb53eea.jsonl
(helper output, saved verbatim; not owner text)

K2 DONE. Verdict: FAIL on pass lines. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\k2\REPORT.md (pass lines first: PASS_LINES.md). No process of mine runs.

RESEARCH. Actually read (abstract pages only): ExeDec, CrossBeam, LambdaBeam. From my own knowledge, NOT re-read: FlashMeta/PROSE witness functions, Escher/Myth, Probe, CEGIS/sketch, observational equivalence, DreamCoder library learning.

BUILT: backward decomposition in search_k2.js. It has four parts:
- Residual chain: piece g, residual table, then find h. Up to 3 stages with a beam.
- Structure split: split x and y in step, pool the parts into one table. Solved by a piece, a first/rest pair, or a character table.
- Case split: a predicate from 30 text features or any memory piece.
- Constant affix.

RESULTS (strict 240, k=20, same rule and sandbox):
- K2 rebuilt 68. BUILD 72, FIND 64. K2 or BUILD together 81. Line was >=82 (BUILD+10): FAIL.
- Early kill hit: after 69 targets K2 had 0 beyond BUILD+FIND (3 after all 240).
- Hand check: only 9 K2-not-BUILD successes exist. 7 are single pieces (the vote won, no composition). One is a chain of escape cousins. One is a coincidence. Real compositions: 0 of 9 (line was 70%): FAIL.
- Controls (forward-only at equal time, random decomposition, shuffled examples): NOT RUN, because the early kill came first.
- Mean 21 s per target.

WHAT IT CAN WRITE (all small): piece-after-piece, a piece on the first char, if/else on a feature, a piece mapped over lines or words. Composition correct where no single piece is correct: 9 of 240 (4-16). About 4 of those 9 are real tricks (jsonify.parse=json-buffer.parse(strnum(x)); iconv canonicalize=slug(camelCase(x)); isAlphanumerical=isAlphanumeric(first char); isDecimal=isNumber(first char)). Real share is 44%.
It CANNOT write a new algorithm, anything with no near piece, or edge-case algorithm differences. The character table rebuilt nothing. Depth 3 reached 1 target. Backward search prunes the search but creates no pieces.

GROWTH (your question; counts of 240; interval = bootstrap over targets; oracle = some piece is correct on unseen inputs, picker ignored):
- Single-piece oracle, old pool only: 150: 19.8; 300: 33; 600: 48; 1.2k: 64 (52-76); 2.4k: 77 (63-90).
- Single-piece oracle, 12.5k pool: 300: 13.8; 600: 24; 1.2k: 39; 2.4k: 58; 5k: 81 (69-93); 10k: 103 (89-117); 12.5k: 110 (94-125).
- Shape: about +14 targets per doubling on the old pool, about +20 on the 12.5k pool. That is log-like, not linear and not exponential. The last 1.26x step gave only +7.
- Picker with the g2 rule (most examples matched, shortest on ties): 2.4k: 46; 5k: 59; 10k: 77; 12.5k: 81. Oracle minus picker: 12 at 2.4k, 29 at 12.5k (12% of targets). Picking is the biggest lever measured. K1's 57 used another rule, so the rule matters.
- Composition oracle in my search, same memory subsets, 167 common targets:

| memory | single | any composition | composition where no single works |
|---|---|---|---|
| 1,200 | 51 | 53 | 6 |
| 2,447 | 55 | 57 | 6 |

  Full 240 at 2,447: single 77, any composition 80, composition-new 9.
- G-line (set before looking): composition-new must grow >=2x faster than single and reach >=10. Result: 6 to 6 vs 51 to 55, and 9<10, so FAIL on this data.
- HONEST LIMITS ("not decided"):
  - My 2-chain search hit its 12 s cap on 153 of 240 targets at 2,447 (47 of 167 at 1,200). Composition is undercounted, more so at the larger size.
  - The 3-stage search hit its cap on 125 of 240.
  - Size 600 was started but starved of CPU by another job and killed, so NOT measured.
  - 5k and 10k compositions: NOT run (N^2 pairs; g2's own BUILD crashed at 12.5k).
  - The single-oracle curve for the 12.5k pool has no leak hand check by me. Some new pieces may be cousins of targets.
- So there is no evidence that composition grows faster than single pieces, and no proof that it does not.

NEXT 3 (proposals, untested):
1. Fix the picker. Ask 1-3 extra distinguishing inputs among pieces that fit all 20 examples (the gap is 29 of 240 at 12.5k).
2. Library learning. Store verified compositions as new pieces, so memory grows by products without N^2 search.
3. Widen the input types (numbers, lists, 2 args): 574 of 988 python functions were dead only for type.

Drop this line if a full-budget run (no cap hits, 600-5,000) still shows composition-new <10 of 240 and not growing, or a hand check of 20 finds <70% real.

FILES: all in C:\Users\ilver\Desktop\AI\fork_az\guided\k2: REPORT.md, PASS_LINES.md, search_k2.js, run_k2.py, curve_k2.py, oracle_single.py/.json, hand_k2.py, score_k2.py, res_k2_*.jsonl (240), res_s1200_*.jsonl (167). Nothing outside k2 was changed; night*/, e2e/, pv4/, Lean and Ilvera OS untouched.
