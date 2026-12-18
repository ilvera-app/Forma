# What the second reader sees

13 December 2026 · Chapter 4 remains open.

[Expansion study](expansion/README.md) · [Compare equal review budgets](expansion/replay.html). The original first five remain the default. Historical co-edits are a candidate for a separate deeper investigation.

[Predeclared comparison](focus.md) · [Results](focus-results.json) · [All 800 requests](focus.html) · [Scoring implementation](focus_rank.py)

## Decision

**Keep the two-stage source reader as a proposal mechanism.** It passed the follow-up thresholds on all three groups. The [first study](README.md) remains a failed run. Recent history did not earn a default ranking role. No general intent or repair gate is closed.

| At least one relevant file in five | Python, 500 | First transfer, 202 | Fresh transfer, 98 |
|---|---:|---:|---:|
| Current source BM25 | 250 | 100 | 33 |
| First learned source reader | 310 | 112 | 35 |
| Same short list without local features | 398 | 153 | 55 |
| Local evidence | **413** | **154** | **60** |
| Local evidence plus recent history | 419 | 153 | 56 |
| Reachable in the short list | 444 | 193 | 79 |

With the issue and the actual source, 627/800 (78.4%) had a hit. On the untouched follow-up cohort this was 60/98 (61.2%) across 23 projects versus 35/98 previously. A paired project bootstrap put the improvement at +25.5 percentage points, with an approximate 95% interval of +14.7 to +35.3 points. The local feature bundle alone improved by five cases over the matched short-list model. Its interval included zero. Much of the gain comes from the changed ranking setup. The candidates, training negatives and estimator changed together.

Across all 53 projects the new reader improved the top-five count in 39, tied in 13 and regressed in one compared with the first learned source reader. The count pools differently sized studies and includes exposed development data. The fresh transfer group is the cleanest test of the change. These are localization results on [Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) and [Multilingual](https://huggingface.co/datasets/SWE-bench/SWE-bench_Multilingual), not official SWE-bench scores.

### Stress results

The [additional checks](stress.json) found a top-five match for 127 of 156 Python cases with no relevant file in eligible memory. Among 608 requests without an exact touched basename, 443 had a top-five hit. Among 182 multi-file changes, 146 had at least one match but only 34 had all changed paths in the five suggestions. The number of files per patch is unconstrained, so a five-file budget cannot cover every large patch. The next experiment should test expansion from a first location to related files on dependencies, with complete coverage and wasted reads measured at equal budgets.

The first study used 31 earlier first-parent changes. In the follow-up, including recent Git features raised Python top-five hits by six and lowered hits by one and four in the transfer cohorts. Keep history separate as contextual evidence. Do not equate recent edits with relevance.

## How it works

The same issue and exact checkout are available to both readers. The first ranks every regular tracked file. The second proposes a short list by combining the highest positive source BM25, rarity, declaration, path and filename scores. If the short list is too small, it fills up to ten available entries using source scores. It never inserts missing correct files. The [extractor](focus.py) examines case-sensitive identifiers, identifier pairs, possible declarations and overlapping windows of 80 identifiers with stride 40. It measures whether words from the issue title, backticks and apparent calls occur together. File type and other metadata also enter the model. The combined comparison cannot isolate an effect of windows alone.

For each candidate, a learned tree ensemble ranks the evidence. A matched control uses the same candidates and estimator with only the first reader's source features. Another variant also includes prior Git signals. The original source comparator uses gradient boosting. The second uses randomized trees. The first and second differ in features, training sets, estimator and candidate set. Only the matched control isolates the incremental feature bundle.

The Python results use a separate fit for each held-out repository. For transfer, the model trained on Python is applied to every multilingual request. Results for the earlier 702 examples were visible during design. The other 98 cases from 23 smaller repositories were reserved for this follow-up. No multilingual records trained the models. Each target is scored against the paths in the published patch, including any affected test or documentation path. No assumption is made that the suggestions are sufficient to solve the issue.

## Local use

The [query helper](locate.py) takes an arbitrary question and an indexed project and revision. It uses no question-specific answers, rebuilds that tree's features in a temporary directory, fits the relevant training folds and returns two unverified lists. It is an offline research tool. It does not change repository files or save a model decision. An illustrative [Flask query](example.txt) put src/flask/sessions.py first under both methods. This was a spot check outside the scored questions.

```powershell
python -B locate.py pallets/flask 7ee9ceb71e868944a46e1ff00b506772a53a4f1d "When should the session refresh its cookie on a response?"
```

To rebuild after the first study, run extra.py to fetch and index the other 98. Run focus.py and build_extra.py, then focus_rank.py, focus_audit.py, stress.py, publish.py and node check_focus.cjs. Use Python with -B and assertions enabled. The preflight caught an unnecessary import from a same-named parent module. It was removed before any follow-up scoring. [Preflight hashes](preflight.sha256) and [active hashes](focus.sha256) are retained. The [new memory copy](focus.sqlite) records proposals separately from the grading event. No action was authorized.
