# Can Forma discover a variable it cannot observe?

15 December 2026 · [Explore the two hidden memories](inspect.html) · [First audit](audit.json) · [Confirmation audit](confirmation/audit.json) · [Reciprocal stress audit](reciprocal/audit.json)

**Yes, under a specific structural assumption.** In a new set of 20 devices where one hidden mechanism controls another, a bit inferred from action history agreed with the simulator's private switch on 19 devices, up to reversing its labels. The comparison covered every reachable history, including histories never queried. The entire behavior matched on 16. The physical alignment check was an additional post-score diagnostic, separate from the predeclared behavioral comparison.

## See the distinction

Start with device 60 in the viewer. Actions 0, 2, 1 and actions 1, 1, 1 both leave display 1. Forma's second memory is in the same state on both routes. The two inferred incoming bits are different. Press action 2. One display becomes 2 and the other becomes 0, exactly as forecast. Both branches were actually measured during acquisition. Use the error button to explore a case where an unseen continuation disproves the learned model.

There is no way to choose the right next output from this display and action alone. Something about the past must be retained. The important question is which distinctions travel across situations.

## What was supplied and what was learned

The instrument is deterministic and resettable. A learner sends a word over three actions and sees only its last four-valued symbol. Each measured prefix costs its full length again. We supplied a search space of two finite memories, a binary communication channel, a bound of nine states per memory in the main solver, and a constraint-solving algorithm. The optional experiments use the installed python-sat package, version 1.9.dev25, with Glucose 4. No neural weights were trained. No natural language is needed in this loop.

1. [Two-memory inference](../../forma/factored_memory.py) considers balanced binary partitions of the observed display. Each prefix must map to a memory state consistent with its observed bit. Reusing the same state, input signal and action must give the same successor. A Boolean satisfiability solver searches for assignments satisfying these constraints. Smaller state counts are tried first. Bounded search can skip a feasible model.
2. [Private signal discovery](../../forma/hidden_signal.py) tries to learn an independent memory that can act as a source of context. It then learns which of its states should emit a bit to the second memory. That bit can distinguish two states with identical visible output. The search also considers ordinary visible context. Neither direction nor the bit values are supplied. Competing feasible assignments are simulated against one another to find an action sequence on which predictions diverge. The real result can eliminate one explanation.
3. [General reconstruction](../../forma/aliases.py) indexes every measured sequence by past and continuation. Distinct responses to the same continuation disprove a proposed merge. This builds a single predictive graph when decomposition fails. The [combined policy](../../forma/latent.py) spends only the remaining allowance, accounting for every earlier response and press.
4. [Shared session](../../forma/latent_session.py) binds the learned graph to project, revision and learner identity. It reuses the existing History, Scene, planner, independent replay and contradiction handling. Additional review calls belong to the application demonstration and are excluded from benchmark scores. Use the [repair entry point](../../forma/signal_repair.py) for refuted forecasts, particularly when long replay paths are missing prefixes.
5. The [reciprocal experiment](../../forma/reciprocal.py) infers both private signals simultaneously. It is an exploratory specialist. The combined policy does not automatically invoke it.

The solver learns the communication pattern within a supplied family of mechanisms. It does not invent the family, prove the unique cause of an observation, learn arbitrary hardware, or implement a biological nervous system. The solver's choice of experiments is driven by competing explanations. We did not attribute this gain to subjective affect or taste.

## Test controls

These are local, same-author synthetic tests. The earlier 80-device study was development data. Each new cohort used a separate learner process receiving only an opaque identifier, independent seed, practice preference and measured final symbols. The owner logged the entire interaction. Code fingerprints and budgets were frozen before acquisition and archives locked before scoring. Each arm had up to 384 resets and 2,000 presses per device. No labels, hidden state counts, reference transitions, scored requests or judge feedback were supplied to the learner. The practice preference is ignored by the new solvers. No operating-system security boundary or external evaluation service is claimed.

Each device has four reachable goal conjunctions starting from unobserved 33-action histories. The planner has five actions. A passed route must follow the predicted branches and satisfy both real conditions. Equivalence is stronger. Starting from the two reset states, traverse reachable pairs of reference and predicted states for every possible action and compare every display. The audit reconstructs the compiled memories from their rules and separately traverses reachable pairs. Goal counts are clustered by device. Later experiments used earlier failures as development evidence. Preserve the cohorts as exposed records.

### 1 · Does the private bit help?

[Protocol](../../studies/HIDDEN_SIGNAL.md) · [Scores](summary.json) · [Per-device results](scores.json)

