time: 2026-11-24T18:09:53.732Z
source: agent-a4b8197f8f7258616.jsonl
(helper output, saved verbatim; not owner text)

## REPORT: L1 (middle and top layers on real repos), folder model/L1/

## Summary
1. I ran real functions TOGETHER on aimed inputs in 64 repos and mined cross-function rules at 3 levels: function pair, component, whole repo. Rule scope per level is in the Rules table.
2. 4,916 distinct cross-function rules held on 3 input sets (A mine, B fresh, C fresh), non-trivial, copies counted once. 41 repos have at least one. 3,084 are in the stronger templates (without valid_input and normalised).
3. The rules are NOT all stable. On a final fresh set D, 20 of 4,916 were refuted. On another fresh set E, 48 of the 4,896 that passed D were refuted. So the pass line "0 refuted" FAILS.
4. The weak spot is two templates. homomorphism: 34 of 619 refuted on E. absorb: 9 of 806 refuted on E. commute, establishes, keeps_pred, valid_input and inverse: 0 refuted on E.
5. Architecture as a nested tree with a dynamic number of levels per repo (1 to 4). Against real files, ARI is 0.31 over 39 repos and 0.40 on 7 held-out repos. E96 had 0.12. Directory ARI is only 0.15 (fail).
6. The call graph (including helper functions that are not concepts) does most of the work. Calls only give 0.25. Calls + text + types give 0.31. Rule links add nothing (0.314 vs 0.312). Held-out gain over calls-only is only +0.05 (fail against my +0.10 line).
7. Rule prediction on never-seen repos works. Precision at K is 0.394 for the model vs 0.249 for the best baseline (+14.5 points). On the no-twin subset it is 0.382 vs 0.251 (+13). This uses single-function information only.
8. Use cases (entry points) from behaviour alone FAIL. F1 is 0.056 against 0.111 for "everything is an entry point". Only 6% of held-out concepts are real exports.
9. Migration: on 84 broken rebuilds (mutants) that the function's own table cases miss, the cross-function rules catch 26 (31%). Pass.
10. Lean: 3 mined cross-function rules proved, plus 2 helper laws. The proofs are on hand-copied models of the functions. The link to the JavaScript text is NOT proved.

