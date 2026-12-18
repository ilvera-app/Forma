# VISION: the north star (read this before any design or build work)

Written 2026-11-22 from the owner's core note and his vision chat (raw copy: CHAT_VISION_2026-11.md).
Rule: if other files disagree with this, this file wins, and the drift is written down here.
Labels: [OWNER] = his words/decision. [TESTED] = toy-world script result. [PROPOSAL] = not tested. [OPEN] = unknown.

## 1. What it is [OWNER]
1. An AI MODEL, not a program, not an LLM. Text goes in (the task, in one input language). The output is never text.
2. It works on a hidden, compact, code-like OBJECT (a latent). It never writes code token by token.
   It changes the object only by moves a small trusted KERNEL checks. Only correct moves exist, so a wrong object cannot exist.
   Verification is inside, not added afterwards (a world model of code + outside world, checked exactly).
3. ZOOM: levels from a blurry whole-project view to exact details. The whole project is ALWAYS in working context, blurry;
   it zooms into the parts it needs. Big decisions (architecture) first, details last. Parts on one level are worked on at the same time.
4. DIFFUSION FOR CODE: not left to right. Start from a rough whole and sharpen everything in a few parallel rounds, coarse to fine,
   like image diffusion or diffusion language models (Mercury, LLaDA), but every round checked by the kernel. This is the speed (goal ~10,000x an LLM)
   and is how blur and zoom fit together. Cost = number of zoom levels, not number of lines.
   The owner's exact design is not fixed; it is to be defined TOGETHER (2026-11-22: "I don't know, lets together define the full architecture").
5. SYNTAX LAST: the object holds meaning, not a language. Printers write TypeScript, Python, ... at the end. Learn core ideas across languages.
6. Same functional result every time (deterministic in WHAT it does, free in HOW). Visible "can't". Settable time limit. Undo = framework, not the AI.
   Outside world (networks, hardware, cloud, bad input, failures) is part of the intent.
7. Knowledge (project, history, world, best practices) in compact non-text form, in the same blurry-to-sharp levels;
   found by vectors, checked by exact records where exactness is needed.
8. Benchmark: rewrite a whole real repo into another language with identical behaviour; real migrations, features, bug fixes.
   Accuracy must NOT fall as the task grows. Scale to billions of parameters later on rented GPUs, when the core works (owner decides when).

## 2. Property list (from the chat) [OWNER]
- Guaranteed by design (exact): no invalid syntax; nothing that fails at runtime; no endless loops; no races (parallelism never limited);
  no bugs = no move may leave a gap between INTENT and ACTUAL; no security holes; probability only picks among legal moves (affects taste, never correctness).
- Always there: knows the entire project all the time, never reads files to check or edit; sees what an edit will touch before making it; small edits are cheap.
- Intent, not text: code that does the same thing gets the same numbers in any language/style. The numbers hold INTENT:
  buggy and fixed code have the same intent; a bug is a visible gap intent vs actual.
- Learned taste (the intelligence): best practices always, consistency across the project, scalable, sound architecture, fast code,
  edits break as little as possible (parts kept separate). Code SIZE and SIMPLICITY do not matter, only the output ("20M lines of Lean proof is fine").
  His priorities are part of the input.
- Unclear input: resolve without guessing. Order: (a) all readings give the same behaviour, nothing to do; (b) build for all readings;
  (c) pick the most likely reading and show the choice; (d) ask, last resort.
- Explains edits and reasoning to him in words, but the reasoning itself is not words and its taste is not LLM-like.
- Order agreed in the chat: guaranteed group + always-there group first (the new kind of AI), taste after.

## 3. Toy-world results so far (toyworld/, programs of x,y in 0..15, behaviour = 256 outputs)
- [TESTED] toy.ts: same behaviour gives the same 256 numbers; 200,000 random programs -> 58,090 behaviours; bug = gap (15 of 256 cells). Exact by construction (easy test).
- [TESTED] zoom.ts: blurring the OUTPUTS (ranges per input group) is always true and only narrows; bug visible at level 1.
- [TESTED] blur.ts: blurring the OUTPUTS is the WRONG blur: 85-90% of information arrives in the first two levels; pieces in one level depend heavily on each other.
- [TESTED] blur2.ts: blurring the DECISIONS (program structure cut at depth d) spreads information over levels (16 parts: 6/14/39/33/5/2%); pieces are syntax-independent.
  So: generate DECISIONS blurry to sharp; behaviour is the TARGET. But the meaning-tie between pieces remains (all together must meet the intent).
