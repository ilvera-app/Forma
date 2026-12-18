# What the five-hour run measures

The goal is to find out whether learning changes the code Forma delivers. [Evaluation contract](PROTOCOL.md) · [Frozen source and data manifest](review-plan.json) · [First adaptive experiment](ADAPTIVE.md)

## Two paths through Forma

### From a project to a proposed change

1. The [project reader](../../forma/project.py) records file content hashes, Python definitions, references and dependencies. A file can be present in the manifest and still be opaque to the parser.
2. The [guided project](../../forma/horizon_project.py) combines the existing attention estimate with learned similarity between a short request and a limited sample of each file. The request travels as text features and the project remains on disk or in a file map. Only a few locations receive detailed attention.
3. [The service](../../forma/service.py) decides whether to route the case to direct repair or to [the main engineer](../../forma/engine.py). The engineer needs an actionable target and supporting evidence. It can extract some literal examples from tests or receive explicit input and output examples. A project request may stop here. Direct repair can bypass the learned proposal route.
4. [Adaptive retrieval](../../forma/adaptive.py) uses a behavioral description of the visible examples. It retrieves nearby experiences and combines known operations by searching a limited expression language. It can widen the search and examine another supplied example when candidate predictions conflict. A reserved public observation can veto the result. The algorithm cannot independently obtain a missing requirement from its author.
5. The [learned policy](../../forma/horizon_policy.py) changes the operation prior and candidate ranking. It combines predicted survival, semantic similarity, behavior alignment and cost with earlier scores. The [integration layer](../../forma/adaptive_engine.py) admits only proposals the project engine can represent. The original options remain in competition. The original judge and guard checks still control the preview.
6. Forma writes an inspectable proposal, journal and evidence. These runs never apply changes to the user's repositories. A passed finite replay supports the tested behavior. It gives no universal correctness guarantee.

### From the training corpus to the policy

The [model](../../forma/horizon_model.py) uses hashed words, adjacent word pairs and Python syntax features. Text, code, operation and execution encoders share learned parameters. Its 128-dimensional representation supports comparison, operation prediction and judging candidate behavior. It does not decode arbitrary code token by token.

