# T3: intent as a predictable, narrowing specification (2026-12-06). All designs are PROPOSALS, now tested on one pool.

## Verdict (one line)
Asking "what does f give on x?" with the best next question works very well (7.5x fewer questions than random, 2.6 questions on average to pin one of 2,128 behaviours). Laws and relations did NOT beat examples. Same-behaviour clusters are mostly NOT truly the same.

## Setup (pass lines in PASS_LINES.md, written before any number)
- Pool: 3,343 one-text-input functions (from night2/a, no throw on >=300 of 450 text probes, >=3 different outputs). They fall into 2,128 behaviour classes (same output on all 450 inputs). 1,847 classes have one function; 281 classes hold 1,496 functions (45% of the pool). Biggest class: 434.
- Laws: 45 tested laws from night7/a (tested, not proved). 96% of targets have >=5 known laws. A candidate whose law is unknown is NOT removed (lenient).
- Code: run.py (A and B), extra.py, partc.py. Numbers: res.json, B_res.pkl. Early kills K1, K2, K3 all passed (not triggered).

## A. How much does an intent need? (300 targets x 10 random draws)
Functions still consistent (median). Hard floor = the size of the target's own behaviour class (41% of targets have a twin).
| examples k | 1 | 2 | 3 | 4 | 6 | 8 | 12 | 20 |
|---|---|---|---|---|---|---|---|---|
| median left | 39 | 20 | 12 | 9 | 5 | 4 | 2 | 2 |
Wrong functions left (excluding true twins), median: 29, 14, 8, 5, 2, 1, 1, 0 (zero from about 13 examples). The mean has a long tail: 275 at k=1, 55 at k=20 (inputs that give no information for a hard target).
- A2 law vs example: 3 examples + 5 random laws = median 7. 8 examples = median 4. Line was <= 2 (half of 8 examples). **FAIL.** Laws alone (no examples): 3343 -> 566 after 10 laws, 176 after 20. One law is worth much less than one example at the median.
- Not a pass line, but worth knowing: in the long tail laws help. Mean wrong-functions-left, 3 ex + 5 laws = 57; 8 examples = 101; 3 ex + 10 laws = 21; 20 examples = 55. Laws and examples fail on different targets (examples fail when probe inputs do not exercise the function).
- A3 relation to one random reference function (agreement bucket): median 11 vs 9 for 4 examples. **FAIL** (no help; one random reference is a weak thing to say).
- What this says: an intent should be mostly examples, chosen well (see B). Laws are a cheap add-on for hard cases, not a replacement. Only one random law selection and one random relation were tried; chosen-by-information laws were not tested.

