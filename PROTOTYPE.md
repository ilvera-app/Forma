# Forma 1




[Continuous practice, learned representations and the V1 transfer audit](results/basis-stream/README.md)

[Neural coordinates, continuous learning and independent V1](results/coordinate-v1/README.md)

[Learning hidden dynamics, exhaustive checks and independent V1](results/continuity-v2/README.md)

[Persistent learning across environments, fixed V1 and measurement speed](results/experience/README.md)

[Learning hidden transitions from final outcomes and V1 transfer](results/terminal/README.md)

[Neural intent, causal forecasts and the V1 score audit](results/intent-field/README.md)

[Issue-only experiments, learning from program structure and independent scores](results/inquest-v1/README.md)

[Active sensing and repository experiments](results/contrast-v1/README.md) · [Interactive scorecard](results/contrast-v1/scorecard.html)

[General V1 and V2, issue-only repairs and learning plateau](results/general-v2/README.md)

[Transfer, retention and repository repair](results/growth-v1/README.md) · [Tested historical patch](results/growth-v1/simplified.patch)

[Consequence learning, speed and forgetting](results/delta-v1/README.md)

[Shared learning and real coding transfer](results/joint-v1/README.md) · [Inspect all 164 coding attempts](results/joint-v1/coding.html)

[Verified planning and temporal learning](results/process-v1/README.md) · [Replay 960 planning attempts](results/process-v1/replay.html)

A local research prototype for software changes. It can inspect a project, propose a patch, try to disprove it, remember a useful behavior and reconsider the decision. It works best on small Python functions with observable examples. It still makes wrong suggestions.

**[Open the walkthrough](START.html)** · [See the evidence](RESULTS.md) · [Read the plan](PLAN.md) · [Original quality requirements](research/architecture/chapters.md)

Open **START.html** in a browser. It works offline. Try a negative wait in the ferry example. In **Learning**, reverse the deliveries and compare the decisions before and after the system learned. **Inside Forma** shows the recorded changes in memory and internal signals. There is no setup or form to fill in for the walkthrough.

## Broader training and longer decisions

[Open the latest comparison](results/induction-v1/scorecard.html) · [Read the evidence](results/induction-v1/README.md) · [Download both inference variants](results/induction-v1/forma-induction.zip)

The revision scored 79.61% on the original synthetic decisions, 78.67% on fresh draws and 61.56% on alternate mechanisms. It did not pass the broader transfer checks. The editor remains unchanged.

## Temporal learning and transition memory

[Open the temporal scorecard](results/recurrent-v1/scorecard.html) · [Read the evidence](results/recurrent-v1/README.md) · [Download the CPU demo](results/recurrent-v1/forma-experience.zip)

The conservative candidate reached 57.66% on the original test. The adaptive variant reached 56.64% and improved eight-step predictions when given more observations. This earlier experiment remained below 75%.

## Relational candidate

[Open the offline scorecard](results/relations/scorecard.html) · [Read the full study](results/relations/SHARED.md) · [Download the CPU predictor](results/relations/forma-relations.zip)

The first relational candidate reached 42.50% on the original test. It improved both fresh suites overall but missed the sequence requirement. The editor remains unchanged.

## Shared-model baseline

[Open the December 16 scorecard](results/shared-v1/README.md). One unchanged checkpoint chose correctly on 313 of 1,280 generated decisions (24.45%). It also predicted the complete outcome of the correct choice on 55 cases (4.30%). The joint training phase added one correct decision versus its pretrained starting point.

## Discovering numerical representations

[Read the experiment](results/dimensions/README.md) or [download the CPU demo](results/dimensions/dimension-demo.zip). Forma learns coordinates from changes in anonymous measurements and chooses which experiments to repeat. It recovered more hidden factors than equal allocation in a controlled test. The complete system has yet to establish a reliable prediction advantage over a tuned kernel.

## Hybrid planning and verification

