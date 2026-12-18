# Does Forma transfer what it learns into working repairs?

16 December 2026 · [Inspect all 164 Python attempts](coding.html) · [Earlier planning experiment](../process-v1/README.md)

**Decision** Keep the existing defaults. The shared learner can find verified fixes in small programs. On historical repositories it produced no independently confirmed repair. Persistent updates decreased performance on the original decision test. The retention gate prevented that loss by discarding the updates for that task.

## What was connected

[Session](../../discovery/joint_session.py) journals the same [online value model](../../discovery/joint_core.py) across code edits and route attempts. A candidate has an estimated utility, an alternative estimate, confidence, support, similarity and cost. A regularized least-squares model updates sufficient statistics from observed results. It estimates uncertainty from the inverse regularized covariance. The coding agenda uses a causal loss comparison to blend this forecast with an initial preference. It records reusable edit contexts and tracks which public goals an edit restores or breaks. Two edits can be tried together when their observed contributions complement one another. Each combination must be executed.

The planner now queries the retained relational model and neural action model, then blends their evidence through the shared scorer. The previous learned graph search still chooses reachable probes and verifies every step. Successful route membership supplies weak feedback. Actions omitted from the selected route may still be useful elsewhere. The decision adapter ranks eight supplied actions using the existing hybrid and temporal predictors. The default live session starts from practice weights. A coding checkpoint can be supplied explicitly.

These adapters use different feature meanings and reward rates. For example, an edit can get nearly zero credit after one failed test, whereas the general model estimates joint goal satisfaction. The shared weights are an experimental connection. There is no single learned representation covering arbitrary Python, project semantics, time and user intent. The reader, binary representation, edit vocabulary, planner, verification rules and update criteria remain engineered. The benchmark adapters reuse the underlying components, with different action limits and initialization. No production service was installed.

## Unchanged decision benchmark

[Practice](training.json) used four rounds across eleven generators, with 264 training and 88 held-out worlds per round. Only the second update passed. Each row below compares the same inputs and unchanged goal/constraint checks. Original choices replayed exactly before applying the scorer. The other sets were newly drawn. No test outcome updated the model.

| Set | Previous | Shared scorer | Difference |
|---|---:|---:|---:|
| [Original](choices/v1.json) | 1019/1280 | 1018/1280 | −1 |
| [Fresh](choices/fresh.json) | 989/1280 | 990/1280 | +1 |
| [Alternate mechanisms](choices/alternate.json) | 799/1280 | 796/1280 | −3 |
| [NumPy operations](choices/software.json) | 328/573 | 331/573 | +3 |

No set passed the predeclared promotion criteria. Original temporal accuracy moved from 52 to 50 of 256. Fresh temporal moved from 34 to 36. Of 1,280 original choices, 935 also predicted the exact chosen effect, unchanged. Three invalid NumPy cases were excluded by the existing generator. Scores in the JSON are ordered as successful choices, preservation failures and successful choices with exact effects.

## Actual coding

### Historical issues

The [181-report replay](field/scores.json) used existing parent-side evidence and the original grading logic, adapted to read new proposal paths. It compared scratch, transferred and online rankings over the same edit vocabulary and at most 48 edits per arm. The upstream checkout was untouched. Existing reports are a repeated benchmark. The historical issue parser and reproduction stage were frozen.

| Stage | Reports |
|---|---:|
| Parsed | 64 |
| Executed project code | 41 |
| Selected probe | 21 |
| Reproduced historical change | 12 |
| Reproduced with another independently failing claim | 2 |
| Proposed a patch, each arm | 4 |
| Matched later behavior on initial probe, each arm | 1 |
| Passed original strict grader, each arm | 0 |

Only two reproductions contained the extra failing evidence the strict grader requires. This limits the measured success rate even for a better patch generator. Do not equate absence of confirming evidence with a demonstrated wrong fix.

### Published Python repair exercises

