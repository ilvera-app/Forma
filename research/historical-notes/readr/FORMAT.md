# readr wish file format (`readr-wish/1`)

One JSON file per module (a `.ts` file or a module folder). It holds the module's exact outside behaviour:
for every exported function, its types and a list of (input, outcome) cases. Nothing about inner structure
(helpers, files, libraries) is in it. All values are language-neutral (no JavaScript-only text forms).

## 1. Top level
```
{
  "format": "readr-wish/1",
  "module": "tests/m16_cart",               // path as given to read.js
  "functions": [ FUNCTION, ... ],            // recorded exported functions
  "values":    [ {"name": "TAX_RATE", "value": VALUE}, ... ],   // exported constants (plain data only)
  "cant":      [ {"name": "logged", "reason": "outside world: not handled yet: global \"console\"", "found_by": "static scan"|"run"}, ... ],
  "skipped":   [ {"name": "User", "reason": "type only (no behaviour)"} ],
  "type_errors": [ "file.ts:12 message", ... ]   // TypeScript errors in the module (information only)
}
```
Every exported name is in exactly one of `functions`, `values`, `cant`, `skipped`. A refused function ("visible can't") is never run silently.

## 2. FUNCTION
```
{ "name": "truncate", "file": "t01_strutil.ts",
  "params":  [ {"name": "s", "type": TYPE, "optional": false}, ... ],
  "returns": TYPE,
  "cases":   [ {"in": [VALUE, ...], "out": OUTCOME}, ... ],
  "dropped_hang": 0,      // inputs where the original did not finish in 2 s (not recorded)
  "dropped_big": 0,       // inputs whose outcome was over 400,000 characters of JSON (not recorded)
  "notes": [ ... ]        // optional, e.g. "changes module object ... (kept only if the run-order check finds no hidden state)"
}
```
`in` always has one VALUE per parameter (an omitted optional argument is given as `{"undef":true}`).

## 3. VALUE (exact encoding; one key says the kind)
| kind | form | notes |
|---|---|---|
| number | `{"n": "3ff0000000000000"}` | IEEE-754 double, 16 lowercase hex digits, big-endian bits. `-0` = `8000000000000000`. Every NaN is written `7ff8000000000000` (NaN payload is not behaviour). |
| boolean | `{"b": true}` | |
| text | `{"s": [104, 105]}` | the string as **UTF-16 code units** (0..65535), so lone surrogates and emoji (two units) are exact. |
| list | `{"a": [VALUE, ...]}` | a JS array. A hole would be `{"other":"hole"}` (never accepted). |
| record | `{"r": {"field": VALUE, ...}}` | a plain object. Field names are JSON strings. A missing optional field is ABSENT; a field present with value undefined is `{"undef":true}`. In inputs the field order is the order the function sees; in outcomes field order is NOT compared. |
| null | `{"null": true}` | |
| undefined | `{"undef": true}` | |

Anything else (functions, Map, Set, Date, class instances, cycles, bigint, symbol) is `{"other": "..."}`; a function whose
inputs or outcomes would need it is refused (not handled yet).

## 4. OUTCOME
```
{"ret": VALUE}                              // returned normally (absent when the declared return type is void)
{"throw": {"user":   {"name": "RangeError", "message": [UTF-16 units]}}}   // code did: throw new X(message); name and message compared exactly
{"throw": {"engine": "TypeError"}}          // the runtime itself threw (e.g. null.x, s.repeat(-1), stack overflow); only the name is compared
{"throw": {"value": VALUE}}                 // throw of a non-Error value
+ optional "mut": [[argIndex, VALUE_AFTER], ...]   // arguments the call CHANGED (in-place), with their full value afterwards
```
No `mut` = the call did not change any argument. Two outcomes are equal when their canonical JSON (record keys sorted) is equal;
this compares every double bit for bit (+0 vs -0 differ, all NaN equal) and every string unit by unit.

## 5. TYPE
`{"t":"number"}` `{"t":"boolean"}` `{"t":"string"}` `{"t":"null"}` `{"t":"undefined"}` `{"t":"void"}` (return only) `{"t":"never"}`
`{"t":"lit","v":VALUE}` (literal type, e.g. 'N') · `{"t":"array","of":TYPE}` · `{"t":"tuple","of":[TYPE,...]}`
`{"t":"record","fields":[{"name":"email","type":TYPE,"optional":true}, ...]}` · `{"t":"union","of":[TYPE,...]}`.
An optional parameter's type always includes `{"t":"undefined"}`. Not handled yet (function refused): any/unknown, generics, callbacks,
index-signature dictionaries, Map/Set/Date/class instances, enums, bigint, rest parameters, overloads, async, generators.

## 6. Outside world (refused, "visible can't")
Static scan of all code the export can reach in the module (helpers, constants, other files): any global not in a small pure list
(console, process, Date, fetch, timers, globalThis, Intl, ...), `Math.random`, locale methods (localeCompare, toLocale*),
`.constructor` / `__proto__`, imports of libraries or files outside the module, declared-only names, assignment to module `let/var`.
Run-time guard (second line): the sandbox traps the same names; code-from-text (eval/Function) and ReferenceError refuse the function;
a fresh run of all cases in reverse order and then forward again must give the same answers, else "hidden state".

## 7. Python mapping used by `py_replay.py` (driver detail, not part of the wish)
number -> float (a returned int is accepted and converted exactly like float(int); bool is NOT a number) · boolean -> bool ·
text -> str (UTF-16 decoded with surrogatepass: pairs joined, lone surrogates kept) · list -> list (tuple accepted) · record -> dict ·
null -> None. undefined -> None when the function's types mention undefined but never null; otherwise `readr_rt.UNDEF`.
Errors: `readr_rt.JSError(name, message)` = user error, `readr_rt.EngineError(name)` = engine error, `readr_rt.JSThrow(v)` = thrown value;
Python TypeError/AttributeError count as engine TypeError, RecursionError as engine RangeError; any other exception never matches.
Function lookup: same name, else snake_case of it.
