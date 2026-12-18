"""PY_REPLAY: run a Python candidate on the cases of a wish file; print encoded outcomes as JSON (compared in replay.js).
Usage: python -I py_replay.py SELECTED_FUNCTIONS.json CANDIDATE.py"""
import importlib.util
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from readr_rt import UNDEF, JSError, EngineError, JSThrow, utf16, from_utf16  # noqa: E402

sys.setrecursionlimit(5000)


def hexbits(v):
    if v != v:
        return '7ff8000000000000'
    return struct.pack('>d', v).hex()


def unhex(h):
    return struct.unpack('>d', bytes.fromhex(h))[0]


def mentions(T, kind):
    if T['t'] == kind:
        return True
    for k in ('of',):
        x = T.get(k)
        if isinstance(x, list):
            if any(mentions(y, kind) for y in x):
                return True
        elif isinstance(x, dict):
            if mentions(x, kind):
                return True
    if T['t'] == 'record':
        return any(mentions(f['type'], kind) or f['optional'] and kind == 'undefined' for f in T['fields'])
    return False


class Codec:
    def __init__(self, none_is_undef):
        self.none_is_undef = none_is_undef

    def dec(self, e):
        if 'n' in e:
            return unhex(e['n'])
        if 'b' in e:
            return e['b']
        if 's' in e:
            return from_utf16(e['s'])
        if 'a' in e:
            return [self.dec(x) for x in e['a']]
        if 'r' in e:
            return {k: self.dec(v) for k, v in e['r'].items()}
        if 'null' in e:
            return None
        if 'undef' in e:
            return None if self.none_is_undef else UNDEF
        raise ValueError('cannot decode %r' % (e,))

    def enc(self, v, depth=0):
        if depth > 50:
            return {'other': 'too deep'}
        if v is UNDEF:
            return {'undef': True}
        if v is None:
            return {'undef': True} if self.none_is_undef else {'null': True}
        if isinstance(v, bool):
            return {'b': v}
        if isinstance(v, int):
            try:
                return {'n': hexbits(float(v))}
            except OverflowError:
                return {'other': 'int too big'}
        if isinstance(v, float):
            return {'n': hexbits(v)}
        if isinstance(v, str):
            return {'s': utf16(v)}
        if isinstance(v, (list, tuple)):
            return {'a': [self.enc(x, depth + 1) for x in v]}
        if isinstance(v, dict):
            if not all(isinstance(k, str) for k in v):
                return {'other': 'dict with non-text keys'}
            return {'r': {k: self.enc(x, depth + 1) for k, x in v.items()}}
        return {'other': 'python ' + type(v).__name__}

    def throw(self, ex):
        if isinstance(ex, JSError):
            return {'user': {'name': ex.name, 'message': utf16(ex.message)}}
        if isinstance(ex, EngineError):
            return {'engine': ex.name}
        if isinstance(ex, JSThrow):
            return {'value': self.enc(ex.value)}
        if isinstance(ex, (TypeError, AttributeError)):
            return {'engine': 'TypeError'}
        if isinstance(ex, RecursionError):
            return {'engine': 'RangeError'}
        return {'engine': 'python:' + type(ex).__name__ + ':' + str(ex)[:80]}


def snake(name):
    return re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()


def main():
    sel = json.load(open(sys.argv[1], encoding='utf-8'))
    cand = sys.argv[2]
    sys.path.insert(0, os.path.dirname(cand))
    spec = importlib.util.spec_from_file_location('candidate', cand)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = []
    for f in sel['functions']:
        fn = getattr(mod, f['name'], None) or getattr(mod, snake(f['name']), None)
        if fn is None:
            res.append({'missing': 'no function %s (or %s) in candidate' % (f['name'], snake(f['name']))})
            continue
        types = [p['type'] for p in f['params']] + [f['returns']]
        none_is_undef = any(mentions(T, 'undefined') for T in types) and not any(mentions(T, 'null') for T in types)
        C = Codec(none_is_undef)
        is_void = f['returns']['t'] == 'void'
        outs = []
        for c in f['cases']:
            args = [C.dec(e) for e in c['in']]
            before = [json.dumps(C.enc(a), sort_keys=True) for a in args]
            try:
                r = fn(*args)
                out = {} if is_void else {'ret': C.enc(r)}
            except Exception as ex:  # noqa: BLE001  every exception is an outcome
                out = {'throw': C.throw(ex)}
            mut = []
            for i, a in enumerate(args):
                now = C.enc(a)
                if json.dumps(now, sort_keys=True) != before[i]:
                    mut.append([i, now])
            if mut:
                out['mut'] = mut
            outs.append(out)
        res.append({'outs': outs})
    vals = []
    for v in sel.get('values', []):
        if hasattr(mod, v['name']):
            vals.append({'got': Codec(False).enc(getattr(mod, v['name']))})
        else:
            vals.append({'missing': 'no value %s in candidate' % v['name']})
    sys.stdout.write(json.dumps({'functions': res, 'values': vals}))


if __name__ == '__main__':
    main()
