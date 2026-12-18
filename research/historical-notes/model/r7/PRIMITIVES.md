# R7 primitives: exact JavaScript (node v24.14, V8) behaviour, for the Rust runtime crate (model/r8)

Source of truth: `model/r7/prims.mjs` (each primitive = a thin call of the real runtime; 46 primitives, 56 typed variants).
Reference mapping (Python, checked bit-exact vs node on >= 2,000 aimed + 4,500 random inputs each): `model/r7/jsrt7_new.py` (+ `out/casefix.json`).
Test cases with node's answers (reuse them for Rust): `model/r7/out/cases/<prim>.jsonl` (made by `ts/gencases.mjs <seed>`; wire: numbers as 16 hex chars of the big-endian f64 or "NaN", strings as JSON strings, undefined as {"u":1}, records as [[key,value],..] in insertion order, result `w` = {v:..} or {e:"RangeError"}).
Status table: `out/check_prims.json`. First run: 3 differed (toUpperCase, toLowerCase, pow). After fix only `m_pow` is UNSAFE.

## Value model
- Numbers = f64. Strings = UTF-16 code unit sequences (lone surrogates are legal; length, indices, slice, charAt, sort all by code unit). In Rust use Vec<u16> (or a wrapper), NOT str.
- Lists homogeneous (num or str). Records = plain objects.
- Index/count arguments go through ToIntegerOrInfinity: NaN -> 0, +-Infinity stay, otherwise truncate toward zero (-0.5 -> 0). Relative indices (slice, fill, at): negative -> max(len+i, 0); -Infinity -> 0; +Infinity -> len; else min(i, len).

## String (s = string, n = number)
| prim | signature | notes |
|---|---|---|
| s_slice(s,a,b) | s,n,n -> s | relative indices as above; empty if from >= to |
| s_substring(s,a,b) | s,n,n -> s | NaN and negatives -> 0 (not relative), clamp to len, then SWAP if a > b |
| s_trim / s_trimStart / s_trimEnd | s -> s | whitespace set = \t \n \v \f \r space U+00A0 U+1680 U+2000-U+200A U+2028 U+2029 U+202F U+205F U+3000 U+FEFF. NOT trimmed: U+180E, U+200B, U+0085, U+001C-U+001F (Rust `trim()`/Python `strip()` differ: they trim U+0085 and U+001C-1F, and Rust does not trim U+FEFF) |
| s_toUpperCase / s_toLowerCase | s -> s | full Unicode (not ASCII only), special casing: 'ß'.toUpperCase()='SS', 'ŉ' -> 'ʼN', 'İ'.toLowerCase()='i̇' (2 units), final sigma: 'ΑΣ'.toLowerCase()='ας' (Σ at end of word after a cased letter becomes ς). Works on code points, lone surrogates unchanged. Unicode version of node 24 is newer than Python 3.12: 110 code points differ (U+019B, U+0264, U+1C89/1C8A, U+A7CB-A7DC, U+10D50-10D85, U+16EA0-16ED3 ...). Rust std (check its Unicode version) may also differ: the exact list is in `out/casefix.json`, full node dump in `out/case_js.json` (made by `ts/casescan.mjs`). New cased letters also count as "cased" for the final-sigma rule |
| s_indexOf / s_lastIndexOf(s,t) | s,s -> n | by code unit, from start/end; empty t: indexOf = 0, lastIndexOf = len |
| s_includes / s_startsWith / s_endsWith | s,s -> b | empty t -> true |
| s_split(s,t) | s,s -> L<s> | t = "" splits into single code units (surrogate halves separate), and "".split("") = []; "".split("x") = [""]; no regex |
| s_replace(s,a,b) | s,s,s -> s | FIRST match only, string pattern (no regex). The replacement string is special: `$$`->`$`, `$&`->matched text, `` $` ``->text before the match, `$'`->text after; other `$x` (incl `$1`, `$<x>`) stay literal. Empty pattern matches at 0 |
| s_replaceAll(s,a,b) | s,s,s -> s | all non-overlapping matches left to right; after a match the search restarts at pos + max(1, len(a)); empty pattern matches before every unit and at the end ("abc" -> "-a-b-c-"); same `$` rules |
| s_padStart / s_padEnd(s,n,f) | s,n,s -> s | maxLength = ToLength(n) (NaN/negative -> 0); if <= len or f == "" -> s unchanged; filler repeated and cut to exact length; maxLength > 536870888 THROWS RangeError |
| s_repeat(s,n) | s,n -> s | n = ToIntegerOrInfinity; n < 0 or +-Infinity THROWS RangeError; n=0 or s="" -> ""; result length > 536870888 throws RangeError. 1.9 -> 1, NaN -> 0 |
| s_charAt(s,i) | s,n -> s | i truncated; out of range -> "" |
| s_charCodeAt(s,i) | s,n -> n | code unit as f64; out of range -> NaN |

