t = open('rust_p2.py', encoding='utf-8').read()
a = t.index("    RA = {'paths': [], 'cuts': [], 'steps': 0}; RB = {'paths': [], 'cuts': [], 'steps': 0}\n    assume = []; consts = []\n    for pl in plist:")
b = t.index("    rec.update(eq)\n    # inputs: tests")
new = '''    RA = {'paths': [], 'cuts': [], 'steps': 0}; RB = {'paths': [], 'cuts': [], 'steps': 0}
    assume = []; consts = []; inv_notes = []; inv_ok = True; used_inv = False
    for pl in plist:
        lits = T.case_lits(pl)
        engine.DEADLINE[0] = time.time() + 120
        mkA = lambda pl=pl: run_function(D['progs'][f['abs']], f['fn'], None, bound=bound, build=lambda st: pl.build(st, False))
        mkB = lambda pl=pl: rust3_run(text, None, bound=bound, parsed=PARSED, build=lambda st: pl.build(st, True))[0]
        ra = mkA(); asmA = list(pl.assume); leavesA = list(pl.leaves)
        engine.DEADLINE[0] = time.time() + 120
        rb = mkB()
        asm_pl = list(asmA)
        if any(c[1] == 'loop-bound' for c in ra['cuts'] + rb['cuts']) and os.environ.get('NOINV') != '1' and primonly:
            # UNBOUNDED loops: relational invariant (inv.py). Only an upgrade: used for this case when every obligation is proven by z3
            try:
                import inv
                engine.DEADLINE[0] = time.time() + float(os.environ.get('INV_SECS', '180'))
                ra2, rb2, asm2, summ = inv.prove_loops(mkA, mkB, f['fn']['body'], PARSED[0][PARSED[2]]['body'], time.time() + float(os.environ.get('INV_SECS', '180')), base=list(pl.assume))
                ra, rb = ra2, rb2; asm_pl += list(asm2); inv_notes.append(summ); used_inv = True
            except Unsupported as e: inv_ok = False; rec['inv_fail'] = str(e)[:120]
            except Exception as e: inv_ok = False; rec['inv_fail'] = 'error: ' + repr(e)[:120]
        for R, src in ((RA, ra), (RB, rb)):
            R['paths'] += [(p + lits, k, s) for p, k, s in src['paths']]
            R['cuts'] += [(p + lits, w) for p, w in src['cuts']]
        assume += [Implies(And(*lits), a) if lits else a for a in asm_pl]
        for c, _ in leavesA:
            if not any(c.eq(x) for x in consts): consts.append(c)
    for n in sorted({n for pl in plist for n in pl.cases}):
        c = Bool('has_' + n)
        if not any(c.eq(x) for x in consts): consts.append(c)
    rec['paths'] = (len(RA['paths']), len(RB['paths'])); rec['plans'] = len(plist)
    eq = check_equiv2(RA, RB, consts, assume=assume, ms1=2500, ms2=9000, total_s=90, consts=consts)
    if has_vec and eq.get('status') == 'equal' and eq.get('domain') == 'all':
        eq['domain'] = 'bounded-vec'; eq['vec_max'] = T.VEC_MAX
    if used_inv:
        rec['inv'] = {'status': eq.get('status'), 'loops': inv_notes, 'cuts': eq.get('active_cuts')}
        if eq.get('status') == 'equal' and eq.get('domain') == 'all' and not eq.get('active_cuts'):
            eq['mode'] = 'loop-invariant'; eq['loops'] = inv_notes
'''
t = t[:a] + new + t[b:]
# witnesses: assemble typed args from leaves + case literals
old = t[t.index("    if st == 'diff' and primonly:"):t.index("    rec['summ_used'] = list(engine.SUMM_USED)")]
new2 = '''    if st == 'diff' and primonly:
        names = [c.decl().name() for c in consts]
        for w in rec.get('witnesses', []):
            try:
                args = []
                for i, x in enumerate(tt):
                    if isinstance(x, str): args.append(w[names.index('p%d' % i)])
                    else:
                        has = w[names.index('has_p%d' % i)][1]
                        args.append(w[names.index('p%d_v' % i)] if has else ['u'])
                js = '[' + ','.join('null' if a[0] == 'u' else ('true' if a[1] else 'false') if a[0] == 'b' else '"%s"' % a[1] if a[0] == 'd' else '[' + ','.join(map(str, a[1])) + ']' for a in args) + ']'
                e = T.exe_dec(run_exe(exe, [js])[0], rt)
                rr = real_eval(idx, [args], 'w')[0]
                conf.append({'args': args, 'rust': e, 'node': rr, 'differ': (not T.same(e, rr)) and e[0] != 'hang' and rr[0] != 'hang'})
            except Exception as exn:
                conf.append({'args': None, 'differ': False, 'error': repr(exn)[:80]})
        rec['confirm'] = conf
'''
t = t.replace(old, new2, 1)
open('rust_p2.py', 'w', encoding='utf-8').write(t)

y = open('types3.py', encoding='utf-8').read()
old = """        if k == 'opt':
            inner = t[1]
            if inner in ('num', 'str', 'bool'):
                c = Const(name, JV); self.assume.append(Or(JV.is_undef(c), getattr(JV, 'is_' + inner)(c)))
                if inner == 'str': self.assume.append(Implies(JV.is_str(c), Length(JV.s(c)) < 2 ** 32))
                self.leaf(c, 'opt-' + inner); return c
            has = self.cases[name]"""
new3 = """        if k == 'opt':
            inner = t[1]
            has = self.cases[name]"""
assert old in y
y = y.replace(old, new3, 1)
old = "        if t[0] == 'opt' and t[1] not in ('num', 'str', 'bool'): opt_names.append(name); scan(t[1], name + '_v')"
assert old in y
y = y.replace(old, "        if t[0] == 'opt': opt_names.append(name); scan(t[1], name + '_v')", 1)
open('types3.py', 'w', encoding='utf-8').write(y)
