#!/bin/bash
# e2e/migrate.sh <library | all>   THIN TEST HARNESS (MODEL.md section 25): it only starts the AI loop (e2e/mind.py)
# on a library and saves the report. All decisions are made inside mind.py by the policy over the concept graph.
# CPU: Idle priority children, OMP_NUM_THREADS=2, cargo -j2, one job at a time.
# Newer engines are picked up from e2e/config.json (t3 typed printer, pv2 prover) when their REPORT.md is newer than t2/p2.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export OMP_NUM_THREADS=2
cd "$HERE" || exit 1
LIB="${1:-all}"
if [ "$LIB" = "all" ]; then rm -f training/decisions.jsonl; python mind.py all; else python mind.py "$LIB"; fi
python summarize.py
echo "reports: $HERE/out/<library>/MIGRATION_REPORT.md   table: $HERE/SUMMARY.md"
