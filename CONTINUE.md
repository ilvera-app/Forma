# Prompt for the next Forma development session

You are continuing development of **Forma**, a research prototype for concept-based software engineering and behavior-preserving code migration. The existing code and research are available at [github.com/ilvera-app/Forma](https://github.com/ilvera-app/Forma). Read the relevant implementation and actual evaluation records before making architectural decisions.

## Our goal now

Specialize Forma to migrate a large, legacy OpenText Gupta Team Developer (formerly Centura / SQLWindows) application written in SAL to maintainable C# on .NET.

The original application's structure may be poor, with business rules, database calls, global variables and UI event handlers intertwined. We want a clean, idiomatic, maintainable .NET architecture, while preserving all required externally observable behavior. Exact behavior, including unusual legacy semantics, must be established through evidence. Identify existing bugs separately and only change their behavior when explicitly requested.

The objective is **100% verified functional equivalence over the agreed scope and high-quality C# code**. Prove equivalence over declared input domains wherever possible. Use differential execution for behavior that requires a real application, database, UI, operating system or external dependency. Record unsupported and unverified behavior explicitly. Passing finite tests is insufficient to claim universal equivalence.

We only need intelligence relevant to SAL, C#, .NET and software migration. Retain the previous architecture's memory, learning, intent, reasoning, taste, attention and other mechanisms when they measurably improve this objective. Do not spend time expanding unrelated capabilities.

## What exists already

The previous session consolidated and published the relevant Forma code, mathematical research, migration implementation and benchmark evidence. Two main execution paths exist.

### Current coding intelligence

- `forma/` contains the concept representation, project graph, intent hypotheses, evidence and verification, persistent project memory, reasoning, planning and isolated code-change preview. Important entry points include `forma/engine.py`, `forma/concepts.py`, `forma/project.py`, `forma/history.py`, `forma/world.py`, `forma/targets.py` and `forma/__main__.py`.
- `discovery/` contains trainable neural and hybrid reasoning components, representation discovery, continual learning, procedure and relationship learning. The latest restricted-choice neural baseline is exposed through `discovery/continual_policy.py`.
- `models/` holds small learned weights and metadata. `evaluation/` and `studies/` contain benchmark contracts, training and grading methods.
- `research/architecture/` preserves the foundational representation, project-memory and evidence mechanisms that the current implementation imports.

The existing coding engine proposes changes in an isolated preview, executes supported behavior using independently checked code, records uncertainty and counterexamples, and persists the history. Many experimental learners operate separately. A component's presence in the repository does not establish that it is integrated into the default runtime.

### Existing migration intelligence

`migration/` preserves the earlier JavaScript/TypeScript-to-Rust migration system. Its core pattern is highly relevant to the SAL-to-C# objective:

1. Read source into an explicit representation of behavior and relationships.
2. Organize functions, dependencies, intent and candidate transformations in a project concept graph.
3. Generate typed or compatibility-preserving target code.
4. Record original execution and replay the same inputs against candidate implementations.
5. Attempt formal equivalence proofs, and distinguish proven, bounded, tested, refuted and unknown results.
6. Preserve evidence and candidate outcomes so they can be reused or challenged.
7. Assemble a target project, compile, run tests and produce a report showing remaining failures.

Key locations are `migration/e2e/mind.py` (migration loop), `migration/lw1/` (source representation), `migration/cp1/` (recording, replay and quality gates), `migration/t2/` through `migration/t4/` (target emission), `migration/pv4/` (SMT-based verification), and `migration/worldmodel/` (Lean formal kernel and proofs). `migration/run.py` is the relocated entry point.

The selected migration engines are t4 for typed output, t2 for translation and pv4 for proofs. The existing policy and proofs are specialized to their supported languages and semantics. Adapt the reusable architecture and independently establish SAL and C# semantics.

### What the actual evidence says

- Earlier migration benchmark: 181 functions from 20 npm libraries. 133 had successful dynamic behavior replay, 99 had a successful typed form, 69 received a formal proof verdict and 113 passed the quality gates. These are historical JavaScript/Rust results, not SAL coverage.
- In the consolidated checkout, all 20 recorded-source locks passed across 124,171 calls. A fresh migration of the percentile library produced a working Rust crate, five successful typed replays, and three passing Rust tests. Separate fresh proof calls returned four PROVEN verdicts and one timeout; 1,200 additional differential calls had zero differences.
- The coding runtime passed its two-file demonstration and history audit from a fresh extracted Git checkout with the runtime assets restored. Eighteen joint-reasoning and learning tests passed.
- Independent neural V1 choice accuracy was 47.61%. An older hybrid approach scored 79.61% on its original V1 panel. Neither measures full coding ability. Independent V2 repository repairs remained at zero, and prolonged general self-training did not produce reliable end-to-end improvements. Do not use the synthetic scores as evidence of migration readiness.

Start with `README.md`, `VERIFICATION.md`, `migration/README.md`, `results/migration-baseline/README.md`, `RESULTS.md`, and the relevant code. The fuller architecture and quality requirements are in `research/architecture/chapters.md`.

## Direction for the new specialization

Build a narrowly focused SAL and .NET world model within Forma. The original Centura application will serve as the reference for behavior. Use the existing exact representation, verification, persistent evidence and learning techniques where they apply.

The proposed process:

1. Inventory source files, libraries, language constructs, forms, event handlers, database connections, report definitions, native DLLs and dependencies. Establish the exact Centura version, target .NET version/UI stack and original application execution environment.
2. Build or adapt a SAL parser and semantic representation. Learn the relevant language and runtime behavior from legitimate documentation, executable examples, compiler observations and verified experiments. Represent data values, control flow, call/receive parameters, global and object state, UI messages, SQL binding and transactions accurately.
3. Build the equivalent C# semantic representation. Generate C# from the concepts and verified transformation rules. Where the source semantics differ, introduce well-tested compatibility abstractions until an equivalent native .NET implementation has been established.
4. Execute the legacy and migrated implementations on equivalent inputs and isolated copies of the same state. Compare results, exceptions, database changes, transaction behavior, ordered events, reports and workflow outputs. Save counterexamples with provenance and update the learned transformation model.
5. Apply formal verification and property-based/differential testing wherever the semantics permit. Treat unexpected differences, missing observations and proof timeouts as unresolved. Keep coverage and correctness as separate metrics.
6. Improve C# architecture through small verified restructurings. Prefer clear domain, application, infrastructure and presentation boundaries where they fit the actual project. Learn shared abstractions across functions and modules. Judge code quality by readability, tests, coupling, duplication, maintainability and measured behavior. Avoid creating needless abstractions or copying chaotic legacy structure permanently.
7. Continuously evaluate new learning against frozen baselines. Separate training feedback from independent tests. Compare learned approaches with simple deterministic rules and equal-compute controls. Keep the successful knowledge and optimizer state across restarts, while rejecting regressions. Use held-out modules and workflows to prove transfer.

Start by establishing a working vertical slice on a representative, difficult module with SAL behavior and real dependencies. Migrate it, verify it, restructure it and test whether learned transformations help on a different module. Only after that succeeds should the system expand across the whole application. Define measurable quality and scope before running experiments; do not lower standards to close a checkpoint.

## Existing commercial reference

We investigated Ice Tea Group's Ice Porter and PPJ Framework. They demonstrate that automated SAL-to-C# migration is viable. The approach uses a source converter and a C# compatibility library, followed by manual remediation and functional testing. No independent accuracy percentage or publicly downloadable converter trial was established.

Use the public documentation to understand important semantic gaps and evaluation cases, without copying proprietary implementations:

- [Migration architecture and documentation](https://docs.iceteagroup.com/)
- [Known migration issues and workarounds](https://docs.iceteagroup.com/general/ported-application/issues-and-workarounds/)
- [SAL migration concepts](https://docs.iceteagroup.com/migration/gupta-to-wisej.net/sal-migration-first-steps/)
- [SQL support and binding behavior](https://docs.iceteagroup.com/general/framework/sql-support/)

Particularly test dynamic SAL expressions, nullable values, numeric and Boolean conversions, receive parameters, implicit window context, localized formats, SQL failure handling, COM/native interop and UI event lifecycles. These are documented places where a translation can compile yet behave differently.

## Moving to another computer

The GitHub repository contains source, research, benchmark reports and small models. Three larger content-addressed asset bundles were kept locally because they contain weights, external dependencies and recorded benchmark inputs. They are **not included in the public Git repository**:

- `coding-runtime.zip`
- `learning-checkpoints.zip`
- `migration-inputs.zip`

Copy them from the previous checkout's ignored `artifacts/` directory onto the new computer if the existing runtime or benchmarks are needed. Follow `ARTIFACTS.md` and `README.md`; `python -B tools/artifacts.py restore` verifies and restores the bundles. If they are unavailable, identify which exact assets are required and recover only those from legitimate sources or regenerate them. Do not silently substitute different weights or evidence.

The legacy application source, target stack, database and runnable Centura environment still need to be supplied or located. Keep proprietary company code, real customer data, credentials and execution traces out of the public Forma repository. Use a separate private project for the actual migration. No actual SAL-to-C# migration has been implemented or qualified yet.

## How to collaborate with me

Be critical and grounded. Discuss architecture when decisions affect the goal, but proceed autonomously on reversible implementation and verification tasks. Prefer meaningful end-to-end results over isolated small gains. Learn reusable concepts from consequences instead of encoding answers to individual test tasks. Deterministic parsing, language semantics, execution adapters and verification are legitimate foundations; measure any claimed learned intelligence separately.

Keep updates concise and report both successful and failing cases, performance, coverage and retained behavior. Our current direction is focused SAL-to-C# migration, with equivalent behavior and excellent code structure as the primary outcomes.
