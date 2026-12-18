# What experience changes

15 December 2026 · [Explore every comparison](inspect.html) · [Architecture decision](../../PLAN.md)

**Decision.** Keep the compact transition memory and the procedure compiler as experiments. On these short histories keeping all generalized procedures usually beats a three-slot policy. Use that control until there is evidence that eviction pays for itself at actual memory pressure. Neither learner has been promoted into the coding engine.

## Mechanism

[Structural retention](../../forma/retention.py) minimizes a discovered finite machine by merging states with identical futures. It stores transitions. Each task must supply fresh evidence for the output attached to every state. A discounted regression predicts the next useful structure from prior uses, recency and gaps. Its value combines that prediction with an estimate of the work avoided. We assigned an explicit 4 to 1 cost ratio to the more expensive repair path. The current task cannot change memory until after prediction.

[Ordered memory](../../forma/ordered_retention.py) looks for an action whose repetitions visit all states. This gives it a coordinate system. It records changes between neighboring destinations, aligns runs across different sizes and fits integer rules for how those runs grow. [The compiler](../../forma/trajectory_compiler.py) tests a previously learned procedure first. When a role changes, it can compose previously observed actions or query ambiguous destinations and subdivide intervals. These methods assume considerable regularity. Neither the action labels nor the correct transition maps are inputs.

[Procedure retention](../../forma/procedure_portfolio.py) tests whether the same composition works at two sizes and retains an executable template. A mixture of six predictors learns how quickly usefulness decays from prior activations. It updates weights from prediction loss. The bounded variant keeps three programs alongside six transition tables. The unlimited control keeps all programs, with the same six table slots. Hash histories hold metadata for up to 64 structures per predictor. Generated tables and compiled derivatives use additional working memory. The caps count executable items, not bytes.

## Results

Numbers below compare the bounded learner with frozen memory. Time sums per-task wall times in seconds, including communication, probes and online updates. Trials ran in parallel. Process startup, generating the hidden tasks and grading are excluded. Differences of a few percent can be noise.

| Fresh cohort | Exact frozen → learning | Wrong frozen → learning | Seconds frozen → learning |
|---|---:|---:|---:|
| [Mathematical rules](summary.json), 960 | 890 → 904 | 42 → 30 | 196.10 → 170.16 |
| [First ordered test](ordered/summary.json), 480 | 238 → 279 | 5 → 7 | 12.23 → 12.31 |
| [Recombined actions](confirmation/summary.json), 720 | 667 → 697 | 1 → 0 | 10.75 → 9.24 |
| [Three program slots](portfolio/summary.json), 1,440 | 1,440 → 1,439 | 0 → 0 | 29.70 → 25.83 |
| [Varying budgets](limits/summary.json), 960 | 736 → 773 | 0 → 1 | 22.65 → 20.69 |
| [Contrasting alternatives](contrast/summary.json), 360 | 275 → 276 | 0 → 0 | 7.62 → 7.76 |

The remaining cases are abstentions. Rows are successive research experiments with different solvers and conditions. Compare methods within each row. The viewer can include the first six examples per ordered history. In the 720-case comparison, adding those 144 warm-up tasks gives 814 exact, 18 wrong and 32 abstentions for the learner versus 784 exact, 19 wrong and 61 abstentions frozen. All 18 learner errors occurred during warm-up.

### What the controls changed

- **Mathematical rules.** Six learned slots gained 15 exact cases and lost one versus frozen. The learner ran faster in 17 of 20 histories. Keeping every structure reached 907 exact with 28 errors in 154.76 seconds. Least-recently-used eviction reached 903 in 171.61 seconds. In the cold condition both frozen and learning solved 177 of 192 at almost identical cost. No general acceleration on unrelated tasks.
- **Program discovery.** In the first ordered experiment storing just tables reached 86 of 480. Generalizing across sizes reached 279. In the next experiment the earlier procedure reached 457 of 720. The new compiler reached 667 even when frozen after warm-up. Further learning raised it to 697. Most of the gain comes from the supplied compiler. On previously unseen lengths, continued learning solved 362 of 377 versus 346 frozen. With the new compiler, simple chronological eviction reached 698 of 720.
- **Continuous reuse.** In the three-slot study, direct specialization rose from 89 of 240 cases in the first ten scored trials of each history to 154 of 240 in the final ten. Average learner time fell from 19.73 ms to 15.91 ms while frozen went from 21.26 ms to 20.69 ms. The middle blocks fluctuated. Keeping all programs solved 1,440 in 20.99 seconds, with at most 15 programs at the final snapshots. It is the strongest practical control here.
- **Scarce evidence.** With 1,200 actions per task, bounded learning solved 180 of 320 versus 158 frozen. With 2,000, it solved 316 versus 317. Combining all three budgets, the learner gained 54 answers but lost 17 others. Keeping all programs solved 811 of 960 in 18.57 seconds with one error. It improved total completion while still making one newly wrong decision.
- **Challenge the shortcut.** The error appeared in history 10, trial 25 (zero based). Four letters shared the same observed class. A backward jump of four positions looked like a jump of one. [A new check](../../forma/contrast_retention.py) compares a predicted action with its own repeated applications and probes a future where the outcomes differ. Replay repaired the known error. On 360 fresh cases the check matched the unguarded learner at 276 exact, with no errors and 84 abstentions. It added time. This does not establish a general reliability gain.

