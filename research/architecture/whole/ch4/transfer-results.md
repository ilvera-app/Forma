# Can an appealing design be wrong for its brief?

[Website transfer plan](frontier.md) · [Locked predictions](job-predictions.json) · [Results and controls](job-results.json) · [Earlier rating work](taste-results.md)

**One transferable signal, one failed judgment.** A visual model trained on the earlier website ratings agreed with 88 of 120 recorded professional choices on new client work. Our attempt to improve its decision using brief alignment and technical signals got 78. A baseline that knew who produced each site got 99. None has earned the role of deciding what the user meant.

## New client work

[Frontier Design Benchmark](https://huggingface.co/datasets/contralabs/Frontier-Design-Benchmark/tree/79a245ddfb2bdebfd83ba0d9db2103942de06fa0) by Contra Labs, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), contains real briefs and professional preferences. We included all 120 applicable votes from 16 designers on 11 briefs with both votes and website source. There are 63 different released folders and 80 distinct presented build identifiers. Exact identity with every version people saw cannot be verified. No remote service or generator judged a pair.

We captured opening screens at 1360 × 820 and 390 × 844. Outside resources and dynamic execution were restricted. The measurements cover visible, available static material. The runs produced both views for all 63 published alternatives and all 48 separately reserved pilot builds. Both Node launchers stayed open after their browser children exited. We verified all 222 files before ending the two stalled launchers. Preserve that reproducibility issue. [Capture code](screen.cjs) · [Measurements](screen_signals.py)

| Evaluation | Agreement | 95% interval by brief |
|---|---:|---:|
| Producer popularity learned from separate briefs, excluding the current judge | 82.50% | 73.96–88.10% |
| Learned combination, holding out the current judge and job | 75.00% | 68.63–80.56% |
| Visual appeal on desktop and phone | 73.33% | 64.91–81.06% |
| Desktop alone | 70.00% | 61.11–77.54% |
| Phone alone | 66.67% | 57.02–79.17% |
| Deliberately wrong brief with other evidence fixed | 66.67% | 56.67–74.56% |
| **Predeclared combination** | **65.00%** | **52.94–74.17%** |
| No brief | 64.17% | 52.38–75.00% |
| Image and brief alignment | 51.67% | 41.67–58.67% |
| Similarity to the other presented designs | 35.83% | 25.00–45.24% |

The predeclared combination used half visual appeal, 30% fit proxy and 20% technical evidence. Its paired loss to the stronger baseline was 17.50 points (10.32 to 25.44). Relative to appearance alone it lost 8.33 points (0.98 to 17.65). Only ten decisions changed with the wrong brief. A technical issue can be evidence for withholding a claim about a tested function. It need not predict how much a person likes the site. Keep both records visible. The publisher's rubric, examined after prediction only, agreed 77.50% with ties at half credit. This comparison supplies no additional independent human.

## Same request, different person

We also reran [TASTE](../preference/README.md) with both the complete prompt and a shorter task representation. The old evaluation groups were already visible. The method had 48 training groups and 15 exposed comparison groups.

The personal forecast got 56.22% on preference versus producer popularity at 56.06%. Appearance alone got 58.33%, the population estimate 59.22% and the wrong prompt 58.22%. The unit here is a reader's ordering of four designs, with six comparisons each across 150 preference rankings. Other axes had differing numbers of ratings. The results are clustered by whole brief group. [Plan](designer.md) · [Seven dimensions](designer-results.json)

**Decision.** Preserve observations about the actual output. Reject the combined preference rule. Test fit through meaningful changes in a brief on the same candidate work. Keep named hard checks, the project's priorities, the creator's recommendation and personal preference distinct. Adding more people to a single average would still discard which aspect each person meant.
