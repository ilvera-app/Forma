# Checkpoint 03 · Can Forma learn a transformation and know when it fails?

12 December 2026 · [Plan written before scoring](plan.md) · [Previous problem](../checkpoint-02/README.md)

**Decision proposed for discussion.** Give every learned operation an explicit account of the state it reads, the conditions under which it has worked and the evidence against it. Keep exact observations separate from forecasts. Freeze the number of regions. The experiments below support learning some transformations. They leave the original hard problem open.

## What information must a transformation see?

At one site in resolveLinkUrl, setting the helper result to true gave two different strings on different calls. Setting it to false added the same https:// prefix to each of those strings. The Boolean appears to control a choice. The text comes from elsewhere. These are interpreter observations at that site, not a reconstruction of its entire implementation.

Let s be a site, v the substituted value, c the remaining state and y the result. For a fixed deterministic prediction f(s,v), group all observations by (s,v). If a group has n observations and the most frequent result appears m times, even a predictor that has seen every answer must miss at least n − m. Sum over groups. This bound holds for the recorded values and exact outputs.

| Checkpoint 02 records | Outputs | Outputs in repeated groups | Minimum errors | Sites with conflicts |
|---|---:|---:|---:|---:|
| All substitutions including unchanged ones | 117,940 | 115,596 | 9,100 | 243 |
| Both replacements changed and unseen in calibration | 28,660 | 1,837 | 387 | 31 |
| Same filter, exactly one changed the final answer | 536 | 39 | 9 | 4 |

[Conflict counter](conflicts.py) · [Witnesses and counts](conflicts-results.txt)

This rules out a universal deterministic f(s,v) for exact reconstruction here. It cannot explain every ranking error. Most difficult replacements occur only once in the subset. A unique observation says little about whether the rest of the state matters.

**Return to the original test.** As an exploratory check, fit on both results of each site's first eight interventions. Treat the archive's type-tagged values as text. Predict both outputs from the two replacements and compare each prediction with the observed original answer. On 14,330 pairs with two changed, previously unseen replacements, the contextual learner got 18,210 of 28,660 values exactly right versus 16,128 by copying. On the 268 contrasts it won 18, tied 242 and lost 8. Half credit for ties gives 51.87%, or 52.72% averaging the 36 families equally. Comparing instead with its own prediction for the unmodified value gave 50.93%. The earlier tree scored about 52.8% with a different training budget. We have no demonstrated improvement on this task. This reuses the old sample and does not establish transfer to fresh projects.

[Bridge experiment](bridge.py) · [All comparisons](bridge-results.txt)

## Can examples teach useful operations?

We supplied sequence alignment, copying and local voting. At each character or gap the learner emits the most frequent aligned fragment, backing off from the two neighbors to boundary information and then the character or gap alone. It learns separate tables per function. It never sees the function name or source. The human choice of what can be learned is substantial.

Of 5,407 archived functions, 1,518 from 227 packages passed the training filter. Each had 32 examples, 16 checks and 128 further distinct inputs. Exact matches against stored JavaScript results follow.

| Method | Correct out of 194,304 | Functions perfect on 128 |
|---|---:|---:|
| Copy | 37,956 | 1 |
| Most frequent answer | 10,266 | 0 |
| Nearest example | 14,445 | 0 |
| Shuffled associations | 3,999 | 0 |
| Fixed prefix and suffix, added after inspection | 88,044 | 306 |
| Local votes | 103,204 | 320 |
| Votes with context | 103,999 | 320 |

The contextual score was 53.52% overall and 49.03% weighting packages equally. Of 383 functions passing the 16 checks, 64 later failed. For example, the model added a slash to an address already ending in two slashes. The stored result left it alone.

**Shortcut audit.** A fixed prefix and suffix explained all training examples of 317 functions. These accounted for 305 of the learner's 320 perfect results. Among the remaining 1,201 functions only 15 passed every test. On supported changed outputs absent from training in that group, local context still got 24,853 of 94,773 right (26.2%) against 9,755 (10.3%) for the template. The audit excludes 41 unsupported outputs from the novel subset. The original log includes them as misses and all overall scores retain them.

[Text code](text_test.py) · [Results](text-results.txt) · [Audit](text_audit.py) · [Breakdown](text-audit.txt)

## Does composition survive the audit?

We paired functions across packages after comparing the interpreter with the first 48 archived outputs. Of 1,409 candidates, 1,407 passed. A seeded rotation produced 1,404 pairs. We supplied the order and evaluated 32 inputs each. The learner fed its own prediction to step two. These are artificial chains. First-stage reference values had zero discrepancies with the archive on these inputs. The interpreter supplied the second-stage reference. We counted 178 unsupported cases as misses.

Of 44,928 cases, 26,223 first steps were correct. Given the true intermediate, 24,309 second steps were correct. The composed learner produced 14,983 correct final answers, including 837 with a wrong intermediate. For example it left catscats unchanged where the first operation produced Catscats. Uppercasing erased the difference.

For the stricter subset both steps change the value, the result differs from the original, the intermediate is absent from first-stage training inputs and outputs, and the final answer is absent from second-stage training outputs. Both steps must be right. We added the template comparison after seeing the string results.

| Functions fitting a wrapper in training per pair | Cases | Template successes | Contextual successes |
|---|---:|---:|---:|
| Two | 2,334 | 2,330 | 2,330 |
| One | 10,000 | 795 | 2,172 |
| Zero | 8,948 | 69 | 584 |

