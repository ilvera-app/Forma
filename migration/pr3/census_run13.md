# PR3 census of the 124 not-PROVEN functions (from e2e run13 graph.json files)

by stage: {'typing': 99, 'prover': 25} 

| stage | reason | lib | function | level | file |
|---|---|---|---|---|---|
| prover | UNKNOWN None | percentile | validateInput | TESTED | lib/index.js |
| prover | UNKNOWN solver: timeout on 1 of 1 goals | ngeohash | decode_int | TESTED | main.js |
| prover | UNKNOWN solver: timeout on 1 of 38 goals | content-type | isTypeValid | TESTED | dist/index.js |
| prover | UNKNOWN solver: timeout on 17 of 17 goals | range-parser | parsePos | TESTED | dist/index.js |
| prover | UNKNOWN timeout | content-type | parameterValue | TESTED | dist/index.js |
| prover | UNKNOWN timeout | content-type | unescapeQuotedPairs | TESTED | dist/index.js |
| prover | UNKNOWN timeout | fast-diff | diff_commonPrefix | TESTED | diff.js |
| prover | UNKNOWN timeout | fast-diff | diff_commonSuffix | TESTED | diff.js |
| prover | UNKNOWN timeout | ngeohash | decode_bbox_int | TESTED | main.js |
| prover | UNKNOWN timeout | ngeohash | encode_int | TESTED | main.js |
| prover | UNKNOWN timeout | ngeohash | neighbor_int | TESTED | main.js |
| prover | UNKNOWN unsupported: closure | jsonpointer | untilde | TESTED | jsonpointer.js |
| prover | UNKNOWN unsupported: rust atom [ | ngeohash | bboxes_int | TESTED | main.js |
| prover | UNKNOWN unsupported: rust parse: expected ) got ('op', ',') | ngeohash | decode | TESTED | main.js |
| prover | UNKNOWN unsupported: rust parse: expected ) got ('op', ',') | ngeohash | decode_bbox | TESTED | main.js |
| prover | UNKNOWN unsupported: string method split | word-wrap | trimTabAndSpaces | TESTED | index.js |
| prover | UNKNOWN unsupported: time limit | fast-diff | diff_commonOverlap_ | TESTED | diff.js |
| prover | UNKNOWN unsupported: time limit | suncalc | getSetJ | TESTED | index.js |
| prover | UNKNOWN unsupported: time limit | suncalc | refineMoonCross | TESTED | index.js |
| prover | UNKNOWN unsupported: type Nul<Vec<Option<Tup<num,str>>>> | fast-diff | make_edit_splice | TESTED | diff.js |
| prover | UNKNOWN unsupported: type Nul<str> | querystringify | decode | TESTED | index.js |
| prover | UNKNOWN unsupported: type Nul<str> | querystringify | encode | TESTED | index.js |
| prover | UNKNOWN unsupported: type Vec<Tup<num,str>> | fast-diff | remove_empty_tuples | TESTED | diff.js |
| prover | UNKNOWN unsupported: type ['num', 'str'] -> {code:num,type:str,ranges:Vec<{start:num,end | range-parser | parse | TESTED | dist/index.js |
| prover | UNKNOWN unsupported: type {R:OptIn<num>,G:Option<num>,B:Option<num>,A:Option<num>,r:OptI | color-diff | normalize | TESTED | lib/convert.js |
| typing | .length of num | fast-diff | diff_compute_ | TESTED | diff.js |
| typing | .length on an undetermined type | fast-diff | diff_cleanupSemanticLossless | TESTED | diff.js |
| typing | .length on an undetermined type | fast-diff | diff_halfMatch_ | TESTED | diff.js |
| typing | .length on an undetermined type | range-parser | format | TESTED | dist/index.js |
| typing | TYPED-MISMATCH | color-diff | rgbToXyz | REFUTED | lib/convert.js |
| typing | assignment to a member | parse-link-header | createObjects | TESTED | index.js |
| typing | assignment to a member | parse-link-header | intoRels | NONE | index.js |
| typing | assignment to a member | range-parser | combineRanges | TESTED | dist/index.js |
| typing | assignment to outer variable oldIndent | jsesc | jsesc | UNRESOLVED | jsesc.js |
| typing | call of a local value | jsesc | forEach | TESTED | jsesc.js |
| typing | call of a local value | shell-quote | getVar | UNRESOLVED | parse.js |
| typing | call of unknown function Boolean | strip-json-comments | isEscaped | TESTED | index.js |
| typing | call of unknown function compareVersions | compare-versions | compare | TESTED | lib/esm/compare.js |
| typing | call of unknown function encodeNeighbor | ngeohash | neighbors | TESTED | main.js |
| typing | call of unknown function encodeNeighbor_int | ngeohash | neighbors_int | TESTED | main.js |
| typing | call of unknown function rgbaToLab | color-diff | ciede2000 | TESTED | lib/diff.js |
| typing | destructuring default | strip-json-comments | stripJsonComments | TESTED | index.js |
| typing | expression new | content-type | parseParameters | TESTED | dist/index.js |
| typing | expression new | fast-diff | diff_bisect_ | TESTED | diff.js |
| typing | expression new | shell-quote | parseInternal | UNRESOLVED | parse.js |
| typing | expression opt-chain | content-type | parse | TESTED | dist/index.js |
| typing | field assignment on a temporary | shell-quote | closesAnsiC | REFUTED | parse.js |
| typing | function used as a value | jsesc | isMap | TESTED | jsesc.js |
| typing | function used as a value | jsesc | isObject | TESTED | jsesc.js |
| typing | function used as a value | jsesc | isSet | TESTED | jsesc.js |
| typing | function used as a value | word-wrap | module.exports | TESTED | index.js |
| typing | index of Option<?> | fast-diff | diff_cleanupSemantic | TESTED | diff.js |
| typing | index of Option<Vec<Option<str>>> | parse-link-header | module.exports | NONE | index.js |
| typing | index of Option<Vec<Option<str>>> | parse-link-header | parseLink | NONE | index.js |
| typing | method codePointAt on an undetermined type | markdown-table | toAlignment | TESTED | index.js |
| typing | method concat | markdown-table | markdownTable | TESTED | index.js |
| typing | method concat | minimist | module.exports | REFUTED | index.js |
| typing | method exec | shell-quote | matchAll | TESTED | parse.js |
| typing | method splice | fast-diff | diff_cleanupMerge | TESTED | diff.js |
| typing | method toString | jsesc | hexadecimal | UNRESOLVED | jsesc.js |
| typing | method toString on an undetermined type | tinyduration | s | UNRESOLVED | dist/index.js |
| typing | method toString on an undetermined type | tinyduration | serialize | TESTED | dist/index.js |
| typing | module value Array not a printable constant | kind-of | isArray | TESTED | index.js |
| typing | module value Array not a printable constant | percentile | percentile | UNRESOLVED | lib/index.js |
| typing | module value Buffer not a printable constant | jsesc | isBuffer | TESTED | jsesc.js |
| typing | module value Date not a printable constant | kind-of | isDate | TESTED | index.js |
| typing | module value Error not a printable constant | kind-of | isError | TESTED | index.js |
| typing | module value Object not a printable constant | content-type | format | TESTED | dist/index.js |
| typing | module value RegExp not a printable constant | kind-of | isRegexp | TESTED | index.js |
| typing | module value String not a printable constant | shell-quote | expandAnsiCEscape | TESTED | parse.js |
| typing | module value semver not a printable constant | compare-versions | validate | TESTED | lib/esm/validate.js |
| typing | not in typed results | leb128 | decode | NONE | signed.js |
| typing | not in typed results | leb128 | decode | NONE | unsigned.js |
| typing | not in typed results | leb128 | encode | NONE | signed.js |
| typing | not in typed results | leb128 | encode | NONE | unsigned.js |
| typing | not in typed results | leb128 | read | NONE | signed.js |
| typing | not in typed results | leb128 | read | NONE | unsigned.js |
| typing | not in typed results | leb128 | readBn | NONE | signed.js |
| typing | not in typed results | leb128 | readBn | NONE | unsigned.js |
| typing | not in typed results | leb128 | write | NONE | signed.js |
| typing | not in typed results | leb128 | write | NONE | unsigned.js |
| typing | number expected, found date | suncalc | moonTransit | UNRESOLVED | index.js |
| typing | number expected, found str | minimist | hasKey | TESTED | index.js |
| typing | number expected, found str | minimist | isConstructorOrProto | TESTED | index.js |
| typing | push on a temporary | suncalc | addTime | TESTED | index.js |
| typing | recursive type | fast-diff | diff | TESTED | diff.js |
| typing | recursive type | fast-diff | diff_bisectSplit_ | TESTED | diff.js |
| typing | recursive type | fast-diff | diff_main | TESTED | diff.js |
| typing | recursive type | fast-diff | find_cursor_edit_diff | TESTED | diff.js |
| typing | recursive type | parse-link-header | hasRel | TESTED | index.js |
| typing | regex method exec (flags unknown) | querystringify | querystring | REFUTED | index.js |
| typing | regex method exec (stateful regex) | tinyduration | parse | TESTED | dist/index.js |
| typing | replace callback with more parameters | shell-quote | expandAnsiC | TESTED | parse.js |
| typing | result holds a regex match array (it also carries index, input and groups) | compare-versions | validateAndParse | TESTED | lib/esm/utils.js |
| typing | statement forin | jsesc | extend | UNRESOLVED | jsesc.js |
| typing | statement forin | jsesc | forOwn | TESTED | jsesc.js |
| typing | statement forin | querystringify | querystringify | TESTED | index.js |
| typing | string method replace | tinyduration | parseNum | TESTED | dist/index.js |
| typing | string method replaceAll with a regex | strip-json-comments | stripWithWhitespace | TESTED | index.js |
| typing | string method split | compare-versions | satisfies | TESTED | lib/esm/satisfies.js |
| typing | throw inside a callback | shell-quote | module.exports | TESTED | quote.js |
| typing | throw inside a callback | shell-quote | module.exports | UNRESOLVED | parse.js |
| typing | type clash OptIn<?> vs num | color-diff | rgbaToLab | REFUTED | lib/convert.js |
| typing | type clash date vs num | suncalc | getMoonTimes | UNRESOLVED | index.js |
| typing | type clash date vs num | suncalc | getTimes | UNRESOLVED | index.js |
| typing | type clash date vs num | suncalc | solarDayTransit | UNRESOLVED | index.js |
| typing | type clash str vs Option<num> | ngeohash | bboxes | TESTED | main.js |
| typing | type clash str vs Option<num> | ngeohash | encode | TESTED | main.js |
| typing | type clash str vs Option<str> | jsonpointer | setter | TESTED | jsonpointer.js |
| typing | type clash str vs Uni<num|str> | compare-versions | compareSegments | TESTED | lib/esm/utils.js |
| typing | type clash str vs Uni<num|str> | compare-versions | compareStrings | UNRESOLVED | lib/esm/utils.js |
| typing | type clash str vs Vec<str> | jsonpointer | compile | TESTED | jsonpointer.js |
| typing | type clash str vs Vec<str> | jsonpointer | compilePointer | TESTED | jsonpointer.js |
| typing | type clash str vs Vec<str> | jsonpointer | get | TESTED | jsonpointer.js |
| typing | type clash str vs Vec<str> | jsonpointer | set | TESTED | jsonpointer.js |
| typing | type clash str vs {callee:?} | kind-of | isArguments | TESTED | index.js |
| typing | type clash {isBuffer:?} vs bool | kind-of | isBuffer | TESTED | index.js |
| typing | type not determined | jsesc | isBigInt | TESTED | jsesc.js |
| typing | type not determined | jsesc | isFunction | TESTED | jsesc.js |
| typing | type not determined | kind-of | ctorName | REFUTED | index.js |
| typing | type not determined | kind-of | isGeneratorFn | TESTED | index.js |
| typing | type not determined | kind-of | isGeneratorObj | TESTED | index.js |
| typing | type not determined | ngeohash | neighbor | REFUTED | main.js |
| typing | void | kind-of | module.exports | TESTED | index.js |
