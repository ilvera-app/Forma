# LW1: the concept language (spec for src1; v1.1, final of this run)
Status: working spec. Evaluator = lw1/ts/lw1.mjs (the reference meaning). Lifter test tool = lw1/ts/lift.mjs (src1 may reuse or replace it).
A program = a MODULE = list of statements (S). A concept term is plain JSON arrays: ["tag", ...args]. No source text. Names of nodes are language-free.

## Values (the exact JS domain, as the owner asked: as wide as real code)
undefined, null, boolean, number (f64), string (UTF-16 code units), bigint, array (mutable, ordered), object (mutable, string keys, own/inherited), function (closure), Map, Set, RegExp, Date, Error values, and opaque foreign values (dependency black boxes).
Equality, order, coercion, key order, NaN, -0, surrogates: exactly as the real JS runtime (the evaluator calls the real runtime for each primitive; every primitive is tested, see PASS_LINES.md).

## Expressions (E)
- ["num", x]  x = number | "NaN" | "Infinity" | "-Infinity" | "-0";  ["str", s]; ["bool", b]; ["null"]; ["undef"]; ["bigint", "123"]
- ["regex", source, flags]    a regular-expression value (new object each evaluation). Matching = runtime primitives below.
- ["var", name]  ["this"]  ["args"]  (the argument list of the current call)
- ["tpl", [str...], [E...]]   string building: strings and ToString of each E, interleaved
- ["arr", [item...]]  item = E | ["spread", E] | ["hole"]
- ["obj", [prop...]]  prop = ["kv", keyE, E] | ["spread", E] | ["getter", keyE, Fn] | ["setter", keyE, Fn]
- ["fn", Fn]  closure value.  Fn = {"name": s|null, "params": [Param], "body": [S] | E, "arrow": bool, "exprBody": bool}; Param = {"pat": P, "def": E|null, "rest": bool}
- ["un", op, E]  op: neg pos not bitnot typeof void
- ["bin", op, E, E]  op: add(js plus: number add or string concat) sub mul div mod pow band bor bxor shl shr ushr lt le gt ge seq(===) sne leq(==) lne in instanceof
- ["and", E, E] ["or", E, E] ["nullish", E, E] ["cond", E, E, E]   (short circuit)
- ["get", E, keyE, opt]   member read; keyE is ["str", name] for a fixed name; opt = true for optional chaining (?.)
- ["call", E, [arg...], opt]   call a function value (this = undefined); arg = E | ["spread", E]
- ["mcall", E, name, [arg...], opt]   call a method: runtime primitive (table below) or a method of a foreign value
- ["new", E, [arg...]]
- ["assign", op, Target, E]   op: "=" or "+=" "-=" "*=" "/=" "%=" "**=" "&=" "|=" "^=" "<<=" ">>=" ">>>=" "&&=" "||=" "??="; Target = ["var",n] | ["get",E,keyE] | P
- ["update", "++"|"--", isPrefix, Target]
- ["delete", E]   E = ["get", ...]
- ["seq", [E...]]  comma; ["require", name]  a dependency (black box, only RUN); ["opt-chain", E]  short-circuit boundary of a ?. chain

## Patterns (P): ["pvar", n] | ["pobj", [[keyE, P, defE|null]...], restName|null] | ["parr", [P|null ...], restP|null] ; with defaults ["pdef", P, E]; member targets in assignment.
## Statements (S)
["let"|"const"|"var", P, E|null]  ["expr", E]  ["if", E, S, S|null]  ["block", [S]]  ["return", E|null]  ["throw", E]
["while", E, S]  ["dowhile", S, E]  ["for", init S|null, cond E|null, update E|null, body S]  ["forof", kind, P, E, S]  ["forin", kind, P, E, S]
["break", label|null]  ["continue", label|null]  ["label", name, S]  ["switch", E, [[E|null, [S]]...]]
["try", [S], catchP|null, [S]|null, [S]|null]   try / catch / finally  (throw = failure concept; try = handle failure)
["fndecl", name, Fn]  (hoisted)  ["import", from, [[imported, local]...]]  ["export", [[local, exported]...]]  ["export-default", E]  ["empty"]
Loops with break/continue/return are the general loop concept. Normal form with fold + early exit: loop(state, cond, body) where `break` = early exit, `continue` = skip rest of body, `return` = early exit with value; LW1 keeps break/continue/return as explicit concepts (no rewriting needed to run), the fold form is the zoom-out view.