- [TESTED] contract.ts: SPLIT THE INTENT, NOT THE CODE: a parent intent is split into child intents (contracts) in one joint decision; each child then only meets its own contract
  (no sibling looks), so parallel is safe. 3,000 of 3,000 built exactly; without contracts 2-5 hits in 900,000. Shallowest split = quality choice (3.6 -> 2.9 sequential steps).
  Known prior art: PROSE witness functions, Neural-Guided Deductive Search, Synquid. Our bet: generate level by level in parallel, no backtracking [PROPOSAL, not shown].
- [TESTED, the hard part] buildable splits are a very thin set: change 1 of 256 numbers of a real behaviour -> 99.995% unbuildable. Learning WHICH splits are buildable is the AI's real job.
- [TESTED, re-run 2026-11-22 on this PC] engine.ts (search engine, contracts with "don't care" = loose; add + if splits; library of programs up to 4 parts; every wish up to 7 parts):
  0 wrong programs (2 independent evaluators); 100% solved within 1,000 checks; median checks 1 (3-4 parts), 4 (5), 11 (6), 136 (7) vs bottom-up search 36..7,860 candidates;
  200 wishes with no program: 199 "out of time", 1 solved (correct), 0 wrong. The time limit only changes solved vs "out of time", never wrong.
  NOTE: search work still grows fast with size (136 checks at 7 parts). The learned splitter must bring this to about 1 check per node.
- [TESTED, re-run 2026-11-22] intent.ts (vague wish -> exact contract by asking concrete cases "for this input, what output?"): in every setting the true intent was never lost
  (400/400, 120/120); smart questions 4.2-5.5 on average (random 5.8-9.5), close to the minimum possible (7.5-8.3 bits of choice); when only some inputs can occur, it stops once all leftovers agree there.
- [TESTED 2026-11-22] toyworld/splitter (REPORT.md): a LEARNED splitter (8,197 numbers) replaces search. 1 proposal per wish, no backtracking, all wishes of a level at once:
  300/300 solved at 7, 8, 9 parts (trained only up to 6), median 4-7 checks vs search 99-164; extra 10 parts 300/300, 11 parts 299/300 (1 visible "can't"). 0 wrong of 4,189 (re-checked by main session).
  Non-learned rule only 11-54%. Limits: tiny toy (132 splits), trees only 1-3 deep, model uses HAND-MADE features (a hand rule to remove later), programs bigger than needed (taste not trained).
- [TESTED 2026-11-22] toyworld/zoomview (REPORT.md): finding what an edit must touch from the root down. BLURRY vectors alone FAIL (87% at 4,096 functions, 31-55% for "all users of B",
  edited functions lost 55-62%). SHARP exact fingerprints summed up the tree PASS everything: 100% at all sizes, 24-32 looks instead of 4,096 reads, looks grow with depth,
  an edit updates only depth+1 nodes. 0 wrong edits in all runs. Both methods fixed, not learned. Proposal: each node keeps a SHARP vector (exact finding) + a BLURRY vector (similar/taste).
- [TESTED 2026-11-22] lang2/ (REPORT.md): exact side grown by 9 Math built-ins (HAND-WRITTEN = temporary rules per 5e). 0 mismatches in TS/Python/C/JS on 1.1M cases per function;
  new independent Python-vs-node check bit-exact; 210 of 220 mutants caught (8 equivalent, 2 real misses at huge inputs: test not proof). Old slice unchanged; audit 24 PASS (re-run by main session).
  KEY LESSON: real coverage only 184 -> 185 of 8,435 functions, because most Math-using functions also use names from OUTSIDE the function. Function-by-function growth hits a wall;
  the whole-repo view (5f) is the real bottleneck, not more built-ins.
- [TESTED 2026-11-22] toyworld/rebuild (REPORT.md): READ + REBUILD (5f) on 150 toy repos, 2,607 public functions. Builder saw ONLY public names + behaviour (old code moved away).
  All built, 0 wrong (2 checkers, re-run by main session), 0 "can't"; 0 old names; only 0.5% written like the old; new programs smaller (11.5 vs 14.3 parts).
  Whole-repo planning beats one-by-one: 18,408 vs 42,847 checks, 460 shared pieces, finished 4 wishes that failed alone. Edit of one public wish: 0 of 7,161 other lines changed, 4.6% of the checks.
  Limits: toy (add/if, no state, no outside world); one-decision helpers = different, not better (taste not trained); sharing not chosen on purpose yet.
