# rust-anything (erkamyaman/rust-anything, MIT/Apache-2.0): what we can use (2026-11-27)
(Written by a research helper from the repo page + rustanything.ai docs; video channel not verified.)
- It is NOT a no-AI converter: a coding agent writes the Rust; the tool RECORDS the old program's behaviour, REPLAYS it against the Rust, and blocks cheating. No parser/IR, no proofs, no type recovery.
- USE FOR OUR CHECKER (ranked): (1) ANTI-CHEAT gate: reject code containing >= 3 recorded literals, hash-lock recordings, tests may not drop; (2) semantic TRAP corpus per parameter type (non-ASCII, emoji, -0, NaN, overflow, sort/map order, regex traps: dotless i, Kelvin sign, final sigma); (3) derive one string argument from another half the time (search-like functions); (4) HARVEST the original library's own tests as real inputs; (5) nondeterminism: run twice, wildcard what changes, pin clock/random; (6) lossless value codec markers; (7) stable mismatch ids + stall detector (for RSI).
- Other: shadow mode (old+new side by side), size cap and "no unwrap where the original errors" quality rules, record-then-lift merge flow.
- We are ahead on: source meaning (lw1), proofs, typed Rust.
