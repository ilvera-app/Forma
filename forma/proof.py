"""Translation validation of generated, pure integer routines.

Never reconstruct the target from its supposed expression. Decode the bytes
that are about to be written. Both readers accept only closed, typed trees.
This is a proof about a pair of functions on an input box, under the stated
arithmetic semantics. It is not a proof of user intent or a runtime guarantee.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass
import itertools
import operator
import threading

from .concepts import INT, BOOL, Outside, same
from .paths import digest, require
from .targets import I64, runtime

LOCK = threading.RLock()
TYPES = {INT: 0x7E, BOOL: 0x7F}
OPERATORS = {
    ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul",
    ast.BitAnd: "and", ast.BitOr: "or", ast.Not: "not", ast.USub: "neg",
    ast.Lt: "lt", ast.LtE: "le", ast.Gt: "gt", ast.GtE: "ge",
    ast.Eq: "eq", ast.NotEq: "ne",
}
BINARY = {
    0x46: ("eq", BOOL), 0x47: ("ne", BOOL),
    0x51: ("eq", INT), 0x52: ("ne", INT), 0x53: ("lt", INT),
    0x55: ("gt", INT), 0x57: ("le", INT), 0x59: ("ge", INT),
    0x71: ("and", BOOL), 0x72: ("or", BOOL),
    0x7C: ("add", INT), 0x7D: ("sub", INT), 0x7E: ("mul", INT),
}
CALC = dict(add=operator.add, sub=operator.sub, mul=operator.mul, eq=operator.eq,
            ne=operator.ne, lt=operator.lt, gt=operator.gt, le=operator.le, ge=operator.ge)


def expect(test, what="Unexpected translation"):
    require(test, what, Outside)


@dataclass(frozen=True)
class Expr:
    kind: str
    op: str
    args: tuple


def constant(k):
    expect(type(k) is bool or type(k) is int and k.bit_length() <= 128, "Literal")
    return Expr(BOOL if type(k) is bool else INT, "const", (k,))


def combine(op, *xs):
    tags = tuple(x.kind for x in xs)
    if op == "if":
        expect(len(tags) == 3 and tags[0] == BOOL and tags[1] == tags[2], "Condition")
        output = tags[1]
    elif op in ("eq", "ne"):
        expect(len(tags) == 2 and tags[0] == tags[1], "Comparison")
        output = BOOL
    elif op in ("and", "or", "not"):
        expect(tags == (BOOL,) * (1 if op == "not" else 2), "Boolean")
        output = BOOL
    else:
        expect(op in CALC or op in ("min", "max", "neg", "abs"), "Numeric operation")
        expect(tags == (INT,) * (1 if op in ("neg", "abs") else 2), "Integer")
        output = BOOL if op in ("lt", "le", "gt", "ge") else INT
    return Expr(output, op, xs)


def python_expression(source, name, names, types):
    expect(len(source) <= 32768, "Source limit")
    m = ast.parse(source, mode="exec")
    expect(len(m.body) == 1 and isinstance(m.body[0], ast.FunctionDef), "Function")
    f = m.body[0]
    a = f.args
    expect(f.name == name and not f.decorator_list and not f.returns
           and not getattr(f, "type_params", None) and not a.posonlyargs and not a.defaults
           and not a.vararg and not a.kwonlyargs and not a.kwarg
           and all(not v.annotation for v in a.args)
           and tuple(x.arg for x in a.args) == tuple(names) and len(set(names)) == len(types),
           "Python signature")
    expect(len(f.body) == 1 and isinstance(f.body[0], ast.Return), "Body")
    by_name = {v: Expr(t, "arg", (j,)) for j, (v, t) in enumerate(zip(names, types, strict=True))}
    expect(sum(1 for _ in ast.walk(m)) <= 768, "AST limit")

    def read(x, depth=0):
        expect(depth < 40, "Deep expression")

        def child(y):
            return read(y, depth + 1)

        if isinstance(x, ast.Name) and x.id in by_name:
            return by_name[x.id]
        if isinstance(x, ast.Constant):
            return constant(x.value)
        if isinstance(x, ast.IfExp):
            return combine("if", child(x.test), child(x.body), child(x.orelse))
        if (isinstance(x, ast.Call) and isinstance(x.func, ast.Name)
                and x.func.id in ("max", "min", "abs") and not x.keywords
                and x.func.id not in by_name and x.func.id != f.name):
            return combine(x.func.id, *map(child, x.args))
        if isinstance(x, ast.BinOp):
            return combine(OPERATORS.get(type(x.op)), child(x.left), child(x.right))
        if isinstance(x, ast.UnaryOp):
            return combine(OPERATORS.get(type(x.op)), child(x.operand))
        if isinstance(x, ast.Compare) and len(x.ops) == 1:
            return combine(OPERATORS.get(type(x.ops[0])), child(x.left), child(x.comparators[0]))
        raise Outside("Source outside arithmetic subset")

    return read(f.body[0].value)


class Stream:
    def __init__(self, data):
        self.data = data
        self.i = 0

    def take(self, n=1):
        expect(0 <= n <= len(self.data) - self.i, "Missing binary data")
        self.i += n
        return self.data[self.i - n:self.i]

    def byte(self):
        return self.take()[0]

    def end(self):
        expect(self.i == len(self.data), "Extra binary data")

    def number(self, signed=0):
        n = shift = 0
        while shift < (signed or 32):
            k = self.byte()
            n |= (k & 127) << shift
            shift += 7
            if k < 128:
                if signed and k & 64:
                    n -= 1 << shift
                expect((-2**(signed-1) <= n < 2**(signed-1)) if signed else n < 2**32, "Width")
                return n
        raise Outside("Number encoding")

    def vector(self):
        return self.take(self.number())

    def section(self, code):
        expect(self.byte() == code, "Extra or missing section")
        return Stream(self.vector())


def instructions(src, params, depth=0, closing=0x0B):
    expect(depth < 32, "Deep branch")
    stack = []

    def pop(expected=None):
        expect(stack, "Stack underflow")
        e = stack.pop()
        expect(expected is None or expected == e.kind, "Operand type")
        return e

    while True:
        k = src.byte()
        if k == closing:
            expect(len(stack) == 1, "Result count")
            return stack[0]
        if k == 0x20:  # local.get
            j = src.number()
            expect(j < len(params), "Argument number")
            result = Expr(params[j], "arg", (j,))
        elif k == 0x42:
            result = constant(src.number(64))
        elif k == 0x41:
            n = src.number(32)
            expect(n in (0, 1), "Noncanonical Boolean")
            result = constant(bool(n))
        elif k == 0x04:
            code = src.byte()
            condition = pop(BOOL)
            yes = instructions(src, params, depth + 1, 0x05)
            no = instructions(src, params, depth + 1)
            result = combine("if", condition, yes, no)
            expect(TYPES[result.kind] == code, "Block type")
        elif k == 0x1B:
            condition, no, yes = pop(BOOL), pop(), pop()
            result = combine("if", condition, yes, no)
        elif k == 0x45:
            result = combine("not", pop(BOOL))
        elif k in BINARY:
            operation, t = BINARY[k]
            right, left = pop(t), pop(t)
            result = combine(operation, left, right)
        else:
            raise Outside(f"Unsupported instruction {k:#x}")
        stack.append(result)


def wasm_expression(binary):
    expect(0 < len(binary.binary) <= 65536, "Module size")
    r = Stream(binary.binary)
    expect(r.take(8) == b"\0asm\x01\0\0\0", "Module header")
    types = r.section(1)
    expect(types.number() == 1 and types.byte() == 0x60, "Function type")
    expect(types.vector() == bytes(TYPES[t] for t in binary.inputs)
           and types.vector() == bytes([TYPES[binary.output]]), "Machine signature")
    types.end()
    functions = r.section(3)
    expect(functions.number() == 1 and functions.number() == 0)
    functions.end()
    exports = r.section(7)
    expect(exports.number() == 1 and exports.vector() == binary.name.encode("utf-8")
           and exports.byte() == 0 and exports.number() == 0, "Machine export")
    exports.end()
    code = r.section(10)
    r.end()
    expect(code.number() == 1, "Code count")
    body = Stream(code.vector())
    code.end()
    expect(body.number() == 0, "Extra locals")
    result = instructions(body, binary.inputs)
    body.end()
    expect(result.kind == binary.output, "Machine result")
    w = runtime()
    try:
        w.Module.validate(w.Engine(), binary.binary)
    except w.WasmtimeError as err:
        raise Outside("Runtime validation failed") from err
    return result


def signed_range(width):
    return -(1 << (width - 1)), (1 << (width - 1)) - 1


def interval(op, a, b):
    lo, hi = a
    low, high = b
    if op == "add":
        return lo + low, hi + high
    if op == "sub":
        return lo - high, hi - low
    expect(op == "mul")
    xs = (lo*low, lo*high, hi*low, hi*high)
    return min(xs), max(xs)


def symbolic(node, xs, box, machine, z):
    """Integer expressions and sound interval bounds. Only the machine wraps."""
    op = node.op
    if op == "arg":
        return xs[node.args[0]], box if node.kind == INT else None
    if op == "const":
        v, = node.args
        return (z.IntVal(v), (v, v)) if node.kind == INT else (z.BoolVal(v), None)
    pairs = [symbolic(c, xs, box, machine, z) for c in node.args]
    values, spans = zip(*pairs)
    a = values[0]
    if op == "if":
        left, right = spans[1:]
        bounds = (min(left[0], right[0]), max(left[1], right[1])) if node.kind == INT else None
        return z.If(*values), bounds
    if op == "not":
        return z.Not(a), None
    if op == "and":
        return z.And(*values), None
    if op == "or":
        return z.Or(*values), None
    if op == "neg":
        lo, hi = spans[0]
        return -a, (-hi, -lo)
    if op == "abs":
        lo, hi = spans[0]
        return z.If(a < 0, -a, a), (0, max(abs(lo), abs(hi)))
    if op in ("min", "max"):
        b = values[1]
        bound = min if op == "min" else max
        return z.If(a < b if op == "min" else a > b, a, b), tuple(map(bound, *spans))
    y = CALC[op](*values)
    if node.kind == BOOL:
        return y, None
    lo, hi = interval(op, *spans)
    if machine and (lo < I64[0] or hi > I64[1]):
        return ((y - I64[0]) % (1 << 64)) + I64[0], I64
    return y, (lo, hi)


def direct(node, row):
    """Independent concrete reference for a source counterexample, no execution of text."""
    op = node.op
    if op == "arg":
        return row[node.args[0]]
    if op == "const":
        return node.args[0]
    if op == "if":
        return direct(node.args[1 if direct(node.args[0], row) else 2], row)
    fn = CALC.get(op) or {"neg": operator.neg, "not": operator.not_, "min": min,
                         "max": max, "abs": abs, "and": operator.and_, "or": operator.or_}[op]
    return fn(*(direct(c, row) for c in node.args))


def edges(types, limits):
    vals = [(*limits, 0, -1, 1, 2) if t == INT else (True, False) for t in types]
    if len(types) <= 3:
        return list(itertools.product(*vals))
    return list(dict.fromkeys(tuple(v[(i + j * shift) % len(v)] for j, v in enumerate(vals))
                              for shift in range(6) for i in range(6)))


def witness(binary, source, rows):
    actual, _ = binary.run(rows)
    for row, y in zip(rows, actual, strict=True):
        x = direct(source, row)
        if not same(x, y):
            return dict(arguments=list(row), python_math=x, measured_wasm=y)
    return None


def box_test(binary, source, machine, width, timeout, z):
    limits = signed_range(width)
    xs = [z.Int(f"v_{i}") if t == INT else z.Bool(f"v_{i}") for i, t in enumerate(binary.inputs)]
    subject, _ = symbolic(source, xs, limits, False, z)
    target, _ = symbolic(machine, xs, limits, True, z)
    count = 2 ** sum(width if t == INT else 1 for t in binary.inputs)
    scope = dict(bits=width, inclusive=list(limits), cases=str(count))
    difference = z.simplify(subject != target)
    if z.is_false(difference):
        return dict(**scope, outcome="proved", method="simplification")
    found = witness(binary, source, edges(binary.inputs, limits))
    if found:
        return dict(**scope, outcome="different", method="execution", witness=found)
    search = z.Solver()
    search.set(timeout=timeout)
    for v in xs:
        if z.is_int(v):
            search.add(v >= limits[0], v <= limits[1])
    search.add(difference)
    verdict = search.check()
    if verdict == z.unsat:
        return dict(**scope, outcome="proved", method="unsatisfiable difference")
    if verdict == z.sat:
        model = search.model()
        values = [model.eval(x, model_completion=True) for x in xs]
        row = tuple(v.as_long() if z.is_int(v) else z.is_true(v) for v in values)
        found = witness(binary, source, [row])
        expect(found, "Solver witness did not reproduce")
        return dict(**scope, outcome="different", method="solver and execution", witness=found)
    return dict(**scope, outcome="unknown", reason=search.reason_unknown())


def covers(types, rows, width):
    lower, upper = signed_range(width)
    return all(len(r) == len(types) and all(type(v) is bool if t == BOOL
               else type(v) is int and lower <= v <= upper
               for t, v in zip(types, r, strict=True)) for r in rows)


def translation(unit, binary, rows, *, timeout=200):
    """Find a proved release scope and retain larger failures without generalizing."""
    import z3
    source = unit.text()
    trials = []
    info = dict(python=digest(source.encode()), wasm=digest(binary.binary), solver=z3.get_version_string(),
                argument_types=list(binary.inputs), output=binary.output, attempts=trials, covered=False,
                claim="equal return values in the recorded box, exact integers and Booleans",
                assumptions=["ordinary Python builtins", "i64 signed", "Boolean arguments are 0 or 1"],
                permission=None)
    try:
        expect(unit.name == binary.name and len(unit.names) == len(binary.inputs)
               and len(unit.names) <= 12 and binary.output in TYPES
               and all(t in TYPES for t in binary.inputs), "Interface mismatch")
        expected = python_expression(source, unit.name, unit.names, binary.inputs)
        body = wasm_expression(binary)
        expect(expected.kind == body.kind, "Return types differ")
        with LOCK:
            for width in ((64, 32, 16, 8) if INT in binary.inputs else (64,)):
                claim = box_test(binary, expected, body, width, timeout, z3)
                trials.append(claim)
                if claim["outcome"] == "proved":
                    info.update(proved=claim["bits"], covered=covers(binary.inputs, rows, width))
                    break
    except (Outside, KeyError, SyntaxError, RecursionError, z3.Z3Exception) as err:
        info.update(covered=False, unsupported=str(err))
    return info

