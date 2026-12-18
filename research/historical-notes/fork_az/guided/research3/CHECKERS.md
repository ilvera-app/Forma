# CHECKERS: where specs come from, how strong a gate must be (research, 2026-12-11)

Read-only research. No code was run, nothing was downloaded.
Labels: [CHECKED] = number seen in a source today. [MEMORY] = from my memory of the paper, not re-checked today. [PROPOSAL] = untested idea.
Some PDFs could not be opened. Numbers came from HTML versions or search snippets. Before citing one in a report, open the paper.

## 0. Summary in 6 lines
1. Real projects have weak specs. Tests miss many faults. Coverage says little.
2. Without an LLM you can still get a lot: old-version behaviour (differential), types, invariants mined from runs, generic properties (no crash, same output, faster). The wish itself ("handle emoji") is NOT in any of these.
3. Passing the given tests means little. In program repair, most patches that pass are wrong (GenProg: about 105 of 110).
4. More and fresh inputs fix much of this. About 64 random inputs per function is where behaviour clusters stop changing (SLACC). 10 inputs is too few.
5. Speed: fuzzers find bad inputs at ONE fixed size. They do not prove growth. Growth needs a bad-input PATTERN that scales (Singularity idea), measured at many sizes.
6. "Same on probes" is often not "same". Our own data: about 15% of same-fingerprint classes held a false twin.

## 1. Where do specs come from in real code changes?

### 1a. Existing tests: usually weaker than they look
- Coverage is a poor guide. When suite size is held fixed, coverage and fault finding correlate only weakly (Inozemtseva & Holmes, ICSE 2014) [CHECKED, summary level].
- Mutants are a fair stand-in for real faults: 73% of 357 real Java faults were "coupled" to mutants; 10% need new mutant kinds; 17% are not coupled (Just et al., FSE 2014) [CHECKED].
- Mutation scores vary a lot by project. Example: Apache Commons Lang 86% mutation score at 95% line coverage (PIT). This is a well-tested project; most are lower [CHECKED for this one project; no good cross-project average found].
- "Pseudo-tested" methods (you can delete the whole method body and no test fails) exist in all 21 open-source Java projects studied (Vera-Perez et al., EMSE 2019, 28K methods) [CHECKED]. One later paper cites a median of 10.1% of mutated methods being pseudo-tested across 19 projects [CHECKED as a second-hand citation only].
- Generated tests on real bugs: Randoop + EvoSuite + Agitar together found 55.7% of the 357 Defects4J faults, but a single generated suite found the fault only 19.9% of the time (Shamshiri et al., ASE 2015) [CHECKED].
- At Google, developers first judged 85% of raw mutants "unproductive" (equivalent or not worth a test). After filtering, usefulness was about 75% (Petrovic et al., Practical Mutation Testing at Scale) [CHECKED].
Plain meaning: an existing test suite is a floor, not a spec. Many wrong changes pass it.

### 1b. Invariant mining (Daikon and successors)
- Daikon guesses facts (x > 0, list sorted, len(out) == len(in)) from runs. Quality depends on the runs.
- On real Eiffel programs, 0-60% of inferred assertions were wrong, average about 10% (Polikarpova et al., as cited by Staats et al.) [CHECKED as citation].
- Humans are bad at telling right from wrong invariants: they misjudged roughly 9-32% of CORRECT invariants (Staats et al., ISSTA 2012, 30 people) [CHECKED, range from snippet].
- A 2019 study found most Daikon invariants on its subjects were false positives (true on the runs, not in general) ("Are My Invariants Valid?", arXiv 1903.06089) [CHECKED, summary].
- Newer: SpecFuzzer (ICSE 2022) found 75% of hand-written ground-truth assertions on 43 Java methods, about 45% more than GAssert / EvoSpex [CHECKED].
Plain meaning: mined invariants are good CANDIDATE specs. Each one needs fresh-input checking before it may act as a gate. Unchecked, they are the "weak checker" problem again.

### 1c. Types
- Types are free and exact, but shallow. They say "returns a list of strings", not "sorted" or "no duplicates".
- Good use: they make input generation possible. In a Java study of behaviour clones, 60-87% of code pieces used project-specific types, and for 20-94% of pieces NO input could be made at all (Deissenboeck et al., arXiv 1801.06107) [CHECKED]. So: types are the main key for making probes on real code.

