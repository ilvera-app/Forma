"""leafs2.py (W2): symbolic leaves that need no net: (1) exact boolean-formula (DNF) search over a pool of tests of the inputs,
(2) failure guard (which rows throw), (3) object leaves (get key / has key / size / keys).
All exact on the table rows; the real function check comes after in realise2."""
import json, math
from sorts import UMEM, ANYKEY, isfail

TAGS_ANY = ['num', 'str', 'bool', 'null', 'absent', 'list', 'rec', 'fn', 'cls', 'map', 'set', 'big']

def _finite(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def colvals(rows, ix):
    out = []
    for r in rows:
        v = r['in'][ix]
        out.append(v)
    return out

def cond_pool(names, ks, rows, S, N, cap=700):
    """tests (JSON exprs) of the inputs. S: string literals of the real source, N: number literals."""
    conds = []
    add = conds.append
    nums = [0, 1, -1, 2]
    for c in N:
        if _finite(c) and abs(c) < 1e9 and c not in nums: nums.append(c)
    S = [s for s in S if isinstance(s, str)]
    for ix, (nm, k) in enumerate(zip(names, ks)):
        v = ['var', nm]; col = colvals(rows, ix)
        isnum = k == 'num'; isstr = k == 'str'; isany = k.startswith('U<')
        isl = k.startswith('L<'); isobj = k == 'obj'
        if isany or k in ('null', 'absent', 'fn', 'cls', 'map', 'set', 'big'):
            for g in TAGS_ANY: add(['typeis', g, v])
        if k == 'bool': add(v)
        if isnum or isany:
            cs = list(nums)
            for x in col:
                if _finite(x) and x not in cs and len(cs) < 60: cs.append(x)
            for c in cs[:60]:
                lc = ['lit', c]
                add(['eq', v, lc])
                if isnum:
                    add(['lt', v, lc]); add(['le', v, lc])
            if isnum:
                add(['not', ['eq', v, v]]); add(['prim', 'n_isInteger', v]); add(['prim', 'n_isFinite', v])
        if isstr or isany:
            for s in [''] + S[:40]:
                add(['eq', v, ['lit', s]])
        if isstr:
            for c in (0, 1, 2, 3, 4): add(['eq', ['slen', v], ['lit', c]])
            for c in (1, 2, 3, 5): add(['lt', ['slen', v], ['lit', c]])
            for s in S[:30]:
                if s:
                    for p in ('s_startsWith', 's_endsWith', 's_includes'): add(['prim', p, v, ['lit', s]])
            for ch in sorted(set(c for s in S for c in s if len(s) == 1 or True))[:24]:
                add(['eq', ['sat', v, ['lit', 0]], ['lit', ch]]); add(['prim', 's_includes', v, ['lit', ch]])
            add(['eq', ['prim', 's_trim', v], ['lit', '']])
            add(['eq', ['prim', 's_toUpperCase', v], v]); add(['eq', ['prim', 's_toLowerCase', v], v])
        if isl and not k.startswith('L<U'):
            for c in (0, 1, 2): add(['eq', ['llen', v], ['lit', c]])
            for c in (2, 3): add(['lt', ['llen', v], ['lit', c]])
        if isobj:
            keys = set()
            for x in col:
                if isinstance(x, dict) and '$rec' in x: keys.update(x['$rec'].keys())
            for s in sorted(keys)[:20] + [s for s in S if s][:20]: add(['prim_ohas', v, ['lit', s]])
            add(['eq', ['olen', v], ['lit', 0]])
            # MG1 extension: field equals a small literal (options.flag === true): typed READ tables carry rows with such fields
            for key in sorted(keys)[:12] + [s for s in S if s][:6]:
                for lit in (True, False, 0, 1, ''):
                    add(['eq', ['oget', v, ['lit', key]], ['lit', lit]])
    # pairs of params of the same simple kind
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            if ks[i] == ks[j] and ks[i] in ('num', 'str'):
                a, b = ['var', names[i]], ['var', names[j]]
                add(['eq', a, b]); add(['lt', a, b]); add(['le', a, b])
    out = []
    for c in conds:
        out.append(['ohas', c[1], c[2]] if c[0] == 'prim_ohas' else c)
    return out[:cap]

def popc(x): return bin(x).count('1')

def dnf_search(lits, T, n, maxterms=4, topk=220):
    """lits: list of (bits, expr). T: bit mask of rows that must be True. Exact: result evaluates True exactly on T."""
    full = (1 << n) - 1; notT = full & ~T
    if T == 0 or T == full: return None
    allits = []
    for b, e in lits:
        if b == 0 or b == full: continue
        allits.append((b, e)); allits.append((b ^ full, ['not', e]))
    for b, e in allits:
        if b == T: return e
    pure = [(b, e, 1) for b, e in allits if b & notT == 0]
    top = sorted(allits, key=lambda x: -popc(x[0] & T))[:topk]
    terms = list(pure)
    for i in range(len(top)):
        bi, ei = top[i]
        for j in range(i + 1, len(top)):
            bj, ej = top[j]; b = bi & bj
            if b and b & notT == 0 and b != bi and b != bj: terms.append((b, ['and', ei, ej], 2))
    if not terms: return None
    cov = 0; chosen = []
    while cov != T and len(chosen) < maxterms:
        best = None; bg = 0
        for t in terms:
            g = popc(t[0] & T & ~cov)
            if g > bg or (g == bg and g > 0 and best is not None and t[2] < best[2]): best = t; bg = g
        if best is None or bg == 0: return None
        chosen.append(best); cov |= best[0]
    if cov != T: return None
    e = chosen[0][1]
    for t in chosen[1:]: e = ['or', e, t[1]]
    return e

def bits_from_cols(conds, cols, n):
    lits = []; seen = set()
    for c, col in zip(conds, cols):
        if col is None or len(col) != n: continue
        if any(not isinstance(x, bool) for x in col): continue
        b = 0
        for i, x in enumerate(col):
            if x: b |= (1 << i)
        if b in seen: continue
        seen.add(b); lits.append((b, c))
    return lits

# ---------------------------------------------------------------- objects
def obj_leaf_cands(names, ks, ok, rows, S):
    cands = []
    for ix, (nm, k) in enumerate(zip(names, ks)):
        if k != 'obj': continue
        p = ['var', nm]; keys = []
        for r in rows:
            x = r['in'][ix]
            if isinstance(x, dict) and '$rec' in x:
                for kk in x['$rec']:
                    if kk not in keys: keys.append(kk)
        for s in S:
            if s and s not in keys and len(s) <= 24: keys.append(s)
        keys = keys[:40]
        outs = [json.dumps(r['out'], sort_keys=True) for r in rows]
        from collections import Counter
        dflt = [json.loads(o) for o, _ in Counter(outs).most_common(3)]
        if ok == 'num': cands.append(['olen', p])
        if ok == 'L<str>': cands.append(['okeys', p])
        for kk in keys:
            kl = ['lit', kk]
            if ok == 'bool': cands.append(['ohas', p, kl]); cands.append(['not', ['ohas', p, kl]])
            if ok == ANYKEY: cands.append(['oget', p, kl])
            if ok in ('num', 'str', 'bool', 'null', 'absent'):
                mem = UMEM[ANYKEY]
                for d in dflt:
                    if isinstance(d, dict): continue
                    brs = []
                    for m in mem:
                        nmv = 'q_%s' % (m[:3].replace('<', 'x').replace('{', 'x').replace(':', 'x'))
                        brs.append([m, nmv + str(len(brs)), ['var', nmv + str(len(brs))] if m == ok else ['lit', d]])
                    cands.append(['case', ['oget', p, kl], brs])
    return cands
