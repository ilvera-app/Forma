# Learning a lookup from interventions

**Decision · keep this as a way to propose behavior in small controlled traces.** Chapter 2 remains open. [Plan](../README.md) · [Frozen protocol](protocol.md) · [Counts](results.txt) · [Examples](examples.json) · [Recovery](repair.txt) · [Fresh stress](stress.txt)

## The account example

We permuted eight inputs to a one-row SQLite lookup. Only a bit indicating whether the query returned a row crossed into search. In three fixtures it recovered the complete behavior. After scoring, the fixture mapping identifies the roles.

| Query | Essential slots inferred | Observed difference |
|---|---|---|
| Scoped | 0, 3, 5, 6 | Both account and request matter |
| Missing scope | 3, 5 | Account no longer affects the result |
| Wrong binding | 0, 2, 3, 5 | Other account replaces caller 6 |
| Scoped plus draft | 1, 3, 5, 7 initially | Incorrect. Noise slot 7 appeared relevant |

For the last query the balanced observations hid the error. The first parity check links slots 0 through 4. The second links 0, 1, 5, 6 and 7. On those samples alone, agreement of 0 and 6 can be reconstructed from 1, 5 and 7. Agreement in the sample created a false explanation.

**Follow-up developed after seeing the failure.** Replay the SQLite responses one at a time. Starting near rarer results, flip one control. At mask 0 the lookup returned revision 7. At mask 1 only the stored account changed. The model predicted presence and SQLite returned nothing. That observation ruled out every four-input explanation. The harness withdrew the model in Chapter 1, replayed observations under a five-input limit and asked two more questions. At 67 calls it recovered slots 0, 1, 3, 5 and 6. All 256 outcomes matched. History reload preserved the unknown interval. The runtime refused to let the replacement authorize an action. [Trace and history](repair.json)

## Mathematical scope

Supply eight independent binary controls, exact reset and deterministic output. A support S can explain observations only if inputs agreeing on S always gave the same answer. This condition is also sufficient to construct a table consistent with observations. Enumerate all 70 four-slot subsets. Any smaller support is included by padding. For each subset mark projected cells as true, false or unseen. Discard a subset on conflicting labels. No remaining subsets means the assumed bound or measurement assumptions failed. Unanimous complete predictions identify a behavior conditional on those assumptions. A slot is essential if a flip changes that behavior somewhere.

This learns a truth table and its essential participants jointly. The table can express any Boolean function over those participants. Humans supplied the representation, bounds, interventions, measurement channel and widening strategy. The search receives no named operators, slot roles or binding answers. It cannot infer which account should be used from behavior alone.

## Frozen development comparison

[Search](search.py) · [Evaluator](check.py). The first 64 balanced inputs cover every assignment of any four slots. Different candidate tables can still agree over this design. Choose the next input to split distinct predictions as evenly as possible. Freeze a fit as soon as all remaining tables agree. Random controls use the same inference and spend their full budget.

| Questions | Exact at 64 | Exact by 80 | Total calls by 80 |
|---|---:|---:|---:|
| Balanced then disagreements | 368 | 732 | 47,485 |
| Balanced then random | 368 | 720 | 58,560 |
| Random without replacement | 584 | 688 | 58,560 |

All 732 within-bound cases were resolved by the adaptive search, including 56 triple exceptions and 210 two-match alternatives. Every exact result was checked on 256 inputs and for essential slots. These are generated cases, potentially overlapping. The earlier study used 16 calls. The new study changes both task and budget. Random started stronger at 64. Only observation count was compared, without a runtime claim.

**Outside the bound, 197 of 440 adaptive fits or attempts were misleading.** Of these 192 were single exceptional inputs and five were five-slot rules. The other 243 were refuted. Balanced plus random had 168 misleading results. Pure random had 47 misleading and 147 unresolved. Budget spent seeking disagreements inside the model family cannot guard against an incorrect family.

## What widening fixed and missed

[Repair](repair.py) · [Stress](stress.py). The follow-up challenges the initial fit within 80 calls and on refutation allows five slots and up to 160 total calls. It stops on the first complete widened fit. Fresh seeded random tables gave 256/256 exact four-slot recoveries, 255/256 exact five-slot recoveries with one misleading result, and 191/256 six-slot refutations with 65 misleading results. These are exploratory checks. No external validation.

The extra probes still missed 176 of 256 single-point exceptions. For a constant response on 80 distinct probes, any of the 176 other inputs could hide a single exception. No choice of probes can eliminate this ambiguity at that budget without additional assumptions.

**Next project step.** Trace a real caller, bound query values, receipt and visible status in an isolated checkout. Record which independent changes are possible and where account identity came from. If two explanations remain indistinguishable, retain both. A model can suggest the next observation. A confirmation requires separately grounded evidence.

Reproduce in this directory with Python 3.11+ and assertions enabled. Run python check.py, python repair.py and python stress.py in order. Text reports capture console output. The first command checks the protocol digest. Replayed histories use fresh event IDs.
