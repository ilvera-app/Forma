# One observer can reason forward and backward

14 December 2026 · [Protocol](protocol.md) · [Proof and assumptions](algebra.md) · [What was measured](measurement.md) · [Recorded results](outcomes.json)

**Retain the conditional inference and the explicit unknown.** With 24 probes and the baseline, the observer recovered every in-scope active dependency on two installed software interfaces. From partial replies it established 208,678 of the 209,570 input facts that actually followed from the visible data, with zero unsupported assertions. It left 892 identifiable facts and all 110,110 ambiguous facts unresolved. This counts repeated conditions across masks, corrupted and clean calibration, and two overlapping views. It gives no estimate of success on an unknown new project.

**The clean interfaces were easy.** After scoring, an additional ten-probe control that assumes a change happens when *any* implicated input changes recovered even the Git checksum. It won the clean complete-output comparison. The benefit of the new method is a checked limit on arbitrary pair interactions, ambiguous inputs and faulty observations. Do not claim a general superiority to simple models or claim discovery of nonlinear effects in these programs.

## What was observed

The [adapters](interfaces.py) built disposable Git commits with independent variations of author name, address, time, committer name, address, time, subject, body, file name and bytes. A package experiment varied name, version, maintainer and author names and addresses, URL, license, description and keywords. Adapters and input switches were supplied. Only anonymous changed-vs-baseline bits entered [fitting](observer.py). Git 2.52.0 and setuptools 78.1.0 produced the observations. No project code or live package changed. The actual calls are [git format-patch](https://git-scm.com/docs/git-format-patch), [git mailinfo](https://git-scm.com/docs/git-mailinfo) and a [package metadata](https://packaging.python.org/en/latest/specifications/core-metadata/) round trip.

| View | Active in-class functions recovered | Total channels explained | Input facts with all replies | With masked and one wrong reply |
|---|---:|---:|---:|---:|
| Patch | 10/10 | 17/18 | 5,497/5,497 | 3,091/3,216 |
| Patch plus parsed mail | 21/21 | 35/36 | 6,993/6,993 | 5,807/5,924 |
| Metadata | 10/10 | 19/19 | 9,990/9,990 | 3,079/3,079 |
| Metadata plus readback | 20/20 | 38/38 | 9,990/9,990 | 7,869/7,869 |

There are 999 new input states per view after removing the 24 probes and the reference. The table shows one copy of the experiment. Fitting with one flipped and one missing bit per channel recovered exactly the same maps. The intervening single-fault regimes and every timing are in [outcomes](outcomes.json). On every one of the 31,968 inverse queries the returned facts agreed with exhaustive search over the *usable* evidence. The denominator for the table above includes even the excluded checksum. In an ordinary patch the author line can change due to a new name or address. Parsed mail separates the two. Neither can generally tell who committed it. The package readback is a second view of a common origin, so the one-wrong-channel trial cannot protect against a shared false origin.

One line of the patch responds to all ten switches. Its hash is never predicted as a local function. This means zero complete Git vectors even though every *asserted* cell was right. The package views each reproduced every complete vector. No input state can be reported as fully identified just by assigning a default committer.

## Controls and why the assumption matters

- The [designed probes](design.json) give minimum distance four among 236 possible maps. All 20 equally sized random designs gave distance zero or one. With damaged calibration, random probes recovered 1,124/1,220 active in-class relationships. On paired full-read trials they yielded 985 unjustified input decisions, including 495 outright wrong ones. The fixed design yielded none. [All trials](comparisons.json) · [Aggregate checks](control.json).
- Single-probe sensitivity with a uniqueness requirement cannot decide whether a unary dependency is actually suppressed by a second input. A [stronger post-score control](control.py) imposes a disjunction, bypassing that uncertainty. It got all 989 paired complete outputs right in each view using ten single toggles. Only 56/236 possible local functions obey that rule.
- The extension to high-degree disjunctions cannot retain the same error guarantee with distinct probes. The disjunction of all ten inputs differs from the disjunction missing just input i **only at the one-hot setting i**. Even all 1,024 settings have distance one. An unmodeled function can also agree at every selected setting and differ only elsewhere. The [planted defect](boundaries.json) did this and produced a false input assertion. Software must supply stronger evidence of the class or preserve uncertainty.

## Costs and replay

Calibration calls took 27.94 seconds for Git and 5.34 seconds for packaging including setup. Fitting the eight maps took 32.85 ms. Producing all 1,024 settings in separate processes took 555.82 and 235.43 seconds respectively. All-input inverse p95 took 98–209 microseconds per clean response across the four views on this host. The slowest of the four masked and corrupted clean-calibration p95 values was 4.58 ms. [Abstract checks](boundaries.py) covered 141,836 calibration fault patterns, 34,146 small complete queries, 7,600 sampled queries with exact comparison and 200 larger cases up to 128 inputs. These timings include contention.

The [freeze](lock.json) preceded software responses. [Models](models.json) and their [digest](milestone.json) preceded the remaining configurations. The complete repeated calibration had to match byte for byte. The first call of the grader stopped before scoring because Python tuples in the new fit were compared to lists in the JSON file. The [round-trip repair](replay.py) preserves that code, serializes the fitted object as at freeze time and checks both the exact JSON form and the restored immutable values. [Eight checks](roundtrip.json). No forecast, tolerance, denominator or data changed. To reproduce timings use a clean copy of this folder with the same Python files, protocol, algebra and measurement plan. Run design.py, boundaries.py, observer.py freeze, interfaces.py study, observer.py calibrate, interfaces.py held, replay.py, control.py in that order. Existing records reject overwriting with new timing values.
