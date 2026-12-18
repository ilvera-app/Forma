# Can Forma learn what to remember before it learns language?

**Decision.** Keep the separation between durable relationships and temporary behavior. It reduced the cost of relearning on every tested sequence. The evidence supports a small, domain-specific reasoning core. It does not establish a general representation for code, language, space or video.

The [Mind API](../../discovery/mind.py) joins the experiments into one nonverbal loop. The editor and default patch policy are unchanged.

## Strongest result — starting with no examples

32 independent sequences each contain eight episodes with eight new goals per episode. Every episode replaces all four active laws and randomizes their control locations. In episode four, three of twelve sensor roles are redrawn. In episode six the entire layout is redrawn. The learner receives no change flag. Each comparison gets the same devices, candidate states, accepted examples, feedback function and costs. The online version keeps only ordered sensor indices across episodes. Its first episode uses the same procedure as cold start.

| Memory | Device probes | Optimal goals out of 2,048 | Withheld | Violations |
|---|---:|---:|---:|---:|
| Relearn each episode | 20,348 | 1,928 | 120 | 0 |
| Freeze after episode one | 15,316 | 1,960 | 88 | 0 |
| Update after successful inquiry | 11,568 | 1,984 | 64 | 0 |

All three also used 37,388 hypothetical ratings. They are separate from physical probes. Counting both equally gives a 15.2% total call reduction against cold start. No wall-clock speedup was measured. A probe is one action on one chosen reset state. Eight goals share the learned transition model in an episode.

Device probes fell **43.1%** versus cold and **24.5%** versus frozen. The paired sequence bootstrap gives 95% intervals of 41.4–44.7% and 22.0–27.0%. Both savings held in 32 of 32 sequences. Success rates rose 2.73 and 1.17 percentage points respectively, but both intervals include zero. The robust finding is improved sample efficiency.

| Episode | Change | Online average probes | Cold | Frozen | Online goals / 256 |
|---|---|---:|---:|---:|---:|
| 1 | Empty memory | 78.1 | 78.1 | 78.1 | 232 |
| 2 | New laws | 35.2 | 79.1 | 35.2 | 256 |
| 3 | New laws | 29.6 | 77.1 | 34.1 | 256 |
| 4 | Partial rewiring | 43.5 | 80.6 | 47.9 | 256 |
| 5 | New laws | 29.6 | 79.8 | 47.0 | 256 |
| 6 | Full replacement | 78.2 | 81.5 | 79.1 | 216 |
| 7 | New laws | 37.5 | 77.4 | 77.8 | 256 |
| 8 | New laws | 29.6 | 82.2 | 79.4 | 256 |

Memory can hurt. Immediately after replacement, cold start solved 256 while online solved 216. Online recovered the next episode. [Sequence protocol](lifetime/protocol.json) · [Results](lifetime/results.json) · [Paired uncertainty and extra stress](audit.json)

## The four mechanisms

**Representation.** A state has 12 binary sensors. Suppose two observations of action a differ on output i. Any proposed set of inputs for i must contain at least one coordinate that differed between those observations. The learner eliminates inconsistent sets, identifies small surviving sets, and aligns their order by comparing truth tables across actions. This can turn many observations into evidence about one rule. It learns the roles and tables. We supplied binary sensors, a search over one to four inputs, permutations, and a bias toward shared local laws. The generator uses three or four parents. This does not invent an unrestricted mathematical language.

**Memory and repair.** Current action laws expire each episode. Ordered coordinates can survive. If two remembered roles predict a shared table entry but produce opposite labels, at least one assumption needs revision. The second version searches for the smallest conflict covers, distrusts any role implicated by a minimum repair, and uses surviving laws in reverse to infer missing coordinates. Shared behavior can also be rejected in favor of independent local laws. [Learner](../../discovery/reason.py) · [Revision](../../discovery/revision.py)

**Autonomous inquiry.** Six control handles and a resettable pool are supplied. The system tests which controls actually change state, chooses probes covering unobserved table entries, and challenges a consistent model with twelve further calls. It can withhold every plan in an episode. It has no general mechanism yet to discover an interface from raw perception. [Challenge policy](../../discovery/challenge.py)

