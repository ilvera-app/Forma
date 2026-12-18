# PL pass lines (written 2026-12-06 BEFORE any result number; everything here is a PROPOSAL)
Tool: semantic diff = run two versions, find inputs where they differ, split into classes by input features, shrink one example per class, describe in plain words by fixed templates, give a verdict.
Seen before writing: E6 report numbers (48.1% union, 46.8% search alone), N5 baseline (longer = fix 82% on 142 usable pairs).

## Find rate (1,012 verified real pairs)
- F1: the tool alone (same stream and budget as the E6 search: 6 s, 50,000 inputs, plus up to 3 s extra to collect more) finds a difference in >= 46.8% (= E6 search alone). Reported also as union with the old generic probes (E6: 48.1%). I do not tune after the number.
- F2 (control, hard): tool on a function against ITSELF (100 twin members): 0 false differences. Any false difference = FAIL.
- F3 (control): tool on a random unrelated pair (100): finds a difference in >= 95%.
## Twins (100 pairs from night2/a pool, same output on all 450 old probes, different packages, different text)
- T1: report share where the tool finds a difference (no line; it is a measurement of how "same behaviour" the old label was).
## Minimality
- M1: median size of shrunk example (characters of the printed arguments) <= 12, and median size drops to <= 50% of the size before shrinking.
- M2: among single-text-argument examples of length 2-3, at most 10% have a SHORTER differing text of the same class (checked by trying all shorter texts up to length 2 over ~60 characters).
## Descriptions (hand check, 40 random descriptions, one reader = me, the same one who wrote the tool; weak)
- H1: >= 36 of 40 (90%) are TRUE (the sentence matches what the two versions really do on that example).
- H2: >= 30 of 40 (75%) are USEFUL (a person reading it learns what the change is about, without reading code).
## Taste (which side is the fix?)
- K1: predictor "the side that handles more classes (other side throws/undefined, this side returns a value) is the fix": on pairs where it gives an answer (not tie) accuracy >= (longer=fix accuracy on the SAME pairs) + 3 points, AND above the 97.5th percentile of the shuffled-label control, AND answers on >= 100 pairs.
- K2 (reported, no line): accuracy and coverage of the same predictor, longer=fix on all 1,012, and the combination.
- Controls: swap labels (accuracy must become 100 - acc, sanity), 2000 random label shuffles, random pairs.
