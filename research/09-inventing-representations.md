# Can Forma invent a more useful way to think?

12 December 2026 · Research proposal and exploratory experiment · [Plan written before scoring](discovery-plan.md) · [Code](discovery.py) · [Results](discovery-results.txt) · [Diagnostic code](discovery-audit.py) · [Diagnostic results](discovery-audit-results.txt)

**Finding.** A small model learned additional dimensions that improved its predictions on unfamiliar packages. A simpler method found a better eight-dimensional representation. We have evidence that the learning signal matters. We do not have evidence that this growth mechanism is the best one, or that Forma can invent its own mathematics.

**Most useful design lesson.** A repeated mistake can mean the model needs a new way to combine what it knows. It can also mean the model was never allowed to see the difference that matters. Forma needs to learn how to tell those situations apart.

## What might count as invention?

| Change | Evidence required |
|---|---|
| New coordinates | Show whether the same decisions survive a change of basis. A rotation alone adds no information. |
| New useful feature | Freeze the feature and show that a simple reader makes better decisions on unfamiliar cases at equal cost. |
| New abstraction | Show that several different readers or projects reuse the same distinction and that it survives changes in irrelevant details. |
| New way of computing | Show that the system discovered a reusable operation or organisation that improves the cost or reliability of a previously difficult task. Count every human-provided operation. |

The last two are the interesting long-term goals. A feature can be useful without a human name. A collection of features can carry a concept jointly. There is no reason to require one neuron per concept.

## How a new dimension can emerge

Suppose Forma already has a summary z of an experience. It tries to answer many questions about what will happen next. Collect its prediction errors across many projects. Look for an additional number that could have anticipated a recurring pattern in those errors using evidence available before the answer.

In this trial, x is the observable evidence, z the existing coordinates and R the training errors. Each candidate computes a scalar h from x and z. The learner chooses its weights and offset.

    h = tanh(w · [x, z] + b)
    candidate score = sum over questions of (centred h · residual for that question)²
                      / (sum of squared centred h + 1)

The score rewards a direction that lines up with unexplained errors across multiple questions. Freeze the winning feature, append it to z, refit the reader and repeat. Earlier coordinates stay readable. Later coordinates can combine them. The score is a training proxy. An improvement on new packages is the actual test.