* The [corpus](data.json) contains 382,252 training routines and 557,830 training operation sites from the Python portion of [CodeSearchNet](https://github.com/github/CodeSearchNet). The held-out split excludes identical parsed bodies and named repositories shared with the training split. This cannot exclude all forks or similar implementations. The source of a routine can carry a useful name. The retrieval test explicitly measures both lexical and learned matches.
* [Path training](paths.json) pairs 15,085 requests with file names from different repositories. This gives supervision about likely locations, without teaching the full edit.
* The [teacher](../../studies/horizon_teacher.py) uses constructed programs and archived examples. It generates proposals on visible observations and checks additional observations for training labels. The student learns which operations to favor and which candidates are likely to survive. Generated label sets and the same programs recur. An [execution bridge](bridge.json) connects 10,962 behavior descriptions with 2,143 distinct training functions.
* The [training code](../../studies/horizon_long.py) starts fresh. It combines contrastive learning, syntax classification, path alignment and candidate judgments. Its four phases occupy 34%, 30%, 22% and 14% of the budget. The last two replay difficult examples and the last reduces input noise. A reused sample counts as another exposure. This is offline learning with fixed sources and objectives.
* The best checkpoint maximizes a fixed validation composite. Retrieval top ten and top one get weights 0.28 and 0.12, operation top one and top four get 0.25 and 0.10, path top five gets 0.10, and one minus the candidate Brier score gets 0.15. An exact tie retains the earlier checkpoint. The score selects a candidate. It cannot certify editing ability.
* A separate [bounded index](../../forma/horizon_catalog.py) retrieves rare shared terms and expands to nearby clusters of learned code embeddings. A logistic ranker learns how to combine evidence on 6,000 validation queries outside the checkpoint retrieval subset. It scores only the candidate union. The index must first read and encode the entire bank. Query timings exclude that initial build. Full-catalog comparisons are included for reference.

## How to read the evaluation

| Question | What the predictor receives | What counts |
|---|---|---|
| Can it retrieve a procedure? | Documentation, then a bank of 20,278 code entries | Rank of the original pairing. Other solutions could be acceptable. |
| Does prose affect an operation? | A syntactic family and surrounding features at 29,337 sites | Original operation at rank one, with missing and mismatched descriptions as controls |
| Can it complete a marked operation? | A real routine, known hole and public calls | Original operation and independent behavior reported separately |
| Can it locate and combine edits? | A routine with one or two synthetic substitutions and public calls. No position or count supplied | Restored behavior, including the damaged-code control. Some changes leave measured behavior intact. |
| Can it write the routine? | Name, description and public calls, plus a signature for the application | Public and withheld calls plus generated contrasts where an executable oracle exists |
| Can it work in a release? | A reconstructed Python tree with one body replaced by an identity operation, tests and docstrings removed, public assertions inserted | Single-target patch applies to that tree and its resulting isolated routine passes all extracted examples |
| Can it work from a real issue? | Developer request and Python files from its historical base revision | File ranking is distinct from an edit. Resolution requires the project's own independent regression evidence. |

The marked, unmarked, creation and package tracks reuse some routines under different conditions. Never add their denominators to claim a larger independent set. The 89 developer-example contracts come from 185 extracted tasks, of which 96 lacked the required three calls. Literal assertion and doctest extraction can misinterpret an example. The extra generated calls exercise isolated Python functions under a bounded guest runtime. The guest excludes many imports, side effects, native dependencies and other behavior.

The historical issues come from the [SWE-bench archive](https://huggingface.co/datasets/SWE-bench/SWE-bench/blob/main/README.md). The [request inventory](requests.json) excludes previously scored cases, unavailable snapshots, duplicate requests and out-of-scope material. This is a local reassessment on previously available material. The [official evaluation](https://github.com/SWE-bench/SWE-bench/blob/main/docs/faq.md) uses project-specific environments. The local runs cannot supply those results.

## Reproduction and boundaries

Run from the Forma folder. The original model and its default workflow are preserved. For a fresh repeat, use a separate results directory and run identity. Existing result records are sealed against accidental replacement.

```powershell
python -B -m studies.final_review
python -B -m studies.horizon_freeze audit
python -B -m forma.horizon examples/ferry "Fix billable and charge to calculate the correct cost." --weights state/horizon/models/five-hours/best.npz
```

The first command verifies the saved model, primary response hashes, supplemental studies and local report references. The second audits repository and example overlap. The third creates an isolated preview. These commands do not start a new training run.

The recorded long run used `python -B -u -m studies.horizon_long 18000 five-hours 3 600`. The suite ran through `studies.horizon_suite`. The frozen implementation checks the original filenames and digests. Reproduction from scratch requires the local data, the full Forma workspace and a fresh destination. The training budget is time-based, so different hardware or competing activity will change the number of updates. The checkpoint series includes initialization, a first checkpoint after three minutes, subsequent ten-minute intervals and the final state.

The [unmarked diagnostic](../../forma/horizon_repair.py) is separately available for isolated routines. It takes a source file, function name, request and JSON example file. An example file is an array of pairs such as `[[[1,2],3],[[3,4],7],[[0,5],5]]`. The catalog, single-routine diagnostic, masked-operation experiments and project engine have distinct entry points. Success in a diagnostic does not mean the project engine invokes it autonomously.

### Try a two-edit repair

This [small demonstration](../../build/horizon/diagnosis-demo/quote.py) is separate from the benchmark. The input function adds quantity to unit cost and subtracts a fee. The [five public examples](../../build/horizon/diagnosis-demo/calls.json) supply the intended behavior. Neither fault is marked.

```powershell
python -B -m forma.horizon_repair build/horizon/diagnosis-demo/quote.py quote "Compute the order total with a flat fee." build/horizon/diagnosis-demo/calls.json --weights state/horizon/models/five-hours/best.npz
```

The [recorded result](../../build/horizon/diagnosis-demo/result.json) evaluated 36 candidates and returned `unit_cost * quantity + fee`. The [extra replay](../../build/horizon/diagnosis-demo/replay.json) checked all combinations of costs and quantities from 0 through 31 and fees from 0 through 7, excluding the five public examples. The input calculation matched 15 of 8,187 cases. The new one matched all 8,187. This is a finite arithmetic check with a known specification.

These experiments do not train visual judgment, human preferences, creative identity, autonomous goals, general hardware simulation or unrestricted recursive learning. They use the existing program search, memory, constraints and verification systems where those paths are actually invoked.
