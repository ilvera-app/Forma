# THE MODEL (v1 design, 2026-11-23 late) — an AI that thinks in concepts and proofs
Status: PROPOSAL, to be checked by the owner. Built from VISION.md sections 1-2 (owner's properties) and 4b (drift 2).
Nothing here is programming-language specific until the very last step (printing).

## 1. What the model holds (the latent object)
A CONCEPT GRAPH. Each node is a CONCEPT (a "box" of meaning). Each concept carries a SPEC: a set of statements about what it does.
Statements are written in one small SPEC LOGIC that knows no programming language. Examples:
- "for every input: result >= 0"                       (always holds)
- "fails exactly when the input is not a number"        (must fail / must never fail)
- "result has the same items as the input, in order"    (relation)
- "calls store.write once, after validate"              (outside world, order of effects)
- "this concept = sort; then this concept = take first 3" (made of smaller concepts)
- the sharpest statement of all: a table of exact input -> output cases.
Edges = "is made of" / "uses". The whole project is always one graph (always-there property); a part of the graph = a zoom view.

## 2. Zoom levels = how sharp the specs are
- BLURRY (top): few, weak statements ("turns a list of orders into a total; never fails on empty").
- SHARPER: more and stronger statements; a concept is cut into sub-concepts.
- SHARPEST: a concept is small enough to be REALISED by one known operation of the abstract machine (numbers, text, sequences, maps, functions, effects).
- SYNTAX: printing the realised graph into TypeScript, Python, ... (a printer per language; the only language-specific part).

## 3. The two halves
CHECKER (exact, never learned, mostly built already):
- spec logic evaluator: does a concept's realisation satisfy a statement on samples? (fast test)
- Lean kernel: proves "the sub-concepts' specs together give the parent's spec" (layers1/2 mechanics) and "new = old" (equiv prover + certificates)
- questions to the old program (READ) and edge questions (edge1): the outside truth.
- re-check everything that depends on a change (long1/2).
THINKER (learned, the AI; NOT built yet — this is the work now):
- one network over the concept graph (a graph transformer). Input: the graph with its statements. Output heads:
  (a) ADD: a new statement for a concept (sharpen),
  (b) CUT: split a concept into 2-4 sub-concepts, with their statements,
  (c) REALISE: for a small concept, which abstract operation does it,
  (d) CONFIDENCE: how sure, and "can't" when nothing fits.
- It proposes for ALL concepts of a level at once (parallel); the checker accepts or rejects each proposal; rejected ones go back as data.

## 4. Diffusion (how it works in time)
Start: a blurry graph (from READ of the old repo, or from the owner's words, confirmed with 3 cases).
Each ROUND: the thinker proposes changes everywhere at once (add / cut / realise / change a weak statement);
the checker keeps only proven or tested-and-consistent changes; nothing is ever locked (a high concept can be re-cut late; diffuse1 showed late high fixes matter).
Stop when every leaf is realised and the top spec is proven (or tested-not-proven, labelled) or the time limit hits (visible "can't" on the open parts).
Cost = number of rounds x parallel work, not number of lines.

## 5. How it learns (data, not rules)
- DENOISING: take good concept graphs, damage them (drop statements, merge sub-concepts, blur specs), train the thinker to restore them. Same as image diffusion training.
- Where good graphs come from: (1) READ of real repos: behaviour -> mined statements (layers2: data proposes, Lean proves) -> cuts; (2) its OWN solved tasks (self-play / expert iteration); (3) random programs only as a warm-up.
- The concept vocabulary is LEARNED: a concept that keeps appearing (e.g. "sort", "parse number", "retry") becomes a named, reusable concept with its proven laws. Not written by hand.

## 6. Why this should fix what failed
- Big programs failed because the builder searched over tiny OPERATIONS (stuck at ~8 nodes). In the concept graph a big program is a graph of SMALL concepts; each step is "cut by meaning", proven, so size becomes depth, and depth is cheap.
- Speed: one proposal per concept per round, checked locally; not thousands of checks over operations.
- Language independence: the same graph prints to any language; migration = READ -> graph -> print in the new language.
- Accuracy not falling with size: local proofs compose (layers1: per-box cost flat), re-check of dependents (long1/2: 0 wrong over 110 edits).

## 7. Mapping to the owner's properties
| property | where it lives |
|---|---|
| not an LLM, output never text | the concept graph; text only from printers / explanations |
| kernel-checked moves only | every ADD/CUT/REALISE is checked; wrong graphs cannot be kept |
| zoom, whole project in context | one graph; zoom = sharpness level |
| diffusion, parallel rounds | section 4 |
| syntax last | printers |
| visible can't, time limit, undo | open concepts at the limit; graph versions |
| outside world in intent | effect statements in the spec logic |
| intent not text | same graph for same behaviour, any language |
| learned taste | taste = which of several valid cuts / realisations (later rounds) |
| accuracy not falling with size | local proofs + re-check dependents |

## 8. First tests (in order; each small, with pass lines)
M1 SPEC LOGIC: define it (abstract values, statements incl. effects and failure), an evaluator, a Lean translation for a core part. Pass: statements mined from data pin real functions (with tables) and planted false statements are rejected.
M2 GRAPH DATA: turn toy + the 180 real functions + long2 repos into concept graphs (behaviour -> statements -> cuts). Pass: graphs re-realise to the original behaviour.
M3 THINKER v0: a small graph network trained by denoising on M2 graphs. Pass: on held-out graphs it restores cuts/statements far above chance, checked by the checker.
M4 DIFFUSION LOOP: thinker + checker in rounds on big tasks (the 26-60 node programs that the old builder fails). Pass: built share rises above the old builder's 15-22% with 0 wrong, and the curve vs size is flatter.

## 9. Road from here to the FULL learned model (2026-11-24 morning)
DECISION (owner, 2026-11-24): the ONE test output language = RUST (strict types, compiler-enforced; owner rejected Python: no types/enforceability). Concept layer stays; other printers later.
Where we are: checker half solid; concept graphs + statements + library + a first thinker + a loop that runs. Learned part still small (learned-only 10/40 big; hand search does most).
Steps (each measured by ONE number: learned-only share of builds, and built-vs-size on real code, 0 WRONG):
1. REAL DATA: the 5 real repos (owner yes) -> READ behaviour -> concept graphs. More and real data was the strongest lever measured (E32/M8).
2. ONE MODEL OVER THE WHOLE PROJECT, all zoom levels at once: blurry top (few statements per concept) to sharp leaves; trained by denoising whole blurred SUBTREES (zoom-out noise) and restoring them level by level; bigger (d=128-256) once data is big.
3. GENERATION, NOT PICKING: child specs and leaves generated in the concept vocabulary (core ideas + library concepts + repo calls + probed constants); hand bank and hand search only as a measured fallback, removed step by step.
4. PROOFS INSIDE: laws of library concepts proven in Lean (extend the Lean subset to records/lists); proven laws become free rewrite moves; cuts proven where possible.
5. SELF-PLAY at the concept level: every solved task becomes new training data; the library grows from repeats.
6. DIFFUSION INFERENCE: rounds over the whole graph in parallel; refine only where statements conflict or are open (zoom); syntax printed last.
7. BENCHMARK: rebuild a real repo in another language, identical behaviour, accuracy flat with size.

## 10. The LEARNED printer (owner, 2026-11-24: a hand-written printer per language is a bottleneck, not intelligence)
- Today's Rust printer is ONLY a test tool (a strict compiler checks our results fast). It is NOT the final design.
- Final design: the TARGET language is read like the source: its runtime/std library is READ as black boxes into concepts with statements; the model REALISES each concept directly in the target's own building blocks; the checker (tests + proof) decides. Only a tiny grammar (how a fn/call/loop is written) stays fixed, and even that can be learned from example code.
- Idiomatic style (taste) is learned from real code in that language, in the taste rounds.
- A new language = read its runtime + example code; no new printer.

## 11. Output = an ARCHITECTURE, not files (owner, 2026-11-24)
Owner: concepts must become best-practice, SAFE, VERIFIED code: no race conditions, nothing unsafe, readable; ARCHITECTURE-focused (everything works together), with file structure, naming and everything around it as part of it.
Design (proposal):
- The concept graph is printed as a PROJECT: modules = clusters of concepts (by meaning + call structure, learned from real repos' module structure), public interfaces = the concepts other parts use, private helpers inside.
- NAMES come from concept meaning (statements, library concept names, real-code naming learned from repos), never random ids.
- SAFETY by construction where the target allows it (Rust: ownership/borrowing, no `unsafe`, no data races: shared state only through types that the compiler proves safe; effects from effect statements become explicit in signatures), plus our proofs and checks.
- READABILITY / best practice = TASTE, learned from real code in the target language and improved in rounds (never at the cost of correctness: every rewrite proven or checked).
- File structure, naming, docs, tests are all outputs of the same graph (the "syntax last" step covers the whole project, not one function at a time).

## 12. Layers are DYNAMIC; every level holds ALL aspects (owner correction, 2026-11-24)
Owner: "the layers in between should be dynamic, not like for different parts of reasoning ... from really big to really small, but have different levels about all those topics".
- There is NO fixed layer per topic. EVERY zoom level carries ALL facets at its own sharpness: purpose / use cases, rules / invariants, structure / architecture (components, interfaces, data flow, state, effects), files / naming, proofs.
- Whole system (blurriest): what it is for, the big rules, the main parts. One level down: the same facets per part, sharper. Bottom: the same facets per function.
- The number of levels and where they split is DYNAMIC (decided per project by the thinker, refined in rounds), not a fixed stack.
- Bottom knowledge (runtime primitives, learned library) is simply KNOWN; it is not where the research goes.
- Honest status 2026-11-24: facets exist mostly at the function level (statements, cuts, proofs); facets at higher levels (system rules, components, use cases) barely exist. Next focus: all facets at every level (L1).

## 13. KNOWLEDGE at scale (owner, 2026-11-24 night: top tier at math, formal verification, coding; specialist in architecture, networks, optimisations, all needed fields)
Proposal: knowledge enters as CONCEPTS with rules and proofs, not as text:
- math + formal proof: Lean Mathlib (200k+ proven theorems; already formal, every fact kernel-checked) -> concepts, laws, proof moves (K1, first).
- coding + architecture: many more real repos READ by behaviour + their structure (L1).
- networks: real protocol/network libraries READ as state concepts with order rules (request before reply, retry never duplicates).
- optimisations: compiler/optimizer rewrites as PROVEN "faster but same" moves (like the equivalence prover's moves).
All in ONE shared, growing concept library; every fact checked or labelled tested.
- Owner (corrected): NO tree of fields/theories, NO dividing the model. ONE fact (with its proof) exists at SEVERAL BLUR LEVELS of the same information, like a blurry and a sharp version of one image: fuzzy ("doing it twice undoes it"), sharper ("reverse twice gives the list back"), sharpest (the exact statement + its proof). Each level is just what can be taken from that information at that sharpness. Reasoning is fuzzy at blurry levels and exact at sharp ones; levels are views of the same fact, not boxes or categories.
- Owner (2026-11-25): MANY blur levels per concept (not 3; a graded scale), and at each level EXTRACT IMPLIED information that is not literally stated (derived facts: invariants mined from the table, consequences of statements, relations to other concepts, what must fail, proven consequences), so every source yields much more checked data instead of random filler.

## 14. ONE model that never forgets (owner, 2026-11-25)
Owner rejected "keep two models / route between them". The model must be ONE network that learns new things without losing old skills. Research + tests: joint training from scratch on the union of all data, distillation from the old net (learning without forgetting: KL to old outputs on old data), weight-importance penalties (EWC-style), replay ratio search, more capacity; measured by BOTH the old skill (no-pool layer loop >= 166, WRONG 0) AND the new skill (real held solved).
- Owner (2026-11-25): also WIDEN knowledge (the 20 of 186 it never solved), avoid wrong guesses (smart techniques, good data, layered reasoning for clarity and depth), and use SURPRISE (how surprised the model is by the true answer / by a check result = a measure of what it does not understand; where to look, what to learn next, when to say "not sure") and ATTENTION (what it looks at) as signals of its understanding.
- Owner (2026-11-25): forgetting = answers lying TOO CLOSE in the model's space (the new tokens collide with old ones). Answers that share a property but mean different things must be PUSHED APART onto clearly different paths, so the model is never confused about what is right (separation of representations: contrastive margins between confusable answers, type-first/hierarchical decoding paths, keep similar-looking but different answers far apart).

## 15. REASON FIRST, THEN BUILD (owner yes, 2026-11-25)
Today the learned part guesses programs straight from a summary of examples; the exact checker does the real work ("careful, not smart"). New core step: the model first REASONS about the examples: it proposes FACTS that must hold (output shorter than input, negatives give 0, idempotent, undoes f, depends only on x, piecewise at 0, ...), each fact is CHECKED (on the rows + fresh inputs, or proven), the checked facts become the sharpened spec, and only then the program is built CONDITIONED on those facts (facts narrow the search and guide cuts: "piecewise at 0" -> if-cut; "undoes f" -> call f inverse). Blurry facts -> sharper facts -> program = the zoom vision in one concept. Facts are learned (proposed by the model), checked (never trusted).

## 16. Piece-by-piece is only the BOTTOM, never the whole mind (owner, 2026-11-25)
The execution-guided builder (CrossBeam-style) is used ONLY to realise small concepts at the sharpest zoom level. Above it stays the whole-project model: blurry-to-sharp zoom over ALL concepts at once, every level with all facets (purpose, rules, architecture, proofs), proofs composing between levels, parallel rounds, the whole system always in view. That global layer is what must exceed humans and LLMs (whole project at once, exact, proven, parallel, fast); the bottom builder must never become the planner.

## 17. Research plan for the NEW CORE (2026-11-25, owner away)
Core = (1) GLOBAL: parallel rounds over ALL concepts of the project at once, blurry -> sharp, every level carrying all facets (purpose, rules/facts, architecture, proofs), until everything is clear; (2) BOTTOM: each sharp-enough concept is realised by the execution-guided builder (pieces are run, the net sees their values and picks what to combine; checked facts and proven laws are free moves); (3) CHECKER + PROOFS everywhere (WRONG 0).
Steps: dx1 (diagnosis: ceiling, oracle ablations, no-AI bottom-up baseline, first learned scorer) -> NC1 (the bottom builder inside the parallel zoom loop, on layer / long30 / long100 + the migration libraries) -> NC2 (learned scorer trained on its own solved pieces; facts as subgoals) -> full migration test again. Every step: equal-time controls, big test sets, measured noise.

## 18. The main score = REAL MIGRATION (owner, 2026-11-25)
Synthetic project scores (87-93%) only show the method is exact; they do not show real-code ability (real migration: 6 of 35 functions). From now on every idea is judged by the REAL MIGRATION BENCHMARK (rb1/): ~15-20 small held-out real libraries, ~200 functions, rebuilt end to end (READ -> rebuild -> Rust -> check vs real JS), WRONG 0, with a ranked can't list.
- Owner target (2026-11-25): eventually ~99.999% accurate or it will not sell. Two numbers: (a) WRONG rate of what it claims (target ~0: already 0 on all checked runs), (b) COVERAGE = share it can build at all (real migration: low). Work goes to coverage on REAL code while WRONG stays 0.

## 19. Use a language model's KNOWLEDGE, never its form (owner correction, 2026-11-25)
Owner: the LM must NOT do the work while we only check and prove (that turns us into an "AlphaX" wrapper and drifts). The INTELLIGENCE must live in OUR model, in concept form, not LLM form.
So: the LM is only a TEACHER, offline: it supplies knowledge (candidate concepts, programs, facts, laws, names, real-code meanings) that is CHECKED (and proven where possible) and then DISTILLED into our concept model / library / facts. At run time OUR model thinks alone (no LM in the loop). Measure: our model trained with LM-taught, checked knowledge vs without, tested with NO LM at test time.

## 20. THINK LOOP: in-between results at every blur level (owner yes, 2026-11-25; test = TL1)
Before building, the model predicts the IN-BETWEEN RESULTS (subgoal values: "first sorted, then first 3, then summed"); each subgoal = a small checked concept; glued and checked; repeated at every zoom level (inside a function: intermediate values; inside a project: what each part must produce). Errors cannot pile up because every step is checked. Evidence: ExeDec (arXiv 2307.13883) 2-4x on compositional generalisation. A loop: propose subgoals -> build/check each -> if a subgoal fails, re-plan.
- Owner (2026-11-25): PARK the LM teacher until CPU/time is free. Use it later only for KNOWLEDGE it was trained on (math facts, programming concepts, known library meanings, names), NOT for reasoning tasks it would have to "LLM-match" (e.g. inferring a program from a table): small LMs reason poorly.

## 21. STOP BLINDFOLDING THE SYSTEM (owner yes, 2026-11-25)
Mistakes: (1) measured on our own generated projects (hid real problems); (2) READ was black-box only: for migration we HAVE the source, ignoring it was the biggest cause of the 3.9%; (3) our language was too small for real code.
Plan: P1 SOURCE -> CONCEPTS: lift the real source (AST: structure, loops, regex, objects, closures, errors) into the concept graph; behaviour is used to CHECK, not to guess structure. The model still thinks in concepts/proofs, syntax last. P2 a language as wide as real code (each construct tested vs the real runtime). P3 PROOFS FROM SOURCE: symbolic equivalence old source <-> new concepts (toward 99.999%). P4 learned parts trained on REAL code only. P5 the real benchmark (rb1, frozen list; grows over time) decides everything.

## 22. GUARDRAIL: translator vs AI (owner, 2026-11-25)
The source lifter is a compiler front end (JS->Rust transpilers exist): it is the GROUND TRUTH (exact meaning, checker, proof target), NOT the intelligence. Always report TWO scores: (1) plain 1:1 translation alone; (2) WITH the AI: typed idiomatic Rust (no dynamic "any" value type), ownership/borrows, restructured simpler concepts, clean module architecture + names, proven equal, whole-project understanding. Only (2) above (1) counts as AI progress; if not, say so plainly.

## 23. Competitor rust-anything: adopt its strengths, then go further (owner, 2026-11-27)
They: an outside coding agent writes Rust; their tool records behaviour, replays it, gates and blocks cheating. We adopt their checker/process strengths (record format, trap corpus, test harvesting, anti-cheat gate, shadow mode, stall detection) into OUR checker, and go further by putting it INSIDE the AI: recordings and gate results become the model's training signal and reward; mismatch reports become counterexamples for the think loop; the gate is the RSI loop's judge; plus what they lack: source meaning (lw1), proofs, typed idiomatic Rust, whole-project architecture.
- Owner (2026-11-27): beyond fuzzing: REAL FORMAL VERIFICATION of the output. Gate levels: PROVEN (formal proof old JS == new Rust, unbounded) > BOUNDED (proven within stated bounds) > TESTED (record/replay/fuzz). Only PROVEN may be called "verified"; the gate reports the level per function; the goal is to move functions up the levels.

## 24. INTENT, not just equality (owner, 2026-11-27)
"Proven" must mean: equal to the original where the original is RIGHT, and FREE OF BUGS where the original was wrong. The model must know what is INTENDED.
- Intent spec per function from: docs/README, names, types, the library's own tests, how callers use it, cross-function rules, common sense laws (no crash on valid input, round trips hold, ...).
- Two proofs: (a) new == old on the INTENDED domain; (b) new satisfies the intent spec everywhere (no crash/panic, invariants, laws).
- Where old behaviour breaks the intent = a SUSPECTED BUG: listed with a real input, why it looks unintended, and a proposed fix; never silently changed (owner/user decides; recorded as an intended difference like the competitor's known-diffs).

## 25. It lives IN THE AI, not in a command (owner, 2026-11-27)
Lifting, recording, intent, typing, proving, gating, architecture are NOT a fixed script. They are the AI's own skills inside its thinking loop: the model holds the whole project as a concept graph, and in parallel zoom rounds DECIDES per concept what to do next (understand intent, type it, simplify, prove, restructure, ask about a suspected bug), uses each skill's result (counterexample, proof level, gate verdict) as feedback, and LEARNS from those decisions. A command line may exist only as a test harness around the AI.

## 26. Intelligence TRANSPLANT, not an LLM teacher (owner, 2026-11-27)
No LLM teacher (a student taught by an LLM cannot exceed it). Instead: (1) take a pretrained code model's WEIGHTS as parts under tight control: find which layers / heads / neurons carry what we need (code meaning, types, structure), STRIP the rest (structured pruning by importance on OUR tasks), freeze the kept part as the INPUT ENCODER; (2) inside OUR model, transplant the useful internal computations (not the language-model head, no text generation) and grow our own intelligence on top with a signal that is not capped by any teacher: the exact gate + proofs as reward on our own search (self-improvement grounded in truth). Measure: what each kept part knows (probing), size vs quality curve when stripping, and downstream on held-out real functions.
- Owner (2026-11-27): TWO TRACKS. Track A = frozen INPUT ENCODER (input intelligence: understanding code text -> our representation) (TP1). Track B = the MODEL ITSELF gets its own intelligence via TRANSPLANT: selected internal blocks of a pretrained model grafted as the starting point of OUR reasoning core (concept graph, not text), then optimized for our kind of thinking (zoom/refine, facts, types, proofs) with the gate + proofs as the signal; compare with the same core from random init (TP2).
- Owner (2026-11-27): Track A INPUT INTELLIGENCE is not only code text: it is LANGUAGE too: understand the user's words (what they want, constraints, intent), docs, comments, issues; all of it mapped into our concept representation (intent facts, rules, structure). Code understanding is one part.
- Owner (2026-11-27): SPLIT OF ROLES. Frozen INPUT part = optimized for input: human intent, language, code reading, and the hand-over into our model (it SETS UP the reasoning). INTERNAL core = all about complex math, reasoning, code, functions and wide technical knowledge, transplanted with careful surgery (keep wide technical knowledge, cut the rest), integrated with our diffusion/zoom layering, facts, proofs. Tested on a WIDE set; built to SCALE (time is fine).

## 27. Measure intelligence on REAL TASKS (owner, 2026-11-27)
Lesson: the transplant tests used easy yes/no labels on 181 functions and fed the donor ONE pooled vector per function (no token order): knowledge could neither be used nor seen (all arms ~0.74). New: an INTELLIGENCE BENCHMARK of hard, exactly-checked tasks (JS -> typed Rust graded by gate + proof; examples -> multi-step program graded by execution; equivalence graded by the prover; bug finding graded vs real behaviour; Lean lemma step graded by Lean), held out by source. Integration: our core reads ALL token states of the frozen donor through a bridge (Flamingo / BLIP-2 style), keeps order, and outputs concept-graph edits.

## 28. Input phase + reasoning core design (2026-11-27, proposal)
INPUT: user request + whole project linked. Two layers: (a) EXACT project memory (concept graph + recordings + facts + intent: lossless truth); (b) a per-project ADAPTER in the weights (small extra weights trained on that project's code, behaviour, facts and the request = fast intuition; test-time training for a whole project). Weights are lossy, so truth stays in (a) + checker.
CORE: a RECURSIVE reasoning core (same block applied many times, adaptive halting; Tiny Recursive Model 7M params 45% ARC-AGI-1; Universal Transformer; recurrent depth) over the concept graph = diffusion rounds; between rounds the checker/prover verdicts are fed in (counterexamples, proven); deep supervision on every round. Tests: RC1 (core) now, project adapter after ar2.

## 29. THE PIPELINE OF THE MIND (owner, 2026-11-27)
1. INTUITION LAYER (input): frozen input encoder (code + language) + per-project adapter in the weights + the lossless project memory (graph, recordings, facts, intent).
2. CONCRETISATION LAYERS: the user's words and the project become concepts, blurry -> sharp, ending in a FORMAL, VERIFIED intent structure and path (exact checkable statements; ask the user where two meanings remain).
3. CORE LAYER: formally verifies everything, PLANS how to do it (the path), and EXECUTES (recursive reasoning core with checker/prover in the loop; output = verified concepts -> Rust architecture).

## 30. Guess and check (decided 2026-11-28, from real-task results)
- Learned parts GUESS; tests and proofs CHECK; only checked answers count. Pure-net final answers, cut-out transplants, and blurry-to-sharp rounds without a checker all scored no gain on real tasks (rc1, sg1, ar3, ar2 rounds).
- The whole frozen donor stays whole. Its next-word head is allowed as a SENSE ("which version looks intended"), never as the decider (gc2/gc3: bug finding 0.86-0.91 vs 0.50-0.58, survives fresh + renamed code).
- Proposal (untested): fine-tune the whole donor with small adapters, rewarded only by our checker (not by an LLM teacher), so it learns from verified outcomes; blurry-to-sharp = guess, check, refine the guess.
