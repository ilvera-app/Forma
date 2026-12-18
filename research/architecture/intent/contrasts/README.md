# Forma · What would change the answer?

13 December 2026 · Chapter 4 design proposal · [Derivation and learning objective](math.md) · [Earlier model](../mathematics.md) · [Unchanged gates](../contract.md)

**A successful first attempt can hide a misunderstanding.** I propose that Forma learn how a person's judgment changes across related possible outcomes, and how a later message changes that relationship. The first challenge is finding a situation that separates two plausible readings.

## One failure we can explain

> Make a backup of Lotus. Don't do that for Aspen.

The [saved proposal](../assurance/review-evidence.json) at index 361 asks for the Lotus backup and prohibits editing Aspen. The [written target](../assurance/guards.txt) prohibits backing up Aspen. Treating the two operations as independent gives the following differences.

| Imagined outcome | Saved reading | Written target |
|---|---|---|
| Back up Lotus alone | Fits | Fits |
| Also back up Aspen | Fits | Violates |
| Instead add an edit to Aspen | Violates | Fits the listed conditions |

Seeing a successful Lotus backup teaches very little about Aspen. The other two outcomes reveal both a missed restriction and an invented one. These are abstract tests of listed conditions. An unlisted action has **no implied permission**. No operation was executed.

## What the archive tells us

I matched all 432 texts to their original signed labels and stored predictions. For this calculation each listed action is required, each listed prohibition binds, and unmentioned actions are free **inside the formula**. The first plan contains only the proposed positive actions. This interpretation deliberately ignores feasibility, order and unexpressed conditions.

| Of 432 saved proposals | Count | What exposed the problem |
|---|---:|---|
| Exact signed set | 349 | No mismatch in this representation |
| Same action required and forbidden | 12 | Internal consistency alone |
| Consistent, first plan fails the target | 35 | A judgment on that plan |
| Consistent, first plan passes despite wrong reading | **36** | A judgment on a changed plan |

A separate count finds 381 correct positive sets, including 32 with wrong restrictions. Seven of those 32 contain contradictions. These counts overlap the table. Thirteen rows have unresolved references, retained here because the comparison covers only explicit signed sets. An exact set gives no credit for resolving an open reference.

### How much would Forma need to inspect?

After the 12 contradictions, 420 proposals remain, with 71 mismatches. I chose hypothetical changes from each proposal and the stored evidence channels, then graded them with the authored target. The original fixture has three padded target slots and twelve supplied action types. One probe judges one plan. Counts include the initial plan for every row, with no early stopping.

| Change one thing at a time | Probes | Mismatches missed out of 71 | Rows with no acceptable plan |
|---|---:|---:|---:|
| Only actions and targets already bound in the proposal | 1,047 | 2 | 26 |
| Include rejected restriction candidates | 1,108 | 1 | 21 |
| Recombine observed actions with observed targets | **1,357** | **0** | **18** |
| All 36 slots | 15,540 | 0 | 2 |

This is a **post-hoc diagnostic using the answer key as judge**. I designed the recombination check after inspecting the misses. It yields no new accuracy score. Comparing two already labeled sets directly would be cheaper. The purpose is to learn what kind of feedback could distinguish them if the target were hidden.

- “Install Cedar, not Lotus.” One channel mentioned the wrong operation on Lotus. Another knew the operation on Cedar. Crossing their parts exposed a useful question about installing Lotus. It supplied no answer.
- In the 18 cases with no acceptable plan, the small check omitted 20 target actions. Every answer was negative. A learner could detect failure while lacking a single example of success.
- Even checking all individual changes failed to find an acceptable plan twice. One example asks to compare speed on **two** targets. Starting from no measurements, adding either one alone still fails.

[All 83 discrepancies and probe counts](plans.json) · [Recount and finite proofs](plans.py) · [Earlier frozen results](../assurance/README.md)

## A second failure happens even with perfect individual predictions

Imagine one record with the requested author and a different time, and another with the requested time and a different author. Suppose each has a 50% chance of counting.

- Under one belief, the person cares about the author alone or the time alone. Exactly one record counts in every case.
- Under another, the person requires both details or accepts either detail. Exactly one record counts in **zero** cases.

Each pair of rules is equally weighted. The separate probabilities are identical. The correct prediction for the pair changes from 100% to 0%. I checked the example against all seven saved Git windows and their tag counterparts. The two added rules are hypothetical. The original three rules are distinguishable in the old test. Nothing here changes the old five false links or establishes why the reader made them.

[Exact calculation](linked.json) · [Reproduce it](linked.py) · [What the result means for training](math.md)

## The design decision

Keep the existing project graph, memory, evidence and authority checks. Change what Chapter 4 should learn to predict. A shared internal state should support several possible futures under the same brief, retain the reasons a choice could change, and update the right parts after a correction. Give Forma a way to ask for a missing successful example when every theory it can currently express fails.

**Next test.** Use the [already proposed 64 prefixes and eight delayed reveals](../training-design.md) before fitting again. For each situation, identify an acceptable outcome, a nearby violation and an interaction that individual changes can miss. Record who can judge each difference. If the person is still deciding, preserve that fact. Seek independent judgments where the evidence is missing. Keep these development examples out of qualification.

**Stop** if the system needs the hidden target to propose alternatives, turns a report into an assignment, loses a restriction on revision, or declares certainty without evidence. The [full test design](math.md) separates information limits from learning failures. No model was trained, no benchmark changed, and Chapter 4 remains open.

Run `python -B plans.py` and `python -B linked.py` here with Python 3.12. They print JSON for comparison with the saved files. They read the earlier artifacts without importing the training pipeline.
