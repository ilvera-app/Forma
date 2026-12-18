time: 2026-11-22T22:22:51.413Z
source: agent-a4e084007130a3427.jsonl
(helper output, saved verbatim; not owner text)

I ran all three tests. The deep trees (A) and the no-hand-features model (B) passed every pass line. Taste (C) failed its main line: programs got small, but the one-proposal solve rate dropped. Below is the full report text for `toyworld/splitter_v2/REPORT.md`. I did not write that file myself.

# Learned splitter v2: deep trees, no hand features, taste (toy world, 2026-11-22)

## Summary (10 lines)
1. Wrong programs: 0 of 22,069. Every returned program was checked with both core.ts evaluators (behavior and behavior2).
2. A. DEPTH: the library holds only the 6 one-part pieces (x, y, 0, 1, 2, 3). Test wishes need 2-7 levels; 579 need 4, 254 need 5, 129 need 6.
3. A. With 1 proposal per wish and no going back, the hand-feature model solved 1200 of 1200 test wishes (10-15 parts). It solved 100% at every depth, so the rate stays flat.
4. A. Per level: 0 fatal wrong picks at every level (8,886 picks). Median 21 checks at 15 parts; the search engine needs 6,273.
5. B. NO HAND FEATURES: a small conv net that sees only the raw child wishes (16x16 grid: cared yes/no, value) solved 1198 of 1200 with 1 proposal. That is 99.6-100% at every depth.
6. B. Its fatal wrong picks: 2 of 8,381. Within half a point of the hand-feature model on every size.
7. C. TASTE: training on "shallowest AND fewest parts" makes programs small: 1.04x the best size instead of 1.25x.
8. C. But with 1 proposal it now fails much more: 77.5% (hand) and 91.2% (raw) instead of 100%. FAIL of the "no loss" line.
9. C. With 2 proposals per wish the taste models get back to 98.3% (hand) and 99.9% (raw), still small (1.04x / 1.06x). They use about 4-6x more checks, still about 50x fewer than search.
10. Pass lines: A 5/5 PASS, B 3/3 PASS, C: C1 FAIL for both models, C2 PASS hand / FAIL raw, C3 PASS both.

## What was built (all in toyworld/splitter_v2/; nothing else changed)
- **world.ts**: the same language and same engine as engine.ts (x, y, 0..3, add, if; numbers wrap at 256). The library size is a setting.
  - It also holds an exact "oracle" used only for measuring, never by the generator. For any wish it finds the shallowest depth d* and the fewest parts at that depth.
  - It uses one safe shortcut: with no wrap possible, a value reachable in d levels is at most 15*(d+1).
  - Check: the oracle's d* equals the engine's depth on all 1,443 test wishes (two separate codes agree). Its "can't build" count equals the generator's "can't" count in every run.
- **dump.ts**: makes the data.
  - Library = programs up to 2 parts = only the 6 leaves. Pieces up to 3 parts (18 pieces) still gave only 1-3 levels at 11-12 parts, so it was not used.
  - Training = all wishes of programs up to 8 parts, plus loose versions and their child wishes: 30,927 training wishes, d* 1-3 only.
  - 243 wishes of 8 parts held back (val8).
  - Test = 200 random wishes each of 10, 11, 12, 13, 14, 15 parts, never trained on.
  - Labels per wish:
    - A = every split that keeps the shallowest depth.
    - C = the A splits that also give the fewest parts.
- **splitter2.py**: models and generator.
  - The generator is the same as v1: level by level, all open wishes of a level proposed at once. A wish is finished only by an exact library match.
  - Models:
    - "hand": the v1 hand-made features, 8,077 numbers.
    - "raw": a 3-layer conv net, 6,185 numbers. Its input per child wish is only the 256 cells (cared 0/1, value/64). It sees no counts, no line fits, no row/column checks.
    - "rawmlp": a plain MLP on the same raw cells, 78,269 numbers.
  - The conv net was chosen as THE raw model on val8, before the test.
- **verify.ts**: checks with both evaluators.
- **analyze.ts**: per-level wrong picks via the oracle.
- **examples2.py**, **trace.py**: real examples.
- **probe.ts**: depth check used to pick the library.