### 1d. Differential testing against the old version
- Run old and new on the same generated inputs. Any difference is reported. No oracle needed (BERT, Jin/Orso/Xie 2010; DiffGen; EvoSuite regression mode) [CHECKED, method level].
- This is the strongest LLM-free spec source for refactors and speed-ups: "same output, only faster".
- For a real feature wish it is the opposite: the change MUST differ somewhere. Then the spec is "same everywhere EXCEPT the region the wish names". Someone (the wish reader) must name that region.
- Repair work used the same idea to judge patches: PATCH-SIM / TEST-SIM ran tests before and after the patch and compared behaviour. It removed 62 of 110 wrong patches (56%) and lost 0 of 29 right ones, with about 7 generated tests per patch (Xiong et al., ICSE 2018) [CHECKED]. A later study says it calls 30% of correct patches wrong on another set [CHECKED as snippet]. So: helpful, not a proof.

### 1e. Property-based testing
- Generic properties: round-trip (decode(encode(x)) == x), idempotence, "same as a slow reference", "never crashes", ordering laws.
- In industry (Jane Street, 30 interviews) people use it for complex parts; the pains are writing generators and not knowing how strong the tests are (Goldstein et al., ICSE 2024) [CHECKED].
- Properties are still written by people. Without an LLM, only GENERIC properties can be proposed automatically (from a fixed menu, then checked on runs, like invariant mining).

### 1f. How much intent can be captured without an LLM?
My judgement from the sources (not a measured number):
- Fully capturable: "keep behaviour, change speed/structure" (differential + speed judge); "do not crash / do not break other parts" (old tests + differential on the rest of the project).
- Partly: "keep these laws" when the laws are mined and then checked (invariants, properties).
- Not capturable: the NEW behaviour the wish asks for ("handle emoji"). That needs either a person, examples, or a reader of the wish. This matches the open [DECISION] in ARCH_PREP section 4.

## 2. How strong must a gate be?

### 2a. Patch overfitting in program repair (passing the tests is not enough)
- GenProg: of 110 plausible patches (pass all tests), 104 are the same as just deleting functionality. RSRepair 37 of 44. AE 22 of 27 (Qi, Long, Achour, Rinard, ISSTA 2015) [CHECKED].
- Correct: GenProg 2 of 105 bugs, RSRepair 2 of 24, AE 3 of 105 [CHECKED]. Another count: 5 of the 110 plausible GenProg patches are correct (Long & Rinard, arXiv 1602.05643) [CHECKED as snippet].
- Kali, a tool that ONLY deletes code, did as well as all three. That shows how weak the test suites were [CHECKED].
- Weaker (lower coverage) test suites give more overfitting; human black-box tests give better patches than high-coverage generated white-box tests (Smith et al., FSE 2015) [CHECKED, summary level].
- Newer Java tools: in a set of 139 plausible patches from jGenProg, Nopol, jKali, ACS, HDRepair, 110 were wrong (79%) (Xiong et al. 2018) [CHECKED].
- LLM-era repair: overfitting still happens but is smaller on average (Ahmed et al., arXiv 2511.16858) [CHECKED, summary].

### 2b. How many probes catch most wrong programs?
- SLACC (behaviour clones): 256 random inputs per function; clusters and false positives settle after about 64 inputs; false positives fell from 184 at 8 inputs to 50 at 256. The authors say 10 inputs (used in earlier work) is NOT enough (Mathew, Parnin, Stolee, ICSE 2020) [CHECKED].
- Small-scope idea: exhaustive tests on all small inputs kill most mutants. For answer-set programs a small scope often caught all mutants (Oetsch et al., KR 2012) [CHECKED]; a re-check found it depends on the benchmark and on having a real oracle [CHECKED]. For Java data structures, Andoni/Daniliuc/Khurshid/Marinov (2002) found small scopes killed nearly all mutants [MEMORY].
- Mutation scores are inflated by redundant mutants. Only about a tenth of mutants were "subsuming" in one C study [CHECKED as snippet]. So "kills 95% of mutants" can mean less than it says.
Plain meaning: our own rule "exhaustive small + long random inputs" matches the literature. Fixed small banks (around 10 inputs) are known to be too weak. 64-256 fresh inputs per check plus all small cases is the literature's working range, not a proof.

## 3. Performance truth

### 3a. Worst-case input generators
- SlowFuzz (CCS 2017): finds slow inputs by fuzzing for longer paths. Insertion sort 41.6x slowdown, a textbook quicksort 5.1x, Apple / OpenBSD quicksort about 3.3x, NetBSD only 8.7%. PCRE: found 78 exponential and 765 super-linear regexes without knowing regex structure. bzip2 about 300x at 250 bytes [CHECKED].
- PerfFuzz (ISSTA 2018): looks at the hit count of EVERY branch, not total time. Hot spots hit 5x-69x more, paths 1.9x-24.7x longer than SlowFuzz [CHECKED].
- Badger (ISSTA 2018): fuzzing + symbolic execution for Java. Insertion sort N=64: 19.4x over the start input. Quicksort N=64: only 1.3x. Hash table: 31 collisions found where the maximum is 63. Faster to a given level than fuzzing alone (insertion sort 61 vs 219 min). The authors say it gives NO worst-case guarantee [CHECKED].
- Singularity (FSE 2018): searches for an input PATTERN (a tiny program that builds inputs of any size), not one input. This targets the growth rate itself. Found new performance bugs in Guava and JGraphT [CHECKED, abstract level].