**Intent.** Given a start, one accepted endpoint, observable action costs and access to a hypothetical rating function, the learner changes intermediate and final coordinates. It isolates path constraints by testing groups and learns which final differences are prohibited, preferred or irrelevant. The rating function supplies numerical feedback, including rejection. The goal vocabulary, additive preference penalty, one protected coordinate and conjunction structure are supplied assumptions. It searches all 1,554 nonempty paths up to four actions using the learned model. No free-form human intent, general taste or spontaneous long-term goal formation was tested. [Intent learner](../../discovery/intent_probe.py)

## How the evidence developed

1. [First trial](results.json) with 64 layouts. Historical arms use three prior logs totaling 216 probes per device, short memory uses 72, scratch uses none. With 24 new probes and stable wiring the full method solved 512 goals, short memory 281 and scratch 6. Partial rewiring reduced the full method to 66. Frozen knowledge alone was enough for perfect results on stable layouts.
2. [Fresh revision trial](revision/results.json) with 64 new layouts. Stable wiring gave 512 optimal goals and all 64 complete transition models after 24 probes. On partial rewiring, the repair solved 349, earlier full method 83, balanced sampling 297, frozen 40 and scratch 2. The advantage over balanced sampling has an interval of −1.0 to +20.9 percentage points. At 48 probes the repair solved 511. On total replacement it solved only 193 at 48 probes while scratch solved 388. [Paired intervals](intervals.json)
3. [Intent trial](revision/goals/scores.json) using new goals on the locked 24-probe models. One accepted example plus up to 20 additional ratings recovered all 1,024 restricted objectives. On stable layouts it reached 512 goals compared with 387 for randomly ordered single-coordinate questions at the same cap. With partial rewiring it reached 367 of 512 and violated the guard 20 times, exactly as with the true goal supplied. The world model was the bottleneck.
4. [Cautious trial](challenge/results.json) with 48 fresh layouts and a cap of 96 probes. Average probes were 29.5 on stable wiring, 44.7 on partial rewiring, 78.8 after replacement and 75.3 for different laws at each output. Valid plans were 384, 376, 360 and 208 respectively out of 384 each. The rest were withheld. Independent laws still cause major coverage loss.
5. [Online sequence trial](lifetime/results.json) removes every prior training log and joins inquiry, planning, feedback and persistent memory. This is the main test reported above. The sequence trial uses shared local laws. Independent laws and rare exceptions were tested separately.

## Why the verification is insufficient

An extra condition flips a response bit in each active action on a hidden conjunction matching 1/32 of inputs. All 48 complete world models were wrong. The cautious policy still released proposals on 27 devices. The first 384 goals showed no violations. A post-hoc check froze those same 27 models and sampled 2,592 additional goals. It found 2,445 successes, 116 withheld, **31 failed proposals including 11 path violations**. Finite challenges can refute a law. They cannot establish its universal validity outside the proposed family.

Next investigate learning an exception from a single failed forecast, retaining its scope, and selecting a witness that distinguishes several possible explanations. Test on unseen devices where parent count, observation format and interaction depth change. Compare probe cost, failures, coverage and recovery after replacement. Require separate validation of proposed actions before any real deployment.

## Audit

All evaluations are local simulations by the same research team. New random seeds and code fingerprints were recorded before each run. Variants within one study reuse underlying layouts. The first two studies use a worker protocol with paid observations. Later checks use explicit callbacks in the same process, with predictions saved and locked before aggregate grading. The experimenter supplied the simulator, hypothesis space and grader. These are internal holdouts. No independent external replication has occurred.

Run from Forma with Python and NumPy. Existing model packets in state/reasoning are required for grading.

    python -B -m discovery.core_trial grade
    python -B -m discovery.retest grade
    python -B -m discovery.goals_trial grade
    python -B -m discovery.check_trial grade
    python -B -m discovery.lifetime grade
    python -B -m discovery.core_summary
    python -B -m discovery.audit_core

[Device and scoring](../../discovery/device.py) · [Initial protocol](protocol.json) · [Sequence runner](../../discovery/lifetime.py) · [Extra stress code](../../discovery/audit_core.py)
