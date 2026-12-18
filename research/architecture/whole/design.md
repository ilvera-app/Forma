# Forma 1 · One engineer working on one changing world

14 December 2026 · Design under test · [Mandate](mandate.md) · [Chapter gates](../chapters.md) · [Prior vision](../../01-vision.md)

## The dependency error

The first four demonstrations have several useful mechanisms. They still use different assumptions. A supplied graph knows which fields exist. A recorded binder can say which fields changed. A language reader can suggest what was requested. A memory system can perfectly retain a bad proposal. A test can refute that proposal while leaving the user's actual goal unsettled. Training these mechanisms to agree can simply amplify the same misunderstanding.

The original plan already calls for shared histories and a distinction between an observation and a belief. The revision is to make the unit of training and verification the **same versioned decision across possible outcomes**. One project holds many decisions. A compact, learned description may change with the question. Every region can request the actual observations behind it, including that an observation is missing.

The chapters describe capabilities and their release tests. The build order now follows data dependencies. There are four clocks. Within a proposal all reads refer to a fixed snapshot. Across proposals, an investigation can change a belief and reopen an earlier choice. Across projects, an experience can suggest something to try. Across learning rounds, a candidate model can replace its predecessor only after an independent check. This breaks cycles without removing feedback.

## The common state

| Stable identity or quantity | Producer | Who uses it | What can retire it |
|---|---|---|---|
| Project, revision, dependency map, environment, clock interval, actor and artifact hashes | Source, build, storage and observation adapters, with declared coverage | All readers and every worker | Revision or environment change, ambiguous identity or missing evidence |
| Request and clarification with their original author | Person or independently recorded interaction | Language model at the boundary, memory, partner | Correction creates a successor. Earlier messages remain historical |
| Alternative goal graphs with positive, negative, conditional and unknown bindings | Learned interpretation and retrieved precedents | Planner, observer and clarification policy | A contrary answer or new relevant observation. No confidence score becomes an authorization |
| Hard commitments, accepted direction, owner, scope and expiration | Trusted contract or explicit human instruction within scope | Planner, verifier and commit path | Explicit supersession or scoped expiration. A missing observation never deletes a condition |
| Existing behavior and observed effect, with cause left open | Adapter or checker | Causal, failure and cost models, memory | A new version may prevent reuse. A contradictory source creates a dispute |
| Plan of effects, alternate cuts into subgoals, imagined consequences and predicted cost | Planner and learned simulator | Planner, curiosity, scheduler and verifier | Changed assumptions, counterexample or expired budget |
| Exact checks, bounded execution outcomes and their counterexamples | Independently scoped measurements and proof tools | Decision, explanation and learning | Invalid dependency, changed verifier or refutation in scope |
| Craft, fit, liking, context, reason, uncertainty, brand and departure request | Human feedback and separate predictions | Partner, design and later training | A new brief changes fit. A one-off choice changes neither past feedback nor other projects |
| Capability and failure profile by model, interface and context | Paired predictions and later outcomes | Self-monitor, routing and cost controls | Capability, distribution or environment change |
| Versioned learned features, policies, tests, practice records and learning lineage | Student, teacher and independent judge | Future frozen runs | Rollback or supersession after regression |
| Permission for one exact real effect | User and host authority at action time | Effect boundary only | Time, state or scope mismatch, use, revocation or restart |

A reference points to a source version and an evidence-producing process. It is not a floating name, neural coordinate or a claim that two observations are independent. Distinguish the time of an event from when the engineer learned it. A maintenance fact discovered tomorrow can explain yesterday's failure without being available to yesterday's forecast.

## A decision from end to end

~~~text
 request, project, environment and current authority
          |                        |
   2  observe and bind        3  exact history and retrieval
          |                        |
          +----------- 1 ----------+
                versioned world
                       |
        +--------------+---------------+
        |                              |
  4  goals and values           7  evidence and limits
        |                              |
        +---------- 5 alternatives ----+
                       |
            6  choose work within budget
               /          |           \
        imagine     inspect or ask    test in a copy
               \          |           /
             observations return to 1, 2 and 3
                       |
            7  recheck scope and effects
                       |
             4  advise, disagree, defer
                       |
              2  permitted commit only
                       |
              3  observe delayed outcomes
                       |
              8  practice on a separate branch
                       |
              9  independent qualification
                       |
             10  scale after evidence and approval
~~~

There are two directed cycles. The operating cycle can refine a proposal immediately. The learning cycle changes the proposer in a later version. The two meet at recorded episodes and a model promotion decision. A model may never author its own passing grade.

## Regions and their limits

**Perception, language and action.** Text, names, source, screens, compiler output, traces, storage, hardware measurements and feedback each have an encoder and an exact original. Each proposes entities, roles, changes and uncertainties. Stable references survive renaming only with evidence of identity. Unmatched actors or ambiguous ownership stay unresolved. Natural language is a boundary channel. Inside the model a proposed action changes a structured plan. A printer can lower a supported plan to language-specific code and a readback must verify the result. Unimplemented lowering or lost meaning blocks that move.

