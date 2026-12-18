# PR5 progress (typing step push)
Start 30.11. Official table e2e/SUMMARY.md: PROVEN 67, typed 89 of 181. Untyped now: 92 (82 printer said no + 10 leb128 absent).
(The 99 in the task = old run13 count; 7 were typed in pr3.)

## Census of the 92 untyped (from e2e graphs, typed.why), my groups
| group | n | functions | can be typed honestly? |
|---|---|---|---|
| G1 outside package (bn.js) | 10 | leb128 all | no (needs bn.js migrated) |
| G2 input is ANY JS value (type tests, objects of any shape) | 27 | kind-of 10; jsesc isBigInt isFunction isObject isMap isSet isBuffer forOwn extend forEach jsesc (10); minimist hasKey isConstructorOrProto module.exports (3); jsonpointer get set setter compile (4) | no: stays untyped |
| G3 union types (num or str, str or array, date or num, opt str) | 11 | ngeohash encode bboxes neighbor; compare-versions compareStrings compareSegments; jsonpointer compilePointer; percentile percentile; suncalc getTimes getMoonTimes; markdown-table toAlignment; color-diff rgbaToLab | some (intended domain) |
| G4 callee untyped / nested fn | 4 | ngeohash neighbors neighbors_int; compare-versions compare; color-diff ciede2000 | after callee |
| G5 diff tuples, recursive, splice, new Array (fast-diff core) | 10 | diff diff_main diff_bisectSplit_ find_cursor_edit_diff diff_compute_ diff_halfMatch_ diff_cleanupSemanticLossless diff_cleanupSemantic diff_cleanupMerge diff_bisect_ | big algorithm, hard |
| G6 objects/arrays changed in place | 6 | parse-link-header createObjects intoRels hasRel; range-parser combineRanges; suncalc addTime (global array); shell-quote closesAnsiC (regex lastIndex) | mostly no |
| G7 regex exec/match arrays, split | 6 | querystringify querystring; tinyduration parse; compare-versions validateAndParse satisfies; shell-quote matchAll expandAnsiC | hard |
| G8 other JS feature | 15 | content-type parseParameters(new) parse(?.) format(Object); strip-json-comments stripJsonComments (destructuring default); markdown-table markdownTable (concat); minimist? ; tinyduration s serialize (toString/toFixed); range-parser format; shell-quote parseInternal getVar expandAnsiCEscape (fromCharCode.apply) module.exports x2 (throw in callback); word-wrap module.exports; querystringify querystringify (for-in); parse-link-header parseLink module.exports | some |
| G9 float last bit (Math.pow node vs Rust) | 1 | color-diff rgbToXyz | no (pr3 FINDINGS 1) |
(rough groups; some functions have several blockers.)

## Log
- 14:20 A1 printer: String.fromCharCode.apply(null, [list literal]) -> concat of fromCharCode (t4/ty1/tprint.mjs, backup tprint_before_pr5_a.mjs).
  shell-quote expandAnsiCEscape now typed (judge n=161 bad=0). Prover models e2e/pv_pr5.py (hooked in pv_t4helpers.py, mind GLUE_SHA; backups *_before_pr5_a.py):
  A1 JS fromCharCode.apply, A2 Rust s_from_code, A3 constant-index charAt/slice canonical form. Debug run: expandAnsiCEscape PROVEN.
  Check vs node (pr5/tools/rechk/check_a.py, 3000x4 cases + Rust rtlib 9000): 0 mismatches. Random plants running (pr5/out/plant_eace.log).
- 14:45 toAlignment (markdown-table): A4 typeof test on Option<T> = is_some/is_none + narrowing; A5 codePointAt (printed helper pr5_code_point_at, sha-locked) ; A6 Rust Option<f64> == (IEEE inside Some).
  DOMAIN hint toAlignment Option<str> (README). Typed (judge n=262 bad 0). Debug run PROVEN. check_b.py: z3 formula 8530 cases + Rust helper 20000 cases vs node: 0 mismatches.
  A6 also fixes an old pv4 hole: Rust `==` on two unknown Option<f64> values used structural equality (Some(NaN)==Some(NaN) true, Some(0.0)==Some(-0.0) false: wrong for Rust f64).
