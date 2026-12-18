time: 2026-12-11T15:13:23.614Z
source: agent-a202ab8d5257ebb93.jsonl
(helper output, saved verbatim; not owner text)

I wrote C:\Users\ilver\Desktop\AI\fork_az\guided\research3\CHECKERS.md. Every claim has a source and a label: CHECKED, MEMORY or PROPOSAL. Nothing was run or downloaded. The paper PDFs would not open here, so I took numbers from HTML versions and search snippets. Open the paper before quoting one in a report.

**1. Where specs come from:**
- **Existing tests are weak.** Test coverage tells you little about fault finding. One example of a well-tested project is Commons Lang: 86% mutation score with 95% line coverage. I found no reliable average across many projects.
  - Methods whose whole body can be deleted with no test failing showed up in all 21 Java projects studied.
  - Generated tests together found 55.7% of 357 real bugs. One generated suite found the bug only 19.9% of the time.
  - Mutants stand in for real faults in 73% of cases.
- **Daikon (invariant mining)** gives guesses, not specs. On real Eiffel programs 0-60% of mined facts were wrong, about 10% on average. People misjudged roughly 9-32% of correct invariants. Each one needs fresh-input checks before it can act as a gate.
- **Types** are exact but shallow. Their main use is making test inputs. In one Java study no input at all could be made for 20-94% of code pieces.
- **The old version** is the strongest spec without an LLM: "same output, only faster or cleaner". For a new feature it can only say "same except the part the wish names", and someone outside the system must name that part.
- **Property-based testing** works, but people write the properties. Without an LLM only generic ones can be proposed, then checked.
- **How much intent without an LLM:** this is my judgement, not a measured number. Speed, refactor and "don't break anything" wishes can be fully captured. The new behaviour a wish asks for cannot. That matches the open decision in ARCH_PREP section 4.

**2. Gate strength:**
- GenProg's 104 of 110 is confirmed. Of its 110 patches that passed all tests, 104 just delete code. RSRepair: 37 of 44. AE: 22 of 27.
- Correct patches: GenProg 2 of 105 bugs, RSRepair 2 of 24, AE 3 of 105. Kali, a tool that only deletes code, did as well as all three.
- In a newer Java set, 110 of 139 passing patches were wrong (79%). Comparing behaviour before and after a patch, with about 7 extra tests each, removed 62 of those 110 and lost 0 of the 29 correct ones.
- SLACC used 256 random inputs per function. Its results settle at about 64 inputs, and the authors say 10 is not enough.
- **Our rule** "all small inputs plus long random inputs" matches the research.

**3. Speed truth:**
- SlowFuzz, PerfFuzz and Badger all find slow inputs at one fixed size (for example 64 items). They give no growth guarantee. Badger got quicksort only 1.3x slower at size 64 after hours, so it missed the known quadratic case.
- Singularity searches for an input pattern that can build any size. That is what you need to judge growth.
- A few nearby sizes cannot tell close growth rates apart. Sizes must be spread wide.

**4. Equivalence:**
- SLACC: 86.7% precision in Java, 87.3% in Python. So about 1 in 8 groups that match on 256 inputs are not truly the same.
- A Java study found false matches on trivial inputs. Example: a trim function and an escape function both return plain text unchanged.
- EQBench (147 equal and 125 different program pairs) exists because full checkers are hard to compare. One source claims some of its own labels are wrong (not verified).
- **Our own data (guided/conf1, clean2):** 207 of 1,351 same-fingerprint groups held a false twin (about 15%). 70 of 1,139 good groups (6.1%) split on fresh inputs.

**5 principles (in the file):**
1. Keep "proven" facts and "probed" facts apart. Only proven facts enter the library as sure.
2. Test every gate on mutants of the right answer before trusting it.
3. Use fresh inputs built for each program every time: all small inputs, 64-256 random, and inputs aimed at the change.
4. The old version is the default spec, with the changed part named from outside.
5. Judge speed on growth: count steps, spread sizes wide, and use a bad-input builder that works at any size.

**3 measurements, all PROPOSAL:**
- **P1:** make about 50 mutants of each of 20 library answers, count how many pass our gate, and look at 10 by hand.
- **P2:** on the 207 false-twin groups, measure the share caught at 8, 16, 32, 64, 128 and 256 inputs, for random, small-exhaustive and change-aimed inputs.
- **P3:** for the found sorts and pivots, compare the growth verdict from 3 sizes against 5 sizes on three input kinds: random, our bad-input builder, and known bad patterns.
