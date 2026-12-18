# CP1 API: record / replay / gate as a library (for the think loop, the RSI loop, training)
Everything lives in `cp1/`. Node 24 (`NODE_PATH=tsmeasure/tools/node_modules`, `TZ=UTC`), Python 3. Nothing here edits other folders.

## The LEVEL field (owner rule, 2026-11-27)
Every gate result has `level`:
| level | meaning | may be called "verified"? |
|---|---|---|
| `PROVEN` | formal proof for ALL inputs of the stated domain (p2 prover / z3). Only for the artifact p2 itself proved. | YES (only this) |
| `BOUNDED` | formal proof inside stated bounds (loop bound, primitive inputs) | no |
| `TESTED` | record / replay / fuzz only | no |
| `REFUTED` | a real input where the candidate differs from the real library (confirmed in node) | no |
The level comes from `p2/out/RESULTS.json` (read only) via `gate.p2_level(entry)`. A proof that replay contradicts is flagged `false_proof` and the level becomes `REFUTED`.
`reward()` uses it: PROVEN 1.0, BOUNDED 0.9, TESTED 0.8 (gate passed), REFUTED 0.0, failed gate = 0.5 x share of rules held.

## 1. RECORD (node)
`node record.mjs [lib] [fn]` -> `rec/<lib>.cases.jsonl` + `rec/<lib>.lock.json` + `rec/<lib>.stats.json`.
- Line 1 = `{"$header":{lib, version, source:{files:{path:sha256}, all}, pins, codec, created}}`. Each other line = one case:
  `{"fn":"file::name","id":<12 hex>,"src":"gen|src1|aimed|trap|derived|harvest|libcall","in":[wire...],"out":{"ok":wire}|{"$throw":{name,msg,engine}},"after":[wire...],"nd":[paths]}`
- `after` = the arguments AFTER the call (mutation is part of behaviour).
- Lock (`.lock.json`): `source_fingerprint` (sha256 of the library files) and `recording_sha256` (of the whole jsonl). Edited recording or changed source = gate fails (G1).
- Nondeterminism: every input runs twice (pass A: clock 1700000000000, Math.random seed 123456789; pass B: clock +1 day, other seed, module loaded fresh). Values that differ become `{"$any":1}` wildcards (listed in `nd`).
- Input sources: ck1 aimed material (`out/pool.json` from `ck1/lib/modlits.py`), lw1 generators, src1 cases, rust-anything style TRAP corpus (`lib/inputs.mjs`: unicode/emoji/Turkish i/Kelvin/sigma/lone surrogates/-0/NaN/overflow, one parameter at a time), derived string args, harvest of the library's own tests and README (`harvest.mjs` -> `out/harvest.json`), the library's own calls (ty1 obs).
- Lossless codec `lib/codec.mjs`: `enc(value) -> wire`, `dec(wire) -> value`. Keeps undefined, NaN, -0, +-Infinity, BigInt, lone surrogates (`{"$s":[units]}`), Map/Set, Date, RegExp, Error, typed arrays, sparse arrays, key order, prototypes (`$p`).

## 2. REPLAY / DIFF (node)
```js
import { loadRecording, verifyLock, replayJs, replaySrc1, replayTy1, replayLw1Rust, Stall } from './lib/replay.mjs';
const R = loadRecording('minimist');            // {header, byFn: Map("index.js::parse" -> cases[])}
verifyLock('minimist')                          // {ok:false, why} if recording edited or source changed
replayJs('minimist', cases, (args) => ({ v: myCandidate(...args) }))   // any JS-callable candidate (concept program, LW1 term)
replaySrc1(lib, crate, fnKey, cases)            // printed Rust crate (src1 harness)
replayTy1(lib, fnKey, exe, types, ret, throws, cases)    // typed Rust exe (stdin protocol of ty1)
```
Return value: `{n, bad, skipped:{reason:count}, mismatches:[{mid, sig, id, fn, path, kind, src, in, want, got}]}`.
- `mid` = STABLE mismatch id = hash(lib, fn, case id); the same input has the same `mid` for every candidate and every run.
- `sig` = hash(fn, kind, path with indexes removed): same kind of mistake = same `sig`.
- `path` = first differing path, e.g. `out.$o[1][1]`, `after[0]`, `out.name`.
- Skipped cases are never passes: `wildcard` (Rust side cannot hold `$any`), `unrepresentable:<tag>`, `outside typed domain`, `hang`.
- Stall detector for RSI: `const s = new Stall(3); s.push(mismatchIds)` -> `{stalled, open, fixed, fresh, unchangedRounds}`; stalled = the same open set for 3 rounds.

### Mismatch -> counterexample rows (think loop / training)
Each mismatch is already a training row: `{ "fn": m.fn, "input": m.in (wire), "expected": m.want, "got": m.got, "where": m.path, "id": m.mid }`. Feed `input` + `expected` as the next must-pass example; `sig` groups rows by kind of mistake; `mid` dedupes across rounds.

## 3. GATE (python)
```python
import gate
res = gate.gate_function(lib, fnKey, rust_text_or_None, [rust_fn_name], replay_dict, baseline_n, build_dict, level)
# replay_dict = {n, bad, lock}; build_dict = {fmt, clippy, compile, why}
res -> {passed, rules:{G1..G7:{ok,why}}, level, reward}
```
Rules (full text in PASS_LINES.md): G1 lock, G2 replay 0 mismatches and >= 20 cases, G3 anti-cheat (>= 3 recorded output literals copied into code), G3b tests may not drop (`out/baseline.json`), G4 no unwrap/expect/panic where the original fails, G5 size cap 3x original lines + 50, G6 every error path has a recorded failing case, G7 rustfmt + clippy -D warnings + rustc -D warnings.
- Gate result -> reward: `res["reward"]` (see level table). Use `res["rules"]` as the shaped signal (which rule failed, with text).
- Non-Rust candidates: only G1, G2, G3b, G6 apply.

## 4. Whole re-judge
`node rejudge.mjs all` (replay of src1 / ty1 / lw1 / lw1-Rust), then `python report.py` (gate + confirm refutations in node) -> `out/GATE.json`, `out/refutations.md`.
Per-function record of an RSI round: `{fn, level, passed, reward, mismatch ids}`; the round's mismatch-id set goes to `Stall`.

## Limits
Error text of engine errors is compared by name only. Rust candidates see only values their wire can hold. Static harvest finds only calls with literal arguments. PROVEN exists only where p2 proved the artifact; this layer proves nothing itself.
