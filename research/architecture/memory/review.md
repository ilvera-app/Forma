# Chapter 3 quality review · 13 December 2026

Historical review. The [final review](finish-results.md) records the repair and rerun. The original failure output remains below.

**Open. Hold the Chapter 4 handoff.** The current store can attach a valid receipt to the wrong person's claim. The earlier single-request tests still describe their fixtures accurately. They did not cover two claims sharing the same condition names.

[Contract](contract.md) · [Review script](review.py) · [Recorded result](review.txt) · [Ten chapters](../chapters.md)

## What actually connects

The first route imports the Chapter 2 request, checks the Chapter 1 event history and saves observations. The compressed checkpoint store preserves the same event identities. The page tracker extends that history and retains every original final reference. The cross-language experiment uses the same base storage code in a separate database. It has no demonstrated path from an active Flaskr decision to a recalled episode and back. A shared file format alone cannot answer that question.

The review reopened temporary copies of all four saved databases, checked each reachable event against full replay, resolved the values in each map and verified every stored blob digest. Counts include shared history and must not be added together.

| Saved database | Events | Blobs |
|---|---:|---:|
| Initial project | 38 | 137 |
| Migrated project | 38 | 137 |
| Project plus page tracking | 63 | 363 |
| Independent recall exercise | 2 | 14 |

These are integrity checks on existing data. The review did not rerun timed benchmarks or establish the truth of each recorded observation.

## New blocking failure

From audit event 10, copy a supported save claim and its five evidence records into an isolated store. Confirm eligibility. Add a second claim with a different requester and no new receipt. Close and reopen. The original should remain supported. The second should lack requester evidence.

Both storage implementations returned eligible for both claims. Neither issued permission or performed an edit. [Memory.inspect](store.py) reads evidence by condition name alone. It never binds those entries to the identity of the claim being inspected. [The original adapter](first.py) checks the identity at ingestion for a single request. A later claim can bypass that association by sharing the same role names. This is a failure of the memory contract even with accurate source data.

Run `python -B review.py` here. Exit 1 records the failed check. The original databases are opened read-only for backup. Keep this regression when changing the representation.

## Contract assessment

| Requirement | Evidence and verdict |
|---|---|
| Exact recovery | **Passed for the declared sample.** [Original route](first-results.md) recovered 22 original and 22 candidate files and withheld on damaged support. The review checked all stored versions. The upstream viewer also uses an external archive. |
| Persistent obligations | **Failed across requests.** The original 11 judgments matched. The new two-request test accepted unrelated support. Rename and schema migration of active obligations still require explicit evidence. |
| Consequence tracking | **Passed for managed previews.** [24 edits](consequences/README.md) matched 120 fresh page results and 72 supplied group results. Twelve rechecks left the page unchanged. Unobserved resources and arbitrary decisions remain outside coverage. |
| Coherent parallel reads | **Open.** [Stress checks](consequences/stress.txt) rejected stale work and blocked conflicting publication. The imaginary branch stayed isolated. Retaining both competing proposals for review and resuming them from a common snapshot remain unverified. |
| Useful recall | **Passed the bounded demonstration.** [Behavioral search](recall/README.md) recovered 42 of 48 known cases, withheld six ambiguous mappings and accepted none of 36 absent or incomplete cases. Inputs and possible alignments were designed. Project-to-lifelong retrieval in one running route remains open. |
| Cost at scale | **Open for the combined workflow.** [Storage comparison](scale/README.md) covered 100 real revisions and generated histories up to 5,000 paths. Single-key access improved. Historical whole maps on Flask slowed. Selective previews saved 47% locally and cost 58% more for widespread changes. The resident index grows with history. No combined measurement accounts for all reads, recovery and update costs at equal correctness. |
| Overview and zoom | **Open.** [Walkthrough](explore.html) shows an archive and overlays. A consumer still needs one revision-specific view linking current commitments, uncertain coverage and exact evidence. |
| Preferences and disagreements | **Storage demonstrated.** The launch override, brand default, recommendation, supplied craft judgment and unknown outcome survived separately. The test did not establish learned taste or the quality of a recommendation. |
| Interrupted questions | **Open.** A supplied question and next check survived restart. A scripted change retired it. No demonstrated resume decision checks the current goal, authority and budget together. |

## Finite route to closure

1. **Repair evidence ownership first.** Bind support to the exact claim version, subject and observation scope. Keep competing evidence independently inspectable. Unresolved scope or conflicting support must withhold eligibility. Reuse an artifact only with explicit justification for each claim. Retain the old history. Test both stores with simultaneous requests, reversed order, missing links, replacement evidence, branch changes, rename, schema change and restart. Require zero false links and keep valid positive controls.
2. **Demonstrate one connected memory read.** On the same pinned revision, show overview, exact evidence, separate competing proposals, a retrieved prior episode and a pending question. Reopen after interruption and a changed brief. Preserve both proposals, withhold unverified analogy and block resumption without current scope, permission and budget. Keep the Chapter 2 missing-requester regression.
3. **Repeat the contract review on that route.** Freeze cases and cost limits before testing. Compare with full reconstruction at equal correctness, including cold and warm reads, update, repair, total bytes read, memory and worst cases. Publish any remaining failed gate. Avoid additional unrelated retrieval benchmarks.

Proposed Chapter 4 input is a pinned project and branch revision, versioned goal, scoped human direction and recommendation, required conditions with supporting and conflicting evidence, unknowns, measured outcomes, linked episodes and suspended questions. Include references to exact source records and a separate indication of current authority. No remembered decision grants permission. This interface is still a proposal.

Learning preferences and intent belongs to Chapter 4. General reasoning, attention scheduling, verification and self-knowledge, continuing learning, integrated comparison and prolonged training occupy Chapters 5 through 10. Those capabilities are outside this review.
