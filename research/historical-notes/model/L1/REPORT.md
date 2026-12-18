# L1: rules, architecture, use cases at several levels on real repos (2026-11-24 evening)
(Written by a helper agent; saved by the main session. MAIN SESSION CHECK: looked at random rules: most of the 4,916 are SHALLOW accidental truths between unrelated functions (e.g. "baseToString commutes with cyanBright", "serialize output is a valid input of red", "toUpperCase absorbs mean"); 76 are between two copies of the same function. Truly meaningful rules (round trips, inverse pairs: 16; some establishes/keeps_pred) are a small minority. Do not read 4,916 as 4,916 useful rules.)

## Summary
1. Real functions run TOGETHER in 64 repos: 4,916 cross-function rules held on 3 fresh input sets; but 20 then 48 more refuted on 2 further fresh sets (0-refuted line FAILS); homomorphism and absorb are the weak templates.
2. Most rules are shallow (see check above); 16 real round trips (e.g. js-yaml parse(format(x)) = x, remeda fromEntries(entries(x)) = x).
3. Architecture as a nested tree, 1-4 levels per repo (dynamic): ARI vs real files 0.31 (39 repos), 0.40 on 7 held-out (0.32 without one twin-heavy repo); E96 was 0.12. Mostly from the call graph (calls only 0.25-0.35). Directories: 0.15 (fail).
4. Predicting rules for never-seen repos: precision 0.394 vs best baseline 0.249 (+14.5 points; no-twin +13).
5. Use cases (entry points) from behaviour alone: FAIL (worse than "everything is an entry point").
6. Migration value: of 84 broken rebuilds the per-function tables miss, the rules catch 26 (31%): rules are a useful second net.
7. Lean: 3 rules + 2 helper laws proven, on hand-copied models (no sorry; link to the JS not proven).

## Files: model/L1/ (PASS_LINES.md, mine.mjs, arch.py, predict.py, levels.py, lean/L1Rules.lean, out/map_*.md, out/obligations_*.json).
