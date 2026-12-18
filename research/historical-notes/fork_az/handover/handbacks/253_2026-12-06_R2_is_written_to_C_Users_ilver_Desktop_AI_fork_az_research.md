time: 2026-12-06T20:32:37.394Z
source: agent-acb2afd0ab23e63ae.jsonl
(helper output, saved verbatim; not owner text)

R2 is written to C:\Users\ilver\Desktop\AI\fork_az\research\R2.md. It is all a proposal. I built and ran nothing.

Sources: I did only 2 web searches (DreamCoder; Daikon and metamorphic relations), and only read snippets. The rest of the survey is from memory and is labelled that way in the file.

Main points:
1. **Intent definition.** Most spec languages (examples, contracts, refinement types, properties) are the same thing in different clothes. I define an intent as the set of functions that satisfy it.
   - Concretely it is a table of allowed outputs per input, plus exact laws (like "idempotent" or "sorted").
   - On a small finite domain the judge is exact, and a constraint solver (z3) can decide exactly whether any function satisfies it.
   - A sharper intent has a smaller set. Contradiction means the set is empty.
   - A function's "law signature" is its bit vector over about 40-60 law templates. This is Daikon done exactly on a small domain.
   - Heap logic (Hoare/separation) is skipped, and TLA+ is only a pointer.
2. **Intent language.**
   - Leaves are example rows (blurry or sharp), laws, metamorphic relations and references to library functions.
   - Combinators are both, either, fallback, cond, restrict, map, filter, pipe, inverse, fanout and on.
   - The file gives each combinator's exact meaning.
   - The operad idea is used only for rewrite-based dedupe and for spotting new laws. I claim no more than that.
3. **Sense test.** It runs cheap to expensive and stops at the first failure.
   - Hard gates are well-typed, not contradictory (with the unsat core saying which parts fight), a short program actually exists, not trivial or a rediscovery, and every part load-bearing.
   - Soft scores are synergy, identifiability, learnability (not 0%, not 100% solved) and sensitivity.
   - A "short to say, long to do" score is also proposed.
   - Failures come with reason codes the proposer can learn from.
4. **Vague to sharp.** The system asks one question: the input where small consistent programs disagree most. This fits the owner's "one simple question" rule.
5. **Words to intent.**
   - The frozen model may only output closed-vocabulary S-expressions with word spans.
   - Unknown words become explicit holes. It never invents a law.
   - Free checks: the human's own examples must satisfy the chosen laws, and the sense test maps an unsat core back to the clashing words.
   - Results go back to words by verbalizing the law signature.

**(a) Three best ideas**
- Intent as a set of functions, written as a table plus exact laws.
- The sense test with reason codes and unsat cores.
- Blurry-to-sharp by asking about disagreement inputs.

**(b) Cheapest decisive tests**
- **Test 1, law signatures on real functions.** Compute them for about 300 real text functions.
  - Pass: at least 100 distinct signatures, and held-out agreement at least 20 points better than 3 rows alone.
  - Control: shuffled signatures, and 3 rows only.
- **Test 2, sense test on 10,000 random compositions.**
  - Pass: 0 false "contradictory", at least 95% agreement with brute force, and at least 10% sensible with a spread of sizes.
  - Controls: random-table compositions, plus an eyeball check of 30 examples.
- **Test 3, questions.** Max-disagreement questions versus random ones.
  - Pass: at least 2x fewer questions to reach 90% held-out agreement, over at least 100 targets.

**(c) Reasons to drop the fork**
- Almost no sensible, non-trivial compositions come out of test 2, so there is no difficulty ladder.
- Laws add nothing beyond examples on real functions, so the arena stays a toy, as in night1.
- A self-play solver does no better than plain enumeration on held-out real functions.
- Most real intents need state or I/O, so the exact judge is lost where it matters.

Risks listed in the file include the small-domain gap (pv4 would have to close it) and that the law list is itself a human prior.
