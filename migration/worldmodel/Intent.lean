/-
  INTENT PROTOCOL v0

  Turning a vague wish into ONE exact contract, without ever guessing.

  Candidates `V` = every behavior that fits what the user said.  The user's true intent `t` is
  one of them (this is the ASSUMPTION `t ∈ V`; see the note at the bottom).
  The system asks: "for input `c`, what should the output be?"  The user answers truthfully
  about `t`, and every candidate that disagrees with the answer is dropped.

  Generic: `I` = inputs, `O` = outputs.  (In the toy world: I = the 256 input cells, O = numbers.)

  Proved here:
    truth_kept       asking never throws away the true intent
    ask_shrinks      a question where the candidates disagree always removes at least one
    effective_bound  so the number of useful questions is smaller than the number of candidates
    progress         if candidates still disagree on an input that can occur, a useful question exists
    stop_correct     when all candidates agree on every input that can occur, every leftover is
                     correct on every input that can occur
    stop_exact       (strict version) if all agree everywhere, every leftover IS the true intent
    protocol_correct all of the above together: such a run always exists and ends correctly

  CHECKED by Lean 4.36.0 on 2026-11-21: exit code 0, no errors, no `sorry`, no extra axioms.
  (Only Lean's standard logic axioms appear: propext, Quot.sound, Classical.choice.)
  Four false claims were rejected, and one broken `ask` (keeps the WRONG candidates) was rejected.

  SCOPE: abstract protocol only.  It is not yet connected to the toy language or to turning
  words into candidates.
-/

namespace Intent

variable {I O : Type} [DecidableEq O]

/-- Keep only the candidates that give answer `a` at input `c`. -/
def ask (V : List (I → O)) (c : I) (a : O) : List (I → O) :=
  V.filter (fun b => decide (b c = a))

/-- The candidates disagree about input `c`. -/
def Disagree (V : List (I → O)) (c : I) : Prop :=
  ∃ u ∈ V, ∃ v ∈ V, u c ≠ v c

/-- All candidates agree on every input in `R` (the inputs that can actually occur). -/
def Agree (V : List (I → O)) (R : I → Prop) : Prop :=
  ∀ u ∈ V, ∀ v ∈ V, ∀ c, R c → u c = v c

/-- Ask a list of questions in order; the user answers truthfully about `t`. -/
def run (t : I → O) : List (I → O) → List I → List (I → O)
  | V, [] => V
  | V, c :: cs => run t (ask V c (t c)) cs

theorem mem_ask {V : List (I → O)} {c : I} {a : O} {b : I → O} :
    b ∈ ask V c a ↔ b ∈ V ∧ b c = a := by
  simp [ask, List.mem_filter]

/-- A truthful answer never removes the true intent. -/
theorem truth_kept {V : List (I → O)} {t : I → O} (c : I) (ht : t ∈ V) :
    t ∈ ask V c (t c) :=
  mem_ask.mpr ⟨ht, rfl⟩

theorem length_filter_lt {α : Type} (p : α → Bool) :
    ∀ (l : List α), (∃ x ∈ l, p x = false) → (l.filter p).length < l.length
  | [], ⟨_, hx, _⟩ => by cases hx
  | a :: t, h => by
    cases hpa : p a with
    | true =>
      have ht : ∃ x ∈ t, p x = false := by
        obtain ⟨x, hx, hpx⟩ := h
        rcases List.mem_cons.mp hx with rfl | hx'
        · simp [hpa] at hpx
        · exact ⟨x, hx', hpx⟩
      have ih := length_filter_lt p t ht
      simp [hpa, ih]
    | false =>
      have := List.length_filter_le p t
      simp [hpa]
      omega

/-- A question where the candidates disagree removes at least one candidate. -/
theorem ask_shrinks {V : List (I → O)} {c : I} {t : I → O}
    (hd : Disagree V c) : (ask V c (t c)).length < V.length := by
  obtain ⟨u, hu, v, hv, huv⟩ := hd
  apply length_filter_lt
  by_cases h : u c = t c
  · exact ⟨v, hv, by simp; intro h'; exact huv (h.trans h'.symm)⟩
  · exact ⟨u, hu, by simp [h]⟩

/-- A run in which every question is useful (candidates disagree there) and about an input that can occur. -/
inductive Effective (t : I → O) (R : I → Prop) : List (I → O) → List I → Prop where
  | nil {V : List (I → O)} : Effective t R V []
  | cons {V : List (I → O)} {c : I} {cs : List I} :
      R c → Disagree V c → Effective t R (ask V c (t c)) cs → Effective t R V (c :: cs)