**Whole-project memory.** Keep a lightweight map for every known module, public interface, dependency, open condition and active goal. Exact source and build records live in addressable storage. Full availability means a known path from the overview to each indexed detail. It does not imply a dense neural activation for every line. Treat missing coverage as a first-class record. A working set holds active alternatives. Episodes preserve what happened. Project memory retains scope and conventions. Personal memory holds explicitly scoped choices. Semantic memory shares only permitted abstractions across projects. Procedural memory keeps replayable skills. Prospective memory tracks unresolved obligations. A self-model stores observed limits. No personal or project secret moves into general learning by default.

**Reasoning, imagination and invention.** Propose alternatives at the level of observable effects and obligations. Split high-level goals, keep the parent open to revision and predict what each intervention would change. Share the same state and environmental uncertainty across alternatives. A reference migration preserves an agreed contract, a defect repair changes an explicitly disputed behavior and a feature adds obligations. Unknown coverage is a reason to inspect or ask. Invent a new latent coordinate, partition or operation when two cases collapsed by the old view require different actions. Changing a vector's basis earns no credit. Require an experimentally useful downstream distinction, recoverable old records and a removal test.

**Taste, identity and human direction.** Predict craft, fit and liking separately for each alternative. Estimate the consequences of a choice, including the user-visible result and later maintenance, before learning from it. Keep a general aesthetic prior, a project brand and an individual preference distinct. A novel direction is a new condition, with familiar and unfamiliar candidates both eligible. The partner may recommend a different approach and explain its reasons. A feasible override changes the chosen direction. It does not alter a measured fact. Only new evidence should change an empirical claim. Honest disagreement and persistent style can coexist with human control.

**Motivation.** Curiosity estimates the value of an observation. Doubt estimates the cost of a possible mistaken assumption. Surprise is a forecast error that may warrant a recheck. Frustration may indicate repeated unproductive work. Satisfaction can stop a search once requirements and scope are met. Preserve an independent engineering concern separately from the person's assignment. Treat these as testable functions. Only useful signals survive matched removals. A background cycle can propose, imagine, replay or study a gap within a bounded local budget. It cannot grant permissions, contact people or silently rewrite long-lived knowledge. This makes no claim of subjective experience.

**Scheduling.** Decide whether to re-read one detail, update the affected subgraph or rebuild. Choose batches by expected decision improvement per measured cost, including the cost of the scheduler itself. Parallel work sees immutable input versions. Merge only with verified read and write dependencies and fresh authority. Serialize conflicting changes. Abort and recompute when an input changed. Cap speculative work, give urgent work priority and ensure cancellation is observable. Measure latency, resource use and total work together. Learning cannot skip a required check.

**Verification.** Keep separate judgments for a proof under assumptions, complete enumeration of a declared finite set, observed examples, a prediction, a refutation, a dispute and insufficient evidence. Each applies to a specific claim and version. Passing tests do not establish an untested property. A trusted checker can establish a mechanical fact within its domain, while a human settles a personal criterion. A previous version's behavior may itself be the defect. A proposed correction cannot change historical truth. Unobservable differences require a question, a stronger model or a narrower claim.

**Continuing improvement.** The teacher proposes informative experiences from training history, including counterexamples to current predictions. The student changes a versioned predictor or a representation. The judge uses a separately controlled scoring interface, checks old skills, cost, calibration and authority boundaries, and can reject a candidate. A later model can revisit old experiences through their original references. Promotion requires held-out transfer to a second decision with the same discovery. An architecture that improves only by consuming the final tests is learning the benchmark.

## What we have to build together

| Capability | Reuse | Necessary change |
|---|---|---|
| 1 | [Active graph and exact reads](../foundation/README.md) | Connect the learned state to evidence lineage and compare compressed versus exact views on the same decisions |
| 2 | [Flask route](../perception/audit/README.md), [Django transfer](../perception/transfer/README.md), [ticket binding](../intent/review/README.md) | Remove task answers supplied by a driver and distinguish a supported action from its observation |
| 3 | [Snapshot and ownership tests](../memory/finish-results.md) | Run an actual change using a retained goal and evidence, then retire only the affected decisions |
| 4 | [Reader, opinions and unresolved gates](../intent/conditional/README.md) | Carry multiple interpretations into investigation, measure real preference and fail closed on unsupported claims |
| 5 | [Alternative outcome experiments](../../checkpoint-10/shared/README.md) | Test predictive alternatives against real outcomes and fresh branches, including failed plans |
| 6 | [Partial scheduling](../foundation/README.md) and [retrieval](../intent/grounding/current/followup.md) | Measure learned selection under equal budgets, simultaneous work and broad invalidations |
| 7 | [Scoped recovery](../intent/recovery/README.md), [self-model](../../11-self-model.md) | Replace idealized answers where possible and measure misses, readback and confidence on independent results |
| 8 | [Earlier learning trials](../../checkpoint-07/README.md) | Freeze a representation, reuse it beyond its original objective and reject regressions |
| 9 | [Seven integrated requirements](../../checkpoint-10/README.md) | Qualify all together on independent projects at matched cost |
| 10 | [Scale decision](../scale.md) | Deferred until qualification, learning curves and approved budget |

The research build order is to establish the common ledger and evidence boundary, connect one vertical history, train on real transitions, test attention and improvement, and challenge the whole result against alternative explanations. Each release gate remains attached to its original chapter. No permission is inferred from this design.
