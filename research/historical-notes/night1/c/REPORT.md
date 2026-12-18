# night1/c: wild ideas, other kinds of computing (2026-12-06)

ALL IDEAS ARE PROPOSALS. Not the owner's design.

## Short answer
No breakthrough. Both tests FAILED their pass lines. Both core assumptions are wrong or far too weak on our real data.

## 8 wild ideas

### 1. Clamp and settle (tested: test A)
How: no code written first. A failing test runs. We force one true/false value inside the running program until the test goes green.
That marks the place and the wanted behaviour. Code is "crystallised" afterwards from the wanted values.
Why it may be impossible: many bugs need new code, not a different yes/no. A forced value can fool a weak test.
Exists? YES. "Predicate switching", Nopol, angelic debugging. Not new. Only our measurement on our bugs is new.

### 2. Shape crystals (tested: test B)
How: 1980s inline-cache trick for migration. Split each function by the shape of its inputs. Inside one shape, types are fixed, so Rust is easy.
Why it may be impossible: real calls may have endless shapes; types may also change inside a function.
Exists? Mostly YES in fast JavaScript engines (type specialisation from run profiles). I found nothing using it to migrate into proven Rust (one search only).

### 3. World memory of behaviour (not tested)
How: every function ever seen is stored under its outputs on fixed probe inputs, not under its text. To write code: say what must come out, look it up, prove it.
Many libraries doing "almost the same" vote on what was intended; the odd one out is a likely bug. Nothing is written twice.
Why it may be impossible: most real functions are one of a kind; near twins differ on purpose; probes only work for matching input types.
Exists? PARTLY. Search by input/output exists (SearchRepair and others). Crowd voting as intent source: not found in one search.

### 4. Cooling the program like a magnet (not tested)
How: turn "new code = old code on all inputs" into millions of tiny yes/no spins. Let a noisy bit-flipping process settle. No gradient weights. Bit tricks make flips very cheap.
Why it may be impossible: working programs are a very thin set (our toy result: change 1 of 256 numbers, 99.995% unbuildable). Random settling gets lost.
Exists? PARTLY. STOKE does random-walk superoptimisation; SAT-based synthesis exists; Ising chips exist. I found no Ising-chip program synthesis (one search).

### 5. Hologram repo (not tested)
How: whole project as one long random-bit vector. "What breaks if I change X" is one XOR. Bug fixes stored as differences and applied by analogy.
Why it may be impossible: fixed vectors fill up. Our own zoom test: blurry vectors alone find 31-87%, sharp exact ones 100%. j1 showed copied fix shapes reach only 8%.
Exists? Hyperdimensional computing exists (also for small puzzle program synthesis). Not found for repairing real code (one search).

### 6. 64 universes per machine word (not tested)
How: run 64 candidate programs at once, one per bit; they split only when they differ. Millions of guesses for the price of a few runs.
Why it may be impossible: JavaScript objects, strings and calls do not pack into bits; it only speeds guessing, it does not know what to guess.
Exists? YES in related forms (mutant schemata, split-stream and variational execution; from memory, my search did not confirm the last two).

### 7. Proof soil (not tested)
How: every solved proof goal is stored under its bare shape (names removed). Each migration makes the next one faster and proves more. Never prove twice.
Why it may be impossible: goals from new code may almost never repeat exactly.
Exists? PARTLY. Solver-result reuse under renaming exists (Cache-a-lot and others); lemma mining exists. No persistent cross-project store with measured growth found (one search).

### 8. Law pressure (not tested)
How: from recorded calls, mine laws ("output never longer than input"). Laws are walls. Code grows like a crystal into the only shape that fits all walls. Intent = surviving laws.
Why it may be impossible: laws are far too weak to pin one program (our wish-format test lost 8-16% on rare inputs).
Exists? YES in parts (Daikon invariants, property-based synthesis).

## Test A: Clamp and settle -> FAIL
Real bugs from j1. The files the real fix changed were given to the test (extra help). Forced `if` and `?:` conditions to true, false, or flipped; at most 60 tries per bug. No code written.
Run 2 (the valid run): 47 bugs set up fresh (46 counted; 1 dropped because the real fix failed when run again), 1,962 tries, 45 minute box.
In each counted bug the real fix passed and the broken code failed in the same setup.

