# ck1 notes: checkers to fill pv4 gaps (web research, 2026-11-28)

Light web research only. No tools installed or run. "measured" = number taken from a paper/abstract; "not found" = I looked and did not get a number.

Our gaps (pr1/out/buckets.md): T7 mutation (11), T5 callbacks (9), T1/T2 dynamic types (34), P3 solver timeout (10), P5 bounded only, plus async/order and call-sequence/state bugs (not a bucket yet).

## 1. TLA+ / Apalache / PlusCal on real code
- TLA+ does NOT read code. It checks a hand (or LLM) written model. Link to code is by traces or generated tests.
- Trace validation (Cirstea, Kuppe, Merz et al., arXiv 2404.16075): instrument code (Java lib: notifyChange/log -> JSON), TLC checks the trace fits the spec. Case studies: 2-phase commit, KV store, EWD998 (~500 LOC), 2 Raft impls, CCF. Found discrepancies in ALL case studies. States per trace small (19..297 with full info). Adopted by etcd.
- CCF "smart casual verification" (arXiv 2406.17455): 6 bugs prevented in production system.
- TraceLink (OOPSLA 2025, PGo): 9 bugs, logs up to ~100k events / 26 processes.
- OmniLink (arXiv 2601.11836): unmodified concurrent code, linearizability in TLC; 2 new bugs (BAT, ConcurrentQueue), WiredTiger validated.
- Model-based tests from TLA+: Modelator (Informal Systems, Apalache makes test traces; used by Atomkraft/Cosmos; marked unstable), tla-connect Rust crate (test gen + trace validation + counterexample replay via Apalache). Apalache supports only a TLA+ subset.
- Code -> TLA+ by LLM: SysMoBench (arXiv 2509.23130, ICLR 2026), 11 real systems: syntax ~100%, runtime 30-92%, conformance avg ~46%, invariants ~41% (16%..81% by model). So extracted specs are often "textbook", not the real code.
- Fit for us: only the async/order + call-sequence gaps, and only for stateful parts (most of our libs are pure functions -> TLA+ adds little there). For pure functions pv4 is already the right tool.

## 2. Rust verifiers on our output
- Kani (AWS, CBMC bounded model checker, arXiv 2607.01504): automatic, no annotations; harness = kani::any() inputs + assert_eq!(a(x), b(x)). Handles &mut, Vec, String, closures, dyn trait (bounded). Loop/function contracts make it unbounded (loop contracts experimental). 16,000+ harnesses per change on Rust std; 6 new bugs in industry. Speed: not found as numbers; known to blow up on big Vec/String sizes and long loops (bound them). Best fit for equivalence: Rust-vs-Rust (e.g. our Rust vs a reference Rust model of the JS semantics), not JS directly.
- Verus (MSR/CMU, SMT/Z3): needs specs + proofs; SOSP'24 says faster than Dafny, smaller queries; exact millibenchmark seconds not fetched. Limited &mut returns, partial Rust coverage. Effort high.
- Creusot (Why3, prophecies for &mut): supports Fn/FnMut/FnOnce/move closures, iterators with side effects (Bily et al. 2023). Needs specs; effort high.
- Prusti (ETH, Viper): separation logic; closures research (Wolff 2021). Effort high; tool activity lower lately (my impression, not checked).
- Aeneas (Charon -> pure Lean): &mut becomes "take value, return new value" = exactly a functional model, nice match with our Lean kernel. Limits (docs snapshot): no closures / fn pointers yet, nested loops limited, safe Rust only.
- hax (Cryspen, F*/Lean via Aeneas): &mut forbidden in return types and when aliasing; F* backend mature, Lean backend young. Used on libcrux crypto.
- JS-vs-Rust equivalence: none of these read JS. Need a Rust (or Lean) model of the JS side. Our lifted terms can play that role.

## 3. Equivalence checkers with loops / mutation
- RVT (Strichman): bottom-up over call graph, loops -> recursion, proven-equal callees -> uninterpreted functions. Works when loops/recursion are "in sync"; fails otherwise (2207.14364 extends to multiple recursive calls).
- REVE / LLREVE (KIT): product program -> Horn clauses, Z3/Eldarica find coupling invariants. Proved equality of string functions across C stdlib implementations.
- UC-KLEE (Ramos & Engler, CAV 2011; USENIX Sec 2015): symbolic exec equivalence of real C routines; complete only up to input size (bounded). 2015: 800+ patches BIND/OpenSSL, 12 bugs.
- EqBench (MSR 2021): ~147 eq / 125 non-eq C+Java pairs, with loops/arrays/strings. Older tools were tested only on easy cases.
- Partial-contract regression verification (Charalambous, Cordeiro et al., arXiv 2607.10291, ESBMC-based + LLM contracts): sound on EqBench-C, zero false proofs, found 9 EqBench pairs wrongly labelled equivalent.
- PEQcheck: 5/12 equivalent sequential tasks (weak).
- Idea fit: product-program + Horn (REVE style) is the known answer for P5 "bounded only" loops; pv4 could emit CHC to Eldarica/Z3 Spacer for loop pairs. Proposal, untested.

## 4. Stateful / sequence checking
- fast-check (JS): fc.commands + modelRun / asyncModelRun / scheduledModelRun; fc.scheduler reorders promises deterministically for race finding. No published bug counts found (one user report: 1 race found).
- QuickCheck state machines (Hughes/Quviq): AUTOSAR, 6 suppliers, 200+ issues, 100+ in the standard itself. Shrinks failures to short command lists.
- Rust side: proptest-state-machine crate (same idea).
- Differential JS vs Rust over call sequences: blog evidence only: picomatch Rust port passed 1,977 tests but differential fuzz still found bugs (regex lastIndex state); semver port: 8 bugs from differential fuzz. Matches our "state" gap exactly.
- Node async race tools: NodeRacer (ICST), NACD (ECOOP 2025, better than NodeRacer/Node.fz), NRace (6 races, 5 confirmed in 10 apps). Node bug study: 65% atomicity, 30% order, 5% starvation.

## 5. Learned / data-driven guessers (no big LLM)
- Code2Inv (NeurIPS 2018, GNN + RL): 106/133 vs ICE-DT 100, LoopInvGen 77, C2I 73. Slow per problem (minutes), C only.
- LIPuS (ISSTA 2023, RL): exact solved count not found; its 30 non-linear problems reused by later work.
- LimICE (arXiv 2607.27606, LLM+ICE): 349/367.
- Classic LLM-free: ICE-DT, LoopInvGen (data driven, CPU), Daikon (guess invariants from recorded runs; we HAVE recorded runs). Type guessing from runs = our recorder already does it.
- Fit: P3 timeouts and loops (need invariants). Daikon-style guess from our recorded cases, then pv4 checks = cheap, CPU only. Proposal.