## Results [TESTED], test wishes 10-15 parts (1200), 1 proposal per wish (k=1)

| model | solved | d*=2 / 3 / 4 / 5 / 6 | size vs best | depth over d* (mean) |
|---|---|---|---|---|
| hand-A | 1200/1200 | 100 / 100 / 100 / 100 / 100% | 1.25x | 0.01 |
| raw-A (conv, no hand features) | 1198/1200 | 100 / 100 / 99.8 / 99.6 / 100% | 1.20x | 0.09 |
| rawmlp-A (extra, no pass line) | 1114/1200 | 100 / 97.3 / 92.9 / 90.9 / 90.7% | 1.12x | 0.11 |
| hand-C (taste) | 930/1200 | 87 / 85 / 77 / 81 / 86% | 1.04x | 0.21 |
| raw-C (taste) | 1094/1200 | 100 / 97.5 / 90.3 / 87.0 / 93.0% | 1.07x | 0.15 |
| hand-C k=2 | 1179/1200 | | 1.04x | 0.20 |
| raw-C k=2 | 1199/1200 | | 1.06x | 0.12 |
| rule (not learned) | 0/1200 | | | |

- "Size vs best" = program parts / fewest parts possible at the shallowest depth.
- **Checks** (median, 1 per wish looked at + 1 per split tried, as in engine.ts):
  - hand-A: 12 at 10 parts, 21 at 15 parts.
  - Engine: 1,288 at 10 parts, 6,273 at 15 parts.
  - k=2: 57-128 checks.
- **Size grows with depth when taste is not trained.** hand-A is 1.13x the best at d*=3, 1.24x at d*=4, 1.34x at d*=5, 1.39x at d*=6.
- **Per level (k=1, picks / wrong picks / fatal):**
  - hand-A: 0 fatal at every level, 7 non-fatal wrong picks, all at the root.
  - raw-A: root 1443/64/1, level 1 2286/46/1, level 2 2368/17/0, level 3 1500/4/0, level 4 590/1/0, levels 5-9 0.
  - hand-C: root 1443/258/113, level 1 1662/174/102, level 2 1771/68/44. Taste errors are mostly in the top 3 levels.
- **Why taste fails (real trace, hand-C, 14-part wish):**
  - After good first steps, a part of the wish was "y-1" (values 0, 1, 2 … 14). The model picked "add 3", the cheapest-looking move.
  - The numbers wrapped to 253, 254, 255 and nothing could build them. It ended in a visible "can't", not a wrong program.
  - Taste labels favour big pieces, and a big piece that overshoots is fatal.
- **Extra after the pass lines (not part of them):** training on both labels in one loss (AC) did not help. hand-AC k=1 79% pooled, rawmlp-AC k=1 92%. 0 wrong of 5,350.

## Real examples
1. **hand-A, 15 parts, d*=6, 18 checks (engine 8,489):** `if x then (x + (if y then (y + (y + (y + 1))) else 2)) else (if y then 1 else 2)`. Hand check x=2, y=3: 2+3+3+3+1 = 12, and the wish says 12.
2. **raw-A, same wish, 6 levels:** `x + (if x then (y + (y + (y + (if y then 1 else 2)))) else (if y then 1 else 2))`. A different but correct program, found from raw cells only.
3. **raw-A "can't" (1 of 2), 10 parts:** row x=0 is y, all other rows are 11. A wrong first pick; it showed a visible "can't" after 38 checks.
4. **hand-C, 14 parts, 14 parts = best:** `if x then (if y then 3 else y) else (y + (2 + (if y then y else 3)))`. For comparison, hand-A programs are often 18 parts for similar wishes.

