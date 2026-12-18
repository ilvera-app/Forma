time: 2026-11-24T07:38:28.850Z
source: agent-ac333a847c98f6457.jsonl
(helper output, saved verbatim; not owner text)

# R2: widen READ (classes, callbacks, closures, any/union types) -> concept graphs (2026-11-24)
(Written by a helper agent; main saves as model/real2/REPORT.md. Numbers are from out/stats2.json and work/build2.log; the build ran with TZ=UTC. I read 3 examples, 10 random statements and 10 random skips by eye.)

## Summary
1. R2 re-reads only what R1 had to skip. The 1,022 R1-kept functions are not redone; their graphs are merged in unchanged.
2. +873 new concept graphs: 831 functions + 42 classes. The 42 classes also hold 117 method sub-concepts. That is 990 new concepts, and the pass line was >= +600.
3. New graphs by kind: callback 191, closure 190, any/union-typed (shape) 290, other with an R1 reason lifted 78, objects or closures with state 82 (these 82 are among the 831 functions), classes 42.
4. Statements in the new graphs: 6,899, of which 5,896 are non-trivial (not just "never fails" or "result is a ...").
5. Refuted on the second fresh set (new seed, black boxes re-loaded): 27 of 6,926 checked = 0.39% (functions 26/5,376; method-callback views 0/336; state statements 1/1,214). The pass line was <= 1%. Refuted statements are dropped. A first fresh set earlier dropped 20 more.
6. Every table replays exactly: 0 mismatches over 9,128 table cases and steps. This includes callback traces and call sequences on classes.
7. Train/held-out split by file, same rule as R1: 728 / 145 new graphs; merged 1,535 / 360 graphs. 0 files are in both.
8. Every skip has a reason. The rows add up: functions 3,643 = 1,022 R1-kept + 831 kept + 1,790 skipped; classes 122 = 42 + 80; instance methods 428 = 117 + 311.
9. New statement kinds: state statements over call sequences, `rejects` (the type of an any/union input, found by probing), callback statements over call traces, and `seqtable`. All are documented in GRAPH_FORMAT2.md, and the graph files validate (0 problems).
10. Limits: statements are tested, not proven. The cut of state, callback and closure concepts is open: the core set has no idea for them, so none of the new concepts is realised.

## What was built (all black-box, repo code only RUN)
- A class is a STATE CONCEPT.
  - The reader builds an instance with aimed constructor arguments and drives it with random call sequences.
  - Arguments are reused, so keys collide and "get after set" really happens.
  - After every call it records the answer, the callback events, and what the observers report. Observers are data fields, getters and pure zero-argument methods; a method counts as an observer only if calling it twice gives the same answer and changes nothing the others report.
  - Each method is a sub-concept with the instance state as an input.
- Callbacks: a function-valued input is a recording stub with a chosen answer (always true, always false, first argument, opposite, answers in turn, throws, ...). Behaviour = result + ordered calls (callback, arguments, answer).
- Closures: the factory plus the returned function are read as ONE curried table (factory inputs, then inner inputs). If the returned function keeps state (like `once`), it becomes a state concept with one method `call`. A factory that returns an object with methods also becomes a state concept.
- any/union types: the reader tries about 26 argument shapes and keeps the ones that do not throw. They are written into the scope as a union, plus a `rejects` statement ("any other shape makes it fail").
- Library classes passed as arguments (zod `Class` parameters) get a generic stand-in class. This turned about 100 zod `_xxx` factory functions into readable concepts.
- Two link fixes in the extractor: namespace imports (`util.foo`) and classes with methods that have their own problems. A method with its own problem (async, I/O, clock) is left out, but the class stays.

## Tables
New kept, by kind:

| kind | graphs | statements | non-trivial |
|---|---|---|---|
| callback functions | 191 | 2,667 | 2,519 |
| closures (curried) | 190 | 1,659 | 1,440 |
| any/union-typed functions | 290 | 779 | 358 |
| other, R1 reason lifted | 78 | 245 | 115 |
| objects or closures with state (included in the 831 functions) | 82 | 931 | 851 |
| classes | 42 | 618 | 613 |
| method sub-concepts of the classes | 117 | 533 (also counted in the classes) | |

- Of the statements, 3,412 are callback statements and 406 are `rejects` statements.
- Second fresh set: refuted 27 of 6,926 = 0.39%.
- First fresh set: 20 refuted.
- Replay: 9,128 table cases and steps, 0 wrong.

Per repo (found excludes R1-kept):

| repo | found | kept | skipped | R1-kept |
|---|---|---|---|---|
| date-fns | 571 | 222 | 349 | 312 |
| ky | 102 | 18 | 84 | 19 |
| swr | 37 | 2 | 35 | 8 |
| trpc | 425 | 55 | 370 | 81 |
| zod | 1,103 | 289 | 814 | 62 |
| es-toolkit | 551 | 147 | 404 | 296 |
| remeda | 252 | 195 | 57 | 147 |
| radash | 54 | 27 | 27 | 40 |
| change-case | 22 | 3 | 19 | 3 |
| just | 54 | 32 | 22 | 54 |

How the old R1 skip reasons turned out:

