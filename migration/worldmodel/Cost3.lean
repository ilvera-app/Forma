import World3
open World3

/-! COST AND TERMINATION, for every program of the generic layer.
    `μ c` is a number computed by reading the program once.  Every tiny step of every interleaving makes it smaller.
    So: no run can go on forever (no infinite loops), and every run has at most `μ c` steps, whatever the schedule. -/
namespace Cost3

variable {G : Lang}

def μ : Cmd G → Nat
  | .skip => 0
  | .assign _ _ => 2
  | .store _ _ => 1
  | .seq p q => μ p + 1 + μ q
  | .par p q => μ p + 1 + μ q
  | .ite _ p q => 1 + max (μ p) (μ q)

theorem step_dec {c c' : Cmd G} {s s' : Store G} (h : Step c s c' s') : μ c' < μ c := by
  induction h with
  | read => simp [μ]
  | write => simp [μ]
  | seqL _ ih => simp only [μ]; omega
  | seqD => simp [μ]
  | parL _ ih => simp only [μ]; omega
  | parR _ ih => simp only [μ]; omega
  | parDL => simp [μ]
  | parDR => simp [μ]
  | thenB _ => simp only [μ]; omega
  | elseB _ => simp only [μ]; omega

/-- A run with its length counted. -/
inductive StepsN {L : Lang} : Nat → Cmd L → Store L → Cmd L → Store L → Prop where
  | refl {c : Cmd L} {s : Store L} : StepsN 0 c s c s
  | step {n : Nat} {c c' c'' : Cmd L} {s s' s'' : Store L} :
      Step c s c' s' → StepsN n c' s' c'' s'' → StepsN (n + 1) c s c'' s''

theorem stepsN_le {n : Nat} {c c' : Cmd G} {s s' : Store G} (h : StepsN n c s c' s') : n + μ c' ≤ μ c := by
  induction h with
  | refl => omega
  | step hs _ ih => have := step_dec hs; omega

/-- EVERY run that ends has at most `μ c` steps, whatever order the parts took their steps in. -/
theorem run_length_le {n : Nat} {c : Cmd G} {s s' : Store G} (h : StepsN n c s .skip s') : n ≤ μ c := by
  have := stepsN_le h; simp [μ] at this; omega

/-- NO RUN GOES ON FOREVER: there is no endless chain of steps. -/
theorem no_infinite_run : ¬ ∃ f : Nat → Cmd G × Store G, ∀ i, Step (f i).1 (f i).2 (f (i + 1)).1 (f (i + 1)).2 := by
  rintro ⟨f, hf⟩
  have key : ∀ i, μ (f i).1 + i ≤ μ (f 0).1 := by
    intro i
    induction i with
    | zero => simp
    | succ i ih => have := step_dec (hf i); omega
  have := key (μ (f 0).1 + 1)
  omega

/-- The running check for a budget. -/
def costOK (c : Cmd G) (n : Nat) : Bool := decide (μ c ≤ n)

theorem costOK_sound {c : Cmd G} {n : Nat} (h : costOK c n = true) :
    ∀ {k : Nat} {s s' : Store G}, StepsN k c s .skip s' → k ≤ n := by
  intro k s s' hr
  have := run_length_le hr
  simp only [costOK, decide_eq_true_eq] at h
  omega

/-- The cost bound is TIGHT in the sense that it is reached: a straight line of assignments uses exactly its bound. -/
theorem assign_bound_reached (c : Nat) (e : G.Ex) (s : Store G) :
    StepsN 2 (.assign c e : Cmd G) s .skip (upd s c (G.ev e s)) :=
  StepsN.step Step.read (StepsN.step Step.write StepsN.refl)

end Cost3