### 3b. How reliable are growth estimates from a few sizes?
- Fuzzers above all work at ONE size (N=64, 250 bytes, 10-char regex). Their best input at one size says nothing direct about growth.
- Badger's quicksort result (1.3x at N=64 after hours) shows: even good tools may NOT find the known quadratic input at a fixed size. A judge that trusts them would miss it.
- trend-prof (Goldsmith, Aiken, Wilkerson, FSE 2007) fits power laws per code block over input sizes spread across several orders of magnitude [CHECKED]. That spread is the point: two or three nearby sizes cannot tell n log n from n^1.2, and constant factors / caches bend small sizes [my judgement, standard knowledge].
- Our own lesson (fixed bad inputs fooled the judge until it built a bad input per program) is exactly the SlowFuzz/Singularity point.
Plain meaning: a trustworthy speed judge needs (1) a bad-input builder per program, (2) that builder must make inputs of ANY size (a pattern), (3) cost counted in steps, not seconds, at sizes spread wide (for example 16, 64, 256, 1024, 4096), (4) the fit must be checked, not assumed.

## 4. Equivalence on real code

- Jiang & Su (ISSTA 2009, Linux kernel): called pieces equal when they matched on 10 random inputs; found many syntactically different equal pieces. Their biggest classes were often identity-like pieces [CHECKED].
- Deissenboeck et al. (Java, arXiv 1801.06107): same idea on Java worked much worse. Only about 28% of pieces got as far as running. False positives were mostly pieces that agree on trivial inputs (null, empty string). Example: a trim function and a unicode-escape function both return ASCII text unchanged, so they "match" [CHECKED].
- SLACC (ICSE 2020): with 256 inputs, precision 86.7% (Java methods), 87.3% (Python), 94.1% (cross-language). So about 1 in 8 clusters that look the same on 256 inputs is NOT truly the same. Python false-positive rate 12.8%, Java 7.3% [CHECKED].
- EQBench (MSR 2021): 147 equivalent + 125 non-equivalent pairs in the preprint (final page lists 135 + 113), C and Java. Built because full checkers are hard to compare [CHECKED]. ARDiff (a full checker) proved equal 63 of 73 equal pairs (86%) and different 38 of 69 different pairs (55%) on its own benchmark [CHECKED]. One later source claims EQBench itself mislabels 9 pairs as equal [CHECKED as snippet, unverified]. So even the benchmark labels need checking.
- OUR OWN DATA (fork_az/guided/conf1, clean2): of 1,351 same-fingerprint classes, 207 (about 15%) contain a false twin; 70 of 1,139 good classes (6.1%) split on fresh valid strings; a 20-input battery sees about 75-80% of known false twins [from our reports, read today].
Plain meaning: "same on probes" is a guess. On real code, between about 6% and 15% of such matches are false. Only a proof (or exhaustive check on a finite domain) makes it true.

## 5. Five principles for a future architecture

1. Two kinds of facts, never mixed. "Proven" (proof, or exhaustive on a finite domain) and "probed" (passed N fresh inputs). Only proven facts may enter the library as sure. Probed facts carry their N and can be thrown out.
2. Every gate must be checked against wrong programs. Before a checker is trusted, run it on mutants of the right answer. Report its kill rate. A gate that lets deletion-style mutants pass (the GenProg lesson) is not a gate.
3. Fresh inputs every time, built for the program. All small inputs, plus 64-256 fresh random inputs, plus inputs aimed at the change (where old and new code differ). Never a fixed bank only. Fixed banks are what get fooled.
4. The old version is the default spec. "Same as before everywhere, except the region the wish names." Speed and refactor wishes need nothing else. Feature wishes need the "except" region named from outside (person, example, or wish reader).
5. Speed is judged on growth, with a bad-input pattern. Count steps, at sizes spread wide, with a builder that makes the worst input at any size. One-size slowdown numbers are not growth.

## 6. Three small measurements on our own data later

All three are [PROPOSAL], untested.

P1. Gate strength by mutants (about 30 min). Take 20 solved tasks from the library. Make about 50 mutants of each answer (flip a comparison, drop a line, off-by-one, return early). Run our current gate. Count how many mutants pass. Then look at 10 passing mutants by hand: truly equal, or a gate hole? Pass line to write BEFORE running.

