# What evidence is missing?

13 December 2026 · [Contract](../contract.md) · [Measured results](../conditional/README.md)

No reviewers were contacted. The forms contain no judgments. The native adapter and private scoring pipeline have been tested locally. A digest detects a change relative to a trusted copy. It cannot prove who wrote a request or a vote.

## Independent interpretations

- Two people independently read the original [sheet A](../check/reader-A.csv) and [sheet B](../check/reader-B.csv). Keep their answers separate. Preserve disagreements, later changes of mind and the requester's original and later answers. A reviewer interpretation and the author's intent can differ.
- For fresh requests use [the collection plan](protocol.md) and a private copy of [the empty form](requests.csv). Trac tickets here are a different native interface from the earlier Trac wiki. This is a new issue project in a previously seen software family. The task is to find the issue about a spinner in the renderer's empty view. Its original reporter is nora. Four columns record whether a matching issue, an issue with another time, another reporter or both changes would count. A refusal to decide is allowed. No question templates or preferred wording are supplied.
- A custodian records the author code and verbatim text, with four answers in the original order. Use yes, no or open. Preserve the full recruitment and exclusion log outside this repository. The four-class prototype cannot express arbitrary conditions. It rejects unsupported patterns rather than labelling them. Separately log unprompted new conditions and corrections.
- Preserve the original log and both printed hashes. Run prediction on only the shuffled file and first digest. The reader does not need the answer key. Place its predictions beside the private key for grading. Never select trials on model results.

~~~powershell
python -B intake.py freeze private/requests.csv private/trial
python -B intake.py predict private/trial/requests.json TRIAL_DIGEST
python -B intake.py grade private/trial TRIAL_DIGEST PREDICTION_DIGEST
~~~

The numerical report is one input to review. Verify provenance and split integrity separately. The independent [native reader](tickets.py) obtains the same eight records by SQL and by the Trac API. It recovers field bindings from controlled writes. The tests cover missing and ambiguous columns, no answer key during inference, stale decisions, altered digests, overlap rejection and a reader that abstains on everything. Nothing here qualifies the language reader.

## Blind choices

Follow [the original protocol](../closure/taste-review.md). Independent people need to assess at least 60 decisive choices across at least six unseen projects involving code, visual outcomes and strong work in unfamiliar styles. Recruit beyond the minimum to allow real ties. Keep authors, directions, provenance, style rationale, training histories and answers in the private study record. Freeze the model and both comparators on those tasks first. Reviewers make separate choices for craft, fit to brief and personal preference.

[The packet tool](packet.py) wraps the unchanged grader. Provide sanitized code snippets directly in the cohort and neutral filenames for visual alternatives in a flat local directory. Review the outcomes for legibility and identifying marks. The wrapper checks duplicate files by content and pins the exact artifact bytes and blinded order. It accepts no blank ballot as a real result. Existing third-party studies and the current unqualified predictors cannot populate this study on their own.

~~~powershell
python -B packet.py freeze private/cohort.json private/outcomes private/ballot
python -B packet.py score private/cohort.json private/ballot private/votes.json BALLOT_DIGEST
~~~

Only the public subfolder is for a reviewer. Keep completed votes outside that directory. The old scorer tests its numerical threshold on liking. Check craft and fit separately, including skips. The script has no authority to release the chapter.

Run the local tests with Python 3.12 from this directory. They use temporary fixtures without generating human judgments.

~~~powershell
python -B tickets.py
python -B test_intake.py
python -B test_packet.py
~~~
