# Eight hours of Forma practice

15 December 2026 · 07:36:37 to 15:36:38 Brussels time · [Training plan](../../studies/OVERNIGHT.md) · [Prototype](../../START.html)

**Keep the original model.** The student solved three previously missed coding tasks, lost one earlier success and added one wrong preview. On harder checks shared by all three versions it lost one success. The result gives no basis for a general upgrade.

| Frozen model | Basic successes out of 161 | Wrong previews | No preview | Tougher checks on the same 19 | Mean prediction error ↓ |
|---|---:|---:|---:|---:|---:|
| [Original](eight-hours/old.npz) | 40 | 27 | 94 | 9 | 0.126622 |
| [Teacher-guided student](eight-hours/student.npz) | 42 | 28 | 91 | 8 | 0.125768 |
| [Equal-step control](eight-hours/random.npz) | 40 | 31 | 90 | 7 | 0.125511 |

The [program comparison](eight-hours/comparison.json) uses the existing local replay with two examples and 320 candidate evaluations per supported request. 54 of 215 tasks did not fit the interface. In the 161 supported tasks the student gained 227, 594 and 884 and lost 918. The paired two-sided exact test gives p = 0.625. The original reproduced its earlier submitted programs exactly. The stricter comparison uses only [the same eligible cases](check.json). The student passed 8 of 20 of its own extended checks. These are development results on known cohorts.

The [separate judge](eight-hours/validation.json) used 2,105 groups disjoint from the 7,728 training groups. It compared squared probability errors across 14 areas, including four preference domains. The student improved slightly on the original on average but regressed in choosing what to investigate. The interval for improvement against the control included zero. Both are reasons to withhold promotion under the existing rule.

## What eight hours bought

The two tracks each completed **1,367,688 optimizer updates** over 778 blocks, with 653,861 generated practice examples available alongside earlier fitting data. Each block used the same batch schedule for both models. The teacher reweighted losses based on error and uncertainty. This ran on the local CPU with no paid compute or restart. The timer includes practice generation, monitoring and saving. The [training log](eight-hours/finished.json) and [audit](eight-hours/audit.json) preserve the exact counts.

**The run did not accumulate eight hours of learning in one student.** I used the internal promotion rule to choose where to start each new block. Every student block restarted from the original because none beat that internal criterion. The selected student came from the final partial block, just **168 consecutive updates**. The chosen control came from block 550 and retained 1,760. This limits what the experiment tells us about sustained training. [Checkpoint ancestry](eight-hours-pool/audit.json)

As a separate [diagnostic](../../studies/POOLING.md), I averaged all 778 snapshots per track in proportion to the number of updates in each block. This used no further gradients. The [averaged student](eight-hours-pool/student.npz) also passed 42 of 161, with 27 wrong and 92 held. On the 17 common harder cases it passed 7 against the original's 8. The [averaged control](eight-hours-pool/random.npz) reached 41 and 7. [Comparison](eight-hours-pool/comparison.json) · [Judge](eight-hours-pool/validation.json)

**Next training decision.** Keep one research student and its optimizer state alive across checkpoints. Judge release separately. Compare against a continuously trained control at equal cost. Preserve a new task set for that comparison. The [short follow-up](streaming/README.md) verified continuity and failed the coding improvement gate. No second eight-hour run was started. The active [original weights](../../models/whole.npz) remain unchanged.