[Read the comparison](results/possible/README.md) or [download the CPU demo](results/possible/hybrid-demo.zip). Forma can test four first moves and distinguish a predicted solution from one forced by the observations under explicit assumptions. The hybrid and symbolic planners tied on unfamiliar simulated tasks. No update was promoted.

## Neural world model

[Open the nonlinguistic learning study](results/neural_core/README.md) or [download the CPU demo](results/neural_core/neural-demo.zip). The experimental network predicts effects and preferences from experience. It does not control editor changes.

## Persistent reasoning on real projects

[Open the historical issue and withheld-example evaluation](results/field/README.md). The prototype restored prior experience across restarts. It reproduced 12 observed failures across 181 reports. No proposed patch passed the independent repair standard.

## Joint reasoning and generated repairs

[Open the integration study](results/bridge/README.md) or [download the 40 regression examples](results/bridge/repairs.zip). Forma learns a stateful predicate from a trusted reference and tests an earlier implementation. The experiment is separate from repository edits.

## Learning hidden state

[Try the decoder example](results/temporal/demo.html) or [read the temporal reasoning study](results/temporal/README.md). Forma tests when identical observations hide different futures. The report includes rare events it could not discover.

## Nonverbal reasoning core

[Open the reasoning study](results/reasoning/README.md) for experiments on coordinate discovery, active probes, learning intent from feedback and retaining knowledge through changing conditions. [The experimental API](discovery/mind.py) is separate from the editor.

## Learning consequences and language

[Executable models, fresh software issues and reverse English training](results/intervention/README.md) cover a separate research branch. The results include comparisons with starting from scratch and a test of whether learning to describe an operation teaches Forma to recognize it in human questions.

## Independent intent experiment

Run `python -B -m studies.intent_example 56` from this folder to replay the sqlparse comment-removal case on its original repository snapshot. The command verifies the saved intent digest and shows the recorded revision comparison. [Repeat audit](results/intent_core/repeat-audit.json)

[Read the 207-case evaluation](results/intent_core/README.md) · [Inspect failing and passing observations](results/intent_core/holdout/cases.md) · [Use the experimental compiler](results/intent_core/METHOD.md)

## Intent and evidence

[Why real requests fail](results/laws/README.md) · [Run the relational preview](intent_laws/checkout.py) · [See the evidence gap](results/laws/checkout.json)

## Five-hour evaluation

[Open the offline dashboard](results/horizon/index.html) · [Read the full results](results/horizon/README.md) · [See the method](results/horizon/METHOD.md)

The learned model improves bounded Python repairs. It produced no patch on 84 real maintenance requests. The opt-in model remains separate from the default engine.

## Adaptive coding experiment

[Read the pilot](results/horizon/ADAPTIVE.md) · [Evaluation contract](results/horizon/PROTOCOL.md) · [Inspect the two-file example](build/horizon/preview-q1phxxm9/result/proposal.patch). The opt-in project preview supplies more candidates when the initial recall is uncertain. Forma still uses the project judge before emitting a patch. The pilot separates operation restoration from generating a whole routine.

~~~powershell
python -B -m forma.horizon examples/ferry "Fix billable and charge to calculate the correct cost."
~~~

## Finding a procedure in a large archive

[Compare retrieval methods](results/retrieval/inspect.html) · [Study, limitations and usage](results/retrieval/README.md) · [Full index](results/retrieval/scaling/all-routes.sqlite) · [Compact index](results/retrieval/scaling/learned.sqlite). Forma can use behavioral evidence to narrow a finite archive of 65,536 procedures and can infer useful links between Python definitions. Exact verification is restricted to the finite-machine experiment. The editor remains unchanged.

## Learning what to retain

[Compare the histories](results/retention/inspect.html) · [Study, limits and reproduction](results/retention/README.md) · [Persistent learner](forma/persistent_learner.py). Forma can compress a measured transition system, learn which procedures recur and reuse a procedure on a different input. These tests cover mathematical rules and file cursor behavior. The code editor remains unchanged.

## Inside a learned mathematical operation

