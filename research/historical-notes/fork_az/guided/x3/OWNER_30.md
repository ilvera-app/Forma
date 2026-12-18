# Two small codes, same job (30 questions)

How to answer, plain: for each question write A, B, or either.
"A" means: I like code A better. "either" means: no difference for me.
Both codes do the SAME thing. Only the writing is different. Take your time. No wrong answer.
(Reply like: 1 A, 2 either, 3 B ...)

## Question 1
Code A:
```
function escapeStringForRegExp(input) { return input.replaceAll(/[\^$\\.*+?()[\]{}|]/g, String.raw `\$&`); }
```
Code B:
```
function escapeRegExp(value) { return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
```
Which do you prefer? A / B / either

## Question 2
Code A:
```
function (s) { return strReplace(s, LT, '&lt;'); }
```
Code B:
```
function escapeLessThan(value) { return value.replace(/</g, "&lt;"); }
```
Which do you prefer? A / B / either

## Question 3
Code A:
```
function g(e) { return u(e) && e < 0; }
```
Code B:
```
function g(e) { { const q1_ = u(e); if (!q1_) { return q1_; } else { return e < 0; } } }
```
Which do you prefer? A / B / either

## Question 4
Code A:
```
function upperCase(str) { if (!str) return ""; return str.toUpperCase(); }
```
Code B:
```
function uppercase (str) { str = String(str) if (!str) { return str } return str.toUpperCase() }
```
Which do you prefer? A / B / either

## Question 5
Code A:
```
function capitalize(word) { return word.substring(0, 1).toUpperCase() + word.substring(1); }
```
Code B:
```
function(s) { return s.substr(0, 1).toUpperCase() + s.substring(1); }
```
Which do you prefer? A / B / either

## Question 6
Code A:
```
function f(a, b, c, d) { return (!((a !== b) || c) || d); }
```
Code B:
```
function f(a, b, c, d) { return (d || !(c || (b !== a))); }
```
Which do you prefer? A / B / either

## Question 7
Code A:
```
function capitalize (string, opts) { opts = normalizeOptions(opts) if (!opts.preserve) { string = string.toLowerCase(); } return string.charAt(0).toUpperCase() + string.substring(1); }
```
Code B:
```
function capitalize(string) { return upperFirst(toString(string).toLowerCase()); }
```
Which do you prefer? A / B / either

## Question 8
Code A:
```
function f(a, b, c, d) { return (d && (!a || (c && b))); }
```
Code B:
```
function f(a, b, c, d) { return ((!a || (b && c)) && d); }
```
Which do you prefer? A / B / either

## Question 9
Code A:
```
function makeOrReuse(obj, prop, className) { if (!(obj[prop] != null)) { return obj[prop] = makeTmpDir(obj, prop, className); } else { return obj[prop]; } }
```
Code B:
```
function makeOrReuse(obj, prop, className) { if (obj[prop] != null) { return obj[prop] } return obj[prop] = makeTmpDir(obj, prop, className) }
```
Which do you prefer? A / B / either

## Question 10
Code A:
```
function f(a, b, c, d) { return ((a !== (c || b)) || d); }
```
Code B:
```
function f(a, b, c, d) { return ((a !== (b || c)) || d); }
```
Which do you prefer? A / B / either

## Question 11
Code A:
```
function trimLeft2018(string) { return replace.call(requireCoercibleToString(string), reLeft2018, ''); }
```
Code B:
```
function trimLeft(str) { return str.replace(/^\s*/, ""); }
```
Which do you prefer? A / B / either

## Question 12
Code A:
```
function (val) { if (val === null || val === undefined) { return []; } return Array.isArray(val) ? val : [val]; }
```
Code B:
```
function arrayify (input) { if (Array.isArray(input)) { return input } else if (input === undefined) { return [] } else if (isArrayLike(input) || input instanceof Set) { return Array.from(input) } else { return [input] } }
```
Which do you prefer? A / B / either

## Question 13
Code A:
```
function f(a, b, c, d) { return !(d || (a && (c || b))); }
```
Code B:
```
function f(a, b, c, d) { return !((a && (b || c)) || d); }
```
Which do you prefer? A / B / either

## Question 14
Code A:
```
function arrayify(val) { return val ? (Array.isArray(val) ? val : [val]) : []; }
```
Code B:
```
function( stringOrArray ) { return Array.isArray( stringOrArray ) ? stringOrArray : stringOrArray ? [ stringOrArray ] : []; }
```
Which do you prefer? A / B / either

## Question 15
Code A:
```
function(readStream, options) { if (!(!(!(readStream)))) { return new LineStream(options); } else { return createLineStream(readStream, options); } }
```
Code B:
```
function(readStream, options) { if (readStream) { return createLineStream(readStream, options); } else { return new LineStream(options); } }
```
Which do you prefer? A / B / either

## Question 16
Code A:
```
un => replace.call(un, es, cape)
```
Code B:
```
function (html) { return String(html) .replace(/&quot;/g, '"') .replace(/&#39;/g, '\'') .replace(/&#x3A;/g, ':') .replace(/&lt;/g, '<') .replace(/&gt;/g, '>') .replace(/&amp;/g, '&') }
```
Which do you prefer? A / B / either