P2. How many probes are enough (about 30 min). On the 207 known false-twin classes (conf1), plot "share of false twins caught" against probes per class: 8, 16, 32, 64, 128, 256, with random vs small-exhaustive vs change-aimed inputs. Compare with SLACC's "settles at 64". Gives our own number instead of theirs.

P3. Growth judge honesty (about 30 min). Take the found pivots and sorts (INV/LAD). For each, measure step counts at sizes 16, 64, 256, 1024, 4096 on (a) random inputs, (b) our per-program bad-input builder, (c) a known textbook bad pattern (sorted, reversed, organ-pipe, all equal). Does the judge's growth class from 3 sizes agree with 5 sizes? Count disagreements.

## Sources
- Qi, Long, Achour, Rinard, ISSTA 2015 (Kali): https://groups.csail.mit.edu/pac/patchgen/papers/kali-issta2015.pdf ; https://dspace.mit.edu/entities/publication/12f1693d-a038-4179-bbe8-5821447e81f4
- Long & Rinard, search spaces: https://arxiv.org/pdf/1602.05643
- Smith, Barr, Le Goues, Brun, FSE 2015: https://www.cs.washington.edu/homes/brun/pubs/pubs/Smith15fse.pdf
- Ahmed et al. 2025, cure still worse: https://arxiv.org/html/2511.16858v1
- Xiong et al., ICSE 2018 (PATCH-SIM): https://ar5iv.labs.arxiv.org/html/1706.09120
- Just et al., FSE 2014 (mutants vs real faults): https://homes.cs.washington.edu/~rjust/publ/JustJIEHF2014b-abstract.html
- Inozemtseva & Holmes, ICSE 2014: https://cs.ubc.ca/~rtholmes/papers/icse_2014_inozemtseva.pdf
- Coverage vs mutation gap (Commons Lang 86%/95%): https://arxiv.org/pdf/2309.02395
- Vera-Perez et al., pseudo-tested methods: https://arxiv.org/pdf/1807.05030
- Shamshiri et al., ASE 2015: https://homes.cs.washington.edu/~rjust/publ/unit_test_generation_effectiveness_ase_2015.pdf
- Petrovic et al., mutation testing at Google: https://ar5iv.labs.arxiv.org/html/2102.11378
- Staats et al., ISSTA 2012 (invariants): https://swtv.kaist.ac.kr/publications/staats-invariant-understanding-issta-2012.pdf/at_download/file
- Are my invariants valid?: https://arxiv.org/pdf/1903.06089
- SpecFuzzer, ICSE 2022: https://ar5iv.labs.arxiv.org/html/2201.10874
- BERT behavioural regression testing: https://experts.illinois.edu/en/publications/automated-behavioral-regression-testing/
- Goldstein et al., PBT in practice, ICSE 2024: https://cis.upenn.edu/~bcpierce/papers/icse24-pbt-in-practice
- SlowFuzz: https://ar5iv.arxiv.org/html/1708.08437 ; slides https://wcventure.github.io/FuzzingPaper/Paper/CCS17_SlowFuzz_Slides.pdf
- PerfFuzz: https://wcventure.github.io/FuzzingPaper/Paper/ISSTA18_PerfFuzz.pdf
- Badger: https://ar5iv.arxiv.org/html/1806.03283
- Singularity: https://www.cs.utexas.edu/~isil/fse18.pdf
- trend-prof: https://web.stanford.edu/class/archive/cs/cs295/cs295.1086/papers/trend-prof.pdf
- SLACC: https://ar5iv.arxiv.org/html/2002.03039
- Jiang & Su 2009: https://bibtex.github.io/ISSTA-2009-JiangS.html
- Deissenboeck et al., dynamic detection of similar code: https://ar5iv.labs.arxiv.org/html/1801.06107
- EQBench: https://personal.ntu.edu.sg/yi_li/publication/Badihi2021EAD/
- ARDiff: https://www3.ntu.edu.sg/home/yi_li/files/Badihi2020ASP.pdf
- Small scope in ASP: https://haendel.kr.tuwien.ac.at/projects/mmdasp/kr2012.pdf ; https://tugraz.elsevierpure.com/en/publications/reevaluating-the-small-scope-testing-hypothesis-of-answer-set-pro/
- Mutant subsumption / redundancy: https://discovery-pp.ucl.ac.uk/id/eprint/1508136/1/ISSTA16.pdf
- Own data: fork_az/guided/conf1/PASS_LINES.md, fork_az/guided/clean2/REPORT.md, fork_az/guided/bio2/REPORT.md
