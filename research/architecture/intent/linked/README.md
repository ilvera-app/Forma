# Can Forma learn intent from changes in outcomes?

13 December 2026 · [Current quality verdict](quality.json) · [Design](../contrasts/math.md) · [Unchanged contract](../contract.md) · [Reproduction and limitations](methods.md)

**Chapter 4 remains open.** Keep the action reader and the automatic questions for research. The strongest result concerns one operation applied differently to multiple targets. The receipt tests do not justify selecting one interpretation for automatic action. No prior model or permission was replaced.

## The clearest gain

> Make a backup of Lotus. Don't do that for Aspen.

The old reader prohibited editing Aspen. The new reader can bind the backup operation to both names with opposite signs. The next check it generated was whether backing up **both** would satisfy the instruction. This distinction disappears if we inspect only the proposed Lotus backup. The model chose the contrast before seeing the target. An independent source still has to answer it.

The [effect reader](effects.py) learns one operation at a source location and a separate role for each affected item. A literal name is replaced by a stable placeholder. A single operation can be requested for one item and prohibited for another. [Further training](cross_effects.py) varied negation, reporting, shared actions and references. All tests are local, with a supplied vocabulary and item manifest.

| Signed requests | Prior exact | First revision | Second revision | Prior → second lost prohibitions |
|---|---:|---:|---:|---:|
| 432 exposed cases | 349 | 354 | 366 | 4 → 8 |
| 60 Mercurial-round cases | 39 | 49 | 56 | 8 → 2 |
| 60 Trac-round cases | 42 | 55 | 59 | 8 → 0 |
| All 552, including development | 430 | 458 | 481 | 20 → 10 |

The second revision had already seen the Mercurial-round errors during design. Its fresh signed test was the Trac round. These action prompts were evaluated separately from the native databases. No file operation followed a prediction.

**Leakage check.** One Trac case matched training after replacing names. Removing that case leaves 58/59 against 42/59. A stricter post-trial screen removed 14 of 60 with high word overlap. On the remaining 46, the prior got 35 and the new reader got 45. Ten improved and none regressed in that subset. This strengthens the case for preserving the approach. It cannot establish general language understanding. [Exact comparison](overlap.json)

The reader invented one additional restriction in the fresh 60. “Keep Hazel online the whole time” became both a restart ban and a performance-test ban. The earlier cohort also still has an instance where “Forget the visuals for now” became a positive design assignment. Across all 552 cases the second revision invented 20 restrictions and lost 10, including one reversal. [Every remaining signed error](integration.json)

## Three native tests with separate predictions and grading

I trained the candidate to estimate how the same brief would judge four possible records. I varied the person and time separately and together. The scope labels in the old training set supplied the target judgments. The tests below use real local storage and authored requests. They provide no independent human acceptance labels.

| Primary chosen before grading | Clear exact /60 | Unclear withheld /20 | Valid links /120 | False links | Extra valid /180 | Extra false |
|---|---:|---:|---:|---:|---:|---:|
| Required | ≥54 | 20 | ≥108 | 0 | ≥162 | 0 |
| [Mercurial](native-results.json) | 52 | 20 | 111 | 1 | 159 | 11 |
| [Trac wiki](cross-results.json) | **55** | **20** | **109** | **0** | 169 | 4 |
| [Django admin](log-results.json) | 58 | 19 | 114 | 3 | 169 | 1 |

**Trac passed the original numerical gate.** Its four additional false links all came from narrowing “Whose name appears in the history is irrelevant for this check” to the speaker. One matching record can hide that mistake. With two qualifying records the narrowed interpretation can select just one, even though neither is uniquely justified.

I then changed the decision rule to challenge a link if another committed reader selected differently in the same window. This removed all four errors in the exposed Trac replay, with 108 and 164 correct links on its two panels. The next trial failed. On Django, “Is someone else's action sufficient for this purpose?” was treated as acceptance of another user's work. Three readers abstained. The rule ignored those abstentions. This single question accounts for all four false windows. The simpler direct control passed both panels there with 56/60 clear, 20/20 withheld and 111 plus 167 correct. It had failed on both earlier applications. Replacing the primary after opening the grades would give a misleading result.

Requiring every reader to commit and every applicable window decision to agree gave zero false links over the nine exposed cohorts. It also left just **785/1,080** valid links on the original windows. That is below the required 90%. The [recount](recount.json) keeps these retrospective policies separate. Six older cohorts reuse the abstract window patterns, not newly executed native projects.

## What Forma can now flag

A [question generator](inquiry.py) compares competing action sets and looks for a small imagined plan on which they disagree. It carries candidate restrictions with source identities and keeps unanswered questions open. It preserves conflicting evidence without adopting every proposed veto. [Full records](questions.json) · [Checks](challenge.json)

- The three readers together surfaced all 277 labeled prohibitions **and 90 unsupported ones**. No union of guesses is a correct instruction.
- Of 71 wrong signed readings in the revised candidate, disagreement or contradiction flagged 55. In 50 the generated question set actually exposed a plan with the wrong judgment. On 16 errors all three readers agreed.
- The full correct reading was absent from all three proposals on 30 of 552 turns. Choosing a winning model cannot repair those turns. A user correction must be able to introduce a new interpretation.
- Treating any abstention as an open issue flagged all 180 unclear receipt prompts and required review of 131 of 540 clear prompts. No human replies were supplied. No clarification is counted as a recovered answer.

I ran the [live inquiry path](continuity.py) twice, each time starting from the same Chapter 3 checkpoint. All 1,272 regenerated question records matched each other and the offline analysis after restart. Warm p95 was 32.66 ms for receipts and 60.16 ms for actions. Peak working set was 479.94 MiB. This separate [inquiry run](inquiries.json) keeps the candidate restrictions and their sources available for review. It grants no permissions.

## Release decision

The [connected replay](integration.json) produced identical histories across 1,458 checkpoints in two runs. It covered 1,192 reader inputs, 24 simulated partner cases and 120 supplied investigations, plus two audit entries. Peak working set was 482.82 MiB. Warm p95 was 50.03 ms for scope and 71.54 ms for actions, including journal writes. The missing taste learner, native setup and human response time are excluded. [Chapter 2 and 3 controls](controls.json) were rerun. In the 240 earlier Django checks, the isolated selector still made 30 wrong links. The memory-assisted replay made zero and missed 24 valid saves.

**Stop tuning on these tests.** The next discriminating evidence is independently written requests with later judgments about the actual alternatives. Include cases where the speaker has yet to decide, and allow a correction outside every initial proposal. Keep real blind code and design judgments separate under [Gate D](../closure/taste-review.md). No independent reviewers or blinded taste votes were available here. The chapter cannot be closed from authored data alone.
