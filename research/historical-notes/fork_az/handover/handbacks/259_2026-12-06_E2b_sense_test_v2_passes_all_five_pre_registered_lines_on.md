time: 2026-12-06T21:22:10.239Z
source: agent-a6d927e89a20d27af.jsonl
(helper output, saved verbatim; not owner text)

E2b (sense test v2) passes all five pre-registered lines on a fresh seed, with some soft spots listed below. Everything is in C:\Users\ilver\Desktop\AI\fork_az\work2\. Read REPORT.md first. PASS_LINES.md was written before the run, and sources.sha holds the code hashes.

**Setup**
- Main run: 10,000 compositions, fresh seed 7310481, run once. A replicate on seed 7310482 is extra and not part of the verdict.
- Before the run I tuned the generator on debug seeds 3, 4 and 5 only (more table rows, fewer weak laws). That is recorded as an amendment in PASS_LINES.md. Nothing changed after the official run.
- The type gate is now non-trivial. Width-2 outputs exist through fanout (with optional relation le/neq). Filter is restrict and map is the input change "on". Width mismatch and inverse are rejected, 7.9% of the sample.
- Inverse and map over lists are not typed in this world. They would need a list or permutation world, and I did not build one.

**Results (main run)**
- **(1) Generator:** every root is a real combinator. Nine real kinds each make up 9.8–10.7%. Fanout is 11.6% of well-typed ones. PASS.
- **(2) Agreement with the independent exact method:** 8738/8738 = 100%. There were 0 false contradictory, 0 missed contradictions, and 0 failures when all 3136 sensible witness programs were re-checked. PASS. The reference is z3 over all 2^64 functions plus my own Python enumeration of all 27,234 functions of size ≤8 (matches the C table as a set).
- **(3) Sensible share and spread:** 31.4% sensible. Width-1 minimal sizes 3/4/5/6/7/8 are 30.4/21.2/18.8/15.0/8.9/5.7%. The largest root kind is fanout at 17.0%, and 8 kinds are ≥5%. PASS.
- **(4) Second solver on all 474 contradictory verdicts:** z3 unsat 474, CaDiCaL on z3's CNF unsat 474, C 2-SAT 474, and the direct search of size ≤8 found no function. All 8738 non-contradictory ones are z3 sat. PASS.
- **(5) Hand check:** 30 sensible and 15 rejected examples, and I found no wrong verdict. I fully hand-proved four rejected ones (#7660, #270, #523, #6194) and two sensible ones. The rest are checked by program only.
- **Replicate:** 100% agreement again, 456/456 contradictory confirmed by all solvers, 32.9% sensible.

**Soft spots**
- The 100% is partly by design. Both sides use the same bound (size ≤8) and the same meaning of each combinator. What is independent is the code, the proof of contradiction over all functions, and the second solver. The old failure was a size 7 vs 8 budget mismatch, which is now gone.
- 28.7% of sensible ones (899 of 3136) are a unary combinator wrapped around one table. That is cosmetic. 71.3% have a binary combinator somewhere (22.4% of all 10,000), and 18.2% of all have one at the root.
- The verdict mix is trivial 47.7%, sensible 31.4%, ill-typed 7.9%, redundant 5.6%, contradictory 4.7% and unrealized 2.7%. Unrealized is rare (274 cases) because every hidden target has size ≤8.
- Either and restrict roots are mostly trivial (about 83% each).
- The redundancy rule says nothing for unary roots: 0 redundant cases.
- "Sensible" depends on the bound of 8. Of 523 width-1 intents called redundant, z3 over all functions says 364 need every part and 159 truly have a useless part.

**Interesting share and learnability (reported only)**
- Of the sensible ones, synergy (whole harder than each part alone) is 21.1%, identifiable (1–20 realizations) is 46.7%, and the learnable band (0<f<1) is 25.0%. All three together is 85, which is 2.7% of sensible and 0.85% of all 10,000. The replicate gave 3.4% and 1.13%.
- The learnability band separates easy from hard. Its solved fraction falls with minimal size: size 3 gives 0.997, size 5 gives 0.26, size 7 gives 0.01 and size 8 gives 0.
- It does not separate impossible from too hard. A solved fraction of 0 holds 748 impossible cases (474 contradictory, 274 unrealized) and 997 sensible ones. Telling them apart needs the exact check, and the band mostly tracks minimal size.

This is a boolean toy world, so it says nothing about transfer to real functions (E7). Outputs are about 10 MB. I left no processes running.
