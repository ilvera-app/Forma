time: 2026-11-24T03:19:45.245Z
source: agent-ada5065938f7504c6.jsonl
(helper output, saved verbatim; not owner text)

E39-E42 are done and logged in model/innov/LOG.md (scripts e39.py, e40.py, e41.py, e42.py, e39lib.py in model/innov). I did not use the full 2.5 hours. All numbers come from model/data (train 114k child slots, held-out 11.3k). E40 and E42 use a proxy pool, not the real bank (see their lines). E39's two models were each trained once, with no shuffled-parent control.

New LOG lines:
- **E39 (do parent statements matter?):** Yes. Child-statement F1 is 0.667 with op/type prior only and 0.775 with parent statements added. The gain is mostly recall (0.57 to 0.75) at the same precision (about 0.80). The copy-parent baseline is 0.40. On the "hard" subset (op/type groups with at least 3 different child statement sets in train) the numbers are 0.658 and 0.770. The hard subset covers 92% of held-out slots, so it is a weak mask. I did not need a special pair-contrast training signal. This answers the E35 warning: at 12x data, parent statements add 10.8 points.
- **E40 (E37/E38 re-run):** Pinning rose toward the oracle, measured with a proxy. I did not rebuild the TS bank. The candidates are the distinct held-out child behaviours with the same type and input signature. A single right survivor happens in 26% of slots with the parent-aware model at tau .5, against 14% prior-only and 56% oracle. That is about 47% of the oracle, the same ratio as E37 (16 of 33). At tau .9 it is 17% with the true child kept 98% of the time. The absolute numbers are not comparable to E37.
- **E41 (statement reasoning by mined rules):** I mined 790 rules of the form "(op, slot, child type) plus one parent statement implies a child statement". Each holds 100% on train with support of at least 20. On held-out they reach precision 0.999 and recall 0.403, with no neural net. The parent-statement rules add 8 points of recall beyond the prior-only rules (0.326 to 0.403). Example rules: neg with parent le(res,0) gives child ge(res,0). For lcat, a parent with len = len(in2)+1 gives a first child that is sorted with length 1. I did not mine cross-child rules such as last(A) <= first(B).
- **E42 (wild: deduced tier vs guessed tier):** The rules alone are safe, keeping the true child 99.8% of the time, but they shrink the pool only 8% and pin 7%. The learned guess does nearly all the pinning (26%). Adding rules to the learned model changes almost nothing (17.7% vs 17% at tau .9). So "prove first, guess second" costs nothing but gains no power. The rules' value is explanation, because each step is a readable, checkable implication.

Top 3:
1. **E39:** parent statements are worth +10.8 F1 over op/type at 12x data. This is the strongest result and fixes the E35 concern.
2. **E41:** 790 exact rules state 40% of child statements at 99.9% precision, with no neural net. This is a small, showable "reasoning in statements" layer.
3. **E40:** parent-aware learned statements pin 26% of children right, which is 1.9x the prior-only 14% and about half the oracle. The remaining gap is mostly statement recall, so the next lever is better recall, not the rules.

Next step I would suggest: re-run E38's cascade (strict threshold first, then relax, whole pool last) on this proxy. The real hand bank on model/data items is the stronger test.