## Array (E = num | str; variants `name:n` and `name:s`; all return COPIES, input never changed)
| prim | notes |
|---|---|
| a_slice(l,a,b) | relative indices as above |
| a_concat(l,m) | |
| a_indexOf(l,x) | strict equality: NaN never found (-1); -0 equals 0 |
| a_includes(l,x) | SameValueZero: NaN IS found; -0 equals 0 |
| a_join(l,sep) | numbers converted with JS Number::toString (shortest round-trip digits; "1e+21" from 1e21, "1e-7" below 1e-6, 0.000001 stays decimal, -0 -> "0", NaN -> "NaN", Infinity -> "Infinity", integers up to 1e21 printed in full e.g. 123456789012345680000); no trailing separator; empty list -> "" |
| a_reverse(l) | toReversed |
| a_sort(l) | toSorted() with DEFAULT order: elements converted to strings and compared by code unit. Numbers sort as TEXT: [10,9,1,100] -> [1,10,100,9]; [-1,-10] -> [-1,-10]; NaN -> "NaN" sorts among strings; -0 and 0 both "0" (stable, so order kept). Stable sort |
| a_at(l,i) | i truncated, negative from end; out of range -> undefined (NOT a core value: our evaluator treats it as an error, so programs only use it behind a range check) |
| a_flat(l) | one level, L<L<E>> -> L<E> |
| a_fill(l,v,a,b) | copy with v written on [a,b) (relative indices) |

## Math / Number (all f64)
| prim | notes |
|---|---|
| m_min / m_max(a,b) | any NaN -> NaN; min(-0, 0) = -0; max(-0, 0) = 0 (two-argument form only) |
| m_abs | abs(-0) = 0 |
| m_round | ties go toward +Infinity: round(2.5)=3, round(-2.5)=-2, round(0.5)=1, round(-0.5)=-0; round(0.49999999999999994)=0 (NOT floor(x+0.5)); keeps -0 for -0.5 <= x < 0; big values (>= 2^52) unchanged |
| m_trunc | trunc(-0.5) = -0 |
| m_ceil | ceil(-0.5) = -0 |
| m_floor | floor(-0) = -0 (same as core idea `floor`, not a separate token) |
| m_sign | sign(-0) = -0, sign(NaN) = NaN |
| m_sqrt | sqrt(-1) = NaN, sqrt(-0) = -0 |
| m_pow | UNSAFE (see below). Special cases: pow(x,+-0) = 1 even for NaN; pow(+-1,+-Infinity) = NaN (C pow gives 1); pow(neg, non-integer) = NaN; pow(0,-1)=Infinity, pow(-0,-1)=-Infinity (odd integer exponent), overflow -> +-Infinity (no exception) |
| n_isInteger | finite and whole; 1e300 true, Infinity false, NaN false |
| n_isFinite / n_isNaN | Number versions: no coercion, only numbers occur |

## UNSAFE: Math.pow
V8 does not use the C library pow: results differ in the LAST BIT from libm on rare inputs (6 of 3,537 aimed inputs, 1 of 4,500 random inputs differ with Python's math.pow; Rust `f64::powf` calls libm/LLVM and has the same risk). Examples (hex f64): pow(0x444b1ae4d6e2ef50, 6) JS = ...a03f, libm = ...a040; pow(MAX_VALUE, 0.5) JS = 0x5fefffffffffffff, libm = 0x5ff0000000000000. Removed from the decoder vocabulary. A Rust crate would need a port of V8's ieee754::pow (fdlibm) to use it. sqrt is exact and safe.

## Object (plain records, key order = JS order)
- o_keys / o_values / o_entries: integer-like keys (canonical array indices "0".."4294967294", no leading zeros, no sign, no ".") come FIRST in ascending numeric order, then the other keys in insertion order. "01", "-1", "1.5", "4294967295" are NOT index keys. Duplicate key keeps first position, last value. In our core records have fixed field names, so only matters for generic use.
- o_values returns values in that order. o_entries returns [key, value] pairs (mixed list: no core type, so it is NOT a decoder token; mapping checked only).

## Errors
Only RangeError from s_repeat / s_padStart / s_padEnd (see limits) and `undefined` from a_at are non-values. The real functions we migrate never throw (READ checks), so a program that would throw on a checked input is rejected.

## Decoder tokens (vocabulary appended after the m16c tokens)
`P:<name>` for 52 typed variants (all except m_floor, m_pow, o_entries) + `P:o_keys@<record type>` and `P:o_values@<record type>` (homogeneous records only). Extra literals: numbers -2 8 9 20 24 255 1000 1.5 0.1 6 16 Infinity -Infinity; strings _ . ... \n \t $ & 0 A z ", " / " < > ' ( ) = e.
