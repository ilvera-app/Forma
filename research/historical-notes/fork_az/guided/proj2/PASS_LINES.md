# PROJ2 pass lines (written 2026-12-10 ~13:56, BEFORE any result)

Code copied from proj1 (read/check/verify/pipe/emit + lift2 lifter). clean5/ not touched.

## Packages (fixed rule)
ALL packages in pred1/data.pkl with >= 8 functions (313 packages, 5,485 functions). No choosing. A package that crashes or times out counts as FAILED (not dropped).
Inputs: same as proj1 (480 stored + 200 fresh + adversarial, deduped = 2,486) per function.

## Part 1 SCALE (read + checks on every package)
| id | line | pass if |
|---|---|---|
| S1 | packages processed (read + check finished, no crash of the pipeline) | >= 95% of 313 |
| S2 | read exact (lifted IR == real code on all inputs) over all 5,485 functions | reported; PASS if >= 80% of all functions (functions that do not lift count as NOT exact) |
| S3 | every reported issue (D1-D4, D7-D9) is shown by the REAL code: witness re-run in a fresh node --permission process gives the same output | 100% (any witness not reproduced = FAIL) |
| S4 | precision on a random sample of 40 reported issues (seed 7, fixed before looking), hand-labelled bug / style / false alarm | reported; PASS if bug >= 50% of the 40 |
| S5 | whole store wall time (read + check) | reported (no line); per package median and max |
Issues are found on the REAL outputs of ALL functions that ran (lifted or not); IR agreement is reported alongside.
New detectors added before results (generic, hand-written): D7 broken surrogate (output has a lone surrogate, input had none), D8 throws on '' while returning a string on >= 95% of other inputs, D9 case-mapping: output has 'SS'+lowercase where input had 'ß' (title-case ß), or a word-final 'σ' (should be 'ς').

## Part 2 ARGUMENT SHAPES (functions with 2+ parameters)
Shapes inferred from the IR only: default values, typeof checks, property reads / destructuring, method calls on the parameter, arithmetic, Array.isArray, calls of the parameter, literal args at call sites inside the package.
| id | line | pass if |
|---|---|---|
| A1 | multi-param functions where every extra parameter gets >= 1 inferred non-undefined value | reported |
| A2 | "fully checked" = A1 AND IR == real on every (input, shape) call AND real returns (no throw) on >= 50% of calls | PASS if >= 30% of multi-param exact functions become fully checked |
| A3 | issues on multi-arg calls (D1, D2) confirmed on the real code (same rule as S3) | 100% confirmed |

## Part 3 WISH -> RULES catalogue (5 wishes, each = check + IR rewrite + spec)
| wish | check that finds hits | rewrite on IR | spec (what may change) |
|---|---|---|---|
| W1 unicode letters | D3 | regex [a-z]/[A-Z]/\w -> Unicode classes + u | outputs on ASCII-only inputs must not change |
| W2 grapheme-safe split | D7 | split('') and Array.from-like char loops on strings -> grapheme split (Intl.Segmenter) | only inputs where grapheme split != split('') (flag traced at run time) |
| W3 NFKC words | D4 on NFKC-changing inputs | most-shared word helper: input NFKC-normalized | only inputs where the helper's value changed (flag) |
| W4 ß / final sigma case | D9 | single-char toUpperCase -> titlecase mapping (ß->Ss, ligatures, DŽ->Dž); string output: word-final σ -> ς | only inputs where the new mapping differs (flag) |
| W5 empty-input safety | D8 | wrap: if old throws on '' return '' | only on input '' where old threw |
Applied automatically to every package where its check has hits (exact functions only).
| id | line | pass if |
|---|---|---|
| W-a | unintended changes (outside spec) over all wish runs | 0 |
| W-b | planted-fault controls: one planted fault per wish kind, each must show unintended > 0 | all caught |
| W-c | wish reached = the wish's check has 0 hits after the edit (per package run) | reported; PASS if >= 70% of runs |
| W-d | emitted JS from edited IR == edited IR | 100% of edited exact functions |
| W-e | edit + verify time per package | median < 30 s |

## Honesty
Never round a failure into a pass. Crashes/timeouts are counted. All hand-written parts listed. No LLM timing measured. Third-party code only under node --permission (read-only fs, no children, cleared env, network blocked).
