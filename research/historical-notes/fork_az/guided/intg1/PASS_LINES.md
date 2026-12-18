# INTG1 pass lines (written 2026-12-07 BEFORE any INTG1 number; I had read: BRIEF, g3 REPORT, t3 REPORT, pd/pj summaries, m1 MATH, g2 PASS_LINES/pipe)

Question: does what the machine UNDERSTANDS (kinds of wishes it can meet) grow with memory, and does it grow linearly?
Library = G2 verified units (one text input each, 14,502 rows; fingerprint on 1,863 probes + my run of the 254-input pd edge battery).
Target = a unit. Library never holds the target or anything from its family (same package, same repo, same author, same npm scope,
dependency link either way) and never holds a near-copy (4-token overlap > 0.5) as its twin. Test targets: 400 random units (seed 11),
fixed for all sizes. Dev targets (200, other seed) are used ONLY to set the "nothing fits" threshold; never in the tables.
Sizes: 1,200 / 2,400 / 5,000 / 10,000 / all (about 14,100 after the targets are taken out). 20k+ does not exist in G2: I say so, no 20k number.
Twin: strong = agrees on >= 98% of probes where the target does not throw AND >= 98% of the 254 edge inputs. near = >= 90% of probes (weak).

## Coverage (step 2a)
C1: strong coverage at the largest size >= coverage at 1,200 + 10 points, and the 95% range (bootstrap over targets) of that difference is above 0.
C2 (growth law, said plainly, no rounding): "linear in log N" only if the gain per doubling stays within +-30% of the mean gain across the 3 last doublings.
    "linear in N" only if the gain per 1,000 units stays within +-30% across the range. "plateau" if the last doubling gives < +2 points. Else "neither" and I say so.
C3 control: shuffled twin labels (target paired with a random unit's twin list) gives coverage <= 5% (test is not broken).

## Loop (step 2b), g3 loop code ideas reused, targets that HAVE a strong twin at that size, 0% / 10% / 20% wrong answers (+ 10% don't know)
Q1: right >= 95% at 0% noise at every size. Q2: right >= 90% and wrong ending < 5% at 10% noise at every size.
Q3 (do questions fall as memory grows?): reported with 95% range; "fewer" only if the range of (mean at 1,200 minus mean at largest) is above 0.
Control: human always wrong -> right <= 10%.

## Nothing fits (step 2b)
N1: on targets with NO strong twin in the library: the loop ends with an honest "nothing fits" >= 80% of them (and says the closest function and how it differs).
N2: on targets that DO have a twin: false "nothing fits" <= 10%. N3: wrong confident commit on no-twin targets <= 20%.
Baseline: the g3 loop (always commits) = wrong on 100% of no-twin targets by construction. The nofit rule has 2 numbers (best-guess mass cutoff, disagreement cutoff); they are set on the DEV targets only.

## Entries (step 3). Raw units vs units with entries, same targets/sizes/noise (10% wrong), paired bootstrap
E1: entries mean questions lower than raw by >= 10% (lower bound of paired difference > 0) at >= 3 of 5 sizes, right-rate not lower by more than 1 point.
E2: entries better on the nothing-fits honesty score (correct "nofit" on no-twin + correct "commit" on twin, mean of the two rates) by >= 5 points at the largest size.
E3 controls: shuffled entries (entries given to other units) and random entries (random names/clusters of the same sizes) must each give LESS THAN HALF of the real entries' gain in questions. If not, the gain is not from the entry content.
E4 builder: deterministic (same input -> same file hash twice) and incremental batch update gives byte-identical entries to a full rebuild on the same units.

## Vocabulary (step 2c): classes, clusters, concept names reachable per size: reported, no pass line.
## Hand check: 20 sessions read in plain words; >= 16 of 20 have an honest ending (right function, or a true "nothing fits"/true diff sentence).
## Everything that fails is reported as FAIL. Numbers not moved after results. Thresholds of the nofit rule fixed on dev before test is run.