[Step through 22 recursive solutions](results/growth/inspect.html) · [Read the evidence and limits](results/growth/README.md). The prototype extracts smaller operations from observations, recombines them and challenges their predictions. The software change engine remains unchanged.

## Inventing reusable procedures

[Run the discovered loop](results/procedures/inspect.html) · [Study and limitations](results/procedures/README.md). Forma now searches a small language of relation programs, retains reviewed solutions and can learn how to combine their intermediate results. These are experimental paths. The original code engine is unchanged.

## Reasoning and intuition

[Explore the speed and quality comparisons](results/intuition/inspect.html) · [Methods and limitations](results/intuition/README.md). Certified pruning reproduced every original graph on 72 new synthetic systems in about a quarter of the time. A reusable planning index preserved 6,016 decisions on familiar systems. The unrestricted learned shortcut lost accuracy. These paths are opt-in.

## Discovering hidden state

[Try the hidden-switch viewer](results/signal/inspect.html) · [Read the evidence](results/signal/README.md). Two histories can end on the same display but have different futures. Test the learned bit on device 60, then inspect an error. This optional experiment uses python-sat and does not replace the default engineer.

## Discovering relationships

[Inspect the learned connections](results/relations/inspect.html) · [Read the evidence](results/relations/README.md). Toggle the inputs or select **Show a missed effect**. The adaptive learner recovered 44 of 48 complete worlds when it could set each sensor. When it had to navigate to its own experiments it recovered seven of 36 reachable worlds in a separate study.

## Predictive knowledge experiment

[Read the diagnosis and four controlled tests](results/coupling/README.md). A small resettable device lets us separate learning a world, remembering it and making a plan. The opt-in prototype can withdraw a forecast after contradictory evidence. The default coding path is unchanged.

## Continuous reasoning preview

[Results, failure analysis and audit](results/carry/README.md) · [Checkpoint engine](forma/carry.py)

Run this command twice in PowerShell from the Forma folder. The second call reuses the saved evidence for the same project, request and function. It still checks the emitted Python against all available calls.

~~~powershell
python -B -m forma.carry_trial .\examples\ferry "Calculate the total charge for a wait at the given rate."
~~~

Appending assertions makes new evidence available to the next call. The last assertion is reserved for verification. State is local under `state/carry/projects`. The preview never edits project code. Add `--build` to try the experimental fragment-reuse policy in a separate history.

## Shared learning across task types

[Mixed study and limitations](results/induce/README.md) · [Generated subset-XOR program](results/induce/subset_xor.py) · [Trace and disproof checks](results/induce/witness.json)

Run the read-only experimental agent on an existing example in PowerShell from this folder.

~~~powershell
python -B -m forma.unified_trial .\examples\ferry "Calculate the total charge for a wait at the given rate."
~~~

It uses one learned program memory for mixed inputs. It holds a project example back from selection, replays the emitted program in a restricted guest and attempts translation validation on supported scalar code. This is a research preview with no permission to edit files.

## Learned operation demo

[Evidence and limits](results/discovery/README.md) · [Teacher](forma/learn_ops.py) · [Runtime](forma/discovery_agent.py)

From the Forma folder, run this PowerShell command to watch a proposed operation fail on a new observation, then see the replacement that passes the independent checks.

~~~powershell
python -B -m forma.discovery_agent .\examples\routes "Build the route label using the third field, a slash, and the first field."
~~~

It reads project assertions and never executes project code on the host. It checks generated Python in the restricted guest. The optional `--remember` flag saves a local receipt for the same project revision. This command handles string transformations. The default agent has not changed.

## Read-only experiment with independent checks

[Results, failure analysis and reproducibility](results/focus/README.md) · [Study contract](studies/FOCUS.md)

From this folder, run the following in PowerShell.

~~~powershell
python -B -m forma.focus_trial .\examples\ferry "Calculate the total charge for a wait at the given rate."
~~~

