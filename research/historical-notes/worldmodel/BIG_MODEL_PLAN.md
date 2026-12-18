# The big model: what it is, and how big each test is

Plain words. Everything marked PROPOSAL is not tested. Numbers marked ESTIMATE are my arithmetic, prices not checked.

## What you described, in my words

A model that takes text (a wish, a project, a bug report) and knows what the project does, what good engineering looks like (networks, hardware, cloud), and how changes are usually made. It thinks in one core, not in the syntax of one language. Syntax comes last: read it on the way in, print it on the way out. It must cover every way a language can say something, without us writing a checking rule for each way.

I think this is right. It is the compiler idea (many languages in, one core, many languages out), with a learned middle.

## The picture: four parts

| Part | What it is | Learned? | Proven? |
|---|---|---|---|
| **Reader** | Reads text, code, history, docs. Holds world knowledge. | Yes, a big pretrained text model (PROPOSAL: start from an open one) | No. Cannot be |
| **Mover** | Reads the project at a rough level, zooms into one part, proposes moves on the core object | Yes, the new part we train | No (untrusted, as today) |
| **Judges** | The kernel (core meaning), the real language runtime (tests, differential), real tools (type checker, linter, security scanner, speed tests) | No. Existing tools | Kernel: yes. Others: tested only |
| **Printers** | Core to each language's syntax | Deterministic; learned only for style | Tested against the real runtime |

The kernel and the "only correct moves are possible" idea stay as they are.

## "Many ways to say the same thing, no rule per construct"

Three ideas, all PROPOSAL until tested:

1. **The judge is the real language, not our rules.** Run the old code and the new code on many inputs, compare. We write one judge per language (it already exists: node, python, ...), not one per construct. The model learns the many ways to say a thing from examples. Cost: for real languages the proof is tests, not a proof.
2. **Sealed boxes.** If the core cannot say something yet (a library call, an odd feature), keep that piece as it is, as text, with a label: what it reads, what it writes. The mover works around it. The real runtime checks the whole. The core only grows by GENERAL pieces (functions, data shapes, effects on the outside world), never one rule per construct. Test: change code around a sealed box, the box stays byte-identical, tests pass.
3. **Many to one.** Many surface forms map to one core object. The model learns this by seeing the same behaviour written many ways (checked by the judge). Test: two spellings of one function give the same core object, or are checked equal.

## Where each kind of knowledge comes from, and what checks it

| Knowledge | Source | Checked by |
|---|---|---|
| What the code does | Code + tests + judge | Judge (strong) |
| How changes are made (migrations, features, fixes) | Real commit history: before, after, message, tests | Tests of that commit |
| Quality and best practice | Reviews, linters, benchmarks, CI results | Real tools; written as WISHES that can be measured |
| Networks, hardware, cloud | Docs, papers, configs, incident reports | Only by the outside-world part of the wish (a declared limit, a test, a simulator). Otherwise it can only help to propose |
| Words to meaning | Text + task pairs | Ask when unsure (BN1) |

Honest: world knowledge cannot be proven. It makes the proposals better. The checks make the result safe.

## Learning in order (core first, syntax last)

- **A. Core from one language.** Done for numbers/booleans in TypeScript. Grow: strings, records, calls, optional parameters (the order from the real-commit count).
- **B. Core from more languages.** Second language (my suggestion: Python). Test whether the core is shared: trained on language 1, how little data does language 2 need?
- **C. Learn from the judge, not from a hand-written teacher.** The model proposes, the judge checks, passing answers become training data (R2).
- **D. Changes and knowledge.** Real change history, docs, quality tools.
- **E. Syntax last.** Printers for each language; learned style only.

## How knowledge is held when the model is not a text model (added after your question)

Text is the DOOR (people write wishes in words, docs are written in words) and the SOURCE we learn from. It is not where the working knowledge lives. Five kinds of memory, none of them text. All PROPOSAL until tested.

| Memory | What it is | Why not text |
|---|---|---|
| Code | The object, with zoom levels (we have this) | Exact, checkable, small |
| History | A change stored as: rough picture before, the wish, the moves, did it pass | A commit message is text; the change itself is moves. Moves are short and exact |
| World (networks, hardware, cloud) | Contracts: what a thing promises and its limits ("a network can drop messages", "a write may be lost"). Same shape as the wishes, at several zoom levels | Checkable by simulator or real tool; can be updated without retraining |
| Rough views | At every zoom level, each part has a short vector summarising what is below it. The model sees the whole project as rough vectors and only the open part sharply | This is the blurring: one project, many sharpness levels, small cost |
| Skills | The billions of numbers: reading a wish, choosing moves, taste for quality | Skills are patterns, not single facts |

Rule: specific facts live in the store (updatable, checkable, shown with their source). The billions of numbers hold skills and general patterns. Today's LLMs mix both inside the weights; that is why they cannot be corrected or checked.

Flow: words -> reader (text to wish, ask if unsure) -> memory lookup (the right parts, past changes, contracts) -> mover (plan with holes, then fill parts in parallel with their local view) -> judges -> printers.

Where the world knowledge comes from today: text. Two ways in, and I'd test both:
1. Start from an existing text model as the reader. Fast; its knowledge stays fuzzy inside its weights and cannot be checked.
2. Read documents once into the contract store, each with its source, checked where a tool can check it. Slower; correctable.

Test (step 2d): the same tasks with the store and without it. Pass: with the store is better, or equal at lower cost. If not, the store is not worth it.

Open: nobody has shown that this works at billion scale. We build the small version first (step 2) and measure.

## The test ladder (rent GPUs only from step 2)

Compute rule of thumb: 6 x parameters x tokens = FLOPs. A modern GPU does about 4e14 per second in practice (ESTIMATE).

| Step | Size | Data | Compute (ESTIMATE) | Question | Pass line |
|---|---|---|---|---|---|
| 1. Here | 0.2 million | synthetic + real | CPU, hours | Does the move idea work? | Done: 95% held-out, 5% real coverage |
| 2. One GPU | 5, 20, 50 million (three sizes) | core data from 2 languages, checked | 2-3 GPU-hours per run, a day for the ladder | **(a)** Does per-move error fall with size and stay the same for short and long? **(b)** Does language 2 need much less data after language 1? **(c)** Do sealed boxes work? | (a) error halves per 4x size, same at 8 and 96 moves. (b) same accuracy with a third of the data. (c) box unchanged, tests pass |
| 3. A few GPUs | about 1 billion, open text model as reader | real commits from many repos | about 200 GPU-hours (ESTIMATE) | Real tasks: migration, feature, bug fix | Set AFTER step 2, written down BEFORE the run |

## What must exist before step 2 (I can build it here)

1. Core language grown to cover the top real blockers (strings, records, calls, optional parameters).
2. A second language front end and its judge.
3. Data from real repos (history, tests), license checked.
4. The part-wise proposing and the local view (R1, Z2), so size does not hurt.
5. Propose-check-keep loop (R2).

## Open risks

- The core may not be shared across languages. Step 2(b) tests exactly this. If it fails we learn it cheaply.
- Sealed boxes may leak: the label (reads/writes) could be wrong. The judge catches it by tests only.
- Tests miss things. Only the part of the meaning inside the kernel is proven.
- Training data licenses and quality need checking before step 3.
- An existing text model as reader is a PROPOSAL; which model and what license is not decided.
