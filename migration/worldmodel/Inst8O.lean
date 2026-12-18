import Obj3
import Outside3
import M8
import Inst8
open Kernel World3 TmLang Bridge3 M8 Inst8 Loose Outside

namespace Inst8O
attribute [local simp] G_ev M8.ev_var M8.ev_lit M8.ev_add M8.ev_mul M8.ev_lt M8.ev_ite m8_I m8_isZero

/-! ### Example: ask a server, and survive its failure -/

/-
  Cells:  5 = the input (program).  0 = the request (program).
          1 = status of the answer (world): 1 = ok, 0 = failed.   2 = the reply (world).
          3 = the result (program).  4 = 1 if the fallback was used (program).
  The world may change only cells 1 and 2.
  What we assume: the status is 0 or 1, and if it is 1 the reply is the request that was sent.
  What we wish:   cell 3 ends as input + 1, and cell 4 is 0 or 1.
  Plan: phase 1 sends the request (input + 1).  The world answers.
        Phase 2: if ok, take the reply; if failed, use the local copy of the request.
-/
abbrev Wc1 : Nat → Prop := fun k => k = 1 ∨ k = 2

abbrev Env1 : Assume G8 := fun _ s s' => s' 1 ≤ 1 ∧ (s' 1 = 1 → s' 2 = s 0)

abbrev phase1 : Cmd G8 := .assign 0 ((tadd (tv 5) (tlit 1)))
abbrev ok2   : Cmd G8 := .seq (.assign 3 (tv 2)) (.assign 4 (tlit 0))
abbrev fail2 : Cmd G8 := .seq (.assign 3 (tv 0)) (.assign 4 (tlit 1))
abbrev phase2 : Cmd G8 := .ite (tv 1) ok2 fail2

abbrev ask : Sess G8 := .next phase1 (.last phase2)

abbrev Ask : Wish G8 := fun s s' => s' 3 = (s 5 + 1) % 256 ∧ s' 4 ≤ 1

/-- Phase 1 says: cell 0 becomes input + 1, and nothing else changes. -/
abbrev A1 : Wish G8 := fun s s1 => s1 0 = (s 5 + 1) % 256 ∧ ∀ k, k ≠ 0 → s1 k = s k

/-- Phase 2 says: if the status is ok, result = reply and flag 0; if not, result = cell 0 and flag 1. -/
abbrev B2 : Wish G8 := fun t s2 =>
  (t 1 ≠ 0 → s2 3 = t 2 ∧ s2 4 = 0) ∧ (t 1 = 0 → s2 3 = t 0 ∧ s2 4 = 1)

theorem phase1_ok : BuiltL A1 phase1 :=
  BuiltL.assign (G := G8) 0 _ (fun s => ⟨by simp [upd], fun k hk => by simp [upd, hk]⟩)

theorem phase2_ok : BuiltL B2 phase2 :=
  completeL phase2 B2 (by simp [RaceFree]) (fun t => by
    by_cases h : t 1 = 0
    · simp [den, upd, h, B2]
    · simp [den, upd, h, B2])

/-- THE CHECK the parent does once: for EVERY answer the world may give, the plan works. -/
theorem ask_check : ∀ s s1 s1' s2 : Store G8,
    A1 s s1 → Env1 0 s1 s1' → Frame Wc1 s1 s1' → B2 s1' s2 → Ask s s2 := by
  intro s s1 s1' s2 ha he hf hb
  obtain ⟨a0, _⟩ := ha
  obtain ⟨he1, he2⟩ := he
  obtain ⟨hb1, hb2⟩ := hb
  by_cases hs : s1' 1 = 0
  · obtain ⟨h3, h4⟩ := hb2 hs
    have f0 : s1' 0 = s1 0 := hf 0 (by simp [Wc1])
    refine ⟨?_, ?_⟩
    · rw [h3, f0, a0]
    · rw [h4]; decide
  · obtain ⟨h3, h4⟩ := hb1 hs
    have h1 : s1' 1 = 1 := Nat.le_antisymm he1 (Nat.pos_of_ne_zero hs)
    have h2 := he2 h1
    refine ⟨?_, ?_⟩
    · rw [h3, h2, a0]
    · rw [h4]; decide

