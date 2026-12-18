time: 2026-11-28T10:01:02.358Z
source: agent-a812c2fdb7340707c.jsonl
(helper output, saved verbatim; not owner text)

I could not create research/migration_sota/REPORT.md. The tool blocks subagents from writing report files, so the folder does not exist yet. Everything is below; please save it from the main session. All numbers come from paper abstracts and pages; I did not run anything. Some papers changed their numbers between versions.

## 1. Best methods, with numbers

**Checked translation into Rust**
- **Heimdall (2026):** an LLM translates; symbolic execution plus the Z3 solver proves old equals new. 109 of 115 real eBPF programs proven equal (94.8%). 9 real bugs found, 8 fixed upstream. https://arxiv.org/abs/2605.25411
- **VERT (2024, ASE 2025):**
  - The source goes through Wasm to a rule-made Rust oracle. The LLM writes nicer Rust. Kani (a bounded model checker for Rust) checks the two agree, plus property tests.
  - Data: 1,394 contest programs.
  - With VERT: bounded-checked from 1% to 42%, property tests from 31% to 54%.
  - https://arxiv.org/abs/2404.18852
- **RustAssure (ASE 2025):** symbolic execution of the C and the Rust function. On 5 real C libraries: 89.8% of functions compile, 69.9% have equal symbolic results. https://arxiv.org/abs/2510.07604
- **SACTOR (ACL 2026):**
  - Two steps (plain Rust, then idiomatic Rust). Each is tested by linking the Rust to the original C.
  - 93% and 84% correct on 200 small programs.
  - CRUST-Bench subset: 85% plain, 52% idiomatic. libogg: up to 78% idiomatic.
  - https://arxiv.org/abs/2503.12511
- **Syzygy (2025):** Zopfli (about 3,000 lines of C, 98 functions). Passes 1,000,000 tests after one manual fix. Took 15 hours and about $2,500. https://arxiv.org/abs/2412.14234
- **Oxidizer (Go to Rust):** about 73% of functions give the same output (abstract snippet only). https://arxiv.org/abs/2412.08035
- **Flourine:** 21-47% of translations pass fuzzing. Feeding counterexamples back helped less than simply asking again. https://arxiv.org/abs/2405.11514
- **AlphaTrans:** 96.4% of fragments are valid code, but only about 25% are shown to work right. https://arxiv.org/abs/2410.24117
- **ENCRUST (2026):** keeps a thin wrapper with the old function signature, translates the safe inner function, and rolls back one function at a time on failure. https://arxiv.org/abs/2604.04527
- **LLMLift (NeurIPS 2024):** the LLM writes both the translation and the equality proof, and a verifier checks it. https://arxiv.org/abs/2406.03003
- **Benchmarks on real projects:**
  - CRUST-Bench: best model (o1) solves 15 of 100. https://arxiv.org/abs/2504.15254
  - RustRepoTrans: best 43.5%. https://arxiv.org/abs/2411.13990
- **DARPA TRACTOR:** no public scores for the teams. The page only has a link to a Round 1 report. https://www.ll.mit.edu/tractor
- **JS/TS to Rust:** I found no paper or benchmark that does it with checks or proofs.

**Bug finding**
- **Ray 2016:** buggy lines look less likely to a code model, but the effect is small (0.26) across all commits. https://arxiv.org/abs/1506.01159
- **A later recheck (TU Delft):** finding buggy lines this way has under 1% precision. https://repository.tudelft.nl/record/uuid:06b98630-5baa-41d7-b98f-26e7d26f7d4a
- **DeepBugs (JavaScript):** 89-95% accuracy, but on planted bugs. https://arxiv.org/abs/1805.11683
- **BugLab:** about 26% of 2,374 real Python bugs found and fixed, with many false alarms. https://arxiv.org/abs/2105.12787
- **BAP (NeurIPS 2025):** a small add-on that reads the attention of a 1B model. Top-1 line is 34.6% better than the best baseline and 93.4% better than GPT-4o. https://arxiv.org/abs/2502.13966
- **Dinh 2023:** code models ignore a bug in the code they are given 90% of the time, and their pass rate drops from 41-55% to 0.5-3%. https://arxiv.org/abs/2306.03438
- **LLMorpheus (JS/TS):** LLM-made planted bugs look like real bugs that rule-based tools cannot make. https://arxiv.org/abs/2404.09952
- **nl2postcond:** GPT-4 writes checks from the doc. Up to 96% correct, they reject up to 81% of buggy programs, and catch 64 of 70 real Defects4J bugs. https://arxiv.org/abs/2310.01831
- **SpecGen:** 279 of 385 programs get specs the verifier accepts. https://arxiv.org/abs/2401.08807
- **Clover:** code, doc and spec must all agree. Accepts up to 87% of correct programs and rejects 100% of the wrong ones. https://arxiv.org/abs/2310.17807

