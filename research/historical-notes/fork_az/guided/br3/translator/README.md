# translator: wish text -> verified Intent (the bridge front end)

A frozen open code model is used ONLY here, as a translator from words to concrete examples. It never learns, never judges, never picks.
Everything after the model is exact code (sandboxed execution, hashing, voting, memory search).

## Interface
```python
from translator import translate
intent = translate(wish_text, context)      # -> Intent
```
context (all optional): `name` (function name words), `mode` ('deploy' | 'train'), `k` samples, `sampler` (llm.Sampler: llama.cpp server),
`samples` (recorded raw answers, for batch runs), `original` + `roots` (train mode: unit spec of the real function), `oracle_filter` (train only, upper-bound arm),
`strip_names` (leak test: delete these words from the wish), `min_votes`, `min_frac`.

Intent (translator/intent.py, plain data, `to_json()` / `Intent.from_json()`):
| field | meaning |
|---|---|
| `cube` | list of CubeItem: `input` (one JSON value), `expected` / `throws`, `confidence` (votes / k), `votes`, `status`, `provenance` (model, sample ids, prompt hash), `checks` (types, `hash` of the expected output, `original_ok` in train mode, `memory_agree`), `tags` (axes), `weight` (learned focus, default 1.0) |
| `laws` | only laws that were TESTED on >= 2 applicable cube items and held on all (closed list in verify.run_laws). Reported; not used for matching yet |
| `brief` | `job` (the wish) and `axes` (the model's own short axes, with how many samples named them) |
| `discarded` | every claim that did not enter the cube with a reason: parse_error, bad_input, single_sample, disagree, type_shape, oracle_refuted; train mode adds `original_ok` |
| `meta` | k, model, tokens, model CPU seconds, counts, discard reasons, claim accuracy (train) |
| `extra` | free dict: room for learned focus maps, uncertainty, later judge output |

## Verification (nothing enters the cube unchecked)
1. Syntax: answer must parse (truncated JSON is salvaged example by example); input is one JSON value of at most 300 chars; no duplicate inputs.
2. Self-consistency (both modes): an input is kept only if it appears in at least 2 of the k samples AND the majority output (or "throws") has at least 2 votes and at least 2/3 of the votes on that input. Ties and disagreements are dropped.
3. Shape: a throwing claim carries no output.
4. Determinism: claims are plain data (no execution), the expected value is hashed exactly as the stored memory outputs are hashed; the same claim always gives the same hash.
5. deploy mode: memory agreement (pipeline.memory_agreement) = share of the top-100 word-matching memory pieces whose output equals the claim; stored as a confidence feature.
6. train mode: the ORIGINAL function is run in the sandbox (node --permission, no writes, no child processes, cleared env, no network) on every claim: `accuracy` = raw and kept claim accuracy; each item gets `original_ok`. With `oracle_filter` wrong claims are removed (upper-bound arm; never a deployment option).

## Modules
llm.py (prompt + llama.cpp client), verify.py (parsing, voting, laws), sandbox.py (exact execution, hashing), colcache.py (outputs of all 12,395 stored pieces on any inputs, cached),
pipeline.py (find in memory, battery tie-break, gate, explanation; same machinery as fork_az/guided/system2), core/ (copies of the SYS2/BR1 engine and world loader; stored data is read-only),
evaluate.py (batch evaluator, train mode), run.py (CLI).

## CLI
`python -m translator.run --wish "Escape RegExp special characters." --name escapeStringRegexp --find --json intent.json` (run from fork_az/guided/br3; needs gguf/q15i.gguf).
`--find` runs the exact memory search: all stored pieces are run on the new cube inputs (minutes on a shared CPU, cached afterwards).

## Batch evaluator
`python -m translator.evaluate intents|columns|all` then `python -m translator.arms` (tables in br3/out/). Inputs: br3/targets3.json, br3/gen_*.jsonl.

## Extending (for the later self-learning judge)
* Laws: add a test in verify.run_laws (a law enters only if tested).
* Focus: every CubeItem has `weight` and `tags`; pipeline.find multiplies mismatch penalty by `weight`. A learned judge can set weights per axis/tag (taste as learned focus over many exact axes) without changing the translator.
* Uncertainty: `confidence`, `votes`, `checks.memory_agree` are available per item; `Intent.extra` is free.
* Other models: any llama.cpp GGUF with the same prompt (llm.Sampler).
Known limits: single-argument functions only; inputs must be JSON values; 1.5B model claims are often wrong (see REPORT.md); the memory is public npm code the model may have seen.
