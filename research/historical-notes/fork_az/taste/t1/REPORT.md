# T1: taste from real-world selection (a PROPOSAL, now tested) - 2026-12-06

## Short answer
NO. Code properties do not predict which twin the world picked, beyond simple baselines. The data is also too thin by my own line.
Package age and number of versions predict the winner as well as or better than anything computed from the code.

## Setup (pass lines were written first: PASS_LINES.md)
- Twins: night2/a groups (hand-named), 5 hand-removed members dropped. Pair = same group, different package family, same output on
  >= 85% of >= 20 rare probe inputs. 128 twin pairs. "Decisive" = one package has >= 3x the npm downloads (last month): 87 pairs, 18 groups.
- Label (no human taste): more downloads wins. Side signals: package age, version count (npm registry metadata only; 172 packages; 2 had no data).
- Features: tokens (own source), size with helpers, AST size, MDL (lzma), branches, loops, distinct built-in calls, helper calls,
  throws-less, handles-more, crowd agreement on rare inputs, cost (time per call, my own sandboxed timing run, node --permission).
- Error bars: bootstrap over groups (95%). Random flip of winner labels (200 times) gave 49.4-50.6% for every feature (code sane).

## Pass lines
| line | result |
|---|---|
| D1 data: >= 25 groups and >= 60 pairs | **FAIL on groups** (18 groups, 87 pairs). Test is thin. |
| D2 twin check: >= 80% really the same job | **FAIL, about 79%** (read 30 pairs: about 22 same job, 6 only related, e.g. hjson vs JSON parsers, hyphenate-style-name vs kebab-case). json_parse is the weakest group. |
| P1 a feature predicts selection (interval above 50%, and >= 55% on both controls) | letter-pass for 3 features, all three explained away (below) |
| P2 combined model beats best simple baseline | **FAIL**: 59% [44,71] vs "more versions" 66% [56,77]; diff -7.5 pts [-22,+6] |
| P3 shuffled labels give 50% | pass |
| P4 shortness | see below |

## Results, all decisive pairs (accuracy of "this side wins"; chance 50%)
| signal | all (87 pairs) | single-purpose pkgs (35) | age-matched (60) | without lodash (55) |
|---|---|---|---|---|
| smaller own source wins | 66% [56,74] | 60% [48,73] | 65% [50,78] | 64% [50,74] |
| bigger incl. helpers wins | 62% [53,72] | 57% [44,74] | 66% [55,76] | 51% [41,62] |
| more loops wins | 63% [53,72] | 60% [51,71] | 67% [58,75] | 49% [38,60] |
| fewer branches / fewer concepts / smaller MDL | 43% / 47% / 59% (all straddle 50) | straddle 50 | straddle 50 | straddle 50 |
| throws less = handles more inputs | 59% [47,72] | 59% [42,76] | 60% [46,72] | 53% [42,69] |
| agrees with crowd on rare inputs | 53% [38,64] | 50% | 53% | - |
| cheaper (faster) | 47% [35,58] | 54% | 45% | - |
| baseline: older package wins | 65% [52,76] | 67% [53,81] | 66% [53,79] | 58% [46,70] |
| baseline: more versions wins | 66% [56,77] | 60% [41,81] | 67% [55,78] | 55% [45,68] |
| baseline: random | 50% | 50% | 50% | 50% |
(Group-weighted averages are lower: 40-65%; see results in analyze.out.)

## What this means
- The loop and "bigger with helpers" wins are a lodash artifact: 26 of 87 winners are lodash (a brand picked for other reasons), with tiny own
  source and big helper code. Remove lodash and both go to 50%. They are not taste.
- "Smaller own source wins" (66%) survives lodash removal (64%, interval just touches 50) but is no better than package age (65%), and the
  opposite direction (size with helpers) is also "winning" in the raw data. So shortness is NOT shown to be elegance here. The R4 warning is
  not refuted and not confirmed: the data cannot separate "short is better" from "short wrapper around a hidden helper" or "short = old, popular".
- Robustness signals (throws less, handles more, crowd agreement) lean slightly the right way (59%) but intervals include 50%.
- Cost (time per call): no signal (53% [42,65]). Cheaper code is not what the world picked.
- Null check: on near-equal pairs (< 2x, 22 pairs) every code feature is at 45-57%, while "older" is at 77%: age follows popularity everywhere.
- Biggest problem: download count is mostly "who depends on me" (array-flatten has 310M downloads because express uses it), not "someone compared
  and chose". The label measures lock-in and age more than taste. I could not remove this with registry metadata alone.

## Not done (honest)
- Later-version rewrites, "re-exported or copied by others": no local data of several versions; the registry gives no dependents. Only a local
  dependents count was built (localdeps.json), not used.
- Only 18 groups; hand check by one reader (me); post-hoc subsets (without lodash, clean groups) are labelled as such and not pass lines.
- About 20 features x 2 directions were looked at: one or two intervals above 50% are expected by chance.

## Verdict (one line)
NO: world-selection labels from npm downloads do not show that objective code properties predict taste beyond package age; shortness is not shown to be elegance.

## 3 best next ideas (proposals, untested)
1. Choose pairs inside ONE package (same author, old function vs rewrite in a later version, or two exports with the same job) so popularity, age and brand cancel; needs old tarballs (not allowed now).
2. Use a cleaner selection signal: pairs where a popular package REPLACED its own helper by another (changelog / dependency swaps in package.json history), a real "someone chose".
3. Make the twins by proof (the prover rewrites a function in behaviour-preserving ways) and ask only if the system prefers the one with less cost: taste with no popularity label at all.

## Drop this line if
a re-run with >= 40 groups and a within-package label still shows no code feature above package age. Then selection-by-the-crowd is a dead label source and taste must come from proved cost / structure, not popularity.

## Files (fork_az/taste/t1/)
PASS_LINES.md, REPORT.md, members.py, npmmeta.py (npm.json), deps.py (localdeps.json), feats.py (pairs.json), cost.js + cost.py (cost.json), analyze.py (analyze.out, results.txt), extra.py.
Safety: only npm registry metadata fetched; third-party code ran only under node --permission (no writes, no child processes, cleared env, network blocked by harness), one process at a time, idle priority. Nothing left running. Small outputs (a few MB).