- expandAnsiCEscape random plants: 5 REFUTED, 3 UNKNOWN, 0 PROVEN. Hand plant eace_h1: UNKNOWN.
- 15:00 ngeohash: A7 (number into Option<num> var/param = Some), A8 (dead hoisted var not printed), A9 (dead-initial-value skip per function, was by name across functions), A10 (nested function declaration used before its place: moved; may throw), A11 (outer `var x;` used only inside one nested function = its local), DOMAIN encode/bboxes numeric.
  Typed now: encode (judge n=51), neighbor (75), neighbors (376), neighbors_int (88); bboxes printed but 0 recordings in domain (stays no-cases). No ngeohash rust file of an old typed function changed.
- 15:10 tinyduration s: A12 empty {} literal fix (getMoonTimes), A13 toFixed (exact big-integer port, 300,000 node cases 0 mismatches, also the final clippy/rustfmt text), Number toString(), A14 `if (!v) leave` on Option<prim>.
  s typed (judge n=64 bad 0). Prover run going.
- 15:30 getMoonTimes typed (A12 + A15 `let x;` compared with undefined = Option, judge n=3 bad 0). tinyduration s: prover UNKNOWN (solver timeout on 3 goals: num_to_str -> indexOf -> slice -> parseInt chain), stays TESTED.
  Lemma check (pr5/tools/lemma_idx.py): JS and Rust index models (slice/substring/charAt/charCodeAt) are the same terms (unsat, controls sat). So no extra rule needed there.
- toAlignment: hand plants 3/3 REFUTED. pv4 random plants (pr3 plant.py) hit mostly the printed helper (parse errors); new tool pr5/tools/plant5.py plants only inside the target function.
- 15:40 A17 [..].filter(Boolean).join(sep) rewrite + DOMAIN serialize/format (README shapes). Regression reprint of all typed functions running (pr5/tools/regress.sh). Recheck of all 67 PROVEN queued (pr5/out/recheck.jsonl).

## PR5b (continued 7.12, after owner stopped the first run)
- State check 7.12: PR5a files consistent (results.json 98 typed-pass; regress SAME for all 92 base files; recheck of all 67 PROVEN: 67/67 (pr5/out/recheck.jsonl)). e2e/SUMMARY.md still the old table (67 / 89): official runs never done. Backups *_before_pr5b_a.* of tprint, run, domain, pv_pr5, pv_t4helpers, mind; results_before_pr5b.json; rejudge_ty1_before_pr5b.json; e2e/SUMMARY_before_pr5b_start.md.
- tinyduration serialize typed (A17 + DOMAIN, judge n=26 bad 0). range-parser format typed after printer fix: `for x in &v.iter().cloned()` -> `(&v).iter().cloned()` (tprint.mjs line 329; judge n=21 bad 0). Typed now 100 of 181.
- Census of the 81 still untyped, by probe (pr5/tools/probe.mjs): see pr5/CENSUS_B.md
- Official runs (pr5/out/official/*.log, e2e/SUMMARY.md): markdown-table proven 2->3 (toAlignment), shell-quote 0->1 (expandAnsiCEscape), tinyduration 2 (serialize typed, prover UNKNOWN), range-parser (format typed, prover UNKNOWN: Vec of records not supported by the prover type step), ngeohash typed 10->14 (prover UNKNOWN: 4 need a dictionary/tuple model + JS object read with a symbolic key; encode needs s_join_opt; neighbors_int callee).
- Tried and REMOVED (not used by any verdict): B1 `if let Some(v) = e {..}` parser model, B3 `.is_some_and(truthy_num)` model (e2e/pv_pr5_pr5b_experiments_unused.py). serialize would still need JS `.filter(Boolean)` + 7 calls of s (solver timeouts) -> no PROVEN expected.
- ngeohash dictionary (decode, decode_bbox, neighbor, neighbors): Rust side needs tuple + dict_get model (written, worked: parse passed), JS side stops at "object with dynamic key"; a sound JS model needs Object.prototype hits (key 'constructor' etc. give a function, not undefined) -> not done.
