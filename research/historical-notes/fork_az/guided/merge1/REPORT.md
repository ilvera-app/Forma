# MERGE1: main line ("before") + fork ("arena") together (2026-12-07)
Research and design only. Nothing was run, built or changed outside this folder. Every number below is copied from a report (path in brackets). Estimates are labelled ESTIMATE. I did not re-run anything.

Short words used:
- PROVEN = a solver (z3, cvc5) shows JS and Rust give the same answer for ALL inputs.
- Recording = real calls of the original JS, saved with answers; the Rust must match all of them. Strong evidence, not proof.
- Gate = anti-cheat rules G1-G7 on the result.
- Breaker = the fork's input generator that tries hard to make two versions differ.
- Memory = the fork's store of ~2,400-3,300 real functions kept by what they DO.
- Cube = a partly filled answer table (0 / 1 / unknown) used as an intent.

## 0. Answer in 8 lines
1. The main line is the only one that makes proof-grade, real, migrated code today (67 of 181 PROVEN). It has no words input, no taste.
2. The fork is a set of exact tools and many honest NEGATIVES. It is good at: asking few questions, finding inputs that break code, saying a difference in plain words. It makes no new code beyond finding it in memory (31% of held-out functions).
3. Best merge is NOT "put the learning in". It is: use the fork's input tools to make the main line's evidence stronger and wider, and use the fork's question loop in front for "find an existing function, then port and prove it".
4. Biggest honest gain on main-line numbers: small. PROVEN +0 to +4 of 181 from any merge. More recordings that are nastier can make "exact replay" go DOWN a little (that is a good thing: it is more honest).
5. Where the fork cannot help: the typing losses (88 of the 99 are Rust-type problems), the Math.pow last bit, prover timeouts on endless strings, Lean proofs of real JS, taste beyond "shorter", learning on real code.
6. One finding to watch: 22 of the 67 PROVEN are one library (suncalc). The other 19 libraries have 45 of 153 functions = 29%. The 67 may not hold on new code. Nobody has tested fresh functions.
7. Cheapest decisive experiments: (1) mutant-kill test of recordings with breaker inputs, (2) finish and decide the proof race, (3) fresh-function test, (4) dependency inlining for the 10 outside-package losses, (5) speed axis on ported Rust.
8. Owner's goal "fast partner from intent, with taste, proof-grade": today = port + prove + explain + ask. NOT new code from words. Not in 1 month, not clearly in 3; 1 year only in the "retrieve then port" form.

## 1. Plain comparison: before vs fork (and the model before that)
Three families so far: (A) the old own-model (model/, core/, f1, gpu, t1, l3 ...), (B) main line (exact tools), (C) fork (arena/guided).

| Goal | (A) old own model | (B) main line "before" | (C) fork | Better for it |
|---|---|---|---|---|
| Port real JS to Rust, same behaviour | 0.1% of real functions fit its language (2,792 real commits, Z8); 98% -> 70% with size [HANDOVER] | 181 real functions, 20 libraries: exact 133, typed 89, gate 110, crates build, 0 test fails [e2e/SUMMARY] | No translator. Closure extractor makes a stand-alone JS file: 84.6% of 2,238 pool functions run alone and match the original [night4] | B |
| Proof, "just correct" | none (checked by running only) | 67 PROVEN, 2 real prover holes found and fixed, plants test, 0 false proofs after fix [pv4, pr4]. 51 of 57 (older count) proofs have no solver goal: they rest on the lifter + printer + models | Exact judge only in toy worlds (27,234 bool functions; 331,590 at size<=10). Real code: recorded probes (98% agree on 704 inputs) is NOT proof [g3] | B (fork judge is exact only in toys) |
| Find bugs in originals | none | 19 real bugs in originals (17 + 2 from call-sequence checker on 5,390 chains) [e2e, sq1]. 1,150 real bug pairs mined [bd3] | Breaker separates 48.1% of 1,012 real bug pairs (generic probes 26.6%) [e6]. Random mix of input kinds finds ~20% more [pi]. Edge battery splits 22.7% of "same output" pairs (control 0.8%) [pd] | C finds differences; B finds bugs with intent. Together |
| Work from intent / words | none | none ("nothing exists yet for words to code" [STATE]) | Loop with simulated human: right 97-99% even at 20% wrong answers, ~12 questions [g3]. Best-question asker: 2.6 vs 19.4 random questions [t3]. Words -> spec adds nothing over name (zero) [ph] | C (simulation only, no real person) |
| New code from intent | trained own model: loss floor 1.44 whatever the size [gpu2] | none | Build from memory: 31% of held-out (finder alone 27%, ceiling 32%); real "building" ~3% [night2/b]. Learning does not beat controls [e3, pc, pe, pa] | Nobody. Fork is the only one that tries |
| Taste | none | none | NEGATIVE: taste = "shorter" (CV +0.6 over it) [x3]; "shorter wins" picks the bug in 53% [e6]; real refactors: "after" shorter only 58% [tr/c]; context does not help [ctx1]. Exact brief language works in toy worlds [ctx1] | Nobody; owner must STATE it |
| Speed of the tool | n/a | hours per full run; prover up to 1,500 s per function. Race z3+cvc5: 22.4% faster and steadier, not installed [n9] | 13.6M evals/s, 82% duplicates dropped, but only for toy worlds [E1] | B (race decision pending) |
| Explain in plain words | no | reports only | Semantic diff in words: 40/40 true, 35/40 useful (reader = author, weak) [pl]; "differs exactly when" lists, 0 wrong of 107 laws [lean1] | C |
| Learn from data | 5+ tries, all failed on real tasks (t1, l3, gpu, tp2, sg1, ar2/3, gc4 0/16, bl1 chance); f1 no-forgetting net worked on its toy loop (164/186) | small tree-boosted policy, small effect [lp1] | learning ties random controls everywhere; only coverage of memory matters (+2.7 points per doubling) [SUMMARY] | Nobody has a learned win on real code |
| Whole repo / many files | no | per library, function by function; sequence checker for state | extractor follows same-package imports across files | B + extractor |
| Trust base | n/a | Lean kernel 255 lines + ~200 theorems; solvers; lifter/printer/models assumed (sin, cos, pow, number-to-text) | independent exact interpreter in toy worlds | B, with C as cross-check |

