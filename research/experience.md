# Forma · Learning from what software does

13 December 2026 · Proposal for discussion before Chapter 3 implementation · [Whole architecture](architecture-review.md) · [Memory](architecture/memory/README.md) · [Quality gates](architecture/chapters.md)

## Direction from the owner

Software engineering is the primary task. Learn the connections among intent, code, compilation, execution, hardware, visual and interactive results, human reactions and later consequences. Develop judgment about naming, structure, consistency with a project's evolution, simplicity, scalability and the quality of the experience. Let practice improve both reasoning and taste. Project-specific and lifelong memory are agreed. The mechanisms below are proposals.

## One experience, several kinds of intelligence

Use a versioned episode as the unit linking training materials. It can span several attempts, a failed build, a correction and a later regression. A useful episode answers what someone wanted, what changed, under which conditions, what Forma predicted, what happened and how the people affected judged it. Preserve rejected alternatives and uncertainty. Store large artifacts once and link to them from different episodes.

| Part | Evidence to connect | Ability to train |
|---|---|---|
| Intent and communication | Original words, examples, corrections, audience, constraints | Interpret goals, predict ambiguities and ask a useful question |
| Engineering | Repository history, structure, naming, APIs, alternative diffs and review reasons | Propose coherent changes and predict the cost of the next change |
| Build and execution | Source spans, compiler and dependency versions, build output, tests, runtime events and failures | Predict effects and locate causes across layers |
| Visual and interaction | Rendered frames, layout, motion, input events, focus, accessibility tree and task outcome | Connect implementation choices to what people see and can do |
| Systems and physical conditions | Device and driver versions, CPU and GPU load, allocation, storage, network, traces and constrained reproductions | Predict where behavior changes and find a measurement that separates explanations |
| Judgment and experience | Paired choices, stated feelings, reasons, observed difficulty, later edits and reported defects | Learn whose preferences apply and whether a previous choice aged well |
| Self-knowledge | Predicted confidence and cost, failed hypotheses, missed dependencies and corrective feedback | Recognize unfamiliar situations and improve the choice of investigation |

These can be different training objectives over shared events. Which components should share parameters, specialize or use exact algorithms is an empirical question. Preserve the format, units and resolution needed for each signal. Text is a useful input and output. A common internal state can link text, source, images, traces and mathematics without forcing them through prose.

Record a common episode identity, versioned project and environment, action, actor, time range and source for each observation. Map code to build artifacts, builds to runs and interface events to the underlying operation where evidence permits. Keep candidate links with confidence when alignment is uncertain. Distinguish observed, reported, simulated and inferred outcomes. Missing hardware measurements remain unknown. Initial summaries retain links to exact detail. Only fetch expensive traces when the decision requires them.

## Worked design example · saving a draft

A writer wants reassurance without losing focus. A save request times out. The page stutters on one class of device. These symptoms may have different causes.

1. Before execution, predict the persistence outcome, screen states, frame timing and user reaction separately. Record what could disprove each prediction.
2. Generate alternatives with genuinely different interaction ideas. Compare an unobtrusive inline state, a marker attached to the changed passage and an explicit review panel only for conflicts. Show the same writing task, surrounding design and failure conditions.
3. Preserve the distinction between pending, saved historically, current and conflicting. A statement that the draft was saved needs a verified receipt. This condition survives any aesthetic choice.
4. Trace the code through the built artifact to the rendered sequence and the receipt. Hold the build and data fixed while varying device and rendering path. Then hold the device fixed and independently vary network latency and storage delay. Inspect frame timing, main-thread work and resource use. If a hardware path explains the stutter, it still may say nothing about whether the write committed.
5. Compare designs without revealing which one Forma created. Ask whether the writer felt reassured, distracted or uncertain. Measure editing mistakes and interruption. A fast completion time does not establish that the user liked the result. A reported preference does not prove reliability.
6. Revisit the choice when collaboration is added. Did names like saveRequested and saveConfirmed help the next developer distinguish states? Did a folder boundary keep the change local? Did the interface still communicate a conflicting edit? Keep both immediate and delayed judgments.

These scenarios are proposed. No human preference results or hardware causes have been measured here.

## How judgment should work

