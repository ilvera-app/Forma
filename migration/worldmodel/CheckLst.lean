import Lst
open Kernel Lst

#print axioms Lst.check_sound
#print axioms Lst.getSetSame
#print axioms Lst.getSetOther
#print axioms Lst.mapMap
#print axioms Lst.appendNil
#print axioms Lst.lenLB_ok
#print axioms Lst.isList_ok
#print axioms Lst.isNum_ok

namespace CL
-- rule indices: 0 addComm 1 addAssoc 2 mulComm 3 appComp 4 mapNil 5 mapCons 6 mapMap 7 sumNil 8 sumCons 9 sumAppend
-- 10 lenMap 11 lenAppend 12 appendAssoc 13 lenSet 14 appendNil 15 getSetSame 16 getSetOther
def st (r : Nat) (σ : List T) (path : List Nat := []) : Step Op := ⟨r, true, σ, path⟩
def f := tfn 0
def g := tfn 1
def xs := tv 0
def tbl0 : Nat → Int → Int := fun k x => if k = 0 then x + 1 else 2 * x

-- two passes become one
example : check tbl0 (tsum (tmap f (tmap g xs))) (tsum (tmap (tcomp f g) xs)) [st 6 [f, g, xs] [0]] = true := by decide
-- the length does not change through two maps
example : check tbl0 (tlen (tmap f (tmap g xs))) (tlen xs) [st 10 [f, tmap g xs], st 10 [g, xs]] = true := by decide
-- sum of a list made by two pieces
example : check tbl0 (tsum (tappend xs (tv 1))) (tadd (tsum xs) (tsum (tv 1))) [st 9 [xs, tv 1]] = true := by decide
-- read back what was written, then read another place; list known to have at least 3 places
def L3 := tcons (tnum 5) (tcons (tnum 6) (tcons (tnum 7) (tv 1)))
example : check tbl0 (tget (tset L3 (tnum 1) (tnum 9)) (tnum 1)) (tnum 9) [st 15 [L3, tnum 1, tnum 9]] = true := by decide
example : check tbl0 (tget (tset L3 (tnum 1) (tnum 9)) (tnum 2)) (tget L3 (tnum 2)) [st 16 [L3, tnum 1, tnum 9, tnum 2]] = true := by decide
-- two writes, read the first: both rules, in order
example : check tbl0 (tget (tset (tset L3 (tnum 1) (tnum 9)) (tnum 2) (tnum 4)) (tnum 1)) (tnum 9)
    [st 16 [tset L3 (tnum 1) (tnum 9), tnum 2, tnum 4, tnum 1], st 15 [L3, tnum 1, tnum 9]] = true := by decide
-- refused: reading back a write when the list may be too short
example : check tbl0 (tget (tset xs (tnum 1) (tnum 9)) (tnum 1)) (tnum 9) [st 15 [xs, tnum 1, tnum 9]] = false := by decide
-- refused: index equal to length of the known part
example : check tbl0 (tget (tset (tcons (tnum 1) (tv 1)) (tnum 1) (tnum 9)) (tnum 1)) (tnum 9)
    [st 15 [tcons (tnum 1) (tv 1), tnum 1, tnum 9]] = false := by decide
-- refused: other place when the two literals are the same
example : check tbl0 (tget (tset L3 (tnum 1) (tnum 9)) (tnum 1)) (tget L3 (tnum 1)) [st 16 [L3, tnum 1, tnum 9, tnum 1]] = false := by decide
-- refused: xs ++ [] = xs when xs may be a number
example : check tbl0 (tappend xs tnil) xs [st 14 [xs]] = false := by decide
-- accepted: when xs is certainly a list
example : check tbl0 (tappend (tmap f xs) tnil) (tmap f xs) [st 14 [tmap f xs]] = true := by decide
-- refused: wrong end term
example : check tbl0 (tsum (tmap f (tmap g xs))) (tsum (tmap (tcomp g f) xs)) [st 6 [f, g, xs] [0]] = false := by decide
end CL

-- the meaning, checked on a concrete table (the closure table is any function; here f x = x+1, g x = 2x)
example : asN (eval (I CL.tbl0) (fun _ => V.l [1, 2, 3]) (tsum (tmap CL.f (tmap CL.g CL.xs)))) = 15 := by decide
example : asN (eval (I CL.tbl0) (fun _ => V.l [1, 2, 3]) (tsum (tmap (tcomp CL.f CL.g) CL.xs))) = 15 := by decide