## Method, with the level the owner asked for
- Functions run: 3,000+ real functions. They come from the real4 split graphs joined to r2/work/*.fns.json (the code). Only functions with 1 or 2 plain arguments (no callbacks) were mined: 64 repos, 51 repos produced held rules.
- Input sets: A is mining. B, C, D, E use new seeds and new vocabularies. A rule is kept only if it has 0 violations on A, B and C. D and E are post-hoc checks.
- Templates (17): inverse, idempotent, involution, agree, absorb, normalised, commute, valid_input, establishes, keeps_pred, same_verdict, below, same_order, commutative, idem_bin, assoc, homomorphism.
- Filters: non-trivial (outputs vary, f changes the input at least 3 times) and substantive (neither function is identity-like on more than 80% of the inputs).
- Real file layout was used ONLY as the truth in evaluation.

## Tables

### Rules (per level)
| item | number |
|---|---|
| candidate (pair, template) checks | about 293,000 |
| refuted on A | 194,437 |
| trivial / vacuous | 81,344 / 6,752 |
| refuted on B / C | 302 / 224 |
| held on A, B and C (all) | 10,005 |
| substantive cross-function (f differs from g), distinct by function body | 4,916 |
| of these, the functions sit in different real files (repo / module level) | 4,663 |
| single-function laws (idempotent, involution, commutative, assoc) | 324 |
| refuted on D / on E (after D) | 20 of 4,916 (0.41%) / 48 of 4,896 (1.0%) |

Rules by predicted tree level, for 4,913 rules with both functions in the tree (the third column is a name I gave to the rest of the counts):
| scope | count |
|---|---|
| inside the finest components | 217 |
| inside a middle component | 1,696 |
| inside the coarsest cut | 2,043 |
| across the coarsest components (repo level) | 957 |

By template (distinct substantive): valid_input 1093, absorb 813, normalised 739, homomorphism 628, commute 544, keeps_pred 537, establishes 376, agree 110, same_verdict 57, inverse 16, below 3.

Top repos: es-toolkit 2098, mathjs 743, fp-ts 306, remeda 282, date-fns 276, colord 219, just 198.

### Architecture, ARI vs real files (oracle k, same repo set as E96: at least 8 concepts and at least 2 files)
| method | 7 held-out repos | 39 repos (CV) | dir ARI (39 repos / 25) |
|---|---|---|---|
| random | -0.02 | -0.02 | -0.01 |
| text only (E96-like) | 0.17 | 0.13 | 0.04 |
| types only | 0.10 | 0.09 | 0.06 |
| calls only | 0.35 | 0.25 | 0.10 |
| text + types | 0.12 | 0.13 | 0.08 |
| L1 (calls + text + types) | 0.40 | 0.31 | 0.15 |
| L1 + rule links | 0.40 | 0.31 | 0.13 |

- Dynamic tree, no oracle k, 39 repos: best level 0.33, level with k closest to the real file count 0.29. Directory ARI at best level 0.20.
- Levels per repo: 0 levels in 3 repos, 1 in 5, 2 in 14, 3 in 31, 4 in 4.
- Held-out repos, file ARI (L1): js-yaml 0.50, ky 0.39, chroma-js 0.36, dayjs 0.36, ts-pattern 0.21, d3-scale 0.12, just 0.85. just has many twin copies (index.mjs and index.cjs), which inflates it. Without just the held-out mean is 0.32.

### Prediction on never-seen repos
| task | model | best baseline | other baselines |
|---|---|---|---|
| rule ranking, R-precision, 10 held-out repos (8,024 candidates, 454 true) | 0.394 | 0.249 (template + type signature) | template 0.130, random 0.055 |
| same, no-twin subset (7,771 candidates, 442 true) | 0.382 | 0.251 | random 0.07 |
| component membership (file ARI) | 0.40 | 0.35 (calls only) | text 0.17 |
| entry points F1 (held-out) | 0.056 | 0.111 | |

The 5-fold repo CV for rule ranking did not finish. I killed it after the held-out results were saved. No CV number is claimed.

### Migration test
- 1,709 real mutants (not behaviour-equivalent) of functions that have rules. 34 functions were skipped because their own table does not replay.
- Killed by the function's own table: 1,625. Killed by rules: 796. Both: 770.
- Survived the table: 84. Rules kill 26 of them (31%).
- Table cases are strong. The rules are a second net, not a replacement.

## PASS_LINES result (file model/L1/PASS_LINES.md, written before the analysis)
| line | result |
|---|---|
| R1a at least 300 distinct cross-function rules | PASS (4,916) |
| R1b 0 refuted on final fresh set | FAIL (20 on D, 48 more on E) |
| R2 at least 100 rules across files | PASS (4,663) |
| R3a mean ARI vs files at least 0.25 | PASS (0.312) |
| R3b held-out repos ARI at least 0.25 | PASS (0.40; 0.32 without just) |
| R3c ARI vs directories at least 0.20 | FAIL (0.149 mean; 0.169 held-out) |
| R3d dynamic levels, no oracle, at least 0.15 | PASS (0.29 to 0.33) |
| R4a rule prediction at least baseline + 10 points | PASS (+14.5; no-twin +13.1) |
| R4b component prediction at least best baseline + 0.10 | FAIL (+0.05 vs calls only; +0.23 vs text-only) |
| R5 entry points F1 at least baseline + 10 points | FAIL |
| R6 mutants: rules catch at least 10% of table survivors | PASS (31%) |
| R7 at least 3 mined rules proved in Lean | PASS (hand-copied models) |

Nothing was rounded into a pass.

## 5 real cross-function rules (tested, plain words)
1. js-yaml (held-out repo): resolveYamlFloat undoes representYamlFloat, so parse(format(x)) = x.
2. remeda: fromEntries(entries(x)) = x. fp-ts: reverse after reverse gives back the list (Array.reverse with ReadonlyArray.reverse).
3. es-toolkit: toUpper(upperFirst(x)) = toUpper(x). upperFirst changes nothing that toUpper can see.
4. es-toolkit: isSafeInteger(toLength(x)) is always true. toLength output is always a valid input of that check.
5. date-fns: daysToWeeks and monthsToQuarters commute. This one is proved in Lean on whole numbers.

## 2 component maps in plain words (held-out repos, never seen in training)
**js-yaml**
- 108 concepts in 3 levels (49, 22 and 6 components). The real repo has 25 files. File ARI 0.50.
- Biggest component (84 concepts): the reading and writing core. It takes mostly objects and gives text or yes/no. It has 24 rules inside, and the entry points it finds are load, readFlowCollection, readBlockSequence, readBlockMapping and readDoubleQuotedScalar. It mostly sits in parser.ts and scalar_styler.ts.
- A small component of 12: building the tree from events (eventsToAst, buildCollection, rawTag, anchorName).
- A component of 4: tag definitions (defineScalarTag, defineSequenceTag, defineMappingTag, YAMLException).
- A component of 3: walking the tree (visit, visitNode, loadAll).
- A component of 2: timestamps (makeUtcDate, resolveYamlTimestamp).

**chroma-js**
- 38 concepts in 3 levels (23, 6 and 2 components). The real repo has 18 files. File ARI 0.36.
- Main component (37 concepts): colour blend modes (normal, multiply, darken, lighten, screen, overlay, burn, dodge). It has 23 rules inside, mostly "absorb" (rounding and reverse steps).
- The helper `each` (curried, takes functions) sits alone.
- Weak: the top cut is nearly one blob, so the top level says little.

More maps are in out/map_{js-yaml,chroma-js,ky,dayjs,d3-scale}.md.

## Migration: rules as proof obligations
- out/obligations_{js-yaml,chroma-js,dayjs}.json: each rule in plain words with a "tested" label and its input counts. Example for js-yaml: 35 obligations. A rebuild in another language must keep them.
- The mutation test above is the evidence that they catch broken rebuilds.
- Rules that hold only because of a gap in the aimed inputs (homomorphism, absorb) must be labelled "weak" in a migration. Commute, establishes, keeps_pred and valid_input were stable.

## Limits (honest)
- Only about 3,000 functions with 1 or 2 plain arguments were mined. Classes and callbacks were not mined. For those I only have the R2 state statements (inherited, not new).
- Many rules are "accidental truths" between unrelated functions. valid_input and normalised (1,832 of the 4,916) are the weakest.
- Round trips are rare in utility libraries: only 16 inverse pairs.
- Rules that look held can fail on new inputs, as D and E show. Treat all rules as tested, never proved. Only the 5 Lean theorems are proved, and on hand-copied models.
- Architecture: the gain over calls-only is small. Directory structure is poorly predicted. Rule links add nothing for grouping. Entry-point (use case) detection from behaviour fails. Use-case grouping ARI vs directories is 0.08 over 4 repos (weak).
- 7 held-out repos are eligible for ARI. Small repos make the numbers noisy.
- Rule-prediction candidates still include some identity-like rules, so the model may partly learn "identity-like function".
- No names were used as features. Names appear only in the printed maps.

## Files (all under C:\Users\ilver\Desktop\AI\model\L1\)
- PASS_LINES.md
- prep.py, mine.mjs (miner; also modes MUT=1 and RECHECK=1), run_mine.py (supervisor that bans functions that hang), rules_report.py, rules_report2.py, common.py, arch.py, predict.py, levels.py, obligations.py, peek.mjs
- lean/L1Rules.lean (compiles with `lean`, no sorry)
- out/: cands_all.json, substantive.json, rules_summary.json, arch_results.json, dyn_levels.json, trees.json, entry_results.json, levels_summary.json, map_*.md, obligations_*.json
- work/: prep/, rules/, recheck/, mut/, logs. predict_results.json was NOT written, because the CV was killed.

## Re-run
1. `cd model/L1; PYTHONUTF8=1 python prep.py`
2. `python run_mine.py` (about 10 min, 2 processes, TZ=UTC)
3. `python rules_report.py; python rules_report2.py`
4. `python arch.py`
5. `python levels.py`
6. `python predict.py` (slow; the CV part did not finish)
7. For D and E rechecks and mutants, write work/mut_rules.json from out/substantive.json, then run `RECHECK=1 python run_mine.py <repos>` and `MUT=1 python run_mine.py <repos>`.
8. Lean: `lean lean/L1Rules.lean`.
