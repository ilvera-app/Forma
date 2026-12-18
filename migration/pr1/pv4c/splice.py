t = open('rust_p2.py', encoding='utf-8').read()
a = t.index('def prove_one(row, idx, text, exe, rec, nrand=300):'); b = t.index('def compile_rs(text, name):')
t = t[:a] + open('prove_one_new.txt', encoding='utf-8').read() + t[b:]
t = t.replace("            if not ptypes_ok(row['types']) or row['retType'] not in ('num', 'str', 'bool', 'Option<str>'): raise Unsupported('type %s -> %s' % (row['types'], row['retType']))\n", "")
open('rust_p2.py', 'w', encoding='utf-8').write(t)
p = open('p2eq.py', encoding='utf-8').read()
p = p.replace("def check_equiv2(RA, RB, params, ms1=4000, ms2=25000, total_s=150, nwit=4, assume=()):", "def check_equiv2(RA, RB, params, ms1=4000, ms2=25000, total_s=150, nwit=4, assume=(), consts=None):")
p = p.replace("    consts = base_consts(params)\n", "    consts = consts if consts is not None else base_consts(params)\n")
open('p2eq.py', 'w', encoding='utf-8').write(p)
