| library | functions | SCORE 1 translator (0 mismatches) | SCORE 2 typed Rust (pass) | solid | clippy clean | score 2 before new checks |
|---|---|---|---|---|---|---|
| word-wrap | 4 | 4 | 2 | 2 | 2 | 2 |
| compare-versions | 11 | 11 | 3 | 1 | 1 | 3 |
| content-type | 8 | 8 | 4 | 4 | 2 | 4 |
| range-parser | 4 | 4 | 1 | 1 | 0 | 1 |
| parse-link-header | 6 | 3 | 1 | 1 | 0 | 1 |
| querystringify | 4 | 4 | 0 | 0 | 0 | 0 |
| tinyduration | 5 | 5 | 1 | 1 | 1 | 1 |
| fast-diff | 19 | 19 | 6 | 3 | 0 | 6 |
| minimist | 4 | 4 | 1 | 0 | 1 | 1 |
| strip-json-comments | 4 | 4 | 1 | 1 | 1 | 1 |
| shell-quote | 8 | 8 | 0 | 0 | 0 | 0 |
| jsesc | 14 | 14 | 3 | 1 | 2 | 3 |
| color-diff | 10 | 10 | 6 | 5 | 2 | 6 |
| markdown-table | 4 | 4 | 1 | 1 | 1 | 1 |
| jsonpointer | 7 | 7 | 0 | 0 | 0 | 0 |
| ngeohash | 15 | 15 | 5 | 3 | 3 | 5 |
| suncalc | 28 | 27 | 22 | 13 | 13 | 22 |
| leb128 | 10 | 0 | 0 | 0 | 0 | 0 |
| kind-of | 10 | 10 | 0 | 0 | 0 | 0 |
| percentile | 6 | 6 | 4 | 1 | 1 | 4 |
| TOTAL | 181 | 167 | 61 | 38 | 30 | 61 |

SCORE 1 not passing: suncalc index.js::getTimes mismatches=10

refuted by new checks (0):


not printable reasons:
14 expression new
8 function used as a value
7 expression fn
6 type not determined
5 .length on an undetermined type
5 recursive type
4 statement try
4 type clash str vs Vec<str>
4 + on Option<num>
3 nested function (closure)
3 statement forin
3 binary in
3 type clash num vs Option<?>
2 destructuring declaration parr
2 string method toLowerCase
2 method toString on an undetermined type
2 index of Option<?>
2 type clash num vs str
2 method concat
2 call of a local value
2 type clash bool vs str
2 type clash str vs Option<num>
2 module value Array not a printable constant
1 shift on a temporary
1 type clash str vs num
1 call of unknown function compareVersions
1 rustc rejected: error[EN]: can't compare `&fN` with `fN
1 module value semver not a printable constant
1 module value Object not a printable constant
1 expression opt-chain
1 assignment to a member
1 regex method exec (flags unknown)
1 string method replace
1 .length of num
1 rustc rejected: error: denote infinite loops with `loop
1 number expected, found str
1 string method replaceAll with a regex
1 call of unknown function Boolean
1 destructuring default
1 method exec
1 module value String not a printable constant
1 method toString
1 module value Buffer not a printable constant
1 method codePointAt on an undetermined type
1 statement switch
1 function can fall off the end (undefined result)
1 number expected, found date
1 module value Error not a printable constant
1 module value Date not a printable constant
1 module value RegExp not a printable constant
1 type clash {isBuffer:?} vs bool
1 void