- [TESTED 2026-11-22] toyworld/splitter_v2 (REPORT.md): DEEP trees (2-7 levels, library = leaves only): 1 proposal per wish solves 1200/1200, flat with depth, 0 fatal picks.
  NO HAND HINTS (conv net on raw wishes): 1198/1200, within 0.5 points. TASTE (train for fewest parts): programs 1.04x best size, but 1-proposal solve rate falls to 77-91% (FAIL);
  with 2 proposals 98-99.9%. Lesson: taste needs a safety signal ("can this child still be built?"). 0 wrong of 22,069 (re-checked by main session). Limit: only 7 splits per wish, simple world.
- [TESTED 2026-11-22] toyworld/core1 (REPORT.md): CORE SET v1 = 31 ideas (number, boolean, text, list, record) with JS meaning, two evaluators agree (0 of 400,000; re-run on a new seed 0 of 100,000).
  Split rules for every idea, kernel check 0 failures (control 2,483). 61% of child wishes pass down as plain examples, 24% need a symbolic condition, 13% forward-only.
  WISH FORMATS: F1 examples, F2 examples + properties, F3 queryable reference: ALL LOSE INTENT on rare inputs (NaN, Infinity, exact boundaries): 7.6-9.8% wrong at 64 answers, 16% on big programs.
  This is the central problem for "nothing lost". Proposal (untested): F3 with SMART queries (ask the old code exactly where candidate programs disagree, like intent.ts) + edge values.
- [TESTED 2026-11-22] readr/ (REPORT.md): READ for real TypeScript modules (text, lists, tuples, records, null/undefined, thrown errors, input changes) -> exact wish files (bit-exact values).
  35 modules, 104 functions, 40,170 cases; outside world refused visibly 20/20; recordings byte-identical; Python ports 0 mismatches (19,910 cases; main session re-checked one module).
  Mutants caught 86.2% (pass line 90% FAILED): 2 real misses where random inputs never reach a rare case. SAME lesson as core1: random cases miss rare inputs -> smart queries needed.
- [TESTED 2026-11-23] toyworld/core1_fix (REPORT.md): ask the old code EDGE values (incl. its constants and neighbours) + a big random pool checked against it: wrong-of-built 8-12% -> 0.8%
  (both seeds), small programs 0. Disagreement queries add nothing when the old code is cheap to run. Remaining misses: control characters. The wish itself stays small (about 4 answers).
- [TESTED 2026-11-23] toyworld/picker_vs_retry: learned picker needed (99.7% vs 1.8% at 30 checks; 100% vs 61% at 1000). toyworld/sizecurve: rebuild flat from 10 to 10,000
  functions (100% exact, 0 wrong, edits cost the same at every size); caveat: toy wishes do not get harder with size.
- NOT re-run: gen.ts + learn.py (step 5: can a model tell buildable from fake?) needs scikit-learn (not installed). Result unknown until re-run.

## 4. Where the built work drifted [OWNER, 2026-11-22]
The learned model in model/ is sequential and left to right (one typed move per step), for number/boolean TypeScript only (0.1% of real code).
No zoom levels in the model, no parallel coarse-to-fine refinement, no compact knowledge, no natural-language input, no whole-repo view.
Error grows with size (0.55-0.8% per move). Do NOT keep polishing it. What stays useful: kernel + Lean proofs, legality machine, printers, checker, data tools.

## 4b. DRIFT 2 [OWNER, 2026-11-23 late evening] — READ THIS BEFORE BUILDING ANYTHING
Owner: "the whole point about this ai is to not think in programming language, but in proof, concepts, and programming in general to be intelligent in there". "we need the language to be able to understand proofs like: this shouldn't be able to do that, and it should do this". "i dont even recognise where we are". "this approach is also why its slow".
What drifted: the BUILDER became a search over JavaScript-like operations, and blockers were "fixed" by adding JS features by hand (objects, typeof, throw, callbacks). That is a language toolkit, not the AI.
What still fits the vision (the CHECKER half): kernel + Lean, contracts and proven cuts (layers1/2), the equivalence prover with certificates, re-check-what-depends (long1/2).
What is MISSING (the AI half): a model whose latent object is CONCEPTS + PROOF OBLIGATIONS ("must never", "always holds", "this part does that"), that reasons and refines at that level; programming language only at the very end (printing).
RULE: no more helpers that add programming-language features. The next design work is the concept/proof layer and the model that thinks in it. Design first, shown to the owner, before more building.

