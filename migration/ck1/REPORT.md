# CK1: TLA+ and other checkers (web research only). Notes: ck1/notes.md
- No tool reads JS. TLA+ checks a hand/AI-written model; links to code via trace checking or test generation. AI-written TLA+ from code matches real code ~46% (SysMoBench).
- Fits pure functions: pv4 stays main. Others fill gaps.
Top 3 (proposals, untested):
1. fast-check model-based call sequences JS vs Rust (+ scheduler for async): state, mutation, callbacks, order. Testing, not proof. Low effort.
2. Kani harnesses Rust vs Rust model from lifted terms: &mut, Vec, String, closures; bounded unless loop contracts. Medium.
3. Daikon-style rule/invariant guessing from recorded runs, pv4 proves them; Horn-solver mode for loop pairs: timeouts, bounded-only. Low-medium. (Fair place for the AI guesser.)
TLA+: only worth it for stateful/async libraries; one spec per library.