## Runtime primitives (black boxes, exact JS meaning; language-free concept name <- JS name)
See lw1/ts/prims.mjs (table with concept name, receiver kind, JS name, printable-in-Rust flag). Families:
string: slice substring substr trim* toUpperCase toLowerCase indexOf lastIndexOf includes startsWith endsWith split replace replaceAll match matchAll search padStart padEnd repeat charAt charCodeAt codePointAt at concat localeCompare normalize
regex: test exec (lastIndex state, groups), match, matchAll, replace with regex/function, split with regex, search
array: push pop shift unshift splice slice concat join reverse sort(default and with compare function) indexOf lastIndexOf includes map filter forEach reduce some every find findIndex flat fill at keys isArray from
object: keys values entries assign hasOwnProperty in/delete/spread
number/math: Math.* (floor ceil round trunc abs min max sign sqrt pow exp log atan2 sin cos tan asin acos atan ... ) isNaN isFinite isInteger isSafeInteger parseInt parseFloat toString(radix) toFixed
JSON: parse stringify.  Date, Map, Set, Error constructors.
Not in LW1.1 (marked CAN'T): generators/yield, async/await, classes (none occurs in the 181 benchmark functions), Proxy/Symbol, with, eval.

## v1.1 additions (as built and tested; this is the truth, the text above is the same language)
- Extra statement nodes: ["multi", [S...]] (several declarations of one `var/let/const a=1,b=2`, same scope), ["directive","use strict"].
- Strict / sloppy meaning is kept: a module or function with "use strict", or any ES module (import/export), is strict; otherwise sloppy (writes to primitives are ignored, `this` = global object, assignment to an unknown name creates a global, `delete` returns false instead of throwing). Real libraries use both, and the first version without this had 1 wrong result (jsonpointer setter).
- ["call"] has arg 4 = callee text, ["mcall"] arg 5 = callee text, ["new"] arg 3 = callee text: only used to write the same error text as V8 ("xs.map is not a function"). mcall name may be a string or an expression (computed method).
- Fn has "strict" and "selfBind" (a named function expression sees its own name).
- ["obj"]: ["kv", keyE, E, "plain"|"computed"] ("__proto__: v" sets the prototype only when plain).
- Module = list of statements; CommonJS (module, exports, require) and ES (import/export) both run: lw1.mjs runModule(id, prog, host) / getTop(mod, name).
- Failure = a thrown JS value (any value). try/catch/finally have the exact order (finally can override return/break).
- Names: AST node names are language-free (while, throw, try, closure = fn, ...). The runtime primitives keep the JS method name in the term (["mcall", recv, "charCodeAt", ...]); the concept alias (str.code_unit_at ...) is only a name table for printers (rust_print.mjs has the typed subset). src1 can use either; evaluation does not depend on the alias.
- Using it: node lw1/ts/lift.mjs  liftSource(jsText) -> {prog, unsupported[]} (the lifter is a TEST tool, 1:1 with the JS syntax tree); node lw1/ts/lw1.mjs  runModule/getTop to run; lw1/ts/harness.mjs compares with real node.

## What was tested (see PASS_LINES.md, REPORT numbers)
All 181 benchmark functions of rb1: lifted with 0 unsupported constructs, run by lw1.mjs, 0 mismatches vs node. 128 construct cases (regex 24, string building 13, objects 25, closures 14, try/throw 11, loops 15, bit ops 13, Math/JSON/Date 13): 0 mismatches. Planted bugs caught: see mutants.json.

## Limits (CAN'T, listed, not hidden)
- Not in LW1: class, generators/yield, async/await, tagged templates, for-await, super, with, eval, Proxy, Symbol-keyed tricks. (None of the 181 functions needs them.)
- `arguments` is a copy (no live link to parameters, sloppy mode); function .name is not inferred from `const f = () => ..` (named function expressions and declarations are fine).
- Primitives are real-runtime calls: exact by construction in the evaluator, but a printer for another language must re-implement each one (the Rust printer does a typed subset only: see REPORT).
- The evaluator is a tree walker: about 100x slower than V8; samples where the real function takes more than 4 ms are skipped and counted.
- Loops: break/continue/return are explicit concepts (exact meaning, tested). The "fold + early exit" normal form is the zoom-out view and is NOT yet computed automatically from loops with mutation.
