# The architecture, final shape

Written 2026-11-22. Every claim below points at a file. Rebuild and re-check everything with one command:
`python3 audit.py` (about 40 seconds). Last run: `audit_run1.txt`, 23 items PASS, 0 FAIL.

## 1. What it is, in plain words

You give it text. It does not write text back. It builds an **object**: a tree of *wishes* ("what this part must do")
with code at the leaves. The AI can only change the object by **moves**. A small **checker** looks at every move.
A wrong move is refused, so an invalid object cannot exist. At the very end a **printer** turns the object into
the code of any language. Syntax is last, so syntax cannot be wrong.

## 2. The six parts

| Part | Job | Trusted? | Where |
|---|---|---|---|
| OBJECT | wish tree, code at leaves, holes for zoomed-out parts | no (always valid by construction) | Plan3, DPlan3, Obj3 |
| KERNEL | decides one rewrite step, generic over any language | **yes, 255 lines, byte-identical for every language** (sha256 a109d069...) | Kernel.lean |
| PROPOSER | suggests moves (a lifter, a learned model, random) | no. A bad one costs time, never correctness | Bench6 attacks it |
| PRINTER | object to text in the target language | no. Checked by DIFF tests | slice/print.js |
| INTENT | words to wish, with questions; the outside world is part of the wish | no | Intent3, Slots3, Outside3 |
| FRAME | step limit, honest "can't", undo | no | Obj3, Cost3 |

## 3. What is PROVEN (Lean, no unfinished proofs, only the 3 standard axioms, and tests that must fail do fail)

About 3,300 lines of proof, 197 theorems, 222 checked axiom prints, 95 must-fail controls.

| Claim | Plain meaning | Evidence |
|---|---|---|
| Every reachable object is valid | the AI cannot make an invalid object | Obj3: reach_valid, move_valid |
| Races impossible | two parts at the same time must touch different cells; proven that a move without this check CAN break a program, and a move without the kernel proof CAN too | World3, Bridge3, CheckObj3 |
| Same wish gives same behavior | any accepted object, any order of the parts: the same result | World3, Obj3: same_behavior, every_run_same |
| No infinite run, step limit | every run ends; every run has at most mu(c) steps, whatever the schedule | World3, Cost3 |
| Secrets cannot leak | if the check says yes, two starts that differ only in the secret give the same output in every run, including leaks through choices | Sec3, InstSec |
| Zoom | an edit at one place needs only that place's own check, the same wish, and no extra cells; the last two are each shown necessary by a counterexample | Plan3 (+ CheckPlan3) |
| Zoom checks run inside | the same checks as yes/no code; proven to mean what the statement says; weakened copies accept false parents | DPlan3, InstPlanD, CheckDPlan3 |
| Undo/redo | the exact earlier valid object returns | Obj3: undo_step, redo_undo_step |
| Fuel and "can't" | out of time is never called impossible; built only if valid, for ANY proposer | Obj3: search_built_valid |
| Outside world, loose wishes, slots | moves keep a session with the outside world valid | Obj3, Loose3, Outside3, Slots3 |
| Adding a language changes nothing below it | 2 languages (8-bit numbers; lists, loops, closures) run through the whole base unchanged, a third (integers) through the kernel; kernel byte-identical | Inst8, InstL, Arith |
| Parallel beyond separate data | a sum done as two halves at once equals one-by-one; a shared total is refused for any certificate | InstPar |

## 4. What is TESTED (rerunnable, with tests meant to fail)

| Claim | Numbers | Evidence |
|---|---|---|
| Hostile proposers get nothing wrong through | 235,100 attacks on the compiled code, both languages: 0 accepted-but-different | Bench6 |
| Real code, rewritten, behaves identically | 180 real functions, 366,027 inputs, 3 targets (C, Python, JS): 0 mismatches. Test strength: 494 of 495 deliberate breaks caught, the last gives the same answers | slice/ |
| Every real function accounted for | 8,435 functions: 180 lifted, 8,255 "can't" each with a reason, none without | slice/coverage_all.js |
| New rule admitted safely | true rule in 0.7 s (Lean) / 1.8 s (with native build), false rule refused, kernel unchanged | ArithX |
| Move speed, one core | 70 ns per statement (numbers), 200 ns (lists); a change in a 100,000-statement program checked in 7 to 20 ms | Bench4 |
| Zoom speed | one zoom-in in a 1,024-part plan: 0.6 microseconds, checking the whole plan again: 62 ms (about 100,000x) | Bench5 |
| Cores | 2 processes: 2.0x (machine has 2 cores) | Q1 |

## 5. Speed against an LLM (the assumption is stated, not measured)

