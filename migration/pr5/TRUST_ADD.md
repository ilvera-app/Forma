# PR5 trust additions (what a PROVEN now also rests on)

Printer (t4/ty1/tprint.mjs, backup tprint_before_pr5_a.mjs) - no trust needed for proofs (the prover reads the printed Rust), but each rule must replay all recordings:
- A1 String.fromCharCode.apply(null, literal list) = concat of fromCharCode(item).
- A4 typeof v === "string"/"number"/"boolean"/"undefined" on an Option<prim> local = is_some / is_none (+ narrowing).
- A5 codePointAt -> printed helper pr5_code_point_at.  A13 toFixed -> printed helper pr5_to_fixed; Number toString() -> js_num_to_str.
- A7 number/text/bool into an Option<T> variable or parameter = Some(value). A8 dead hoisted var not printed. A9 dead first value skipped per function.
- A10 nested function declaration moved before first use (no declarations in between), may throw. A11 outer `var x;` used only by one nested function that always sets it first = its local.
- A12 empty {} literal. A14 `if (!v) leave` on Option<prim>: v.unwrap_or(falsy) + truthy test. A15 `let x;` compared with undefined = Option<T> starting None.
- DOMAIN hints (t4/ty1/domain.mjs): markdown-table/toAlignment Option<str>; tinyduration/s (Option<num>, str); ngeohash encode (num,num,Option<num>), bboxes (num x4, Option<num>).

Prover models (e2e/pv_pr5.py, installed from e2e/pv_t4helpers.py; mind.py GLUE_SHA includes pv_pr5.py):
- A1 (JS) String.fromCharCode.apply(null|undefined, ARR) with ARR a known heap array = fromCharCode(items...). EXACT (ES spec). node: apply == concat on 3000 lists.
- A2 (Rust) s_from_code(x) = Unit(low 16 bits of ToInt32(x)) = the JS fromCharCode model. EXACT. node + rtlib: 3000 + 3000 cases, 0 mismatches.
- A3 (both) constant index k (integer 0..2^31): charAt(k) / s_char_at(s,k) = SubSeq(s,k,1); slice(k) / s_slice(s,k,None) = SubSeq(s,k,len-k). EXACT. node + rtlib 3000x4, 0 mismatches.
- A5 (both) codePointAt(k) / pr5_code_point_at(s,k) (sha-locked text) for constant k = one formula (ES 22.1.3.4). z3 formula vs node 8530 cases, Rust helper vs node 20000 cases (all positions): 0 mismatches.
- A6 (Rust) `==`/`!=` where a side may be a number: If(both numbers, IEEE ==, structural ==). Fixes old hole (structural == on two unknown Option<f64>).
- A13 (both) toFixed(x, d) / pr5_to_fixed(x, d) (sha-locked): f = ToIntegerOrInfinity(d); RangeError (V8 message) if f infinite, < 0, > 100; else the SAME unknown function toFixed(x, f).
  ASSUMED: pr5_to_fixed == node toFixed. Checked: 300,000 node cases (random bits, ties, subnormals, 1e21 edge, bad digits), 0 mismatches (pr5/tools/rechk/gen_c.mjs, to_fixed_final.rs).
Checks: pr5/tools/rechk/check_a.py, check_b.py, gen_c.mjs (+ chk_c2.rs).