| R1 skip reason | now kept | still skipped |
|---|---|---|
| callback | 258 | 136 |
| class-typed parameter | 296 | 169 |
| returns a function | 182 | 21 |
| uses a class | 17 | 138 |
| throws on every probe input (any/external type) | 50 | 126 |
| returns nothing | 3 | 114 |
| uses this | 0 | 330 |
| I/O, async, clock, external packages | 0 | all |

Top skip reasons (every one has a reason in out/functions2.jsonl):
- Functions (1,790):
  - uses `this` outside a class 332
  - returns nothing 173
  - I/O or `globalThis` 164
  - unknown identifier 133
  - no argument shape found (needs a real library object) 130
  - throws on every probed tuple 127
  - async 103
  - link problem 102
  - external package 75
  - async or I/O parameter type 74
  - rest parameter 65
- Classes (80):
  - classes or constants in the linked source depend on each other in a cycle 28 (zod v3 classes, 172 methods)
  - no usable public method 26
  - abstract 6
  - I/O 5
  - constructor takes an async or I/O type 5
  - every method call fails 4
- Methods (311): almost all follow their class.

## Examples in plain words
1. Class, es-toolkit `Queue` (graph c0 + 5 methods).
   - A new queue reports size = 0, and size is never negative.
   - `enqueue(x)` never fails and raises size by 1.
   - `dequeue()` lowers size by 1 when size is above 0, and never fails.
   - `peek` and `size` change nothing.
   - `enqueue` then `dequeue` brings size back to what it was.
   - The exact table is replayable call sequences, for example size, peek, enqueue(x), dequeue.
   - Limit: the items themselves are private, so "dequeue returns the first item enqueued" is not seen. `peek` is not used as an observer here.
2. Callback function, es-toolkit `flatMap`.
   - When the callback never throws, it is called once per item of the list.
   - It receives the items in order, exactly the list.
   - The result has one answer per item.
   - The result is the list of the callback answers. For callbacks that answer a plain value, length of result = length of input.
   - The table has cases like `[stub always "a", stub that throws, [-0,-28.5,59]]` giving `["a","a","a"]`, with the three recorded callback calls in order.
3. Closure, es-toolkit `negate(f)`.
   - The graph is curried: 1 input builds the function, 0 are given to it.
   - The result is a bool.
   - Calling the returned function calls the callback exactly once.
   - The table case "callback answers its first argument, no inner input" shows the callback event and the result.
   - Related: remeda `once(f)` is read as a state concept with one method `call`. It says "calling again with the same arguments gives the same answer" and "the callback is called at most 1 time in total".

By eye, 10 random statements looked right. One is weak: "after add(..), add on the same key returns what add returned", from the zod `registry`. The 10 random skips all had fitting reasons.

## Limits (honest)
- Tested, not proven.
- State statements see only what the observers show. Private state (`#fields`) is invisible unless a getter or pure method shows it.
- A statement that holds only for the sampled argument pools can still be wrong outside them. The 0.39% is measured on a new seed with the same pools.
- Callback views of methods are read on a fresh object plus 3 setup steps, not on all states.
- Some statements are redundant or trivial, such as "calling X twice = once" for pure methods and "never fails". 5,896 of 6,899 are counted non-trivial by the R1 text rule.
- No cuts: all new concepts are open (`cut:null`). The R1 lifter was not run on them.
- Not covered:
  - 332 functions using `this` outside a class (next lever)
  - the 28 zod v3 classes that need cyclic-dependency linking
  - async methods
  - I/O
  - parameters that need real library objects (typescript `Type`, `QueryClient`, zod schema instances)
- A function that makes an object counts as one state concept. Instances returned by methods are only described by their public fields.
- Time zone: build2.ts must run with `TZ=UTC`. Without it, 7 date-fns tables did not replay.

## Files (all in C:\Users\ilver\Desktop\AI\model\real2\)
- Docs and pass lines: PASS_LINES.md (written before the final runs), GRAPH_FORMAT2.md.
- Code:
  - extract2.js: static pass, classes, namespace fix
  - spec2.ts, mine2.ts: copies of the spec logic, extended with stubs, tagged values and new terms
  - w2.ts: value conversion, stubs, shape pool
  - fnbox.ts: function as black box, curried
  - state.ts: state concepts, runs, statements, evaluator
  - probe2.ts: worker for every kind
  - run2.ts: supervisor, 3 processes, kills a stuck worker, retries tame, then skips
  - build2.ts: second fresh check, graphs, merge, stats, validation
  - lift.js: copy, not used
- Data (out/):
  - real2_train.json, real2_heldout.json: R2 graphs only
  - merged_train.json, merged_heldout.json: R1 + R2 graphs
  - functions2.jsonl: one row per function, class and method, with status and reason
  - stats2.json
- Scratch: work/ (intermediate files, logs), t/ (small test helpers).

## Re-run
```
export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules
cd C:/Users/ilver/Desktop/AI/model/real2
node extract2.js            # about 20 s
node run2.ts                # about 7 min, 3 processes
TZ=UTC node --max-old-space-size=4000 build2.ts   # about 20 s
```
Run 1 (before the last fixes) and the final run both used the same code path. The final run is the one reported (1,393 records probed in 416 s). No leftover processes of mine are running.
