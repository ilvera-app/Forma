import Lst
open Kernel Lst
namespace CtlL
def st (r : Nat) (σ : List T) (path : List Nat := []) : Step Op := ⟨r, true, σ, path⟩
def f := tfn 0
def g := tfn 1
def xs := tv 0
def tbl0 : Nat → Int → Int := fun k x => if k = 0 then x + 1 else 2 * x
def L3 := tcons (tnum 5) (tcons (tnum 6) (tcons (tnum 7) (tv 1)))
-- M1: composition in the wrong order accepted
example : check tbl0 (tsum (tmap f (tmap g xs))) (tsum (tmap (tcomp g f) xs)) [st 6 [f, g, xs] [0]] = true := by decide
-- M2: read back a write on a list of unknown length accepted
example : check tbl0 (tget (tset xs (tnum 1) (tnum 9)) (tnum 1)) (tnum 9) [st 15 [xs, tnum 1, tnum 9]] = true := by decide
-- M3: xs ++ [] = xs accepted when xs may be a number
example : check tbl0 (tappend xs tnil) xs [st 14 [xs]] = true := by decide
-- M4: "other place" accepted when the places are the same
example : check tbl0 (tget (tset L3 (tnum 1) (tnum 9)) (tnum 1)) (tget L3 (tnum 1)) [st 16 [L3, tnum 1, tnum 9, tnum 1]] = true := by decide
-- M5: the rule xs ++ [] = xs built WITHOUT its check
example : Rule (Th tbl0) := eqRule (tappend (tv 0) tnil) (tv 0) (by
  intro ρ; simp only [ev_append, ev_nil, ev_var, asL_l, List.append_nil])
-- M6: a false rule: map f (map g xs) = map (g after f) xs
example : Rule (Th tbl0) := eqRule (tmap (tv 0) (tmap (tv 1) (tv 2))) (tmap (tcomp (tv 1) (tv 0)) (tv 2)) (by
  intro ρ; simp [ev_map, ev_comp, ev_var, asL, asF, List.map_map, Function.comp_def])
-- M7: a false rule: the length grows when a place is written
example : Rule (Th tbl0) := eqRule (tlen (tset (tv 0) (tv 1) (tv 2))) (tadd (tlen (tv 0)) (tnum 1)) (by
  intro ρ; simp [ev_len, ev_set, ev_add, ev_num, ev_var, asL, asN, length_setAt])
-- M8: read-back rule whose running check always says yes
example : Rule (Th tbl0) :=
  { lhs := tget (tset (tv 0) (tv 1) (tv 2)) (tv 1), rhs := tv 2,
    pre := fun ρ => 0 ≤ asN (ρ 1) ∧ (asN (ρ 1)).toNat < (asL (ρ 0)).length ∧ (∃ a, ρ 2 = .n a),
    sound := by sorry,
    chk := fun _ => true,
    chk_ok := by intro σl h ρ _; simp }
end CtlL
