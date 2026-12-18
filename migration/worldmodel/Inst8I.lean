import Obj3
import Outside3
import Slots3
import M8
import Inst8
open Kernel World3 TmLang Bridge3 M8 Inst8 Loose Intent Intent2 Slots

namespace Inst8I
attribute [local simp] G_ev M8.ev_var M8.ev_lit M8.ev_add M8.ev_mul M8.ev_lt M8.ev_ite m8_I m8_isZero

/-! ### Example: "put one of the two numbers in cell 2" -/

/-- "cell 2 is both of them" -/
abbrev cBoth : Cand G8 := fun p => decide (p.2 2 = p.1 0 ∧ p.2 2 = p.1 1)
/-- "cell 2 is one of them" -/
abbrev cPick : Cand G8 := fun p => decide (p.2 2 = p.1 0 ∨ p.2 2 = p.1 1)
/-- "cell 2 is the smaller" -/
abbrev cMin : Cand G8 := fun p => decide (p.2 2 = min (p.1 0) (p.1 1))
/-- "cell 2 is the larger" -/
abbrev cMax : Cand G8 := fun p => decide (p.2 2 = max (p.1 0) (p.1 1))

/-- A program for "the larger". -/
abbrev maxProg : Cmd G8 :=
  .ite ((tlt (tv 0) (tv 1))) (.assign 2 (tv 1)) (.assign 2 (tv 0))

theorem maxProg_ok : BuiltL (toWish cMax) maxProg :=
  completeL maxProg _ (by simp [RaceFree]) (fun s => by
    by_cases h : s 0 < s 1
    · simp [den, upd, h]
      exact (Nat.max_eq_right (Nat.le_of_lt h)).symm
    · simp [den, upd, h]
      exact (Nat.max_eq_left (Nat.not_lt.mp h)).symm)

/-- The person said "one of them" (or maybe "the larger").  The two candidates DISAGREE... -/
abbrev V3 : List (Cand G8) := [cPick, cMax]

abbrev sA : Store G8 := fun k => if k = 0 then 3 else if k = 1 then 5 else 0
abbrev sB : Store G8 := fun k => if k = 2 then 3 else sA k
abbrev sC : Store G8 := fun k => if k = 2 then 5 else sA k

theorem v3_disagree : Disagree V3 (sA, sB) :=
  ⟨cPick, by simp, cMax, by simp, by decide⟩

/-- ... yet the safe wish is already solvable, so NO question is needed, and the program is right
    whichever of the two the person meant. -/
theorem early_stop : BuiltL (meet V3) maxProg :=
  completeL maxProg _ (by simp [RaceFree]) (fun s c hc => by
    have hm := soundL maxProg_ok s
    simp at hc
    rcases hc with rfl | rfl
    · simp [cPick] at hm ⊢
      omega
    · exact hm)

theorem early_stop_correct :
    BuiltL (toWish cMax) maxProg ∧ BuiltL (toWish cPick) maxProg :=
  ⟨robust_correct (t := cMax) (by simp) early_stop,
   robust_correct (t := cPick) (by simp) early_stop⟩

/-- Now the person said only "something about the two numbers": four candidates. -/
abbrev V0 : List (Cand G8) := [cBoth, cPick, cMin, cMax]

/-- The safe wish of all four is impossible ("both" fails when the numbers differ)... -/
theorem v0_impossible : Impossible (meet V0) :=
  ⟨fun k => k, fun s' h => by
    have h1 := h cBoth (by simp)
    simp [cBoth] at h1
    omega⟩

/-- ... so no program built by legal splits meets it.  The system must ask. -/
theorem v0_not_built (p : Cmd G8) : ¬ BuiltL (meet V0) p := impossible_not_built v0_impossible p

/-- Question 1: "start with cells 3 and 5; is ending with cell 2 = 3 acceptable?"
    Question 2: "...and is ending with cell 2 = 5 acceptable?"
    The person means "the larger": the answers are no, then yes. -/
abbrev q1 : Store G8 × Store G8 := (sA, sB)
abbrev q2 : Store G8 × Store G8 := (sA, sC)

/-- After question 1 only "both" and "the larger" are left. -/
theorem after_q1 : ask V0 q1 (cMax q1) = [cBoth, cMax] := by rfl

/-- After question 2 only "the larger" is left. -/
theorem after_q2 : run cMax V0 [q1, q2] = [cMax] := by rfl

/-- After question 1 the safe wish is STILL impossible: keep asking. -/
theorem v1_impossible : Impossible (meet [cBoth, cMax]) :=
  ⟨fun k => k, fun s' h => by
    have h1 := h cBoth (by simp)
    simp [cBoth] at h1
    omega⟩

/-- After question 2 the safe wish is solvable, and the program is right for what the person meant. -/
theorem after_q2_solved : BuiltL (meet (run cMax V0 [q1, q2])) maxProg := by
  rw [after_q2]
  exact completeL maxProg _ (by simp [RaceFree]) (fun s c hc => by
    simp at hc
    subst hc
    exact soundL maxProg_ok s)

