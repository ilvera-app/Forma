# Runtime assets and research evidence

Large or platform-specific files are kept out of ordinary Git commits. The content-addressed manifest records every file in the three local bundles. A copy of the bundles is retained under the ignored `artifacts/` directory.

| Bundle | Contents |
|---|---|
| coding-runtime.zip | Hash-bound language reader models and heads, WASI Python interpreter and selected coding data |
| learning-checkpoints.zip | Retained numerical training checkpoints, learned V1 decision weights and selected historical state artifacts |
| migration-inputs.zip | Frozen npm library fixtures, recorded calls, precompiled Rust candidates, proof support files and local Node dependencies |

Run `python -B tools/artifacts.py verify` to validate installed files. Run `python -B tools/artifacts.py restore` against a copy of the bundles when restoring a new checkout. The restore operation verifies the bundle digest, requires an exact file inventory, checks each file hash, and refuses to replace a different existing file.

The source-language encoder revision and hashes are recorded in the source research, the NLI encoder has a pinned upstream URL and hash for every file in its sources.json, and the original WASI interpreter is checked by the coding runtime. The npm library manifest records exact package versions and licenses. Local dependency caches and compiled candidates were retained for reproducibility on this Windows machine.

Historical reports and evaluation summaries are in Git. Raw upstream repositories or datasets that were unnecessary for the current routes remain in the original workspace. New reproduction of some historical studies requires recovering their original external data. The local bundles must be reviewed for model, dataset and dependency redistribution terms before publication. No separate license has yet been selected for Forma itself.
