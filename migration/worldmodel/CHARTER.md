# CHARTER: proving the architecture before building it

Written 2026-11-22. This file is the ONLY to-do list. If work is not a row here, it does not happen.

## 0. The rule that stops drift

1. Every piece of work is one ledger row (section 5).
2. A row ends in exactly one state:
   - PROVEN: a Lean file, exit 0, no unfinished proofs, only the 3 standard axioms, and negative controls that Lean refuses.
   - TESTED: a script anyone can rerun, with numbers, and a test that is meant to FAIL when the claim is false (mutants, adversaries).
   - BY-NATURE: nobody can prove it (see section 3). The design must CONTAIN it: it can only produce "can't" or "ask", never a silently wrong result. The containment itself must be PROVEN or TESTED.
   - DEAD: the claim is false. The architecture changes, and the change is logged.
3. Order: a thin line through EVERYTHING first (vertical slice), then widen. Riskiest rows first.
4. A new row needs a written reason that points at a goal in section 1.
5. Every result is logged in section 7, including failures. No result is hidden.

## 1. Goals (what the architecture must deliver)

- G1 SPEED: about 10000x faster than LLM generation, measured end to end, on the benchmark.
- G2 QUALITY: 100% correct. Rewritten code behaves identically. No wrong output is ever accepted.
- G3 ONLY CORRECT MOVES: no invalid syntax, no infinite loops, no races, no bugs against the wish.
- G4 CHECKER INSIDE: the verification is part of the AI, not an outside compiler.
- G5 SMART: best practices, scalable, secure. Expressed as part of the wish, checked by the same checker.
- G6 DETERMINISTIC RESULT: the same wish gives the same behavior. How it is reached may differ.
- G7 OUTSIDE WORLD is part of the intent.
- G8 HONEST "CAN'T": reasoning-time limit that can be set, and a visible "can't" (never a fake answer).
- G9 UNDO belongs to the framework.
- G10 NOT A PILE OF RULES: adding a language construct must not mean rewriting the kernel.
- BENCHMARK: rewrite a whole repo into another language with identical behavior.

## 2. The architecture (what is being tested)

Six parts. Only the kernel is trusted.

1. OBJECT: a derivation tree. Each node has a wish (what it must achieve) and a frame (what it may touch).
   Children refine the node. Leaves are core commands. Zoom out = look at wishes only. Zoom in = expand a node.
   The object can only be built by legal moves, so it is always valid.
2. KERNEL: a small program that decides one legal-move check at a time. It is generic over a language
   definition. It is proven sound in Lean, and the Lean code is compiled and run (not re-written).
3. PROPOSER: untrusted. Proposes moves. May be a learned model, a lifter, or random. Wrong proposals are
   refused by the kernel. A bad proposer costs time, never correctness.
4. PRINTER: turns leaf commands into target-language text. Last step. Syntax cannot be wrong because
   the object never was text.
5. INTENT: words -> draft with slots -> safe wish; the outside world answers between phases. (built: Intent2, Slots, Outside)
6. FRAME: budget (fuel), "can't" with witness, undo (history of valid objects).

## 3. What nobody can prove, and how the design contains it (BY-NATURE)

- BN1 What the person MEANT. Words are not math. Containment: the safe wish (what all readings allow),
  questions, and a visible "can't". Proven already (Intent2, Slots). The choice of readings stays an assumption.
- BN2 "Our model of language X is what real X does". No full formal spec exists for most real languages.
  Containment: the benchmark behavior is defined against the model; the model is tested against the real
  language on large input sets (differential tests). Reported as TESTED with counts, never as PROVEN.
- BN3 How good the learned proposer is. Containment: kernel refuses wrong moves (PROVEN), so quality of the
  proposer only changes how often the answer is "can't". Its SPEED is measured, not promised.

## 4. Test kinds (what "TESTED" means here)

- DIFF: run source and rewritten code on many inputs, compare outputs. Target: 0 mismatches.
- MUTANT: make wrong rewrites on purpose. Kernel must refuse every non-equivalent one. Target: 100% refused, 0 false accepts.
- ADVERSARY: a proposer that tries to trick the kernel (random, greedy, hostile). Target: 0 wrong accepted.
- SPEED: wall clock, single core and all cores, on real repos. Baseline stated in numbers, with a sensitivity table.
- COVERAGE: share of real functions the core language can express; the rest must be a visible "can't".

## 5. Ledger

Status: OPEN / PROVEN / TESTED / BY-NATURE / DEAD

### Phase 0: ground
| id | claim | status |
|----|-------|--------|
| P0.1 | Lean runs where long tests can run (cloud or user machine) | TESTED (Lean 4.36.0 in cloud; all 8 existing files rebuild, exit 0) |
| P0.2 | Lean code compiles to a native program and runs fast (the proven code IS the running code) | TESTED (lean -c, leanc -O3: 10^8 loop steps in 0.5 s) |
| S0 | Scope from real data: which features real functions use (8435 functions, 5 repos) | TESTED (see log 2026-11-22 coverage) |

