import re, sys
p = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/lib/m16lib.py'); s = open(p, encoding='utf8').read()
assert 'MG2 constructs' not in s
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old[:60], s.count(old))
    s = s.replace(old, new)

rep("OBJTOKS = ['oget', 'ohas', 'okeys', 'olen', 'THROW']\n", """OBJTOKS = ['oget', 'ohas', 'okeys', 'olen', 'THROW']
# ---- MG2 constructs (appended AFTER every old token: old ids do not move)
SEARCH_STR = ['somec', 'everyc', 'findic']; SEARCH_RNG = ['somen', 'everyn', 'findin']
COERCE = ['tonum', 'tonumU', 'tostr', 'tostrb', 'tostrU']
MAPTOKS = ['mnew', 'mget', 'mgetn', 'mset', 'msetn', 'mhas', 'mhasn', 'msize', 'mkeys']
SETTOKS = ['snew', 'sadd', 'saddn', 'shas', 'shasn', 'ssize', 'svals']
SELF1A = ['num', 'str', 'L<num>', 'L<str>', ANYKEY, 'obj']; SELF1R = ['num', 'bool', 'str', 'L<num>', 'L<str>', ANYKEY]
SELF2A = [('num', 'num'), ('str', 'str'), ('str', 'num'), ('num', 'str'), ('L<num>', 'num'), (ANYKEY, ANYKEY), ('obj', 'obj'), ('L<num>', 'L<num>'), ('str', 'L<str>')]; SELF2R = ['num', 'bool', 'str', ANYKEY]
SELFTOKS = ['SELF#' + a + '#' + r for a in SELF1A for r in SELF1R] + ['SELF#' + a + '#' + b + '#' + r for a, b in SELF2A for r in SELF2R]
LEAF2 = ('mnew', 'snew')
MSOP = {'mget': 'mget', 'mgetn': 'mget', 'mhas': 'mhas', 'mhasn': 'mhas', 'mset': 'mset', 'msetn': 'mset', 'msize': 'msize', 'mkeys': 'mkeys',
        'sadd': 'sadd', 'saddn': 'sadd', 'shas': 'shas', 'shasn': 'shas', 'ssize': 'ssize', 'svals': 'svals'}
NEWOPS_FOLD = ('foldc', 'foldn')
def is_find(t): return t.startswith('some:') or t.startswith('every:') or t.startswith('findi:') or t.startswith('find:')
""")

rep("        toks += ['case:' + u for u in self.unions]\n", """        toks += ['case:' + u for u in self.unions]
        self.nold = len(toks)
        if not os.environ.get('MG2_NONEW'):
            toks += ['foldc', 'foldn']
            for a in elems: toks += ['some:' + a, 'every:' + a, 'findi:' + a, 'find:' + a]
            toks += SEARCH_STR + SEARCH_RNG + COERCE + MAPTOKS + SETTOKS + SELFTOKS
        self.cursig = None
""")
rep("or t in ('LT', 'LF', 'LIST0', 'NULLV', 'ABSV', 'THROW')", "or t in ('LT', 'LF', 'LIST0', 'NULLV', 'ABSV', 'THROW') or t in LEAF2")

rep("        if t in PRIMS: return [(a, None) for a in PRIMS[t][0]]\n", """        if t in PRIMS: return [(a, None) for a in PRIMS[t][0]]
        if t == 'foldc': return [('str', None), (T, None), (T, [T, 'str'])]
        if t == 'foldn': return [('num', None), (T, None), (T, [T, 'num'])]
        if is_find(t):
            a = t.split(':', 1)[1]
            if t.startswith('find:'): return [(lst(a), None), ('bool', [a]), (a, None)]
            return [(lst(a), None), ('bool', [a])]
        if t in ('somec', 'everyc', 'findic'): return [('str', None), ('bool', ['str'])]
        if t in ('somen', 'everyn', 'findin'): return [('num', None), ('bool', ['num'])]
        if t == 'tonum': return [('str', None)]
        if t == 'tonumU' or t == 'tostrU': return [(ANYKEY, None)]
        if t == 'tostr': return [('num', None)]
        if t == 'tostrb': return [('bool', None)]
        if t in ('mget', 'mhas'): return [('map', None), ('str', None)]
        if t in ('mgetn', 'mhasn'): return [('map', None), ('num', None)]
        if t == 'mset': return [('map', None), ('str', None), (ANYKEY, None)]
        if t == 'msetn': return [('map', None), ('num', None), (ANYKEY, None)]
        if t in ('msize', 'mkeys'): return [('map', None)]
        if t in ('sadd', 'shas'): return [('set', None), ('str', None)]
        if t in ('saddn', 'shasn'): return [('set', None), ('num', None)]
        if t in ('ssize', 'svals'): return [('set', None)]
        if t.startswith('SELF#'): p = t.split('#'); return [(a, None) for a in p[1:-1]]
""")

