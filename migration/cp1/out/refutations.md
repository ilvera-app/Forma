# CP1 refutations: every one with a real input, confirmed by running the REAL function again in node

## lw1: 1 functions refuted

### tinyduration/dist/index.js::r  (claimed pass; 4 of 462 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id 773bcf51eb (source trap), first differing path `out`
  - input: `[{"$sym": "s"}, 180]`
  - real (node, run again now): `{"$throw": {"name": "TypeError", "msg": "Cannot convert a Symbol value to a string", "engine": true}}` [real function run again on a fresh load gives the recorded answer: YES; the LW1 term loaded fresh is also wrong on it: YES]
  - candidate / recorded want: want `{"$throw": {"name": "TypeError", "msg": "Cannot convert a Symbol value to a string", "engine": true}}` got `{"ok": "((?<Symbol(s)>-?\\d*[\\.,]?\\d+)180)?"}`

## src1: 25 functions refuted

### content-type/dist/index.js::isTokenCode  (claimed pass; 1 of 482 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id 3000a9432b (source aimed), first differing path `out(throw-vs-value)`
  - input: `["__proto__"]`
  - real (node, run again now): `{"$throw": {"name": "TypeError", "msg": "Method %TypedArray%.prototype.join called on incompatible receiver [object Object]", "engine": false}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"throw err(TypeError:Method %TypedArray%.prototype.join called on incompatible receiver [object Object])"` got `"F"`

### querystringify/index.js::querystring  (claimed pass; 3 of 474 replayed cases differ, 2 listed and checked without function/class inputs)
- mismatch id 2d585a0c20 (source aimed), first differing path `out|after`
  - input: `["constructor"]`
  - real (node, run again now): `{"ok": {"$o": []}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{}"` got `"{\"constructor\":s\"\"}"`
- mismatch id 37f193a241 (source trap), first differing path `out|after`
  - input: `["__proto__"]`
  - real (node, run again now): `{"ok": {"$o": []}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{}"` got `"{\"__proto__\":s\"\"}"`

### minimist/index.js::module.exports  (claimed pass; 1 of 943 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id 62bb8cbd0c (source harvest), first differing path `out(throw-vs-value)`
  - input: `[["--_.concat.constructor.prototype.y", "123"]]`
  - real (node, run again now): `{"ok": {"$o": [["_", []]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"_\":[]}"` got `"throw err(TypeError:Cannot read properties of undefined (reading 'prototype'))"`

### shell-quote/parse.js::closesAnsiC  (claimed pass; 14 of 727 replayed cases differ, 3 listed and checked without function/class inputs)
- mismatch id 0c543d9468 (source trap), first differing path `out(throw-vs-value)`
  - input: `["$'a\\", -7]`
  - real (node, run again now): `{"ok": false}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"F"` got `"throw err(TypeError:Cannot read properties of null (reading '1'))"`
- mismatch id 1fd566512f (source trap), first differing path `out(throw-vs-value)`
  - input: `["$'a\\", -1]`
  - real (node, run again now): `{"ok": false}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"F"` got `"throw err(TypeError:Cannot read properties of null (reading '1'))"`

### color-diff/lib/convert.js::rgbaToLab  (claimed pass; 1 of 731 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id f3c269e33b (source libcall), first differing path `out|after`
  - input: `[{"$o": [["R", 7], ["G", 41], ["B", 23]]}, {"$o": [["r", 0], ["g", 0], ["b", 0]]}]`
  - real (node, run again now): `{"ok": {"$o": [["L", 13.785337574855316], ["a", -17.55251203773017], ["b", 8.344844965504977]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"L\":n13.785337574855316,\"a\":n-17.55251203773017,\"b\":n8.344844965504977}"` got `"{\"L\":n13.785337574855316,\"a\":n-17.552512037730185,\"b\":n8.344844965504977}"`

### color-diff/lib/convert.js::rgbToXyz  (claimed pass; 2 of 555 replayed cases differ, 2 listed and checked without function/class inputs)
- mismatch id 13461b06ff (source libcall), first differing path `out|after`
  - input: `[{"$o": [["R", 7], ["G", 41], ["B", 23]]}]`
  - real (node, run again now): `{"ok": {"$o": [["X", 1.0352149572285623], ["Y", 1.6929089930772643], ["Z", 1.0828136962824102]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"X\":n1.0352149572285623,\"Y\":n1.6929089930772643,\"Z\":n1.0828136962824102}"` got `"{\"X\":n1.035214957228562,\"Y\":n1.692908993077264,\"Z\":n1.08281369628241}"`
- mismatch id f059079dba (source libcall), first differing path `out|after`
  - input: `[{"$o": [["R", 67], ["G", 59], ["B", 41]]}]`
  - real (node, run again now): `{"ok": {"$o": [["X", 4.278942196395521], ["Y", 4.481316439121497], ["Z", 2.737277284150323]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"X\":n4.278942196395521,\"Y\":n4.481316439121497,\"Z\":n2.737277284150323}"` got `"{\"X\":n4.278942196395521,\"Y\":n4.481316439121497,\"Z\":n2.7372772841503226}"`