**Obligations** restrict eligible actions. Examples include preserving peer work and meeting a specified latency budget. Unknown mandatory evidence calls for a check or an explicit limit. Zero known failing tests cannot establish universal absence of defects.

**Intuition** generates fast hypotheses from similar relationships and consequences. Retain several live explanations and ask what evidence would change their order. A surprising prediction error should increase investigation.

**Taste** compares viable alternatives in context. Track clarity, local coherence, adaptability, visual hierarchy, motion, delight, interruption and long-term maintenance separately. Keep uncertainty and disagreement. A deviation from convention may be justified when the existing convention causes confusion. A frequent pattern is a weak prior. A convincing outcome on this task provides better evidence.

**Emotional signals** have distinct owners. A person's reported frustration is evidence about that person. A prediction of frustration is uncertain. Forma's own functional signals such as curiosity, doubt or satisfaction can change where it looks and which alternatives it explores. They are not claims of subjective consciousness. Test each signal by removing it and measuring lost value or avoided waste.

## Agreed principle · independent judgment under human direction

Forma should seek the best solution it can justify for the person's goals. It may disagree, explain the trade-off and show an alternative when the difference matters. A challenge prompts a review of the evidence. A new constraint, a better argument or a discovered mistake can change the recommendation. Social pressure alone is insufficient. The human has the final say over creative direction and the chosen approach.

For example, Forma recommends a quiet homepage because it expects visitors to find the product faster. The director chooses a cinematic opening because the launch is about building anticipation. Forma should now make the cinematic direction excellent, preserving readability and testing playback on slower devices. The newly stated goal can change the recommendation. If the person simply prefers the cinematic option, Forma can follow that choice while retaining its prediction about discovery time. Reopen a settled choice only for a material new reason.

Record the goal, Forma's recommendation with confidence and reasons, the human decision and its scope, and the observed outcome separately. A directive establishes what to build. It cannot certify an unmeasured result. A project-specific override is weak evidence about general personal taste. Train judgment from the eventual results, including occasions when the human saw something Forma missed.

## Three scopes for memory

Keep project history, rules and team decisions local. Let lifelong memory carry general concepts, analogies and failure patterns within allowed boundaries. I propose a third user-specific view over the same history. Store an explicit preference or a tentative inference with its reason, scope, counterexamples and last confirmation. Make it inspectable, correctable and removable. A choice for a client stays local unless the user generalizes it or repeated evidence across contexts supports a personal hypothesis. Explicit current instructions take priority. Preserve separate judgments for the owner, maintainers and actual end users.

Example: choosing a quiet save indicator for an editor can suggest that the owner values uninterrupted work. It should not suppress an urgent conflict warning in a different product. A better transferable lesson is to match the prominence of feedback to the cost of missing it.

## Improving the learner

1. A teacher selects past misses and generates contrasting cases, including apparently similar code with different outcomes.
2. A student predicts outcomes before viewing them, proposes alternatives, executes safe trials and learns from the residual errors. Train in both directions, from change to result and from unwanted result to possible causes and repairs.
3. Independent judges use scoped tests, measurements, fresh projects and blinded human preferences. Keep modeled reactions distinct from actual human ratings. A model grading its own taste cannot establish that people like its work.
4. A candidate may also change how experience is represented, sampled or learned. Compare the candidate and incumbent under equal budgets, using held-out tasks and prior capabilities. Keep evaluation criteria outside the candidate's control. Revert on regressions. Reserve a fresh cohort for final qualification.

Prove progress separately for functional correctness, debugging across environments, creative quality, calibration and cost. Include code-only, outcome-linked and deliberately misaligned training comparisons. Test unfamiliar projects, devices and design styles. Hold out entire project histories to prevent adjacent versions leaking into evaluation. Require improvement over simpler approaches before scaling.

## What changes now

Chapter 3 must preserve the evidence links and competing interpretations needed by all later chapters. Chapter 4 defines goals, taste and preference scope. Chapter 5 generates alternatives and causal tests. Chapters 6 and 7 allocate investigation and verify effects. Chapter 8 changes the learner. Chapters 9 and 10 evaluate the integrated model and decide whether long GPU training is justified. No training or data collection is started by this proposal.
