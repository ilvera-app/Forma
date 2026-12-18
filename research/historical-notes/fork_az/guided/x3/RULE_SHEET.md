# X3 rule sheet (code only). Pairs behave the same on all probes + edge battery.

## X001
A: function noCaseIt(str) { if (hasSpace.test(str)) { return str.toLowerCase(); } if (hasSeparator.test(str)) { return (unseparate(str) || str).toLowerCase(); } if (hasCamel.test(str)) { return uncamelize(str).toLowerCase(); } return str.toLowerCase(); }
B: function noCaseIt(str) { if (hasSpace.test(str)) { return str.toLowerCase(); } if (hasSeparator.test(str)) { return (((str) => (str.replace(separatorSplitter, function (m, next) { return (next ? " " + next : ""); })))(str) || str).toLowerCase(); } else { if (hasCamel.test(str)) { return uncamelize(str).toLowerCase(); } return str.toLowerCase(); } }

## X002
A: function(str) { return typeof str === 'string' ? str.trim() : ''; }
B: function trimcase (str) { return String(str).trim() }

## X003
A: function(str){ return str.replace(/^\s+/, '').replace(/\s+$/, ''); }
B: function trim(str) { return str.replace(/^\s*|\s*$/g, ""); }

## X004
A: function escapeHtml(c){return c?c.replace(t,t=>e[t]):""}
B: function(html) { return String(html) .replace(/&/g, '&amp;') .replace(/"/g, '&quot;') .replace(/'/g, '&#39;') .replace(/</g, '&lt;') .replace(/>/g, '&gt;'); }

## X005
A: function upperCase(str) { if (!str) return ""; return str.toUpperCase(); }
B: function uppercase (str) { str = String(str) if (!str) { return str } return str.toUpperCase() }

## X006
A: function f(a, b, c, d) { return ((!a && b) || (c && d)); }
B: function f(a, b, c, d) { return ((d && c) || (b && !a)); }

## X007
A: function Complex(a, b) { if (!(this instanceof Complex)) { return new Complex(a, b); } const z = parse(a, b); this['re'] = z['re']; this['im'] = z['im']; }
B: function Complex(a, b) { if (!(!(this instanceof Complex))) { const z = parse(a, b); this['re'] = z['re']; this['im'] = z['im']; } else { return new Complex(a, b); } }

## X008
A: function capitalize(string) { return upperFirst(toString(string).toLowerCase()); }
B: function capitalize (string, opts) { opts = normalizeOptions(opts) if (!opts.preserve) { string = string.toLowerCase(); } return string.charAt(0).toUpperCase() + string.substring(1); }

## X009
A: function opt(typeSpec) { return new TOptional(parseSpec(typeSpec)); }
B: function opt(typeSpec) { return new TOptional(((typeSpec) => (typeof typeSpec === "string" ? ((value) => (new TName(value)))(typeSpec) : typeSpec))(typeSpec)); }

## X010
A: function coordsToLine(coords, properties) { if (!(!(coords.length > 1))) { return _helpers.multiLineString.call(void 0, coords, properties); } else { return _helpers.lineString.call(void 0, coords[0], properties); } }
B: function coordsToLine(coords, properties) { if (coords.length > 1) { return _helpers.multiLineString.call(void 0, coords, properties); } return _helpers.lineString.call(void 0, coords[0], properties); }

## X011
A: function upperCase(subject) { var subjectString = coerceToString(subject); return subjectString.toUpperCase(); }
B: function upperCase(str) { if (!str) return ""; return str.toUpperCase(); }

## X012
A: function uncapitalize(word) { if (!word) return word; const first = [...word][0]; return first.toLowerCase() + word.slice(first.length); }
B: function decapitalize(subject) { var subjectString = coerceToString(subject); if (subjectString === '') { return ''; } return subjectString.substr(0, 1).toLowerCase() + subjectString.substr(1); }

## X013
A: function rtrim(str, characters) { str = makeString(str); if (!characters && nativeTrimRight) return nativeTrimRight.call(str); characters = defaultToWhiteSpace(characters); return str.replace(new RegExp(characters + '+$'), ''); }
B: function trimRight(str) { return str.replace(/\s*$/, ""); }

## X014
A: function m(e,a,i){return(i?a+" ":"")+(1===a?m.singular(e):m.plural(e))}
B: (word, count, inclusive) => { const pluralized = count === 1 ? pluralize.singular(word) : pluralize.plural(word); if (inclusive) return "".concat(count, " ").concat(pluralized); return pluralized; }

## X015
A: function trainCase(str, opts) { return ((r, f) => { const o = []; let k = 0; while (k < r.length) { o[k] = f(r[k], k, r); k += 1; } return o; })((Array.isArray(str) ? str : splitByCase(str)).filter(Boolean), (p) => upperFirst((() => { if (opts?.normalize) { return p.toLowerCase(); } return p; })())).join("-"); }
B: function trainCase(str, opts) { return (Array.isArray(str) ? str : splitByCase(str)).filter(Boolean).map((p) => upperFirst(opts?.normalize ? p.toLowerCase() : p)).join("-"); }

## X016
A: function padStart(string, length, chars) { string = toString(string); length = toInteger(length); var strLength = length ? stringSize(string) : 0; return (length && strLength < length) ? (createPadding(length - strLength, chars) + string) : string; }
B: function padLeft(str, num, ch) { str = str.toString(); if (typeof num === 'undefined') { return str; } if (ch === 0) { ch = '0'; } else if (ch) { ch = ch.toString(); } else { ch = ' '; } return repeat(ch, num - str.length) + str; }

## X017
A: function toRef(source, key, defaultValue) { if ( isRef(source)) { return source; } else if (shared.isFunction(source)) { return new GetterRefImpl(source); } else if (shared.isObject(source) && arguments.length > 1) { return propertyToRef(source, key, defaultValue); } else { return ref(source); } }
B: function toRef(source, key, defaultValue) { if (isRef(source)) { return source; } else if (shared.isFunction(source)) { return new GetterRefImpl(source); } else if (!(!(shared.isObject(source)) || !(arguments[("length")] > 1))) { return propertyToRef(source, key, defaultValue); } else { return ref(source); } }

## X018
A: function trim(receiver) { RequireObjectCoercible(receiver); return bound(receiver); }
B: function trim( str ) { return builtin.call( str ); }

## X019
A: function f(a, b, c, d) { return ((a && b) !== (c && d)); }
B: function f(a, b, c, d) { return ((c && d) !== (b && a)); }

## X020
A: function(html) { return String(html) .replace(/&amp;/g, '&') .replace(/&quot;/g, '"') .replace(/&#39;/g, "'") .replace(/&lt;/g, '<') .replace(/&gt;/g, '>'); }
B: function unescape(string) { string = toString(string); return (string && reHasEscapedHtml.test(string)) ? string.replace(reEscapedHtml, unescapeHtmlChar) : string; }

## X021
A: absolutePath => { const normalizedPath = path.normalize(absolutePath) + path.sep; return (normalizedPath.indexOf(homeDirectory) === 0 ? normalizedPath.replace(homeDirectory + path.sep, `~${path.sep}`) : normalizedPath).slice(0, -1); }
B: absolutePath => { const normalizedPath = path.normalize(absolutePath) + path.sep; return (((r, x) => { if (typeof r === "string") { const s = String(x); { let i = 0; while (i + s.length <= r.length) { { if (r.slice(i, i + s.length) === s) { return i; } } i++; } } return -1; } for (let i = 0; i < r.length; i++) { if (r[i] === x) { return i; } } return -1; })(normalizedPath, homeDirectory) === 0 ? normalizedPath.replace(homeDirectory + path.sep, `~${path.sep}`) : normalizedPath).slice(0, -1); }

## X022
A: function g(e) { return u(e) && e < 0; }
B: function g(e) { { const q1_ = u(e); if (!q1_) { return q1_; } else { return e < 0; } } }

## X023
A: function precisionFixed(step) { return Math.max(0, -((x) => (x = formatDecimalParts(Math.abs(x)), (() => { if (x) { return x[1]; } return NaN; })()))(Math.abs(step))); }
B: function precisionFixed(step) { return Math.max(0, -exponent(Math.abs(step))); }

## X024
A: function t(n,e){if("number"==typeof n&&(n=BigInt(n)),"number"==typeof e&&(e=BigInt(e)),n<=0n||e<=0n)throw new RangeError("a and b MUST be > 0");let t=0n,r=1n,o=1n,i=0n;for(;0n!==n;){const u=e/n,s=e%n,c=t-o*u,f=r-i*u;e=n,n=s,t=o,r=i,o=c,i=f}return{g:e,x:t,y:r}}
B: function t(n,e){ if ("number" == typeof n && (n = BigInt(n)), "number" == typeof e && (e = BigInt(e)), n <= 0n || e <= 0n) { throw new RangeError("a and b MUST be > 0"); } else { let t = 0n, r = 1n, o = 1n, i = 0n; { while (0n !== n) { { const u = e / n, s = e % n, c = t - o * u, f = r - i * u; e = n, n = s, t = o, r = i, o = c, i = f; } } } return { g: e, x: t, y: r }; } }

## X025
A: function encode(buffer) { if (typeof buffer === 'string') { return node_buffer_1.Buffer.from(buffer, 'utf-8').toString('base64'); } if (!node_buffer_1.Buffer.isBuffer(buffer)) { return node_buffer_1.Buffer.from(buffer.buffer, buffer.byteOffset, buffer.byteLength).toString('base64'); } return buffer.toString('base64'); }
B: (str) => Buffer.from(str).toString('base64')

## X026
A: function stripAnsi(string) { if (typeof string !== 'string') { throw new TypeError(`Expected a \`string\`, got \`${typeof string}\``); } if (!string.includes('\u001B') && !string.includes('\u009B')) { return string; } return string.replace(regex, ''); }
B: function(str) { return ('' + str).replace(/\x1B\[\d+m/g, ''); }

## X027
A: function toSpaceCase(string) { return clean(string).replace(/[\W_]+(.|$)/g, function (matches, match) { return match ? ' ' + match : '' }).trim() }
B: function spaceCaseIt(str) { return no_1.noCaseIt(str) .replace(/[\W_]+(.|$)/g, function (matches, match) { return (match ? " " + match : ""); }) .trim(); }

## X028
A: un => replace.call(un, es, cape)
B: function (html) { return String(html) .replace(/&quot;/g, '"') .replace(/&#39;/g, '\'') .replace(/&#x3A;/g, ':') .replace(/&lt;/g, '<') .replace(/&gt;/g, '>') .replace(/&amp;/g, '&') }

## X029
A: function(readStream, options) { if (!(!(!(readStream)))) { return new LineStream(options); } else { return createLineStream(readStream, options); } }
B: function(readStream, options) { if (readStream) { return createLineStream(readStream, options); } else { return new LineStream(options); } }

## X030
A: function(s) { return s.substr(0, 1).toUpperCase() + s.substring(1); }
B: function(string) { string = toString(string); var strSymbols = hasUnicode(string) ? stringToArray(string) : undefined; var chr = strSymbols ? strSymbols[0] : string.charAt(0); var trailing = strSymbols ? castSlice(strSymbols, 1).join('') : string.slice(1); return chr[methodName]() + trailing; }

## X031
A: function(e){let n=i(e);return n.length>0?n.map(([e,n])=>`${e}:${n}`).join(";"):void 0}
B: function(e){ let n = i(e); return (() => { if (n.length > 0) { return ((r, f) => { const o = []; let k = 0; while (k < r.length) { o[k] = f(r[k], k, r); k += 1; } return o; })(n, ([e, n]) => `${e}:${n}`).join(";"); } return void 0; })(); }

## X032
A: function b2p(byte) { return lim(round(byte / 2.55), 0, 100); }
B: function b2p(byte) { return ((value, min, max) => (Math.max(Math.min(value, max), min)))(((value) => (value + 0.5 | 0))(byte / 2.55), 0, 100); }

## X033
A: function f(a, b, c, d) { return ((a !== (c || b)) || d); }
B: function f(a, b, c, d) { return ((a !== (b || c)) || d); }

## X034
A: function N(e) { let t = 0; return ((r, f) => (r.reduce((o, v, i) => { o.push(f(v, i, r)); return o; }, [])))(e, ([e, n]) => (() => { if (y(e)) { return [String(t++), n]; } return [e, n]; })()); }
B: function N(e) { let t = 0; return e.map(([e, n]) => y(e) ? [String(t++), n] : [e, n]); }

## X035
A: (val) => { return isString(val) ? val : val == null ? "" : isArray(val) || isObject(val) && (val.toString === objectToString || !isFunction(val.toString)) ? isRef(val) ? toDisplayString(val.value) : JSON.stringify(val, replacer, 2) : String(val); }
B: (val) => { return isString(val) ? val : val == null ? "" : !(!(isArray(val)) && !(isObject(val) && (val.toString === objectToString || !isFunction(val.toString)))) ? ((val) => (!!(val && val["__v_isRef"] === true)))(val) ? toDisplayString(val.value) : JSON.stringify(val, replacer, 2) : String(val); }

## X036
A: function escapeRegExp(string) { string = toString(string); return (string && reHasRegExpChar.test(string)) ? string.replace(reRegExpChar, '\\$&') : string; }
B: function escapeRegExp(value) { return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }

## X037
A: function Accepts (req) { if (!(!(this instanceof Accepts))) { this.headers = req.headers; this.negotiator = new Negotiator(req); } else { return new Accepts(req); } }
B: function Accepts (req) { if (!(this instanceof Accepts)) { return new Accepts(req) } this.headers = req.headers this.negotiator = new Negotiator(req) }

## X038
A: function randomItemInArray(array) { return array[Math.floor(Math.random() * array.length)]; }
B: function (array) { return array[customRandomIndex(array)]; }

## X039
A: function leftPad (str, len, ch) { str = str + ''; len = len - str.length; if (len <= 0) return str; if (!ch && ch !== 0) ch = ' '; ch = ch + ''; if (ch === ' ' && len < 10) return cache[len] + str; var pad = ''; while (true) { if (len & 1) pad += ch; len >>= 1; if (len) ch += ch; else break; } return pad + str; }
B: function padStart(str, maxLength) { RequireObjectCoercible(str); var args = arguments.length > 2 ? [maxLength, arguments[2]] : [maxLength]; return bound(str, args); }

## X040
A: function(that) { var hash = crypto.createHash('sha1'); for(var i in that) { if(i.charAt(0) !== '_' && that.hasOwnProperty(i)) { var str = JSON.stringify(that[i]); if(str) hash.update(str); } } for(var j = 1; j < arguments.length; j++) hash.update(arguments[j]); return hash.digest(encoding='hex'); }
B: function(that) { var hash = crypto.createHash('sha1'); for (var i in that) { if (i.charAt(0) !== '_' && that.hasOwnProperty(i)) { var str = JSON.stringify(that[i]); if (str) hash.update(str); } } { var j = 1; for (; j < arguments.length;) { { hash.update(arguments[j]); } j++; } } return hash.digest(encoding = 'hex'); }

## X041
A: function (html) { return String(html) .replace(/&quot;/g, '"') .replace(/&#39;/g, '\'') .replace(/&#x3A;/g, ':') .replace(/&lt;/g, '<') .replace(/&gt;/g, '>') .replace(/&amp;/g, '&') }
B: function unescape(string) { string = toString(string); return (string && reHasEscapedHtml.test(string)) ? string.replace(reEscapedHtml, unescapeHtmlChar) : string; }

## X042
A: function lowerCase(str) { if (!str) return ""; return str.toLowerCase(); }
B: function lowercase (str) { str = String(str) if (!str) { return str } return str.toLowerCase() }

## X043
A: function escapeHTML(str) { return makeString(str).replace(regex, function(m) { return '&' + escapeChars[m] + ';'; }); }
B: es => replace.call(es, ca, pe)

## X044
A: function capitalizeFirst(t){return t?t.charAt(0).toUpperCase()+t.slice(1):""}
B: function capitalize(str) { var result = str === null || str === undefined ? "" : String(str); return result.charAt(0).toUpperCase() + result.slice(1); }

## X045
A: function f(a, b, c, d) { return (a !== (b !== c)); }
B: function f(a, b, c, d) { return ((a !== b) !== c); }

## X046
A: function leftPad (str, len, ch) { str = str + ''; len = len - str.length; if (len <= 0) return str; if (!ch && ch !== 0) ch = ' '; ch = ch + ''; if (ch === ' ' && len < 10) return cache[len] + str; var pad = ''; while (true) { if (len & 1) pad += ch; len >>= 1; if (len) ch += ch; else break; } return pad + str; }
B: function padLeft(str, num, ch) { str = str.toString(); if (typeof num === 'undefined') { return str; } if (ch === 0) { ch = '0'; } else if (ch) { ch = ch.toString(); } else { ch = ' '; } return repeat(ch, num - str.length) + str; }

## X047
A: function decode(text, _a) { var _b = _a === void 0 ? defaultDecodeOptions : _a, _c = _b.level, level = _c === void 0 ? 'all' : _c, _d = _b.scope, scope = _d === void 0 ? level === 'xml' ? 'strict' : 'body' : _d; if (!text) { return ''; } var decodeRegExp = decodeRegExps[level][scope]; var references = allNamedReferences[level].entities; var isAttribute = scope === 'attribute'; var isStrict = scope === 'strict'; return text.replace(decodeRegExp, function (entity) { return getDecodedEntity(entity, references, isAttribute, isStrict); }); }
B: function decodeHTML(htmlString, mode = DecodingMode.Legacy) { return decodeHtmlText(htmlString, mode); }

## X048
A: function (pattern, flags) { if (!regexCache[pattern]) { regexCache[pattern] = (0, _create["default"])(null); } { const q1_ = regexCache[pattern][flags]; if (q1_) { return q1_; } return (regexCache[pattern][flags] = XRegExp(pattern, flags)); } }
B: function (pattern, flags) { if (!regexCache[pattern]) { regexCache[pattern] = (0, _create["default"])(null); } return regexCache[pattern][flags] || (regexCache[pattern][flags] = XRegExp(pattern, flags)); }

## X049
A: function(text, options) { return [text, !!options.asString, !!options.disableLambda, options.delimiters, !!options.modelGet].join('||'); }
B: function(text, options) { return ((r, d) => { const s = d === undefined ? "," : String(d); let o = ""; for (let i = 0; i < r.length; i++) { if (i > 0) { o += s; } const v = r[i]; if (v !== undefined && v !== null) { o = (o) + (String(v)); } } return o; })([text, !!options.asString, !!options.disableLambda, options.delimiters, !!options.modelGet], '||'); }

## X050
A: (str) => { return add('0', str, '0'); }
B: s => `\x1b[0m${s}\x1b[0m`

## X051
A: function(str) { return ('' + str).replace(/\x1B\[\d+m/g, ''); }
B: function stripAnsi(string) { if (typeof string !== 'string') { throw new TypeError(`Expected a \`string\`, got \`${typeof string}\``); } if (!string.includes('\u001B') && !string.includes('\u009B')) { return string; } return string.replace(regex, ''); }

## X052
A: function colorspace(namespace, delimiter) { var split = namespace.split(delimiter || ':'); var base = hex(split[0]); if (!split.length) return base; for (var i = 0, l = split.length - 1; i < l; i++) { base = color(base) .mix(color(hex(split[i + 1]))) .saturate(1) .hex(); } return base; }
B: function colorspace(namespace, delimiter) { const split = namespace.split(delimiter || ':'); let base = hex(split[0]); if (!split.length) return base; for (let i = 0, l = split.length - 1; i < l; i++) { base = Color(base).mix(Color(hex(split[i + 1]))).saturate(1).hex(); } return base; }

## X053
A: function (text ) { if (isString(text)) return (text[0] || '').toUpperCase() + text.slice(1); throw new TypeError('Invalid parameter'); }
B: function ucFirst(str) { return str.charAt(0).toUpperCase() + str.slice(1); }

## X054
A: function makeOrReuse(obj, prop, className) { if (!(obj[prop] != null)) { return obj[prop] = makeTmpDir(obj, prop, className); } else { return obj[prop]; } }
B: function makeOrReuse(obj, prop, className) { if (obj[prop] != null) { return obj[prop] } return obj[prop] = makeTmpDir(obj, prop, className) }

## X055
A: e=>{const t=g.t,o=g.o.i;return e?t[e]||o[e]:{...t,...o,cookie:{...t.cookie}}}
B: e=>{ const t = g.t, o = g.o.i; return (() => { if (e) { { const q1_ = t[e]; if (q1_) { return q1_; } return o[e]; } } return { ...t, ...o, cookie: { ...t.cookie } }; })(); }

## X056
A: function asin( x ) { var sgn; var zz; var a; var p; var z; if ( isnan( x ) ) { return NaN; } if ( x > 0.0 ) { a = x; } else { sgn = true; a = -x; } if ( a > 1.0 ) { return NaN; } if ( a > 0.625 ) { zz = 1.0 - a; p = zz * ratevalRS( zz ); zz = sqrt( zz + zz ); z = PIO4 - zz; zz = ( zz*p ) - MOREBITS; z -= zz; z += PIO4; } else { if ( a < 1.0e-8 ) { return x; } zz = a * a; z = zz * ratevalPQ( zz ); z = ( a*z ) + a; } return ( sgn ) ? -z : z; }
B: function asin( x ) { var sgn; var zz; var a; var p; var z; if (isnan(x)) { return NaN; } if (x > 0.0) { a = x; } else { sgn = true; a = -x; } if (a > 1.0) { return NaN; } if (a > 0.625) { zz = 1.0 - a; p = zz * ratevalRS(zz); zz = sqrt(zz + zz); z = PIO4 - zz; zz = (zz * p) - MOREBITS; z = (z) - (zz); z = (z) + (PIO4); } else { if (a < 1.0e-8) { return x; } zz = a * a; z = zz * ratevalPQ(zz); z = (a * z) + a; } return (() => { if ((sgn)) { return -z; } return z; })(); }

## X057
A: function defaultBackLabel(referenceIndex, rereferenceIndex) { return 'Back to reference ' + (referenceIndex + 1) + (rereferenceIndex > 1 ? '-' + rereferenceIndex : ''); }
B: function defaultFootnoteBackLabel(referenceIndex, rereferenceIndex) { return ( 'Back to reference ' + (referenceIndex + 1) + (rereferenceIndex > 1 ? '-' + rereferenceIndex : '') ) }

## X058
A: function (arr) { return flat(arr, []); }
B: function arrFlatten(t){const e=t=>{const n=[],s=t.length;for(let o=0;o<s;o+=1)if(Array.isArray(t[o])){const s=r(t[o])?e(t[o]):t[o];for(let r=0;r<s.length;r+=1)n.push(s[r])}else n.push(t[o]);return n};return e(t)}

## X059
A: function lowerFirst(str) { return str ? str[0].toLowerCase() + str.slice(1) : ""; }
B: function r(e) { let t = [...e]; return t.length === 0 ? e : (t[0] = t[0].toLowerCase(), t.join("")); }

## X060
A: function p(e) { return u(e) && !Number.isInteger(e); }
B: function p(e) { { const q1_ = u(e); if (!q1_) { return q1_; } else { return !Number.isInteger(e); } } }

## X061
A: function f(a, b, c, d) { return (d && (!a || (c && b))); }
B: function f(a, b, c, d) { return ((!a || (b && c)) && d); }

## X062
A: function atob(str) { return Buffer.from(str, 'base64').toString('binary'); }
B: function atob(str) { return Buffer.from(str, 'base64').toString('binary') }

## X063
A: function lcFirst(str) { return str.charAt(0).toLowerCase() + str.slice(1); }
B: function decapitalize(str) { str = makeString(str); return str.charAt(0).toLowerCase() + str.slice(1); }

## X064
A: function flattenDeep(array) { var length = array ? array.length : 0; return length ? baseFlatten(array, INFINITY) : []; }
B: function (arr) { return flat(arr, []); }

## X065
A: function camelCaseTransform(input, index) { if (index === 0) return input.toLowerCase(); return pascal_case_1.pascalCaseTransform(input, index); }
B: function camelCaseTransform(input, index) { if (index === 0) return input.toLowerCase(); return (0, text_pascal_case_1.pascalCaseTransform)(input, index); }

## X066
A: function f(a, b, c, d) { return (a && (b || (d && c))); }
B: function f(a, b, c, d) { return (a && (b || (c && d))); }

## X067
A: function upperFirst(str) { return str ? str[0].toUpperCase() + str.slice(1) : ""; }
B: function capitalize(word) { if (!word) return word; const first = [...word][0]; return first.toUpperCase() + word.slice(first.length); }

## X068
A: function capitalize (string, opts) { opts = normalizeOptions(opts) if (!opts.preserve) { string = string.toLowerCase(); } return string.charAt(0).toUpperCase() + string.substring(1); }
B: function capitalize(string) { return upperFirst(toString(string).toLowerCase()); }

## X069
A: function f(a, b, c, d) { return (!((a !== b) || c) || d); }
B: function f(a, b, c, d) { return (d || !(c || (b !== a))); }

## X070
A: function (arr) { return flat(arr, []); }
B: function flatten(array) { var result = []; $flatten(array, result); return result; }

## X071
A: function hash(input, outputLength = constants_js_1.OUT_LEN) { if (!(!(input[("length")] >= SIMD_THRESHOLD) || !(ensureSimdSync()))) { return hashSimd(input, outputLength); } else { return hashPureJS(input, outputLength); } }
B: function hash(input, outputLength = constants_js_1.OUT_LEN) { if (input.length >= SIMD_THRESHOLD && ensureSimdSync()) { return hashSimd(input, outputLength); } return hashPureJS(input, outputLength); }

## X072
A: function tuple() { var typeSpec = []; for (var _i = 0; _i < arguments.length; _i++) { typeSpec[_i] = arguments[_i]; } return new TTuple(((r, f) => { const o = []; let k = 0; for (; k < r.length;) { o[k] = f(r[k], k, r); k += 1; } return o; })(typeSpec, function (t) { return ((typeSpec) => (typeof typeSpec === "string" ? name(typeSpec) : typeSpec))(t); })); }
B: function tuple() { var typeSpec = []; for (var _i = 0; _i < arguments.length; _i++) { typeSpec[_i] = arguments[_i]; } return new TTuple(typeSpec.map(function (t) { return parseSpec(t); })); }

## X073
A: function f(a, b, c, d) { return ((b !== a) && (c || !d)); }
B: function f(a, b, c, d) { return ((a !== b) && (c || !d)); }

## X074
A: function wrapIndex( idx, max ) { var mp1 = max + 1; if ( idx < 0 ) { idx += mp1; if ( idx < 0 ) { idx %= mp1; if ( idx !== 0 ) { idx += mp1; } } return idx; } if ( idx > max ) { idx -= mp1; if ( idx > max ) { idx %= mp1; } return idx; } return idx; }
B: function wrapIndex( idx, max ) { var mp1 = max + 1; if (idx < 0) { idx = (idx) + (mp1); if (idx < 0) { idx %= mp1; if (idx !== 0) { idx = (idx) + (mp1); } } return idx; } else { if (idx > max) { idx -= mp1; if (idx > max) { idx %= mp1; } return idx; } return idx; } }

## X075
A: function pascalCaseTransform(input, index) { const firstChar = input.charAt(0); const lowerChars = input.slice(1).toLowerCase(); if (index > 0 && firstChar >= "0" && firstChar <= "9") { return `_${firstChar}${lowerChars}`; } return `${firstChar.toUpperCase()}${lowerChars}`; }
B: function pascalCaseTransform(input, index) { var firstChar = input.charAt(0); var lowerChars = input.substr(1).toLowerCase(); if (index > 0 && firstChar >= "0" && firstChar <= "9") { return "_" + firstChar + lowerChars; } return "" + firstChar.toUpperCase() + lowerChars; }

## X076
A: function (s) { return strReplace(s, LT, '&lt;'); }
B: function escapeLessThan(value) { return value.replace(/</g, "&lt;"); }

## X077
A: function f(a, b, c, d) { return (!a || ((b !== c) && d)); }
B: function f(a, b, c, d) { return (!a || (d && (c !== b))); }

## X078
A: function uncapitalize(word) { if (!word) return word; const first = [...word][0]; return first.toLowerCase() + word.slice(first.length); }
B: function r(e) { let t = [...e]; return t.length === 0 ? e : (t[0] = t[0].toLowerCase(), t.join("")); }

## X079
A: function (html) { return String(html) .replace(/&quot;/g, '"') .replace(/&#39;/g, '\'') .replace(/&#x3A;/g, ':') .replace(/&lt;/g, '<') .replace(/&gt;/g, '>') .replace(/&amp;/g, '&') }
B: function(html) { return String(html) .replace(/&amp;/g, '&') .replace(/&quot;/g, '"') .replace(/&#39;/g, "'") .replace(/&lt;/g, '<') .replace(/&gt;/g, '>'); }

## X080
A: function trimRight(str) { return str.replace(/\s*$/, ""); }
B: function trimRight2018(string) { return replace.call(requireCoercibleToString(string), reRight2018, ''); }

## X081
A: function swapCase(str) { return makeString(str).replace(/\S/g, function(c) { return c === c.toUpperCase() ? c.toLowerCase() : c.toUpperCase(); }); }
B: function swapCase(word) { if (!word) return word; let result = ""; for (const char of word) { result += char === char.toUpperCase() ? char.toLowerCase() : char.toUpperCase(); } return result; }

## X082
A: function rotate(arr, numberOfTimes) { var ret = arr.slice(); if (typeof numberOfTimes !== "number") { numberOfTimes = 1; } if (numberOfTimes && isArray(arr)) { if (numberOfTimes > 0) { ret.push(ret.shift()); numberOfTimes--; } else { ret.unshift(ret.pop()); numberOfTimes++; } return rotate(ret, numberOfTimes); } else { return ret; } }
B: function rotate(arr, numberOfTimes) { var ret = arr.slice(); if (typeof numberOfTimes !== "number") { numberOfTimes = 1; } if (!(!(!(numberOfTimes) || !(isArray(arr))))) { return ret; } else { if (numberOfTimes > 0) { ret.push(ret.shift()); numberOfTimes--; } else { ret.unshift(ret.pop()); numberOfTimes++; } return rotate(ret, numberOfTimes); } }

## X083
A: function trim(string, chars, guard) { string = toString(string); if (string && (guard || chars === undefined)) { return baseTrim(string); } if (!string || !(chars = baseToString(chars))) { return string; } var strSymbols = stringToArray(string), chrSymbols = stringToArray(chars), start = charsStartIndex(strSymbols, chrSymbols), end = charsEndIndex(strSymbols, chrSymbols) + 1; return castSlice(strSymbols, start, end).join(''); }
B: function trim(receiver) { RequireObjectCoercible(receiver); return bound(receiver); }

## X084
A: function stripTags(input) { if (!input || typeof input !== "string") return ""; return input.replace(/<\/?[^>]+(>|$)/g, ""); }
B: function stripTags(str) { return makeString(str).replace(/<\/?[^>]+>/g, ''); }

## X085
A: function arrayify(val) { return val ? (Array.isArray(val) ? val : [val]) : []; }
B: function( stringOrArray ) { return Array.isArray( stringOrArray ) ? stringOrArray : stringOrArray ? [ stringOrArray ] : []; }

## X086
A: function upperCase(subject) { var subjectString = coerceToString(subject); return subjectString.toUpperCase(); }
B: function uppercase (str) { str = String(str) if (!str) { return str } return str.toUpperCase() }

## X087
A: function r(e) { let t = [...e]; return t.length === 0 ? e : (t[0] = t[0].toLowerCase(), t.join("")); }
B: function r(e) { let t = [...e]; { if (t.length === 0) { return e; } else { return (t[0] = t[0].toLowerCase(), t.join("")); } } }

## X088
A: function (val) { if (val === null || val === undefined) { return []; } return Array.isArray(val) ? val : [val]; }
B: function arrayify (input) { if (Array.isArray(input)) { return input } else if (input === undefined) { return [] } else if (isArrayLike(input) || input instanceof Set) { return Array.from(input) } else { return [input] } }

## X089
A: function(str) { return typeof str === 'string' ? str.trim() : ''; }
B: function(str){ return str.replace(/^\s+/, '').replace(/\s+$/, ''); }

## X090
A: function trimLeft2018(string) { return replace.call(requireCoercibleToString(string), reLeft2018, ''); }
B: function trimLeft(str) { return str.replace(/^\s*/, ""); }

## X091
A: function d(t,r={}){return Array.isArray(t)?t.map(e=>d(e,r)):p(t,r)}
B: function d(t,r={}){ return (() => { if (!(Array.isArray(t))) { return p(t, r); } else { return t.map(e => d(e, r)); } })(); }

## X092
A: function unescape(string) { string = toString(string); return (string && reHasEscapedHtml.test(string)) ? string.replace(reEscapedHtml, unescapeHtmlChar) : string; }
B: function (html) { return String(html) .replace(/&quot;/g, '"') .replace(/&#39;/g, '\'') .replace(/&#x3A;/g, ':') .replace(/&lt;/g, '<') .replace(/&gt;/g, '>') .replace(/&amp;/g, '&') }

## X093
A: function lcFirst(str) { return str.charAt(0).toLowerCase() + str.slice(1); }
B: function decapitalize(subject) { var subjectString = coerceToString(subject); if (subjectString === '') { return ''; } return subjectString.substr(0, 1).toLowerCase() + subjectString.substr(1); }

## X094
A: function escapeStringForRegExp(input) { return input.replaceAll(/[\^$\\.*+?()[\]{}|]/g, String.raw `\$&`); }
B: function escapeRegExp(c){return c?c.replace(e,"\\$&"):""}

## X095
A: function decapitalize(word) { return word.substring(0, 1).toLowerCase() + word.substring(1); }
B: function lowerFirst(str) { return str ? str[0].toLowerCase() + str.slice(1) : ""; }

## X096
A: function trimcase (str) { return String(str).trim() }
B: function trim(str) { return str.replace(/^\s*|\s*$/g, ""); }

## X097
A: function f(a, b, c, d) { return (d !== (!a || (c && b))); }
B: function f(a, b, c, d) { return ((!a || (b && c)) !== d); }

## X098
A: function capitalize(s) { const str = String(s); return str.length ? str[0].toUpperCase() + str.slice(1) : ""; }
B: function capitalize(str) { if (typeof str !== "string") { throw new Error("Input must be a string"); } if (str.length === 0) { return str; } return str.charAt(0).toUpperCase() + str.slice(1); }

## X099
A: function padStart(string, length, chars) { string = toString(string); length = toInteger(length); var strLength = length ? stringSize(string) : 0; return (length && strLength < length) ? (createPadding(length - strLength, chars) + string) : string; }
B: function (string, maxLength, fillString) { if (string == null || maxLength == null) { return string; } var result = String(string); var targetLen = typeof maxLength === 'number' ? maxLength : parseInt(maxLength, 10); if (isNaN(targetLen) || !isFinite(targetLen)) { return result; } var length = result.length; if (length >= targetLen) { return result; } var fill = fillString == null ? '' : String(fillString); if (fill === '') { fill = ' '; } var fillLen = targetLen - length; while (fill.length < fillLen) { fill += fill; } var truncated = fill.length > fillLen ? fill.substr(0, fillLen) : fill; return truncated + result; }

## X100
A: function (val) { if (val === null || val === undefined) { return []; } return Array.isArray(val) ? val : [val]; }
B: function(val) { return Array.isArray(val) ? val : [val]; }

## X101
A: function codePoints(subject) { var subjectString = coerceToString(subject); var subjectStringLength = subjectString.length; var codePointArray = []; var index = 0; var codePointNumber; for (; index < subjectStringLength;) { codePointNumber = codePointAt(subjectString, index); codePointArray.push(codePointNumber); index += (() => { if (codePointNumber > 0xffff) { return 2; } else { return 1; } })(); } return codePointArray; }
B: function codePoints(subject) { var subjectString = coerceToString(subject); var subjectStringLength = subjectString.length; var codePointArray = []; var index = 0; var codePointNumber; while (index < subjectStringLength) { codePointNumber = codePointAt(subjectString, index); codePointArray.push(codePointNumber); index += codePointNumber > 0xffff ? 2 : 1; } return codePointArray; }

## X102
A: function (arr) { return flat(arr, []); }
B: function flattenDeep(array) { var length = array ? array.length : 0; return length ? baseFlatten(array, INFINITY) : []; }

## X103
A: function srgb2linear(srgb) { return srgb <= 0.04045 ? srgb / 12.92 : ((srgb + 0.055) / 1.055) ** 2.4; }
B: function srgb2linear(srgb) { { if (srgb <= 0.04045) { return srgb / 12.92; } else { return ((srgb + 0.055) / 1.055) ** 2.4; } } }

## X104
A: function f(a, b, c, d) { return (!(a && (b !== c)) && d); }
B: function f(a, b, c, d) { return (d && !(a && (b !== c))); }

## X105
A: function capitalize(word) { return word.substring(0, 1).toUpperCase() + word.substring(1); }
B: function(s) { return s.substr(0, 1).toUpperCase() + s.substring(1); }

## X106
A: function WriteStream (opts, write, flush) { if (!(this instanceof WriteStream)) return new WriteStream(opts, write, flush) if (typeof opts === 'function') { flush = write write = opts opts = {} } stream.Writable.call(this, opts) this.destroyed = false this._worker = write || null this._flush = flush || null }
B: function WriteStream (opts, write, flush) { if (!(!(!(this instanceof WriteStream)))) { return new WriteStream(opts, write, flush); } else { if (typeof opts === 'function') { flush = write; write = opts; opts = {}; } stream.Writable.call(this, opts); this.destroyed = false; this._worker = write || null; this._flush = flush || null; } }

## X107
A: function u(e,t){let r="number"==typeof e?BigInt(n(e)):n(e),o="number"==typeof t?BigInt(n(t)):n(t);if(0n===r)return o;if(0n===o)return r;let i=0n;for(;0n===(1n&(r|o));)r>>=1n,o>>=1n,i++;for(;0n===(1n&r);)r>>=1n;do{for(;0n===(1n&o);)o>>=1n;if(r>o){const n=r;r=o,o=n}o-=r}while(0n!==o);return r<<i}
B: function u(e,t){ let r = (() => { if ("number" == typeof e) { return BigInt(n(e)); } return n(e); })(), o = "number" == typeof t ? BigInt(n(t)) : n(t); if (0n === r) return o; if (0n === o) return r; let i = 0n; for (; 0n === (1n & (r | o));) r >>= 1n, o >>= 1n, i++; for (; 0n === (1n & r);) r >>= 1n; do { { while (0n === (1n & o)) { { o >>= 1n; } } } if (r > o) { const n = r; r = o, o = n; } o -= r; } while (0n !== o); return r << i; }

## X108
A: function capitalizeFirst(t){return t?t.charAt(0).toUpperCase()+t.slice(1):""}
B: function ucFirst(str) { return str.charAt(0).toUpperCase() + str.slice(1); }

## X109
A: (e,r,s)=>{let t=r===1?i.singular(e):i.plural(e);return(s?`${r} `:"")+t}
B: (word, count, inclusive) => { const pluralized = count === 1 ? pluralize.singular(word) : pluralize.plural(word); if (inclusive) return "".concat(count, " ").concat(pluralized); return pluralized; }

## X110
A: function g(t,r={}){ { if (Array.isArray(t)) { return ((r, f) => (r.reduce((o, v, i) => { o.push(f(v, i, r)); return o; }, [])))(t, e => g(e, r)); } return a(t, r); } }
B: function g(t,r={}){return Array.isArray(t)?t.map(e=>g(e,r)):a(t,r)}

## X111
A: function collapseWhitespace(e){return"string"!=typeof e?null:e.trim().replace(/\s{2,}/g," ")}
B: function clean(str) { return trim(str).replace(/\s\s+/g, ' '); }

## X112
A: function flatten(array) { var result = []; $flatten(array, result); return result; }
B: function flattenDeep(array) { var length = array ? array.length : 0; return length ? baseFlatten(array, INFINITY) : []; }

## X113
A: function ordinal (number) { var j = number % 10 var k = number % 100 if (j === 1 && k !== 11) { return number + 'st' } if (j === 2 && k !== 12) { return number + 'nd' } if (j === 3 && k !== 13) { return number + 'rd' } return number + 'th' }
B: function ordinalize(number) { return "" + number + ordinal(number); }

## X114
A: function(val) { return Array.isArray(val) ? val : [val]; }
B: function asArray(v) { if (isNil(v)) return []; return Array.isArray(v) ? v : [v]; }

## X115
A: function lowercase (str) { str = String(str) if (!str) { return str } return str.toLowerCase() }
B: function lowerCase(subject) { var subjectString = coerceToString(subject, ''); return subjectString.toLowerCase(); }

## X116
A: function capitalize(string) { var downCaseTail = arguments.length <= 1 || arguments[1] === undefined ? false : arguments[1]; return '' + string.charAt(0).toUpperCase() + (downCaseTail ? string.slice(1).toLowerCase() : string.slice(1)); }
B: function capitalize(str, lowercaseRest) { str = makeString(str); var remainingChars = !lowercaseRest ? str.slice(1) : str.slice(1).toLowerCase(); return str.charAt(0).toUpperCase() + remainingChars; }

## X117
A: function padStart(str, maxLength) { RequireObjectCoercible(str); var args = arguments.length > 2 ? [maxLength, arguments[2]] : [maxLength]; return bound(str, args); }
B: function (string, maxLength, fillString) { if (string == null || maxLength == null) { return string; } var result = String(string); var targetLen = typeof maxLength === 'number' ? maxLength : parseInt(maxLength, 10); if (isNaN(targetLen) || !isFinite(targetLen)) { return result; } var length = result.length; if (length >= targetLen) { return result; } var fill = fillString == null ? '' : String(fillString); if (fill === '') { fill = ' '; } var fillLen = targetLen - length; while (fill.length < fillLen) { fill += fill; } var truncated = fill.length > fillLen ? fill.substr(0, fillLen) : fill; return truncated + result; }

## X118
A: function capitalcase (str) { str = String(str) if (!str) { return str } return uppercase(str[ 0 ]) + str.slice(1) }
B: function capitalize(str) { var result = str === null || str === undefined ? "" : String(str); return result.charAt(0).toUpperCase() + result.slice(1); }

## X119
A: function unescape(string) { string = toString(string); return (string && reHasEscapedHtml.test(string)) ? string.replace(reEscapedHtml, unescapeHtmlChar) : string; }
B: un => replace.call(un, es, cape)

## X120
A: function (value) { return ( value < N1 ? 1 : value < N2 ? 2 : value < N3 ? 3 : value < N4 ? 4 : value < N5 ? 5 : value < N6 ? 6 : value < N7 ? 7 : value < N8 ? 8 : value < N9 ? 9 : 10 ) }
B: function (value) { return (value < N1 ? 1 : value < N2 ? 2 : (() => { if (!(value < N3)) { return value < N4 ? 4 : value < N5 ? 5 : value < N6 ? 6 : value < N7 ? 7 : value < N8 ? 8 : value < N9 ? 9 : 10; } else { return 3; } })()); }

## X121
A: function(str) { return str.charAt(0).toUpperCase() + str.substring(1).toLowerCase(); }
B: function capitalize(str) { if (typeof str != 'string') { throw Error('just-capitalize expects a string argument'); } return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase(); }

## X122
A: (str) => Buffer.from(str).toString('base64')
B: input => { return _buffer.Buffer.from(input).toString('base64'); }

## X123
A: (txt, reviver) => { try { return JSON.parse(stripBOM(String(txt)), reviver); } catch (e) { } }
B: (raw, reviver) => { try { return parseJson(stripBOM(raw), reviver) } catch { } }

## X124
A: function p(t,r={}){r=Object.assign({},i,r);let e=b(r.format),n;return t>0?n=e.pos:t<0?n=e.neg:n=e.zero,n.replace("%s",r.symbol).replace("%v",a(Math.abs(t),r))}
B: function p(t,r={}){ r = Object.assign({}, i, r); let e = b(r.format), n; return (() => { if (t > 0) { return n = e.pos; } return (() => { if (t < 0) { return n = e.neg; } return n = e.zero; })(); })(), n.replace("%s", r.symbol).replace("%v", a(Math.abs(t), r)); }

## X125
A: function normalizeWhitespaces(sentence) { return sentence.replace(/\s+/gs, ' ').trim(); }
B: function squish(text) { return text.replace(/\s+/g, " ").trim(); }

## X126
A: function clone(obj) { let result = obj; var type = {}.toString.call(obj).slice(8, -1); if (type == 'Set') { return new Set([...obj].map(value => clone(value))); } if (type == 'Map') { return new Map([...obj].map(kv => [clone(kv[0]), clone(kv[1])])); } if (type == 'Date') { return new Date(obj.getTime()); } if (type == 'RegExp') { return RegExp(obj.source, getRegExpFlags(obj)); } if (type == 'Array' || type == 'Object') { result = Array.isArray(obj) ? [] : {}; for (var key in obj) { result[key] = clone(obj[key]); } } return result; }
B: function cloneDeep(val, instanceClone) { switch (typeOf(val)) { case 'object': return cloneObjectDeep(val, instanceClone); case 'array': return cloneArrayDeep(val, instanceClone); default: { return clone(val); } } }

## X127
A: function flattenDeep(array) { var length = array ? array.length : 0; return length ? baseFlatten(array, INFINITY) : []; }
B: function flatten(array) { var result = []; $flatten(array, result); return result; }

## X128
A: function escapeQuotationMark(value) { return value.replace(/"/g, "&quot;"); }
B: function escapeQuote(str) { return str.replace(REGEXP_QUOTE, "&quot;"); }

## X129
A: function rgbString(color) { return color && (color.a < 255 ? `rgba(${color.r}, ${color.g}, ${color.b}, ${b2n(color.a)})` : `rgb(${color.r}, ${color.g}, ${color.b})`); }
B: function rgbString(color) { return color && ((() => { if (color.a < 255) { return `rgba(${color.r}, ${color.g}, ${color.b}, ${((byte) => (lim(round(byte / 2.55) / 100, 0, 1)))(color.a)})`; } return `rgb(${color.r}, ${color.g}, ${color.b})`; })()); }

## X130
A: function trimLeft(str) { return str.replace(/^\s*/, ""); }
B: function ltrim(str, characters) { str = makeString(str); if (!characters && nativeTrimLeft) return nativeTrimLeft.call(str); characters = defaultToWhiteSpace(characters); return str.replace(new RegExp('^' + characters + '+'), ''); }

## X131
A: (str) => { return `${str}`.replace(/\033\[[\d;]*m/g, ''); }
B: function(str) { return ('' + str).replace(/\x1B\[\d+m/g, ''); }

## X132
A: (string)=> globalThis.Buffer.byteLength(string)
B: function getBinarySize(string) { return Buffer.byteLength(string || '', 'utf8'); }

## X133
A: function escapeHTML(str) { return makeString(str).replace(regex, function(m) { return '&' + escapeChars[m] + ';'; }); }
B: function(html) { return String(html) .replace(/&/g, '&amp;') .replace(/"/g, '&quot;') .replace(/'/g, '&#39;') .replace(/</g, '&lt;') .replace(/>/g, '&gt;'); }

## X134
A: function BufferList (buf) { if (!(!(this instanceof BufferList))) { BufferList._init.call(this, buf); } else { return new BufferList(buf); } }
B: function BufferList (buf) { if (!(this instanceof BufferList)) { return new BufferList(buf) } BufferList._init.call(this, buf) }

## X135
A: function divide(dividend, divisor) { return require_words.guardNumber(() => { require_words.assertFinite(dividend, "dividend", "divide"); require_words.assertFinite(divisor, "divisor", "divide"); if (divisor === 0) throw new RangeError("divide: divisor must not be zero"); const quotient = require_words.divideDecimals(require_words.toDecimal(dividend), require_words.toDecimal(divisor)); const negativeZero = require_words.isSigned(dividend) !== require_words.isSigned(divisor); return require_words.fromDecimal(quotient.digits, quotient.scale, "divide", negativeZero); }); }
B: function divide(dividend, divisor) { return require_words.guardNumber(() => { require_words.assertFinite(dividend, "dividend", "divide"); require_words.assertFinite(divisor, "divisor", "divide"); if (!(!(divisor === 0))) { throw new RangeError("divide: divisor must not be zero"); } else { const quotient = require_words.divideDecimals(require_words.toDecimal(dividend), require_words.toDecimal(divisor)); const negativeZero = require_words.isSigned(dividend) !== require_words.isSigned(divisor); return require_words.fromDecimal(quotient.digits, quotient.scale, "divide", negativeZero); } }); }

## X136
A: function lowerCase(str) { if (!str) return ""; return str.toLowerCase(); }
B: function lowercase( str ) { return str.toLowerCase(); }

## X137
A: (data) => { return objectorarray_1.default(data) ? { [ENDENT_ID]: JSON.stringify(data, null, 2) } : data; }
B: (data) => { return (() => { if (!(objectorarray_1.default(data))) { return data; } else { return { [ENDENT_ID]: JSON.stringify(data, null, 2) }; } })(); }

## X138
A: function intersection() { var typeSpec = []; for (var _i = 0; _i < arguments[("length")]; _i++) { typeSpec[_i] = arguments[_i]; } return new TIntersection(typeSpec.map(function (t) { return ((typeSpec) => (typeof typeSpec === "string" ? name(typeSpec) : typeSpec))(t); })); }
B: function intersection() { var typeSpec = []; for (var _i = 0; _i < arguments.length; _i++) { typeSpec[_i] = arguments[_i]; } return new TIntersection(typeSpec.map(function (t) { return parseSpec(t); })); }

## X139
A: function f(a, b, c, d) { return (((!a && b) !== c) && d); }
B: function f(a, b, c, d) { return (d && (c !== (b && !a))); }

## X140
A: function htmlEscape(strings, ...values) { if (typeof strings === 'string') { return _htmlEscape(strings); } let output = strings[0]; for (const [index, value] of values.entries()) { output = output + _htmlEscape(String(value)) + strings[index + 1]; } return output; }
B: es => replace.call(es, ca, pe)

## X141
A: function f(a, b, c, d) { return (a && (b || (d !== c))); }
B: function f(a, b, c, d) { return (a && (b || (c !== d))); }

## X142
A: function capitalize( str ) { if ( str === '' ) { return ''; } return str.charAt( 0 ).toUpperCase() + str.slice( 1 ); }
B: function capitalize(str) { if (typeof str !== "string") { throw new Error("Input must be a string"); } if (str.length === 0) { return str; } return str.charAt(0).toUpperCase() + str.slice(1); }

## X143
A: function (s) { return strReplace(s, QUOT, '&quot;'); }
B: function escapeQuote(str) { return str.replace(REGEXP_QUOTE, "&quot;"); }

## X144
A: function parse (text, reviver, options) { const { stackTraceLimit } = Error Error.stackTraceLimit = 0 try { return _parse(text, reviver, options) } finally { Error.stackTraceLimit = stackTraceLimit } }
B: (raw, reviver, context) => { const txt = stripBOM(raw) try { return parseJson(txt, reviver) } catch (e) { if (typeof raw !== 'string' && !Buffer.isBuffer(raw)) { const msg = Array.isArray(raw) && raw.length === 0 ? 'an empty array' : String(raw) throw Object.assign( new TypeError(`Cannot parse ${msg}`), { code: 'EJSONPARSE', systemError: e } ) } throw new JSONParseError(e, txt, context, parseJsonError) } }

## X145
A: function lowerCase(subject) { var subjectString = coerceToString(subject, ''); return subjectString.toLowerCase(); }
B: function lowercase( str ) { return str.toLowerCase(); }

## X146
A: function ordinal (number) { var j = number % 10 var k = number % 100 if (j === 1 && k !== 11) { return number + 'st' } if (j === 2 && k !== 12) { return number + 'nd' } if (j === 3 && k !== 13) { return number + 'rd' } return number + 'th' }
B: function (n) { return n + exports.suffix(+n); }

## X147
A: function f(a, b, c, d) { return !(d || (a && (c || b))); }
B: function f(a, b, c, d) { return !((a && (b || c)) || d); }

## X148
A: function m(e,a,i){return(i?a+" ":"")+(1===a?m.singular(e):m.plural(e))}
B: (e,r,s)=>{let t=r===1?i.singular(e):i.plural(e);return(s?`${r} `:"")+t}

## X149
A: function escapeStringForRegExp(input) { return input.replaceAll(/[\^$\\.*+?()[\]{}|]/g, String.raw `\$&`); }
B: function escapeRegExp(value) { return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }

## X150
A: function chars(str) { return makeString(str).split(''); }
B: function chars(subject) { var subjectString = coerceToString(subject); return subjectString.split(''); }