### ngeohash/main.js::neighbor  (claimed pass; 1 of 834 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id 0be2049600 (source trap), first differing path `out|after`
  - input: `["numberOfChars must be strictly positivebboxes", "ab"]`
  - real (node, run again now): `{"ok": "000000000000000000000000000000000000000000000"}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"s\"000000000000000000000000000000000000000000000\""` got `"s\"nbjb520b1002h0jbh80b4000000000000000000000000\""`

### suncalc/index.js::altitude  (was not a claimed pass; 1067 of 1067 replayed cases differ, 3 listed and checked without function/class inputs)
- mismatch id 76796254e7 (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}, {"$o": []}]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`
- mismatch id 23e9ce802e (source gen), first differing path `out(throw-vs-value)`
  - input: `[[187.0621993392706, 1.09, -778, 17], {"$u": 1}, 0]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::sunCoords  (was not a claimed pass; 508 of 508 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id f7aefb8d87 (source gen), first differing path `out(throw-vs-value)`
  - input: `[18]`
  - real (node, run again now): `{"ok": {"$o": [["ra", -1.0325552502865527], ["dec", -0.3563382677416983], ["lon", 5.213526618282379]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"ra\":n-1.0325552502865527,\"dec\":n-0.3563382677416983,\"lon\":n5.213526618282379}"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::getPosition  (was not a claimed pass; 705 of 889 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id af1957587b (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}, 3]`
  - real (node, run again now): `{"ok": {"$o": [["azimuth", {"$n": "NaN"}], ["altitude", {"$n": "NaN"}]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"azimuth\":nNaN,\"altitude\":nNaN}"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::solarTransit  (was not a claimed pass; 903 of 903 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id 81595572c0 (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::getSetJ  (was not a claimed pass; 2 of 111 replayed cases differ, 2 listed and checked without function/class inputs)
- mismatch id 753883cce4 (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, -718, 198, {"$n": "-0"}, 53321, null, {"$o": [["a", false], ["id", 100]]}, "", null]`
  - real (node, run again now): `{"ok": -717.9999999973883}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"n-717.9999999973883"` got `"throw err(TypeError:value is not a function)"`
- mismatch id b8e0c9ccc1 (source gen), first differing path `out(throw-vs-value)`
  - input: `[7, -0.5, -139, 1000, 0.1, null, 9007199254740992, -318, null]`
  - real (node, run again now): `{"ok": -0.49999999744406454}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"n-0.49999999744406454"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::solarDayTransit  (was not a claimed pass; 400 of 895 replayed cases differ, 3 listed and checked without function/class inputs)
- mismatch id ad8f45cfcd (source gen), first differing path `out(throw-vs-value)`
  - input: `[{"$o": []}, 16, false]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`
- mismatch id 4c2a5e8e31 (source gen), first differing path `out(throw-vs-value)`
  - input: `[{"$o": []}, "", 16]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::getTimes  (was not a claimed pass; 1014 of 1159 replayed cases differ, 3 listed and checked without function/class inputs)
- mismatch id 5b60e7ad39 (source gen), first differing path `out|after`
  - input: `[0, 184, 442, null, null]`
  - real (node, run again now): `{"ok": {"$o": [["solarNoon", {"$d": 23724560}], ["nadir", {"$d": 66952865}], ["sunrise", {"$d": 2744891}], ["sunset", {"$d": 44705043}], ["sunriseEnd", {"$d": 2605377}], ["sunsetStart", {"$d": 4484452` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `""` got `"in=[n0,n184,n442,N,N] want={\"solarNoon\":date23724560,\"nadir\":date66952865,\"sunrise\":date2744891,\"sunset\":date44705043,\"sunriseEnd\":date2605377,\"suns`

### suncalc/index.js::nutationObliquity  (was not a claimed pass; 2 of 503 replayed cases differ, 2 listed and checked without function/class inputs)
- mismatch id 38b748d460 (source gen), first differing path `out|after`
  - input: `[152138]`
  - real (node, run again now): `{"ok": {"$o": [["dpsi", 0.002974997718247747], ["eps", 30975592.880461678]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"dpsi\":n0.002974997718247747,\"eps\":n30975592.880461678}"` got `"{\"dpsi\":n0.0029749977182477465,\"eps\":n30975592.880461678}"`
- mismatch id bd9ca9f7c3 (source src1), first differing path `out|after`
  - input: `[48888]`
  - real (node, run again now): `{"ok": {"$o": [["dpsi", 0.004136292101271717], ["eps", 1027797.08192594]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"dpsi\":n0.004136292101271717,\"eps\":n1027797.08192594}"` got `"{\"dpsi\":n0.0041362921012717165,\"eps\":n1027797.08192594}"`

### suncalc/index.js::moonCoords  (was not a claimed pass; 509 of 509 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id 6fc87808f9 (source gen), first differing path `out(throw-vs-value)`
  - input: `[18]`
  - real (node, run again now): `{"ok": {"$o": [["ra", 1.6637881447644298], ["dec", 0.36299165696505464], ["dist", 359541.55085606425], ["lon", 7.940984360986093]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"ra\":n1.6637881447644298,\"dec\":n0.36299165696505464,\"dist\":n359541.55085606425,\"lon\":n7.940984360986093}"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::getMoonPosition  (was not a claimed pass; 747 of 929 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id b15bff6a4b (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}, 3]`
  - real (node, run again now): `{"ok": {"$o": [["azimuth", {"$n": "NaN"}], ["altitude", {"$n": "NaN"}], ["distance", 392023.3365284098], ["parallacticAngle", {"$n": "NaN"}]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"azimuth\":nNaN,\"altitude\":nNaN,\"distance\":n392023.3365284098,\"parallacticAngle\":nNaN}"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::getMoonIllumination  (was not a claimed pass; 490 of 513 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id fe6dce0071 (source gen), first differing path `out(throw-vs-value)`
  - input: `[true]`
  - real (node, run again now): `{"ok": {"$o": [["fraction", 0.49657965760506656], ["phase", 0.7515069806214001], ["angle", 113.14259110755317], ["waxing", false]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"fraction\":n0.49657965760506656,\"phase\":n0.7515069806214001,\"angle\":n113.14259110755317,\"waxing\":F}"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::hoursLater  (was not a claimed pass; 51 of 741 replayed cases differ, 3 listed and checked without function/class inputs)
- mismatch id d569266f54 (source gen), first differing path `out|after`
  - input: `[[], 287.55708139389753]`
  - real (node, run again now): `{"ok": {"$d": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"dateNaN"` got `"date1035205493"`
- mismatch id 880db1e405 (source gen), first differing path `out|after`
  - input: `["", 7]`
  - real (node, run again now): `{"ok": {"$d": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"dateNaN"` got `"date25200000"`

### suncalc/index.js::moonHeight  (was not a claimed pass; 924 of 1071 replayed cases differ, 3 listed and checked without function/class inputs)
- mismatch id 0a75d7543c (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}, {"$o": []}]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`
- mismatch id 8ba096c62f (source gen), first differing path `out(throw-vs-value)`
  - input: `[[187.0621993392706, 1.09, -778, 17], {"$u": 1}, 0]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::refineMoonCross  (was not a claimed pass; 998 of 998 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id b415e25beb (source gen), first differing path `out(throw-vs-value)`
  - input: `[18, {"$o": []}, [187.0621993392706, 1.09, -778, 17]]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::moonHourAngle  (was not a claimed pass; 803 of 903 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id 1a75cb7ee1 (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}]`
  - real (node, run again now): `{"ok": {"$n": "NaN"}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"nNaN"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::moonTransit  (was not a claimed pass; 869 of 1000 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id f569e54d6b (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}, 3]`
  - real (node, run again now): `{"ok": {"$u": 1}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"U"` got `"throw err(TypeError:value is not a function)"`

### suncalc/index.js::getMoonTimes  (was not a claimed pass; 950 of 1097 replayed cases differ, 3 listed and checked without function/class inputs)
- mismatch id 0a0a565ab6 (source gen), first differing path `out(throw-vs-value)`
  - input: `[true, {"$u": 1}, 3, [187.0621993392706, 1.09, -778, 17]]`
  - real (node, run again now): `{"ok": {"$o": [["alwaysUp", false], ["alwaysDown", false]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"alwaysUp\":F,\"alwaysDown\":F}"` got `"throw err(TypeError:value is not a function)"`
- mismatch id 3e7e4eaa6a (source gen), first differing path `out(throw-vs-value)`
  - input: `[0.5, {"$u": 1}, 407, "Y>b;\n-,-?]"]`
  - real (node, run again now): `{"ok": {"$o": [["alwaysUp", false], ["alwaysDown", false]]}}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"{\"alwaysUp\":F,\"alwaysDown\":F}"` got `"throw err(TypeError:value is not a function)"`

### kind-of/index.js::ctorName  (claimed pass; 2 of 527 replayed cases differ, 1 listed and checked without function/class inputs)
- mismatch id a93c7f39e6 (source trap), first differing path `out|after`
  - input: `[{"$r": ["a", "g"]}]`
  - real (node, run again now): `{"ok": "RegExp"}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `"s\"RegExp\""` got `"N"`

## ty1: 1 functions refuted

### content-type/isTokenValid  (claimed pass; 2 of 681 replayed cases differ, 2 listed and checked without function/class inputs)
- mismatch id b6ea20f987 (source src1), first differing path `out`
  - input: `[")[😀!#$%&'*+-.^_`|~", 4, null]`
  - real (node, run again now): `{"ok": false}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `{"ok": false}` got `{"ok": true}`
- mismatch id 16c3de5dfc (source trap), first differing path `out`
  - input: `["\"!#$%&'*+-.^_`|~", 2, null]`
  - real (node, run again now): `{"ok": false}` [real function run again on a fresh load gives the recorded answer: YES]
  - candidate / recorded want: want `{"ok": false}` got `{"ok": true}`

## lw1rust: 0 functions refuted
