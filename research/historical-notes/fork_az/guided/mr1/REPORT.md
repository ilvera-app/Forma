# MR-1 report: do breaker + edge inputs make the recordings stronger? (2026-12-08)
Short answer: NO, not by the pass lines. Result: FAIL (P1 not shown, P2 fail, P3 fail). Lines are in PASS_LINES.md (written first, not moved).

## What I ran
- 170 of 181 functions (all JS, node --permission, no writes, no child process, cleared env, network blocked). Mutants: 905 machine edits (6 per function, planter kinds + bool_flip, ret_undef, drop_stmt, incdec).
- Sets: (a) cp1 recordings (121,006 cases used), (b) breaker stream, (c) edge battery (doms2.json), (d) a+b+c, (e) control = random draws from the old trap corpus, same call count as b+c.
- Groups: replay-only = exact and not PROVEN. The graph says 80 such functions (the "66" is 133 exact minus 67 proven; the two numbers do not match because some PROVEN ones are not exact). I ran 78 of the 80.

## Numbers (all mutants, 170 functions)
| view | mutants | (a) kills | missed by (a) | (b)+(c) kill of missed | (d)-(a) | (e) control kill of missed |
|---|---|---|---|---|---|---|
| after "equivalent" removal | 776 | 746 (96.1%) | 30 | 21 (70.0%) | +2.7 pts | 12 (40.0%) |
| RAW, nothing removed | 905 | 746 (82.4%) | 159 | 21 (13.2%) | +2.3 pts | 12 (7.5%) |
Replay-only group alone: raw 425 mutants, (a) 73.4%, missed 113, (b)+(c) kill 14 (12.4%), +3.3 pts; after removal +4.2 pts. Proven group: raw +1.9 pts. Breaker alone killed 11 of the missed, edge alone 12 (some overlap, union 21).
Kinds the new inputs killed extra: cmp_flip 3, cond_drop 4, drop_guard 4, const_change 2 (all small counts).

## Pass lines
- P1 (>= 25% of missed): after removal 70.0% looks like a pass, but that removal is circular (a mutant is "equivalent" because the new inputs did not kill it). Hand check of 30 of the 129 removed: only about 5 are really equivalent (jsesc default key, kind-of isArray/isDate fallbacks). About 4 are infinite-loop mutants (replay skips hangs, so no recording can kill them), 5 are leb128 functions my loader cannot replay, the other ~16 are real gaps (typo in a type-name string, dropped guards, dropped statements) that no input set reached. So the true number is near the RAW 13.2% (about 13-16% after taking out the ~15% truly equivalent). I do NOT call P1 a pass.
- P2 (>= +5 points): FAIL. +2.7 (removal) / +2.3 (raw). Replay-only group +4.2 / +3.3 also under 5.
- P3 (control kills < half of b+c): FAIL. Control killed 12, b+c killed 21 (57%). The old random trap draws are not much weaker than my breaker here.

## Why this is a weak test of the fork's breaker (honest limits)
- Budget was far below the brief: breaker 1.2 s CPU and at most 4,000 candidates, average 1,274 inputs per function (not 6 s / 50,000). Edge battery average 871. The machine was at 100% load from other jobs, so I cut work three times. A full-budget run may kill more; I did not test it.
- 28 of the 159 recording-missed mutants carry a hang flag (infinite loop on some input); replay treats a hang as "skipped", so these count as survivors.
- Inputs with function values are dropped (codec cannot rebuild them): kind-of isGeneratorFn type mutants survive for that reason.
- The exact prover cannot take JS mutants here: NOT used for equivalence.
- 8 functions excluded because the original already differs from its own recording in my loader (leb128 x6, shell-quote getVar and module.exports: class instances not rebuilt). shell-quote matchAll and expandAnsiC hung my run (state-dependent loop); not measured. 3 of 181 not covered for other reasons (same-name functions share an output file).
- Mutants limited to 6 per function (planned 12).

## Original replays on the NEW inputs (breaker + edge, answers from the real JS, replayed on the Rust crates)
- Dynamic (src1/t2 Rust exe): 146 functions, 318,592 new cases: 1 mismatch in 1 function.
- Typed Rust exe: 96 functions, 68,399 new cases: 0 mismatches. (My first typed pass gave 15 false failures: the older typed decoder in cp1/replayTy1 cannot decode records/dates/void/Nul. I redid it with the e2e judge_extra decoder; the false ones are gone. Hand-checked: all 15 were DECODE errors, not behaviour.)
- Of the 133 exact functions: 0 change to not-exact.
- The one real hit: jsesc.js::hexadecimal, input [9007199254740994, undefined]: real JS gives "20000000000002", the dynamic Rust gives "20000000000000" (number to hex string loses the low digits above 2^53). Node check: (9007199254740994).toString(16) = 20000000000002. This is a NEW REAL port bug in the dynamic translator, not a recording artefact. That function was "unresolved" in the dynamic replay (not in the 133) and its typed version passes, so the official counts do not change.
- Leb128 Rust replay not possible (not migrated).

## Verdict
Breaker + edge add a little (21 of 159 missed mutants = 13%, +2.3 points) and found one real port bug, but do not reach the lines. Recording coverage is already 82% raw; the survivors are mostly hangs, unreachable-with-this-codec inputs and genuinely rare cases. Control is only 1.75x weaker. Not a pass. Not changed: e2e/, cp1/, pv4/, Lean, official results. No money, no other machine.

## Files (fork_az/guided/mr1/)
PASS_LINES.md, run_fn.mjs (stage A), lib/ (gen, mut, mloader, hints, sandbox, replay copies), run_lib.py, replay_new.mjs, replay_typed.mjs, aggregate.py, out/AGG.md, out/*.jsonl (mutant tables), out/rust_*.json, out/typed2_*.json, out/hand_sample.json, rec/*.new.jsonl (new recordings, not hash-locked). Old slower attempts kept in slow_run*/old*.
