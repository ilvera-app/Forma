# E2E SUMMARY: one command, 20 frozen libraries

Columns: functions found / exact (translator replays clean) / typed (typed Rust replays clean) / proven (PROVEN level) / gate pass (all rules G1-G7) / bugs found (real, in the ORIGINAL; false alarms and design choices not counted).

| library | functions | exact | typed | proven | gate pass | bugs found | refuted | not migrated | crate builds | crate tests |
|---|---|---|---|---|---|---|---|---|---|---|
| color-diff | 10 | 0 | 5 | 0 | 0 | 0 | 0 | 10 | None | - |
| compare-versions | 11 | 0 | 3 | 0 | 0 | 2 | 0 | 11 | None | - |
| content-type | 8 | 0 | 4 | 0 | 0 | 0 | 0 | 8 | None | - |
| fast-diff | 19 | 0 | 7 | 0 | 0 | 4 | 0 | 19 | None | - |
| jsesc | 14 | 0 | 3 | 0 | 0 | 1 | 0 | 14 | None | - |
| jsonpointer | 7 | 0 | 0 | 0 | 0 | 2 | 0 | 7 | None | - |
| kind-of | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | None | - |
| leb128 | 10 | 0 | 0 | 0 | 0 | 1 | 0 | 10 | None | - |
| markdown-table | 4 | 0 | 2 | 0 | 0 | 0 | 0 | 4 | None | - |
| minimist | 4 | 0 | 1 | 0 | 0 | 0 | 0 | 4 | None | - |
| ngeohash | 15 | 0 | 6 | 0 | 0 | 2 | 0 | 15 | None | - |
| parse-link-header | 6 | 0 | 1 | 0 | 0 | 0 | 0 | 6 | None | - |
| percentile | 6 | 0 | 4 | 0 | 0 | 2 | 0 | 6 | None | - |
| querystringify | 4 | 0 | 0 | 0 | 0 | 1 | 0 | 4 | None | - |
| range-parser | 4 | 0 | 1 | 0 | 0 | 0 | 0 | 4 | None | - |
| shell-quote | 8 | 0 | 0 | 0 | 0 | 1 | 0 | 8 | None | - |
| strip-json-comments | 4 | 0 | 1 | 0 | 0 | 0 | 0 | 4 | None | - |
| suncalc | 28 | 0 | 10 | 0 | 0 | 0 | 0 | 28 | None | - |
| tinyduration | 5 | 0 | 1 | 0 | 0 | 1 | 0 | 5 | None | - |
| word-wrap | 4 | 0 | 3 | 0 | 0 | 0 | 0 | 4 | None | - |
| TOTAL | 181 | 0 | 52 | 0 | 0 | 17 | 0 | 181 | | |

Policy decisions logged (training rows): 1290
