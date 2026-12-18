# Pass lines for taste1 (written 2026-11-23 BEFORE any run on the test sets; not to be changed after)

Question: can taste (small programs) be had WITHOUT losing the 1-try solve rate?
Same data, same test sets (test10..test15, 200 wishes each = 1200), same generator as splitter_v2.
Settings (threshold / weight / margin) are picked on val8 only (rule in taste.py `select`), before the test run.
Reference = label-A model of the same kind (from splitter_v2: raw-A solved 1198/1200 = 99.83%, size 1.20x best; hand-A 1200/1200, 1.25x).

For each new variant (main model = raw conv net; hand model = comparison):
0. WRONG = 0: every returned program is exact, checked with BOTH core.ts evaluators (verify.ts). Any wrong = FAIL.
1. SOLVE: pooled 1-try solve rate on test10-15 within 1 point of the label-A model (raw: >= 98.8%), AND on every test size >= A minus 2 points.
2. SIZE: mean (parts / best parts at the shallowest depth) on solved wishes, pooled <= 1.08, and lower than label-A (1.20 raw).
3. DEPTH: mean (levels - d*) on solved wishes <= 0.25.
4. CHECKS (T3 only, and any k=2 variant): median checks on test15 <= 2.5x the median of the same kind label-A k=1.
5. Report also: per-depth solve rate, visible "can't" count (= unsolved; must be shown, never wrong).
A variant PASSES only if 0-3 (and 4 where it applies) all hold. The k=2-everywhere variants are reference rows, not candidates.