On the private-switch group, the two-memory learner restricted to visible context recovered 0/20 exact models and solved 4/80 goals. Allowing an inferred internal signal recovered 16/20 exact models and solved 80/80. Removing deliberate disagreement probes reduced that to 9/20 exact and 75/80 goals. All 20 full models have a measured pair like the example above. The [post-score interpreter](../../studies/signal_audit.py) reconstructed the generator's switch separately, verified all of its transitions and allowed one fixed polarity reversal per device. On device 72 the learned bit failed this check.

Across all 100, the private-signal solver solved 317/400 with one wrong offer and 82 holds. It withheld all 80 goals on flat, unrelated graphs. The new general reconstruction method solved more goals overall at 336, with 19 wrong offers. The combined method was designed after observing this failure.

### 2 · Can Forma choose a different representation?

[Confirmation protocol](../../studies/LATENT.md) · [Scores](confirmation/summary.json) · [Per-device results](confirmation/scores.json)

On 96 new devices with different transition rules, the combined policy used the two-memory result on 68 and switched on 28. The verifier checked that the fallback retained the complete first transcript. Each held-out device counts even when no solution was found.

| Policy | Exact /96 | Passed /384 | Wrong | Held | Approx. seconds per device |
|---|---:|---:|---:|---:|---:|
| Previous live learner | 66 | 282 | 42 | 60 | 0.048 |
| Previous preference-blind learner | 65 | 284 | 35 | 65 | 0.051 |
| Previous conservative router | 61 | 253 | 11 | 120 | 0.035 |
| New general reconstruction | 74 | 319 | 33 | 32 | 0.062 |
| Private signal alone | 65 | 266 | 6 | 112 | 0.785 |
| Combined | **86** | **356** | **16** | **12** | **0.800** |

Compared with the previous live learner, the combined policy won on 24 devices, tied on 69 and lost on three. It correctly forecast 11,932/12,288 unseen sequences. It used 191,503 presses versus 191,238 for live. Times are summed measured elapsed durations divided by devices, including interprocess communication and parallel worker contention. The combined approach took about 17 times as long per device. This is a gain in evidence efficiency, with a large computation penalty.

Independent and flat systems both reached 64/64 goals. Visible one-way reached 64/64, visible reciprocal 61/64, private one-way 61/64 and reciprocal private 42/64. It made more wrong offers than the conservative router. The release gate remains open.

### 3 · When both sides depend on private signals

[Stress protocol](../../studies/RECIPROCAL.md) · [Scores](reciprocal/summary.json)

On 40 additional reciprocal systems the joint specialist recovered 14 exact graphs versus nine for the combined policy. It solved 89/160 goals with seven wrong offers and 64 holds. The combined method solved 112 with 31 wrong and 17 holds. Joint inference hit at least one internal solver cutoff on 20 devices. It trades coverage for reliability and does not qualify as a general replacement.

## Does the correction persist?

[Initial integration receipts](session.json) · [Repair receipt](repair.json)

The temporary SQLite demonstration used three operations from the existing fixture and a four-symbol display. After reopening the history it could recognize that two staged inserts in an ordinary table cannot be safely committed as one copy with these operations. The uniqueness-constrained revision allowed that route. Each revision learned from scratch. This is an integration check with a supplied interface, not evidence of improved code generation.

The single wrong proposal in the first private-signal arm was blocked by independent replay. Two ordinary retries failed because the prefix learner spent its allowance extending long successful checks. The new repair path prioritizes the contradicted history and checks the replacement against all 385 earlier measurements. On this reopened case it used 144 new queries and 24 further review paths. The repaired graph was exactly equivalent, and the request passed after reopening. This is a one-case post-score repair. Original scores were left unchanged.

## Reproduce

From the Forma directory with the original dependencies and python-sat installed, run the following modules. No network or accelerator is needed.

~~~powershell
python -B -m studies.signal_audit
python -B -m studies.latent_audit
python -B -m studies.reciprocal_audit
python -B -m studies.latent_smoke
python -B -m studies.signal_repair
python -B -m studies.signal_view
~~~

Acquisition modules are studies.signal_owner, studies.latent_owner and studies.reciprocal_owner. Each accepts shard numbers 0 through 3 followed by a separate grade invocation. Existing archives are preserved. Start shard zero before its peers to create the immutable pre-acquisition record. Use a separate output location for fresh experiments.

**Next decision.** Test an early choice between the two representations on fresh, unlabeled mixtures. Charge elapsed time as well as measurements. Prioritize reliable refusal and reciprocal hidden dependencies before moving into stateful repository changes. The default coding path has not been changed.
