"""PR3 bucket B1: string-observer abstraction (a SOUND speed-up for unsat checks, no new proof rule).
Before a solver query "assumptions AND not(goal)" is given to z3, every subterm whose sort is NOT a string (Seq) but that has a string
child (Length(s), s1 == s2, the code unit at s[i], ...) is replaced by a fresh constant of its sort; equal terms get the same constant.
If the abstracted query is unsat, the original is unsat too: the original query is the abstracted one with each fresh constant set to
the term it replaced (generalisation can only add models, never remove them). If the abstracted query is not unsat, nothing is
concluded and the ORIGINAL query is run exactly as before. So verdicts can only move from "timeout" to "unsat" when the facts that were
needed did not depend on what the strings contain. Used in: inv.chk (loop invariant obligations) and p2eq goals (end equality)."""
import os, time
from z3 import Solver, unsat, is_app, Const, Z3_SEQ_SORT, substitute, BoolVal, And, Not

STATS = {'inv_abs_unsat': 0, 'inv_tries': 0, 'goal_abs_unsat': 0, 'goal_tries': 0}
ABS_MS = int(os.environ.get('PV_ABS_MS', '3000'))


def _is_seq(e):
    return e.sort().kind() == Z3_SEQ_SORT


def abstract(terms):
    """-> list of abstracted terms (same order). One fresh constant per distinct observer term."""
    memo = {}; fresh = {}; pairs = []

    def has_seq(e):
        k = e.get_id()
        if k in memo: return memo[k]
        r = _is_seq(e) or (is_app(e) and any(has_seq(c) for c in e.children()))
        memo[k] = r
        return r

    def collect(e, seen):
        k = e.get_id()
        if k in seen: return
        seen.add(k)
        if not has_seq(e): return
        if not _is_seq(e) and is_app(e) and any(_is_seq(c) for c in e.children()):
            if k not in fresh:
                v = Const('pr3abs_%d' % len(fresh), e.sort()); fresh[k] = v; pairs.append((e, v))
            return
        if is_app(e):
            for c in e.children(): collect(c, seen)
    seen = set()
    for t in terms: collect(t, seen)
    if not pairs: return None
    out = [substitute(t, *pairs) for t in terms]
    # after replacement a string may still occur (e.g. inside a string-sorted If); that is fine: z3 still sees a smaller problem
    return out


def abs_unsat(assump, goal_neg, ms=ABS_MS):
    """True when (assump AND goal_neg) is unsat after abstraction (=> unsat originally)."""
    a = abstract(list(assump) + [goal_neg])
    if a is None: return False
    s = Solver(); s.set('timeout', ms); s.add(*a)
    return s.check() == unsat


def install():
    import inv, p2eq
    if getattr(inv, '_pr3abs', False): return
    orig_chk = inv.chk

    def chk(assump, goal, ms=int(os.environ.get("INV_CHK_MS", "8000"))):
        # same preprocessing as inv.chk (EQ substitution, inv_eqn rewrite), then the abstracted try, then the original unchanged
        STATS['inv_tries'] += 1
        try:
            a2 = list(assump) + list(inv.INV.base); g2 = goal
            sub = inv.eq_subst()
            if sub:
                a2 = [substitute(x, *sub) for x in a2] + inv.eq_mixed_facts(); g2 = substitute(g2, *sub)
            g2 = inv.rw_eq(g2); a2 = [inv.rw_eq(x) for x in a2]
            if abs_unsat(a2, g2):
                STATS['inv_abs_unsat'] += 1
                return 'unsat'
        except Exception:
            pass
        return orig_chk(assump, goal, ms)
    inv.chk = chk
    orig_ce = p2eq.check_equiv2
    orig_goals = p2eq.goals

    def check_equiv2(RA, RB, params, ms1=4000, ms2=25000, total_s=150, nwit=4, assume=(), consts=None):
        ca, cb = p2eq.cut_conds(RA), p2eq.cut_conds(RB)
        notcut = [Not(c) for c, _ in ca + cb] + list(assume)
        G = orig_goals(RA, RB)
        keep = []
        for g, lab in G:
            STATS['goal_tries'] += 1
            try:
                if abs_unsat(notcut, g): STATS['goal_abs_unsat'] += 1; continue
            except Exception:
                pass
            keep.append((g, lab))
        p2eq.goals = lambda ra, rb: keep
        try:
            r = orig_ce(RA, RB, params, ms1=ms1, ms2=ms2, total_s=total_s, nwit=nwit, assume=assume, consts=consts)
        finally:
            p2eq.goals = orig_goals
        r['abs_goals'] = '%d of %d goals closed by string-observer abstraction' % (len(G) - len(keep), len(G))
        if not G: r['abs_goals'] = 'no goals'
        return r
    p2eq.check_equiv2 = check_equiv2
    inv._pr3abs = True
