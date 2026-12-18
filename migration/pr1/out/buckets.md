| stage | bucket | count | examples |
|---|---|---|---|
| typing | T1 one value has two types (string-or-array, number-or-string, date-or-number) | 18 | color-diff/lib/convert.js::rgbaToLab; compare-versions/lib/esm/utils.js::compareStrings |
| typing | T2 type cannot be fixed (any-typed input, Option index) | 16 | fast-diff/diff.js::diff_compute_; fast-diff/diff.js::diff_halfMatch_ |
| typing | T7 mutation of objects / arrays, for-in, destructuring | 11 | fast-diff/diff.js::diff_cleanupMerge; jsesc/jsesc.js::forOwn |
| prover | P3 solver / time limit | 10 | content-type/dist/index.js::parameterValue; content-type/dist/index.js::unescapeQuotedPairs |
| typing | T0 calls a dependency package (new Bn / new Pipe) | 10 | leb128/unsigned.js::read; leb128/unsigned.js::readBn |
| typed replay | R1 no recorded case fits the typed domain (recorder never made a Date / full-arity numeric input) | 10 | ngeohash/main.js::bboxes_int; suncalc/index.js::toDays |
| typing | T4 uses a built-in global object (Array, Object, Date, RegExp, Error, Buffer, String, semver) | 9 | compare-versions/lib/esm/validate.js::validate; content-type/dist/index.js::format |
| typing | T5 functions as values / callbacks | 9 | jsesc/jsesc.js::forEach; jsesc/jsesc.js::isObject |
| typing | T9 other JS feature (new, ?., concat, toString, void) | 8 | content-type/dist/index.js::parse; content-type/dist/index.js::parseParameters |
| typing | T8 regex / string method not in the typed step | 7 | compare-versions/lib/esm/utils.js::validateAndParse; compare-versions/lib/esm/satisfies.js::satisfies |
| prover | P1 glue: prover compiles against the OLD t3 runtime (t4 helpers s_to_lower, dict_get, re_replace_fn, uri_decode_component, f_not_lt missing) | 6 | jsonpointer/jsonpointer.js::untilde; ngeohash/main.js::decode_bbox |
| typing | T6 calls a function that has no typed form | 5 | color-diff/lib/diff.js::ciede2000; compare-versions/lib/esm/compare.js::compare |
| prover | P2 glue: e2e calls the prover wrong (types split on "," inside records; no big stack -> RecursionError) | 5 | color-diff/lib/convert.js::xyzToLab; color-diff/lib/convert.js::normalize |
| typing | T3 recursive type (diff tuples / nested arrays) | 5 | fast-diff/diff.js::diff_main; fast-diff/diff.js::diff_bisectSplit_ |
| prover | P4 prover does not model a construct/type (Uni, Nul<Vec<Tup>>, split) | 3 | compare-versions/lib/esm/utils.js::tryParse; fast-diff/diff.js::make_edit_splice |
| typing | T10 typed Rust self-check differs from node in the last float bit | 1 | color-diff/lib/convert.js::rgbToXyz;  |
| prover | P5 BOUNDED only (loop bound 4) | 1 | content-type/dist/index.js::isTypeValid;  |
| prover | P6 no reason recorded | 1 | percentile/lib/index.js::validateInput;  |

by stage: typing 99, prover 26, typed replay 10; total 135
