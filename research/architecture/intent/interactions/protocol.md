# Chapter 4 · Interaction challenge · 13 December 2026

Freeze before implementation. Binary interventions turn selected inputs off. A successful baseline is mandatory. The search sees input count, call limit and a yes/no/unknown outcome. It receives no cause count, size, membership or labels. A cause is an inclusion-minimal failing set. Determine which inputs must fail together, not just their union. Supply the monotonicity assumption only for controlled cases where further removals cannot restore success. Report observations separately from conditional claims of completeness. Never grant permission.

## Cases and limits

Use Python random.Random(seed).sample(range(n), n) as a permutation on each generated trial. Allocate groups in order with disjoint slots unless noted.
* Replay the exact prior 64-input failure {2} and {5,45}, 128 calls.
* Seeds 410 through 421. Each seed gives a 16-input system with six groups of lengths 1,2,2,3,4,5 sampled independently from the permutation using the same generator. Remove redundant supersets only for scoring. Limit 256 calls. Independently check all 65,536 subsets per seed.
* Seed 510. 65,536 inputs with one singleton and one group of 4,096. Seed 511. 262,144 inputs with a group of 512. Seed 512. One group requiring all 4,096 of 4,096 inputs. Limit 65,536 calls each.
* Seed 610. 4,096 inputs, three groups of eight sharing the first four, then three disjoint tails. Seed 611. 4,096 inputs, three disjoint groups of eight. Limit 4,096 calls each.
* Seed 710. Jinja2 template resolution, 1,024 possible sources, one required base and 256 interchangeable banner providers in the real template selection API. Require the exact two causes in 8,192 calls. Use a fresh loader per observation. Supplied environment and roles, no independent project claim.
* Stress limits. Seed 810. 20 disjoint pairs in 256 inputs with 2,048 calls. Seed 811. Eight disjoint pairs in 64 inputs with 1,024 calls. Seed 812. 1,024 inputs with one 128-way group, limit 32. Repeat the original with unknown feedback on call 3. Include a repair interaction where removing another input restores success. No monotonicity assumption for this last case. Never claim completeness on missing feedback or unfinished coverage.

## Criteria

All ordinary cases through Jinja must match the minimal sets exactly and close conditional coverage. No false group or false closure on any stress case. Replay each discovered group alone and restore each member separately using a separate validation budget. Distinguish search calls, validation, time and coverage. Cap search at 100,000 coverage nodes per case. Compare against previous bisection on the original failure and single-input deletion with the same coverage logic and budgets on ordinary cases. Report incomplete outcomes, including how many groups were found before stopping. Keep prior results intact. These are development tests with simulated judgments or a constructed software workload. No claims of independent intent, learning or universal correctness.
