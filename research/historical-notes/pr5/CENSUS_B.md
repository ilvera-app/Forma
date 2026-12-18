# Census of untyped functions after PR5a (printer reason from pr5/tools/probe.mjs, 7.12)
(81 untyped = 80 not-printable + rgbToXyz TYPED-MISMATCH)
| reason | n | functions | honest to type? |
|---|---|---|---|
| input may be ANY JS value / shape unknown | 27+ | kind-of x10; jsesc isBigInt isFunction isObject isMap isSet isBuffer forOwn extend forEach jsesc; minimist hasKey isConstructorOrProto module.exports; jsonpointer get set setter compile compilePointer; content-type format; percentile; compare-versions validateAndParse compare satisfies | NO: stays untyped |
| outside package (bn.js) | 10 | leb128 all | NO (needs bn.js migrated first) |
| objects/arrays changed in place (&mut) + recursion + new Array + splice | 10 | fast-diff diff_main diff_compute_ diff_bisect_ diff_bisectSplit_ diff_halfMatch_ diff_cleanupSemantic diff_cleanupSemanticLossless diff_cleanupMerge find_cursor_edit_diff diff | possible but a big printer project (no &mut parameters in the printer today) |
| objects changed in place / module state | 6 | parse-link-header createObjects intoRels hasRel parseLink module.exports; suncalc addTime getTimes (global array, dynamic keys) | mostly no |
| callbacks / functions as values | 5 | markdown-table markdownTable (stringLength), percentile, shell-quote getVar, module.exports x2, word-wrap module.exports | NO |
| regex objects (exec / lastIndex / new RegExp) | 8 | querystringify querystring querystringify; content-type parse parseParameters; shell-quote matchAll expandAnsiC closesAnsiC parseInternal; tinyduration parse | later |
| two types in one value (num or str) | 2 | compare-versions compareStrings compareSegments | possible (needs typeof on union + tuple coercion), 2 functions |
| Math.pow last bit | 3 | color-diff rgbToXyz rgbaToLab ciede2000 | NO (node pow != Rust, pr3 FINDINGS 1) |
| other | 3 | strip-json-comments stripJsonComments (destructuring default + any), range-parser combineRanges, querystringify | later |
