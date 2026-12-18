time: 2026-11-24T02:59:35.572Z
source: agent-aa675ffea00900ce5.jsonl
(helper output, saved verbatim; not owner text)

Loop finished (about 2 h). All work is in C:\Users\ilver\Desktop\AI\model\innov\ (e31..e38 scripts, LOG.md lines, e32/ for the learning-curve models). Python 3.12 and Node were used. At most 2 processes ran at once. I killed one of my own runs (e31, which was too slow) and nothing else.

I do not recommend more hand rules or gates. Every experiment below is about the learned, concept-level part.

NEW LOG LINES (full text is in model/innov/LOG.md)
- E33 (identify a concept by statements only): of the 48 library concepts, 1-4 random statements give a unique concept 69-77% of the time.
  - All statements: 83% unique. The table alone: 87.5%.
  - Four of the six leftover ambiguities are twins that differ only in param-vs-input (same behaviour).
  - Laws were not used as extra evidence, only the mined statements.
  - Weak evidence: 48 concepts, about 3.7 statements each. A bigger library would be more ambiguous (untested).
- E32 (learning curve): the thinker was trained on 10%, 30% and 100% of the train graphs, with the same 2000 steps, the same vocab, and one seed.

  | metric | 10% | 30% | 100% |
  |---|---|---|---|
  | CUT joint top-1 | 0.474 | 0.564 | 0.651 |
  | REALISE | 0.754 | 0.815 | 0.885 |
  | child-statement F1 | 0.665 | 0.733 | 0.771 |
  | REUSE top-1 on calls | 0.43 | 0.55 | 0.65 |

  - CUT is still a straight line in log data, about +0.09 per x3.
  - Child-statement F1 flattens near 0.8 (the frequency baseline is 0.656).
  - A rough x10 extrapolation on the same generator gives CUT near 0.8. This is not a promise.
  - All data is template-made, so this shows more data helps the learned part, not that real repos behave the same.
  - 2000 steps on 100% (0.651) beat the old 6500-step run (0.639), so data is the limit, not training length.
- E35 (what carries the thinking): at test time I removed parts of the trained thinker's input.
  - CUT was 0.641. Without statements it was 0.580, without table tokens 0.584, and without both 0.390.
  - Statements and table carry the same meaning (redundant).
  - Child-statement F1 was 0.787, and still 0.734 with nothing left. That prediction uses mostly the op and type prior, not the parent's statements.
- E31 (first version, coarse): a small MLP predicts a child's statement signatures (37 literal-free ones) with micro-F1 0.80, against 0.64 for the frequency prior and 0.44 for copy-parent.
  - That evaluator was weak: even the true statements shrank the bank only to 68%.
  - This is corrected by E36.
- E34 (first version): the first zoom-by-conflict attempt, with those literal-free statements, saved only 17.5% of checks at the same final result. The oracle gave 26%.
- E36 (corrects E31): true child statements, including literal ones, checked with the real spec checker on 2161 held-out child slots, with no table.
  - The true child is kept 99.6% of the time.
  - The candidate bank shrinks to 24.6%.
  - A single survivor, always the right child, appears in 39.7% of slots.
  - So the statement language can realise a child.
- E37 (learned concrete statements): an MLP predicts which of 121 concrete statements, literals included, hold for a child. They cover 93% of child statements. F1 is 0.79 (frequency prior 0.65).
  - At tau 0.5, 16.3% of children are pinned and right by statements alone. The frequency prior pins 1.3%. The oracle pins 33.5%.
  - Work with fallback to the whole bank is 0.71 of refine-all, so 29% is saved at the same final result.
- E38 (zoom by statement conflict, redone): a cascade tries a strict statement filter first, relaxes if the true child is lost, and ends with the whole bank.
  - It saves about 31% of checks at the same final result (tau .3>.7>full is 0.686 of the work). The oracle saves 63%.
  - Caveat: "true child in survivors" stands in for the composition check. I did not re-run composes.
  - Only the 2161 of 3296 slots whose true child is in the hand-written bank are counted.

TOP 3
1. E36/E37/E38: statements as the language of thought work. Exact statements pin 40% of children with no code search and no table. A small learned model predicts concrete statements and pins 16% alone (13x the frequency prior). A cascade saves about 31% of the checks at the same result, with an oracle ceiling of 63%. The gap to the oracle is statement prediction. A better predictor, with more real data and parent context that actually matters, is the lever. This needs real-repo data to confirm.
2. E32: more graphs help the learned part clearly (CUT +0.18 per x10 data, no flattening yet; child-spec flattens near 0.8). So model/data and real repos are the right lever. Do not retrain longer on the same data.
3. E35 plus E33: statements and the table are redundant carriers of meaning (removing one costs about 6 points, both 25). Statements alone identify about 70-83% of 48 concepts. The thinker's parent-to-child statement prediction mostly uses the op/type prior, so the next real gain must make parent statements matter (more data, harder training signal).

Caveats: E31 and E34 should be read through E36-E38, which replace them. All numbers are one seed, on template-made toy and repo data, with a hand-written candidate bank.
