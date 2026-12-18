import DPlan3
import Std.Data.HashSet
import Std.Data.HashMap
open Kernel World3 Loose TmLang Bridge3 Obj3 Plan3 DPlan3

/-! INDEXED TABLES for the split checks.  The list version scans a wish for every cell (quadratic).
    Here each wish is put into a table ONCE, then every cell is looked up in constant time.
    Every definition below is proven to give exactly the same answer as the list version. -/

namespace DPlan3
variable {Op V : Type} [BEq Op] [LawfulBEq Op]
variable (K : Calc Op V)

/-- Table of the "cell = term" atoms; the FIRST atom for a cell wins (as in `defOf`). -/
def mkDefs (w : List (WAtom Op)) : Std.HashMap Nat (Tm Op) :=
  w.foldr (fun a m => match a with | .eqT j t => m.insert j t | _ => m) {}

theorem mkDefs_get : ∀ (w : List (WAtom Op)) (k : Nat), (mkDefs w)[k]? = defOf w k
  | [], k => by simp [mkDefs, defOf]
  | a :: as, k => by
      have ih := mkDefs_get as k
      cases a with
      | eqT j t =>
        by_cases hj : j = k
        · subst hj; simp [mkDefs, defOf, List.findSome?_cons] 
        · simp only [mkDefs, List.foldr_cons] at ih ⊢
          simp [Std.HashMap.getElem?_insert, hj, defOf, List.findSome?_cons, ih]
      | frame ks =>
        simp only [mkDefs, List.foldr_cons] at ih ⊢
        simp [defOf, List.findSome?_cons, ih]

/-- The frame atoms of a wish, each as a set. -/
def mkFrames (w : List (WAtom Op)) : List (Std.HashSet Nat) :=
  w.filterMap (fun a => match a with | .frame ks => some (Std.HashSet.ofList ks) | _ => none)

def stableFast (fs : List (Std.HashSet Nat)) (k : Nat) : Bool := fs.any (fun s => !s.contains k)

theorem stableFast_eq : ∀ (w : List (WAtom Op)) (k : Nat), stableFast (mkFrames w) k = stableIn w k
  | [], k => by simp [stableFast, mkFrames, stableIn]
  | a :: as, k => by
      have ih := stableFast_eq as k
      cases a with
      | eqT j t => simpa [stableFast, mkFrames, stableIn, List.filterMap_cons] using ih
      | frame ks =>
        simp only [stableFast, mkFrames, stableIn, List.filterMap_cons, List.any_cons, Std.HashSet.contains_ofList] at ih ⊢
        rw [ih]


/-- `sumW` with the two tables built once. -/
def sumWF (w : List (WAtom Op)) (S : Nat → Tm Op) (bad : Nat → Bool) : (Nat → Tm Op) × (Nat → Bool) :=
  let m := mkDefs w
  let fs := mkFrames w
  (fun k => match m[k]? with | some t => subst S t | none => S k,
   fun k => match m[k]? with | some t => (vars t).any bad | none => !(stableFast fs k) || bad k)

theorem sumWF_eq (w : List (WAtom Op)) (S : Nat → Tm Op) (bad : Nat → Bool) : sumWF w S bad = sumW w S bad := by
  simp only [sumWF, sumW]
  congr 1
  · funext k; rw [mkDefs_get]; rfl
  · funext k; rw [mkDefs_get, stableFast_eq]; rfl

def sumSeqF (A B : List (WAtom Op)) : (Nat → Tm Op) × (Nat → Bool) :=
  let r1 := sumWF A (id0 : (Nat → Tm Op) × (Nat → Bool)).1 (id0 : (Nat → Tm Op) × (Nat → Bool)).2
  sumWF B r1.1 r1.2

theorem sumSeqF_eq (A B : List (WAtom Op)) : sumSeqF A B = sumSeq A B := by
  simp only [sumSeqF, sumSeq, sumWF_eq]

/-- `frameWithin` with the target frame already a set. -/
def frameWithinF (A : List (WAtom Op)) (s : Std.HashSet Nat) : Bool :=
  A.any (fun x => match x with | .frame ka => ka.all (fun k => s.contains k) | _ => false)

theorem frameWithinF_eq (A : List (WAtom Op)) (ks : List Nat) :
    frameWithinF A (Std.HashSet.ofList ks) = frameWithin A ks := by
  simp only [frameWithinF, frameWithin, subsetB, Std.HashSet.contains_ofList]
  rfl

/-- `splitSeqD` with indexed tables. -/
def splitSeqFastD (L A B : List (WAtom Op)) (certs : List (Nat × List (Step Op))) : Bool :=
  let r := sumSeqF A B
  L.all (fun a => match a with
    | .eqT k t => !(r.2 k) && K.check (r.1 k) t (certFor certs k)
    | .frame ks => let s := Std.HashSet.ofList ks; frameWithinF A s && frameWithinF B s)

theorem splitSeqFastD_eq (L A B : List (WAtom Op)) (certs : List (Nat × List (Step Op))) :
    splitSeqFastD K L A B certs = splitSeqD K L A B certs := by
  simp only [splitSeqFastD, splitSeqD, sumSeqF_eq, frameWithinF_eq]
  rfl

/-- `splitIteD` with indexed tables. -/
def splitIteFastD (L A B : List (WAtom Op)) (e : Tm Op) (certs : List (Nat × List (Step Op))) : Bool :=
  let ra := sumWF A (id0 : (Nat → Tm Op) × (Nat → Bool)).1 (id0 : (Nat → Tm Op) × (Nat → Bool)).2
  let rb := sumWF B (id0 : (Nat → Tm Op) × (Nat → Bool)).1 (id0 : (Nat → Tm Op) × (Nat → Bool)).2
  L.all (fun a => match a with
    | .eqT k t => !(ra.2 k) && !(rb.2 k) && K.check (K.mkIte e (ra.1 k) (rb.1 k)) t (certFor certs k)
    | .frame ks => let s := Std.HashSet.ofList ks; frameWithinF A s && frameWithinF B s)

theorem splitIteFastD_eq (L A B : List (WAtom Op)) (e : Tm Op) (certs : List (Nat × List (Step Op))) :
    splitIteFastD K L A B e certs = splitIteD K L A B e certs := by
  simp only [splitIteFastD, splitIteD, sumWF_eq, frameWithinF_eq]
  rfl

end DPlan3
