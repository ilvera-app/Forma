# One foundation for Forma · A world that includes the engineer

12 December 2026 · First mathematical proposal for discussion · [Experiment](07-which-question.md) · [Earlier questions](04-five-questions.md)

**Agreed purpose.** Forma is a software engineer with world knowledge. Its own actions change the world it studies. Knowledge is useful when it improves understanding of that world, the people in it or the consequences of changing software.

**Proposal.** Start with a changing world and several possible histories of it. Every region can refer to the same people, objects, events, goals, evidence, possible actions and versions of Forma itself. Let it learn which distinctions matter for each decision. Keep enough exact evidence to challenge a learned simplification.

This is a candidate common mathematical language. We have yet to demonstrate that a learner can acquire it, use it efficiently and outperform simpler methods.

## What the research contributes

| Finding or framework | Implication to investigate | Limit |
|---|---|---|
| A [human brain imaging study](https://pubmed.ncbi.nlm.nih.gov/27657452/) found information about hidden task states in orbitofrontal activity. [Hippocampal research](https://www.nature.com/articles/s41586-024-08548-w) examines how behaviourally relevant states become distinct through learning. | Learn situations that look alike now but call for different actions because of their history. | Neither study specifies the right software data structure. |
| The [Tolman–Eichenbaum model](https://pubmed.ncbi.nlm.nih.gov/33181068/) separates reusable relational structure from the details of individual experiences. [Multimodal semantic research](https://www.nature.com/articles/nrn.2016.150) distinguishes representation from control of retrieval. | Preserve individual events. Learn transferable relationships. Let the present goal direct retrieval. | A computational analogy does not establish that the same method will transfer to code. |
| [Rat hippocampal sequences](https://pubmed.ncbi.nlm.nih.gov/23594744/) can depict paths toward goals. [Human memory research](https://pubmed.ncbi.nlm.nih.gov/22577300/) connects recalling the past with imagining the future. | Recombine experience to plan. Retain the origin of each imagined event. | A compelling simulated path can still be wrong. |
| [Predictive state representations](https://arxiv.org/abs/1207.4167) describe state through predictions about future tests. [Causal modelling](https://ftp.cs.ucla.edu/pub/stat_ser/r350.pdf) distinguishes seeing an event from intervening to change it. | Represent what an action might reveal or change. Record what was actually controlled. | Observations can support multiple causal explanations. |
| [Goal-conditioned state abstraction](https://proceedings.mlr.press/v162/hansen-estruch22a.html) studies reuse across tasks. | Let the same two situations count as similar for one purpose and different for another. | In software, a rare error can violate a hard guarantee even if its average cost is tiny. |
| [Framing experiments](https://pubmed.ncbi.nlm.nih.gov/7455683/) show that presentation can shift choices. [Inverse reinforcement learning theory](https://arxiv.org/abs/1712.05812) shows an ambiguity between preferences and how an agent plans. | Learn taste from contrasts, reasons and consequences. Retain who chose and under what constraints. | A choice alone cannot uniquely reveal a person's values. |
| [Metacognition research](https://pubmed.ncbi.nlm.nih.gov/37722748/) distinguishes estimates of uncertainty from beliefs about one's own performance. | Make Forma predict its own likely mistakes, time cost and need for help. Check those predictions later. | Confidence alone supplies no independent evidence. |

## A candidate mathematical foundation

Use a **partially observed world**. The actual state is never assumed to be fully available. Software, people, physical conditions and the engineer all participate. An external system can change even when Forma does nothing.

Let a history h contain observations, actions, versions and their order. A state s includes the project, relevant surroundings and a bounded description of Forma. A belief b(s | h) assigns plausibility to states compatible with the history. It can leave the true explanation unknown. In a distributed system, keep causal ordering where the order of two events is uncertain.

A shared question for the brain is

    P(outcome | history, intervention, assumptions)

An outcome can be a changed file, a screen, the user's experience, a measurement, or an observation that alters Forma's own belief. Each region can ask a different question about the same possible history. This does not require every fact to become a probability.

### What gets stored

Try a graph of events and claims with stable references. A claim can refer to another claim. A branch shares its past with its parent and records only changes. The model learns summaries over these records. The following is an illustrative encoding, not an inventory of every idea it can have.

    branch · subject or event · relationship · participants or value
    scope and version · evidence or assumptions · dependencies

The exact layer preserves a trace, a quoted commitment, or a proof with its assumptions. The learned layer proposes objects, relationships, analogies and likely consequences. An event record can be exact about what a sensor reported and still be poor evidence of the underlying cause. Replaying a simulation a thousand times does not turn it into a thousand real observations.

**World knowledge belongs here too.** A database timeout means the caller stopped waiting. Without further guarantees it may leave open whether the change committed. The program's return value, the stored state, what the person believes and what they do next are separate things. A realistic model needs all four. Which external facts deserve attention depends on the decision.

### How a concept can be both blurry and exact

For a set Q of questions, let A(h,q) be the answer supported by history h for question q. Answers can include a distribution, a precise observation, or an explicit unknown. For mathematical comparison use the same answer semantics and scope on both sides.

    h₁ ≡Q h₂   exactly when   A(h₁,q) = A(h₂,q) for every q in Q

This gives a precise meaning to a view of the world. Adding questions can split a group. It cannot merge groups previously separated if old answers stay fixed. Zooming out means hiding distinctions irrelevant to the smaller question set. Preserve the underlying history so a new question can recover them.

This equivalence only describes the chosen view. Two unknown answers do not license substitution. A learned similarity score can suggest neighbours. Nearness under a numerical threshold is generally non-transitive, so it cannot safely define permanent identities. A reusable concept may have multiple overlapping views and a learned account of why an outcome changes.

**Original research bet for Forma.** Learn which questions to add, from the cost of mistakes that a coarse view would have caused. Measure the value of the next distinction, including the cost of discovering it. The model must learn when to stop zooming too.

### How imagination, taste and judgement interact

For an action a, let C(a) mean it satisfies the required obligations under the declared assumptions. Track established, refuted and unresolved separately. A reversible investigation can be allowed while a release is unresolved. A mandatory guarantee cannot be purchased with a higher taste score.

For acceptable alternatives, estimate V(a | h, person, goal) from likely consequences and preferences. A provisional preference model could compare two alternatives directly. Keep uncertainty, ties and conflicting perspectives. A scalar score is useful for some local choices. It need not define a universal human preference order.

For an information-gathering action q, a starting approximation is

    value(q) = expected best decision value after seeing the answer
               − best decision value now − total cost of asking

Compare on the same scale, including the option to defer. This form assumes the question only yields information. When a probe changes the environment, evaluate that changed world and its risks too. When no credible utility is available, compare alternatives across plausible priorities and expose the disagreement. This adapts [value of information methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC7612319/) to selecting software experiments.

Curiosity might favour questions with an important unresolved consequence. Doubt might flag disagreement among reliable predictors. Discomfort might signal an exception to a recurring project pattern. Each is a proposed influence on attention. Evaluate by removing it, matching compute and counting the decisions that improve or worsen. Hard-coding the right response for each feeling would defeat the experiment.

### How the engineer appears inside the world

Represent the current model version, its observations, permissions, time budget, known blind spots and past prediction accuracy. It can compare “I can check this cheaply”, “I need to ask the owner”, and “I should leave it open”. Record estimates before the attempt. Compare them with realised errors and costs afterwards. A limited self-description avoids an infinite model of the model.

The teacher seeks consequential gaps. The student proposes explanations or changes. The judge attempts to distinguish the alternatives with evidence unavailable to the student at prediction time. Keep a separate evaluation outside all three. Judge and teacher must each earn their place against simpler controls.

## Two walkthroughs

### Same operation, different consequences

[Two real functions](05-measurements.md) share the name capitalize and agree on 480 cases. Empty input yields undefined in one and an empty string in the other. The callers below are hypothetical. We supplied them to illustrate the mathematics.

| Question | First implementation | Second implementation | Can this view distinguish them on this input? |
|---|---|---|---|
| What text appears if the display replaces missing values with empty text? | Blank | Blank | No |
| Is the returned value a string? | No | Yes | Yes |
| What does a save operation do if undefined skips writing and an empty string clears the old name? | Keeps old name | Clears old name | Yes |
| Which behaviour did the person want? | Unknown | Unknown | No. Ask for the missing intent if it affects the choice. |

The same two implementations can share a concept while remaining distinct objects. No score for stylistic consistency settles the person's intent. A display-only check cannot certify storage behaviour.

### Same observation, different hidden states

Suppose a save request times out. In one possible history the server completed it before the acknowledgement was lost. In another the server never received it. A blind retry can have different consequences. The model should discover whether a reliable status check exists, what repeated requests mean, whether delay matters and what the user sees. A read may itself be stale. This is a proposed test scenario. No such ability has been demonstrated.

The same mathematical question fits both examples. Which possible histories still fit what we saw, and which difference would change our next action?

## Where the proposal could fail

- A hand-written graph might already contain the valuable distinctions. Compare with a baseline given the same graph and no learner.
- A learner might predict outputs well while failing to anticipate user consequences. Evaluate downstream effects separately.
- A model might memorise one profitable test. Our [new retrospective experiment](07-which-question.md) exposed exactly that risk.
- A shared representation might lose rare details or demand excessive coordination. Compare separate specialised representations with equal evidence and compute.
- Whole-project revisions can touch almost everything. Measure the cost of finding, validating and propagating a change, including conflicts between branches.

## Next decision together

Choose the first consequence Forma must learn to anticipate. I recommend a small real feature where two implementations look identical on screen but preserve different saved state. Keep what the person expects hidden during prediction. Compare with the same task under a different explicit intent. A useful model should change its investigation or decision for a defensible reason. A fixed rule that always tests empty strings should fail to explain the change.
