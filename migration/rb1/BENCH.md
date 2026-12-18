# RB1 BENCH: the frozen list (written 2026-11-25 BEFORE any run of READ/realise/check)
Rule: all 20 libraries were fetched with `npm pack --ignore-scripts` (no install, nothing run), one released version each, frozen here.
None is in data_night/out/train.jsonl (173 train repos), data_night/repos_new, tsmeasure/repos, repos_excluded, repos_list*.txt, VERSIONS.txt, or any earlier test set (ft1, mg1, mg2).
Only the INVENTORY (function count by name) was run before freezing; no table, net or checker run.
"Function" = every named top-level function (or the default export function) in the listed source files, exported or not (helpers count).
Not counted (limit): class methods, functions inside wrapper blocks (UMD/IIFE), object-literal methods. Libraries whose functions were all hidden that way (utf8, base-64, sprintf-js, hi-base32, blueimp-md5, ieee754, word-count, email-validator, luhn, haversine, fast-levenshtein) were left out before freezing: that is a limit of the benchmark, listed here.
Public = exported by the package (module.exports / export).

| # | library | version | kind | files | functions |
|---|---|---|---|---|---|
| 1 | word-wrap | 1.2.5 | string | index.js | 4 |
| 2 | compare-versions | 6.1.1 | validation/parsing | lib/esm/utils.js, lib/esm/compare.js, lib/esm/validate.js, lib/esm/satisfies.js | 11 |
| 3 | content-type | 3.1.1 | parsing | dist/index.js | 8 |
| 4 | range-parser | 2.0.0 | parsing | dist/index.js | 4 |
| 5 | parse-link-header | 2.0.0 | parsing | index.js | 6 |
| 6 | querystringify | 2.2.0 | parsing | index.js | 4 |
| 7 | tinyduration | 3.4.1 | date/parsing | dist/index.js | 5 |
| 8 | fast-diff | 1.3.0 | string diff | diff.js | 19 |
| 9 | minimist | 1.2.8 | parsing | index.js | 4 |
| 10 | strip-json-comments | 5.1.0 | parsing | index.js | 4 |
| 11 | shell-quote | 1.12.0 | parsing | parse.js, quote.js | 8 |
| 12 | jsesc | 3.1.0 | string | jsesc.js | 14 |
| 13 | color-diff | 1.4.0 | math/color | lib/diff.js, lib/convert.js | 10 |
| 14 | markdown-table | 3.1.0 | string | index.js | 4 |
| 15 | jsonpointer | 5.0.1 | parsing/data | jsonpointer.js | 7 |
| 16 | ngeohash | 0.6.4 | math/geo | main.js | 15 |
| 17 | suncalc | 2.1.4 | math/date | index.js | 28 |
| 18 | leb128 | 0.0.5 | data/bytes | unsigned.js, signed.js | 10 |
| 19 | kind-of | 6.0.3 | validation | index.js | 10 |
| 20 | percentile | 1.6.0 | math | lib/index.js | 6 |
| | TOTAL | | | | 181 |

Inventory per library (name*=public / parameter count): rb1/out/inventory_frozen.txt. Source copies: rb1/repos/<lib>/package (untrusted data, never installed).

## Dependencies (black boxes, public, read-only) added to rb1/deps/node_modules AFTER the freeze, only so the real library code can run
xtend 4.0.2 (parse-link-header), bn.js 5.2.5 and buffer-pipe 0.0.5 (leb128). They are not counted as functions. (Found by READ as "missing"; added before any realiser run.)