The experimental reader suggests a function from the project. The search uses two observations. The verifier checks extra examples in a restricted guest and records rejected candidates. A preview has no permission to edit files. A confidence score describes the first learned ranking only and cannot authorize a change. The new reader and search weights remain separate from the active agent.

## Try it on this machine

Open PowerShell and run the two lines below. The project already contains the examples it needs.

~~~powershell
Set-Location <path-to-Forma-Code>
python -B -m forma --history first-depot --separate pursue .\examples\depot "Implement stock_days" --new
~~~

The first try usually stops. Forma then studies the other calculation in the project, tries again and checks the result. It can generate a loop in **warehouse/reports.py**. The final path in the console points to a new **build** folder. Open **proposal.patch** or **preview/warehouse/reports.py** there. The source project stays untouched.

Run the same second line again to reuse what it learned. Use a fresh history name to repeat the cold start. In the same directory, these commands show the latest decision and check the recorded history.

~~~powershell
python -B -m forma --history first-depot trace
python -B -m forma --history first-depot audit
~~~

## Two helpers with only caller tests

~~~powershell
python -B -m forma --history tickets --separate pursue .\examples\crossing "Fix fare and handling." --protect fares/tickets.py --protect tests/test_prices.py
~~~

Compare with **--direct-tests-only** on a fresh history. The caller tests give the missing helpers no direct local examples. The default method can derive local values when the caller equations force them. Evidence outside those calls can still change the answer. When a later test refutes the previous favorite, a second attempt can reopen earlier alternatives.

