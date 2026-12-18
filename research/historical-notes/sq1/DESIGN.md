# SQ1 design (proposal, not built): call-sequence checker JS vs Rust
Why: real bugs hide in sequences/state (owner); our replay checks one call at a time.
Reuse: e2e/js/replay.mjs (replaySrc1 / replayTy1 run a Rust exe on recorded cases), cp1 codec + pins.
Plan:
1. Generator: random sequences of 2-20 calls over a library's public API, arguments drawn from the recorded input pool + outputs of earlier calls (so state flows: encode->decode, parse->stringify, neighbor->neighbor).
2. Run each sequence on the JS original (recorder, pinned), save {sequence, outputs, after-states}.
3. Run the same sequence on the Rust crate (one exe, sequence on stdin), diff every step with diffCase.
4. Shrink a failing sequence to the shortest one (fast-check style). Each kept failure = a replayable test.
5. Label each difference: Rust port wrong (fix translator) vs JS original does something odd (candidate real bug, judged by hand at first).
Pass line idea: on the 20 e2e libs, >= 1 new real difference not found by single-call replay, and 0 false differences on 100 sequences of proven functions.
Also use it as a REAL-BUG source: sequences where JS breaks its own round-trip/idempotence across steps.
Cost: CPU light (node + small exe), one process, Idle.
