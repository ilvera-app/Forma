time: 2026-12-09T23:41:28.967Z
source: agent-aa455cc8e7582c90a.jsonl
(helper output, saved verbatim; not owner text)

CLEAN2 is finished. The stored knowledge is not near 99.99%. My best honest estimate is about 1% of delivered pieces wrong or unsupported (range 0.5% to 1.5%), roughly 100 times above 0.01%.

That figure is a rough sum of three separate measurements, not one clean sample:
- twin claims, about 0.7 to 0.9%
- the weak group, about 0.3%
- original-differential, under 0.1%

I wrote the pass lines after the numbers, not before. PASS_LINES.md says so; nothing in it counts as pre-set. Everything ran as one process at BelowNormal. Units ran under node --permission, with a cleared env and fixed clock and random. I fetched 584 npm tarballs for the audit and deleted them. Nothing outside clean2/ changed except one log line in fork_az/MASTER.md section 6.

**Step 1: fresh-input drift (10,109 functions)**
- I reproduced PRED1's number exactly: 962 units (9.52%) change at least one label.
- 89% of those changes come from the labelling rules:
  - 45% are the "at most 2 distinct answers" rule flipping when a rare answer is or isn't in the sample.
  - 41% are hard cut-off flips (95% / 50%) where the underlying rate moved under 5 points.
  - 3% are outputs cut at 100 characters.
- 3.5% are clock/random/zone noise.
- Only 0.71% of all units show a real behaviour change: 50 mild shifts and 22 large ones.
- I re-ran every unit three times: identical, reversed order, and a different clock/seed/zone.
  - 369 units (3.65%) are nondeterministic: 364 depend on clock/random/zone, 5 are flaky on an identical re-run, none depend on order.
  - 368 of the 369 are already quarantined by PROVE2.
  - Among delivered units, 1 of 9,518 is nondeterministic.
- Timeouts and truncation barely appear as causes (1 unit with no fresh result). Typed inputs are not part of this step; every input here is a string.

**Step 2: typed-input splits**
- I reproduced the 42.8% (488 of 1,140 good classes). 444 of them split only on typed inputs.
- I read 60 random classes with the real outputs of each member. Valid input means a string plus any type a member actually computes with (my definition, one rater).
  - 60% [47, 71] are irrelevant: members differ only in how they fail on input nobody accepts.
  - 16.7% [9, 28] are real: a member accepts that type and the others differ (json-pointer escape with numbers, isIndex at 2**53, pad2).
  - 20% [12, 32] are wrong-domain: array/object or different functions whose string answers agree by accident (a class of 82 members, `first`, `concat`).
  - 3% are unclear.
- Weighted by class size, about 25% [14, 33] of units in twin classes are not safely interchangeable beyond strings. That is about 10% of all 14,871 units, or about 2% counting only the real group.

**Step 3: error rate**
- I audited 450 delivered pieces against the original package on 3,446 fresh strings that earlier steps never used.

| Stratum (size) | n | Wrong | Original informative and equal | Rate [95% CI] |
|---|---|---|---|---|
| T2 equal to original (11,481) | 200 | 0 | 194 | 0% [0, 1.8] |
| T1 where original was silent before (1,927) | 150 | 0 | 2 | 0% [0, 2.4] |
| Weak group (351) | 100 | 12 | 48 | 12% [6.4, 20] |

- Of the 12 wrong in the weak group, 11 are too slow (prime and number-theory functions). One differs from the original (cockatiel `noop.onSuccess` on one input); I did not find why.
- 32 of the 100 weak-group pieces gave no result, mostly missing dependencies.
- The weighted store-wide figure is 0.31%, all of it from the 351 weak pieces, which are 2.6% of the store.
- The sample is too small to resolve 0.1%. Combined with PROVE2's 0 of 2,687, the T2 group is under 0.1% against the original.
- The original is not a usable oracle for 14% of the store. For 141 of 150 silent T1 pieces it still throws or gives under 3 answers on all 3,446 new strings.
- Twin claims are where the hidden error sits.
  - 70 of 1,139 good classes (6.1%) split on fresh valid strings.
  - 487 delivered pieces sit in those classes, and 95 of them (0.69% of delivered) differ from their class majority.
  - That is a lower bound, because the 20-input battery sees about 75 to 80% of known false twins.
- PROVE2's audit 3b after fixes found 14 of 3,200 bad (0.44%).
- A 99.99% claim needs about 29,956 clean audits at 95% confidence, or 46,050 at 99%.
  - If 1 bad is found it rises to about 47,700, and if 2 are found to about 63,100.
  - The delivered store has only 13,759 pieces, so it means about 10,700 clean audits (78% of the store) to prove at most 1 bad.
  - The audit also has to catch real faults. PROVE2's planted-fault detection is about 45 to 50% on new fault families, which implies about 60,000 audit-equivalents.

**Step 4: triage**
- The score combines BIO2 belief, class features, a 20-input conflict battery chosen from training classes only, and the step-1 drift causes. Folds keep a whole provenance group and a whole twin class together.
- Auditing the top 10% (1,487 units) finds the following share of bad units:

| Target | Belief only | + conflict | + drift | All cheap |
|---|---|---|---|---|
| all bad | 46% | 72% | 60% | 83% [80, 87] |
| false-twin bad | 18% | 84% | 37% | 84% |
| other bad | 69% | 70% | 89% | 88% |

- Random is 10%; the shuffled-features control is 9%.
- Limit: the labels are PROVE2's quarantine, and drift and conflict copy how PROVE2 found those pieces. So this measures cheap re-finding of known kinds, not finding new ones.
- On pieces PROVE1 had not quarantined (196 bad, 1.4%), drift finds 88% in the top 10% because it re-finds clock/random cases. Conflict adds nothing there (56% vs 58% for belief alone).
- The conflict battery's test recall of 74 to 88% per fold is not comparable to CONF2's 42%. It uses 20 inputs instead of 10, and the banks were written after the missed families were known.

**Step 5: where it stands and next steps**
- Solid: nondeterminism is handled, and the T2 group is under 0.1% against the original.
- Open: twin claims (at least 0.7%); the 14% of the store with no usable oracle; the 351 weak pieces at 12%; and a quarter of twin-class units that are not interchangeable beyond strings.
- Cheapest next steps, in order:
  - Quarantine the 95 twin-claim pieces and the 11 slow ones, then re-sample about 450 pieces (about 1 hour).
  - Run the 20-input battery and the typed split on all classes, and hand-check the top 10% of the triage.
  - Find an oracle for the 141 silent pieces, for example package tests.
- Reaching 0.01% needs an audit that catches close to 100% of fault families, then a census of the 13,759 pieces by several independent input makers. A sample alone won't do it.

Caveats: the typed-split reading is one rater with my own definition and 60 classes. Every number comes from my scripts, and I checked examples in an1.txt, an2c.txt and the audit list.

Files are in `C:\Users\ilver\Desktop\AI\fork_az\guided\clean2\`:
- REPORT.md
- PASS_LINES.md
- out/an1.txt
- out/an2c.txt
- out/an3.txt
- out/an4.txt
- out/an4b.txt
- out/an2_labels.json
- out/audit_sample.json
- out/audit_res.json
Scripts are an1.py, an2a.py through an2d.py, audit_draw.py, audit_run.py, difforig3.js, an3.py, an4.py, an4b.py, an5.py, run3.py, dump3.js and box.js. The MASTER.md log line is in `C:\Users\ilver\Desktop\AI\fork_az\MASTER.md`.