### Benchmark integrity

The benchmark owner and learner run in separate processes. The owner locks the task sequence, build hashes and conditions before inference, randomizes policy order, records interventions, and locks all predictions before computing scores. The learner never receives test scores, hidden outputs, task families, source excerpts, cursor positions, action meanings or upcoming tasks. It can ask for observations. Each arm has its own budget. These locally authored tests are independent holdouts, not external benchmarks. The workers share the host filesystem. Each later study was informed by earlier results.

1. For arithmetic, all arms begin with the same prior language and 160 measured histograms per task, plus up to 12 requests. Frozen does not write. The owner excludes earlier measured rule fingerprints and does not repeat a fingerprint. Transitions can recur under new readouts.
2. For ordered tests, histories reset independently. Each begins with six examples before freezing the comparator. All subsequent cases count, including abstentions. Four anonymous actions operate on a Python StringIO or BytesIO cursor. The learner sees the class of the next character or byte, including end of input. The first three ordered studies use Python source windows. The final budget studies use Markdown bytes. Excerpts may overlap, but identical full machine tables are excluded. The oracle replays each measured path directly. The per-task limit is 384 probes and 2,000 primitive actions unless a lower limit is specified. The last two studies use different histories for different budgets, so compare policies within a budget.
3. Two checks verify exact equivalence over all finite paths using reachable state pairs and partition refinement. This certifies the submitted finite machine only against its reference. It is not a proof of general coding ability or of reliable detection by the learner itself. A wrong answer can still fit every measurement.
4. The paired files resample complete histories 10,000 times. For [mathematical rules](paired.json), the 95% bootstrap interval for improvement was 0.42 to 2.60 percentage points. For [varying budgets](limits/paired.json), it was 1.56 to 6.36 points. For the [final challenge](contrast/paired.json), it spanned −5.28 to +5.28 points. Timing includes local IPC and machine load. The [720-task speed interval](confirmation/paired.json) includes a tie. Stronger claims need independent replications.

## Persistence and reproduction

[PersistentLearner](../../forma/persistent_learner.py) exposes answer(observe, seed), save(path) and load(path). The observation callback accepts a tuple of action IDs and returns a deterministic nonnegative integer. Use one learner per continuous history. A checkpoint stores transition tables, compact programs, predictor weights and history statistics. It omits past observations and output labels. This API wraps the bounded portfolio tested before the final contrast check.

A [development checkpoint](development.json) contains six transition tables and two generalized procedures learned on 17 synthetic development tasks. It was created after grading, excluded from every benchmark and kept separate from the editing engine. Reproduce it with python -B -m studies.retention_demo. From the Forma directory, load it in Python with the following code.

    from forma.persistent_learner import PersistentLearner
    agent = PersistentLearner.load("results/retention/development.json")

The [restart test](portfolio/continuity.json) discarded and restored the learner every six tasks. Across 240 reloads it reproduced all 151,878 queries and predictions on 1,584 cases. The largest saved checkpoint occupied 13,152 bytes. A damaged snapshot was rejected. This is a replay check, separate from the independent accuracy scores.

From the Forma directory, run the following to verify saved results and regenerate the viewer.

    python -B -m studies.retention_audit
    python -B -c "from studies import limits_owner, contrast_owner, retention_audit as a; a.audit(limits_owner); a.audit(contrast_owner)"
    python -B -m studies.retention_restart
    python -B -m studies.retention_view

The protocols are in studies/retention_owner.py, trace_owner.py, compile_owner.py, portfolio_owner.py, limits_owner.py and contrast_owner.py. The frozen manifests and trajectories are under this directory. Use a new output directory for new timings.

**Next gate.** Test the cost of retaining all compact procedures as the working set grows into the hundreds and thousands. Compare a searchable archive plus a small active set against keeping everything and against frozen memory. Require gains on new project histories with no additional wrong actions. The tests here model stateful behavior. They do not measure writing patches, recognizing user intent or judging design.