Things the older attempts did give us (still useful): f1's "paste random new features on old items" fix for forgetting; gc1-3 "guess then check" (c-twin 0.86-0.91 on planted bugs, but 0/16 on real bugs: gc4); jepa1 "guess top 3 then check with Lean" 0.15 -> 0.64 (no training); core/ picked an execution-guided bottom-up builder, which the fork's engine now is. None of them is a base for the merge.

Which is better for the owner's wish ("fast partner from intent, with taste, proof-grade")?
- Proof-grade: B only.
- Intent: only C has anything, and only as asking questions to pick among things the machine already knows.
- Taste: neither. Needs the owner's own words.
- Fast: B is slow (hours); C is fast but in toy worlds. Race helps B by 22%.
So today neither alone is the partner. The merge gives a PORT-AND-PROVE partner that can also ask and explain.

## 2. Combined architecture (what plugs where)
Order of a job: intent -> find/pick -> check -> port -> prove -> report.

```
OWNER words / brief
   |  (C) intent loop + cubes: 1 question at a time, 3 shown outputs, plain-words difference
   v
CANDIDATE (JS function)  <--- (C) memory of real functions + closure extractor + behaviour fingerprint
   |        (if the source is given, skip this step: migration)
   v
EXTRACT (C) closure extractor: one stand-alone file (helpers, constants, same-package files)
   v
LIFT / TYPE / PRINT (B) lw1 -> t4 typed Rust, rustfmt + clippy clean
   v
JUDGE in tiers, cheap -> costly, stop at first failure
   T0 exhaustive   (C engine)  only where the input set is truly finite and small (bool, enums, small ints)
   T1 recording    (B cp1) + breaker stream + edge battery (C)  = evidence, widened
   T2 prover       (B pv4, z3 + cvc5 RACE n9)                   = PROVEN
   T3 Lean         (B kernel)                                   = only the generic parts; real JS meaning in Lean is not built
   v
GATE (B G1-G7) + EFFICIENCY axis (C profiler)
   v
REPORT in plain words (C semantic diff) + SEQUENCE checker (B sq1, fed by breaker inputs)
   + QUESTIONS only for real choices (port the bug or fix it? which type?)
```
Pieces and the single job each does:
1. Intent loop + cubes = front end for "find an existing function from words". Cubes (exact spec arithmetic, 22,964 checks 0 errors [m1]) are the intent type; max-gain asker ~19 questions in the 331,590 world (limit 18.3). Where it fits: new-task input. Not needed for migration (the source IS the intent).
2. Extractor + memory = (a) supply real functions to ask about / to port; (b) a 10x bigger test set than 181 (1,893 verified units); (c) try to inline dependencies for the "outside package" losses.
3. Breaker + semantic diff = widen recordings; give each difference as one short sentence with a tiny example (median 6 characters [pl]). Also run on JS-vs-Rust, not only JS-vs-JS (sq1 already compares JS and Rust).
4. Question asker for AMBIGUOUS choices in migration. Be exact about where it applies: not Rust type choices (the source fixes the behaviour). It applies where the ORIGINAL is wrong or odd: 19 bugs found -> "port the bug (same behaviour) or fix it?" shown as one example input and two outputs. Also NaN, null vs undefined, huge index (jsonpointer 2^31).
5. Tiered judge: as in the picture. T0 only for finite domains; lean1 says: exact check 55 microseconds per law, Lean 10,000-40,000 laws/hour in batches, 0 false accepted, but only boolean toy laws.
6. Arena gate for hard-case generation: use only its "drop duplicates and trivial" part (0% trivial vs 19-22% without [e3, pb]) to thin the recordings (82% duplicates were dropped in the engine test). Gain is mostly smaller recordings, not speed (the prover is the slow part).
7. Efficiency profiler as a gate axis: report "Rust is not worse than JS in growth class, and not more than Nx slower in constant". Real finds it made on JS: quadratic regex trim (normalizeSpace), whole-string spread in capitalize [eff]. Real translation risk: JS s[i] is O(1), Rust chars().nth(i) is O(n) (my reading, not tested).
8. Proof race: install after the missing plants (see experiment 2).

