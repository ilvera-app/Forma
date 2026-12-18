"""Independent execution of generated units. Project files are data throughout.

The trusted emitter creates a primitive return expression. The CPython guest
gets only generated units and literal calls. No project directory is mounted.
The integer target has no imports. One run certifies only its listed inputs.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass
import itertools
from functools import lru_cache
import sys
import re
import threading
import time
import json

from .concepts import INT, BOOL, Term, execute, same, kind, value, Outside
from .paths import HUMAN, key, digest, require, sha, canonical
from .python_edge import definition, identifier

INTERPRETER=HUMAN/"raw/runtime"
INTERPRETER_SHA="62392f07fee032c22e3aa84be033c07105cd42424e5149058b9f5449a8deb272"
I64=(-2**63,2**63-1)
INTEGER={INT,BOOL}


def runtime():
    if str(HUMAN/"vendor") not in sys.path:
        sys.path.insert(0,str(HUMAN/"vendor"))
    import wasmtime as w
    return w


def trusted(t):
    # Reconstruct a validated tree. Rendering must never call repr on arbitrary objects.
    return Term.read(t.code)


@dataclass(frozen=True)
class Unit:
    name:str
    names:tuple
    term:Term
    inputs:tuple

    def text(self):
        return definition(self.name,self.names,trusted(self.term))

    def checked(self):
        require(bool(self.inputs) and len(self.inputs)<=1024 and all(len(row)==len(self.names) for row in self.inputs),
                "Invocation shape")
        return [[value(x) for x in row] for row in self.inputs]

    def receipt(self):
        return key([self.text(),self.checked()])


class PythonGuest:
    """One trusted interpreter module. A fresh restricted instance for each batch."""
    def __init__(self):
        started=time.monotonic()
        w=runtime()
        file=INTERPRETER/"python.wasm"
        require(sha(file)==INTERPRETER_SHA,"The interpreter has changed")
        cfg=w.Config()
        cfg.consume_fuel=True
        cfg.parallel_compilation=True
        cfg.cranelift_opt_level="none"
        self.engine=w.Engine(cfg)
        self.linker=w.Linker(self.engine)
        self.linker.define_wasi()
        self.module=w.Module.from_file(self.engine,str(file))
        self.startup=time.monotonic()-started
        self.lock=threading.Lock()

    def evaluate(self,units):
        """Return typed results in order, never conflate True, 1, and 1.0."""
        require(0<len(units)<=128,"Unit limit")
        program=["import json as _wire","_results = []"]
        for j,unit in enumerate(units):
            rows=unit.checked()
            # A private namespace for each generated function prevents collisions.
            source=unit.text()
            program.extend(("_ns = {}",f"exec({source!r}, _ns)",f"_run = _ns[{unit.name!r}]",
                "_answers = []",f"for _row in {rows!r}:",
                "    try:","        _answer = _run(*_row)",
                "        _answers.append([True, _answer])",
                "    except Exception as _error:",
                "        _answers.append([False, type(_error).__name__])",
                "_results.append(_answers)"))
        program.append("print(_wire.dumps(_results, ensure_ascii=True, allow_nan=False, separators=(',',':')))")
        script="\n".join(program)
        require(len(script.encode())<900000,"Large unit batch")
        start=time.monotonic()
        with self.lock:
            status,out,err,used=self._run(script)
        response=dict(state=status,interpreter=INTERPRETER_SHA,program=digest(script.encode()),
                      output=digest(out),diagnostic=digest(err),fuel=used,
                      seconds=round(time.monotonic()-start,6))
        if status!="ran":
            return [None for _ in units],response
        try:
            rows=json.loads(out)
            require(isinstance(rows,list) and len(rows)==len(units),"Mismatched guest reply")
            observed=[]
            for unit,answers in zip(units,rows,strict=True):
                require(len(answers)==len(unit.inputs),"Lost observation")
                observed.append(tuple(value(v) for good,v in answers) if all(good is True for good,_ in answers) else None)
        except (ValueError,TypeError,IndexError,RecursionError,OverflowError):
            response["state"]="unreadable"
            return [None for _ in units],response
        return observed,response

    def _run(self,source):
        w=runtime()
        out,err=bytearray(),bytearray()
        def add(data,buf,limit):
            buf.extend(data[:max(0,limit-len(buf))])
            return len(data)
        config=w.WasiConfig()
        config.preopen_dir(str(INTERPRETER/"lib"),"/lib",fs_mutable=False)
        config.argv=["python","-B","-S","-c",source]
        config.env=[("PYTHONHOME","/"),("PYTHONHASHSEED","9392"),("PYTHONPATH","/lib/python3.12")]
        config.stdout_custom=lambda x:add(x,out,2**20)
        config.stderr_custom=lambda x:add(x,err,4096)
        fuel=1600000000
        with w.Store(self.engine) as store:
            store.set_wasi(config)
            store.set_limits(memory_size=96*1024*1024,instances=1)
            store.set_fuel(fuel)
            try:
                instance=self.linker.instantiate(store,self.module)
                instance.exports(store)["_start"](store)
                status="ran"
            except w.ExitTrap as exc:
                status="ran" if exc.code==0 else "guest error"
            except w.Trap:
                status="limit"
            used=fuel-store.get_fuel()
        return status,bytes(out),bytes(err),used


@lru_cache(maxsize=1)
def guest():
    return PythonGuest()


def in_i64(n):
    return type(n) is int and I64[0]<=n<=I64[1]


def wasm_shape(t,types):
    """Emit the signed i64, i32 Boolean fragment. The operator boundary is explicit."""
    if t.name in {"interface","map_each","keep_each","history","accumulate","from_first","power","indexes","unique","integer","xor","intersect_bits","union_bits"}:
        raise Outside("Operation outside the integer target")
    if t.name=="input":
        require(t.atom<len(types),"Unbound machine input",Outside)
        return types[t.atom],f"(local.get {t.atom})"
    if t.name=="literal":
        if type(t.atom)is bool:
            return BOOL,f"(i32.const {int(t.atom)})"
        require(in_i64(t.atom),"Noninteger or large literal",Outside)
        return INT,f"(i64.const {t.atom})"
    inputs=tuple(wasm_shape(a,types) for a in t.args)
    tags=tuple(v[0]for v in inputs)
    codes=[v[1]for v in inputs]
    n=t.name
    a=codes[0]
    if n=="choose":
        require(tags[0]==BOOL and tags[1]==tags[2],"Conditional type",Outside)
        u="i64" if tags[1]==INT else "i32"
        return tags[1],f"(if (result {u}) {a} (then {codes[1]}) (else {codes[2]}))"
    if n in ("negate","magnitude"):
        require(tags==(INT,),"Expected integer",Outside)
        neg=f"(i64.sub (i64.const 0) {a})"
        if n=="magnitude":
            return INT,f"(select {neg} {a} (i64.lt_s {a} (i64.const 0)))"
        return INT,neg
    if n=="invert":
        require(tags==(BOOL,),"Expected predicate",Outside)
        return BOOL,f"(i32.eqz {a})"
    require(len(tags)==2 and tags[0]==tags[1],"Noninteger operation",Outside)
    b=codes[1]
    four={"both":"and","either":"or","equal":"eq","different":"ne"}
    if tags[0]==BOOL:
        require(n in four,"Unsupported boolean operation",Outside)
        return BOOL,f"(i32.{four[n]} {a} {b})"
    comparison={"below":"lt_s","above":"gt_s","equal":"eq","different":"ne","at_least":"ge_s","at_most":"le_s"}
    if n in comparison:
        return BOOL,f"(i64.{comparison[n]} {a} {b})"
    arithmetic={"combine":"add","difference":"sub","product":"mul"}
    if n in arithmetic:
        return INT,f"(i64.{arithmetic[n]} {a} {b})"
    if n in ("smaller","larger"):
        rel="lt_s" if n=="smaller" else "gt_s"
        return INT,f"(select {a} {b} (i64.{rel} {a} {b}))"
    raise Outside("Operation has no i64 realization")


def repetitions(t):
    """Bound code expansion for expressions whose children are reused."""
    return 1+sum(repetitions(c)for c in t.args)*{"smaller":2,"larger":2,"magnitude":3}.get(t.name,1)


@dataclass(frozen=True)
class Binary:
    name:str
    inputs:tuple
    output:str
    wat:str
    binary:bytes

    def run(self,rows):
        require(all(len(row)==len(self.inputs) and
                    all((type(v) is bool if t==BOOL else in_i64(v))for t,v in zip(self.inputs,row,strict=True))
                    for row in rows) and 0<len(rows)<=65536,"Invalid machine inputs",Outside)
        w=runtime()
        config=w.Config()
        config.consume_fuel=True
        config.parallel_compilation=False
        engine=w.Engine(config)
        module=w.Module(engine,self.binary)
        require(not module.imports and len(module.exports)==1,"Unexpected imports or exports")
        with w.Store(engine)as store:
            store.set_limits(memory_size=0,instances=1)
            store.set_fuel(100000000)
            instance=w.Instance(store,module,[])
            func=instance.exports(store)[self.name]
            out=[]
            for row in rows:
                y=func(store,*[int(v)for v in row])
                if self.output==BOOL:
                    require(y in (0,1),"Invalid Boolean output")
                    y=bool(y)
                out.append(y)
            return tuple(out),100000000-store.get_fuel()


def emit(name,t,types):
    require(identifier(name) and len(types)<=12 and all(k in INTEGER for k in types),
            "Unsupported target signature",Outside)
    t=trusted(t)
    require(t.uses.issubset(range(len(types))) and repetitions(t)<2048,"Large target",Outside)
    output,code=wasm_shape(t,types)
    sig=" ".join("(param i64)"if k==INT else "(param i32)" for k in types)
    ret="i64" if output==INT else "i32"
    wat=f'(module (func (export "{name}") {sig} (result {ret}) {code}))'
    return Binary(name,tuple(types),output,wat,bytes(runtime().wat2wasm(wat)))


def finite(unit,domain=None):
    """Check every integer intermediate and each execution in the specified finite set."""
    inputs=unit.checked()
    types=tuple(kind(x)for x in inputs[0])
    rows=inputs if domain is None else list(domain)
    require(0<len(rows)<=65536,"Finite enumeration size",Outside)
    target=emit(unit.name,unit.term,types)
    require(all(tuple(map(kind,row))==types for row in rows),"Changing input types",Outside)
    for part in unit.term.parts():
        checked=execute(part,rows)
        require(checked is not None and all(in_i64(x)or type(x)is bool for x in checked),
                "An intermediate value could overflow or fail",Outside)
    goal=execute(unit.term,rows)
    result,fuel=target.run(rows)
    counter=next((dict(inputs=list(row),expected=y,returned=z)
                  for row,y,z in zip(rows,goal,result,strict=True) if not same(y,z)),None)
    return target,dict(inputs=types,output=target.output,rows=len(rows),unique=len({key(r)for r in rows}),
                       domain=key(rows),concept=unit.term.identity,expected=key(goal),measured=key(result),
                       wasm=digest(target.binary),fuel=fuel,counterexample=counter,
                       equivalent=counter is None,claim="same as the concept on listed inputs only")
