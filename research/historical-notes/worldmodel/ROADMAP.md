# From what we have to a big model: what is still missing

Plain words. Numbers are measured unless it says "estimate".

## Your goals, one by one

| Goal | What we have | What is missing | Test that must pass |
|---|---|---|---|
| **Billions of things in one object, fast** | One move is checked in about 1 microsecond. Changing one part of 1,024 costs 0.33-0.57 microseconds, against 62 milliseconds to recheck everything (proven locality). | Tested only up to 1,024 parts. Today the cost grows with size because parts are searched one by one (2 microseconds at 16 parts, 26 at 1,024). Needs a compact, indexed store (about tens of bytes per part), proven to behave like the simple one. | Time per move stays flat while the object grows 10,000x (10^7 parts fit in this machine's 7 GB; beyond that needs many machines, not tested) |
| **The whole project as one object** | Object, frames (what a part may touch), the outside world. | Never built from a real project, only single functions. Needs a layer for modules, names, types, who calls whom, shared pieces stored once. | A real small repo loaded as one object, one part changed, everything else provably unchanged |
| **Vague, then more specific (zoom)** | Zoom in and zoom out are proven: a plan with holes, each hole filled alone, the rest unchanged. | The model must PROPOSE plans. Today it proposes the whole answer move by move, and it gets worse with size (99.8% right at 8 moves, 93% at 32, 67% at 64, 37% at 96). Vague wishes ("any of these is fine") are statements only. Words to wish is not built and not measured. | Parts of at most 16 moves, each checked and retried alone: big functions as accurate as small ones |
| **A whole use case in one go** | Filling separate parts at the same time is proven (no part touches another). The batched model runs 4 microseconds per move. | A planner that splits a use case into parts, fills them in parallel, checks each part, and agrees the interfaces between parts. | A use case of about 10 functions, from words, every part checked, assembled, runs |

## What it takes to be LLM-sized

- **Model size.** Ours: 0.22 million numbers, 2 hours on 2 cores. A big one needs GPUs. None here. This part must come from outside.
- **Data.** Our advantage: unlimited CHECKED data. The model proposes, the checker judges, passing answers become training data. Needs a fast judge (kernel: about 1 microsecond per step) and, for real languages, the real language runtime as judge. Not yet tested without a hand-written teacher.
- **Cost per move.** A 1-billion-number model is about 5,000x more math per move than ours, so about 20 milliseconds per move on this CPU (estimate). Billions of moves with a big model on every move is impossible. So two tiers: a small fast model for routine moves, a big model only for planning and for rejected parts. Evidence: the small model needed 1.02 tries per function on held-out functions.
- **Context.** A project does not fit in a model's view. The model must see only the open part and its frame (what it may touch). Then the cost per move does not depend on project size. Not built. Can be tested now on the number slice.

## Two tests that decide everything (added after your message)

- **Flat accuracy.** From 8 moves to 10,000 moves the share of right answers must not fall. Today one unchecked run falls from 99.8% to 37% at 96 moves. Cause: errors add up with no check in between. Fix: short parts, checked one by one; the model sees the project rough and the open part sharp.
- **Real tasks (first measurement).** In 2,792 real commits of 5 repos (1,109 change code), our number slice can express 8 of 7,903 changed functions (0.1%). What blocks most: strings (639), generic and date types (about 900), optional and destructured parameters (about 1,270), object literals (481), calls (281). So the core language must grow in that order. Migrations, feature implementations and bug fixes from the history of real open-source repos, each with its tests (ledger Z8). The answer must pass the tests. Honest limit: tests can miss a wrong answer; only the part of the meaning that is inside the kernel is proven.

## The order (each step has a test; do not go on if it fails)

1. **Scale the core.** Compact indexed store plus kernel, 10^6 then 10^7 parts. Flat time per move. MEASURED: a local change is flat (0.3 to 0.9 microseconds up to 262,144 parts). The full check was quadratic (5 seconds at 8,192 parts); fixed with indexed tables and proven equal: 262,144 parts in 2.6 seconds. Memory is 1.3 KB per part, so about 1 million parts fit here, not 10 million. Left: smaller layout, derived parent wishes.
2. **Local view for the model.** Model sees the part and its frame only. Same accuracy as the whole view.
3. **Parts, not whole** (ledger R1).
4. **Learn from the checker** (R2). No hand-written teacher.
5. **A general core language** with learned front ends, so coverage grows without writing rules per construct. Today: 2.13% of real functions; the data-ordered ladder reaches 21% after 14 hand-built steps. This is the biggest open question.
6. **Planner from words** (BN1), parallel fill, joining. First small use case.
7. **Scale the training** on GPUs.

## What I can do here and what needs outside

- Here (2 cores, 7 GB): steps 1 to 4, and a small version of 6.
- Outside: step 7, and any object above about 10^7 parts.

## Honest risks

- Step 5 is a research question. Nothing measured says one small core language covers real languages.
- Words to meaning is contained (ask, safe wish), not solved.
- Perfect only where the language meaning is inside the kernel. For real number code (doubles) the checker is tests: 1 wrong accepted of 400 big functions, 0 of 1,580 others.