What NOT to plug in (negatives say no): taste model, learned guide net, learned library, words -> spec, "fix = handles more cases", shorter-wins as a judge, spectrum codes, taste field, seeing-code-run nets on real code.

## 3. Gains per merge point (realistic, measured on main-line numbers)
Rules: ESTIMATE = my guess from the evidence named. "Where it cannot help" is part of each row.

| # | Merge point | Main-line number it could move | ESTIMATE | Evidence | Where it cannot help | Cheap experiment (pass line + control) |
|---|---|---|---|---|---|---|
| M1 | Breaker stream + edge battery added to the recordings (cp1) | recording coverage (mutants killed), exact replay count, bugs in originals/ports | recording kills more mutants; exact 133 may FALL by ~3-4 (cp1 re-judge: 10 of 371 passes were wrong, 2.7%, once probes got nastier); bugs +0 to 3 | breaker 48.1% vs generic 26.6% [e6]; edge battery 22.7% vs control 0.8% [pd]; random mix +20% [pi]; sq1 2 bugs in 55,718 steps | PROVEN count (0). Real bug-finding needs intent facts; breaker only finds differences between two things | Exp 1 below |
| M2 | Extractor on dependency source for "outside package" | typed count, PROVEN | typed +1 to 4, PROVEN +0 to 2 of the 10 outside-package losses (+ maybe some of 9 "built-in globals") | extractor 84.6% pool, 65.8% strict; but 586 sides unchecked because packages absent; closure cap 600 items | callbacks/captured args (1,060 sides failed), `this`/methods (616+783), huge libs (lodash/moment). After inlining the typing step still must type it | Exp 4 |
| M3 | Exhaustive tier T0 for finite domains | PROVEN (esp. prover timeouts) | +0 to 3, low confidence | engine 13.6M evals/s; one 32-bit argument ~5 min if node side is fast (my arithmetic, untested) | strings, floats, 2+ large arguments. Most timeouts are string functions (word-wrap, content-type, fast-diff). Bounded checking is "BOUNDED", not PROVEN, unless domain is really finite | Census first (half a day) |
| M4 | Profiler as gate axis | new column: speed class; perf bugs in originals | +2 to 6 findings of "bad input shape" kind (ESTIMATE); PROVEN 0 | 5 real finds in 40 loose twin pairs; 0 growth-class gaps in 87 clean twin pairs; constant-factor gaps 2x+ in half of named pairs [eff] | Behaviour correctness; counter blind to regex, native code (2 of 5 counter wrongs seen). All real finds needed an adversarial input shape | Exp 5 |
| M5 | Proof race z3 + cvc5 | time per library; flaky UNKNOWN | time -22.4% (1704 s -> 1322 s in 1-job run); 66 -> 67 on the plain-z3 baseline; content-type isTokenValid 257-616 s -> ~95 s | [n9] pass line 25% missed by 2.6 points; plants incomplete (sd_h1..h4, demos) | Does not add PROVEN beyond 67; does nothing for typing | Exp 2 |
| M6 | Question asker + plain-words diff for "port or fix" | none on numbers; owner can act on 19 bug decisions | report quality | pl: 40/40 true, 35/40 useful; loop 97-99% right in sim | Real human untested; reader = author | 1-day check: sentence + 1 tiny example for each of the 19 bugs |
| M7 | Intent loop + cubes front end ("find, then port") | new task type; no existing number | for text-in/text-out functions with a twin in memory: ~46% of pool functions have a strong twin; 12 questions | [g3] sim, 300 targets | New functions (31% build ceiling), non-text shapes, no real human, library must hold a twin | Later (horizon 2) |
| M8 | Arena gate on recordings | recording size | recordings smaller; speed ~0 | E1, e3 | Replay is not the bottleneck | skip |
| M9 | Law mining / Lean laws as solver helpers | PROVEN | 0 | solver goals do not repeat across libraries; Lean-proven store no better than random true rules (-1.7) [lean1] | all | none |
| M10 | Memory + twins for typing losses | typed | 0 | typing needs Rust types, memory holds JS behaviour | all 88 typed-bucket cases | none |
| M11 | Fresh-function benchmark from the extractor | honesty, not gain | numbers may DROP | bench was tuned (pr1-pr4 chased the same 181) | - | Exp 3 |