rep("        if t in PRIMS: return T == PRIMS[t][1]\n", """        if t in PRIMS: return T == PRIMS[t][1]
        if t in ('foldc', 'foldn'): return True
        if t.startswith('some:') or t.startswith('every:') or t in ('somec', 'everyc', 'somen', 'everyn'): return T == 'bool'
        if t.startswith('findi:') or t in ('findic', 'findin'): return T == 'num'
        if t.startswith('find:'): return T == t[5:]
        if t in ('tonum', 'tonumU', 'msize', 'ssize'): return T == 'num'
        if t in ('tostr', 'tostrb', 'tostrU'): return T == 'str'
        if t in ('mget', 'mgetn'): return T == ANYKEY
        if t in ('mset', 'msetn', 'mnew'): return T == 'map'
        if t in ('sadd', 'saddn', 'snew'): return T == 'set'
        if t in ('mhas', 'mhasn', 'shas', 'shasn'): return T == 'bool'
        if t in ('mkeys', 'svals'): return T == 'L<' + ANYKEY + '>'
        if t.startswith('SELF#'): return T == t.split('#')[-1] and (self.cursig == 'ALL' or (self.cursig is not None and tuple(t.split('#')[1:-1]) == self.cursig[0] and T == self.cursig[1]))
""")
rep("        key = (T, tuple(scope_keys), tuple(bound_keys[:4]))\n        m = self._mc.get(key)", "        key = (T, tuple(scope_keys), tuple(bound_keys[:4]), self.cursig)\n        m = self._mc.get(key)")
rep("        return self._mc[('leaf', T, tuple(scope_keys), tuple(bound_keys[:4]))]", "        return self._mc[('leaf', T, tuple(scope_keys), tuple(bound_keys[:4]), self.cursig)]")
rep("        leafm = m & self.leaf\n        self._mc[('leaf',) + key] = leafm", "        leafm = m & self.leaf\n        self._mc[('leaf',) + key] = leafm")

rep("    if tok.startswith('typeis:'): return ['typeis', tok[7:], sub(0)]\n", """    if tok.startswith('typeis:'): return ['typeis', tok[7:], sub(0)]
    if tok in ('tonum', 'tonumU'): return ['tonum', sub(0)]
    if tok in ('tostr', 'tostrb', 'tostrU'): return ['tostr', sub(0)]
    if tok in ('mnew', 'snew'): return [tok]
    if tok in MSOP: return [MSOP[tok]] + [sub(i) for i in range(len(kids))]
    if tok.startswith('SELF#'): return ['self'] + [sub(i) for i in range(len(kids))]
""")
rep("    if tok.startswith('map:'):\n        a = tok[4:]; nm = 'q%d' % u; return ['map', sub(0), nm, sub(1, [(nm, a)] + bound)]\n", """    if tok.startswith('map:'):
        a = tok[4:]; nm = 'q%d' % u; return ['map', sub(0), nm, sub(1, [(nm, a)] + bound)]
    if tok in ('foldc', 'foldn'):
        n1, n2 = 'q%da' % u, 'q%de' % u; return [tok, sub(0), sub(1), n1, n2, sub(2, [(n2, 'str' if tok == 'foldc' else 'num'), (n1, T)] + bound)]
    if is_find(tok):
        a = tok.split(':', 1)[1]; nm = 'q%d' % u; op = tok.split(':')[0]
        r = [op, sub(0), nm, sub(1, [(nm, a)] + bound)]
        return r + ([sub(2)] if op == 'find' else [])
    if tok in ('somec', 'everyc', 'findic', 'somen', 'everyn', 'findin'):
        nm = 'q%d' % u; return [tok, sub(0), nm, sub(1, [(nm, 'str' if tok.endswith('c') else 'num')] + bound)]
""")
open(p, 'w', encoding='utf8').write(s)
print('ok')
