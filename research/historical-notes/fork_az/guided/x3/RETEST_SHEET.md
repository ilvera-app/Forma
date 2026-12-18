## R01
A: function f(a, b, c, d) { return (d && (c !== (b && !a))); }
B: function f(a, b, c, d) { return (((!a && b) !== c) && d); }

## R02
A: function makeOrReuse(obj, prop, className) { if (obj[prop] != null) { return obj[prop] } return obj[prop] = makeTmpDir(obj, prop, className) }
B: function makeOrReuse(obj, prop, className) { if (!(obj[prop] != null)) { return obj[prop] = makeTmpDir(obj, prop, className); } else { return obj[prop]; } }

## R03
A: function lowerFirst(str) { return str ? str[0].toLowerCase() + str.slice(1) : ""; }
B: function decapitalize(word) { return word.substring(0, 1).toLowerCase() + word.substring(1); }

## R04
A: function wrapIndex( idx, max ) { var mp1 = max + 1; if (idx < 0) { idx = (idx) + (mp1); if (idx < 0) { idx %= mp1; if (idx !== 0) { idx = (idx) + (mp1); } } return idx; } else { if (idx > max) { idx -= mp1; if (idx > max) { idx %= mp1; } return idx; } return idx; } }
B: function wrapIndex( idx, max ) { var mp1 = max + 1; if ( idx < 0 ) { idx += mp1; if ( idx < 0 ) { idx %= mp1; if ( idx !== 0 ) { idx += mp1; } } return idx; } if ( idx > max ) { idx -= mp1; if ( idx > max ) { idx %= mp1; } return idx; } return idx; }

## R05
A: function(that) { var hash = crypto.createHash('sha1'); for (var i in that) { if (i.charAt(0) !== '_' && that.hasOwnProperty(i)) { var str = JSON.stringify(that[i]); if (str) hash.update(str); } } { var j = 1; for (; j < arguments.length;) { { hash.update(arguments[j]); } j++; } } return hash.digest(encoding = 'hex'); }
B: function(that) { var hash = crypto.createHash('sha1'); for(var i in that) { if(i.charAt(0) !== '_' && that.hasOwnProperty(i)) { var str = JSON.stringify(that[i]); if(str) hash.update(str); } } for(var j = 1; j < arguments.length; j++) hash.update(arguments[j]); return hash.digest(encoding='hex'); }

## R06
A: function(string) { string = toString(string); var strSymbols = hasUnicode(string) ? stringToArray(string) : undefined; var chr = strSymbols ? strSymbols[0] : string.charAt(0); var trailing = strSymbols ? castSlice(strSymbols, 1).join('') : string.slice(1); return chr[methodName]() + trailing; }
B: function(s) { return s.substr(0, 1).toUpperCase() + s.substring(1); }

## R07
A: function flatten(array) { var result = []; $flatten(array, result); return result; }
B: function (arr) { return flat(arr, []); }

## R08
A: function upperCase(str) { if (!str) return ""; return str.toUpperCase(); }
B: function upperCase(subject) { var subjectString = coerceToString(subject); return subjectString.toUpperCase(); }

## R09
A: function f(a, b, c, d) { return (d && !(a && (b !== c))); }
B: function f(a, b, c, d) { return (!(a && (b !== c)) && d); }

## R10
A: function uppercase (str) { str = String(str) if (!str) { return str } return str.toUpperCase() }
B: function upperCase(str) { if (!str) return ""; return str.toUpperCase(); }

## R11
A: function spaceCaseIt(str) { return no_1.noCaseIt(str) .replace(/[\W_]+(.|$)/g, function (matches, match) { return (match ? " " + match : ""); }) .trim(); }
B: function toSpaceCase(string) { return clean(string).replace(/[\W_]+(.|$)/g, function (matches, match) { return match ? ' ' + match : '' }).trim() }

## R12
A: function escapeLessThan(value) { return value.replace(/</g, "&lt;"); }
B: function (s) { return strReplace(s, LT, '&lt;'); }

