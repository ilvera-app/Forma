# PR2 pass lines (written BEFORE the official run12)

Baseline: e2e run11 = 181 functions, 46 PROVEN, 72 typed.

## Steps 1+2 (merged into e2e, backups *_before_pr2.*)
- Extra recordings (pr1/rec -> e2e/rec_extra, hash locks kept; lock = recording sha + library source sha; negative control: edited file -> lock false, 0 replays).
- Prover call: e2e/pv_glue.py runs pv4/rust_p2.py unchanged on disk, big stack, types as JSON list, compiled against the t4 helper library (e2e/runtime/rt4 = t4/ty1/rt/rtlib.rs, sha ee2cc724447b59e1, same file the crates use).
- t4-only helper models (e2e/pv_t4helpers.py): only f_not_lt/gt/le/ge (exact IEEE meaning).

Side check already done (pr2/out/prove_P1.json): the 6 P1 functions + getSetJ now COMPILE, but none is proven:
untilde closure; ngeohash decode/decode_bbox Rust parse of the dict table; querystringify decode/encode type Nul<str>;
range-parser parse record-with-Vec return; getSetJ time limit (also with callee summaries, 300 s).

## Expected run12
PROVEN 46 -> 56 (+10: the 8 R1 suncalc functions + xyzToLab + moonCoords, as in PR1). typed 72 -> 82.
Pass = at least 54 PROVEN AND every newly PROVEN function plant-checked with 0 false proofs.
Fail = any planted bug PROVEN that is not provably the same program; or any run11 PROVEN function lost without a found reason.

## Step 4 (written BEFORE building): PLAN_95 step 2 first slice, "one value with two types -> Rust enum"
Found: t4 already prints such values as a Rust enum (Uni<num|str> -> `enum UNumStr { Num(f64), Str(S) }`) for 1 function
(compare-versions tryParse, replay clean). The other 18 T1 functions fail earlier, in the t4 type step (type clash); fixing that
printer step is NOT in this slice. The missing part for PROVEN is the prover: pv4 says "unsupported: type Uni<num|str>".
Slice = prover models the enum (e2e/pv_uni.py): `U::Num(x)` is JS number x, `U::Str(s)` JS string s (the judge's own encoding);
return types only. tryParse also needs js_parse_int = the same unknown function as JS parseInt (ASSUMED; exhaustive-bounded
check vs node: 111,226 strings, 0 mismatches, pr2/pi/).
Expected: PROVEN 56 -> 57 (tryParse). Pass = tryParse PROVEN in the official e2e run, plants all REFUTED/UNKNOWN or same program,
no other PROVEN lost. Fail = any false proof.
