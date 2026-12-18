# PV4 TRUSTED BASE (what the proofs rely on, plainly)

Status words: PROVEN-2 (two solvers) / EXHAUSTIVE-BOUNDED (every input up to a stated size vs real node) / TRANSLATION-VALIDATED (port vs V8 13.6 source, solver) / TESTED / ASSUMED.
"Removed" is written only where a file in pv4/ holds the proof. Status "PENDING" = the run that decides it was not finished when this file was written; the final report has the result.

| # | Assumption | PV3 | PV4 | Evidence file |
|---|---|---|---|---|
| 1 | Lifted LW1 term == real JS (lifter) | ASSUMED, tested | ASSUMED. New check: MODEL CHECK evaluates the A term at 200 inputs and compares with real node | rust_p2.py (MODELCHECK=1) |
| 2 | Symbolic JS operator model (sem.py/engine.py) is the ES meaning | ASSUMED | ASSUMED (same model check as 1) | - |
| 3 | Symbolic Rust model (rust3.py) == rustc behaviour of the printed code | tested 300 inputs | ASSUMED. Model check: B term vs compiled exe | rust_p2.py |
| 4 | One solver (z3) is right | ASSUMED | REDUCED: every unsat answer re-checked by cvc5 1.4.2 (dual.py, dualcheck.py); DRUP + drat-trim certificates for pure FP/BV lemmas | dualcheck.py, lemmas4/certify.py |
| 5 | z3 `simplify`/rewriting inside the engine, path pruning | ASSUMED | pruning queries re-checked by cvc5; `simplify` still ASSUMED | data4/goals |
| 6 | Math.floor/ceil/trunc = fp.roundToIntegral RTN/RTP/RTZ | implicit | PROVEN-2 vs exact integer spec, all doubles | lemmas4/round_exact.py, data4/lemmas4_round.json |
| 7 | Math.round FP form == floor(x+1/2) | tested 2e6 | PROVEN-2 (sem form and Rust form), all doubles | same |
| 8 | Rust index helpers: hand transcription (rust2.rb_*) == rtlib.rs | tested | PARTLY REMOVED: the REAL rtlib.rs text of clamp_idx == engine spec sem.clamp_bv PROVEN-2 (z3+cvc5, all doubles, len < 2^32). rel_idx, js_round vs sem and all 'exact integer spec' versions: runs did not finish (killed after 20 min), still ASSUMED. PV3 lemmas clamp_idx also certified (DRUP + drat-trim VERIFIED) | lemmas4/helpers_real.py |
| 9 | string helpers (s_slice, s_substring, s_code_at, s_char_at, s_index, s_index_of, s_cat, s_len, s_split, s_join) same as JS | ASSUMED (same function both sides) | EXHAUSTIVE-BOUNDED vs node: all strings up to length 4-6 over a 5-symbol alphabet incl. lone surrogates, 24 edge numbers (0 mismatches). Not proven for all strings | strtest/ |
| 10 | whitespace test `is_ws` | ASSUMED | EXHAUSTIVE over all 65536 code units (0 mismatches). Trim/case helpers are not used by the 70 functions | strtest/ |
| 11 | regex engine on the 3 patterns used (validateStrict, isNumber hex, isNumber decimal) | ASSUMED | EXHAUSTIVE-BOUNDED: all strings length <= 5-6 over class alphabets, plus every one of 65536 code units inside 14 x 4 skeletons (0 mismatches). Engine not proven | strtest/ |
| 12 | number -> text (js_num_to_str) | ASSUMED | ASSUMED (4 functions use it). Not reduced | - |
| 13 | sin cos tan asin acos atan atan2 (fdlibm port) same as node | ASSUMED same UF | asin: TRANSLATION-VALIDATED, all doubles (9 path pairs unsat; interpreter checked on 300 inputs: C++ term == node, Rust term == compiled port). __kernel_sin, __kernel_cos: validated (all inputs). acos: 9 of 10 path pairs unsat, 1 pair UNKNOWN (300 s). sin, cos, tan, atan, atan2: NOT finished (runs killed for CPU), still ASSUMED | tv/ |
| 14 | node's Math.sin/cos use that fdlibm source, not glibc (V8_USE_LIBM_TRIG_FUNCTIONS) | ASSUMED | ASSUMED, tested by concrete inputs only | tv/concheck.py |
| 15 | Math.pow: js_pow = x.powf(y) = platform libm, node also std::pow | ASSUMED | ASSUMED (not fdlibm in V8 13.6; both call the C runtime pow) | ref/ieee754_136.h |
| 16 | sin/cos/tan for |x| > 2^19*pi/2 (kernel_rem_pio2 loops) | ASSUMED | ASSUMED (outside the validated domain) | - |
| 17 | process.env has no PARSE_LINK_HEADER_*; typed-array tables = values node computes | ASSUMED | ASSUMED | - |
| 18 | unwrap_or_else closures pure and evaluated eagerly | ASSUMED | ASSUMED | - |
| 19 | Option<f64> params are None or number; string length < 2^32; Date NaN or |ms| <= 8.64e15 | ASSUMED | ASSUMED | - |
| 20 | `new Date()` is one unknown value | ASSUMED | ASSUMED | - |
| 21 | Record equality ignores key order | ASSUMED | ASSUMED | - |
| 22 | Vec params bounded <= 3 | BOUNDED | BOUNDED | - |
| 23 | Rust integer arithmetic wraps / no overflow panic in the compiled runtime; f64->int casts saturate | ASSUMED | ASSUMED (user code only has `as f64` casts) | - |
| 24 | Test exes were compiled against t3 rtlib in PV3 | gap | strtest/ and tv/ use the t4 rtlib.rs source directly (the file the task names); the 70 printed functions are unchanged text | strtest/main.rs |

## New PV4 findings that change the trusted base
| # | Finding | Effect |
|---|---|---|
| 25 | Summary hole: a callee summary was used without checking that the callee text in the caller file is the proven text. A planted bug inside a callee (suncalc toDaysTT plants) came out FALSE-PROOF (prover equal, tests differ). | FIXED in PV4 (rust_p2.fn_closure_hash, data/summaries.json rebuilt with hashes). Same plants now REFUTED/UNKNOWN. Unmutated proofs are unaffected (hashes match). |
| 26 | Error MESSAGE text is not compared (tests compare thrown/not thrown; snap_eq ignores message when one side has none). Plant checkHeader str-lit (message changed) is PROVEN. | OPEN GAP, listed. Proofs say: same value or same kind of failure. |
| 27 | Math.pow = platform libm pow on both sides (V8 13.6 uses std::pow for Math.pow, legacy fdlibm pow is not used) | ASSUMED (cannot be proven by us) |
| 28 | Whether node runs the fdlibm sin/cos source or glibc's (V8_USE_LIBM_TRIG_FUNCTIONS) | ASSUMED; concrete checks for asin/acos matched on 300 inputs; sin/cos not run |
