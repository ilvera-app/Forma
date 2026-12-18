import Obj3
import M8
open Kernel World3 TmLang Bridge3 M8

/-! THE NUMBER LANGUAGE (values 0..255, wrap-around), as a language of the program layer.
    Its 20 proven rules come from M8.lean.  Nothing in World3 / Loose3 / Outside3 / Bridge3 / Obj3 mentions numbers. -/
namespace Inst8

def m8 : Calc M8.Op Nat :=
  { I := M8.I, isZero := fun v => decide (v = 0), R := M8.rules, mkIte := M8.tite, const := M8.traw,
    ev_ite := by intro ρ c a b; rw [M8.ev_ite]; simp,
    ev_const := fun ρ v => M8.ev_raw ρ v }

abbrev G8 : Lang := m8.G

@[simp] theorem m8_I : m8.I = M8.I := rfl
@[simp] theorem m8_isZero (v : Nat) : m8.isZero v = decide (v = 0) := rfl
@[simp] theorem m8_rdE (e : Tm M8.Op) : G8.rdE e = vars e := rfl

/-! ### The model can SEE races, and the rule STOPS them -/

abbrev incr : Cmd G8 := .assign 0 (tadd (tv 0) (tlit 1))
abbrev racy : Cmd G8 := .par incr incr
abbrev s0 : Store G8 := fun _ => 0

/-- Both sides read 0, both write 1: one increment is lost. -/
theorem racy_lost_update : ∃ s1, Steps racy s0 .skip s1 ∧ s1 0 = 1 :=
  ⟨_, Steps.step (Step.parL Step.read) (Steps.step (Step.parR Step.read)
      (Steps.step (Step.parL Step.write) (Steps.step Step.parDL
        (Steps.step Step.write Steps.refl)))), by decide⟩

/-- One side finishes before the other starts: both increments count. -/
theorem racy_sequential : ∃ s2, Steps racy s0 .skip s2 ∧ s2 0 = 2 :=
  ⟨_, Steps.step (Step.parL Step.read) (Steps.step (Step.parL Step.write)
      (Steps.step Step.parDL (Steps.step Step.read (Steps.step Step.write Steps.refl)))),
    by decide⟩

/-- So the racy program really has two different outcomes. -/
theorem racy_two_answers :
    ∃ s1 s2, Steps racy s0 .skip s1 ∧ Steps racy s0 .skip s2 ∧ s1 0 ≠ s2 0 := by
  obtain ⟨s1, h1, e1⟩ := racy_lost_update
  obtain ⟨s2, h2, e2⟩ := racy_sequential
  exact ⟨s1, s2, h1, h2, by rw [e1, e2]; decide⟩

/-- ... and the footprint rule rejects it. -/
theorem racy_rejected : ¬ RaceFree racy := by
  intro h
  simp only [RaceFree, Indep] at h
  have := h.2.2.1 0 (by simp [wr])
  simp [rd, wr, G8, m8, TmLang.lang, vars, varsL, tadd, tv, tlit] at this

/-- A race with NO write-write clash: the left side writes cell 0, the right side reads cell 0. -/
abbrev rw1 : Cmd G8 := .par (.assign 0 (tlit 1)) (.assign 1 (tv 0))

theorem rw1_two_answers :
    ∃ s1 s2, Steps rw1 s0 .skip s1 ∧ Steps rw1 s0 .skip s2 ∧ s1 1 ≠ s2 1 := by
  have hA : ∃ s1, Steps rw1 s0 .skip s1 ∧ s1 1 = 0 :=
    ⟨_, Steps.step (Step.parR Step.read) (Steps.step (Step.parL Step.read)
        (Steps.step (Step.parL Step.write) (Steps.step Step.parDL
          (Steps.step Step.write Steps.refl)))), by decide⟩
  have hB : ∃ s2, Steps rw1 s0 .skip s2 ∧ s2 1 = 1 :=
    ⟨_, Steps.step (Step.parL Step.read) (Steps.step (Step.parL Step.write)
        (Steps.step Step.parDL (Steps.step Step.read (Steps.step Step.write Steps.refl)))),
      by decide⟩
  obtain ⟨s1, h1, e1⟩ := hA
  obtain ⟨s2, h2, e2⟩ := hB
  exact ⟨s1, s2, h1, h2, by rw [e1, e2]; decide⟩

/-- rejected by the FIRST half of the rule (the left side writes what the right side reads) -/
theorem rw1_rejected : ¬ RaceFree rw1 := by
  intro h
  simp only [RaceFree, Indep] at h
  have := h.2.2.1 0 (by simp [wr])
  simp [rd, wr, G8, m8, TmLang.lang, vars, varsL, tadd, tv, tlit] at this

/-- The same race with the sides swapped: the left side reads cell 0, the right side writes it. -/
abbrev rw2 : Cmd G8 := .par (.assign 1 (tv 0)) (.assign 0 (tlit 1))

theorem rw2_two_answers :
    ∃ s1 s2, Steps rw2 s0 .skip s1 ∧ Steps rw2 s0 .skip s2 ∧ s1 1 ≠ s2 1 := by
  have hA : ∃ s1, Steps rw2 s0 .skip s1 ∧ s1 1 = 0 :=
    ⟨_, Steps.step (Step.parL Step.read) (Steps.step (Step.parL Step.write)
        (Steps.step Step.parDL (Steps.step Step.read (Steps.step Step.write Steps.refl)))),
      by decide⟩
  have hB : ∃ s2, Steps rw2 s0 .skip s2 ∧ s2 1 = 1 :=
    ⟨_, Steps.step (Step.parR Step.read) (Steps.step (Step.parR Step.write)
        (Steps.step Step.parDR (Steps.step Step.read (Steps.step Step.write Steps.refl)))),
      by decide⟩
  obtain ⟨s1, h1, e1⟩ := hA
  obtain ⟨s2, h2, e2⟩ := hB
  exact ⟨s1, s2, h1, h2, by rw [e1, e2]; decide⟩

/-- rejected by the SECOND half of the rule (the right side writes what the left side reads) -/
theorem rw2_rejected : ¬ RaceFree rw2 := by
  intro h
  simp only [RaceFree, Indep] at h
  have := h.2.2.2 0 (by simp [wr])
  simp [rd, wr, G8, m8, TmLang.lang, vars, varsL, tadd, tv, tlit] at this

/-- Two parts that only SHARE A READ (cell 0) and write different cells are fine. -/
abbrev safeProg : Cmd G8 :=
  .par (.assign 1 (tadd (tv 0) (tlit 1))) (.assign 2 (tmul (tv 0) (tlit 2)))

theorem safe_rejected_not : RaceFree safeProg := by
  simp [RaceFree, Indep, wr, rd, G8, m8, TmLang.lang, vars, varsL, tadd, tmul, tv, tlit]

/-- With cell 0 = 5, EVERY interleaving ends with cell 1 = 6 and cell 2 = 10. -/
theorem safe_result (s' : Store G8) (h : Steps safeProg (fun k => if k = 0 then 5 else 0) .skip s') :
    s' 1 = 6 ∧ s' 2 = 10 := by
  rw [run_result safe_rejected_not h]
  decide


end Inst8