The hardest group shows a real descriptive gap and only 6.53% success. With zero wrappers, just two chains passed all 32 cases. The audit rerun had zero guard failures versus one originally. Accepted counts and aggregate contextual counts matched. Pair identities were not logged for direct comparison.

[Chain code](chains.py) · [Main results](chain-results.txt) · [Audit](chain-audit.txt)


## When is a formula trustworthy?

The restricted interpreter produced 462 eligible functions in 76 packages from 4,839 candidates. We supplied x, constants 0, 1, 2, 3, 5 and 10, arithmetic, negation, absolute value, floor, ceiling and truncation. Enumerate trees up to six nodes, retain the first representative per training prediction vector and pick the most exact hits with enumeration order breaking ties. This produced 6,007 vectors. Such pruning can discard useful distinctions. Match finite numbers exactly including the sign of zero.

| Method | Fit all 16 | Also passed 8 checks | Ordinary hits / 7,392 | Boundary hits / 8,316 | Passed all 58 |
|---|---:|---:|---:|---:|---:|
| Copy | 0 | 0 | 314 | 559 | 0 |
| Nearest | 462 | 1 | 1,071 | 522 | 0 |
| Linear interpolation with constant endpoints | 462 | 5 | 3,121 | 751 | 3 |
| Short expression | 55 | 53 | 1,478 | 1,293 | 25 |

The learner recovered x × (x × x) for [cubicIn](../../fork_az/guided/g2/units/c0018/27.js). For [parseIntFromHex](../../fork_az/guided/g2/units/c0008/12.js), truncation passed all 24 small examples. On −13 it predicted −13. The interpreter returned −19 because the digits 13 in base sixteen mean nineteen. The grammar lacks a base parser. Evidence against the approximation alone cannot conjure the missing operation.

**Exploratory test of self-checking.** Keep rival expressions tied at the root, still pruning subexpressions. Count distinct predicted sequences that disagree with the chosen expression at each remaining input. Rank without seeing target outputs, breaking ties in stored order. Among the 53 accepted formulas, 28 failed later. Only 17 of those failures had any failing probe on which a rival disagreed.

| How to choose probes | Failures caught with one | With four |
|---|---:|---:|
| Rival disagreement | 9 | 19 |
| Stored order | 11 | 13 |
| Largest absolute value first | 21 | 21 |
| Uniform random, expected without replacement | 8.21 | 16.20 |

The ranking includes zero-disagreement probes when ties require it. This explains how four probes can catch more than 17 failures. The largest input was 2^53. Its success on this menu warrants a strong baseline in future tests. The menu and archive were already familiar. These tests establish neither a universal probing strategy nor formal correctness. Numeric inputs to text utilities may be outside their intended use. The interpreter resets state and randomness. These observations describe that environment.

[Formula code](numeric.py) · [Results](numeric-results.txt) · [Competing formulas](challenge.py) · [Probe results](challenge-results.txt)

## Next experiment proposed

Model y = F(s, v, c). Start with the entire available caller state c at the instant of substitution. For a candidate subset S, measure the conflict count above on (s, v, c restricted to S). A unique call identifier would drive this count to zero while teaching nothing. Use conflicts to reject insufficient inputs. Judge proposed subsets by held-out prediction and cost.

1. Freeze fresh functions and inputs before scoring. Hold the replacement fixed across calls and vary caller state. Also vary the replacement within the same call. Keep unchanged outcomes. Exclude target outputs, downstream values, names and identifiers from features.
2. Compare replacement alone, original input alone, both together, all available upstream values, a learned subset and an equally sized random subset. Include the existing tree and direct interpreter execution. Match observation budgets, measure runtime and report unavailable cases.
3. Learn which inputs matter from training conflicts. On fresh calls require exact outputs, correct ranking, coverage when abstaining and accuracy on intermediate steps. Break out unseen families. Shuffle the selected context across calls as a control.
4. If full context helps and selection fails, focus on selection. If neither helps, inspect the operations and missing state before increasing capacity. If direct execution is cheaper and reliable, use it for that class of claims. Reserve proof status for a stated domain with a checked argument.

This tests one prerequisite for self-improvement. No model here invented its own representation, learned across projects, estimated taste or competed against an LLM.

## Reproduce

From this directory use Python with NumPy and scikit-learn, plus Node with permission support for interpreter runs. The saved observations support offline scoring. The bridge and conflict tests read the previous checkpoint. To regenerate strings.json and numbers.json first run python -B archive.py from the workspace root using the full script path. It depends on the original Windows archive paths. [Archive reader](archive.py) · [Interpreter worker](worker.cjs) · [Collection log](archive-log.txt)

~~~powershell
python -B text_test.py
python -B text_audit.py
python -B numeric.py
python -B challenge.py
python -B bridge.py
python -B conflicts.py
python -B chains.py
python -B chains.py --audit
~~~

Run the chain commands from the workspace root with the script path Forma-research/checkpoint-03/chains.py if using relative source paths. The original text comparison took about 81 seconds and numeric enumeration about 0.45 seconds. These timings cover different work. Full collection and chain timings were not recorded. Interpreter guards are machine dependent. This checkpoint does not settle speed or the equal-time comparison proposed in Checkpoint 02.