## 5. Open questions [OPEN]
- How diffusion and kernel checks combine: may a round only fill empty spots (masked-diffusion style) or also change filled ones? Owner: "I don't know" (2026-11-22). To define together.
- How a split stays buildable when made in parallel without backtracking.
- How the latent numbers stay exact and do not drift from the real project.
- What "same behaviour" means precisely for real code with endless inputs, state and the outside world.
- How taste is learned. Whether 10,000x is real (measure, never promise).

## 5b. FULL ARCHITECTURE DRAFT v1 [PROPOSAL, 2026-11-22, built only from tested pieces; owner to confirm piece by piece]
The object is a TREE OF WISHES. Zoom level = depth in that tree. Diffusion = sharpening the tree level by level, all open wishes of a level at once.
1. INTENT: words -> one wish for the whole project (loose where unclear). Unclear parts resolved by the order in section 2 (concrete-case questions last). Toy: intent.ts.
   For a translation the wish is exact: the old code's behaviour.
2. OBJECT: root = whole project as one blurry wish. Each node = an exact wish (contract) + a rough vector (for finding). Leaves = basic actions.
   The whole tree is always present; unsplit nodes are the "blurry" parts. Proven in Lean: valid-by-construction, zoom plans, parallel split checks (Obj3, Plan3, DPlan3, DPlanFast).
3. ONE DIFFUSION ROUND: for EVERY open wish on the current level at the same time, the model proposes a SPLIT (an operator + child wishes).
   The kernel checks each split alone: "the children together give exactly the parent". Children never look at siblings, so parallel is safe. Toy: contract.ts (3,000/3,000 exact).
   Rounds needed = tree depth (grows slowly with size), not number of lines. This is where the speed must come from.
4. A round only fills open wishes. Changing an earlier decision = undo that subtree and re-split it (framework undo, proven). This answers the "fill only or change" question as a proposal.
5. PROPOSER (learned model, untrusted): sees the wish + the blurry whole tree, picks the split. Its real job = pick BUILDABLE splits (the thin set, section 3) and good-taste splits
   (architecture first). A bad pick costs time, never correctness. Out of time = visible "can't".
6. KNOWLEDGE: vectors per node for finding (tested: vectors hold only 31-50% exactly), exact contracts/records for truth. Same levels as the tree.
7. PRINTERS write the leaves into any language at the end (built: TS, Python, C, JS for the number slice).
8. FRAME: time limit, "can't", undo (proven).
Biggest unknown: real wishes are not 256-number tables (endless inputs, state, outside world). Real contracts must be symbolic (types, specs, "same as the old code").

## 5c. Can it beat an LLM (e.g. Opus 5.5)? [assessment 2026-11-22, not tested]
- Whole-repo translation: has the right parts (per-part local checks -> accuracy should not fall with size; LLM agents fall 91.3% -> 15.3% from <10K to >50K lines, RepoMod-Bench;
  translation stage 1,200-12,400x faster on the number slice). Missing: language coverage (strings, objects, async, library calls).
- Changes from words (features, bug fixes): NOT yet. Words -> wish needs world knowledge and reading skill that a from-scratch model lacks. Guarantee covers wish -> code only.
  Proposal: an existing open model only as the words reader (Z9), everything else ours. Owner scope 2026-11-22: no CLI/tool calling needed, only "change files based on input", done better than an LLM.

## 5d. Point 2: real wishes, translation first [PROPOSAL, discussed 2026-11-22]
- Wish of a node = "mean the same as this old-code piece" + types + frame (what it may touch).
- Split = follow the old code's structure. Check = local congruence: "new construct means the same as old construct, given the children do". All local checks pass -> whole repo exact (induction).
- Outside world: same calls in the same order given the same answers (Outside3, proven).
- Catch 1: pure 1:1 following is a plain transpiler (no AI), and hand rules per construct = the "pile of rules" the owner rejects. AI's place: learned mappings (checked once, reused),
  constructs with no twin (library APIs, async), and taste (idiomatic, better structure).
- Catch 2: "means the same" is only as exact as our model of each language (BN2): tested against real runtimes (JS UTF-16 strings vs Python code points, rounding, -0, NaN), never proven against them.
- Asked owner: OK that 1:1 pieces are checked rules and the AI does hard mappings + taste? (answer pending)

## 5e. Language coverage without hand rules [PROPOSAL 2026-11-22; owner priorities: data not instructions, AVOID becoming a transpiler at all cost; taste, intent, direction are the highest priority]
- Fixed (exact, few): the kernel (generic, proven); a small shared CORE set of ideas (numbers, text, lists, records, loops, calls, outside effects: a few dozen, not per language);
  the REAL runtimes (node, python, ...) as the meaning of each language, used by the checker (run old vs new, compare). We never hand-write a language's meaning.