On [QuixBugs](https://github.com/jkoppel/QuixBugs/tree/4257f44b0ff1181dedaedee6a447e133219fcebf), the [31 programs with JSON examples](bugs/scores.json) were used. The owner selected one visible failing example when available and filled roughly half the examples with a random split. Four programs had no remaining failing hidden check. Every program counts. No correct source was supplied to the solver. The local adapter used restricted builtins, a syntax filter and trace limits. It is specific to these files and is unsuitable for arbitrary untrusted code.

The updating system proposed eleven patches. Seven passed the visible and held-out examples, six repaired a separate hidden failure. Scratch achieved seven strict repairs, frozen six and the flat search seven. None of the attempted combinations yielded a strict repair. These public observations supplied the next coding checkpoint. Hidden results did not train it. Subsequent changes were tested on another benchmark.

### HumanEvalPack

The [Python split of HumanEvalPack](https://huggingface.co/datasets/bigcode/humanevalpack/tree/f77fd1bea1eae17842ecbcae7da2a98a89166c61) supplied 164 buggy functions, public example checks and separate tests. The importer discarded the canonical solution and bug metadata. This is an adapted internal trial, not an official leaderboard result. The programs are human-written benchmark bugs, not historical project issues.

The evaluator precomputed a public response cache for up to 128 syntactic single-edit candidates per function, using isolated WASI Python. This costs more than the model's 40-query allowance. The model was charged for each result it inspected. Pair proposals were executed on demand. A task ended at the first public pass or the budget. Prediction journals were locked and restarted after task 82, before private grading. Seven public baselines were unavailable, fourteen had no observed failure and 143 showed failures. All 164 remain in the denominator.

| Condition | Public proposals | Full replay | Separate failure fixed | After extra audit |
|---|---:|---:|---:|---:|
| Scratch with within-task updates | 66 | 47 | 41 | 39 |
| Frozen after QuixBugs | 66 | 45 | 38 | 38 |
| General practice, reset per task | 71 | 49 | 42 | **42** |
| QuixBugs experience, reset per task | 66 | 43 | 36 | 36 |
| Persistent without combinations | 71 | 46 | 40 | 40 |
| Persistent with combinations | 73 | 48 | 42 | **41** |

[Primary scores](human/scores.json) require the original to fail a new input and the patch to pass both raw and instrumented checks. [Additional replay](human/audit.json) checked visible input overlap and Boolean equality. A [conservative contract check](human/contracts.json) also rejects a change away from Boolean literal returns in an originally Boolean-literal-only function. This last rule is post hoc and can reject a valid expression. One proposed repair returned integer 1 where the original used Boolean literals. A two-edit repair for monotonic reversed two complementary Boolean returns and survived. No general ability to invent multi-step algorithms follows from this example.

The persistent system won four tasks over scratch and lost two. The paired 95% bootstrap interval for the difference spans −1.83 to +4.27 percentage points. Against the general-only control it won four and lost five. The results are inconclusive. The systems were evaluated locally on public datasets. No external auditor or external model supplied solutions.

### Where coding failed

[Post-lock diagnostic](human/ceiling.json) examined the entire cached single-edit catalogue with private checks after all predictions were final. It has no path back to learning. In 83 programs at least one candidate passed visible examples. In 54 several passed. At least 59 had a candidate supported by the additional tests and stricter equality check. The persistent system missed 19 of those programs. At least 16 had both good and bad publicly passing options. Six executions in one program remained inconclusive after [individual replay](human/additional.json). This diagnostic does not apply the later Boolean-literal filter and cannot serve as a solver score.

## Retention and longer plans

[Replay on the same original 1,280 tasks](retention/scores.json) demonstrates interference. The guard used separate practice cases to choose the largest acceptable share of newly trained predictions. It chose zero at every coding checkpoint.

| Shared state | Raw correct | Guarded correct |
|---|---:|---:|
| Before coding | 1018 | 1018 |
| After QuixBugs | 1005 | 1018 |
| After 82 further programs | 998 | 1018 |
| After 164 further programs | 990 | 1018 |

[Verified planning replay](routes/scores.json) used the same 96 worlds, goals, 192-probe budget and midpoint changes from the previous study. Each world starts independently from its assigned checkpoint.

| Minimum path | Previous planner | Integrated before code | Frozen after code | Updating after code |
|---|---:|---:|---:|---:|
| All 960 | 710 | 704 | 702 | 698 |
| 64+ of 336 | 230 | 229 | 223 | 224 |
| 100+ of 192 | 92 | 92 | 91 | 91 |

The post-code frozen control keeps collecting verified world edges while freezing the shared statistical model. The replay verifies every step and rejects unreachable probes. Sharing more information did not improve long-horizon planning here.

## Reproduction and next gate

From Forma, with the local archives present, use the commands below. The private checks are local grading inputs. Do not use the post-lock diagnostic as training data.

~~~powershell
python -B -m unittest discovery.test_joint discovery.test_process discovery.test_inductive discovery.test_partial_order
python -B -m evaluation.joint_choices grade
python -B -m evaluation.joint_bugs grade
python -B -m evaluation.joint_human grade
python -B -m evaluation.joint_type_audit
python -B -m evaluation.joint_contract
python -B -m evaluation.joint_retention grade
python -B -m evaluation.joint_routes grade
python -B -m evaluation.joint_field_grade
python -B -m evaluation.joint_viewer
~~~

Eighteen tests passed, including a coding → restart → planning → restart → choice trace, stale transitions, incomplete verifier refusal and original regression tests. The journal assumes a single writer and a trusted local filesystem. Hashes detect inconsistent histories, not malicious replacement.

**Next decision** Test a shared prediction of observable changes with separate reward calibration for each environment. Have competing patches propose discriminating tests using evidence available to the project, including constraints that should stay unchanged. Require more independent project reproductions, a positive paired advantage over the best reset control on unseen code, and retention without disabling all updates. Keep the existing promotion gate closed until those conditions hold.
