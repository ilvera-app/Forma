# ARCHITECTURE v2 (2026-11-23 evening) — one picture of the whole system
Built from tonight's tests. Every part says TESTED (with the number and the folder) or PROPOSAL.
The owner chose the goal and the ideas (VISION.md 5g + Addendum); the main session chose the top-layer contents (owner: "your choice ... whatever makes most sense for speed and quality").

## 0. The rule that makes fast and exact live together
Every part either PROPOSES (learned, fast, may be wrong) or CHECKS (kernel / Lean / questions to the old code, exact).
A proposal never enters the result without a check. A wrong proposal costs time, never correctness.
TESTED everywhere so far: 0 wrong in thousands of builds whenever the full check ran; every planted fault caught (cert1 21/21, cert2 22/22, layers1 166/166, equiv2 1000 mutants).

## 1. The layers (blurry -> sharp). A layer = a set of BOXES. A box = (contract, links, maybe code).
| layer | what a box holds | how it is checked | status |
|---|---|---|---|
| L-top: INTENT | the whole repo's outside behaviour: per entry point a behaviour table + effect trace (calls, order, arguments) + for-all properties; the owner's words turned into a wish and confirmed with 3 cases; time limit | questions to the old code (READ), confirm step | TESTED parts: READ+REBUILD 0 wrong up to 10,000 functions (sizecurve); effects as traces (outside1/2); confirm 13% -> 0 silent wrong (words2) |
| L-map: BOX MAP | rough boxes with contracts and links, NO code: grouped by what data they touch and which outside effects they do (storage part, network part...), found from behaviour + effect traces, never from the old folder layout | each link = a Lean "the boxes together give the parent contract" | mechanics TESTED (layers1: cuts are Lean theorems, 166/166 broken rejected); choosing the map = PROPOSAL (learned, layers2 running) |
| L-mid: CONTRACT SHARPENING | each box: tables -> for-all properties -> proofs; cut into smaller boxes | Lean per cut, LOCAL (per-box cost flat with size: layers1 ratio 1.15) | TESTED mechanics; for-all contracts = layers2 running |
| L-low: PIECES | boxes small enough to build: trees of the 31 fixed core ideas | kernel checks every split ("children compose exactly to the parent") | TESTED: small programs ~80-90% built, 0 wrong |
| L-syntax | print to the target language | printer + run in the real runtime (node / Python / C) | TESTED: real-code slice 0 mismatches (audit) |
| FINAL | new == old | PROOF first (equiv2: 87.5-89.8% proven, certificates 682/683 Lean-accepted, never a false "equal"), else "tested, not proven" (edge questions), else visible "can't" | TESTED |

Why THIS top layer (choice, with reasons):
- Behaviour + effects is all a migration must keep, and it never copies the old shape (owner: "we don't map anything").
- Effects split a repo naturally into boxes (what touches storage, what touches the network), so the map can be LEARNED from traces, not from the old folders.
- Contracts compose locally (layers1), so the top only needs to state WHAT, never HOW; the cost of checking stays flat as the repo grows.

## 2. The diffusion parts (the owner's "different things of diffusion": fast + perfect)
| part | job | status |
|---|---|---|
| learned picker | pick the next idea for a box (fast guess) | TESTED: needed (99.7% vs 1.8%, picker_vs_retry); raw input generalises (compgen) |
| learned PIECE MAKER | propose pieces of ANY size from the box's contract, replacing the hand bank | PROPOSAL, propose1 running. bigwish1 showed the hand bank IS the block for big programs |
| review rounds | whole sketch at once, fix the worst boxes at any depth, nothing locked | TESTED small gain: big 9 vs 6, mid 50 vs 46, 0 wrong (diffuse1); curve not flat alone |
| review goes UP | a stuck box asks its parent to change contract/cut; only that branch is redone | TESTED mechanics (layers1: 10/10, 3-11 of 17-30 theorems re-proved) |
| learned RULES | prover rules found from data, kept only if Lean proves them | PROPOSAL, rules1 running |
| sharp fingerprints | find boxes/pieces in a whole repo fast | TESTED (zoomview) |
| taste rounds | after it is correct, rounds make it smaller/better; a knob: more checks = better taste, never less correct | TESTED (taste2/3: 1.021x best size, 100% kept) |
| parallel | all open boxes of a layer at once | PROPOSAL (design allows it: checks are local) |

## 3. What is proven, plainly
- The kernel and all checks: audit 28 PASS + cert2, layers1, equiv2 added (Kernel sha a109d06941d54fd4 unchanged).
- Prover rules are Lean theorems at a concrete IEEE double model; each "equal" has a Lean-checked certificate.
- Still only TESTED (not proven): the translator into Lean (3 ways), the IEEE model vs real hardware (300k checks), the prover code itself (its output is checked).

## 4. The one open problem and the plan
BIG programs: built rate falls with size (diffuse1 curve 72.5 / 40 / 22.5 / 7.5%). Cause found: hand-made piece bank (bigwish1).
Plan: learned piece maker + review rounds + proof layers + learned rules, tested TOGETHER (combo1 grid), target a FLAT curve near 100%.
Long tasks: TESTED (long1): repo of up to 300 calling functions + 110 chained edits: 0 wrong after EVERY step, cost per step flat along the chain.
The reason is one design rule: after every change, RE-CHECK EVERY BOX THAT DEPENDS ON IT (it caught 92 stale copies at N=300; a weak check let errors live 8 steps).
Limit: the builder was told the old call graph; long2 (running) removes that hint.
