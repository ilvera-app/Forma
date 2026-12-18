# Research plan: big programs without losing accuracy (started 2026-11-23 evening)
Owner's aim (VISION 5g): big programs build at 100%, precise over long tasks; accuracy must NOT fall with size.
Owner's design idea: layers from blurry to sharp. A large part of each layer is PROOF (for accuracy), plus other kinds of
diffusion that make it FAST and make it PERFECT. No top-level commitment: a rough whole sketch is reviewed and refined in rounds.
Status of everything below: PROPOSAL until a test says PASS.

## 1. The one number we chase
BUILT-vs-SIZE CURVE with 0 WRONG: built % per program size bucket (3-11, 12-25, 26-40, 41-60, later 100+).
Goal = a flat line near 100%. Today (top-first builder): ~85% small, 12-18% at 26-40.
Every test reports this curve (or says why not), plus WRONG (must be 0), cost (checks, ms).

## 2. Three kinds of layer work (the owner's "different things of diffusion")
| kind | job | what it is in our system | first test |
|---|---|---|---|
| PROOF | accuracy | each box has a contract; a cut into smaller boxes comes with a kernel proof that the small contracts give the big one | layers1 |
| REVIEW | perfect | whole sketch exists at once; rounds of review -> fix the worst parts (any depth, nothing locked) -> more detail | diffuse1 (running) |
| FAST | speed | blurry guesses where checking is cheap: learned picker, sharp fingerprints to find reusable pieces, a learned library of big pieces (shorter programs), parallel boxes | library1 (next) |
Rule: FAST parts may be wrong (they only propose); PROOF and checks decide. That is how fast and exact live together.

## 3. Test ladder (each is small, CPU, with pass lines written before the final run)
1. diffuse1: review rounds vs top-first at equal budget, built-vs-size curve. [running]
2. layers1: proof layers. A: 3-layer contract chains, broken cuts rejected by Lean. B: a stuck box sends review UP, only its branch is redone. [starting]
3. library1: learn big reusable pieces from our own solved programs (Stitch-style, data not rules); re-run big wishes. [next]
4. combine: the winners of 1-3 in one builder; curve up to 41-60.
5. long task: a chain of 100+ dependent edits/boxes (migration-like); measure error per step = must stay 0 and not grow with length.
6. then: real code (the 180-function slice), then a real repo rebuild.

## 3b. COMBINATIONS, not A-then-B (owner, 2026-11-23 evening)
Owner: "we have to test alot of architectures, because if i say one thing and then go another thing sometimes we go from a to b while often it can be a bigger architecture with a combination of different things".
So: ONE builder with SWITCHABLE PARTS, every part on/off (or a setting), all measured on the SAME benchmark (built-vs-size curve, WRONG, cost):
- draft: top-first | whole sketch
- review rounds: off | on (how many, where to fix)
- proof layers: off | contracts per box
- fast parts: learned picker | + learned library of big pieces | + bottom-up pieces | + value score
- questions to old code: core1_fix2 | + type-order edges (edge1)
Run a GRID of combinations (not one at a time), report which parts help ALONE and which help only TOGETHER (interaction).
No idea is dropped because it lost alone; it is dropped only if it never helps in any combination. Harness: toyworld/combo1.

## 4. How we research
- Each round: (a) a quick web pass for prior work (notes in toyworld/researchN/NOTES.md, unverified marked),
  (b) one small test per idea, by a cheaper helper model, in its own folder,
  (c) the main session re-runs the check and looks at real examples before any number goes into VISION / COMBINED_ARCHITECTURE,
  (d) what passes becomes a fixed design decision; what fails is logged with why.
- Never change pass lines after seeing results. Never call a mixed result a pass.
- No GPU until the curve is flat on CPU-size models (scale1: model size was not the block).