### Phase 1: vertical slice (one real function, all the way, thin)
| id | claim | goal | status |
|----|-------|------|--------|
| S1 | Core language v3: loops with a measure (terminate), arrays, procedures with wishes | G3 G10 | PROVEN for what exists: every run of every object ends (World3.no_infinite_run, Cost3.no_infinite_run); loops over finite data are built-in operations (Lst rung: map, sum, length, indexed read/write). A loop whose exit depends on data and has no bound is a visible "can't" (never guessed). Procedures with wishes = holes of the zoom (A2) |
| S2 | Kernel: a COMPUTABLE check, generic over a language definition, proven sound | G2 G4 | PROVEN (Kernel.lean, Arith.lean, CheckK.lean: 10 axioms prints standard, 4 guard-necessity theorems, 6 controls refused, 4 concrete derivations accepted by Lean's own kernel) |
| S3 | Lift: a real code subset -> object. Source behavior = the object's meaning | BENCH | TESTED (BY-NATURE BN2): lifter TypeScript -> typed object, 180 of the 185 real numeric functions lifted (slice/lift.js), the 5 others report why; every lifted function agrees with the original (S5) |
| S4 | Printer: object -> second language text | BENCH | TESTED: printer object -> Python, C, JavaScript (slice/print.js); 12-16 microseconds per function; outputs agree with the original (S5) |
| S5 | DIFF harness: source vs rewritten, many inputs | G2 | TESTED: slice/run_diff.js runs the ORIGINAL TypeScript in node against the printed C, Python and JS on 366,027 inputs (special values, big, tiny, NaN, infinity, -0, the function's own constants and every combination of them): 0 mismatches. The test can see mistakes: slice/mutate.js breaks the objects one small way, 494 of 495 breaks caught, the 1 left gives the same answers (checked by hand) |
| S6 | SPEED of the slice, with baseline table | G1 | TESTED, with the honest result: see log 2026-11-22 REAL CODE. Translation stage alone (lift + print, parse not counted) ~44 microseconds per function: 1,200 to 12,400 times faster than an LLM writing the same C at 300 / 100 / 30 tokens/s. Whole slice including TypeScript parse of the 179 files: 24 to 280 times (parse dominates because the functions are tiny inside big files) |
| S7 | MUTANT test of the kernel | G2 | TESTED on Arith (5000 mutants) AND on the generic stack for numbers and lists (Bench6: honest rewrites, right certificate with wrong claimed result, hostile): 0 wrong accepted |

### Phase 2: the claims that make it an architecture
| id | claim | goal | status |
|----|-------|------|--------|
| A1 | One object type holds intent, plan, code; every reachable object is valid; moves keep it valid | G3 | PROVEN, generic over ANY language (Obj3.lean: reach_valid, move_valid; World3.lean has no numbers in it). Object = wish + program; zoom levels are A2 |
| A2 | Zoom-out/zoom-in are consistent; a coarse edit is re-checked only where it touches | G3 G1 | PROVEN, and the checks RUN INSIDE as yes/no code (Plan3.lean: fillAt_ok = an edit at one place needs only that place's own check, the same wish and no extra cells; DPlan3.lean: okD_sound, zoomInD_sound, zoomOutD_sound, refineD_sound, OkPlan chain keeps the wish; 29 axiom prints standard; 11+8 must-fail controls fail; both parts of the split check shown NECESSARY by weakened copies that accept a false parent). Speed: bench5_run1.txt |
| A3 | Undo/redo: exact earlier valid object returns | G9 | PROVEN (Obj.lean: undo_step, redo_undo_step, step_valid, undo_valid, redo_valid) |
| A4 | Completeness: every solvable wish is reachable by legal moves (unified object) | G2 | PROVEN for the built-by-splits object (Loose3: completeL, builtL_iff, Outside3: completeS, builtS_iff, Slots3). Reaching it with a kernel derivation is the proposer's job (BY-NATURE BN3) |
| A5 | Fuel and "can't": Built only if valid; out-of-fuel is never called impossible | G8 | PROVEN (Obj.lean: search_built_valid for ANY proposer, no_built_when_impossible; verdicts are built / noProposal / outOfFuel, so out-of-fuel is never called impossible) |
| A6 | Adding a construct leaves the kernel theorem unchanged (demonstrated by adding 2 constructs) | G10 | PROVEN by construction + test: the base (Kernel, World3, Loose3, Outside3, Bridge3, Obj3) was built ONCE; two different languages (numbers: Inst8.lean; lists, loops as folds, closures, indexed read/write: InstL.lean) run through it with NO change to it. Kernel sha256 a109d069... unchanged |
| A7 | Parallel beyond "separate data": order-insensitive updates and ownership transfer, proven + measured gain | G3 G1 | PROVEN for reductions: two halves at once into own cells equal one-by-one for the same exact wish (InstPar.lean, one kernel step: associativity), a shared total or halves reading each other are refused for ANY certificate (race guard). Gain from real cores: Q1 TESTED (2 cores). Ownership hand-over = seq order, covered by the same split check |
| A8 | Outside world + loose wishes + slots inside the ONE object | G7 | PROVEN: moves keep a session with an outside world valid (Obj3.session_move), loose wishes are the generic wish (Loose3), slot drafts are generic (Slots3). All re-proven on the generic base; examples and 29 must-fail controls re-run |
| A9 | Determinism of the result: any accepted object, any interleaving, any proposer order: same behavior | G6 | PROVEN for exact wishes (Obj.lean: same_behavior, every_run_same). A loose wish allows several behaviors on purpose |
| A10 | Security and cost as wishes: forbidden flow, resource bound, checked by the same kernel | G5 | PROVEN: (a) a secret cannot leak into an output, including leaks through choices made on the secret: if the check says yes, any two starting stores that differ only in the secret give the same output in EVERY run in EVERY order (Sec3.lean); a rewrite certificate can remove a fake dependence (x*0); the refused programs really leak (explicit counterexamples). (b) cost: every run of every program has at most mu(c) steps, whatever the schedule; budget check is yes/no (Cost3.lean). Not claimed: wall-clock time on many cores (needs a scheduler model) |
| A11 | Construct ladder: add constructs in the order the data says (loops, arrays, records, strings, closures...) each as a NEW file; the kernel file is byte-identical; each rung differential-tested against real node; cost per rung measured | G10 | TESTED: 3 rungs added as NEW files with the kernel byte-identical (Arith, M8, Lst); cost of a rung measured (Lst: 420 lines of proofs + 90 of examples, compiles in 2.7 s). Order of the next rungs from the data (slice/ladder.js): 14 constructs reach only 21% of real functions, so a repo-scale rewrite needs a long ladder; each rung is work, not research. Each rung's meaning table is differential-tested (BN2): done for the number slice, NOT yet for Lst |
| A12 | Lemma library: a new proven rule is added with its proof (checked once by Lean), and every later USE is a cheap compiled check; use cost measured | G1 G10 | TESTED: adding a proven rule: write it with its proof, Lean checks (0.7 s for Arith, 2.7 s for Lst), native build 1.8 s total, kernel file byte-identical; a false rule is refused by Lean (ArithXBad.lean). Use afterwards is the compiled check (~900,000 steps/s). Design consequence: proofs are erased at run time, so a NEW rule is admitted in a separate build step, never inside the running AI |

### Phase 3: speed and quality at scale
| id | claim | goal | status |
|----|-------|------|--------|
| Q1 | Kernel throughput scales with cores (independent parts checked in parallel) | G1 | TESTED, 2 cores only: processes 2.0x, in-process Lean tasks 1.3x |
| Q2 | Trusted base size (lines) measured and small | G4 | TESTED: running kernel code 79 lines (+119 proof lines that do not run) |
| Q3 | DIFF on real repo functions: 0 mismatches over the supported subset | G2 | TESTED: 180 real functions (date-fns, zod, trpc, ky), 366,027 inputs, 3 targets: 0 mismatches. Supported subset only (S3) |
| Q4 | COVERAGE on real repos: supported share, and every other function reports "can't" | G2 G8 | TESTED: all 8,435 real functions accounted for: 180 lifted, 8,255 refused, each with its reason, 0 without (slice/coverage_all.js). 2.13% supported |
| Q5 | ADVERSARY proposers: 0 wrong accepted | G2 | TESTED on Arith (200000), AND on the generic stack (Bench6): numbers 35,100 tries (10,115 honest, 4,985 right certificate with a wrong claimed result, 20,000 hostile), lists 200,000 tries (100,000 honest, 100,000 hostile): 0 accepted-but-different. Honest ones are accepted (10,115 of 10,115; 85,895 of 100,000 lists, the rest fail their running checks, as they should) |
| Q6 | End-to-end speed ratio vs LLM baseline on the benchmark repo | G1 | TESTED (see S6). The 10,000x goal is reached for the translation stage when the proposer is a lifter. End to end on THIS slice it is NOT reached (24x to 280x): the functions are tiny and parsing whole files dominates. Projection for a whole repo, if every construct were liftable at the measured ~44 us per function plus parse (0.3 to 1.1 s for all 1,992 files): 9,600x to 21,600x against an LLM at 100 tokens/s; 3,000x to 7,000x at 300 tokens/s. A projection, not a measurement |
| Q7 | Proposer interface: what a learned proposer must achieve (budget) to keep 10000x for NEW code | G1 | BY-NATURE (BN3) with numbers: a real function costs an LLM about 171 tokens = 0.6 / 1.7 / 5.7 s at 300 / 100 / 30 tokens/s. To keep 10,000x a proposer + checker + printer may spend about 57 / 170 / 570 microseconds PER FUNCTION (about 23 lines each). Measured: lift + print 44 us for a 3-node function, plus parse 35-130 us per function amortized. So translation is at the border (fits at 100 tokens/s, misses at 300 by 1.5-3x). A learned proposer at 1 ms per move (23 ms per function) gives about 70x at 100 tokens/s, NOT 10,000x. Writing NEW code from words needs a proposer of about 7 microseconds per move to reach 10,000x: not claimed |
| M1 | First LEARNED proposer: source text in, moves out, on the numbers slice (model/) | G1 | MEASURED, not proven (BN3). CORRECTION (same day): my scorer read decimal numbers from a rounded (32-bit) copy, so every function with a number like 87.7 was scored wrong. Corrected scores for this same model: held-out same kind 93.3% same object / 95.3% same behaviour (was 77.5 / 86.0); bigger 12.3% of those that fit, 8.0% of all 3,000 (was 9.6 / 6.3); real 180 unchanged 98.9%. The 'main mistake is the wrong number' diagnosis below was WRONG (9 of 4,101 after the fix); the real mistakes are wrong operators spread over deep nonsense expressions. Old text follows: 1.4 M numbers, JAX, 1 hour of training on 2 CPU cores (4,798 steps), 200,000 synthetic functions answered by the real lifter (it agrees with the generator on 9,000 of 9,000). Output = moves, never text; the model can only pick moves the hole allows (mask); every output is replayed through the trusted legality machine. Results (greedy, one try): REAL 180 functions: 178 right (98.9%); the 89 not seen in training: 87 right (97.8%); the 2 wrong ones are legal but behave differently (node DIFF, 366,027 cases: 616 mismatches in exactly those 2 functions, 0 in the other 178). HELD-OUT same kind (4,110, none seen in training): 77.5% same object, 86.0% same behaviour on 60 random inputs (weaker test). HELD-OUT bigger (depth 5-6): 9.6% of those that fit (6.3% counting all 3,000). By size: 86% at <=8 moves, 81% at 9-16, 56% at 17-32, 8% above 32. Main mistake: picking the wrong number from the source (17% of held-out), then wrong operator (5%). Legal: 100% of held-out-same-kind; 98.2% of bigger (the rest ran out of the 96-move limit with holes still open). A first version let a move through for a parameter that did not exist (5 of 4,110): the trusted machine refused them, mask fixed (padding marked as 'no such parameter'). SPEED: 974 microseconds per move, 3.46 ms per function at batch of 1 (639 moves in 180 functions); batching made it worse (1.3 ms per move) because the cache is copied every step: not optimised. Trusted legality machine in Python: 1.6 microseconds per move (NOT the Lean kernel). Budget from Q7 is 7 microseconds per move: about 140x too slow. Versus an assumed LLM (30/100/300 tokens/s writing the same 8.9 tokens): 86x / 26x / 9x on these tiny functions. NOT 10,000x. NOT shown: anything beyond numbers and true/false; semantic correctness is only caught by tests (DIFF), not by the kernel |
| M2 | Model 2 (0.2 M numbers, 20 min) + C runtime + propose-check-retry (model/, c/) | G1 | MEASURED. CORRECTION (later same day): the checker fed NUMBERS to true/false parameters and could not read a function that starts with a comment line before 'export', so some right answers were rejected (the 'can't' and 'accepted' percentages below are off; see M3 for the fixed checker). Model 2 (8x smaller, number ordinals, de-duplicated data + 39,000 big functions): held-out same kind 87.8% same object / 91.9% same behaviour, bigger 12.6% (8.2% of all 3,000), real 178 of 180 (node DIFF 366,027 cases: 1 function differs, the other of the two is the same behaviour). In 20 minutes instead of 60 (about 3x faster learning), a little less accurate than model 1 (93.3%). Learning speed: 4.2 steps/s on 2 cores; 200x is NOT possible on this machine (no GPU). C RUNTIME (c/dec_fast.c, AVX-512, no framework): identical move sequences to the Python model on 780 of 780 functions; real functions 101 microseconds per function (encoder 73, decoder 29), decoder 8.1 microseconds per move, 28 microseconds per move all-in; JAX batch-of-1 was 3,460 microseconds per function: 34x faster. Budget (Q7) 7 microseconds per move: decoder alone about there, all-in still 4x over (the encoder is most of it; int8 / smaller encoder untested). PROPOSE-CHECK-RETRY (8 candidates, every candidate replayed in the trusted legality machine and run against the ORIGINAL code in node on 5,000 inputs + every pair of parameters at boundary values; accepted ones re-checked on 100,000 inputs with another seed): real 180: 98.9% accepted same object, 0.6% accepted different object same behaviour, 0.6% can't, 0 wrong. Held-out 1,000: 85.0% same object, 6.2% different object same behaviour, 8.8% can't, 0 wrong accepted. Big 400: 12.2% same object, 25.0% different but same behaviour, 62.5% can't, 1 wrong accepted (0.2%). With a weaker check (300 inputs) 5 of 1,000 and 9 of 400 wrong were accepted: the strength of the check decides this. NOT PERFECT: a test cannot prove two programs equal; the accepted-wrong rate is measured (0 of 1,180 held-out, 1 of 400 big), not zero by proof. Proof-grade needs the language meaning inside the kernel (true for the Lean languages, not for real TypeScript doubles, BN2) |
| M3 | Model 2 trained 60 min in total (0.22 M numbers), fixed checker, clean speed (model/, c/) | G1 | MEASURED. ACCURACY (greedy, one try): real 179 of 180 (99.4%; node DIFF 366,027 cases: only validateTime differs, 307 mismatches); held-out same kind 96.5% same object / 98.0% same behaviour (4,101 functions never seen); bigger (depth 5-6) 41.1% / 63.0% of those that fit, 26.8% of all 3,000. This 0.22 M model beats model 1 (1.4 M, 93.3%). PROPOSE-CHECK-RETRY with the fixed checker (8 candidates, 5,000 inputs + every pair of parameters at boundary values, accepted ones re-checked on 100,000 inputs): real 180: 99.4% accepted same object, 0.6% can't, 0 wrong. Held-out 1,000: 96.3% same object + 2.3% different object same behaviour = 98.6% accepted right, 1.4% can't, 0 wrong accepted. Big 400: 43.5% + 24.5% = 68.0% accepted right, 31.8% can't, 1 wrong accepted (0.2%). Average candidates checked: 1.02 (held-out), 1.37 (big). SPEED (machine idle, one core): plain C 329 microseconds per real function; fast C (AVX-512, 4 tokens at a time, transposed attention keys) 66 microseconds per real function (encoder 36, decoder 31), decoder 8.6 microseconds per move, 18.6 all-in per move; 207 microseconds per held-out function. Identical move sequences to the Python model on 780 of 780. JAX batch of 1 was 3,460: C is 52x faster per real function. Budget Q7 (7 microseconds per move): decoder 1.2x over, all-in 2.7x over. Checking by tests costs about 3 milliseconds per function with 5,000 inputs (node), about 45x MORE than proposing: with test-based checking the end-to-end speed is limited by the checker, not the model. Kernel checking (Lean languages) is about 1 microsecond per step. NOT shown: perfect (accepted-wrong 1 of 400 big, 0 of 1,180 others); anything beyond numbers and true/false |
| M4 | Batched C runtime: many functions in lock step (model/c/dec_batch.c) | G1 | MEASURED (one core, training running at low priority in the background, so numbers are a little pessimistic). Same move sequences bit for bit as the one-at-a-time C runtime (180 real and 600 held-out functions). WHY: one move of the one-at-a-time decoder reads about 0.4 MB of weights from the second-level cache (profile: 21,900 cycles per move, matrix work runs at 3 multiply-adds per cycle, memory bound); batching reads each weight matrix once for all functions in the batch. RESULT, batch of 8: real functions 46 microseconds per function, 13.0 per move all-in; held-out 150 per function, 13.9 per move. Decoder alone 4.1 (real) / 5.7 (held-out) microseconds per move: BELOW the 7 microsecond budget (Q7). The encoder is now the largest part: 33.6 microseconds per real function, about 2.6-3.2 per source token, at about half of the vector units' peak; making it faster needs fewer multiplications (smaller or shared encoder, retrain) or 8-bit / matrix-tile instructions (untested). For a 23-line function (about 170 source tokens, 23 moves): about 0.6 ms for the proposer alone, i.e. about 940x / 2,800x / 9,500x faster than an assumed LLM at 300 / 100 / 30 tokens per second, BEFORE checking. Estimate, not measured on such functions. Checking by tests (3.5 ms of TypeScript compile per function plus about 0.1-1 microseconds per input) costs more than the proposer |
| M5 | Model 2c: 120 minutes of training in total (0.22 M numbers), 235,000 functions, 46% big (model/) | G1 | MEASURED. Greedy, one try: real 179 of 180 (99.4%; node DIFF 366,027 cases, only validateTime differs); held-out same kind 97.9% same object / 99.0% same behaviour (4,101 never seen); bigger (depth 5-6) 66.0% same object / 80.5% same behaviour of those that fit, 43.1% of all 3,000 (was 26.8% after 60 minutes); real-style changed copies of the real functions (343 never seen) 94.5% / 95.6%; range-check chains (1,500, not in this model's training) 21.6% same object but 79.7% same behaviour (a different grouping of a && b && c is the same behaviour: the object test is stricter than needed). PROPOSE-CHECK-RETRY (8 candidates, fixed checker): real 99.4% accepted right, 0.6% can't, 0 wrong; held-out 1,000: 99.5% accepted right (97.9% same object + 1.6% different object same behaviour), 0.5% can't, 0 wrong; big 400: 86.8% accepted right (70.0 + 16.8), 13.0% can't, 1 wrong accepted (0.2%). Candidates checked on average: 1.02 held-out, 1.18 big. The one real function it cannot do is a 6-part && chain (validateTime); the checker catches it (it would say can't). Learning: 14,487 steps in the last hour; 120 minutes in total on 2 cores. NOT shown: perfection (1 wrong accepted of 400 big); anything beyond numbers and true/false |
| R1 | Learned proposer proposes in PARTS (zoom) instead of the whole object | G1 | TO DO (evidence only). Measured accuracy by size of the right answer (model 2c, 5,060 held-out functions): 1-8 moves 99.8%, 9-16 99.3%, 17-32 93.5%, 33-48 79.7%, 49-64 67.2%, 65-96 37.4% (same object). One-piece answers lose about 1% per move. Parts of at most 16 moves are about 99.5% right and can be checked and retried one by one (Plan3: zoom_in_ok, fillAt_ok are proven). Test: split by the source's own parts, propose each part, check each part, put together; compare with whole-function proposals at equal compute |
| R2 | Learn from the CHECKER, not from a hand-written lifter | G1 | TO DO (experiment). Today the model copies a hand-written lifter (the teacher). On this slice the lifter is 28 microseconds and always right, so the model only pays off where no lifter exists, and writing a lifter per construct is the per-part rule writing we want to avoid. Idea: the real language runtime judges; answers that pass become training data (propose, check, keep the passing ones, train). Test: start from 5,000 lifter-labelled functions, then improve only from checked answers on functions with NO labels; compare with training on all labels at equal compute |
| R3 | Proof-grade checking only where the language meaning is in the kernel | G2 | TO DO (decision). For real number code (IEEE doubles) the check is tests (measured: 1 wrong accepted of 400 big, 0 of 1,580 others) and costs more than the model (about 3.5 ms of TypeScript compile per function plus the inputs). Perfect is possible only for languages whose meaning Lean defines (integers, lists, loops: Arith, M8, Lst). Decide the benchmark language pair accordingly |
| R4 | Words to meaning (BN1) is NOT tested by the model step | G1 | TO DO. The model step reads source code, not human words. The 'text in' part of the design has no measurement yet |
| Z1 | SCALE: compact indexed object store + kernel, flat time per move from 10^3 to 10^7 parts | G1 | PARTLY DONE, MEASURED (bench7_run1, bench8_run1, bench8_run2 .txt). (a) A LOCAL change (zoom-in / zoom-out) is flat: 0.3-0.9 microseconds from 16 to 262,144 parts (100,000 repeats each). (b) The FULL check was quadratic (5.2 s at 8,192 parts); now indexed tables per node (DPlanIdx.lean, DPlanFast.lean) give n log n: 4.5 ms at 1,024, 107 ms at 16,384, 0.53 s at 65,536, 2.6 s at 262,144 parts, and the answer is PROVEN equal to the old check for every plan (okFastD_eq; audit 24 PASS, 0 FAIL, standard axioms only). (c) Memory is about 1.3 KB per part (352 MB at 262,144), so about 10^6 parts fit in 7 GB, NOT 10^7. (d) A one-time cost at the first zoom-out grows with size (about 0.65 microseconds per part; cause not yet found). (e) Parent wishes are still stored in full (n log n memory). STILL TO DO: compact node layout (memory per part 10x smaller), parent wishes derived instead of stored, certificate lookup (certFor scans a list), cause of (d), test at 10^6 parts |
| Z2 | LOCAL VIEW: the model sees only the open part and its frame | G1 | TO DO. Test on the number slice: same accuracy as the whole view. Then cost per move does not depend on project size |
| Z3 | PROJECT OBJECT: a real small repo as one object (modules, names, types, calls, shared pieces) | G1 | TO DO. Never built; only single functions so far |
| Z4 | GENERAL CORE LANGUAGE with learned front ends (coverage without a hand-written rule per construct) | G1 | TO DO, biggest open question. Today 2.13% of real functions; 21% after 14 hand-built rungs |
| Z5 | PLANNER: words/vague to plan with holes, parallel fill, per-part check, interface agreement; first use case of about 10 functions | G1 | TO DO. Depends on R1, R4, Z2 |
| Z6 | TWO TIERS: small fast model for routine moves, big model for planning and rejected parts | G1 | TO DO. Evidence so far: 1.02 tries per held-out function with the small model |
| Z7 | TRAINING AT SCALE (GPUs, propose-check-keep loop) | G1 | TO DO, needs outside compute |
| Z8 | REAL TASKS: migrations, feature implementations and bug fixes taken from the history of real open-source repos, each with its tests; accuracy must stay FLAT from 8 to 10,000 moves | G1 | FIRST MEASUREMENT DONE (commit_scan.js, z8_scan1.json): 2,792 real commits from 5 repos (ky, swr, zod, trpc, date-fns; last ~600 each). 1,109 change function code (7,903 changed functions). The number slice can express 8 of those functions (0.1%), in 3 commits; 0 commits are fully inside the slice. Biggest blockers by count: string parameters (639), generic/date/union parameter types (620+136+129), optional/undefined parameters (521+252), destructured parameters (503), object literals (481), calls to other functions (281). So the slice is FAR from real tasks; the next kinds to add, in this order, are strings, objects/records, calls, optional/destructured parameters, generics. Still TO DO: tests per commit, flat-accuracy test |
| Z9 | HYBRID MODEL: reader (big pretrained text model) + mover (trained, proposes moves on the core object, rough view + zoom) + judges + printers | G1 | PROPOSAL (BIG_MODEL_PLAN.md). Not tested. Which open model and licence not decided |
| Z10 | CORE-FIRST LEARNING: many languages to one core, syntax last | G1 | PROPOSAL. Test (step 2b): language 2 needs a third of the data after language 1 |
| Z11 | SEALED BOXES: what the core cannot say stays as text with a declared read/write label; the real runtime checks the whole | G1 | PROPOSAL. Test (step 2c): box byte-identical, tests pass |
| Z12 | KNOWLEDGE AND QUALITY: engineering knowledge from text and change history; quality as measurable wishes judged by real tools | G1 | PROPOSAL. World knowledge cannot be proven; only the checks make it safe |
| Z13 | SCALING LADDER: 0.2M (done) to 5/20/50M on one GPU to about 1B on a few GPUs; pass lines written before each run | G1 | PROPOSAL. Step 2 pass: per-move error halves per 4x size and is the same at 8 and 96 moves |
| Z14 | KNOWLEDGE STORE (not text): code as object, history as moves, world as contracts, rough vectors per zoom level; skills in the weights, facts in the store | G1 | PROPOSAL (BIG_MODEL_PLAN.md). Test (step 2d): same tasks with and without the store |
| Z15 | RESEARCH PASS: does a vector-knowledge, moves-only model exist? (RESEARCH_NOTE.md, 12 searches, not a full survey) | G1 | DONE as first pass: the pieces exist (LCM, xRAG, Coconut, JEPA, RAPTOR, Memory Layers, IRCoder, tree diffusion, type-constrained decoding, AlphaEvolve); the combination with a kernel-checked object was not found. Experiments E1-E6 defined. Needs a proper survey before any novelty claim |

### Phase 4: close-out
| id | claim | status |
|----|-------|--------|
| C1 | Every row above is PROVEN, TESTED, BY-NATURE (contained) or DEAD. No OPEN, no hypothesis | DONE: no row is OPEN. Rebuilt and re-checked in one command (audit.py, audit_run1.txt: 23 PASS, 0 FAIL). Limits that remain are listed in ARCHITECTURE.md section 6, each as BY-NATURE or a stated scope |
| C2 | Architecture document with the final shape, every claim linked to its evidence file | DONE: ARCHITECTURE.md |

## 6. Gates

- Gate 1: slice runs end to end (S1-S7). If the kernel cannot be COMPUTED and proven, or speed is far off, stop and redesign before Phase 2.
- Gate 2: Phase 2 rows closed.
- Gate 3: Phase 3 numbers in.
- Gate 4: C1 true.

## 7. Log (append only)

- 2026-11-22 charter written. Existing proven pieces: WorldModel2 (parallel, no races), Loose, Outside, Intent2, Slots.
  Known gaps entering: no loops, no arrays, kernel checks are proofs not running code, no real-code front end, no speed number.
- 2026-11-22 P0 done. Lean 4.36.0 toolchain installed in cloud at /opt/lean/lean-4.36.0-linux. Work dir /home/claude/work. All 8 old files rebuild (exit 0, under 1.2 s each). Lean -> C -> native works.
- 2026-11-22 S0 COVERAGE (tools/coverage.js, coverage_report.js; data tsmeasure/cov_*.json, cov_report.txt):
  8435 functions in 5 real TS repos (date-fns, ky, swr, trpc, zod), 119365 lines, about 960k tokens.
  Only 243 functions (2.9%) use none of the features: objects, strings, closures, calls, arrays, loops...
  Share using: objects 75.7%, strings 55.7%, function values 67.8%, calls to outer functions 40.6%, arrays 24.5%,
  closures 19.0%, loops 7.4%, Math 4.7%. Pure numbers + if + loops covers only about 3 to 8 percent.
  Greedy ladder: 13 features reach 50%, 28 features reach 90%.
  CONSEQUENCE 1: a toy core cannot carry the benchmark. The core must be a real language core (objects, strings,
  closures, arrays, exceptions, async) and it must GROW. So G10 (add a construct without touching the kernel) is the
  central claim, not a side claim. New rows A11, A12 added.
  CONSEQUENCE 2: 'dynamic' (any-typed) shows 52% because imports of outside libraries are not resolved in this scan.
  It is an upper bound; the true value needs the libraries installed. Logged as a limit of S0.
- 2026-11-22 S6 INPUT (tools/parse_speed.js, tsmeasure/parse_speed.txt): parsing the whole 5-repo corpus (1992 files, 193k lines, 5.8 MB)
  takes 0.31 s (tsc, parse only), 0.29 s (oxc), 0.65 s (swc), on one core. LLM baseline for writing the same ~1.45M tokens:
  4.0 h at 100 tok/s (13.4 h at 30, 1.3 h at 300). Ratio parse-only: 15000x to 168000x. Lift + check + print will cost more than parse;
  the real ratio is measured in Q6. DESIGN REQUIREMENT R1: the hot path must NOT use tsc's type checker (the scan with it took
  4 to 8 s per repo, about 700x); typing must be a purpose-built fast pass.
- 2026-11-22 S2 KERNEL v1 (work/Kernel.lean, 255 lines): generic over a language definition (values, operators, meaning, sound rules).
  Terms, substitution, hand-written equality, place-in-term replace, step replay, trace replay, `checkEq`.
  PROVEN: eval_subst, beq_eq, replaceAt_eval, checkStep_sound, checkTrace_sound, checkEq_sound. Exit 0, no warnings, axioms:
  propext, Classical.choice, Quot.sound only. Rules carry their own soundness proof and a running side check (chk) with proof (chk_ok).
  Design: the kernel does NOT search. It replays a derivation proposed by an untrusted proposer. Rule lookup is by Array index.
- 2026-11-22 KERNEL RESULTS (work/bench.txt files bench_20k.txt, build_bench.sh; Kernel.lean sha256 a109d069...):
  20000 claims, 1,199,665 steps, average final term size 104. One thread: 720,988 steps/s (1387 ns/step), 12,020 claims/s.
  Two threads in one process: 1.29x. Two separate processes at once: each 0.70 s vs 0.72 s alone = 2.0x. So the limit is the
  Lean runtime's shared-object counting, not the hardware. DESIGN REQUIREMENT R2: parallel checking uses worker processes or
  per-thread data, not shared objects.
  Mutants (5000 broken variants of valid derivations: wrong rule, flipped direction, changed substitution, longer path, deleted step,
  changed end term, changed start term): 4990 refused, 10 still valid and checked equal on random inputs, 0 wrong accepted.
  Hostile random proposals: 200000, 0 accepted.
  GUARD NECESSITY (CheckK.lean): kernels without the match check, without the rule's running check, replacing at the wrong place,
  or without the final comparison each PROVEN unsound by a concrete counterexample. A wrong rule (x+0 = x+1) cannot be built.
  TRUST BOUNDARY, stated plainly: at run time proofs are erased. The running kernel trusts (a) that every rule in the library was
  admitted only with a Lean-checked proof (no unfinished proofs, standard axioms), (b) Lean's compiler, (c) Lean's own kernel.
  Test of (b): the compiled kernel and Lean's own evaluator agree on the concrete derivations in CheckK.lean. (a) needs an admission
  pipeline: ledger row A12.
- 2026-11-22 DESIGN DECISION D1 (honest scope of what the kernel guards): for pure TRANSLATION (lift source -> object -> print target)
  the kernel is not on the path. Correctness there rests on the meaning tables of the two languages, which can only be TESTED against
  the real language (BN2). The kernel guards every CHANGE made inside the object: rewrites, refactors, optimizations, building from a
  wish. Both speed claims therefore split: translation speed is bounded by reading and writing code (parse reference above);
  change speed is bounded by kernel steps per line (measured 0.72M steps/s/core; steps per line unknown until real derivations exist,
  tracked in Q7).
- 2026-11-22 NOTE on numbers: real TS numbers are IEEE doubles. Lean cannot reason about doubles in a useful way. Rules for
  double arithmetic must be limited to exact laws (commutativity, x*1, ...), not associativity or distribution. Fidelity of the double
  model is BY-NATURE (tested against node), not proven.
- 2026-11-22 SECOND LANGUAGE + COMMANDS + MOVES (files M8.lean, Bridge.lean, CheckB.lean, Bench2.lean, Obj.lean, CheckObj.lean, CtlObj.lean,
  Bench3.lean; builds build_bench2.sh, build_bench3.sh; outputs bench2_run1.txt, bench3_run1.txt). Kernel.lean is byte-identical (sha256 a109d069...).
  M8: a mod-256 theory with 20 proven rules (some conditional, with a running check). Bridge: the kernel is connected to the real command
  language (assign / seq / par / ite); move_soundness PROVEN: a move accepted by the running check keeps BuiltL for any wish.
  FINDING 1: checking a whole program symbolically blows up on dependent chains (4 assignments 0.45 ms, 8: 781 ms). FIX: part-by-part
  check (moveRec) for same-shape moves: 8 assignments 0.012 ms, linear. PROVEN (moveRec_sound).
  FINDING 2: World2's den, run compiled, is exponential on dependent chains, so a test oracle must be a separate fast interpreter (runA,
  checked equal to den on 200 of 200 programs).
  BENCH2 (2000 moves, 60,000 assignments, 1,001,436 derivation steps): move checker 930,820 steps/s on one core, 1858 whole-program
  moves/s. Mutants: 2000 tested, 1817 refused, 183 still accepted, 0 of those change behavior. Hostile (genuine derivations attached to a
  different program): 100,000, 0 accepted.
  OBJ (one object): Object = wish + program. Moves: moveOKS = race guard + replay of only the parts that changed. PROVEN: moveRecS_sound,
  moveS_sound, move_valid, reach_valid (everything reachable is valid), locality (unchanged parts need no certificate), undo/redo exact,
  search with fuel valid for ANY proposer, a move inside a session with an outside world keeps the session valid (session_move),
  determinism for exact wishes. A wish of the form "cell k ends as this term, nothing else changes" is DECIDED inside (validD_sound).
  CheckObj.lean: 22 axiom prints (only propext / Classical.choice / Quot.sound, no sorryAx), decide-accepted moves, refused moves.
  Invalid move refused for EVERY certificate list (obj_invalid_refused, a proof). CtlObj.lean: 10 controls, exactly 10 Lean errors.
  BENCH3 (moves on a big program, one part changed, one core): 100 assignments 0.0044 ms; 1000: 0.031 ms; 10000: 0.34 ms; 100000: 3.1 ms
  (about 31 ns per assignment, walking only; kernel work only on the changed part). Checking every part: 18 ms at 100000.
  A full wish check inside (cell = term, nothing else changes) on a small program: 0.33 microseconds.
  STILL OPEN HERE, stated plainly: the cost of a move is linear in program size for the walk (cheap) -- path-addressed zoom moves (A2) are
  not built; loose-wish split checks are carried as proofs, not decided inside; the Cmd language has no loops, arrays, closures, strings.
- 2026-11-22 THE BASE MADE GENERIC (files World3, TmLang, Loose3, Outside3, Intent3, Slots3, Bridge3, Obj3; instances Inst8*, InstL; controls Check*3, CtlObj3, CtlLst).
  Why: before this, the program layer (commands, races, wishes, sessions, intent, slots, moves) was proven for ONE hard-wired number language,
  so every new construct would have meant re-proving about 2700 lines. Now a LANGUAGE is a small record (values, expressions, which cells an
  expression reads, which value is "false"); and a kernel term theory plus 3 facts (constants, conditional, falsy) is such a language (Bridge3.Calc).
  A program's expressions are kernel terms; a cell is a variable; so there is NO translation step between program and kernel any more.
  RESULT: World3 (races, interleavings, determinism, finishes), Loose3, Outside3, Intent3, Slots3, Bridge3, Obj3: 0 errors, 0 unfinished proofs,
  only the 3 standard axioms (CheckObj3: 28 theorems printed + 3 necessity theorems). Old examples re-proven on the number language:
  races (Inst8), loose wishes (Inst8L), ask-a-server session (Inst8O), intent + slots (Inst8I). Old must-fail controls re-run (CheckLoose3 6, CheckOutside3 5,
  CheckIntent3 6, CheckSlots3 6 blocks, CtlObj3 10 blocks): every block still makes Lean fail, and each for the intended reason (checked by reading the messages).
  NEW PROVEN NECESSITY (CheckObj3): without the race guard a kernel-approved move can break a program (noRaceGuard_unsound); without the kernel
  proof a race-free replacement can change behavior (noKernel_unsound); the x+0=x rule is false without its running check.
  SECOND LANGUAGE (Lst.lean, InstL.lean): lists, closures as data (defunctionalized: ref k / compose), sums and maps as loops over data, indexed read and
  write with a running bound check (lower bound on list length read off the term, proven sound). 18 rules, each proven; 8 must-fail controls (CtlLst).
  Through the SAME object: "two passes (map g then map f) become one (map f-after-g)" is an accepted move with ONE derivation (InstL.Q_valid, proven),
  the wrong composition order is refused, a wish "cell 3 = sum of the fused map, nothing else changes" is decided inside, independent list parts in parallel
  are legal and a clash is refused, write-then-read-back is decided.
  SPEED on the generic stack (bench4_run1.txt, one core, one part changed in a program of N statements): numbers 7 ms at N=100000 (70 ns per statement),
  lists/closures 20 ms at N=100000 (200 ns per statement). Cost = a cheap walk over the program; kernel work only on the changed part.
  The first (number-only) stack was 2x faster (3 ms); the price of generality is about 2x on the walk, accepted.
  COST OF A RUNG: Lst.lean 420 lines of proofs + InstL 90 lines; the rules and ops are NEW, the base is untouched.
- 2026-11-22 FINDING (real code): of 8435 functions in 5 real TS repos only 185 (2.2%) use just numbers and booleans, and those are tiny (mostly 1-line
  lambdas). The language of real repos is objects, strings, function values, outer variables, dynamic types. So WHICH repo/language is the benchmark
  decides the length of the construct ladder. This is a decision, not a proof problem (see report).
- 2026-11-22 ZOOM (A2) AND PARALLEL REDUCTION (A7).
  ZOOM. A plan is a tree where each node is a wish; leaves are either code or a HOLE (only the wish and the cells it may touch).
  Zoom out = replace code by a hole (always allowed, nothing re-checked). Zoom in = put code, or a whole sub-plan, in a hole.
  PROVEN (Plan3.lean): the plan stays valid if the new part (1) passes its own check, (2) has the same wish, (3) touches no more cells than the hole.
  Nothing above the place is looked at again. The cells condition and the same-wish condition are each NECESSARY (CheckPlan3: footprint_needed, same_wish_needed, proven with counterexamples); the third (the new part passes its own check) is the check itself.
  DECIDED (DPlan3.lean): the same checks as running yes/no code. A wish is a list of atoms (cell = term; nothing else changes). Two parts meet the
  parent's wish when the first part's atoms are pushed through the second part's by substitution and the KERNEL certifies the result equals the parent's term
  (cells a wish leaves open are marked and never trusted). Proven to mean what Plan3 says (okD_sound). Choice nodes (if) have their own check.
  Examples on the number language (InstPlanD): independent parts, data flowing between parts, a parent written another way (needs one certificate), a choice,
  and a chain "one hole -> refine -> two zoom-ins" that ends in a program correct for the ORIGINAL wish (chain_correct) with NO whole-plan check ever run.
  Controls: 11 must-fail blocks (CtlDPlan3) + 8 (CtlPlan3) all fail for the intended reason; two weakened copies of the split check (no "open cells" mark, no frame test)
  accept a parent wish that is false, with explicit counterexample stores (CheckDPlan3.NEC). 29 axiom prints: only the 3 standard axioms.
  SPEED (bench5_run1.txt, one core): one zoom-in at the far end of a plan of 16 / 64 / 256 / 1024 parts: 0.33 / 0.41 / 0.49 / 0.57 microseconds; zoom-out 0.18-0.32 us.
  Checking the whole 1024-part plan again: 62 ms. So an edit is ~100,000 times cheaper than re-checking, and does not grow with plan size (only with depth).
  Building the whole 1024-part plan from ONE hole by 1023 local refinements: 26 ms total. Cost of a refinement grows with the size of the wish at that node (lists searched
  linearly): 2 us average at 16 parts, 26 us at 1024. Known engineering fix (indexed wishes), not a design change.
  PARALLEL REDUCTION (InstPar.lean). Sum of four numbers: one-by-one and two-halves-at-once meet the SAME exact wish; the second needs ONE kernel step (associativity);
  both give the same result in the result cell and leave all other cells alone (proven). The shared-total version and halves that read each other are refused for ANY certificate.
  5 must-fail controls (CtlPar) fail.
- 2026-11-22 REAL CODE (S3 S4 S5 S6 Q3 Q4 Q6 Q7) -- files in slice/.
  WHAT WAS DONE. Took the 185 real functions (of 8,435 in 5 repos) that use only numbers and true/false. Lifter (TypeScript API) -> typed object; printer -> Python, C, JS;
  DIFF: original TypeScript in node vs the three printed programs, 366,027 inputs per target, results compared bit for bit (-0, NaN, infinity included).
  RESULT. 180 lifted, 5 refused with reasons (a power operator, 3 property reads, 1 call). 0 mismatches in C, Python and JS.
  CAN THE TEST SEE MISTAKES? Broke the objects one small way (flip an operator, change a number, swap choice branches, change a parameter, drop a minus): 495 breaks, 494 caught.
  The 1 left (a 20 changed to 21 in "x < 20" after "x % 10 === 0 || (x > 10 && x < 20)") gives the same answers for every x (x = 20 is already handled by the first part): an equivalent change, not a test gap.
  A first version caught 493: two were test gaps (a condition needing hours exactly 24 AND minutes exactly 0). Fixed by also trying every combination of the function's own constants. Logged because it shows random inputs alone were not enough.
  DOUBLES. Real numbers are IEEE doubles, which Lean cannot reason about. So the lift is done in the double model (+ - * / % compare), printed so the target does the same
  operation (Python needs helper functions for division by zero and %), and the match is TESTED not proven (BY-NATURE BN2).
  SPEED. Parse of the 179 files with the TypeScript parser 330-400 ms (cold), lift 5 ms for 180 functions (28 us each), print 2.6 ms (14 us each).
  LLM baseline (same assumption table as before, NOT measured here): the 180 functions as C are about 2,950 tokens: 9.8 / 29.5 / 98 s at 300 / 100 / 30 tokens/s.
  Ratio, translation only: 1,240x / 3,730x / 12,400x. Ratio including TypeScript parse of the 179 files: 24x / 72x / 280x.
  COVERAGE (Q4). 8,435 functions: 180 lifted (2.13%), 8,255 refused with a reason, 0 without. First reasons: parameter is an object (2,190), dynamic type (1,653), string (982), mixed (553), returns nothing/null (533).
  LADDER (A11 data). Greedy order of the next constructs, by newly covered functions: return-nullish, dynamic returns, generics, outer variables, dynamic, property reads, method calls, objects,
  strings, object types, function values, calls to outer functions. After 14 additions: 21% of real functions. Real repos need a LONG ladder; this is the benchmark's real cost.
- 2026-11-22 SECURITY, COST, TERMINATION, ADMISSION (A10, A12, S1) and FULL AUDIT.
  Sec3/Cost3/InstSec: see rows A10, S1. 16 axiom prints standard; 8 must-fail controls fail.
  Admission test (ArithX): a new proven rule goes in and works; a false rule is refused by Lean; kernel unchanged.
  Hostile-proposer test on machine code (Bench6, 172 s): 0 wrong accepted (rows Q5, S7).
  FULL AUDIT (audit.py, audit_run1.txt): rebuilds 34 files from scratch (28 s), 222 axiom prints all standard, 95 must-fail control blocks all fail, 0 errors outside control blocks,
  kernel sha256 unchanged, real-code DIFF rerun 0 mismatches. 23 items PASS, 0 FAIL. The audit itself was tested: it flags a control that passes, a sorry, and a non-standard axiom.
- 2026-11-22 FIRST LEARNED PROPOSER (M1, BN3) -- files in model/.
  DONE: move list (30 moves + a pointer into the source for numbers; round trip on 180 real objects 0 failures; wrong moves refused), synthetic generator + real lifter as teacher (liftlib.js), model (model.py), training (train.py, 1 h), evaluation (final_eval.py), node DIFF of model output (diff_model.js), timing (timing.py), error analysis (errors.py).
  SELF-CHECKS: cached step-by-step decoder = training path (0 disagreements in 16); every decoded sequence replays legally in the trusted machine; found and fixed a mask hole (padding counted as number parameters) because the trusted machine refused 5 outputs.
  HONEST: held-out functions that are identical (tokens, numbers) to a training one were removed from the test sets (31% of held-out; 91 of 180 real ones are also in training, reported separately).
  NEXT (not done): better pointer into the source (the main error), longer-function training, faster decode (cache copy, smaller model), then more constructs from the ladder.
- 2026-11-22 (later) MODEL 2, C RUNTIME, VERIFY-AND-RETRY (M2).
  FOUND AND FIXED A MEASUREMENT BUG: the scorer rounded decimals (87.7 -> 87.69999..), which made model 1 look 15 points worse and sent me after the wrong problem (number picking). Found by printing wrong examples.
  Model 2 changes: 0.2 M numbers (d=64), ordinal of each source number, canonical alignment, de-duplicated training data (31% were repeats), 39,000 big functions added, buckets weighted toward big ones.
  C runtime: exported weights, same math, identical moves (0 differences in 780); register-blocked AVX-512 matrix kernels and vector exp/gelu: 3.5x over the plain C version.
  Retry loop: greedy + 7 sampled candidates; first candidate that is legal AND passes the test is accepted; none passes = CAN'T (visible). Checker strength measured (see M2).
  Running: model 2 continued for 40 more minutes (same size) to see how far a model of this speed can go.
- 2026-11-22 (evening) MODEL 2b AND TWO CHECKER BUGS (M3).
  Continued model 2 for 40 more minutes (same size, speed unchanged): real 179/180, held-out 96.5%.
  Found two bugs in MY test harness (not in the model): (1) the checker fed numbers to true/false parameters (the type name was 'b', the code looked for 'bool'); (2) a leading comment line hid 'export', so the original function could not be run. Both made good answers look rejected. Fixed; 'lifter-equal answers rejected by the checker' went from 39 of 1,000 to 0. How found: printed the rejected answers.
  Lesson recorded: every number in this section comes from a script that can be wrong too; each time a number looked odd I looked at examples before believing it.
  Running: model continued for 60 more minutes on 235,000 functions (46% big).
- 2026-11-22 (night) MODEL 2c (M5), batched runtime (M4), real-style and chain tests.
  Added test sets: 343 real-style copies (numbers/operators changed in the 180 real functions, lifted by the real lifter, none seen in training) and 1,500 range-check chains.
  Found that the one real failure is a 6-part chain; added 40,000 chain functions to the next training run (v4 data, 275,000 functions). Running: model 2d, 45 minutes from model 2c.
- 2026-11-22 (night) ARCHITECTURE REVIEW after the model step.
  STAYS (proven, untouched by the model results): kernel (255 lines, byte-identical), legality by construction, zoom (Plan3), parallel reduction, noninterference, cost, admission.
  CHANGES SUPPORTED BY EVIDENCE: R1 (part-wise proposing; accuracy falls with size, table above). R2 and R3 and R4 are open questions, each with a test written down.
  NOT PERFECT: a learned proposer is never perfect alone; what is perfect is the pair proposer + checker WHEN the checker is proof (Lean languages). With tests as the checker the wrong-accept rate is small and measured, not zero.
- 2026-11-22 (night) ROADMAP written (ROADMAP.md): goals one by one, what is missing, order of steps with a test each; rows Z1-Z7 added.
- 2026-11-22 (evening) Z1 measured: local change flat, full check quadratic; DPlanFast.lean (fast independence test, proven same) added. Z8 added after the user asked for real-repo tasks and no accuracy loss with size.
- 2026-11-22 (evening) Z1: indexed split checks proven equal to the list version; full check 54x faster at 16,384 parts and no longer quadratic; audit 24 PASS.
- 2026-11-22 (evening) Z8 first measurement: 8 of 7,903 changed functions in 2,792 real commits are inside the number slice (0.1%).
- 2026-11-22 (evening) Finding on flat accuracy (errors4.py, v2c, large set): after the first 8 moves the chance of a first error is about 0.45-0.9% per move and roughly constant; 584 of 666 errors are a wrong operator (ADD/SUB, MUL/DIV, EQB/EQN, ITEB with TRUE/FALSE). No collapse at long range: a rate problem, not a memory problem. (An earlier run of this script wrongly counted 132 INF moves as errors; fixed.)
- 2026-11-22 (evening) BIG_MODEL_PLAN.md written; rows Z9-Z13 added (proposals, none tested).
- 2026-11-22 (evening) Z14 added after the question how knowledge is held when the model is not a text model.
- 2026-11-22 (evening) Z15: research pass written (RESEARCH_NOTE.md). RepoMod-Bench: agents 91.3% under 10K lines, 15.3% over 50K lines; RepoTransBench best 32.8%.
- 2026-11-22 (late) M6 + experiments T1/T2/T3 (all small CPU tests, model/ folder):
  M6 model 2d (45 min from 2c, 275,000 functions): chain functions 95.8% exact, big set 70.5%, real 180 of 180.
  Error study (errors4/errors5): hazard per move flat at about 0.55-0.8%; most first errors are an operator confused with another operator that IS in the source (alignment/lookup error), almost never an invented operator.
  T1 latent thoughts before moves (Coconut idea), 2,000 steps warm start, same data: big set 69.8% (no thoughts) vs 68.2% (2 thoughts); small set 98.2% vs 98.3%. NO GAIN.
  T2 one vector per part (LCM idea), parts of 4-32 moves, 3,000 steps: size 16 -> 31% exact on unseen parts, size 64 -> about 50%. Vectors are for finding, not for exact content.
  T3 source-position labels (every move knows its source token; lifter copy liftlib_a.js) as an extra loss (supervised attention): big set 61.2% vs matched control 69.3% (same v5 data, no extra loss). WORSE; switched off (AUX=0) in the package.
  v1 chain built: v1_extract.js + v1_apply.py (file in -> lift -> propose K -> check vs original -> new file in TypeScript or Python, or visible CAN'T with reason).
  v6 dataset: 693,416 train + 20,000 val functions (chain 270k, large 217k, mix 226k), fresh seeds, held-out sets blocked. Packaged in v1_package (not trained: owner decided to hold compute until the language grows).
