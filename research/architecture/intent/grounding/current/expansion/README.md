# Chapter 4 · From the first file to the full change

13 December 2026 · [Interactive replay](replay.html) · [Frozen primary protocol](protocol.md) · [Results](report.json) · [Earlier reader](../followup.md)

**Decision. Retain the original five suggestions. Reject automatic expansion by the learned model.** At a ten-file review budget, show recent co-edits as a separate optional path for exploring related work. They improved multi-file coverage here, with a small single-file cost. These are exposed development records. No method is allowed to mark the task complete or authorize an edit.

## The question and result

The [earlier study](../followup.md) located at least one path from 627 of 800 patches in its first five suggestions. Complete coverage of multi-file patches was much weaker. This experiment used the same 800 requests and 53 repositories. For each proposal only the initial source rank and base snapshot were available. The first guess was in the actual patch on 91 of 182 multi-file requests. No correct starting file was supplied.

| Reader | Full set in five / 182 | Full set in ten / 182 | Single-file hits in ten / 618 |
|---|---:|---:|---:|
| Original ranking | 34 | 51 | 510 |
| Same directory | 30 | 48 | 509 |
| Shared identifiers | 30 | 54 | 514 |
| Recent co-edits | 31 | 59 | 508 |
| Learned relationship | 21 | 42 | 496 |
| Learned scores rotated onto other paths | 20 | 41 | 493 |
| Learned relationships after protecting five | — | 42 | 497 |
| Recent co-edits after protecting five, follow-up | — | **59** | 507 |

The primary five-file model gained one complete multi-file case and lost 14. Even when the first guess was correct it covered 20/91 compared with 27/91 for the original ranking. It lost 31 single-file hits and gained one. Its similarity to rotated scores undermines the claim that it learned useful expansion. The main gate failed. The [supplemental query-conditioned rule](hybrid.md) also [failed](hybrid-report.json). Its five-file recovery was 29, compared with 37 for the same query rule without relationship scores.

## What history actually added

Under the [protected follow-up](protect.md), keep positions 1 through 5, then suggest up to four files from the same prior commits as the first file. Prefer co-edits in smaller commits. Fill any empty positions from the original ranking. This changes neither the total file budget nor the initial five. Use this evidence only when a person or later reasoning process wants to investigate more deeply.

- The ten-file list changed on 65 multi-file requests. It recovered eight additional full sets across seven repositories and lost none. Transfer rose from 23 to 28 of 111. Across the 182 cases the improvement was 4.4 percentage points, with an approximate paired project bootstrap interval of +1.6 to +8.0 points. Selection after earlier trials makes this descriptive only.
- With the same displaced files but uniformly random additions, 1,000 simulations averaged 51.08 complete sets and peaked at 53. One protected co-edit slot recovered 52. [Follow-up counts](protect-results.json).
- Single-file hits fell from 510 to 507. Four were lost and one gained. Overall complete matches were 566/800 versus 561/800. The number of off-patch suggestions fell from 7,213 to 7,210 of 8,000. Some off-patch files can still be useful for understanding.
- In Preact case 3689, the first reader found hooks/src/index.js and missed hooks/src/internal.d.ts. Both had changed in the same four-path commit 3d0cdf7023, so expansion found the additional type declaration. Other gains included the sibling C and C++ domains in Sphinx. Three of the eight added paths were changelogs. Co-edit history is evidence of project practice, not proof of a runtime dependency.

## Hard limits

Twenty-one multi-file patches included at least one target path absent from the pre-fix regular-file list. Thirteen required more than five paths, and these groups overlap. Only 151/182 could be covered in five and 160/182 in ten. Counting a patch as complete requires every recorded path, including additions, renames and project records. No selector constrained to existing files can reliably cover a new file. Even among feasible ten-file cases, the protected method recovered only 59/160. Finding every recorded path is itself weaker than proving all consequences were considered.

## Mechanics and cost

[Graph construction](graph.py) rechecked Git object hashes and indexed identifiers, declarations, possible imports, path relationships and co-edit events from up to 31 changes on the first-parent chain. Shared terms and inferred imports are approximate. They are not verified call or data-flow edges. The learner used 1,000 earlier Python commit examples with sampled source files and training negatives. Each Python project was excluded from its own fit. The other languages received the model fitted on all Python histories. Training uses the base snapshot's representation of files involved in earlier events. This tests transfer from prior co-edits, not a reconstruction of every historical dependency at its original time.

[Primary proposals](expand.py) preserve the first two guesses and reserve two slots at five or four at ten. The fixed expansion rule can displace useful guesses even when the first file is wrong. The data cannot isolate training quality from a poor fixed allocation rule. The scoring oracle sees later patches only after proposals are locked. The earlier reader's archived source rankings remain fixed. These projects have been used for development before. The test is not independent qualification.

The graph pass read 4,313,892,078 bytes over the pinned repositories. Index construction used 599.69 summed worker-seconds with a 412.52 MiB peak for one worker. Primary scoring including fitting and controls took 75.46 seconds. Per-case graph loading, inference and comparison took 41.44 ms median and 56.05 ms p95. These exclude building both underlying indexes. Equal file-review budgets do not mean equal compute.

## Replay and provenance

Use the existing pinned snapshots, parent study's indexes and Python environment. Run with assertions enabled and Python -B in this folder. Run graph.py, expand.py and hybrid.py in that order. Then run score.py, hybrid.py grade, protect.py, publish.py and node check.cjs. The last check exercised 912 selector combinations. The [memory copy](expansion.sqlite) retains all 800 candidate sets separately from the grading event. Proposals remain disabled. The original scorer mutated a dictionary during validation before comparing subsequent selections. It stopped before reporting. The corrected scorer reads the immutable first ranking for comparison. No predictions changed. The original scorer and hashes are preserved. A missing temporary-directory import in the publisher was corrected before the archive was produced.

**Next experiment.** Distinguish files needed for understanding from files that must change. Use evidence from the first inspection to decide whether to expand, ask for a missing artifact, propose a new file or stop. Freeze separate tests for those decisions. Require a gain over just opening the next ranked file. Chapter 4 remains open.
