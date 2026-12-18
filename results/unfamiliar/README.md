# Transfer pilot · 15 December 2026

**Keep the new policy optional.** Forma now solves more unfamiliar utility functions. A simpler selector with the same operations captures most of the gain. The student also makes more wrong proposals. The earlier coding replay regressed. Neither result supports another eight-hour run yet.

[Try it locally](../../README.md#experimental-transfer-preview) · [First protocol](../../studies/TRANSFER_RUN.md) · [Teacher design](../../studies/TRANSFER_METHOD.md) · [Second protocol](../../studies/CROSS_API.md) · [Audit](audit.json)

## What changed

The previous [continuous run](../training/streaming/README.md) improved choices among generated alternatives. When no correct program was in the candidate list, a better ranking could do little. The separate intent reader received no training updates in that run.

The [new teacher](../../studies/outside_teacher.py) runs candidate expressions on extra training inputs. It contrasts expressions that agreed on the first examples but differed later. Four-way predictions on withheld training situations identify mistakes to emphasize in the next fit. Of 1,350 situations with competing programs, 107 came from the earlier training partition and 1,243 were synthetic. The teacher used 20,618 candidate labels and gave more weight to 293 mistaken decisions. Its learning signal comes from the internal expression evaluator. The actual emitted Python is checked separately. [Training receipt](ranking.json)

The experimental student uses a [larger set of Python operations](../../forma/apprentice.py), including transformations of strings, sequences and numbers. It groups equivalent intermediate results, searches for combinations, then predicts which observed matches are likely to survive. The simple control chooses the shortest among the same candidates. Both sort input examples for repeatability. This is a separate fitted policy with a fixed grammar. The eleven-question core remains unchanged.

## Independent coding results

Each function gets two to ten examples. We withhold at least one distinct input. The proposer receives anonymous values and no task name, implementation, target code or description. A pass requires the emitted Python to match all supplied and withheld outputs under strict types in the isolated guest. Every hold is unsolved.

| Method | Python packages · passed / 138 | Wrong | Ramda · passed / 54 | Wrong |
|---|---:|---:|---:|---:|
| Original anonymous search | 18 | 16 | 6 | 7 |
| New search, simple selection | 34 | 26 | 18 | 15 |
| New search, learned selection | **35** | **25** | **20** | **13** |

[Python predictions and execution](programs.json) · [Ramda predictions and execution](cross/programs.json)

- The new policy made 60 and 33 proposals. It held 78 and 21. Against the simple control, it gained five and lost four on Python, then gained three and lost one on Ramda. The paired two-sided tests give p = 1.0 and 0.625. There is no clear advantage for learned selection alone.
- The same nominal cap of 420 attempts applied to each method. The new search actually used all 57,960 and 22,680 attempts respectively, while the original used 38,781 and 8,659. Ranking also cost 8,720 and 2,664 simulated calls. This is a coverage gain at additional cost. No speed claim.
- The initial Python trial contained 554 visible and 363 withheld calls. Of the 138 functions, 122 came from PyDash. On the 109 tasks with multiple withheld examples the original passed 9 and the student 22. Among examples with varying visible outputs, the original got 15 of 122 and the student 30.
- The second trial used 245 visible and 162 withheld calls. It measures Python implementations of behavior illustrated by JavaScript tests. The frozen coding weights were reused. Excluding function names that overlapped the first trial left 38 tasks. On those, passes went from 3 to 13. One concrete example is Ramda's slice, where the generated Python used the appropriate input roles and passed 13 withheld calls.
- With examples reversed, the student passed in both orders on 35 and 20 tasks against the original's 17 and 4. Canonical ordering makes the student's code repeatable. It can repeat a wrong answer too. The simple control also produced identical code in both orders.

### What the published examples missed

Three first-trial programs lost grouping around boolean negation when printed. They remain failures in the original score. The printer correction preceded the Ramda run. [Rechecking the three exposed cases](smoke.json) verified the supplied examples. No revised Python score replaces the first one.

The [additional PyDash check](extra.json) could independently reproduce the original behavior for 17 of 122 functions with sufficient new calls. It used 666 additional calls in the guest. The student retained 9 of its 12 earlier successes on this small subset. The simple method retained 9 of 13 and the prior 3 of 7. Missing dependencies and incompatible reference behavior limited coverage. This check is exploratory.

The [previously seen 161-task replay](replay.json) is a serious warning. The experimental selector solved 24 with 16 wrong against 20 with 20 wrong for its simple counterpart. The full agent had solved 40 with 27 wrong and had access to the request wording. The experimental method used only examples in this replay. It gained eight earlier misses but lost 24 earlier successes. It should not replace the agent.

## Intent and consistency

The learner ranks which function a human description refers to among the symbols in the same library. Exact identifiers are masked in the evaluation text. This is a narrow test of intent. It does not evaluate arbitrary requests with multiple changes, prohibitions, timing or authorization.

The first reader trained on 414 earlier prompts and names with competing candidates. On [663 function descriptions](intent.json), it selected the right name 181 times, compared with 146 for the original encoder and 171 for a simple lexical and semantic blend. For 182 genuinely shortened descriptions, it was correct on both versions 34 times, versus 27 and 36.

A [second training run](cross/intent-training.json) used 840 descriptions from installed NumPy, SciPy and scikit-learn modules, with confusing alternatives from the same package. It examined 41,042 pairings. We reserved NetworkX, SymPy and Ramda and removed normalized evaluation names from this training pool. The two-view reader averages the opening sentence and whole description when both are available. When given only the opening sentence, it cannot access omitted text.

| Reader | Correct function / 615 | Correct on both lengths / 373 changed descriptions |
|---|---:|---:|
| Frozen language encoder | 175 | 74 |
| Simple blend, two views | 252 | 141 |
| Earlier trained reader, two views | **281** | 155 |
| Second trained reader, one view | 266 | 144 |
| Second trained reader, two views | 275 | **156** |

[Results per library](cross/intent.json) · [Data versions](cross/sources.json)

The strongest earlier reader beat the new one on full descriptions. Most of the consistency improvement came from comparing views. The new reader kept the same answer on 316 of 373 changed descriptions. Only 156 of those stable decisions were correct. The second reader got 143 of 180 on NetworkX, 100 of 180 on SymPy and just 32 of 255 on Ramda. A missing import in the scorer was fixed after predictions were frozen. The [prediction script as run](cross/locked.py) is preserved.

## How the parts fit

The [retrospective audit](audit.json) joined the sealed results on functions with both a description and a coding task. A correct result requires selecting the intended function and passing its withheld calls. On Python, the original pairing got 2 of 108, the simple pairing 7, and the first learned pairing 8. On Ramda these were 0 of 52, 2 and 5 using the second two-view reader for the learned pairing. This intersection of earlier predictions measures neither autonomy nor the success of a project edit.

The [live preview](../../forma/tryout.py) connects role selection, owned examples, program proposals and fresh guest verification. It keeps original files intact. The [ferry check](smoke.json) selected the charge function, passed 225 more inputs and withheld the proposal when its file was protected. This is an authored integration check.

## Data boundary

- [PyDash](https://github.com/dgilland/pydash/tree/7e23b4aa7704a569f30270c093ebd11090f17f71), [Toolz](https://github.com/pytoolz/toolz/tree/451af60dec590a6010e2babdbf391ea8f815122f), [Boltons](https://github.com/mahmoud/boltons/tree/d31d821d56c8f7756af9c30a864077f2e5855321), [More Itertools](https://github.com/more-itertools/more-itertools/tree/a54fa18cd4c8be04382216eb026ec686fda69e3d) and [Funcy](https://github.com/Suor/funcy/tree/5c7f52591297cc9534d9a1491db5943c46832325) supplied the [first study](data.json). More Itertools had eligible description matches but no eligible coding cases.
- [Ramda](https://github.com/ramda/ramda/tree/f4b2e35ff433e18c751326b82acc3c6ab3585e18) supplied the [cross-language study](cross/data.json). We statically read direct literal tests. No JavaScript was executed. In the first study, visible input types and repository test formats informed the available operations. Expected outputs of later calls were excluded from fitting and ranking.
- These are local adaptations. Earlier exposure of the imported language sensor to public text is unknown. A correct result on a short test list does not establish general correctness. The data are now exposed. Use fresh projects for any future qualification.
