time: 2026-11-24T18:23:47.658Z
source: agent-af473a11b1d28061e.jsonl
(helper output, saved verbatim; not owner text)

E104 to E107 are done, with one line each in model/innov/LOG.md and one message to main per experiment. The loop ran about 2 hours. Code is in model/innov/e104/, e105/, e106/. No file outside model/innov was edited.

**Caveat on E104 and E107.** The M17 output files keep only a tree text, not the programs the decoder built. So the "M17-built" programs are random programs from M17's own program sampler (m17/out/real_shaped.pkl), with the same grammar and the same union/any signatures. Many are degenerate (constant branches).

**E104 (sum sort as Rust enums, Option, Result).**
- 298 of 300 programs print; the other 2 return or take the bare `absent` sort.
- Output compiles with 0 errors under -D warnings. Clippy is clean after 7 style allows named in lib.rs (degenerate programs).
- A union prints as an `enum` with Dec/Enc, `case` as `match`, `typeis` as `matches!`.
- A union of one marker (absent or null) and one other member prints as `Option<T>`.
- Failure as a value: a parameter widened to Any becomes `x.try_into_num_or_str()?`, returning JsResult.
- JS-vs-Rust results, all 0 mismatches:

| Set | Cases | Mismatches |
|---|---|---|
| 300 programs, union/any inputs | 89,400 | 0 |
| 120 programs, optional-style signatures | 36,000 | 0 |
| Failure wrapper (120 + 107 programs) | 68,100 (52,815 were rejections, JS throw = Err) | 0 |

- One trap: JS has no tag on `[]`, so an empty list always counts as the first list member. A control without that rule gives 974 mismatches in 4 functions, so the rule is needed and the checker sees it.

**E105 (state concepts as struct plus impl).**
- Of the 124 real2 state concepts, only 5 are explained by their recorded behaviour. All 5 are constant answers (e.g. `Mutex.isLocked` is always false), so even those are not trustworthy.
- Most real classes are out of reach: 111 of 124 have non-flat arguments (stubs, classes, records, maps, sets, big integers). Also, recorded steps carry no observer values after a call, only the initial ones, so state transitions cannot be learned from this data.
- The printer itself is exact for the relation vocabulary: observers as `&self` getters, pure methods `&self`, updating methods `&mut self`, `this` answers `&mut Self`.
- 150 generated classes, 6,000 call sequences, 38,802 steps: compile and clippy clean, 0 mismatches against the same spec run as a plain JS class. A control that drops one guard gives 1,314 of 6,000 sequences wrong.
- That part tests the printer only. I wrote the specs at random, and the JS reference comes from the same spec.

**E106 (names by behaviour analogy). Negative.**
- Voting the verb of the 10 nearest real concepts and adding an object gives token F1 0.134–0.135 on whole-repo held-out. E97 ridge gets 0.133 on the same run, so no gain.
- The analogy only beats a plain nearest-name copy: 0.096 rises to 0.114.
- The verb is right in 17% of cases.
- By-file F1 is 0.296 for ridge and no better for analogy.
- Objects do not come from behaviour; they need context outside the concept.

**E107 (wild: the printed crate ships its own tests).**
- Each function gets 8 table rows as `#[test]` in its module, compared on the wire encoding so NaN and -0 are exact. 59 functions printed, all tests pass.
- Of 120 planted mutants, the full JS-vs-Rust check kills 48 and the embedded tests kill 36 (75%). Tests never killed a mutant the full check missed.
- 72 mutants were killed by neither; I did not prove them equivalent. Most sit in dead branches of the random programs.

**Top 3 for you.**
1. **E104.** The sum sort prints as idiomatic Rust with exact JS meaning, including Option and failure-as-Result. It also shows the empty-list rule. This closes the "needs sorts" gap from E100.
2. **E105.** The state-concept printer works, but real classes are blocked by the data. The fix is to record observer values after every step; then `step(state, args) -> (state, out)` per method becomes learnable.
3. **E107.** Embedded tests catch 3 of 4 of the mutants the full check catches, and they ship inside the crate. Next step is to pick rows per branch rather than per distinct answer.

Final state: model/innov/LOG.md has the lines E104, E105, E106 and E107.
