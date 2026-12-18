| library | functions | T3 typed-pass | T3 solid | T3 clean | T3 GATE | T4 typed-pass | T4 solid | T4 clippy+rustfmt clean | T4 typed-pass with new checks | T4 GATE |
|---|---|---|---|---|---|---|---|---|---|---|
| word-wrap | 4 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| compare-versions | 11 | 4 | 1 | 4 | 4 | 5 | 1 | 5 | 5 | 5 |
| content-type | 8 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| range-parser | 4 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| parse-link-header | 6 | 1 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 0 |
| querystringify | 4 | 0 | 0 | 0 | 0 | 2 | 1 | 2 | 2 | 2 |
| tinyduration | 5 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| fast-diff | 19 | 7 | 4 | 7 | 7 | 9 | 5 | 9 | 9 | 9 |
| minimist | 4 | 1 | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 1 |
| strip-json-comments | 4 | 1 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 0 |
| shell-quote | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| jsesc | 14 | 3 | 1 | 3 | 3 | 3 | 1 | 3 | 3 | 3 |
| color-diff | 10 | 6 | 5 | 6 | 6 | 7 | 5 | 7 | 7 | 7 |
| markdown-table | 4 | 2 | 1 | 2 | 2 | 2 | 1 | 2 | 2 | 2 |
| jsonpointer | 7 | 0 | 0 | 0 | 0 | 2 | 1 | 2 | 2 | 2 |
| ngeohash | 15 | 8 | 4 | 8 | 7 | 10 | 4 | 10 | 10 | 9 |
| suncalc | 28 | 22 | 13 | 22 | 13 | 23 | 14 | 22 | 23 | 13 |
| leb128 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| kind-of | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| percentile | 6 | 5 | 1 | 5 | 5 | 5 | 1 | 5 | 5 | 5 |
| TOTAL | 181 | 70 | 42 | 70 | 58 | 82 | 47 | 81 | 82 | 69 |

T4 not-printable reasons:
14 expression new
6 type not determined
5 recursive type
4 function used as a value
4 type clash str vs Vec<str>
3 .length on an undetermined type
3 assignment to a member
3 statement forin
3 type clash date vs num
2 type clash str vs Uni<num|str>
2 index of Option<Vec<Option<str>>>
2 method toString on an undetermined type
2 number expected, found str
2 method concat
2 call of a local value
2 type clash str vs Option<num>
2 module value Array not a printable constant
1 result holds a regex match array (it also carries index, inp
1 call of unknown function compareVersions
1 module value semver not a printable constant
1 string method split
1 module value Object not a printable constant
1 expression opt-chain
1 regex method exec (flags unknown)
1 string method replace
1 regex method exec (stateful regex)
1 .length of num
1 index of Option<?>
1 method splice
1 string method replaceAll with a regex

Not pass but printed: color-diff/rgbToXyz (TYPED-MISMATCH)
Passed in T3, not in T4: none
New typed-pass in T4: compare-versions/tryParse, range-parser/parse, querystringify/decode, querystringify/encode, fast-diff/remove_empty_tuples, fast-diff/make_edit_splice, color-diff/normalize, jsonpointer/escapeReplacer, jsonpointer/untilde, ngeohash/decode_bbox, ngeohash/decode, suncalc/getSetJ
New checks refuted: 
