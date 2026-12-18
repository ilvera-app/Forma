# Can Forma follow an edit through an application?

**Chapter 2 development result.** The original position-based experiment failed. A revised observer recovered 180 of 180 field paths on Flaskr's unchanged create route. A simpler marker method tied it. The measurements support a design decision about observation identity. They do not establish independent software understanding.

[Original protocol](protocol.md) · [First run](results.txt) · [Revised results](anchored.txt) · [Stress results](checked.txt) · [Project context](../README.md)

## A trace you can inspect

In a batch of 15 new posts with identical titles and bodies, submission 12 ran sixth. Its title varied with a local variable in blog.py, function create, captured on return at line 81. The matched database cell was the title of post 11. The rendered element was the heading of article label 10. Numbers for requests and article labels start at zero. [Full change patterns and grading keys](checked-sample.json)

We submitted controlled groups of changes using one shared alternate value. Each input had a different pattern of changes across replays. The [decoder](decoder.py) saw those patterns and anonymous coordinates. It kept unique matches across the request, Python locals, stored cells and visible text. A second experiment changed SQLite cells directly in the disposable copy and checked whether the same visible elements responded. A Python local moving together with the input is evidence of association. The experiment does not prove the local caused the write or identify the precise line to edit.

## What failed and what worked

Each batch included five existing posts. The first run used page positions as identities. No complete grouped paths survived in six batches. The page sorts by creation timestamp and positions can shift across replays. The diagnostic then tried to inspect a nonexistent path and raised KeyError. We guarded that inspection after saving the counts. Timing can change this first run.

In the follow-up, the display adapter kept an opaque hash of each article's edit link to align observations within that layer. It never compared the link to a row ID during inference. The grader used the ID in the link and the set of new IDs after each POST. The grading link and display anchor share a source. This is a dependency and limits independence.

| Baseline content | Passive unique text | Unique tags | Grouped changes |
|---|---:|---:|---:|
| Distinct | 60/60 | 60/60 | 60/60 |
| Repeated | 0/60 | 60/60 | 60/60 |
| Identical | 0/60 | 60/60 | 60/60 |

Use unique tags when the app accepts them. One replay tracked all 30 fields in a batch. The grouped method took 10 request replays and 12 storage rerenders beyond setup per batch. It used only change bits. Individual testing would require 30 request replays and 40 storage rerenders for the same candidate sets, a calculated cost. Only the grouped method independently perturbed storage. The experiment supplies the route, input fields, reset and replay schedule, HTML extraction, database schema, stable coordinates and intervention mechanism. The search receives no cross-layer mappings. Anonymous visitors without edit links would need another source of identity.

## Why two agreeing paths can still be wrong

In a fresh identical-content batch we tested every pair of new articles under four simulated reorderings of captured observations. That gives 420 fault scenarios from one batch, not 420 independent application runs. In 105 scenarios both streams consistently exchanged two articles. All four fields on those two articles were attributed incorrectly every time.

| Both streams swapped, 105 cases | Correct | Wrong | Withheld |
|---|---:|---:|---:|
| Change patterns alone | 2,730 | 420 | 0 |
| Check capture labels too | 2,730 | 0 | 420 |

The additional check compares a fingerprint of the edit link and element type captured alongside each measurement with the baseline at that coordinate. It withheld disputed fields. Across all four reorderings it made zero wrong links. **When the value is already attached to the wrong label at capture, four wrong links remain in the negative control.** Removing an intervention pair also left 28 of 30 paths unresolved. Chapter 1 reloaded the reduced model and refused model-only authority. These remain hypotheses.

## Reproduce

Use the [project environment](../README.md). From this folder run the scripts with the project virtual environment. [experiment.py](experiment.py) is the initial design, [anchored.py](anchored.py) runs all six revised batches and [checked.py](checked.py) tests the additional capture labels on one new batch. The Flaskr checkout remains unchanged and each test copy is discarded.

**Next architecture decision.** Keep identity and origin evidence alongside each observation. Separate a link inferred through intervention from a claim verified by an independent source. [Anonymous-view follow-up](../identity/README.md) measured what remains identifiable after removing edit links. A correct refusal to identify indistinguishable articles counts as uncertainty, never as successful recovery.
