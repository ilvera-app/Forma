# Consolidation verification

The following checks ran from the newly assembled Forma-Code checkout on Windows, using copied research dependencies and learned weights. The original workspace remains untouched.

| Check | Result |
|---|---|
| Current coding CLI and history imports | Passed |
| Python coding preview on examples/ferry | Checked proposal for two files; seven observations replayed and two extrapolations left unsettled |
| Reopen and verify the saved coding decision | Passed, 37 events and 107 evidence assets |
| Latest ContinualPolicy neural V1 weights | Loaded with the recorded hashes; all 1,280 original frozen predictions reproduced exactly |
| Joint reasoning, restart and learning tests | 18 of 18 passed |
| Frozen npm benchmark source and recording locks | All 20 passed, 124,171 recorded calls |
| Fresh percentile migration | Five of six functions replayed exactly in the dynamic form; five typed functions passed; five proof verdicts; three Rust tests passed |
| Current migration engine selection | t4 typed printer, t2 translator, pv4 prover |

During migration verification, the typed replay originally returned no cases because archived verdicts held absolute executable paths from the old workspace. The migration loop now invokes the typed judge against the current files and accepts its results only if the recording lock passes and the executable path matches the candidate. The fresh typed replays covered 1,346 cases across five functions, without a difference. The migration retained the prior proof cache and historical typed candidate outputs; the five proof verdicts are not a fresh full formal-proof census. The crate compiled and three newly executed Rust tests passed.

See [fresh migration evidence](results/migration-verification/MIGRATION_REPORT.md), [typed replay](results/migration-verification/typed-replay.json) and [the historical 20-library report](results/migration-baseline/README.md).

The current coding engine also produced unresolved predictions for negative input cases. These are visible in the preview and do not establish general correctness. The full V1/V2 benchmark suites and all 20 end-to-end migration runs were not repeated during the consolidation. Archived benchmarks, including negative results, stay available with their original protocols.

No new training was started.
