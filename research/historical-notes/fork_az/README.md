# FORK PROJECT: "ARENA" (AlphaZero-style self-play). NOT the main line. 2026-12-06
Defined by the owner as a deliberate fork: very different from the translate+prove main line (see STATE.md).
All of this is a PROPOSAL. Nothing here is built or tested yet.

## Owner's idea (his words, short)
AlphaZero approach. We have a checker. Define intent. Find which combinations of intents make sense. NO human training data: the computer works things out itself and learns. An ARENA that promotes elegant solutions; two computers make things. Frozen intent model stays for input/output (words <-> intent); everything else is the fork.

## What AlphaZero needs, and what we have
| AlphaZero needs | Go/chess | Us |
|---|---|---|
| exact rules | yes | yes IF the world is a small exact language (lw1 concept language, exact JS semantics checked vs node) |
| cheap perfect judge | win/loss | behaviour equality: exhaustive on small finite domains (a PERFECT judge, no coverage wall), execution/recorder elsewhere, pv4 prover for "for all inputs" |
| self-made tasks | self-play positions | proposer invents intents (Absolute Zero style); task = intent spec |
| a score to climb | win rate | solved? then SHORTER/simpler (elegance) |
| huge compute | thousands of TPUs | we have one CPU PC: only a TINY world is possible |

## Core loop (proposal)
1. WORLD: tiny typed language (numbers, text, lists, a few ops; reuse lw1/mg2 semantics). Programs are trees.
2. INTENT = a behaviour spec: a finite table of (input -> output) plus optional laws (idempotent, symmetric...). Exhaustive on a small domain, so "does program meet intent" is exact.
3. INTENT ALGEBRA: intents compose (pipe, map, filter, fallback, both-hold). The arena discovers which compositions are meaningful (non-empty, non-trivial, not contradictory) by checking if any program in the world satisfies them.
4. TWO PLAYERS: (a) PROPOSER makes intents that are solvable but not yet easy for the solver (learnability reward); (b) SOLVER builds a program (tree moves) meeting the intent. Option: two SOLVERS race on the same intent; winner = correct, then smaller (elegance).
5. ELEGANCE = description length: node count + depth + number of distinct concepts used, tie-break by proof/step cost. Everything the solver finds becomes a reusable concept (library learning), which shortens later programs: elegance rewards reuse.
6. LEARNING: policy+value net over tree moves guided by search (MCTS/beam), trained only on its own checked successes and failures. No human code. Controls: shuffled labels, random-search baseline with the same compute.
7. FROZEN INTENT MODEL: only for words -> intent spec and result -> words. Not part of the learning.

## How it plugs into the current architecture
- Reuse as-is: lw1/mg2 language + exact interpreter (world), recorder/exhaustive checker (judge), pv4 (proof for "elegant AND correct for all inputs"), night4 extractor (to import real functions as TEST intents), night2/a pool (held-out real functions).
- New: arena loop, intent algebra, proposer, tree policy/value net, elegance score, concept library.
- Link back to the main line: concepts the arena discovers can become new rules/typed building blocks for the translator; real-world check = can arena-trained solver rebuild held-out REAL library functions from examples? (baseline to beat: night2/b memory rebuild 27-31%, best finding 27%).

## Honest feasibility
- CAN do on this PC: a tiny world (hundreds of ops-combinations, programs up to ~10-15 nodes), search + small net, self-play for days. That reproduces known results at toy scale (AlphaDev/AlphaProof-like loops used huge compute; Absolute Zero used a pretrained LLM).
- UNKNOWN / risk: (1) does skill learned in the tiny world transfer to REAL functions (night1: toy wins did not transfer before); (2) the intent proposer may collapse into trivial or degenerate intents (needs the learnability + diversity rewards); (3) elegance defined by length can be gamed (cryptic code); (4) real software intent is vague words, not a table; the arena only covers the formal core.
- Related work (checked briefly, one search each): Absolute Zero Reasoner (arXiv 2505.03335: proposer+solver, code executor as judge, but starts from a pretrained LLM); MDL/length priors for program induction exist (MADIL, arXiv 2505.01081). Not found: a CPU-scale arena with intent algebra + elegance + concept library, no pretrained model. One search is not proof of absence.

## FIRST CHEAP TESTS (each <= 1 day, pass lines before numbers, shuffled/random-search control)
- F1 JUDGE+WORLD: build the tiny world and an exhaustive judge; measure how many random intents are solvable at size <= 8 by brute force (is the world rich enough? is there a ladder of difficulty?). Kill if too trivial or too sparse.
- F2 SOLVER SELF-PLAY: policy+value over tree moves trained on own successes vs. plain enumeration with the same node budget. Pass = solves more intents/time than enumeration on HELD-OUT intents.
- F3 CONCEPT LIBRARY: does learned reuse shorten programs and raise solve rate on later intents (curriculum effect)?
- F4 TRANSFER: held-out REAL functions (night2/a pool, one text input) as intents, 20 examples: solver vs night2/b memory baseline (27-31%). This is the only test that matters for the owner's goal.
Order: F1, F2, F3, then F4. Stop at the first clean FAIL and report.
