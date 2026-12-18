# Chapter 3 · Remembering what a decision depends on

13 December 2026 · [Interactive replay](report.html) · [Frozen protocol](protocol.md) · [Measurements](summary.txt) · [Stress checks](stress.txt)

**Keep dependency tracking for managed inputs.** A page can stay identical while the reason it looks that way changes. At step 7 a preferred banner appeared with exactly the fallback's content. The tracker refreshed the page's dependencies and kept the higher-level result. After a process restart it ignored an edit to the fallback at step 8 and detected the preferred banner edit at step 9.

## What we measured

The fixture uses the Flaskr application with controlled edits, an anonymous index, three edit requests and a creation form. The tracker receives input events. It builds reverse links from observed paths, missing paths, directory listings, settings and SQL reads. A table change prompts a check of the actual query result. Pages with changed evidence render again and replace their dependencies. Only a change in HTTP status or HTML bytes propagates to the supplied groups. Editing covers the three edit forms, writing adds creation, and project adds the index.

Across 24 edits, all 120 page results and 72 group results matched a separate full render of the same application with observation capture disabled. Of 62 rechecks, 50 changed and 12 stayed equal. The remaining 58 previews were reused. Group results changed 41 times. The indexed lookup used 67 probes against 581 for scanning every observation and selected the same pages. Reopening the database preserved the requester, brief, history and prior obligations.

Three predictions in the frozen schedule were wrong. At steps 10, 20 and 24, text appended outside an inherited template block had no visible effect. The full renderer confirmed this. A separate check inside visible blocks changed the two available forms and left both missing pages alone. We retained the original schedule.

| Refresh work | Selective | Full render |
|---|---:|---:|
| 16 edits affecting fewer than five previews | 2.82 s | 5.33 s |
| 8 requiring every preview | 4.30 s | 2.72 s |
| All edits after setup | 7.12 s | 8.04 s |
| 95th percentile per edit | 586 ms | 400 ms |
| Initial setup and seed | 566 ms | 356 ms |

One development run. Selective timings include capture and checkpoint persistence. The fresh renderer produces answers only. Publication and audit are outside the refresh comparison. Memory storage grew from 188,416 to 552,960 bytes. A broad rebuild that retains dependency capture is worth testing before choosing a switching threshold.

## What broke

Removing a database trigger let an obsolete preview through [before the fix](blind-before.txt). The tracker now checks database identity, schema version, trigger definitions and generation, and locks both stores during publication. [Replaying the failure](blind-after.txt) rejected the obsolete result. A log gap forced a rebuild. A peer edit during verification invalidated pending work. An unknown input withheld all affected answers. See [additional checks](extra.md).

This establishes continuity for recorded inputs on one managed host. Changes invisible to all recording mechanisms, coordinated corruption and arbitrary external resources remain outside the guarantee. The five requests and three groups were supplied. This exercise cannot establish autonomous concept discovery, general program correctness or transfer to a new repository.

## Reproduce locally

From this directory in PowerShell, with the Chapter 2 field environment and the scale sample present, run the following to regenerate local results. Timing files will change.

```powershell
$python = '../../perception/project/field/env/Scripts/python.exe'
foreach ($script in 'oracle.py','exercise.py','stress.py','blindspot.py','audit.py','report.py') {
    & $python -B $script
    if ($LASTEXITCODE -ne 0) { throw $script }
}
```

[Tracker](tracker.py) · [Application fixture](fixture.py) · [Independent rendering](oracle.py) · [Disk audit](audit.py) · [Chapter 3](../README.md)
