# SQ1 pass lines (written before any run, 2026-11-29)

What is checked: random call sequences (2-20 calls) over each library's public functions.
Arguments come from the recorded input pool (cp1/rec) and from outputs / changed arguments of earlier calls.
Each sequence runs on the JS original (pinned clock + random, fresh module load) and on our Rust crate
(e2e/out/<lib>/crate, copied to sq1/snap so pr3 changes do not move under us). Every step is compared.

PASS needs both:
1. NEW REAL DIFFERENCE: on the 20 e2e libraries, at least 1 difference that is real (checked by hand) and
   NOT already in the single-call lists (gc4 buggy set, gc5 real finds, e2e MIGRATION_REPORT bugs, and
   not already a failing single-call replay case). Either kind counts:
   (a) Rust port differs from JS (translator bug), or
   (b) the JS original breaks its own round-trip / idempotence across steps (candidate real bug, hand-judged).
2. NO FALSE DIFFERENCES: 100 sequences over PROVEN functions only give 0 differences that are false
   (a false difference = the checker says "differs" but by hand both sides agree, e.g. codec or harness error).

Honest counting rules:
- A difference whose shortest sequence shrinks to ONE call on a NEW input (made by an earlier step) is counted,
  but labelled "1-call after shrink". "Needs a sequence" only if it cannot be cut to one call.
- Sequences the Rust side cannot hold (bigint, sparse arrays, functions, wildcards) are skipped and counted.
- Nondeterministic JS steps (run twice with other clock/seed differ) are skipped and counted.
- Junk-input behaviour (outside documented use) is labelled junk, not real.
- leb128 has no Rust crate: only kind (b) is checked there.
