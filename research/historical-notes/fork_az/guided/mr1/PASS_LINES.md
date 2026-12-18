# MR-1 pass lines (written BEFORE any result, 2026-12-07)
Mutants: machine edits of the ORIGINAL JS function text (planter kinds of fork_az/pi: cmp_flip, logic_flip, cond_drop, arith_swap, off_by_one, const_change, drop_guard, negate_cond, swap_branch, remove_case; extra: bool_flip, ret_undef, drop_stmt, incdec). Up to 12 per function, round robin over kinds, fixed seed.
A mutant is KILLED by an input set if its answer (value / error / arguments after the call) differs from the recorded or original answer on one input.
Sets: (a) cp1 hash-locked recordings; (b) E6-style breaker stream (single function version, 6 s / 50,000 inputs, grows from new outputs); (c) pd edge battery (doms2.json); (d) a+b+c; (e) CONTROL: random draws from the old trap corpus (cp1/lib/inputs.mjs values), same number of calls as b+c.
Equivalent removal (as in the brief): a mutant is EQUIVALENT if identical text-after-normal-form OR identical to the original on all of a-e AND on a bigger independent probe (second breaker stream, other seed, 100,000 inputs, plus random). The exact prover cannot take JS mutants here: NOT used. Circularity: a "removed as equivalent" mutant is by construction one the new inputs did not kill. So I also report RAW numbers (no removal) and a hand check of 30 survivors.
PASS LINES (judged on the pooled mutants after equivalent removal; raw reported next to it):
- P1: (b)+(c) kill >= 25% of the non-equivalent mutants that (a) misses.
- P2: kill rate of (d) minus kill rate of (a) >= 5 points (of all non-equivalent mutants).
- P3: control (e) kills less than half as many of the (a)-missed mutants as (b)+(c) do.
- Report (no line): how many ORIGINAL exact replays (Rust dyn / typed exe vs the real JS) fail on the new inputs; every one hand-checked and sorted: real port bug / recording artefact / input outside what Rust can hold.
Nothing is moved after the numbers. Official result files are not touched.
Honest known weakness: the equivalence step is circular (see above), so the P1 result after removal is an UPPER view; the raw view is a LOWER view.