## 5. Plan for 2026-11-23 night (owner asleep from about 4 hours from now)
Evening (owner awake): finish diffuse1, propose1, rules1; full audit; talk with owner about what the BLURRY top layer holds.
Overnight chain (one after another as CPU frees, max about 5 helpers):
1. combo grid: all combinations of the winning parts (incl. learned pieces + review rounds) x 4 sizes x 2 runs.
2. layers2: a LEARNED proposer of cuts and contracts; contracts that hold "for all inputs" (properties), not only 3 samples.
3. long1: a migration-like long task: chain of 100+ dependent boxes/edits; error per step must stay 0 and not grow with length.
4. edge2 / proof coverage: fresh seeds for edge v2; new families (list shapes, unicode pairs, huge numbers); measure how many tested-only builds the prover (+ rules1 rules) can turn into proven.
5. research rounds on whatever fails; morning summary at the top of OVERNIGHT_LOG.md.

## 6. Work faster (owner, 2026-11-23 21:10: "waiting 1.5h for every subagent ... on a night i cant get much progress")
- Every new test plugs into ONE shared bench (toyworld/combo1 harness, being made faster by speed1). No copying and re-reading code per test.
- QUICK SIGNAL FIRST: 10 programs, about 10 minutes. Full run (40 x 2) only if the signal is promising. Dead ideas die in 10 minutes.
- Budgets 30-60 minutes per test, not 3 hours.
- Fewer helpers at once (2-3), each with more processes, so each result comes back sooner.
- speed1: make the builder itself faster (batch the network, cache, profile): every later test gains.

## 7. ALWAYS-ON INNOVATION (owner, 2026-11-23 21:50)
"at all times i need an innovation subagent quickly trying different things, wild ideas, or challenging existing implementations with changes ... not tunnel vision ... fastest iteration and not block the rest ... always on".
- One helper always running in toyworld/innov/, max 2 processes, each experiment <= 15 minutes on the quick bench (speed1 quick.sh, 10 programs per bucket).
- Mix: wild new ideas + CHALLENGE existing parts (remove a part, flip a default, swap a method) to find what we believe wrongly.
- Every experiment = one line in toyworld/innov/LOG.md (idea, what changed, numbers, keep/drop) + a short message to the main session.
- Anything promising is handed to a full test with pass lines; nothing goes into the architecture from innov alone.
- When the innovation helper ends, the main session starts a new one at once.
- SPEED innovation (owner 2026-11-23 22:00: "we need innovation for speed as well ... 10000x ... if we are still unable to be faster at small scale how can we be faster at big scale ... nothing should break the quality"):
  a second always-on helper in toyworld/innovspeed/: honest speed baseline vs an LLM first, then <=15-min speed experiments at a fixed check budget, each labelled "identical decisions" or "changes results".

## 8. Stay an AI, not a language toolkit (owner 2026-11-23 late: "are we making a language parser or an AI...")
- HARD RULE: hand-made = only the kernel, the checkers (exact evaluators) and the language's OWN primitive building blocks (a short, closed list: values, objects, null/undefined, functions, throw...). Nothing above that by hand: library functions, patterns, idioms must be LEARNED or REBUILT FROM BEHAVIOUR.
- Today the builder is mostly SEARCH with a small learned part; that is why it stalls at ~8 nodes. Shift effort: the LEARNED model must propose whole boxes, cuts and contracts (data: own solved programs = selfplay, real repos); search is the fallback.
- Checkers stay non-AI on purpose: that is what makes it exact.
- GPU question re-opens only when a learned proposer replaces search and shows it scales with data (scale1 measured the OLD setup: random-program data + old search).

## 9. Overnight 2026-11-24 (owner asleep): build THE MODEL (MODEL.md), zoom + refine, NOT a text generator
Running: M4 (model/loop: thinker + child-spec head + checker in rounds on big programs), innov5 (how to propose child specs without the old program).
Next in the chain, as each finishes:
1. M5: thinker v1 trained on the REAL concept graphs (model/spec/out), with REUSE head and CHILD-SPEC head; graph context must help (ablation).
2. M6: concept LIBRARY: concepts that repeat across graphs become named concepts with PROVEN laws (Lean), reused by the thinker (knowledge in compact non-text form, VISION 1.7).
3. M7: zoom view: whole-project graph always present at low sharpness; refine only where needed; measure cost vs project size.
4. Self-play on the concept thinker (selfplay1 lesson: the data must be large and at the concept level).
Rule: every helper builds on concept graphs + statements + proofs; no programming-language features, no token-by-token generation.
