# Checkpoint 01 · Plan before scoring

12 December 2026. No new cognitive regions. Candidate mathematical unit is a versioned claim with references to exact evidence, plus a learned vector that can be replaced. The fixed part carries identity, scope, origin and dependency links. The learned part may be wrong. Its only authority here is to forecast observable outcomes.

## Learning test

Archive PROJ2, previously studied. For each of 5,407 JavaScript functions reveal 16 outputs chosen from columns 0–479 by NumPy seed 2357. Hold out 128 distinct pairs from the remaining 2,006 positions, using the same generator. Forecast whether each pair agrees and whether the first output is a string. Those are two separate questions on the same memory. Use the same positions across functions. No source, names or target observations in inputs. Split by package SHA-256 first four bytes modulo five, train 2–4, validation 1, test 0. Remove test duplicates by the first 480 outputs against all non-test rows. This is exploratory. We have used this test population before.

Each initial node sees its position and a normalised 16-bin byte histogram of its output after dropping the first serialisation character. A supplied edge connects identical encoded outputs, excluding self. Send sums of neighbours' states divided by 15. Use synchronous updates, the same weights each round, and mean pooling to a 16-number state. Use 0, 1 or 3 rounds. Repeat three seeds, same training steps. Use a matched one-round model that exchanges messages with every other node regardless of equality, and a one-round model with equality links but no byte view. Include a variant with two independent 8-number states, one per question family. The split has the same pooled width but different parameter count. These operations are our choices. No autonomous discovery is claimed.

Controls are training mean, ridge regression on the raw 120 equality bits, ridge on those bits plus mean byte histogram, and a simple two-number baseline using equality rate and directly supplied string rate. The last control gets metadata denied to the neural byte view, to expose shortcuts. Test shuffling the relation graphs across test cases after training. Count what the mechanism costs.

Primary result is the mean of the two per-family Brier scores, averaged equally across test packages. Report both families individually. Compare one round against none, all-to-all, three rounds, split memory and flat ridge with paired package bootstrap intervals. Prefer simpler models when a gain is unclear. Do not select variants on held-out scores. Averages can hide a regression on one family. Record limitations.

## Mechanics test

Check whether a snapshot and simultaneous updates give the same result under reordered processing, whether in-place updates fail, and whether a superseded observation invalidates dependent claims without changing unrelated ones. Test concurrent conflicting edits, stale reads and separation of imagined evidence from observations. Count the bytes in an illustrative packed record. Time a synthetic million-node synchronous pass on CPU. Keep these engineering checks separate from the learning result.
