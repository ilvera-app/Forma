# Adaptive retrieval in coding tasks

16 December 2026 · Independent pilot before extended training

## What worked

In [178 operation completions](links/scores.json) the small fixed search passed 138 tasks. The adaptive policy and wide search passed 168 with identical per-task verdicts. The adaptive policy opened its second or third tier on 32 tasks. It used 1,184 candidate evaluations versus 4,535 for wide search, a 74% reduction. Summed solver time was 152 versus 181 seconds across four concurrent workers. It returned six wrong completions and withheld four. Only 146 passing candidates restored the exact source operation.

A [fresh differential replay](links/contrast.json) used 5,813 additional valid observations of the originals. Two more initial passes failed. Of 166 remaining, 127 passed where the masked placeholder failed. A stricter ambiguity filter passed 129 and made two errors on the initial test, while withholding 47. See [policy totals](links/summary.json).

The [owner](../../studies/operation_owner.py) supplied the signature, masked code, location and syntactic category of one operation, plus the first half of the measured examples up to eight. This is completion given substantial context. It does not evaluate autonomous fault localization. The training prior estimated operation frequencies from unrelated package syntax. A fixed candidate list is ranked by surrounding syntax, lexical associations and the brief. The solver tries the first four, then sixteen, then at most 64 choices. Existing statements are reused as the rest of the computation. A final public case can reject the submission. Disjoint calls remain with the owner until all predictions are sealed.

The [source sampler](../../studies/horizon_measure.py) counted 6,418 top-level functions, found 406 structurally eligible, and obtained varied results on at least eight inputs for 178 from 32 packages. A deterministic mask replaces an operator with a canonical placeholder such as addition or replaces a call name with a missing symbol. Some sites are not exercised by all inputs. Test examples come from executing original library bodies on generated inputs under bounded guest execution. Unsupported syntax or failed original execution limits coverage. These are synthetic holes in real code and locally generated tests, not developer-issued bug reports.

## What failed

On [published package test examples](adaptive/summary.json), 44 of 152 extracted contracts had at least three examples. A fixed small search passed four, the previous student passed three, the wide search passed two, and adaptive synthesis passed two. Adaptive synthesis returned eight wrong answers and withheld 34. Both passes were weak proxies for the requested behavior. Matching a small number of string examples is particularly misleading for domain-specific validation. The other 108 contracts lacked enough observations for the protocol. None of these tasks counts toward final training.

The [adaptive synthesizer](../../forma/adaptive.py) uses a nearest-neighbor search over observed behavior, then expands the amount of recalled material, program budget and available composition paths when it finds contradictions or competing explanations. An independent CPython guest verifies the emitted proposal on visible calls. That verifies examples only.

## Project path

[AdaptiveEngineer](../../forma/adaptive_engine.py) adds candidate terms to the original project library. The original intent, source ownership, history, implementation constraints, downstream effect checks and project judge still determine whether to produce a preview. Additional search work is recorded separately from the original budget. A small optional ranking hook in engine.py applies a complexity cost when the adaptive library is active. The original engine has no such hook by default.

[Two-file wiring example](../../build/horizon/preview-q1phxxm9/result/proposal.patch). The first attempt passed the fixture with a needlessly complex expression. After adding a complexity penalty, it selected a minimum and a multiplication. This example informed development. It is not independent evidence. The preview never writes back into the project.

    python -B -m forma.horizon examples/ferry "Fix billable and charge to calculate the correct cost."

[Development integration controls](wiring.json) also checked that the engine withheld a patch for a protected target and contradictory examples.

No result here establishes general coding ability or grounds a claim of superiority over a language model.
