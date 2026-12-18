import Obj3
import M8
import Inst8
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3

/-! PARALLEL BEYOND "SEPARATE DATA": a reduction.
    Adding four numbers into cell 10.  One at a time, or two halves at the same time (into two own cells) and then the two results.
    * both versions meet the SAME exact wish (cell 10 = the sum written one way; the helper cells 4,5 may change),
    * the parallel version is allowed only because its two halves write different cells and read cells nobody writes,
    * the "shared total" way (both halves add into cell 10) is refused for ANY certificate. -/
namespace InstPar

def st (r : Nat) (fwd : Bool) (σ : List M8.T) (path : List Nat := []) : Step M8.Op := ⟨r, fwd, σ, path⟩

abbrev WA := WAtom M8.Op
def c0 := tv 0
def c1 := tv 1
def c2 := tv 2
def c3 := tv 3

def seqSum : M8.T := tadd (tadd (tadd c0 c1) c2) c3

/-- THE WISH: cell 10 is the sum (written as ((c0+c1)+c2)+c3); only helper cells 4, 5 and the result cell 10 may change. -/
def w : List WA := [.eqT 10 seqSum, .frame [4, 5, 10]]

/-- One at a time. -/
def oneByOne : Cmd G8 :=
  .seq (.assign 10 (tadd c0 c1)) (.seq (.assign 10 (tadd (tv 10) c2)) (.assign 10 (tadd (tv 10) c3)))

/-- Two halves at the same time into their own cells, then the two results. -/
def halves : Cmd G8 :=
  .seq (.par (.assign 4 (tadd c0 c1)) (.assign 5 (tadd c2 c3))) (.assign 10 (tadd (tv 4) (tv 5)))

/-- Both halves add into ONE shared cell. -/
def shared : Cmd G8 :=
  .seq (.assign 10 (tlit 0)) (.par (.assign 10 (tadd (tv 10) (tadd c0 c1))) (.assign 10 (tadd (tv 10) (tadd c2 c3))))

theorem oneByOne_valid : validD m8 w oneByOne [] = true := by decide

/-- ONE kernel step turns the two-halves result ((a+b)+(c+d)) into the one-by-one form (((a+b)+c)+d): associativity, backwards. -/
def cert : List (Nat × List (Step M8.Op)) := [(10, [st 1 false [tadd c0 c1, c2, c3]])]

theorem halves_valid : validD m8 w halves cert = true := by decide
theorem halves_needs_the_step : validD m8 w halves [] = false := by decide

theorem shared_race : raceFreeB m8 shared = false := by decide

/-- The version with the shared total is refused, for ANY certificate: it has a race. -/
theorem shared_refused : ∀ certs, validD m8 w shared certs = false := fun certs => by simp [validD, shared_race]

/-- The parallel version and the one-by-one version give the same answer in cell 10, from every start. -/
theorem same_meaning : ∀ s, den halves s 10 = den oneByOne s 10 := by
  intro s
  have a1 := soundL (validD_sound m8 halves_valid) s (.eqT 10 seqSum) (by simp [w])
  have a2 := soundL (validD_sound m8 oneByOne_valid) s (.eqT 10 seqSum) (by simp [w])
  simp only [WAtom.holds] at a1 a2
  rw [a1, a2]

/-- And everything outside the helper cells and cell 10 is untouched by both. -/
theorem both_keep_the_rest : ∀ s k, k ≠ 4 → k ≠ 5 → k ≠ 10 → den halves s k = s k ∧ den oneByOne s k = s k := by
  intro s k h4 h5 h10
  have a1 := soundL (validD_sound m8 halves_valid) s (.frame [4, 5, 10]) (by simp [w])
  have a2 := soundL (validD_sound m8 oneByOne_valid) s (.frame [4, 5, 10]) (by simp [w])
  simp only [WAtom.holds] at a1 a2
  exact ⟨a1 k (by simp [h4, h5, h10]), a2 k (by simp [h4, h5, h10])⟩

/-- One half reads the cell the other half writes at the same time: a race, refused for any certificate. -/
def halvesReadEachOther : Cmd G8 :=
  .seq (.par (.assign 4 (tadd c0 c1)) (.assign 5 (tadd (tv 4) c2))) (.assign 10 (tadd (tv 4) (tv 5)))
theorem readEachOther_refused : ∀ certs, validD m8 w halvesReadEachOther certs = false := fun certs => by
  have : raceFreeB m8 halvesReadEachOther = false := by decide
  simp [validD, this]

end InstPar