theorem ask_built : BuiltS (G := G8) Wc1 Env1 Ask ask 0 :=
  BuiltS.next (A := A1) (B := B2) phase1_ok (BuiltS.last phase2_ok) ask_check

theorem env1_realizable : Realizable Wc1 Env1 := fun n s =>
  ⟨upd (upd s 1 1) 2 (s 0), ⟨by simp [upd], fun _ => by simp [upd]⟩, fun k hk => by
    simp [Wc1] at hk
    simp [upd, hk.1, hk.2]⟩

/-- The ask-a-server session meets its wish against EVERY legal world, failures included. -/
theorem ask_meets : MeetsS Wc1 Env1 Ask ask 0 := builtS_meets env1_realizable ask_built

/-- The world that always fails (and puts junk 7 in the reply cell) is legal. -/
abbrev failW : World G8 := fun _ s => upd (upd s 1 0) 2 7

theorem failW_legal : Legal Wc1 Env1 failW := fun n s =>
  ⟨⟨by simp [upd], fun h => by simp [upd] at h⟩, fun k hk => by
    simp [Wc1] at hk
    simp [upd, hk.1, hk.2]⟩

/-- A plan that forgets failure: always trust the reply. -/
abbrev trusting : Sess G8 :=
  .next phase1 (.last (.seq (.assign 3 (tv 2)) (.assign 4 (tlit 0))))

/-- It is refused: the failing world (a legal one) breaks it. -/
theorem trusting_rejected : ¬ BuiltS (G := G8) Wc1 Env1 Ask trusting 0 := fun h => by
  have := soundS failW_legal h (fun _ => 0)
  simp [runS, den, upd, failW, Ask] at this

/-- Without the rule "the world cannot touch your cells", the same check FAILS:
    a failing world could also overwrite the request copy in cell 0. -/
theorem no_frame_check_fails :
    ¬ (∀ s s1 s1' s2 : Store G8, A1 s s1 → Env1 0 s1 s1' → B2 s1' s2 → Ask s s2) := by
  intro h
  have := h (fun _ => 0) (fun k => if k = 0 then 1 else 0)
    (fun k => if k = 1 then 0 else if k = 0 then 99 else 0)
    (fun k => if k = 3 then 99 else if k = 4 then 1 else if k = 1 then 0
      else if k = 0 then 99 else 0)
    ⟨by simp, fun k hk => by simp [hk]⟩ (by simp [Env1]) (by simp [B2])
  simp [Ask] at this

/-! ### The trap: a world assumption that cannot be met -/

/-- "Cell 1 is 5 and also 6."  No world can do that. -/
abbrev Bad : Assume G8 := fun _ _ s' => s' 1 = 5 ∧ s' 1 = 6

theorem bad_not_realizable : ¬ Realizable Wc1 Bad := fun h => by
  obtain ⟨s', hb, _⟩ := h 0 (fun _ => 0)
  have := hb.1.symm.trans hb.2
  simp at this

/-- Under a contradictory world, the split rules alone would "prove" the wish `False`. -/
theorem bad_proves_false :
    BuiltS (G := G8) Wc1 Bad (fun _ _ => False) (.next .skip (.last .skip)) 0 :=
  BuiltS.next (A := exactly (den .skip)) (B := exactly (den .skip))
    (BuiltL.skip (G := G8) (fun _ => rfl)) (BuiltS.last (BuiltL.skip (G := G8) (fun _ => rfl)))
    (fun s s1 s1' s2 _ hE _ _ => by
      have := hE.1.symm.trans hE.2
      simp at this)

/-- So "meets" demands a world that can exist, and it is refused here. -/
theorem bad_blocked (L : Wish G8) (sess : Sess G8) (n : Nat) : ¬ MeetsS Wc1 Bad L sess n :=
  fun h => bad_not_realizable h.1

/-- And this is why completeness needs a world to exist: with the contradictory world,
    `False` holds vacuously against every legal world, yet it is not built. -/
theorem completeness_needs_world : ¬ BuiltS (G := G8) Wc1 Bad (fun _ _ => False) (.last .skip) 0 := fun h => by
  cases h with
  | last hp => exact soundL hp (fun _ => 0)


end Inst8O