## Pass lines (PASS_LINES.md, written before the test run)
- 0 wrong: **PASS** (0 of 16,719 in the test run, 0 of 5,350 extra).
- A1 deep enough: **PASS** (579 / 254 / 129 wishes at d* = 4 / 5 / 6).
- A2 flat with depth: **PASS** (100% in every bucket).
- A3 fatal picks at most 2% per level: **PASS** (0%).
- A4 checks at most 1/5 of the engine: **PASS** (21 vs 6,273).
- A5 median depth over d* at most 1: **PASS** (0 on every size).
- B1 raw at least 95% at every depth: **PASS** (lowest 99.6%).
- B2 raw within 5 points of hand on every size: **PASS** (lowest 99.5 vs 100).
- B3 raw fatal picks at most 2% per level: **PASS** (highest 0.07%).
- C1 taste with at most 2 points loss: **FAIL**.
  - hand-C 61.5% at 14 parts vs 100%.
  - raw-C 84.0% at 15 parts vs 100%.
- C2 size at most 1.05x and below the A model:
  - hand-C **PASS** (1.039 vs 1.249).
  - raw-C **FAIL** (1.072, below A's 1.197 but over 1.05).
- C3 mean depth over d* at most 0.25: **PASS** (hand-C 0.205, raw-C 0.154).

## TESTED vs PROPOSAL
- **TESTED:**
  - Everything in Results, Examples and Pass lines.
  - Leaves-only library, 10-15 parts, d* 2-7.
- **PROPOSAL (untested):**
  - Taste may need a safety signal: learn "can this child still be built" (fatal or not) next to "how small".
  - Or use k=2 only where the model is unsure.
  - A raw model with more data/epochs may close the size gap.

## Honest limits
- **Choices are few.** With only 6 leaves there are 7 possible splits per wish (v1 had 132), so each choice is easier. The hand model was 100% right on held training wishes after 1 epoch.
- **The world is simple.** At these sizes every wish is 4 zones (x=0 or not, y=0 or not), each a sum of x, y and constants. Real code is not like this.
- **The raw model still gets some help.** The split rules compute the child wishes for it, and value/64 scaling and zero padding (edge position) are given. No facts about the children are hand-computed. It sees only the children, not the parent.
- **One raw model was picked by me.** The conv vs MLP choice was made on val8 before the test. The MLP alone would have FAILED B1 (90.7% at d*=6).
- **Depth 7 is barely tested:** only 1 wish.
- **Test wishes are new, but parts of them may not be.** Their child wishes can equal training wishes.
- **The non-learned rule is a weak baseline.** Adding a constant never changes its score, so it loops and gets 0%.
- **Library of pieces up to 3 parts was not tested deeply.** It needs bigger programs (over 15 parts) to reach depth 3 or more.
- **CPU time:** about 40 minutes in total.

## Files (all in C:\Users\ilver\Desktop\AI\toyworld\splitter_v2\)
- **Code:** world.ts, dump.ts, splitter2.py, verify.ts, analyze.ts, examples2.py, trace.py, probe.ts.
- **Pass lines:** PASS_LINES.md.
- **Logs:** log_run_test.txt, log_analyze_test.txt, log_train_raw_A.txt, log_train_raw_C.txt.
- **Data folder data_k2/:**
  - Input data: lib.json, train.json, tests.json.
  - Models: model_hand_A/C/AC.npz, model_raw_A/C.npz, model_rawmlp_A/C/AC.npz.
  - Results: results_val/test/extraAC.json.
  - Recorded picks: nodes_val/test/extraAC.json.

## How to re-run (CPU, about 40 minutes total; conv training about 8 minutes each)
Python = `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`; run from toyworld/splitter_v2:
1. `node --max-old-space-size=12000 dump.ts 2 k2`
2. `python splitter2.py train data_k2 hand A` (and the same for `raw A`, `rawmlp A`, `hand C`, `raw C`, `rawmlp C`)
3. `python splitter2.py run data_k2 val` (val8 only)
4. `python splitter2.py run data_k2 test`
5. `node verify.ts data_k2 test`
6. `node --max-old-space-size=12000 analyze.ts data_k2 2 test`
7. Extra: `python splitter2.py train data_k2 hand AC`, `python splitter2.py train data_k2 rawmlp AC`, `python splitter2.py run data_k2 extraAC`, `node verify.ts data_k2 extraAC`
8. Examples: `python examples2.py data_k2 test "hand-A k=1" test15 all 2`, `python trace.py data_k2 hand C test14 2`