This is inspired by [Cascade-Correlation](https://proceedings.neurips.cc/paper_files/paper/1989/file/69adc1e107f7f7d035d7baf04342e1ca-Paper.pdf). We chose the search space, error signal and budget. The model chose numerical features within that space. It cannot change the kind of operation it is allowed to perform.

## What earlier research suggests

- [SciNet](https://arxiv.org/abs/1807.10300) explores how a compact internal state can support answering questions about physical systems. The questions shape what gets retained. For Forma, ask about consequences in several contexts.
- [Locatello and colleagues](https://proceedings.mlr.press/v97/locatello19a) show a limit on identifying disentangled factors without assumptions. We must disclose the assumptions built into the data, objective and architecture. Removing human labels does not remove all human influence.
- [VICReg](https://arxiv.org/abs/2105.04906) encourages different views to agree while maintaining variance and limiting redundancy. Before demanding agreement, check which distinctions a proposed view erases.
- [DreamCoder](https://arxiv.org/abs/2006.08381) learns reusable symbolic abstractions from solved programs. [Cranmer and colleagues](https://arxiv.org/abs/2006.11287) use structured neural models to help discover symbolic relationships. Both suggest testing whether a recurring learned computation deserves to become a reusable operation. Their results depend on the starting mechanisms and domains.
- [Invariant causal prediction for block MDPs](https://proceedings.mlr.press/v119/zhang20t/zhang20t.pdf) studies generalisation under specified changes of environment. For Forma, change circumstances deliberately to reveal which regularities hold. Our archived test is observational and cannot establish causes.

## Experiment on recorded JavaScript behaviour

The archive has 5,407 functions from 312 packages. A package hash split gave 3,442 training and 885 validation functions. We excluded 43 test rows matching an entire 480-output history in either other split. That left 1,037 functions from 64 test packages. The archive has been used before. Other code similarities may remain.

We exposed 32 recorded outputs per function through 496 yes/no comparisons, one for each pair. The model could see whether two answers matched. It could not see their values, types, inputs, names or source code. We asked it to predict whether outputs would match on 128 other pairs of inputs. Those input positions were shared across functions and disjoint from the initial observations. This tests generalisation to new functions on a fixed menu of future questions.

Each comparison method uses a linear reader with the same regularisation and clipping. For transfer we froze each representation and fit a different reader to predict whether later answers would be strings. That question never trained the growing features. Encoded equality can include identical error markers and truncated outputs. The experiment measures predictions about stored codes.

### Results

Mean squared probability error, averaged equally by test package. Lower is better. A value of 0.04 is a score, not a 4% failure rate. The varied subset contains 478 functions across 53 packages where the answers were not all the same.

| Representation | Main question | Varied subset | String transfer |
|---|---:|---:|---:|
| Training averages alone | 0.20551 | 0.27456 | 0.24801 |
| Eight random projections | 0.04403 | 0.09810 | 0.21600 |
| Eight learned with shuffled targets, reader retrained correctly | 0.04626 | 0.10458 | 0.21491 |
| Eight trained together | 0.04711 | 0.10539 | 0.21615 |
| Eight grown one at a time | 0.04251 | 0.09307 | 0.21489 |
| Eight principal components (PCA) | 0.03888 | 0.08528 | 0.21367 |
| All 496 comparisons | **0.03323** | **0.07292** | **0.20922** |

The growth method improved from 0.05250 to 0.04953 to 0.04488 to 0.04251 at 1, 2, 4 and 8 dimensions. PCA was better at every measured size, including one. Growth beat joint training in 46 of 64 packages, and beat PCA in only 22. Its advantage over the random projection was inconclusive.

Over 10,000 paired package resamples the 95% interval for error saved by growth was [+0.00269, +0.00653] against joint training, [−0.00518, −0.00227] against PCA, and [−0.00041, +0.00345] against random projection. These intervals describe variation across these packages, conditional on this split and training runs. They exclude uncertainty from selecting the tasks, probe sample and data source.

Growth and joint figures average three seeds. Shuffled and random controls used one each. The growing network trained six candidates per step for 60 optimisation steps, eight times. The joint network used 480 steps. Both use a final ridge reader. Growth can use earlier coordinates, so topology and compute differ. Local growth runs took 7.3–17.8 seconds and joint runs 5.4–6.9 seconds including evaluation. All initial baselines together took about a second after data preparation. No speed advantage was shown. Neither the decision to add another dimension nor the objective was learned.

## A more important failure · The missing observation

I chose to hide actual values and supply only equality. Imagine a function that always returns a string and one that always returns a number. Both yield 496 yes answers. No rearrangement of that shared input can tell the functions apart.

A follow-up diagnostic found **158 distinct visible patterns among 1,037 test functions**. For 871 functions another function shared the same visible pattern but differed on at least one string question. These collisions can be caused by the small sample, the restricted evidence or both.

We computed the lowest possible test error for any fixed reader of those 496 bits alone by giving each identical pattern its best package-weighted average of the test answers. This uses test labels and is a mathematical lower bound on this sample, never a deployable method. It was 0.17736 for string prediction and 0.01655 for the main task.

As a diagnostic after seeing the results, I explicitly supplied the fraction of string outputs among the same 32 observations. That single number reached 0.00657 error on the string task and 0.18474 on the main task. I supplied exactly the clue the second question wanted. **This earns no credit for discovery.** It illustrates why more dimensions cannot repair every loss. It also shows how a useful view for one region can be poor for another.

## Proposed next mechanism · Let explanations compete

When errors persist, give the learner a limited budget to try three different responses.

1. **Reorganise existing evidence.** Try a new feature, a different grouping or a cheaper operation. Compare to PCA, an unchanged model with equal practice and the full evidence.
2. **Recover discarded detail.** Revisit the original record through a general interface. Let the learner choose what to inspect. Charge the retrieval cost. Keep evidence origin and exact versions.
3. **Seek a new experience.** Choose an intervention that might reveal a difference the current history cannot settle. Include the option to say the evidence is insufficient.

The judge should measure the improvement in downstream decisions on fresh projects, the cost of obtaining it and damage to previously supported decisions. Keep exact obligations separate from preferences. A learned view that helps a second reader is evidence for reuse. A view with one specialised use can remain local. If repeated experience reveals a cheaper way to compute a relationship, propose it as a new operation and test it independently.

**First next test.** Let the learner inspect raw observations through the same general interface for multiple questions. Remove the human-provided string fraction. Avoid target leakage from the archive's explicit type prefixes by reporting a control with the metadata stripped or recoded. Hold out entire package families and at least one downstream task. Include a simple fixed policy that reads everything and another that always compresses. Ask whether Forma can discover when to zoom in, what to retain and when to leave a question unresolved. Only then consider giving it a larger budget for inventing operations.

Run `python Forma-research/discovery.py` and `python Forma-research/discovery-audit.py` from the workspace with NumPy and CPU PyTorch. The diagnostic reuses the data-loading and scoring portion of the first script. No package code is executed.
