"""Emit a portable learned state machine and exhaustively check translation."""
from __future__ import annotations

import json
import struct
import math
from .dynamics import Dynamics
from .paths import canonical,key,digest,require
from .targets import runtime,guest,INTERPRETER_SHA


def table(model):
    return [(v,*t)for v,t in zip(model.output,model.transitions,strict=True)]


def portable(model):
    """Fixed source around machine-generated integer data. Only ordinal symbols are exposed."""
    code=f'''# Predicted effects from observed interactions
# {model.identity}
_table = {tuple(table(model))!r}


def step(state, action):
    if type(state) is not int or not 0 <= state < len(_table):
        raise ValueError("Invalid state")
    if type(action) is not int or not 0 <= action < len(_table[0])-1:
        raise ValueError("Invalid action")
    return _table[state][action+1]


def response(state):
    if type(state) is not int or not 0 <= state < len(_table):
        raise ValueError("Invalid state")
    return _table[state][0]


def predict(events):
    state = 0
    for action in events:
        state = step(state, action)
    return response(state)
'''
    return code


def wat(model):
    values=[x for r in table(model)for x in r]
    payload=struct.pack("<"+"I"*len(values),*values)
    printable="".join("\\%02x"%x for x in payload)
    length=4*(model.width+1)
    pages=math.ceil(len(payload)/65536)
    return f'''(module
  (memory {pages} {pages})
  (data (i32.const 0) "{printable}")
  (func $address (param $s i32) (result i32)
    (if (i32.ge_u (local.get $s) (i32.const {len(model)})) (then unreachable))
    (i32.mul (local.get $s) (i32.const {length})))
  (func (export "response") (param $s i32) (result i32)
    (i32.load (call $address (local.get $s))))
  (func (export "step") (param $s i32) (param $action i32) (result i32)
    (if (i32.ge_u (local.get $action) (i32.const {model.width})) (then unreachable))
    (i32.load offset=4 (i32.add (call $address (local.get $s))
      (i32.mul (local.get $action) (i32.const 4))))))
'''


def verify(model):
    model=Dynamics.restore(model.pack())
    python=portable(model)
    text=wat(model)
    w=runtime()
    binary=bytes(w.wat2wasm(text))
    config=w.Config()
    config.consume_fuel=True
    config.parallel_compilation=False
    engine=w.Engine(config)
    module=w.Module(engine,binary)
    require(not module.imports and {e.name for e in module.exports}=={"step","response"},"Unexpected exports")
    expectation=[list(v)for v in table(model)]
    with w.Store(engine)as store:
        store.set_limits(memory_size=1048576,instances=1)
        store.set_fuel(20_000_000)
        funcs=w.Instance(store,module,[]).exports(store)
        reply=[[funcs["response"](store,q),*[funcs["step"](store,q,a)for a in range(model.width)]]
               for q in range(len(model))]
        fuel=20_000_000-store.get_fuel()
    script=python+f'''
import json
rows = [[response(s)] + [step(s,a) for a in range({model.width})] for s in range({len(model)})]
print(json.dumps(rows, separators=(",",":")))
'''
    if len(script.encode())>=900000:
        raise ValueError("Large transition program")
    interpreter=guest()
    with interpreter.lock:
        status,out,err,used=interpreter._run(script)
    observed=None
    if status=="ran":
        try:observed=json.loads(out)
        except (ValueError,TypeError):pass
    ok=key(expectation)==key(reply)==key(observed)
    proof=dict(model=model.identity,states=len(model),events=model.width,pairs=len(model)*model.width,
            table=key(expectation),wasm=digest(binary),wasm_output=key(reply),wasm_fuel=fuel,
            source=digest(python.encode()),interpreter=INTERPRETER_SHA,status=status,script=digest(script.encode()),
            python_fuel=used,python_output=key(observed),diagnostic=digest(err),
            equivalent=ok,claim="all transitions and readouts of this learned model only")
    files={"dynamics.py":python.encode(),"dynamics.wat":text.encode(),"dynamics.wasm":binary,
           "states.json":canonical(model.pack())}if ok else {}
    return proof,files
