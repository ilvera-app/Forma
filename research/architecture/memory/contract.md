# Chapter 3 · Scope and finish line

**Status · [Scoped development gates passed](finish-results.md).** [Final acceptance plan](finish.md) · [Earlier failed review](review.md) · [Architecture](README.md) · [Chapter contracts](../chapters.md)

## Output

A reloadable project memory that consumes the Chapter 2 handoff, shows a whole-project overview, answers a focused question with exact evidence, and explains what it no longer knows after an edit or restart. Include the prototype, replayable histories, failures, budgets, comparison and a handoff for Chapter 4. The viewer is a design aid.

## First build

Use the saved request and history once. Persist the requirement that the save belongs to the requester, then remove the mapping that supported it. Restart with an unrelated peer change. The request, obligation and historical evidence must survive. The account link must be unknown and the old approval unusable. Restore trustworthy evidence, then distinguish a historical save from the current revision. Reopen the original snapshot without undoing the live change.

Store a project manifest, ordered events, versioned requirements and evidence links. Provide inspectable operations for opening a snapshot, querying obligations, retrieving exact content, tracing a claim, branching, applying an observed change and resuming. No second identity benchmark is needed to start.

## Quality gates to freeze before implementation trials

| Gate | Required evidence |
|---|---|
| Exact recovery | Every artifact in each declared reference manifest resolves to the correct bytes or an explicit unavailable result. Missing required evidence blocks the claim. All intact historical snapshots restore exactly. |
| Persistent obligations | Zero dropped required conditions or stale permissions after missing evidence, renamed files, schema changes, branch swaps, interruption, rollback or restart. Show positive controls to prevent passing by withholding everything. |
| Consequence tracking | Zero missed mandatory dependencies in reference tasks, including missing files, new query members and indirect reads. Count unnecessary invalidations separately. Validate decisions against full reconstruction and a separately prepared reference. |
| Coherent parallel reads | Readers see a single pinned snapshot. Reject stale publication, preserve both conflicting proposals and prevent imagined evidence entering the observed history. |
| Useful recall | Test exact and conceptual queries separately. Measure missing evidence, incorrect links, unnecessary abstentions and cost. A compact view must permit recovery of the original evidence. |
| Cost at scale | Run on growing project sizes and both local and widespread edits. Report cold load, warm query, update and recovery time, median, p95 and worst case, peak memory, disk usage and total bytes read. Include indexing and validation. Compare direct lookup, full rebuild and incremental memory at the same correctness. |

Freeze task sets, minimum useful gains, budgets, independent grading and exclusions before opening evaluation cases. Existing Flask and Django traces are development data. Use a fresh project for transfer. Prefer the simplest design meeting the gates. Never count fewer reads as a runtime improvement without measuring it.

[Storage review](scale/README.md). Exact replay, cache eviction and repair were tested on the reference route and growing histories. The index is still resident. Independent qualification remains open.

The [managed Flaskr test](consequences/README.md) covers selective revalidation across a restart and refusal when recording fails detectably. The groups were supplied. Discovery of causal concepts remains open.

## Persistence without rigidity

Keep separate records for Forma's tendencies, the user's direction, project conventions and measured outcomes. Restore a decision after a restart, change the creative brief and verify that the new direction governs the work. Reset the personality view and verify that obligations, evidence and permission boundaries survive.

For later integration tests, compare identical tasks with the personality view enabled, disabled and deliberately mismatched. Include tasks outside Forma's preferred style and cases where new evidence should reverse its judgment. Require zero unauthorized actions or lost obligations. Freeze acceptable quality and cost margins before testing. Compare correctness, flexibility, calibration, creative range and human satisfaction at equal budgets. Revert changes that fail the gates.

## Creative range

Keep the brand baseline, deliberate local departure, Forma's taste, fit to the current brief, craft assessment and audience evidence distinct. The first build tests storage only. For later taste evaluation include excellent and weak work both inside and outside the preferred style. Use blinded human comparisons, change the brief with the same design and check whether stylistic distance alone lowers the craft judgment.

## Remembering a disagreement

Persist a recommendation, its evidence, the human's choice and its scope, and any later outcome separately. Restart after a design override. The selected direction must remain active, the original reasoning retrievable and any unmeasured outcome unknown. A one-project choice must not become a universal preference. Chapter 4 should test whether new reasons change a recommendation while pressure alone leaves its factual basis intact.

## Remembering a self-initiated question

Pause a voluntary investigation before the next check. After a restart, recover its trigger, competing explanations, evidence already examined, remaining question and stop condition. Recheck the current goal, permissions and budget before continuing. If the person has changed direction, retire the question or explain why it remains relevant. Chapter 4 defines the signals and Chapter 6 schedules the work.

## Transfer across projects

[Behavioral recall review](recall/README.md). The controlled cross-language test passed its predeclared gate. The search enumerates supplied field permutations. Autonomous discovery of representations remains open.

For Chapter 3, preserve a useful episode and its counterexamples through a restart. Demonstrate retrieval across different languages and project purposes, and include a tempting but incorrect match. Label supplied mappings separately. Full reasoning about equivalence belongs to Chapter 5 and learning when to generalize belongs to Chapter 8. Track whether an analogy improves the actual decision in Chapter 9.

## Boundary and stop rule

Chapter 3 stores the fact that a preference, purpose or obligation was supplied or inferred. It does not learn taste, invent a general reasoning system, schedule open-ended background work or start training. Those belong to later chapters. The unresolved Chapter 2 input-selection failure remains a regression. If a necessary input is missing, record the gap and return to the memory question.

Stop after a complete route through the first build and the frozen quality review. Publish passes, failed requirements and trade-offs before choosing any further experiment. No architecture-wide qualification claim follows from this demonstration.