Honest total: PROVEN 67 -> maybe 67-72 from merges (M2, M3 plus main-line typing work). The typing step is where the 99 are lost: two-type values 18, type cannot be fixed 16, changes objects/arrays 11, outside package 10, built-in globals 9, callbacks 9, other JS 8, regex/string 7 [pr1, count then]. That is main-line work (pr5 was stopped), not fork work.
The bigger lever is NOT in the fork: finish the typing step (enums for two types, &mut for in-place changes). The fork can only give it better TEST data.

Where the fork cannot help (plain list):
- Typing losses (Rust type system issues), callbacks, outside packages without source.
- Math.pow last bit: node's pow differs from Rust powf in 252 of 300,625 inputs; no pure-Rust fix known [pr3]. A fast engine can only count more mismatches.
- Prover timeouts on endless strings.
- Real-JS Lean proofs (lean1: not built).
- Taste (negative 5 times), learned guides on real code, words -> spec, same-meaning by seeing code run (see1: real functions FAIL).
- Memory coverage: +2.7 points per doubling. 31% -> 50% would need about 7 doublings = ~128x memory = ~300,000 functions (my extrapolation; the curve probably bends).

## 4. Where it can go: three horizons
Hard rule: nothing here is promised. "Owner can show" = a thing he can watch.

### 1 month
Exists at the end (if experiments pass):
- Recording v2 = old recordings + breaker stream + edge battery; the count of mutants the recording misses is known.
- Proof race installed (or a clear "no").
- Two score columns: bench (181, tuned) and fresh (100 new functions, not tuned).
- Dependency inlining tried on the 10 outside-package functions.
- Speed-class column in the table.
- Plain-words "bugs in the original" sheet for 19 bugs, each with port-or-fix question.
Owner can show: `migrate` on one library he picks from the fresh set; the report says per function PROVEN / recorded only / cannot, plus the 1-line bug sentences. Expected PROVEN on bench 67-70. Fresh score unknown; my guess exact 40-65%, typed 15-35%, PROVEN 5-20% (ESTIMATE; this is exactly what the test finds out).

### 3 months
Exists:
- Typing step widened (enum for two types, &mut): main-line work, ESTIMATE +10 to 20 typed on bench; PROVEN +5 to 12 (prover then limits).
- A bigger benchmark: 500+ extracted functions, split by library family, never used for tuning.
- Sequence checker fed with breaker inputs.
- "Ask, find, port, prove" for text functions: owner types a few words, answers about 12 simple questions (pick A/B/C, or type an output), the system picks a function from memory (~46% have a twin), ports it, proves or records. Only for functions already in memory. Real person tested for the first time (replaces the simulation).
- Owner's brief (stated words, not learned) as input knobs: allowed primitives, speed class, size.
Owner can show: say "no case" + answer questions, get Rust crate with report. And a plain-words diff between two versions of a function he cares about.

### 1 year
Possible: a whole small npm library (1-3k lines, several files, state) migrated with per-function status, proofs where the typing allows, sequence-checked state, speed class, bug sheet, owner questions only for real choices. Async / IO / other source languages: not started (STATE). Natural-language NEW code: still only "retrieve" unless memory grows ~100x and the curve holds. Lean for real JS meaning: maybe a first slice (numbers/strings) if the owner wants it (big job; not shown feasible).
Owner can show: migrate a real library end to end with a trusted report, second scores (bench / fresh), and a live "describe in words, answer questions, get working checked code" for the part memory covers.
What will NOT exist unless something new is found: taste learned by the machine; new algorithms; "new feature from one sentence".