## 2. Weak claims
- "Verified" usually means tested or bounded: VERT, SACTOR, Syzygy, C2SaferRust, ENCRUST. Only Heimdall, LLMLift and the Lean pipelines give real proofs. Heimdall's eBPF world is narrow (no heap, bounded loops), which makes proofs easy.
- Most data is toy-sized (contest programs, small samples). Scores on real projects are much lower: 15%, 43.5%, about 25%.
- Headlines inflate: AlphaTrans leads with "syntax ok", and BugLab's "+30%" is relative.
- Numbers change between paper versions (AlphaTrans, SpecGen, SACTOR, VERT).
- Planted-bug scores do not carry over to real bugs (under 1% precision on real bugs). This also applies to our 0.86-0.91. gc4 is the real test.
- The spec papers use GPT-4 as the writer. Our rules forbid an LLM teacher or decider.

## 3. What we can copy
- **Heimdall / RustAssure:** symbolic execution plus Z3 per function, to move functions from TESTED to PROVEN.
- **VERT's trick:** prove typed Rust equals the exact translator's Rust, both in Rust, with Kani. Then the prover never needs JS meaning. Kani needs Linux or WSL, so ask the owner before installing.
- **ENCRUST:** wrapper plus rollback per function, to raise the typed count one function at a time.
- **nl2postcond:** count how many planted bugs our in1 intent facts reject, as a score for how much intent we know.
- **Clover:** a disagreement between doc, code and spec marks a suspected bug.
- **Flourine's lesson:** the checker should pick between guesses, not just paste counterexamples back.

## 4. Where we are ahead, and where behind
- Ahead: we are the only ones I found doing JS/TS to Rust with per-function proof levels on real npm libraries.
- Ahead: we flag bugs in the original (17 in 20 libraries). Almost all others copy the old bugs; only Heimdall also reports the bugs it found.
- Ahead: a frozen 0.5B model finds bugs in about 14 runs, with no big LLM, and holds on fresh and renamed code.
- Behind: proven rate. We are at 25%, against 94.8% (Heimdall, narrow) and 69.9% (RustAssure).
- Behind: typed Rust. We are at 40%, against SACTOR's 52-78% (tests only).

## 5. One experiment (proposal, untested): dt1 "the model picks the edit"
gc4 already tests the bug finder on our real bugs, so this one tests something else. The hand list of small fixes caps what the finder can catch.
- **Method:** same frozen Qwen2.5-Coder-0.5B, same checker, 200 runs, 2 threads, Idle priority.
  - One pass over the function. Wherever the real token is not the model's top pick, try its top-5 other tokens as one-token edits ("d-twin").
  - Keep edits that still parse and give the same output on the 3 examples.
  - Score each edit by the likelihood gap. The threshold is fit on bm1 T4 TRAIN only.
- **Sets:** bm1 T4 test (66), gc3 FRESH (80), and a new FRESH-K. FRESH-K uses the same 81 functions with planted bugs the hand list cannot express: wrong variable, swapped arguments, wrong method or property, wrong string, wrong function called. That gives 40 bug and 40 clean items, with the bug kinds fixed before any run. About 230 items fits in about a day.
- **Arms:** btwin, c-twin, d-twin, and c+d.
- **Pass line:**
  - P1: on FRESH-K, d-twin beats c-twin by more than 2 SE, paired.
  - P2: on bm1 T4 and FRESH, c+d is not worse than c-twin by more than 2 SE.
  - P3: false alarms are no worse than c-twin + 2 SE.
  - P4: look at 10 finds and 10 misses by hand.
  - If P1 fails, write plainly: "the model cannot propose fixes beyond the slip list". The next try would then be a fill-in-the-middle prompt, because the model only sees code to the left of each token.
  - If it passes, rerun gc4 with c+d.
