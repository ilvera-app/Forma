"""Validate the symbolic model against real node: plug concrete inputs into the symbolic result and compare with node's real answer."""
from sem import *
from engine import Unsupported
from equiv import decode


def jv_of(e):
    k = e[0]
    if k == 'u': return UNDEF
    if k == 'nl': return NULL
    if k == 'b': return JV.bool(BoolVal(e[1]))
    if k == 'd':
        return JV.num(fpbits(int(e[1], 16)))
    if k == 's': return JV.str(seq_lit(e[1]))
    raise ValueError(k)


def subst_pairs(params, args):
    out = []
    for p, a in zip(params, args):
        out.append((p, jv_of(a)))
    return out


def ground_snap(sn, pairs):
    k = sn[0]
    if k == 'prim':
        v = simplify(substitute(sn[1], *pairs))
        try:
            d = decode(v)
        except Exception:
            return None
        return d
    if k == 'arr':
        xs = [ground_snap(x, pairs) for x in sn[1]]
        return None if any(x is None for x in xs) else ['a', xs]
    if k == 'obj':
        xs = [(kk, ground_snap(x, pairs)) for kk, x in sn[1]]
        return None if any(x is None for _, x in xs) else ['obj', [[a, b] for a, b in xs]]
    if k == 'err':
        m = None if sn[2] is None else ground_snap(sn[2], pairs)
        if sn[2] is not None and m is None: return None
        return ['err', sn[1], m]
    return None


def same_enc(a, b):
    if a[0] != b[0]: return False
    if a[0] in ('u', 'nl'): return True
    if a[0] == 'b': return a[1] == b[1]
    if a[0] == 'd': return a[1] == b[1] or (a[1][:3] in ('7ff', 'fff') and b[1][:3] in ('7ff', 'fff') and (int(a[1], 16) & 0xfffffffffffff) and (int(b[1], 16) & 0xfffffffffffff))
    if a[0] == 's': return a[1] == b[1]
    if a[0] == 'a': return len(a[1]) == len(b[1]) and all(same_enc(x, y) for x, y in zip(a[1], b[1]))
    if a[0] == 'obj': return [k for k, _ in a[1]] == [k for k, _ in b[1]] and all(same_enc(x[1], y[1]) for x, y in zip(a[1], b[1]))
    return False


def check_cases(R, params, cases, rust=False):
    stats = {'n': 0, 'match': 0, 'mismatch': 0, 'undet': 0, 'cut': 0, 'bad': []}
    for c in cases:
        args = c['args']
        if len(args) < len(params): args = args + [['u']] * (len(params) - len(args))
        if rust:
            # typed params: wrap
            pass
        pairs = subst_pairs(params, args[:len(params)])
        hit = None; und = False
        for pc, kind, sn in R['paths']:
            g = simplify(substitute(And(*pc), *pairs)) if pc else BoolVal(True)
            if is_true(g): hit = (kind, sn); break
            if not is_false(g): und = True
        if hit is None:
            for pc, why in R['cuts']:
                g = simplify(substitute(And(*pc), *pairs)) if pc else BoolVal(True)
                if is_true(g): stats['cut'] += 1; hit = 'cut'; break
        if hit == 'cut': continue
        if hit is None:
            stats['undet'] += 1; continue
        stats['n'] += 1
        kind, sn = hit
        ref = c['res']
        if kind == 'throw':
            if ref[0] != 'throw': stats['mismatch'] += 1; stats['bad'].append({'args': args, 'ref': ref, 'got': 'throw'}); continue
            if sn[0] == 'err':
                # class compare (engine errors) / message compare when the program built the error
                if sn[1] != ref[1]: stats['mismatch'] += 1; stats['bad'].append({'args': args, 'ref': ref, 'got': ['throw', sn[1]]}); continue
                if sn[2] is not None and sn[1] == 'Error':
                    m = ground_snap(sn[2], pairs)
                    if m is None: stats['undet'] += 1; continue
                    if m[0] != 's' or ''.join(map(chr, m[1])) != ref[2]: stats['mismatch'] += 1; stats['bad'].append({'args': args, 'ref': ref, 'got': ['throw', m]}); continue
                stats['match'] += 1; continue
            g = ground_snap(sn, pairs)
            stats['undet'] += 1; continue
        g = ground_snap(sn, pairs)
        if g is None: stats['undet'] += 1; continue
        if ref[0] == 'throw' or not same_enc(g, ref):
            stats['mismatch'] += 1; stats['bad'].append({'args': args, 'ref': ref, 'got': g})
        else: stats['match'] += 1
    stats['bad'] = stats['bad'][:3]
    return stats
