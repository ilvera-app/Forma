# Behavior-preserving migration

Run `python -B migration/run.py --verify-inputs` from the repository root to verify the recorded calls and original source for all frozen libraries. Run `python -B migration/run.py percentile` to execute one migration. The existing engine expects the Windows-oriented assets supplied in migration-inputs.zip.

The previous project used abbreviated experiment identifiers. They are preserved within this directory because the proof tooling imports and fingerprints these paths.

| Component | Purpose |
|---|---|
| e2e/ | Concept graph, policy, verification orchestration, crate generation and reports |
| worldmodel/ | Lean mathematical kernel and formal research |
| rb1/ | Frozen migration benchmark and library manifest |
| lw1/, readr/, lang2/ | Source reading, representation and JavaScript meaning |
| t2/, t3/, t4/ | Rust printing and progressively expanded typed behavior; t4 is the selected typed printer |
| cp1/, in1/ | Recorded behavior, verification gates and original-program intent checks |
| p2/, pv2/, pv3/, pv4/ | Proof methods; pv4 is the selected prover |
| pr1/ through pr5/ | Proof extensions and limitations |
| sq1/, rs1/, sx1/ | Call-sequence verification, restructuring and equivalence studies |
| Other experiment directories | Earlier implementation and evidence relevant to migration |

The historical baseline is preserved in [results/migration-baseline](../results/migration-baseline/README.md). [The latest consolidation run](../results/migration-verification/MIGRATION_REPORT.md) exercised the percentile library. It used the existing recorded inputs, typed generation artifacts and proof cache, with fresh replay and compilation. The unsupported function and historical proof limitations remain visible.