LLM speed is assumed: 30 / 100 / 300 tokens per second. These are not measurements of any model.

| What | Ratio |
|---|---|
| Translation stage only (lift + print), the 180 functions | 1,240x / 3,730x / 12,400x (at 300 / 100 / 30 tokens/s) |
| The same slice including TypeScript parsing of 179 whole files | 24x / 72x / 280x |
| Projection for a whole repo if every construct were liftable | 3,000x to 7,000x (300 tok/s), 9,600x to 21,600x (100 tok/s) |

**The 10,000x goal is not reached end to end on the slice.** It is reachable for translation when the proposer is a lifter.
For writing new code from words, a learned model at 1 ms per move gives about 70x, not 10,000x.

## 6. What is NOT claimed (each one is a limit, none is hidden)

1. **What you meant** (BN1). Words are not math. The design asks questions and uses the safe wish, but the choice of readings is an assumption.
2. **That our model of a language is the real language** (BN2). Tested with differential runs against real node, never proven. For real numbers (IEEE doubles) Lean cannot reason, so they are tested only.
3. **How good or fast a learned proposer is** (BN3). First learned proposer built and MEASURED (section 8). Not perfect; the checker is tests, not proof, for real-language numbers.
4. **Coverage today is 2.13%** of real functions (numbers and true/false only). Real code is objects, strings, function values, outer variables.
   The data-ordered next steps (slice/ladder.js) reach only 21% after 14 additions. A whole-repo rewrite needs a long ladder. Each step is work, not research (Lst cost 420 proof lines + 90 example lines, 2.7 s to check).
   The benchmark itself (rewrite a whole repo) is **not demonstrated**.
5. **Loose wishes and splits that are not "cell = term / nothing else changes"** are statements (Plan3), not yes/no code. At run time the answer is "can't"; they go through the admission step (below) like a new rule.
6. **New rules are admitted in a separate build step**, not inside the running AI (proofs are erased at run time).
7. **Wall-clock time on many cores** is not claimed (only total steps). Only 2 cores were available.
8. **Loops with a data-dependent exit and no bound** are a visible "can't", never guessed. Loops over finite data are built in.
9. **What you must trust:** Lean's own proof checker; the meaning definitions in Kernel and World3 (about 850 lines: if they say the wrong thing, the proofs prove the wrong thing); Lean's code generator (the compiled code is the proven code; Bench6 attacks the compiled code as a check).
10. **The LLM speed numbers are assumptions.**

## 7. What to build next (in order)

1. Pick the benchmark language and repo. This decides how long the ladder is (section 6, point 4).
2. Climb the ladder in the data's order. Each rung is a new theory file; the kernel stays byte-identical. Differential-test each rung against the real language.
3. Make the lifter the first proposer (mechanical, fast). Keep the learned proposer for what the lifter cannot do, and measure its speed against the budget in the ledger row Q7.
4. Index the wishes (lists searched linearly make big nodes slow: 26 microseconds per refinement at 1,024 parts versus 2 at 16). An engineering fix, not a design change.

## 8. The first learned proposer, measured (ledger rows M1 to M3; model/ and c/)

A small model (0.22 million numbers) reads source text of a function over numbers and true/false and outputs MOVES, never text. It fills the object one hole at a time and can only pick moves that fit the hole (the legality mask). Every output is replayed through a separate legality machine, then run against the original code.

| What | Measured |
|---|---|
| Real functions (180, tiny) | 179 right (99.4%). Node bit-exact check, 366,027 cases: 1 function differs |
| Real-style changed copies of the real functions (343, never seen) | 94.5% same object, 95.6% same behaviour |
| Held-out made-up functions never seen in training (4,101) | 97.9% same object, 99.0% same behaviour |
| Bigger made-up functions (depth 5-6, mostly 30-90 moves) | 66% same object, 80% same behaviour of those that fit; 43% of all 3,000 |
| With 8 candidates + checking + "can't" | held-out 99.5% accepted right, 0.5% can't, 0 wrong; big 87% right, 13% can't, 1 wrong of 400 |
| Speed, one core, fast C | 66 microseconds per real function one at a time; batched 46; decoder alone 4.1 microseconds per move (budget 7); 13 all-in |
| Learning | 4.3 steps per second on 2 cores; 2 hours of training in total for these numbers. No GPU here |

What this does NOT show: perfection (tests cannot prove two programs equal; the one wrong answer accepted among 1,580 held-out functions got through 100,000 test inputs of the first check), anything beyond numbers and true/false, new code from words, a whole repo.
The checker by tests costs more time than the proposer (about 3 ms against 0.07 ms per function): with test-based checking the end-to-end gain is limited by the checker. Kernel checking (Lean languages) does not have this limit.
