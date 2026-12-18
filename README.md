# Forma · Code

Forma is a research prototype for software engineering and behavior-preserving code migration. This repository brings together its current concept-based reasoning, project memory, intent, learning and verification components, the earlier formal migration system, and the evidence recorded during both lines of work.

The coding assistant proposes isolated Python edits and checks their observed effects. The migration system translates supported JavaScript/TypeScript behavior to Rust, replays recorded calls and attempts formal verification. The systems have separate execution paths and neither is a qualified general-purpose coding intelligence.

## Layout

| Location | Purpose |
|---|---|
| [forma/](forma/) | Current concept representation, project model, memory, reasoning, intent, evidence and coding runtime |
| [discovery/](discovery/) | Neural and hybrid learning, reasoning and experimental learners |
| [intent_core/](intent_core/) and [intent_laws/](intent_laws/) | Structured intent experiments |
| [evaluation/](evaluation/) and [studies/](studies/) | Training, independent evaluation and reproducibility |
| [examples/](examples/) | Small authored coding projects |
| [models/](models/) | Shared trained weights and metadata |
| [migration/](migration/) | Existing migration system, formal kernel, proof and replay experiments |
| [research/](research/) | Vision for software intelligence, mathematics, requirements, design and historical research |
| [results/](results/) | Recorded evaluation evidence, including unsuccessful trials |
| [tools/](tools/) | Asset verification and restoration |

## Run locally

Use Python 3.12. Install the dependencies listed in `requirements.txt`. For migration, use Node.js and the Rust toolchain on Windows. The original migration harness and compiled candidates are Windows-oriented.

The repository's small trained models are retained alongside a manifest for external and larger runtime assets. On a new checkout restore the supplied artifact bundles into the checkout before running the related feature. The bundles include third-party material with independent license conditions. See [ARTIFACTS.md](ARTIFACTS.md).

```powershell
python -m pip install -r requirements.txt
python -B tools/artifacts.py restore --bundle coding-runtime.zip
python -B tools/artifacts.py restore --bundle learning-checkpoints.zip
python -B -m forma --help
python -B -m forma --history smoke --separate pursue ./examples/ferry "Fix charge and billable."
python -B -m forma --history smoke audit
python -B -m unittest discovery.test_joint discovery.test_learning_engine
```

For code migration:

```powershell
python -B tools/artifacts.py restore --bundle migration-inputs.zip
python -B migration/run.py --verify-inputs
python -B migration/run.py percentile
```

Migration uses the originally frozen libraries and typed candidate artifacts. It checks recorded behavior instead of claiming arbitrary repository translation. See [the migration baseline](results/migration-baseline/README.md) for all 20 libraries and [the consolidation verification](VERIFICATION.md) for fresh tests.

## Research and capability

- [Architecture and chapter quality gates](research/architecture/chapters.md)
- [Current prototype documentation](PROTOTYPE.md) and [recorded results](RESULTS.md)
- [Learning and representation evidence](results/basis-stream/README.md)
- [Independent neural V1 results](results/coordinate-v1/README.md)
- [Real repository V2 results](results/general-v2/README.md)
- [Historical migration and formal verification results](results/migration-baseline/README.md)

The latest neural V1 policy performed well above random selection on its restricted choice benchmark, while the subsequent continuous-learning prototype failed to improve its final action choices. Independent issue-to-repository repair remained at zero verified repairs on V2. The coding demonstrations and the migration benchmark measure different capabilities. Their results are kept separately.

This checkout excludes the desktop overlay, standalone vision project, chess player, and their runtime state. General-purpose software perception, taste and shared representation code is retained where it supports the coding architecture. Historical research may mention the broader project vision.
