# T4 PASS_LINES (written BEFORE the final runs; not changed after)
Same frozen list as T3: the 181 functions of rb1 (20 libraries). No function added or dropped. A failure is never rounded into a pass.
Before = T3 numbers: typed-pass 70 / 181, solid 42, clippy+rustfmt clean 70, CP1 gate pass 58.

## What "pass" means (same as T3, nothing loosened)
SCORE 2 (typed Rust, no dynamic value type) counts a function only if ALL hold:
- P1  The printed file is SELF-CONTAINED (runtime inlined: t4/ty1/rt/rtlib.rs) and `rustfmt --check` is clean.
- P2  `rustc -D warnings` clean AND `clippy-driver -D warnings` clean on the whole file. The printed code has NO `allow` of any lint. (The runtime keeps T3's allow list; T4 additions to the runtime need none.)
- P3  0 mismatches vs node on >= 20 typed inputs (generated + aimed + the library's own recorded calls), with value, thrown class and message. 
- P4  CP1 GATE (cp1/gate.py rules G1..G7, read only) on the cp1 recordings, replayed with t4/gate/judge.mjs: 0 mismatches on >= 20 replayable cases, anti-cheat G3, no unwrap G4, size G5, error paths G6, build G7.
Headline numbers: (a) typed-pass = P1+P2+P3, (b) GATE-pass = P1..P4. Both reported.

## New types and their exact meaning (T4)
- N1  Nul<T> = T or JS null (printed Option<T>). Option<T> = T or undefined (as in T3). A recorded value of the wrong one (null where Option, undefined where Nul) is OUTSIDE the typed domain (skipped, never a pass). If one function result can be both null and undefined it is refused.
- N2  `x === null`, `x !== null`, `x == null`: exact for Nul / Option / plain types (never-equal cases are constants).
- N3  Union of number | text | boolean as a Rust enum, made only where `?:` branches or `return`s of different primitive types meet. Wire form in the tests: {"n":..} {"s":..} {"b":..}. Operations on union values are NOT built (no typeof narrowing, no compare): such functions are refused.
- N4  Tuples: an array literal of 2+ different primitive types is a Rust tuple; literal index x[0], x[1]. Tuple parameter types come from the hand-written domain hints (t4/ty1/domain.mjs).
- N5  Read-only dictionary: a plain object filled at module start (text keys, one value kind) is printed as a data table. Lookup d[k] gives DictValue<T> = T, absent, or a value inherited from Object.prototype (constructor, toString, __proto__ ...). The inherited value is only allowed to be used as a NUMBER (JS gives NaN for both undefined and an inherited function); any other use (+, text, truthiness, ===undefined, returning it, storing it) is refused. `k in d` uses the exact Object.prototype key list.
- N6  `"k" in record`: the field is Option<T>; a field PRESENT with value undefined in an INPUT is outside the domain (skipped). Result records built by an object literal print present-undefined fields as "k": undefined (exact), fields added later by assignment only when set.
- N7  try { } catch (e) { } without finally: the body runs in a closure returning Result; ANY JsErr thrown inside (throw, throwing calls, decodeURIComponent/encodeURIComponent errors, runtime TypeErrors) is caught. The catch variable may not be used. try inside a callback, nested try, break/continue inside try: refused.
- N8  Narrowing: `if (!x) leave;` / `if (x === undefined) leave;` (leave = return/throw/break/continue), `if/else` and `?:` on `x === undefined` give the rest of the code the value itself (printed as match).
- N9  switch on text/number: strict equality, groups of empty cases, every non-empty case must leave (no fallthrough); else refused.
- N10 str.replace(regex, callback) with the matched text only; the callback may throw (becomes Result).
- N11 A function that returns a value on some paths and `return;` / `return undefined` / falls off the end on others returns Option<T> (None = undefined); `return null` mixed with values gives Nul<T>.

## Domain rules kept from T3
D1 (null is not undefined) is now exact (N1). D2 strict equality between different primitive types is constant. D4 callbacks: map, filter, forEach, some, every, reduce, find, findIndex, sort, replace; callbacks other than replace may not throw. D5 "solid" = typed-pass AND every library call recorded for it fits the typed domain.
Domain hints (domain.mjs) are a PROPOSAL written by hand from the intended domains in in1/intent and the libraries' own docs: color-diff normalize / rgbaToLab (numbers in the R,G,B,A or r,g,b,a record), fast-diff remove_empty_tuples (list of [number, text]). Recorded calls outside these types are skipped by the judge.

## What is NOT built (stays refused, with the printer's reason)
for-in, try/finally, new of classes / Array(n) / Error values, function used as a value in other places, exec-style regex state, recursive types (fast-diff diff_main family), unions of records, union parameters with typeof narrowing, string-to-number coercion (ngeohash encode with text coordinates), bn.js (leb128).
Tests, not proofs (level TESTED).

## Amendments made after the first full run and BEFORE the final run (the first full run found these with the gate)
- A1  A result that holds a non-global regex `match()` array is refused: such an array also carries index, input and groups, which a Rust Vec cannot (the gate showed 211 mismatches for compare-versions validateAndParse; the first run had counted it as typed-pass).
- A2  The judge now decodes a record exactly: a key is present only if the Rust encoder wrote it (fields built by an object literal write "k": null for undefined; fields added later by assignment are omitted when absent). Before, the decoder added absent optional keys as undefined.
- A3  A typed-pass function that is not clippy/rustfmt clean does not count in the headline "clean" column (suncalc getSetJ: 9 parameters, clippy too_many_arguments; the printed code may not carry an allow).
