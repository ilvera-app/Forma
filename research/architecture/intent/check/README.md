# Chapter 4 · Can a report stay separate from an assignment?

13 December 2026 · [Protocol](protocol.md) · [Results](checks.json) · [Model predictions](baseline.json) · [Training screen](preflight.json) · [Chapter gates](../contract.md)

**Decision. The record format passed the assisted checks. Independent interpretation failed. Keep Chapter 4 open and training paused.** The owner agreed that Forma should develop its own values through experience. Preserve where a motivation came from and separate it from human instructions and current authority.

## What went wrong

The [unchanged model](../relations/inspect_turn.py) proposed testing Birch when the message assigned testing to a previous team. For Copper it both requested a performance check and invented a prohibition on documentation. Even the sentence that asked for a fresh test on Birch acquired a ban on editing.

| Input | Exact signed sets | Invented positive requests on background | Exact on assignments |
|---|---:|---:|---:|
| Human message | 2/16 | 8/8 | 2/8 |
| Message with appended observation | 1/32 | 16/16 | 1/16 |

The second row is a stress test of a proposed input format. The existing model was designed for user turns. Adding factual text changed 27/32 outputs. Authority never entered the reader. These are repeated authored situations with supplied item, selection and action library. No independent grading or real-world accuracy estimate. No action ran.

**A specific shortcut.** The [training generator](../relations/generate.py) created 6,400 examples. The detected name feature occurred in 5,205 assigned examples and seven background examples. Every background match was the project called Notes colliding with “here are the notes”. The remaining 687 background and 501 assigned messages lacked a matching name. Detecting a project name almost gave away the target.

In a [post-trial control](name-control.json), hiding only name matches while keeping the selected item slot and all text embeddings fixed changed 8/16 message outputs. Exact sets rose to 6/16. Appended observations still yielded only 4/32 exact sets. On Birch this eliminated an invented task and also suppressed a real one. Adding an unmentioned second item preserved the selected output on all 48 inputs. Keep name information for binding. Fix the data, then measure whether the shortcut disappears.

The [new screen](preflight.py) flags a missing stratum or fewer than 20% examples of either class within each name condition. This is a proposed threshold for a controlled comparison only. The original data fail. The new authored diagnostic also fails as a training set because all items are named. The artificial control passes this one balance check and has a glaring wording cue. Passing alone is insufficient. This standalone screen does not modify old training scripts.

## What the record can do

[Code](record.py) · [Verifier](verify.py) · [Authored situations](situations.json)

- The 64 combinations span eight situations with three binary factors and all interactions. The eight design matrices have orthogonal columns. This checks factor coverage only. It cannot certify linguistic variety.
- Supplied interpretations, discrepancy labels and scope produced the expected records in 64/64 cases including 24 allowed diagnostic controls. The record distinguishes assigned work, an independent reason to investigate, and authority. The diagnostic flag only indicates eligibility under these simplified assumptions. No actual cost or value was inferred.
- Eight pairs had identical unresolved records before the reveal. All 16 supplied corrections preserved the other sources. These are equal records, not learned probability distributions. Restart checks used JSON round trips. No Chapter 3 database integration was claimed.
- The verifier rejected 528 injected omissions, stale references, wrong subjects, source changes and superseded records. It respected 64 revocations and marked 32 opposing observations disputed. Checks require a trusted current list of sources. A hash cannot certify the truth of an observation or discover a missing source outside that list.
- The separate input path keeps observations out of the assignment proposal and leaves all proposals uncommitted. It preserves the message-only errors. A future reader must still use context to resolve references. Explicitly compare contextual binding against this isolated control.
- A simple estimate of maintenance failure rose from 0.5 to 0.9 after eight failures and fell to 0.3 after twenty successes. Duplicates, simulations, user preferences and unrelated projects could not substitute for outcomes. This exercises a proposed input to values. A frequency estimate cannot establish taste, a learned value system or autonomous goals.

## Earlier problems that remain open

The [recount](checks.json) covers all actions and both directions. The original whole-turn reader lost seven prohibitions, added 32 and reversed eight requests. After splitting it lost six prohibitions, added 27 and reversed six requests. Counts overlap. Even the agreed set reversed two requests. The original Git error was one ambiguous request across three windows.

On the archived Chapter 2 checks the unassisted selector had 12 valid matches, 30 wrong and 36 missed. Requiring coverage of the externally supplied field list gave 12 valid, zero wrong and 36 missed. This post-trial control uses privileged information. Rejecting incomplete proposals does not discover the missing person.

## Before the next fit

1. Obtain independent readings using [sheet A](reader-A.csv) and [sheet B](reader-B.csv). Give each reader only their own sheet. They see 64 crossed examples plus eight unresolved prefixes in the same shuffled order. Obtain separate originator judgments on natural episodes. The later replies here are authored illustrations. No reviewers have been contacted.
2. Build matched experiences with named and unnamed participants in both reports and assignments, including quoted directives, past actions, changed directions and indirect requests. Vary speaker and scope independently. Keep the diagnostic cases out of training. Check wording shortcuts and hold out complete situation families.
3. Require the next reader to preserve prohibitions, recover positive requests, distinguish observation from authority and outperform this baseline on new cases. Rerun the previous failures and the original chapter gates. Do not advance to Chapter 5 on a record-only success.

## Reproduce

From this directory run python -B verify.py for the record and archived replays. Run python -B baseline.py and python -B controls.py for local CPU inference with the existing weights. Run python -B preflight.py for the data audit. Exit 1 indicates the original data were rejected. The baseline uses [pinned inputs](inputs.sha256). The diagnostic scripts regenerate their own JSON results. The reader sheets are created once by corpus.py and never overwritten by the checks.
