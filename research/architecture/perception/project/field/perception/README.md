# What must remain true before reusing a preview?

13 December 2026 · Chapter 2 observation and action

[Initial protocol](protocol.md) · [First failures](first-results.txt) · [Final trace](traces.json) · [Final comparison](results.txt) · [Replay results](recheck.txt) · [External checks](external.txt)

**Decision.** Store the observation that justified the result. For a file that may mean its absence. For a query it can mean the complete ordered result, even when empty. For an external condition with no reliable version, preserve uncertainty and withhold the effect.

## The failure that mattered

A template asked for the first available file from a list. It used alt.html because banner.html did not exist. Adding banner.html changed the output without changing any file loaded successfully. On Windows the loader called a native file test that bypassed the original stat hook. We recorded path checks explicitly, including failed candidates. The repaired trace now contains the missing path. The same principle caught a new post on an empty page and a previously unmatched database join that became visible.

The first monitor also missed an external module value. The next revision rejected unknown imports but initially rejected Jinja itself. Adding the pinned engine to the trusted runtime restored normal cases. Two [further failures](external-before.txt) came from ordinary ambient environment and filesystem reads. The revised boundary flags the tested accesses rather than recording private contents.

## Results

The [recorder](observe.py) receives the route and a controlled project snapshot. It watches project file access, path tests, directory listings, imports, managed environment reads and SQL. It receives no per-case dependency list. The [evaluator](run.py) executes the real Flaskr routes with a test client. It compares the approved HTTP status and response bytes to a fresh render without the recorder.

| Rule on 26 managed mutations | Stale previews saved out of 16 | Unchanged previews unnecessarily held out of 10 |
|---|---:|---:|
| Target post alone on the edit route | 14 | 1 |
| Target plus previously opened files | 11 | 2 |
| Any managed change | 0 | 10 |
| Captured observations | 0 | 3 |
| Observations plus guarded rerender | 0 | 0 |

The three extra holds were a selected field absent from the display, a template comment and an unused plugin name. The [follow-up](recheck.py) rerenders a disputed preview. Only an identical status and body with a still-current full managed snapshot can clear the hold. A different result requires a new decision. An unknown input remains unknown. In three separate races, a database, configuration or template change after rerender caused a retry. A second SQLite connection was also blocked while the check and preview insert shared the write lock.

Across the original 28 cases, eight [follow-up cases](follow.md) and two [external probes](external.py), 22 changed managed previews were stopped, 11 unchanged previews were accepted and five unversioned cases were withheld. The five involved an explicitly unversioned service, an opaque module value, time, an ambient setting and an external path. These are development cases including reruns after fixes. They cannot estimate a general failure rate.

## Limits and handoff

The effect is insertion of approved HTML into a local preview table. Project inputs are staged into the same SQLite database as the rows and output. The renderer materializes an isolated copy for each request. This permits a single locked publication check. It does not make arbitrary filesystem, browser or remote actions atomic. For example, changing CSS can change the appearance while leaving the HTML identical.

Humans supplied the observation hooks, supported package list, simulated external channels, fixtures, managed scope and equivalence test. The recorder is a prototype for a trusted single-process runtime. Its import checks and stack inspection are not complete mediation. Native libraries, metadata, nondeterministic SQL, aliases, background threads and side effects can bypass these assumptions. Rechecking current content does not prove uninterrupted history. A rerender only occurs when the recorder has already noticed a reason to doubt the old output. An invisible dependency can still escape. No learned discovery or universal completeness claim is warranted.

For Chapter 3 persist versioned reads and negative observations with their scope, originating artifact, request and approved effect. Index which decisions depend on each observation. On restart replay only eligible deterministic checks. Reconstruct or withhold when coverage is uncertain. Compare against full rerender on projects outside this development set, including changing query membership and paths that become valid.

Run run.py, recheck.py and external.py --check from this directory with the [field environment](../README.md) and Python's -B flag. The initial and follow-up checks use the pinned source manifest. The first script regenerates traces.json. The reports preserve console output. No upstream edits are required.
