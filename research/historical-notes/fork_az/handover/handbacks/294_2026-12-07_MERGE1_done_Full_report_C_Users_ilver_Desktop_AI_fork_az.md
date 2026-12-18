time: 2026-12-07T20:55:11.129Z
source: agent-a48f0a2273ba21509.jsonl
(helper output, saved verbatim; not owner text)

MERGE1 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\merge1\REPORT.md (written; nothing else touched). I read the reports and ran nothing. All gain numbers below are my estimates, not promises.

**0. Main points**
- Only the main line makes proof-grade, migrated real code today (67 of 181 PROVEN). It has no words input and no taste.
- The fork is exact tools plus many honest negatives. It is good at three things: asking few questions, finding inputs that break code, and saying a difference in plain words. It builds nothing new beyond finding a function in memory (31% of held-out).
- Best merge: use the fork's input and question tools to widen the main line's evidence, and put the question loop in front for "find a function, then port and prove it". Do not merge any learning.
- Watch out: 22 of the 67 PROVEN are one library (suncalc). The other 19 libraries have 45 of 153, which is 29%. Nobody has tested fresh functions.
- Merges can move PROVEN by about +0 to +4. Nastier recordings may push "exact replay" DOWN by about 3-4 (cp1's re-judge: 10 of 371 passes were wrong). That is more honest, not worse.

**1. Comparison (three families: old own model, main line, fork)**

| Goal | Old own model (model/, core/, f1, gpu, t1, l3) | Main line | Fork | Better for it |
|---|---|---|---|---|
| Port real JS to Rust | Fits 0.1% of real functions. Accuracy drops 98% to 70% as size grows | 181 functions: exact 133, typed 89, gate 110 | No translator. Extractor makes a stand-alone file for 84.6% of 2,238 pool functions | Main line |
| Proof | None | 67 PROVEN, 0 false proofs after the pr4 fix | Exact only in toy worlds. Real code is checked by recorded probes, which is not proof | Main line |
| Find bugs in originals | None | 19 real bugs in originals; 1,150 real bug pairs mined | Breaker separates 48.1% of 1,012 real bug pairs (generic probes 26.6%). A random mix of input kinds finds ~20% more. Edge battery splits 22.7% of same-output pairs (control 0.8%) | Both together |
| Work from words | None | None | Simulated-human loop is right 97-99% of the time with ~12 questions (any real person untested). Best-question asker: 2.6 questions vs 19.4 random. Words-to-spec adds nothing over the function's name | Fork (simulation only) |
| New code from intent | Loss floor 1.44 whatever the size; no-go | None | Rebuilds 31% of held-out functions from memory. Learning ties its controls | Nobody |
| Taste | None | None | Taste is only "shorter" (+0.6 points over it). "Shorter wins" picks the bug in 53% of pairs. Context does not help | Nobody. The owner must state it |
| Speed | n/a | Hours per library. Proof race (z3+cvc5) is 22.4% faster and steadier, not installed | 13.6M evals/s, but toy worlds only | Main line |
| Explain in plain words | No | Reports only | Diff sentences: 40/40 true, 35/40 useful (reader was the author) | Fork |

None of the old attempts is a base for the merge.

**2. Combined architecture**
- Flow: intent loop and cubes (fork) -> memory and closure extractor (fork) -> lift, type, print (main) -> tiered judge -> gate plus speed axis -> plain-words report.
- Judge tiers, cheap to costly:
  - T0 exhaustive, only for truly finite small input sets.
  - T1 recordings (main) widened with the breaker stream and edge battery (fork).
  - T2 prover with the z3+cvc5 race.
  - T3 Lean, only generic parts. Lean proofs of real JS meaning are not built.
- Question asker: in migration the source fixes the behaviour, so it is not for Rust type choices. It is for real choices, such as "port the bug or fix it?" for the 19 original bugs, plus NaN, null vs undefined, and huge indexes.
- Arena gate: use only its "drop duplicates and trivial" part, to thin the recordings.
- Do NOT plug in: taste model, learned guides, learned library, words-to-spec, shorter-wins as a judge.

**3. Gains by merge point (estimates)**
- Breaker + edge battery into recordings: stronger recording coverage; bugs +0 to 3; exact may fall ~3-4; PROVEN 0.
- Extractor on dependency source for the 10 outside-package losses: typed +1 to 4, PROVEN +0 to 2. It cannot help callbacks (about 1,060 sides) or `this`/methods (about 1,400 sides).
- Exhaustive tier: PROVEN +0 to 3, low confidence. Most prover timeouts are endless strings, where it cannot help. It only works where the input set is really finite.
- Speed-class axis: +2 to 6 "bad input shape" findings; PROVEN 0.
- Proof race: time -22.4% (1704 s to 1322 s), and it removes a flaky UNKNOWN (plain z3 gave 66 PROVEN + 1 UNKNOWN). It adds no PROVEN beyond 67.
- Question asker and diff on the 19 bugs: no numbers move; report quality only.
- Intent loop front end: a new task type ("find, then port"), not a number. About 46% of pool functions have a twin.
- Arena gate, law mining, Lean laws, memory for typing: about 0.

**Where the fork cannot help**
- The typing losses (88 of the 99 are Rust-type problems).
- The Math.pow last bit (node and Rust powf differ in 252 of 300,625 inputs).
- Prover timeouts on endless strings.
- Taste, learned guides on real code, and words-to-spec.
- Memory coverage grows only +2.7 points per doubling. Reaching 50% needs about 128x memory (my extrapolation).

The real lever is main-line work: finish the typing step (pr5 was stopped), using enums for two-type values and &mut for in-place changes.

**4. Horizons**
- 1 month:
  - Recordings v2 (old + breaker + edge battery) and the proof race decided.
  - Bench and fresh-function scores side by side.
  - Dependency inlining tried.
  - Speed column in the table.
  - A plain-words sheet for the 19 original bugs.
  - Owner can show one library through `migrate` with a per-function report.
- 3 months:
  - Widened typing: +5 to 12 PROVEN.
  - A 500+ function benchmark that is never tuned on.
  - "Ask, find, port, prove" for text functions already in memory, tested with a real person for the first time.
  - Owner's brief as stated knobs, not learned.
- 1 year:
  - A whole small library (1-3k lines, several files, with state) migrated with a trusted report.
  - Natural-language new code still only retrieves, unless memory grows ~100x.
  - Not started: async/IO, other source languages, learned taste.

**5. Five cheapest decisive experiments, ranked**
1. **MR-1, ~1.5 days.** Mutate the 66 replay-only functions. Do breaker + edge inputs kill at least 25% of the mutants the recordings miss, and add at least 5 points to total kill rate? Control: random inputs from the old trap-corpus style must kill less than half as many.
2. **MR-2, ~0.5 day plus the owner's yes.** Run the missing plants for the race. Pass: 67/67 still PROVEN, 0 disagreements, at least 20% faster. The old line was 25% and the result was 22.4%, so the owner has to say whether 22% is acceptable.
3. **MR-3, 2-3 days.** Take 100 fresh strict extracted functions from libraries not among the 20. Pass: exact replay at least 60% (bench is 73%). A gap of more than 15 points means the bench was tuned. Fails with high chance.
4. **MR-4, 1-2 days.** Inline dependency source for the 10 outside-package losses. Pass: at least 4 of 10 extract and verify, and at least 2 type and replay in Rust. Control: 10 random outside-package pool functions.
5. **MR-5, 1-2 days.** Profile JS vs Rust speed on adversarial shapes. Pass: at least 4 of 6 flags are real by hand-read, and the synthetic set stays at least 85%. Control: 8 constant dummies.

Also cheap: the owner's 30 rulings (x3/OWNER_30.md, 10 minutes) is the last real taste test.

**Weak points of this report**
- The loss split 99/26/10 dates from when PROVEN was 46. Now 114 are unproven; the buckets were not re-counted.
- Fork text tests assume a twin exists in the library. No real human was tested.
- Some numbers come from helper reports not re-checked by main.
