# Can an observed effect become a reusable concept?

15 December 2026 · Development protocol before building the adaptive learner

Revisit the [original save and retry problem](../../Forma-research/checkpoint-10/README.md). Learn from interactions with real software. A user sees a timeout after submitting a change. Was the change committed? Can the system find a plan that works in either case, know when it must first ask a question, and revise its choice after a change to the software? The application and operation vocabulary in this experiment are supplied. No answer or distinction belongs in the learner. Human input should be unnecessary.

## A representation to test

An experience has an action history and an observed response. Group histories only while they are indistinguishable by the experiments we have performed. A later observation may force an extra dimension defined by the effects of a continuation. Each dimension separates histories whenever the new response differs. The current representation can produce a forecast for any sequence of actions, choose a future that distinguishes two histories, or find a decision that works across several possible histories. The same learned numbers serve all three questions. The learner receives action ordinals and discrete observations. It has no action names, source code, internal state, planner goals or state counts.

Use the same principle as the [earlier byte learning study](../../Forma-research/architecture/whole/streams/README.md), generalized to multiple observable effects, arbitrary action alphabets, projects with revisions and conditional action plans. Retain the supplied algorithm and all task-specific assistance in the report.

## First integrated case

Create a temporary SQLite database with independent writer and reader connections. Reset it before each trajectory. The adapter exposes actions including a staged local change, a submission, a read, a reset and two kinds of timeout. A completed submission can commit before the reply is lost. A dropped request may never reach the database. Change a uniqueness constraint between revisions and keep a copy of the old observations. Observe the visible response after each requested history. Final independent readings use the separate connection. The adapter is a controlled application, not evidence from a production service. No real account or database may be touched.

Learn an anonymous model with a bounded observation budget, give it the possible histories, and minimize worst-case actions subject to allowed actions, hard effects and final goals. Distinguish planning over several unresolved states from clairvoyant access to the actual state. The planner may branch on a new visible response. An offline draft and a confirmed shared save are different goals. Use actual measurements to check all paths of the finished plan, including independent durable and local counts. Preserve ambiguity when information is insufficient. Transfer only the old separating experiments between versions. Never transfer their answers as evidence.

## Evidence and comparisons

Keep the first model. Compare a refined learner with no refinement, equal-query random searches, lookup or a recent-observation predictor, and revival of the old skill on the new version. Include a control that takes away the new distinctions. Charge interventions, restarts, transitions, emitted code and checks. Do not query grading traces in training. Grade a frozen candidate on long disjoint sequences, aliasing of states with the same visible reply, and planning after disturbances. Separately test hard stops, contradictory observations, a deliberately wrong model, unsupported goals, service revisions, stale permissions and rollback. Validate every state/action pair of the emitted implementation. That establishes translation of the model, not equivalence to the underlying software.

A promoted local skill must predict every separate judge trace and pass the scoped execution checks. It is still an empirical hypothesis. A contrary observation reopens its use. A failed trial must return uncertainty and cannot overwrite a previously qualified version. Retain all counterexamples and scope. No global learner promotion, owner feedback, automatic deployment or claim of unconditional correctness follows. Generalization to unfamiliar interfaces and independent projects is a separate measurement.
