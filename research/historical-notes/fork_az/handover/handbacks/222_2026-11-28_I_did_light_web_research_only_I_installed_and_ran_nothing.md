time: 2026-11-28T20:48:17.753Z
source: agent-a2a2104c99c4d0a79.jsonl
(helper output, saved verbatim; not owner text)

I did light web research only. I installed and ran nothing. Notes with sources are in C:\Users\ilver\Desktop\AI\ck1\notes.md.

**Main point:** none of these tools reads JS. TLA+ checks only a model that someone writes, by hand or with an AI. That model is tied to the real code in two ways: by checking recorded traces against it, or by making tests from it. Most of our libraries are pure functions, and for those pv4 stays the main tool. The other tools help on the gaps pv4 cannot reach.

Measured numbers I found (from papers):
- **TLA+ trace checking:** found bugs in every case study (2-phase commit, key-value store, Raft, CCF). CCF: 6 bugs. TraceLink: 9 bugs on logs of up to about 100k events. OmniLink: 2 new bugs.
- **TLA+ written by AI from code (SysMoBench, 11 real systems):** the syntax is about 100% right, but on average only about 46% of specs match the real code and about 41% pass the property checks.
- **Kani:** runs over 16,000 checks on each change to the Rust standard library, and found 6 new bugs in company code. I found no speed numbers.
- **QuickCheck state machines (AUTOSAR car software):** code from 6 suppliers, 200+ issues, 100+ of them in the standard itself.
- **Code2Inv (loop rule guesser):** 106 of 133 problems, against 100 for ICE-DT and 77 for LoopInvGen.
- **UC-KLEE:** checked 800+ patches and found 12 bugs. It is only correct up to a size limit.
- **Contract-based equivalence checker (2026 paper):** zero false "equal" results on the EqBench C pairs. It also found 9 pairs that EqBench wrongly labels as equal.
- **JS port to Rust (picomatch):** passed all 1,977 tests, yet testing both side by side still found bugs caused by hidden regex state.

I found no numbers for: Verus speed in seconds, LIPuS solved count, or real bugs found by fast-check.

| Tool | What it checks | Fits our gap | Effort | CPU only? |
|---|---|---|---|---|
| fast-check `fc.commands` run on JS and Rust side by side | same results over random call sequences, with shrinking | call-sequence/state, mutation, callbacks | low | yes |
| fast-check scheduler / `scheduledModelRun` | reorders promises to find order bugs | async/order | low | yes |
| Kani | checks Rust vs Rust for all inputs up to a size (`assert_eq`) | mutation (`&mut`, Vec, String), closures, solver timeouts (bounded) | medium | yes (slow on big sizes) |
| Product program + Horn solver (REVE style; Eldarica / Z3 Spacer) | loop pairs equal for any length | "bounded only" loops, some timeouts | medium-high | yes |
| Daikon-style guessing from our recorded runs | guesses rules and types; pv4 then proves them | timeouts, loops, dynamic types | low-medium | yes |
| TLA+ trace checking / Apalache, Modelator, tla-connect | traces match a spec; tests made from a spec | async/order, state (stateful code only) | high (spec per library) | yes |
| Aeneas (Rust to pure Lean) | Rust as pure functions; `&mut` becomes "returns the new value" | mutation, with Lean proofs | high | yes |
| Verus / Creusot / Prusti | full proofs with hand-written specs | mutation, closures (Creusot) | high | yes |
| hax | Rust to F*/Lean | little: it forbids returned or aliased `&mut` | high | yes |
| Code2Inv / LIPuS / ICE-DT | guess loop rules | loops | medium, C only | yes |
| NodeRacer / NACD | Node event races | async (JS side only) | medium | yes |

Top 3 to add (all proposals, none tested here):
1. **fast-check side-by-side call sequences (JS vs Rust), plus its scheduler for async.** Cheapest, and it covers state, mutation, callbacks and order bugs. Limit: it is testing, not proof. It finds bugs but cannot say "equal for all inputs".
2. **Kani harnesses, Rust vs Rust.** Our Rust is checked against a Rust model of the JS meaning, made from our lifted terms. It handles `&mut`, Vec, String and closures automatically. Limit: it is only correct up to a size or loop limit unless we add loop contracts, and that feature is experimental. It gets slow on big strings and arrays.
3. **Rule guessing from our recorded runs, Daikon-style, then pv4 proves the guesses.** Also add a Horn-solver mode for loop pairs. Aimed at the solver-timeout and "bounded only" buckets. Limit: guesses can be wrong (the prover rejects them, so no false proof), and Horn solvers can also time out.

**TLA+ honestly:** it is worth it only for libraries that keep state or are async. It means writing one spec per library, and AI-written specs often do not match the code (about 46%). It does not help pure functions.
