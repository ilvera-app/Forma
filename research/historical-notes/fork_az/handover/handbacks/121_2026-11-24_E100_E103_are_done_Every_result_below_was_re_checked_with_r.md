time: 2026-11-24T17:52:16.149Z
source: agent-a7596c7c6b25fff59.jsonl
(helper output, saved verbatim; not owner text)

E100-E103 are done. Every result below was re-checked with r8's JS-vs-Rust checker, with 0 mismatches. I stopped after about 1.5 h, not the full 2 h.

All work is in `model/innov/e100/`. It holds a changed copy of the r8 printer (`ts/print8.ts`, flags `E100=1 E101=1 E103=1`), its own copy of jsrt, `stats.py`, and `e102/rm_clone.py`. Output crates are in `work_*/`. Nothing outside `e100/` was edited except new lines appended to `model/innov/LOG.md`. I stayed at one process at a time with 2 threads, and sent "main" a message after each experiment.

New LOG lines (E100, E101, E102, E103):

- **E100 (borrowed types).** Non-Copy params are now printed as `&Text`, `&[T]` or `&Rec`. Calls pass `&x` instead of `x.clone()`.
  - On m16c, borrowed params went from 0.5% to 80.7% of functions (real crates 0.34-1.0). Clones per function went from 0.671 to 0.265.
  - 644 of 644 functions compile, and there are 0 mismatches on 4,131,614 cases.
  - Option, Result and generics are not done. The core graph only has num/bool/str/list/rec sorts, so there is nothing to print them from. They need new sorts.
  - `&str` is not possible either: the strings are UTF-16 `Text`, so they print as `&Text`.
- **E101 (placement).** A function with exactly one caller becomes a private helper in its caller's module. Everything else is grouped by (first-param sort, result sort), at most 20 per module.
  - Files went from 132 to 43. Median functions per file went from 4 to 14 (real crates 2-11). Median lines per file went from 23 to 74 (real crates 63-967).
  - The cost is names. Collisions (`_2`, `_3`) rise in the bigger files, and the generic-name share goes from 0.38 to 0.63.
  - The single-caller rule changed little here, because the old call-component grouping already kept helpers with their callers.
- **E102 (compiler-guided clone removal).** One `.clone()` at a time, kept only if `cargo check` passes with `-D warnings`. It took about 2 minutes.
  - Clones went from 172 to 131 (41 removed). Per function that is 0.265 to 0.202 (r8 original 0.671).
  - The remaining clones are mostly real copies like `vec![x.clone()]`.
- **E103 (methods in `impl` blocks, plus everything together).** A function whose first param is a record becomes `&self` in one `impl RecX` block.
  - End result on m16c: files 132 to 40, median functions per file 4 to 15, median lines per file 23 to 84, clones per function 0.671 to 0.202.
  - Clippy passes with 7 allowed lints from degenerate programs (r8 had 6).
  - real1 also passes, with 0 mismatches on 949,539 cases.
  - r6 shows the same 258 mismatches as before, from the known-wrong `unescape`. The checker still catches it.
  - Impl blocks per file only went from 0.015 to 0.075 (real crates 2-21). The toy graphs have just two record shapes, so the gain barely shows.
  - I dropped the idea of merging duplicate function bodies. Only 15 of 644 functions are identical after renaming variables.

Top 3:
1. **E100 + E102 (borrow by sort, then compiler-guided clone removal)** is the only exact, mechanical, proven gain. It closes the `&` gap and cuts clones per function by 70%, with no rewrite risk.
2. **E101 (placement by sort pair, helpers private)** makes module size look like real crates, and each module has a readable reason. It also shows that names are the next gap: placement cannot fix them.
3. **E103 (methods in `impl`)** is a real idiom, but it needs richer type structure in the concept graph to show up.

Still open, and all need graph or model changes, not printer tricks:
- Option, Result and generics need new sorts in the concept graph: a lookup that can miss, a failure, a type-agnostic list op.
- Names need to come from meaning, not from the printer.
- Record types need to exist in the concept graph.

Clippy was not re-run on E100 and E101 alone, only on the final combined result.