| line | needed | got | verdict |
|---|---|---|---|
| A1 bugs with at least one passing clamp | >= 25% | 2 of 46 (4%) | FAIL |
| A2 hit rate in fixed functions vs elsewhere (control) | >= 3x | 2 of 489 vs 1 of 1473 (6x) | number met, but 3 hits in total mean nothing |

Hand look at all 3 passing tries (2 bugs): 0 are real fixes.
- express@68290ee87a (2 tries): switches off the shortcut for the "/" route. Real fix handles a missing path.
- html-encoding-sniffer@28f680f5c3: switches off comment skipping completely. Real fix repairs short comments.

Conclusion: forcing one existing yes/no almost never repairs our real bugs, and when the test goes green it is cheating. Do not build this.
Limits: only `if` and `?:`; one clamp at a time, same value every time it runs; bugs with slow tests left out; sample of 47.

Run 1 is VOID: the folder j1/envs (and j1/npmcache) disappeared while it ran. As far as I can tell my scripts did not do it
(they delete only their own work folders); who did is not confirmed (guess: cleanup after j1). Anyone who wants to rerun j1 must rebuild those folders.

## Test B: Shape crystals -> FAIL
Pass lines in PASS_LINES.md, written before the run.
Population: all 92 functions that are untyped today; each had at least one type clash. 66,217 recorded calls replayed (817 differ from the recording, 1.2%).

| line | needed | got | verdict |
|---|---|---|---|
| B1 clashes gone with <= 8 input shapes | >= 60% | 0 of 92 (0%) | FAIL |
| B2 control (shuffled groups) | <= 1/3 of B1 | 0 | no meaning (both 0) |
| B3 unseen calls covered | >= 95% | nothing to measure | FAIL |

- With any number of shapes the clashes vanish for 39 of 92, but that needs 15 to 700+ shapes. That is a table of cases, not a type. No shuffled control was run for this number, so it shows nothing.
- Looked at examples: real mixed lists (empty list vs list of text), values that change type inside the function (var opts: number / object), any-shaped objects.
- Flaw in my test: the recorded calls include trap inputs of every kind. Checked after the result (NOT a pass line): without trap and throwing calls: 4 of 82, and 2 of those 4 (leb128 write) replay wrongly in my loader, so do not count them. Still far from 60%.
- Conclusion: splitting by input shape does not remove the typing wall. Do not build this.

## Rules kept
CPU: one job at a time at Idle priority. No money, GPU, other machines, Ilvera OS. e2e/ and the Lean kernel not changed.
Mined repo code ran only through j1/judge.py (Node permission sandbox, files using child_process skipped).
The 20 bench libraries ran in node as the project's own recorder does.

## Files (night1/c/)
PASS_LINES.md, sites.js, clamp2.py (valid run), clamp2.jsonl, clamp2.log, clamp.py + clamp_run1_void.* + posctl.* (void run and the check that exposed it), shapes.mjs, shapes.json, shapes.log, shapes_posthoc.* (after-the-fact check)

## Sources (web check)
- https://arxiv.org/abs/1811.04211 (Nopol, forcing conditions)
- https://alexandria.ucsb.edu/downloads/41687h77v and https://cfallin.org/blog/2024/08/27/aot-js/ (ahead-of-time JavaScript, profiles)
- https://arxiv.org/pdf/2503.23145v2 (input/output synthesis with differential oracle; nearest hit for idea 3)
- https://arxiv.org/pdf/2204.00276 (Ising machines)
- https://arxiv.org/html/2511.08747v1 (hyperdimensional program synthesis on puzzles)
- https://arxiv.org/pdf/2504.07642 (Cache-a-lot, solver result reuse)

## What I would try next (proposal, untested)
Idea 7 (proof soil) is the cheapest to check: count how many proof goals from pv4 runs repeat after names are removed, across libraries.
Idea 3 (world memory) is the wildest one still open.
