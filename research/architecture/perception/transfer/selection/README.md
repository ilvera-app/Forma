# Does recording an input make it necessary?

13 December 2026 · [Protocol](protocol.md) · [Measured counts](scores.txt) · [All trials](runs.json) · [Original transfer](../README.md)

**Decision. Stop input-selection experiments here.** Keep selective probing as a way to propose correspondences. Reject the selector as an authority for confirming identity. The next design task is how project memory retains a required condition even when nobody has found its evidence yet.

## One experiment, four conditions

We supplied a Django writer, two possible values per control, the ability to change them, a readout of new SQLite rows and a grading definition. The 64 positions were shuffled. The [selector](select_inputs.py) received no role names, count of relevant controls, actor mapping, grades or condition label. It reused the previous generic observer's JSON decoding, equality and one-hop foreign-key joins. The experiment is assisted and examines one existing library.

The selector starts with two writes using opposite choices. It groups controls whose values changed together with a stored field. It splits tied groups with another write and repeats until the matches are unique, a probe repeats or it reaches eight observations. The choice of the row shape covering the most distinct groups is an engineered assumption. Testing exposed its weakness.

| Condition | Exact selections out of 6 | Valid saves found out of 12 | False matches out of 48 negative checks |
|---|---:|---:|---:|
| Ordinary, with independently variable copies | 6 | 12 | 0 |
| Actor always tied to its copy | 0 | 0 | 0 |
| Incidental creation time also persisted | 0 | 0 | 0 |
| Actor absent during calibration | 0 | 0 | 30 |

Each condition had six shuffled batches. Each batch used ten cumulative readbacks. Across the 240 checks the selector returned 12 correct positive matches and 30 false ones. It missed 36 valid saves. Withholding when aliases could not be separated was appropriate and still incurs a miss. No candidate authorized a write.

In ordinary batches, groups of two, four and eight needed three, four and five writes respectively, twice each. The adaptive policy used 24 observations total against 48 for assigning every position a binary code. Both recovered all six sets. Passive and equal-budget random probing recovered none. The random result describes six seeded trials. The supplied five-input reference used the earlier mapping and needed no new calibration. It got all 240 checks right. In total the harness made 300 distinct calibration writes across policies, caching shared probes.

## Why the difficult cases matter

With the time field recorded, the selector included it in all six batches. The same save then failed to match because the time differed. When the actor was absent during calibration, the selector omitted the actor. In batch 18 the first wrong-account row still matched after four further mismatched writes. This repeated in each of six batches. The 30 errors concern six distinct wrong records. When the genuine row appeared there were two possible matches and the selector withheld both. More systematic probing also failed on these cases.

The results establish that reproducing observed values cannot by itself determine which fields define the user's claim. An unobserved requirement and an irrelevant control can leave identical evidence. The test deliberately varied those conditions. No production error rate is implied.

## Architecture handoff

For the ongoing draft example, store the requested claim, why each condition is required, the candidate mappings, where evidence came from, which tests distinguish the candidates, what is unresolved and which commitments depend on it. Track incidental context separately. Loss of evidence changes the condition to unknown. Only a justified change of the goal may remove the requirement. In this example the actor matters because a person asked about their own save. Time matters only if the question depends on when it happened.

This is a proposed interface. It does not solve independent intent interpretation or verify an actor. Chapter 2's independent transfer gate remains open. Move the design discussion to Chapter 3. Revisit these frozen failures when memory and intent can supply the missing distinction. No further selector optimization is justified on this test.

## Reproduction

Use the [transfer environment](../README.md) with assertions enabled. Run bench.py followed by score.py using python -B in this directory. The [driver](bench.py) verifies the protocol, selector and previous mapper digests. Native object history grades are read after each prediction. The [scorer](score.py) compares identities and distinguishes misses from incorrect matches. The 114 original files retained their hashes. No frozen selection code was changed after the evaluation. The runs are development cases and share the same driver, library and task family.