- Learned + checked: reader (code -> object), printer (object -> code), mappings, taste.
- Data without the owner writing examples: public code in many languages, projects that exist in two languages, and SELF-PLAY (propose -> checker keeps only correct -> retrain; E5).
- Translation first = "wish given as code"; the full AI later = "wish given as words": same model, different wish source. Guard against transpiler drift:
  count hand-written mapping rules (target about 0; existing lift.js/print.js and lang2 printers count as TEMPORARY rules), and train for taste (idiomatic target), not 1:1 structure.
- Owner AGREED 2026-11-22: only kernel + core set + real runtimes are fixed, everything else learned and checked.

## 5f. Point 2 REVISED by the owner (2026-11-22): it is NOT translation, it is re-building from full intent [OWNER goal; design = PROPOSAL]
Owner's words: a used library is not copied, the AI implements its own replacement (with or without libraries); folder structure will differ; "we don't map anything";
"as if you write from scratch but nothing is lost ... it knowing every intent and translating that into the other thing"; may look entirely different, better, bug free, faster,
optimized, distributed, in another language, doing the entire same thing. Only possible by knowing the whole repo at once as a core and planning from there,
unlike an LLM that reads, writes, reads and ends with loose ends. THIS REPLACES 5d (structure-following translation).
- READ: old repo -> ONE exact root wish = its outside behaviour (public API, inputs/outputs, files, network, i.e. its boundary with the outside world).
  Internal structure, folders, helpers, libraries are NOT in the wish; only the library behaviour actually used is.
- PLAN + WRITE: a new wish tree from that root, split freely (taste decides structure); every split kernel-checked (children compose exactly to parent).
  If the root wish is right, the whole new repo is right by construction. Library replacement = one more branch ("what this library did for us").
- Toy evidence: the splitter (toyworld/splitter) saw only the wish, never the old program, and built different programs with exactly the same behaviour.
- The hard part moved to READ: extracting the EXACT intent of real code. Testable: the root wish must agree with the old code on many inputs (differential tests, BN2).

## 5g. Big programs must build at 100%; proofs in every layer; no top level, only review rounds [OWNER, 2026-11-23 evening]
Owner's words (verbatim): "we need to get big programs to get 100% build like if we do a migration it needs to do long running tasks extremely well and precise... we may need architecture changes for that. what i was thinking also during the day is that our model should have formal verification inside things, in the top blurry part this is where proofs exist, and they get sharper all the way, it defines full things so explicitely, we litterly reason in different layers of proof that just on the end translate to syntax. we take in everyhting in all and just really conssitent. And yes the idea you say makes sense, there is no top level thing, there is a review proces of a rough sketch, that gets its reviews, reviews and more details every time. and yes thats what we need to do research on for ourself, if we can reach a standard where bigger programs dont loose accuracy it would be insane."
Reading (main session):
- Every layer is a PROOF-CARRYING sketch: the blurry top layer is a statement of what must hold (a spec), each sharper layer is a more detailed spec, and each step down is checked to keep the layer above true. Syntax is only the last print.
- No commitment at the top: the whole sketch exists at once and is improved in ROUNDS (review -> fix the worst parts -> more detail), like diffusion. Nothing is locked early.
- Target: built rate on big programs does not fall with size (no paper found shows this; research4).
Why: scale1/bigwish1 show top-first building fails on big programs and more model/data does not fix it. Status: PROPOSAL, being tested (diffuse1).

Addendum (owner, same evening): layers are NOT only proofs. "a large portion ... needs to be proof to be accurate but also different things of diffusions that make it fast, make it perfect". So a layer mixes: PROOF parts (accuracy) + other diffusion parts (speed: blurry guesses, finding; perfection: review rounds). Plan: worldmodel/RESEARCH_PLAN.md.
Top layer (owner: "your choice"): L-top = whole-repo outside behaviour + effect traces + for-all properties + confirmed intent; then a learned BOX MAP grouped by data and effects (never the old folders). Full picture: worldmodel/ARCHITECTURE_V2.md.

## 6. Next steps (agreed order) [OWNER]
1. Define the full architecture together, one piece at a time, each piece checked by a small test that can fail.
2. Smallest test first: coarse-to-fine parallel refinement with kernel checking vs the sequential model, on the number/boolean slice, tiny model, CPU.
3. Then grow the language (built-in calls, strings, records, calls to other functions), then natural-language input and compact knowledge.
4. Only then the GPU run (about $2-9 per night on a rented RTX 4090). Owner decides when.
