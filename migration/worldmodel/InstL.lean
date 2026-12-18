import Obj3
import Lst
open Kernel World3 TmLang Bridge3 Lst Obj3 Loose

/-! THE LIST / LOOP / CLOSURE LANGUAGE as a second language of the SAME program layer.
    Nothing was changed in Kernel, World3, Loose3, Outside3, Bridge3 or Obj3 to add it. -/
namespace InstL

def lst (tbl : Nat → Int → Int) : Calc Lst.Op Lst.V :=
  { I := Lst.I tbl, isZero := fun v => decide (asN v = 0), R := Lst.rules, mkIte := Lst.tite, const := Lst.tconst,
    ev_ite := by intro ρ c a b; rw [Lst.ev_ite]; simp,
    ev_const := fun ρ v => Lst.ev_const tbl ρ v }

def tbl0 : Nat → Int → Int := fun k x => if k = 0 then x + 1 else 2 * x
abbrev GL : Lang := (lst tbl0).G
abbrev C := Cmd GL

def f := tfn 0
def g := tfn 1

-- Program P: two passes over a list (map g, then map f), then a sum.   Program Q: one pass (map (f after g)), then the sum.
def P : C := .seq (.assign 2 (tmap f (tmap g (tv 0)))) (.assign 3 (tsum (tv 2)))
def Q : C := .seq (.assign 2 (tmap (tcomp f g) (tv 0))) (.assign 3 (tsum (tv 2)))
def st (r : Nat) (σ : List Lst.T) (path : List Nat := []) : Step Lst.Op := ⟨r, true, σ, path⟩
def csPQ : List (List (Step Lst.Op)) := [[st 6 [f, g, tv 0]]]       -- one derivation: the fusion rule

-- the move P -> Q is accepted (one pass instead of two), the other way round needs the reverse step
example : moveOKS (lst tbl0) P Q csPQ = true := by decide
example : moveOKS (lst tbl0) P Q [] = false := by decide
example : moveOKS (lst tbl0) P P [] = true := by decide
-- a wrong fusion (the closures composed the wrong way) is refused whatever derivation is offered
def Qbad : C := .seq (.assign 2 (tmap (tcomp g f) (tv 0))) (.assign 3 (tsum (tv 2)))
example : moveOKS (lst tbl0) P Qbad csPQ = false := by decide

-- the wish: cell 3 is the sum of (f after g) over cell 0, and nothing but cells 2 and 3 change
def W : List (WAtom Lst.Op) := [.eqT 3 (tsum (tmap (tcomp f g) (tv 0))), .frame [2, 3]]
example : validD (lst tbl0) W Q [] = true := by decide
example : validD (lst tbl0) W P [(3, [st 6 [f, g, tv 0] [0]])] = true := by decide
example : validD (lst tbl0) W P [] = false := by decide

-- the same object API: a valid object for P, the move to Q keeps it valid (a proof, for the real language)
theorem P_valid : (Object.mk (holdsD (lst tbl0) W) P : Object (lst tbl0)).valid (lst tbl0) :=
  validD_sound (lst tbl0) (certs := [(3, [st 6 [f, g, tv 0] [0]])]) (by decide)

theorem Q_valid : (Object.mk (holdsD (lst tbl0) W) Q : Object (lst tbl0)).valid (lst tbl0) :=
  move_valid (lst tbl0) (o := ⟨holdsD (lst tbl0) W, P⟩) (q := Q) (cs := csPQ) P_valid (by
    unfold Object.move
    simp only [show moveOKS (lst tbl0) P Q csPQ = true by decide, ↓reduceIte])

-- parallel parts over lists: independent parts are legal, a clash is refused
def par1 : C := .par (.assign 2 (tmap f (tv 0))) (.assign 3 (tmap g (tv 1)))
def par2 : C := .par (.assign 2 (tmap f (tv 0))) (.assign 0 tnil)
example : raceFreeB (lst tbl0) par1 = true := by decide
example : raceFreeB (lst tbl0) par2 = false := by decide

-- indexed write then read back, inside a program (list known to have 3 places)
def L3 := tcons (tnum 5) (tcons (tnum 6) (tcons (tnum 7) (tv 1)))
def RW : C := .seq (.assign 2 (tset L3 (tnum 1) (tnum 9))) (.assign 3 (tget (tv 2) (tnum 1)))
def W2 : List (WAtom Lst.Op) := [.eqT 3 (tnum 9), .frame [2, 3]]
example : validD (lst tbl0) W2 RW [(3, [st 15 [L3, tnum 1, tnum 9]])] = true := by decide
example : validD (lst tbl0) W2 RW [] = false := by decide

end InstL
#print axioms InstL.P_valid
#print axioms InstL.Q_valid