For a separate numerical experiment, **--quantities** searches for small integer combinations of intermediate results. Use the [limitations](RESULTS.md#combining-intermediate-results) when reviewing them. Extrapolation can fail on every delayed change.

## Make a new walkthrough

~~~powershell
python -B -m forma --history crossing tour
~~~

Open the path ending in **open.html**. This is a scripted integration exercise. The software runs the billing change, challenges an assumption, computes a new invoice, investigates a lost database reply, tests rollback and renders competing cover designs. The exercise supplies the order, examples and a temporary direction. **Learning** and **Results** refer to separate recorded studies. A new tour does not retrain the shared model or rerun those studies.

Add **--plain** after **tour** to skip visual design and the browser. The command still writes a local page.

## Investigate a project

~~~powershell
python -B -m forma --history stock --separate sweep .\examples\stockroom
python -B -m forma --history stock reflect .\examples\stockroom --steps 2
python -B -m forma --history stock audit
~~~

This finds the faulty subtraction and proposes adding the received amount. Only supported literal calls are executed. A warning about an unresolved caller matters even if every observed call passed. Add **--inspect** to **sweep** for observations alone, or **--fresh** to repeat checks instead of reusing unchanged evidence. **--discover** lets Forma run extra experiments on intermediate values. **--learn-state 1** studies one supported sequence routine.

For a specific change, try both requests below. The first protects one faulty file, so Forma should hold the patch when the shared invoice still fails. The second explicitly requests both changes.

~~~powershell
python -B -m forma --history fares --separate pursue .\examples\ferry "Fix charge. Keep billable unchanged." --protect ferry/wait.py
python -B -m forma --history fares pursue .\examples\ferry "Fix charge and billable."
~~~

For another project use its directory in place of a fixture. Give it a unique **--history** and **--project**. **--protect** takes a project-relative file path and can be repeated. **--document** supplies a project-relative source of worked examples. **--new** allows a proposed new function in the preview. It gives no permission to edit the actual project.

| Command | What it does |
|---|---|
| work | One ordinary attempt. Uses the smaller repair path for supported non-expression bodies. |
| pursue | Adds limited investigation, a possible second attempt and a fresh review of the proposed result. |
| focus | Ranks project files for a request without proposing edits. |
| read | Shows provisional interpretations, including competing readings. |
| follow | Infers related locations from one observed edit. The alternatives still need behavior checks. |
| compare | Reviews local code, writing or visual options for a named project and reader. |
| design | Generates and renders cover alternatives, checks layout and records a recommendation. |
| retry | Investigates two save behaviors using a disposable local SQLite database. |
| reflect | Reopens recent evidence, tests disagreements and keeps questions for later. |
| recover | Recovers an interrupted episode. |
| restore | Returns local memory to an earlier complete checkpoint. External files are outside this action. |

Use **python -B -m forma --help** and **python -B -m forma pursue --help** for details. Keep history options before the command. **--budget** counts proposed expressions per goal and attempt. It excludes program execution, follow-up observations, rendering and review. **--patterns auto** uses previously measured combinations on a second attempt. **--patterns effects** or **--patterns types** explicitly reserve some first-attempt budget. **--experimental-signals** lets internal signals influence programming effort. That policy has no established quality advantage.

## What to trust

A **checked preview** means the proposal passed the listed checks within the stated scope. It can still be wrong. Inspect **summary.json**, **world.json**, **timeline.json** and **recheck.json** for a partner decision. A hold can keep a question open. A conflicting written example can prompt review. When available, **inverse.patch** is the reverse change for the precise preview. Recheck the version before any outside use.

The verifier uses the local restricted Python guest. It reads supported static definitions and caller links, including unambiguous directly imported helpers. It does not execute an entire repository, package initialization, external services or a full native test suite. For some integer expressions there is a second target and a separate proof with a stated range. Those checks cannot establish whether the user wanted this change.

## Experimental transfer preview

[Read the external test results](results/unfamiliar/README.md). The optional preview ranks likely Python functions from a description and proposes an anonymous implementation using direct examples in the project. Its recommendation can be wrong. It cannot change a project or replace the active engineer.

~~~powershell
python -B -m forma.tryout .\examples\ferry "Calculate the total charge for a wait at the given rate."
~~~

It ranks three functions, proposes multiplication and checks the printed function in the guest. Add **--protect ferry/fees.py** to see a hold. The weights live in **models/transfer/**. No evaluation data or remote service is needed to run it here.

## Continuous learning

[Short training results](results/training/streaming/README.md) · [Restart proof](results/training/streaming/restart-proof.json) · [Training contract](studies/CONTINUOUS.md)

The training entry point now defaults to six short blocks. It writes the model, AdamW state, teacher priorities and random streams together. The separate judge cannot reset the next block. The independent single-decision practice exercises in the walkthrough do not start a prolonged run.

The pilot used the following three commands in order. Each started a new Python process. The saved run is immutable. A future reproducibility experiment would need a new name.

~~~powershell
python -B -m studies.night streaming --until 2
python -B -m studies.night streaming --until 4
python -B -m studies.night streaming --until 6
~~~

## Local files and requirements

- **forma/** holds the runtime and training code. **models/** holds weights and receipts. **examples/** holds authored exercises. **build/** contains generated previews.
- **state/histories/** stores the local record. Requests, examples, code and preferences can be present in histories and exports. Keep these private. A new history normally inherits the earlier research demonstration. **--separate** starts an empty history. Choices for one person are scoped, but this is a single-user workspace.
- **state/** also holds private study inputs and caches. **results/** contains evaluations and frozen versions. **studies/** and **evaluation/** contain the methods and analysis scripts. Many writers deliberately refuse to replace an earlier result.
- Keep this directory beside **Forma-research**. The runtime uses its local memory implementation, text and vision sensors, Python guest and libraries. This is a workspace build. Copying the small weights alone is insufficient. The [environment record](results/first/environment.json) describes the initial setup. The tested host uses Windows and Python 3.12. Visual rendering also uses local Node, Playwright and Chrome.
- The prototype runs on CPU. There is no always-on job. Reflection and student practice run within explicit bounds. A rejected student cannot replace the shared model. An accepted preview cannot authorize an outside action.

[Build order](BUILD.md) · [First evaluation protocol](evaluation/PROTOCOL.md) · [Measurements](RESULTS.md) · [Eight-hour training results](results/training/README.md) · [Training plan](studies/OVERNIGHT.md)