## B. Who asks the question (246 targets = one per class, family-held-out prior, cap 60 questions)
Mean questions (median in brackets):
| policy | until unique | until top-ranked | until 90% agree |
|---|---|---|---|
| random (5 seeds) | 19.4 (6.8) | 15.0 (4.4) | 2.52 |
| max-disagreement | **2.59 (2)** | **2.22 (2)** | 1.34 |
| weighted by prior | 2.79 | 2.37 | 1.41 |
| hybrid | 2.68 | 2.27 | 1.35 |
| fixed list of 60 (not adaptive) | 7.93 | 5.56 | 1.67 |
| shuffled control | 32.5 (13 capped) | 28.7 | 12.0 |
- **B1 PASS:** random / max-disagreement = 7.50 (95% paired bootstrap 6.56..8.47). Line was >= 2.0 with lower bound >= 1.5.
- **B2 FAIL:** for "90% agree" the ratio is 1.88 (1.68..2.11), under 2.0. This metric is weak: a first guess already matches most of the 450 inputs after about 1 question, so little room.
- Shuffled control ratio 0.60 (< 1.3): control behaves (worse than random), so the pass is not a broken test.
- Prior (family-held-out frequency of the behaviour): INFO line **FAIL**. maxdis / weighted = 0.93 (0.86..1.01). The prior did not help; it slightly hurts. I did not use concept-group labels (only 188 labelled functions), so "group-held-out" is "package-family-held-out" here.
- Even the fixed, non-adaptive list passes B1 by itself (2.45x, 2.14..2.86). Adaptive is about 3x better again.
- Sanity: the best single question, for example `http://example.com ` (a string mixing URL, space and markup), splits the 2,128 classes into about 1,160 different answers (largest bucket 226). Median input gives about 1,060 different answers. This pool is mostly string-cleaning functions, which react differently to one rich string.
- LIMITS (important): the target is always inside the pool; the human answers exactly and never errs; answers are exact outputs, not "roughly". Real use: the pool would be open-ended and answers noisy. Pool is one family (text functions); numbers, lists, objects are not covered. 13 of 246 targets for random hit the 60 cap (counted as 60, which understates random's cost).

## C. Same behaviour, written differently (hand-read, one reader, source cut at 600 chars)
Of 2,128 classes, 281 have >=2 functions; 50 of those are trivial (<20 different outputs); 162 have >=2 package families and different source with >=20 outputs. Random 10 (seed 5), file partc_samples.txt:
| # | functions | my label |
|---|---|---|
| 1 | trim-left: trim, string.prototype.trimstart, underscore.string ltrim | SAME |
| 2 | URI decode: urijs decodeQuery, decode-uri-component, ufo decodeQueryKey | CLOSE (three different bad-input handlers) |
| 3 | json-buffer stringify, keyv defaultSerialize | CLOSE (same on text only; buffers/objects differ) |
| 4 | xss-filters inHTMLData, wordpress escapeLessThan | SAME |
| 5 | json-stringify-nice, json-to-pretty-yaml stringify | DIFFERENT (JSON vs YAML; agree only on plain text) |
| 6 | snake-case, varname underscore | CLOSE (corner rules for digits/caps not checked) |
| 7 | swap-case x3 (locale arg, regex vs split) | CLOSE (unicode / locale) |
| 8 | entities escapeText, mark1russell7 escapeHtml, txt escapeHTML | CLOSE (entities also escapes no-break space; probes had none) |
| 9 | lcFirst, decapitalize, unCapitalize (11 functions) | SAME |
| 10 | Emitter, extractErrorMessage, checkWrap | DIFFERENT (all return a text input unchanged; nothing else alike) |
- **C PASS LINE FAIL:** 3 SAME of 10 (line was >= 8). 5 CLOSE, 2 DIFFERENT.
- Meaning: "same output on 450 probes" is NOT the same as same behaviour. Twins are mostly "same on the probe set, different at the edges", which is exactly the taste question (what is the difference?). These are the ambiguities a question-asker cannot remove with this probe set: it needs probes aimed at the pair (e.g. nbsp, bad percent code).
- Not tested: running the pairs on new inputs to confirm. Hand check is one reader and only the start of each source.

## Does not show
- That it works for open-ended intent (real wishes in words), for functions with several inputs, or with a noisy human.
- That max-disagreement finds elegant code: it finds behaviour only.

## 3 best next ideas (all untested)
1. Pair-aimed questions: when only twins remain, generate an input that splits them (search over strings by running both) and ask that. Turns Part C's CLOSE pairs into found differences; this is also the "what is the difference" part of taste.
2. Mix: ask 2 max-disagreement questions to narrow to <= 20 candidates, then show the candidates' answers on one input and let the human pick ("which of these did you mean?"). Cheaper for a human than writing outputs.
3. Choose laws by information (like the best question) instead of at random, and test them on the tail targets where examples fail (mean excess 101 vs 57).

## What would make me drop this line
If with an open pool (code not in the pool, or a noisy/partial answer) max-disagreement falls under 2x random, or if humans cannot write exact outputs, then the question game is a lab trick. Also if pair-aimed questions (idea 1) cannot separate the CLOSE twins, the "same but different" part is not reachable by asking.

## Safety
One Python process, single thread, small RAM; no downloads, no new third-party code run (only stored fingerprints and laws read). Nothing outside fork_az/taste/t3 changed. No money, no GPU, Ilvera OS untouched.