theorem after_q2_correct : BuiltL (toWish cMax) maxProg :=
  run_robust_correct (by simp) after_q2_solved


/-! ### Example: two slots -/

-- Slot `false`: which number goes in cell 2 ("one of them" or "the larger", cells 0 and 1).
-- Slot `true`:  how cell 3 relates to cell 4 ("equal" or "at least").
abbrev cEq : Cand G8 := fun p => decide (p.2 3 = p.1 4)
abbrev cGe : Cand G8 := fun p => decide (p.1 4 ≤ p.2 3)

abbrev D2 : Draft G8 Bool := fun b => if b then [cEq, cGe] else [cPick, cMax]

-- The person means: the larger, and equal.
abbrev ts2 : Bool → Cand G8 := fun b => if b then cEq else cMax

theorem chose2 : Chose D2 ts2 := fun b => by cases b <;> simp [D2, ts2]

abbrev s4 : Store G8 := fun k => if k = 4 then 7 else sA k
-- cell 3 = 7: both readings of slot `true` accept.  Cell 2 = 3 (the smaller): tells the readings of slot `false` apart.
abbrev eA : Store G8 := fun k => if k = 3 then 7 else if k = 2 then 3 else s4 k
-- cell 2 = 5 (the larger): both readings of slot `false` accept.  Cell 3 = 9: tells the readings of slot `true` apart.
abbrev eB : Store G8 := fun k => if k = 3 then 9 else if k = 2 then 5 else s4 k

abbrev qa : Store G8 × Store G8 := (s4, eA)
abbrev qb : Store G8 × Store G8 := (s4, eB)

theorem qa_isolates : Isolates D2 false qa := by
  intro j hj r hr
  cases j
  · exact absurd rfl hj
  · simp [D2] at hr
    rcases hr with rfl | rfl <;> decide

theorem qb_isolates : Isolates D2 true qb := by
  intro j hj r hr
  cases j
  · simp [D2] at hr
    rcases hr with rfl | rfl <;> decide
  · exact absurd rfl hj

theorem slot0_after : run (ans ts2) (D2 false) [qa] = [cMax] := by
  rw [run_isolated chose2 [qa] (D2 false)
    (by intro q hq; simp at hq; subst hq; exact qa_isolates)]
  rfl

theorem slot1_after : run (ans ts2) (D2 true) [qb] = [cEq] := by
  rw [run_isolated chose2 [qb] (D2 true)
    (by intro q hq; simp at hq; subst hq; exact qb_isolates)]
  rfl

abbrev cs2 : Bool → List (Store G8 × Store G8) := fun b => if b then [qb] else [qa]

theorem ex_isolating : ∀ i, ∀ q ∈ cs2 i, Isolates D2 i q := by
  intro i q hq
  cases i
  · simp [cs2] at hq
    subst hq
    exact qa_isolates
  · simp [cs2] at hq
    subst hq
    exact qb_isolates

/-- Two questions (one per slot), each about ONE slot, and the safe wish IS the true wish.
    (Asking about both slots jointly would have to sort through all 4 combinations.) -/
theorem ex_settled (s s' : Store G8) :
    safe (fun i => run (ans ts2) (D2 i) (cs2 i)) s s' ↔ trueW ts2 s s' := by
  apply safe_after_iff chose2 ex_isolating _ s s'
  intro i
  cases i
  · show Agree (run (ans ts2) (D2 false) [qa]) (fun _ => True)
    rw [slot0_after]
    intro u hu v hv c _
    simp at hu hv
    rw [hu, hv]
  · show Agree (run (ans ts2) (D2 true) [qb]) (fun _ => True)
    rw [slot1_after]
    intro u hu v hv c _
    simp at hu hv
    rw [hu, hv]

/-- WHY ISOLATION MATTERS.  The example `qb` is NOT isolating for slot `false`: the reading "equal"
    of the other slot rejects it, so the whole answer is "no", although the true reading of slot
    `false` ("the larger") says yes.  Using that answer on slot `false` throws away EVERY reading,
    the true one included. -/
theorem nonisolating_loses_truth :
    ¬ Isolates D2 false qb ∧ ans ts2 qb = false ∧ ts2 false qb = true ∧
      ask (D2 false) qb (ans ts2 qb) = [] := by
  have hn : ¬ ∀ j, ts2 j qb = true := fun h => absurd (h true) (by decide)
  have hans : ans ts2 qb = false := by
    rw [Bool.eq_false_iff]
    intro h
    exact hn (ans_eq_true_iff.mp h)
  refine ⟨fun h => absurd (h true (by decide) cEq (by simp [D2])) (by decide), hans, by decide, ?_⟩
  rw [hans]
  rfl


end Inst8I