## 5. The 5 cheapest decisive merge experiments (ranked by expected gain per effort)
All: pass line and control written BEFORE numbers; stop at first clear fail; Idle priority, one process; main-line files copied, not changed.

### 1. MR-1: do breaker inputs kill mutants the recordings miss? (effort ~1.5 days)
- Plan: take the 66 functions that replay exactly but are NOT proven (recording is their only evidence). Make mutants of the JS originals with the fork's catalogue (fork_az/pi/mutate.js, x1 mutate_x1.js: guard drop, off by one, flip ...). Check each mutant against cp1 recordings. Survivors: run E6 breaker stream + edge battery (6 s, 50,000 inputs). Remove equal mutants by hand-check of a sample of 30.
- Pass line: of non-equivalent mutants that survive the recordings, the breaker kills >= 25%, AND adds >= 5 points to total kill rate. Control: same number of inputs from the old trap corpus style (random draws) must kill < half as many. Also report how many of the 133 exact functions change to NOT exact when breaker inputs replay on the real JS-vs-Rust pair (expect ~3-4).
- Shows: recording coverage (the main-line number), bugs in ports. Cannot show: PROVEN.

### 2. MR-2: finish and decide the proof race (effort ~0.5 day + owner yes)
- Run the missing plants (`bash n9/plants.sh`, stops itself under 3 GB free), then z3-sat vs cvc5-unsat unit test.
- Pass line (changed only with the owner's clear word, NOT after seeing numbers): all plants not PROVEN (or same-program), 67/67 PROVEN, 0 disagreements, time >= 20% lower. Honest note: the old line was 25%, result 22.4%. Ask the owner one question: accept 22%? Control: plain z3 one-job run already exists (1704 s).
- Shows: time per library, steadier results. Gain is certain in kind, small in size.

### 3. MR-3: fresh-function test (effort 2-3 days)
- Take 100 random units from night4's strict set (no external package, VERIFIED, informative) from libraries NOT among the 20. Run lift + replay (+ typed) only; prover later if exact >= 50%.
- Pass line (written now): exact replay >= 60% of units. Control: the same libraries' units with names shuffled prove nothing; instead use "bench exact rate 133/181 = 73%" as the reference: gap > 15 points = the bench was tuned.
- Shows: whether 67/181 means anything for new code. Honest chance it fails: high (22 of 67 PROVEN sit in one library).

### 4. MR-4: inline the dependency for the 10 outside-package losses (effort 1-2 days)
- Census: for each of the 10 (pr1 bucket), find the package source on disk; run closure extractor with the dependency treated as in-package. Count units with closure <= 600 items and no `this`.
- Pass line: >= 4 of 10 extract and VERIFY; >= 2 then type and replay in Rust. Control: the same extraction on 10 random outside-package pool functions to see baseline extraction rate (night4 says ~65.8% strict).
- Shows: whether M2 is real. Cannot show: PROVEN without a typing run.

### 5. MR-5: speed axis on ported crates (effort 1-2 days)
- Run profiler on JS (steps + wall) and time the Rust crate on the same sized inputs (n, 2n, 4n ...) including adversarial shapes (spaces inside text, repeats, whole-string spread, index in loops).
- Pass line: flags are real (hand-read) >= 4 of 6 flagged; the 29-synthetic set still >= 85% (was 28/29). Control: 8 constant dummies (0 false flags before).
- Shows: Rust slower than JS in growth class (e.g. char indexing), and perf bugs in originals.

Also cheap, not in the five: (a) the owner's 30 rulings (fork_az/guided/x3/OWNER_30.md, 10 minutes, one question at a time): the only real taste test left; if he equals "shorter" taste is closed. (b) census of finite-domain functions among the 114 unproven (half a day) before M3. (c) check that the extractor's units for the 19 bug functions give "port or fix" sentences (M6, 1 day).

## 6. Honest weak points of this report
- I read reports; I re-ran nothing. Some reports say a helper wrote them and the main session saved them; numbers from helpers are partly unchecked (STATE says so).
- The 99 / 26 / 10 split of losses is from pr1 when PROVEN was 46. Now 114 of 181 are not PROVEN; buckets were not re-counted.
- The fork's text pool tests use "a twin is in the library" (45.8% of pool). Held-out without a twin: not tested.
- The human in the loop tests is a program. No real person.
- All gain estimates are mine. They are ranges, not promises.
