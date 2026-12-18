# Chapter 4 · Do recorded consequences help identify a relevant change?

13 December 2026 · [Interactive comparison](replay.html) · [Frozen decision](plan.md) · [Summary](summary.json) · [Per-project results](projects.json) · [Input inventory](inventory.json)

**The retrieval gate passed. The automatic acceptance gate failed.** Keep linked experiences as suggestions for the next investigation. No retrieved record authorizes an edit or confirms an intention.

## What the experiment means

Given an issue and a bank of real patches from the same project, find the historically linked patch. The reader can inspect the candidate changes and, in some comparisons, their recorded tests. It never receives a candidate's issue description. This is retrospective retrieval. It does not show that Forma can generate an unseen patch, infer all goals in a conversation or predict the outcome of an unimplemented change.

The candidate pool contains 499 records across 11 projects in [SWE-bench Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified). Flask had only one eligible record and could not support a ranking test. The [benchmark documentation](https://www.swebench.com/SWE-bench/guides/datasets/) defines FAIL_TO_PASS and PASS_TO_PASS. We used the **names** of the tests in each category as evidence. We did not run upstream patches or tests. This is a new task using these records, not an official SWE-bench score. The archive may contain later changes than the request. Ranking a recorded fix is different from selecting an applicable precedent at the time of a new request.

## Main finding

| Candidate evidence | First match / 499 | Top three / 499 |
|---|---:|---:|
| Code only, matched training | 356 (71.3%) | 428 |
| Fail-to-pass names alone | 309 (61.9%) | 393 |
| Code plus wrong change's outcomes | 339 (67.9%) | 396 |
| Code plus passing tests that stayed passing | 353 (70.7%) | 430 |
| Code plus correctly linked fail-to-pass names | **390 (78.2%)** | **453 (90.8%)** |
| Above plus test diffs | 417 (83.6%) | 470 (94.2%) |

Grounding improved first choice in eight repositories and tied in three. The matched gain was 6.81 percentage points. The paired resampled-project 95% interval was +4.48 to +9.15 points. This descriptive interval uses 11 repository clusters and does not cover uncertainty from all possible projects or training splits. Rotated evidence cost 10.22 points relative to correct links. The unchanged-test control had equal counts on 485/499 records. Some records had fewer unchanged tests.

Django contributed 231 requests. Outside Django the change was 189/268 to 206/268. With at least ten candidates the result was 348/489 to 382/489. The per-project average was 74.3% to 80.5%. There were 45 corrections and 11 regressions. Use the replay to inspect both.

- On [Astropy 14539](https://github.com/astropy/astropy/pull/14539), an issue about comparing identical FITS data, code alone put the right change fifth. Test names involving identical tables brought it first.
- On [Django 13590](https://github.com/django/django/pull/13590), code alone was correct. Grounding favored a related tuple conversion change. The true patch dropped to second. Including test diffs recovered it.

**The evidence deserves more credit than model complexity.** A supplemental [equal-information comparison](controls.json) found simple character similarity on code plus outcome names reached 374/499. Combining text ranks on code, outcomes and test diffs reached 411/499, only six behind the learned ranker with the same evidence. The extra test diff may share literal wording and identifiers with the request. The study does not demonstrate causal reasoning.

## Multiple requests and missing evidence

First title lines alone identified 362/499 changes. On artificial pairs of title lines the top two retrieved both records in 189/499 cases. Choosing a first candidate and discounting the words already explained by it raised that to 237/499. Given exact boundaries, two independent lookups recovered both in 263/499. Forty of the 48 additional successes on the residual method came from Django, and several projects regressed. The constructed pairs share issues. Do not treat them as independent user conversations.

The [separate refusal challenge](missing.md) trained with three additional repositories reserved for calibration. The raw top choice was right 386/499 times. A strict cutoff retained just 25 correct suggestions and no wrong ones with the right record available. With the true candidate removed, it still suggested three wrong records among 499 queries. These involved Django 16612, 16493 and 11141. The fixed index retained original vocabulary and term frequencies, while relative scores were recomputed after removal. [Every prediction and cutoff](missing.json) is saved. The cutoff is unsuitable as an authorization rule.

## How it works

The learner is a small gradient-boosted tree ranker over text similarity, identifier overlap, rarity and coverage features. Inputs are issue text, source diff, paths, changed lines and the declared condition's extra evidence. See [features](compare.py) and [training](run.py). IDF is computed per candidate bank. Each positive training pair is contrasted with all other changes in its sampled project. The training code uses balanced weights. Evaluation grades against the known historical association after ranking. Correlated language, paste overlap and alternate valid changes are limitations.

The [official training data](https://huggingface.co/datasets/princeton-nlp/SWE-bench) lacks recorded outcomes. Its 2,750 sampled examples from 35 separate repositories trained a code-only comparator that scored 357/499. Randomizing training links gave 36/499. For outcome experiments we explicitly repurposed 972 other full benchmark records as a development pool. Verified IDs and exact statement or patch duplicates were removed. Each fitted model excluded its complete evaluation repository. All choices use deterministic ID hashing. Test outcomes were never generated locally. No GPU or hosted inference was used.

Before scoring, a 101-million-character training patch pushed a first run above 10 GB of memory. We stopped it, recorded a [resource amendment](plan.md) and capped each training text field at 32,768 characters. It affected 100 code diffs and five requests in the official sample, and seven diffs, three test diffs and four requests in the historical pool. No Verified records were truncated. The rerun took about 190 seconds including comparisons. The first refusal run wrote scores but hit a missing Python import when saving the history. The corrected run produced byte-identical [predictions](before-save.json), reopened the [Chapter 3 memory copy](grounding.sqlite) and verified separation of proposals and grades.

## Replay

From this directory use Python with NumPy, SciPy, scikit-learn and threadpoolctl. A local DuckDB 1.4.3 wheel is installed under .deps. If needed, use `python -m pip install --only-binary=:all: --target .deps duckdb==1.4.3`. Pinned public parquet files are verified by digest and downloaded when absent. No upstream code is imported or executed.

Run run.py, audit.py, controls.py, missing.py and replay.py in sequence with `python -B`. They replace local results. For an offline [interactive query](lookup.py) provide a project and a description. Fitting is performed once per command. The reader returns up to three unverified history references.

```powershell
python -B lookup.py astropy/astropy "Why does FITSDiff say that two identical tables in a FITS file differ?"
```

[Example output](example.txt). This example was selected after evaluation.

## Hiding the future patch

The [next experiment](forward.md) asked what to inspect on all 500 requests, including Flask. It used only earlier archived changes from the same project, with a 90-day gap by recorded creation date. Current patches and test names were hidden during ranking. The first grade was read only after saving predictions. These records had been used for the previous retrieval study, so this is a follow-up on exposed data. Dates are a proxy. We have no guarantee about exact merge times, branch ancestry or files still existing in the target checkout.

The [history-only reader](forward.py) found earlier records for 488 requests. A correct file was available for only 344. All 156 remaining cases count as misses. A hit means that at least one path among the suggestions was touched by the later patch. This is a measure of attention and says nothing about whether a particular change would be correct.

| Information used | First path / 500 | First five / 500 |
|---|---:|---:|
| Historical frequency | 25 | 91 |
| Earlier issue descriptions | 65 | 146 |
| Descriptions and prior changes | 76 | 169 |
| Plus misaligned test histories | 76 | 164 |
| Plus correctly linked outcomes | 89 | 187 |
| Direct match to path names | 120 | 212 |

Outcome evidence corrected 26 top-five misses and introduced eight new misses relative to issue and code similarity. Direct path matching was stronger. See [measurements](forward.json) and the [supplemental comparison](fusion.md).

The [combined reader](fusion.py) trained on earlier archive retrieval tasks from other repositories. It ranked paths using a shared model over similarity and frequency measures. The [supplemental gate failed](fusion.json).

| Learned file ranking | First path / 500 | First five / 500 |
|---|---:|---:|
| Path and frequency | 122 | 198 |
| Also use prior requests and code | 124 | 233 |
| Also use linked outcomes | 135 | 231 |

The outcome model gained 11 first choices but lost two top-five hits against the no-outcome variant. All 19 net top-five hits over direct path matching came from Django. Across the other 269 requests, both methods hit 112. The same concentration holds for the no-outcome variant, with a gain of 21 in Django and zero net elsewhere. Candidate availability and project concentration are real limitations.

Run forward.py, fusion.py and check_forward.py before replay.py to include both file-search comparisons. The independent [inventory check](check_forward.py) rebuilt all 500 eligible path sets for each reader from earlier archive diffs and verified every suggestion. Neither file-search method has authority to act.

## Architecture decision

Keep outcome-linked memory as an advisory retrieval channel. A separate path must inspect the actual current checkout even with no historical match. Compare that current-source baseline against adding only pre-existing experiences, on new repositories and new requests. Preserve explicit abstention when a precedent is absent. Gate B stays open. No result here demonstrates general intent understanding, autonomy or performance against coding agents.
