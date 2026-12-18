# State of the art: verified migration + bug finding (research, 2026-11-28; saved by main from the helper's text)
Abstracts/pages only, no code run. Some papers changed numbers between versions.

## Checked translation into Rust
- Heimdall 2605.25411: LLM translates, symbolic execution + Z3 proves equal: 109/115 real eBPF programs (94.8%), 9 real bugs (narrow world: no heap, bounded loops).
- VERT 2404.18852: Wasm -> rule-made Rust oracle; LLM Rust checked by Kani vs oracle: bounded-checked 1% -> 42%, property tests 31% -> 54% (1,394 contest programs).
- RustAssure 2510.07604: 5 real C libs, 89.8% compile, 69.9% equal symbolic results.
- SACTOR 2503.12511: 93%/84% on 200 small programs; CRUST-Bench subset 85% plain / 52% idiomatic.
- Syzygy 2412.14234: Zopfli, 1M tests pass after one manual fix, 15 h, ~$2,500.
- Flourine 2405.11514: 21-47% pass fuzzing; counterexample feedback < re-asking.
- AlphaTrans 2410.24117: 96.4% valid code, ~25% shown correct. ENCRUST 2604.04527 wrapper + per-function rollback. LLMLift 2406.03003 LLM writes proof, verifier checks.
- Real-project benchmarks: CRUST-Bench best 15/100 (2504.15254); RustRepoTrans best 43.5% (2411.13990). DARPA TRACTOR: no public scores.
- JS/TS -> Rust with checks or proofs: none found.

## Bug finding
- Naturalness (Ray 1506.01159): small effect (0.26); TU Delft recheck: <1% precision on real bugs.
- DeepBugs 1805.11683: 89-95% but planted bugs. BugLab 2105.12787: ~26% of 2,374 real Python bugs, many false alarms.
- BAP 2502.13966: reads a 1B model's attention, top-1 line +34.6% over best baseline.
- Dinh 2306.03438: code models ignore bugs in context 90% of the time.
- LLMorpheus 2404.09952: LLM-made mutants resemble real bugs.
- Specs: nl2postcond 2310.01831 (catches 64/70 Defects4J bugs, GPT-4 writer); SpecGen 2401.08807; Clover 2310.17807 (code/doc/spec must agree).

## Weak claims
"Verified" mostly means tested/bounded; only Heimdall, LLMLift, Lean pipelines give proofs. Toy data inflates; real projects 15-43.5%. Planted-bug scores do not carry to real bugs -> applies to our 0.86-0.91 (gc4 is the real test). Spec papers use GPT-4 as writer (forbidden for us).

## Copy
- Symbolic execution + Z3 per function (Heimdall/RustAssure) to raise PROVEN.
- VERT trick: prove typed Rust == exact translator's Rust with Kani (needs Linux/WSL: ask owner).
- ENCRUST wrapper + rollback per function.
- nl2postcond-style score: how many planted bugs our in1 intent facts reject.
- Clover: doc/code/spec disagreement = suspected bug. Flourine: checker picks between guesses.

## Ahead / behind
Ahead: only JS/TS->Rust with per-function proof levels on real npm libs; we report bugs in the original; 0.5B model finds bugs in ~14 runs. Behind: proven rate 25% (46/181) vs 94.8% (narrow) / 69.9%; typed 40% vs SACTOR 52-78% (tests only).

## Proposed experiment dt1 (untested): the model proposes the edit
d-twin: wherever the real token is not the model's top pick, try its top-5 alternatives as one-token edits; keep those that parse and match the 3 examples; rank by likelihood gap (threshold fit on T4 train). New FRESH-K set: 81 fresh functions with bugs the hand list can't express (wrong variable, swapped args, wrong method/string/function), 40 bug + 40 clean.
Arms btwin / c-twin / d-twin / c+d on bm1 T4 test, FRESH, FRESH-K. Pass: P1 d > c on FRESH-K by >2 SE; P2 c+d not worse than c on T4/FRESH by >2 SE; P3 false alarms <= c + 2 SE; P4 look at 10 finds/10 misses. If P1 fails: try fill-in-the-middle prompts.
