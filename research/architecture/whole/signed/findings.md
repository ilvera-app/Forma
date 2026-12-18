# Can we infer all the roles when their combination is unfamiliar?

[Original questions](protocol.md) · [Frozen decision](final.md) · [Method lock](method-lock.json) · [Predictions](held-outputs.json) · [Scores](held-assessment.json) · [Earlier development](assessment-all.json)

**The full composition test failed.** The five-seed primary predicted the complete set of tables and 22 structural operation flags on 632 of 1,034 validation examples from [Spider](https://huggingface.co/datasets/xlangai/spider). That is 61.12% against 90% required. It missed three explicit exclusions out of 97 and added five. The best simpler learned control got 323 complete. Removing the tree links between operations left 629, a difference of just three with a grouped 95% interval spanning −1.02 to +1.56 points. The tree has no demonstrated advantage here.

The worst failure was concentrated in **50 unseen combinations of familiar operations**. The primary selected the right tables on 32 of them and recognized all 17 explicit exclusions in this subset, but the complete operation vector was wrong on every example. Even the strongest three-seed variant was fully correct on only two of 50. Changing table order changed zero primary outputs. Reliable identification of individual participants or of one particular bit can coexist with failing combinations.

| Training portion, same three seeds | Development exact /1,419 | Held exact /1,034 |
|---|---:|---:|
| One eighth | 352 | 266 |
| One quarter | 569 | 435 |
| Half | 749 | 556 |
| All | 839 | 638 |

The learning curve is still rising. There is no evidence that simply multiplying the amount of the same training data would resolve the compositional failure. The [component alignment work](https://aclanthology.org/2022.findings-naacl.62/) motivates a change to the supervision and to how the evidence for each operator is localized. Preserve independent evidence for each individual operation before modeling which other operations it often occurs with.

These are structural approximations, not execution accuracy or complete interpretations of the user's intent. The 1,034 cases are the published validation split, not the hidden official test. No real SQL was executed. This did not replace any Chapter 4 test.

Use separate invocations so that an earlier script's Python imports cannot shadow the grader. During the original run the combined command imported a separate module also named evaluate after feature construction. It stopped before scoring. A fresh process verified and scored the original predictions with the intended pinned scorer. There was no change to the forecasts.

~~~powershell
python -B forecast.py all
python -B evaluate.py all
python -B score.py lock
python -B score.py predict
python -B score.py verify score
~~~
