# E2E SUMMARY: one command, 20 frozen libraries

Columns: functions found / exact (translator replays clean) / typed (typed Rust replays clean) / proven (PROVEN level) / gate pass (all rules G1-G7) / bugs found (real, in the ORIGINAL; false alarms and design choices not counted).

| library | functions | exact | typed | proven | gate pass | bugs found | refuted | not migrated | crate builds | crate tests |
|---|---|---|---|---|---|---|---|---|---|---|
| color-diff | 10 | 8 | 7 | 6 | 4 | 0 | 2 | 2 | True | 3 ok 0 fail |
| compare-versions | 11 | 9 | 6 | 6 | 8 | 2 | 0 | 0 | True | 3 ok 0 fail |
| content-type | 8 | 7 | 5 | 2 | 5 | 0 | 0 | 0 | True | 2 ok 0 fail |
| fast-diff | 19 | 19 | 9 | 5 | 11 | 4 | 0 | 0 | True | 7 ok 0 fail |
| jsesc | 14 | 11 | 4 | 4 | 10 | 1 | 0 | 0 | True | 4 ok 0 fail |
| jsonpointer | 7 | 7 | 2 | 2 | 6 | 2 | 0 | 0 | True | - |
| kind-of | 10 | 9 | 0 | 0 | 7 | 0 | 1 | 1 | True | - |
| leb128 | 10 | 0 | 0 | 0 | 0 | 1 | 0 | 10 | True | - |
| markdown-table | 4 | 3 | 3 | 3 | 3 | 0 | 0 | 0 | True | 2 ok 0 fail |
| minimist | 4 | 3 | 1 | 1 | 3 | 0 | 1 | 1 | True | 1 ok 0 fail |
| ngeohash | 15 | 14 | 14 | 3 | 10 | 2 | 0 | 0 | True | 4 ok 0 fail |
| parse-link-header | 6 | 3 | 1 | 1 | 2 | 0 | 0 | 3 | True | - |
| percentile | 6 | 5 | 5 | 5 | 5 | 2 | 0 | 0 | True | 3 ok 0 fail |
| querystringify | 4 | 2 | 2 | 2 | 3 | 1 | 1 | 1 | True | - |
| range-parser | 4 | 4 | 3 | 0 | 3 | 0 | 0 | 0 | True | 1 ok 0 fail |
| shell-quote | 8 | 4 | 1 | 1 | 4 | 1 | 1 | 1 | True | 1 ok 0 fail |
| strip-json-comments | 4 | 4 | 3 | 2 | 2 | 0 | 0 | 0 | True | 3 ok 0 fail |
| suncalc | 28 | 14 | 26 | 22 | 19 | 0 | 0 | 0 | True | 10 ok 0 fail |
| tinyduration | 5 | 3 | 4 | 2 | 4 | 1 | 0 | 0 | True | 1 ok 0 fail |
| word-wrap | 4 | 4 | 3 | 2 | 4 | 0 | 0 | 0 | True | 3 ok 0 fail |
| TOTAL | 181 | 133 | 99 | 69 | 113 | 17 | 6 | 19 | | |

Policy decisions logged (training rows): 1816