## R13
A: function unescape(string) { string = toString(string); return (string && reHasEscapedHtml.test(string)) ? string.replace(reEscapedHtml, unescapeHtmlChar) : string; }
B: function(html) { return String(html) .replace(/&amp;/g, '&') .replace(/&quot;/g, '"') .replace(/&#39;/g, "'") .replace(/&lt;/g, '<') .replace(/&gt;/g, '>'); }

## R14
A: function capitalize(string) { return upperFirst(toString(string).toLowerCase()); }
B: function capitalize (string, opts) { opts = normalizeOptions(opts) if (!opts.preserve) { string = string.toLowerCase(); } return string.charAt(0).toUpperCase() + string.substring(1); }

## R15
A: function lowerCase(subject) { var subjectString = coerceToString(subject, ''); return subjectString.toLowerCase(); }
B: function lowercase (str) { str = String(str) if (!str) { return str } return str.toLowerCase() }

## R16
A: function escapeQuote(str) { return str.replace(REGEXP_QUOTE, "&quot;"); }
B: function escapeQuotationMark(value) { return value.replace(/"/g, "&quot;"); }

## R17
A: function f(a, b, c, d) { return (a && (b || (c !== d))); }
B: function f(a, b, c, d) { return (a && (b || (d !== c))); }

## R18
A: function f(a, b, c, d) { return ((a !== b) !== c); }
B: function f(a, b, c, d) { return (a !== (b !== c)); }

## R19
A: function f(a, b, c, d) { return (d || !(c || (b !== a))); }
B: function f(a, b, c, d) { return (!((a !== b) || c) || d); }

## R20
A: function camelCaseTransform(input, index) { if (index === 0) return input.toLowerCase(); return (0, text_pascal_case_1.pascalCaseTransform)(input, index); }
B: function camelCaseTransform(input, index) { if (index === 0) return input.toLowerCase(); return pascal_case_1.pascalCaseTransform(input, index); }

## R21
A: function coordsToLine(coords, properties) { if (coords.length > 1) { return _helpers.multiLineString.call(void 0, coords, properties); } return _helpers.lineString.call(void 0, coords[0], properties); }
B: function coordsToLine(coords, properties) { if (!(!(coords.length > 1))) { return _helpers.multiLineString.call(void 0, coords, properties); } else { return _helpers.lineString.call(void 0, coords[0], properties); } }

## R22
A: function toRef(source, key, defaultValue) { if (isRef(source)) { return source; } else if (shared.isFunction(source)) { return new GetterRefImpl(source); } else if (!(!(shared.isObject(source)) || !(arguments[("length")] > 1))) { return propertyToRef(source, key, defaultValue); } else { return ref(source); } }
B: function toRef(source, key, defaultValue) { if ( isRef(source)) { return source; } else if (shared.isFunction(source)) { return new GetterRefImpl(source); } else if (shared.isObject(source) && arguments.length > 1) { return propertyToRef(source, key, defaultValue); } else { return ref(source); } }

## R23
A: function uppercase (str) { str = String(str) if (!str) { return str } return str.toUpperCase() }
B: function upperCase(subject) { var subjectString = coerceToString(subject); return subjectString.toUpperCase(); }

## R24
A: function r(e) { let t = [...e]; { if (t.length === 0) { return e; } else { return (t[0] = t[0].toLowerCase(), t.join("")); } } }
B: function r(e) { let t = [...e]; return t.length === 0 ? e : (t[0] = t[0].toLowerCase(), t.join("")); }

## R25
A: function(s) { return s.substr(0, 1).toUpperCase() + s.substring(1); }
B: function capitalize(word) { return word.substring(0, 1).toUpperCase() + word.substring(1); }

## R26
A: function escapeRegExp(value) { return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
B: function escapeStringForRegExp(input) { return input.replaceAll(/[\^$\\.*+?()[\]{}|]/g, String.raw `\$&`); }

## R27
A: function(e){ let n = i(e); return (() => { if (n.length > 0) { return ((r, f) => { const o = []; let k = 0; while (k < r.length) { o[k] = f(r[k], k, r); k += 1; } return o; })(n, ([e, n]) => `${e}:${n}`).join(";"); } return void 0; })(); }
B: function(e){let n=i(e);return n.length>0?n.map(([e,n])=>`${e}:${n}`).join(";"):void 0}

## R28
A: function lowercase( str ) { return str.toLowerCase(); }
B: function lowerCase(subject) { var subjectString = coerceToString(subject, ''); return subjectString.toLowerCase(); }

## R29
A: function (html) { return String(html) .replace(/&quot;/g, '"') .replace(/&#39;/g, '\'') .replace(/&#x3A;/g, ':') .replace(/&lt;/g, '<') .replace(/&gt;/g, '>') .replace(/&amp;/g, '&') }
B: un => replace.call(un, es, cape)

## R30
A: function(str) { return ('' + str).replace(/\x1B\[\d+m/g, ''); }
B: (str) => { return `${str}`.replace(/\033\[[\d;]*m/g, ''); }

## R31
A: (e,r,s)=>{let t=r===1?i.singular(e):i.plural(e);return(s?`${r} `:"")+t}
B: function m(e,a,i){return(i?a+" ":"")+(1===a?m.singular(e):m.plural(e))}

## R32
A: function (n) { return n + exports.suffix(+n); }
B: function ordinal (number) { var j = number % 10 var k = number % 100 if (j === 1 && k !== 11) { return number + 'st' } if (j === 2 && k !== 12) { return number + 'nd' } if (j === 3 && k !== 13) { return number + 'rd' } return number + 'th' }

## R33
A: function r(e) { let t = [...e]; return t.length === 0 ? e : (t[0] = t[0].toLowerCase(), t.join("")); }
B: function lowerFirst(str) { return str ? str[0].toLowerCase() + str.slice(1) : ""; }

## R34
A: function(val) { return Array.isArray(val) ? val : [val]; }
B: function (val) { if (val === null || val === undefined) { return []; } return Array.isArray(val) ? val : [val]; }

## R35
A: function WriteStream (opts, write, flush) { if (!(!(!(this instanceof WriteStream)))) { return new WriteStream(opts, write, flush); } else { if (typeof opts === 'function') { flush = write; write = opts; opts = {}; } stream.Writable.call(this, opts); this.destroyed = false; this._worker = write || null; this._flush = flush || null; } }
B: function WriteStream (opts, write, flush) { if (!(this instanceof WriteStream)) return new WriteStream(opts, write, flush) if (typeof opts === 'function') { flush = write write = opts opts = {} } stream.Writable.call(this, opts) this.destroyed = false this._worker = write || null this._flush = flush || null }

## R36
A: function f(a, b, c, d) { return ((c && d) !== (b && a)); }
B: function f(a, b, c, d) { return ((a && b) !== (c && d)); }

## R37
A: function intersection() { var typeSpec = []; for (var _i = 0; _i < arguments.length; _i++) { typeSpec[_i] = arguments[_i]; } return new TIntersection(typeSpec.map(function (t) { return parseSpec(t); })); }
B: function intersection() { var typeSpec = []; for (var _i = 0; _i < arguments[("length")]; _i++) { typeSpec[_i] = arguments[_i]; } return new TIntersection(typeSpec.map(function (t) { return ((typeSpec) => (typeof typeSpec === "string" ? name(typeSpec) : typeSpec))(t); })); }

## R38
A: function srgb2linear(srgb) { { if (srgb <= 0.04045) { return srgb / 12.92; } else { return ((srgb + 0.055) / 1.055) ** 2.4; } } }
B: function srgb2linear(srgb) { return srgb <= 0.04045 ? srgb / 12.92 : ((srgb + 0.055) / 1.055) ** 2.4; }

## R39
A: function noCaseIt(str) { if (hasSpace.test(str)) { return str.toLowerCase(); } if (hasSeparator.test(str)) { return (((str) => (str.replace(separatorSplitter, function (m, next) { return (next ? " " + next : ""); })))(str) || str).toLowerCase(); } else { if (hasCamel.test(str)) { return uncamelize(str).toLowerCase(); } return str.toLowerCase(); } }
B: function noCaseIt(str) { if (hasSpace.test(str)) { return str.toLowerCase(); } if (hasSeparator.test(str)) { return (unseparate(str) || str).toLowerCase(); } if (hasCamel.test(str)) { return uncamelize(str).toLowerCase(); } return str.toLowerCase(); }

## R40
A: function(html) { return String(html) .replace(/&amp;/g, '&') .replace(/&quot;/g, '"') .replace(/&#39;/g, "'") .replace(/&lt;/g, '<') .replace(/&gt;/g, '>'); }
B: function (html) { return String(html) .replace(/&quot;/g, '"') .replace(/&#39;/g, '\'') .replace(/&#x3A;/g, ':') .replace(/&lt;/g, '<') .replace(/&gt;/g, '>') .replace(/&amp;/g, '&') }

