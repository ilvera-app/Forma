import os
OUT = os.environ.get('EQDUMP', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pr3/out/eqdump.txt'))
def _install_eqdump():
    import inv
    from z3 import simplify, substitute, is_app
    orig = inv.chk
    n = [0]
    def chk(assump, goal, ms=8000):
        r = orig(assump, goal, ms)
        if r != 'unsat' and 'inv_eqn' in str(goal)[:100000] and n[0] < 6:
            n[0] += 1
            sub = inv.eq_subst(); g = substitute(goal, *sub) if sub else goal
            def find(e, out):
                if is_app(e) and e.decl().name() == 'inv_eqn': out.append(e); return
                if is_app(e):
                    for c in e.children(): find(c, out)
            es = []; find(g, es)
            with open(OUT, 'a', encoding='utf8') as f:
                for e in es[:2]:
                    x, y = simplify(e.arg(0)), simplify(e.arg(1))
                    f.write('==== result %s same=%s\nX: %s\nY: %s\n' % (r, x.eq(y), x.sexpr(), y.sexpr()))
        return r
    inv.chk = chk
