"""Rust-side models of helpers that exist only in the t4 runtime (t4/ty1/rt/rtlib.rs). Installed by pv_glue.py.
Each model and its status (exact / assumed) is listed in pr2/TRUST_ADD.md. Unknown helpers still raise Unsupported (honest UNKNOWN)."""
from z3 import Not, fpLT, fpGT, fpLEQ, fpGEQ


def install():
    import rust3
    from sem import JV
    E = rust3.Rust3Engine
    if getattr(E, '_t4h', False):
        return
    old = E.rhelper

    def rhelper(self, name, vals):
        n = lambda i: JV.n(vals[i])
        # f_not_lt(a,b) = a.partial_cmp(&b) != Some(Less)  ==  not (a < b) in IEEE (NaN -> true). Exact.
        if name == 'f_not_lt': return JV.bool(Not(fpLT(n(0), n(1))))
        if name == 'f_not_gt': return JV.bool(Not(fpGT(n(0), n(1))))
        # f_not_le(a,b) = partial_cmp not in {Less, Equal}  ==  not (a <= b). Exact.
        if name == 'f_not_le': return JV.bool(Not(fpLEQ(n(0), n(1))))
        if name == 'f_not_ge': return JV.bool(Not(fpGEQ(n(0), n(1))))
        return old(self, name, vals)
    E.rhelper = rhelper
    E._t4h = True
    import pv_uni
    pv_uni.install()   # PR2 step 4: Rust enum for one value with two types (Uni<..>), return types only


_orig_install = install


def install():   # PR3 B1: also the string-observer abstraction (e2e/pv_abs.py, sound speed-up of unsat checks)
    _orig_install()
    import pv_abs
    pv_abs.install()
    import pv_pr3
    pv_pr3.install()   # PR3 Rust-side models (re_replace, ...)
    import pv_pr4
    pv_pr4.install()   # PR4: soundness fixes (loop heap check, Rust clone = copy) + arrays of any length (e2e/pv_pr4.py, pr4/TRUST_ADD.md)


_orig_install_pr4 = install


def install():   # PR5: new models (e2e/pv_pr5.py, pr5/TRUST_ADD.md)
    _orig_install_pr4()
    import pv_pr5
    pv_pr5.install()
