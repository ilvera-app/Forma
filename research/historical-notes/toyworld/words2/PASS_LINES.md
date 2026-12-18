# Words2 pass lines (written BEFORE the final test run; not changed afterwards)

Setup fixed before the run: same test sets as words1 (clear depth 1-6, ambiguous depth 2-5, programs not in the old training set and
kept out of the new training data). Template sentences, not real English. The "person" is simulated: it answers with the TRUE program's output.
K,floor and flag threshold are chosen on the separate validation set only. Beam k=8, probability floor -12 (as words1).
"Silent wrong" = the final accepted wish has different behaviour from the true program (256 cells) and no "can't" was shown.
"Answers" = concrete cases the person had to answer (every case shown counts, yes/no or a value).

- P1 (the key line): with K=3, silent wrong <= 1% on clear depth 1-4, AND <= 1% on ambiguous depth 2-4, AND <= 1% on the mix of both.
- P2: with K=3, answers per sentence: mean <= 4 on the in-range mix (clear 1-4 + ambiguous 2-4); 95th percentile <= 8.
- P3: true wish kept (final wish behaves like the truth) >= 90% of the in-range mix with K=3 (the rest must be visible "can't").
- P4: silent wrong falls as K grows (K=1 > K=2 > K=3 >= K=5 in the in-range mix), reported as a table.
- P5 (flag): at the validation-tuned entropy threshold, ambiguous flagged >= 60% and clear flagged <= 10% (words1: 31% / 4.3%).
- P6 (reader): clear top-1 wrong <= 10% at depth 4 (words1: 26%). Depth 5-6 reported, no pass line (expected to stay bad).
- P7 (deeper): on clear depth 5-6 with K=3, silent wrong reported (no pass line); a visible "can't" is better than a silent wrong.
