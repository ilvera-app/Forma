| library | functions | T2 typed-pass | T2 solid | T2 clippy clean | T3 typed-pass | T3 solid | T3 clippy clean (and rustfmt) | T3 typed-pass with new checks | T3 CP1 GATE pass |
|---|---|---|---|---|---|---|---|---|---|
| word-wrap | 4 | 2 | 2 | 2 | 3 | 3 | 3 | 3 | 3 |
| compare-versions | 11 | 3 | 1 | 1 | 4 | 1 | 4 | 4 | 4 |
| content-type | 8 | 4 | 4 | 2 | 5 | 5 | 5 | 5 | 5 |
| range-parser | 4 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| parse-link-header | 6 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 0 |
| querystringify | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tinyduration | 5 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| fast-diff | 19 | 6 | 3 | 0 | 7 | 4 | 7 | 7 | 7 |
| minimist | 4 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 1 |
| strip-json-comments | 4 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| shell-quote | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| jsesc | 14 | 3 | 1 | 2 | 3 | 1 | 3 | 3 | 3 |
| color-diff | 10 | 6 | 5 | 2 | 6 | 5 | 6 | 6 | 6 |
| markdown-table | 4 | 1 | 1 | 1 | 2 | 1 | 2 | 2 | 2 |
| jsonpointer | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ngeohash | 15 | 5 | 3 | 3 | 8 | 4 | 8 | 8 | 7 |
| suncalc | 28 | 22 | 13 | 13 | 22 | 13 | 22 | 22 | 13 |
| leb128 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| kind-of | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| percentile | 6 | 4 | 1 | 1 | 5 | 1 | 5 | 5 | 5 |
| TOTAL | 181 | 61 | 38 | 30 | 70 | 42 | 70 | 70 | 58 |

T3 not-printable reasons:
12 expression new
7 function used as a value
6 number expected, found str
5 recursive type
5 statement try
5 type not determined
4 type clash str vs Vec<str>
3 type clash str vs num
3 .length on an undetermined type
3 assignment to a member
3 statement forin
3 binary in
3 type clash num vs Option<?>
2 method toString on an undetermined type
2 index of Option<?>
2 type clash num vs str
2 method concat
2 call of a local value
2 type clash bool vs str
2 type clash str vs Option<num>
2 module value Array not a printable constant
1 shift on a temporary
1 call of unknown function compareVersions
1 module value semver not a printable constant
1 string method split

Not pass but printed: color-diff/rgbToXyz (TYPED-MISMATCH)
New checks refuted: 