## Question 17
Code A:
```
function capitalize(s) { const str = String(s); return str.length ? str[0].toUpperCase() + str.slice(1) : ""; }
```
Code B:
```
function capitalize(str) { if (typeof str !== "string") { throw new Error("Input must be a string"); } if (str.length === 0) { return str; } return str.charAt(0).toUpperCase() + str.slice(1); }
```
Which do you prefer? A / B / either

## Question 18
Code A:
```
function capitalize(string) { var downCaseTail = arguments.length <= 1 || arguments[1] === undefined ? false : arguments[1]; return '' + string.charAt(0).toUpperCase() + (downCaseTail ? string.slice(1).toLowerCase() : string.slice(1)); }
```
Code B:
```
function capitalize(str, lowercaseRest) { str = makeString(str); var remainingChars = !lowercaseRest ? str.slice(1) : str.slice(1).toLowerCase(); return str.charAt(0).toUpperCase() + remainingChars; }
```
Which do you prefer? A / B / either

## Question 19
Code A:
```
(string)=> globalThis.Buffer.byteLength(string)
```
Code B:
```
function getBinarySize(string) { return Buffer.byteLength(string || '', 'utf8'); }
```
Which do you prefer? A / B / either

## Question 20
Code A:
```
function(html) { return String(html) .replace(/&amp;/g, '&') .replace(/&quot;/g, '"') .replace(/&#39;/g, "'") .replace(/&lt;/g, '<') .replace(/&gt;/g, '>'); }
```
Code B:
```
function unescape(string) { string = toString(string); return (string && reHasEscapedHtml.test(string)) ? string.replace(reEscapedHtml, unescapeHtmlChar) : string; }
```
Which do you prefer? A / B / either

## Question 21
Code A:
```
function escapeHTML(str) { return makeString(str).replace(regex, function(m) { return '&' + escapeChars[m] + ';'; }); }
```
Code B:
```
function(html) { return String(html) .replace(/&/g, '&amp;') .replace(/"/g, '&quot;') .replace(/'/g, '&#39;') .replace(/</g, '&lt;') .replace(/>/g, '&gt;'); }
```
Which do you prefer? A / B / either

## Question 22
Code A:
```
function m(e,a,i){return(i?a+" ":"")+(1===a?m.singular(e):m.plural(e))}
```
Code B:
```
(e,r,s)=>{let t=r===1?i.singular(e):i.plural(e);return(s?`${r} `:"")+t}
```
Which do you prefer? A / B / either

## Question 23
Code A:
```
function(str) { return typeof str === 'string' ? str.trim() : ''; }
```
Code B:
```
function(str){ return str.replace(/^\s+/, '').replace(/\s+$/, ''); }
```
Which do you prefer? A / B / either

## Question 24
Code A:
```
function toSpaceCase(string) { return clean(string).replace(/[\W_]+(.|$)/g, function (matches, match) { return match ? ' ' + match : '' }).trim() }
```
Code B:
```
function spaceCaseIt(str) { return no_1.noCaseIt(str) .replace(/[\W_]+(.|$)/g, function (matches, match) { return (match ? " " + match : ""); }) .trim(); }
```
Which do you prefer? A / B / either

## Question 25
Code A:
```
(data) => { return objectorarray_1.default(data) ? { [ENDENT_ID]: JSON.stringify(data, null, 2) } : data; }
```
Code B:
```
(data) => { return (() => { if (!(objectorarray_1.default(data))) { return data; } else { return { [ENDENT_ID]: JSON.stringify(data, null, 2) }; } })(); }
```
Which do you prefer? A / B / either

## Question 26
Code A:
```
function lcFirst(str) { return str.charAt(0).toLowerCase() + str.slice(1); }
```
Code B:
```
function decapitalize(str) { str = makeString(str); return str.charAt(0).toLowerCase() + str.slice(1); }
```
Which do you prefer? A / B / either

## Question 27
Code A:
```
(txt, reviver) => { try { return JSON.parse(stripBOM(String(txt)), reviver); } catch (e) { } }
```
Code B:
```
(raw, reviver) => { try { return parseJson(stripBOM(raw), reviver) } catch { } }
```
Which do you prefer? A / B / either

## Question 28
Code A:
```
function(e){let n=i(e);return n.length>0?n.map(([e,n])=>`${e}:${n}`).join(";"):void 0}
```
Code B:
```
function(e){ let n = i(e); return (() => { if (n.length > 0) { return ((r, f) => { const o = []; let k = 0; while (k < r.length) { o[k] = f(r[k], k, r); k += 1; } return o; })(n, ([e, n]) => `${e}:${n}`).join(";"); } return void 0; })(); }
```
Which do you prefer? A / B / either

## Question 29
Code A:
```
function escapeHTML(str) { return makeString(str).replace(regex, function(m) { return '&' + escapeChars[m] + ';'; }); }
```
Code B:
```
es => replace.call(es, ca, pe)
```
Which do you prefer? A / B / either

## Question 30
Code A:
```
function f(a, b, c, d) { return (d !== (!a || (c && b))); }
```
Code B:
```
function f(a, b, c, d) { return ((!a || (b && c)) !== d); }
```
Which do you prefer? A / B / either