theorem run_keeps_truth {t : I → O} :
    ∀ (cs : List I) {V : List (I → O)}, t ∈ V → t ∈ run t V cs
  | [], V, ht => by simpa [run] using ht
  | c :: cs, V, ht => by
      simp only [run]
      exact run_keeps_truth cs (truth_kept c ht)

/-- Useful questions cannot go on forever: fewer questions than candidates. -/
theorem effective_bound {t : I → O} {R : I → Prop} {V : List (I → O)} {cs : List I}
    (h : Effective t R V cs) (ht : t ∈ V) : cs.length + 1 ≤ V.length := by
  revert ht
  induction h with
  | nil =>
    intro ht
    have h0 := List.length_pos_of_mem ht
    simp only [List.length_nil]
    omega
  | @cons V' c cs' hR hd h ih =>
    intro ht
    have h1 := ih (truth_kept c ht)
    have h2 := ask_shrinks (t := t) hd
    simp only [List.length_cons]
    omega

omit [DecidableEq O] in
/-- If the candidates still disagree somewhere that can occur, there is a useful question to ask. -/
theorem progress {V : List (I → O)} {R : I → Prop} (h : ¬ Agree V R) :
    ∃ c, R c ∧ Disagree V c := by
  refine Classical.byContradiction (fun hne => ?_)
  apply h
  intro u hu v hv c hc
  refine Classical.byContradiction (fun huv => ?_)
  exact hne ⟨c, hc, u, hu, v, hv, huv⟩

omit [DecidableEq O] in
/-- When all leftovers agree on every input that can occur, each of them is correct on all of them. -/
theorem stop_correct {V : List (I → O)} {R : I → Prop} {t : I → O}
    (ht : t ∈ V) (hA : Agree V R) : ∀ v ∈ V, ∀ c, R c → v c = t c :=
  fun v hv c hc => hA v hv t ht c hc

omit [DecidableEq O] in
/-- Strict version: if they agree on EVERY input, each leftover is exactly the true intent. -/
theorem stop_exact {V : List (I → O)} {t : I → O}
    (ht : t ∈ V) (hA : Agree V (fun _ => True)) : ∀ v ∈ V, v = t :=
  fun v hv => funext (fun c => hA v hv t ht c trivial)

theorem exists_protocol_aux {t : I → O} {R : I → Prop} :
    ∀ (n : Nat) (V : List (I → O)), V.length ≤ n → t ∈ V →
      ∃ cs, Effective t R V cs ∧ Agree (run t V cs) R := by
  intro n
  induction n with
  | zero =>
    intro V hn ht
    have h0 := List.length_pos_of_mem ht
    omega
  | succ n ih =>
    intro V hn ht
    by_cases hA : Agree V R
    · exact ⟨[], Effective.nil, by simpa [run] using hA⟩
    · obtain ⟨c, hc, hd⟩ := progress hA
      have hlt := ask_shrinks (t := t) hd
      obtain ⟨cs, he, hag⟩ := ih (ask V c (t c)) (by omega) (truth_kept c ht)
      exact ⟨c :: cs, Effective.cons hc hd he, by simpa [run] using hag⟩

/-- A run of useful questions always exists and ends with all candidates agreeing where it matters. -/
theorem exists_protocol {t : I → O} {R : I → Prop} {V : List (I → O)} (ht : t ∈ V) :
    ∃ cs, Effective t R V cs ∧ Agree (run t V cs) R :=
  exists_protocol_aux V.length V (Nat.le_refl _) ht

/-- THE PROTOCOL IS CORRECT: with the true intent among the candidates, a run of useful questions
    always exists, it asks fewer questions than there are candidates, it never loses the true
    intent, and when it stops every leftover candidate is correct on every input that can occur. -/
theorem protocol_correct {t : I → O} {R : I → Prop} {V : List (I → O)} (ht : t ∈ V) :
    ∃ cs, Effective t R V cs ∧ cs.length < V.length ∧ t ∈ run t V cs ∧
      ∀ v ∈ run t V cs, ∀ c, R c → v c = t c := by
  obtain ⟨cs, he, hag⟩ := exists_protocol (t := t) (R := R) ht
  have hb := effective_bound he ht
  have htk := run_keeps_truth cs ht
  exact ⟨cs, he, by omega, htk, stop_correct htk hag⟩

end Intent

/-
  NOTE ON WHAT IS ASSUMED.  Every theorem needs `t ∈ V`: the true intent is among the candidates.
  That is not proven here and cannot be: it depends on how the candidates are built from the
  user's words.  The design rule that protects it: build `V` LOGICALLY (everything consistent with
  what the user confirmed), never as a learned guess.  The user is also assumed to answer
  truthfully about `t`.
-/
