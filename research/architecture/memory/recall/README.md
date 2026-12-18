# Chapter 3 · Can a past experience help in a different program?

13 December 2026 · [Frozen test](protocol.md) · [Raw audit](audit.txt) · [Chapter requirements](../contract.md)

**Decision** — Keep the episode, the possible field mappings and the evidence for each as separate records. A recalled explanation can suggest a check. It cannot grant an approval.

We wrote two small fixtures. A [Python and SQLite invoice ledger](ledger.py) reconciles batches. A [JavaScript telemetry service](stream.cjs) updates a running total as events arrive. One ignores a repeated account after the first invoice. The other can ignore a repeated device after its first reading. A new process searched the saved results for matching behavior, with no access in the search function to target labels or column order.

## Results

The [predeclared threshold](protocol.md) passed. There are eight known behaviors in six orders each, four absent behaviors in those orders and two missing-data controls in those orders. These are repeated measurements of a few behaviors. Treat them as a development exercise.

| Method | Correct of 48 known | Wrong on known | Withheld on known | Suggested on 24 absent | Suggested on 12 incomplete |
|---|---:|---:|---:|---:|---:|
| Token TF-IDF | 6 | 42 | 0 | 0 | 12 |
| Behavior with fixed fields | 9 | 0 | 39 | 2 | 1 |
| Search all six mappings | 42 | 0 | 6 | 12 | 6 |
| Search then require fresh agreement | 42 | 0 | 6 | 0 | 0 |

Only the last row gives final decisions. The text control uses source SQL plus policy name and target reducer code. Names deliberately mislead, so the comparison says little about a strong coding model. Fixed fields and full search see identical discovery outputs. All 42 accepted cases also recovered the correct field order.

### A false memory caught in time

Case 7 matched the first-invoice rule on all 32 discovery batches. In the first longer batch the devices were 1, 4, 2, 2, 1, 3, 2, 4, 4. Their readings were 3, 4, 1, 3, 1, 2, 3, 3, 3. First readings sum to 10. The service switched to counting every reading after event six and returned 23. The contradiction survived a restart. Twelve such proposals failed the longer checks. The length change was supplied by us. Forma did not invent this test.

### When the answer is clearer than its explanation

All six abstentions were ordinary sums. Only the amount affects the result. Swapping the two unused fields makes no observable difference. Both mappings point to the same episode. The frozen rule required a unique mapping so the score stays 42. A future reader should be able to display that shared episode while marking the field roles unknown. Any action depending on those roles must wait for more evidence.

## How to inspect and reproduce

[Seed](seed.py) persists 8 × 6 × 32 observed totals, SQL and inputs through the existing [Memory store](../store.py). [Retrieval](recall.py) writes [proposals](locked.json) before [verification](verify.py) generates the disjoint longer batches. [Audit](audit.py) reopens both snapshots, repeats source queries, checks labels and field order, inspects contradictions and temporarily drops a blob to check refusal. The key is available to the fixture and grader on the same host. This is procedural separation, no sealed evaluator.

One run measured 76 ms to build the source store, 4.12 ms to reopen and load, and 8.35 / 11.9 / 30.5 microseconds for median / p95 / maximum in-memory matching. Verification took 152 ms for the full set including starting Node and running target batches and candidate SQL. These timings exclude producing initial target observations, grading and final persistence. Storage grew from 45,056 to 90,112 bytes.

Replay from this folder in PowerShell with Python 3.12 and Node 24. The saved run stays intact.

```powershell
$replay = New-Item -ItemType Directory -Path ("replay-" + [guid]::NewGuid())
Copy-Item *.py,stream.cjs,protocol.md,protocol.sha256,../store.py -Destination $replay.FullName
Push-Location $replay.FullName
try {
    foreach ($stage in 'seed','recall','verify','audit') {
        python -B "$stage.py"
        if ($LASTEXITCODE -ne 0) { throw $stage }
    }
} finally { Pop-Location }
```

The test supplies three comparable fields, aligned inputs, reset boundaries, integer totals and the search space. Exact agreement on sampled inputs cannot establish a common cause. No training occurred. The next review should distinguish what the memory can preserve from what later chapters must learn to discover.
