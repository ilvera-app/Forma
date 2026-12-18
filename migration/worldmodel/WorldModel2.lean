/-
  WORLD MODEL v2  =  shared data + parallel parts that cannot race

  The question for this step: can parts run IN PARALLEL on SHARED data, with no chance of a race,
  and can Lean prove it?

  The model
    * A shared store of cells.  A program is a command that changes cells.
    * `par p q` means p and q run at the same time.  Its meaning is NOT defined by a rule that
      hides races.  It is defined by tiny steps, and ANY interleaving of the tiny steps is allowed.
    * `assign c e` is split into two tiny steps: first READ everything `e` needs, later WRITE cell c.
      (So the classic lost update  x := x+1 || x := x+1  really can go wrong in this model.)
    * The footprint rule: a `par` is legal only if the two sides are independent:
        - nobody writes a cell the other side writes or reads;
        - both sides MAY read the same cells (read-only sharing is allowed).

  What Lean's checker will establish if this file compiles:
    1. `finishes`, `no_infinite_run`: every run finishes (with any interleaving), and a command
       that is not finished can always take a step (nothing gets stuck).
    2. `run_result`: for a legal program, EVERY interleaving ends with exactly the store that the
       plain sequential reading `den` gives.  `deterministic`: so any two runs agree.
    3. A racy program (x := x+1 || x := x+1) really has two different outcomes in this model,
       and the footprint rule rejects it.  So the model can see races and the rule stops them.
    4. `BuiltC`: the same "legal split" idea as before.  A parallel split is legal only if the
       independence check passes.  `soundC`, `completeC`, `built_runs_correct`.

  CHECKED by Lean 4.36.0 on 2026-11-22: exit code 0, no errors, no warnings, no `sorry`.
  #print axioms: only Lean's three standard ones (propext, Quot.sound, Classical.choice).
  Negative controls, all correctly REJECTED by Lean:
    - `deterministic` claimed WITHOUT the footprint rule (Lean cannot prove it)
    - part of the rule dropped (3 variants): the proofs break exactly where the dropped check was used
    - the step-size measure made too small: Lean refuses the "every run finishes" proof
    - the read step made to store a wrong value: the "interleaving = sequential" proof breaks
    - a wrong claimed result (cell 2 = 11 instead of 10)
  Concrete races, proven to have two different outcomes AND rejected by the rule:
    - x := x+1 || x := x+1     (write-write and read-write: the lost update)
    - x := 1 || y := x         (only the first half of the rule catches it)
    - y := x || x := 1         (only the second half of the rule catches it)

  SCOPE (what this does NOT cover yet):
    - Tiny steps are: "read everything one expression needs" (one step), "write one cell" (one step).
      Finer-grained hardware reads/writes, memory reordering, and locks are not modelled.
    - The rule is SUFFICIENT, not necessary: it also rejects some harmless programs.  For example
      two parts that both add into one counter (the order would not matter) are rejected.
      So "parallelism not limited" is NOT yet true: only parts that touch separate data are allowed.
    - No loops over commands, no lists in this file (v1 has them; they are not merged yet).
    - No outside world (input/output, failures).
-/

namespace World2

abbrev Store := Nat → Nat

/-- Write value `v` into cell `c`. -/
def upd (s : Store) (c v : Nat) : Store := fun k => if k = c then v else s k

/-! ### Expressions: read cells, compute -/

inductive Ex where
  | cell : Nat → Ex
  | lit  : Nat → Ex
  | add  : Ex → Ex → Ex
  | mul  : Ex → Ex → Ex
  | lt   : Ex → Ex → Ex

def ev : Ex → Store → Nat
  | .cell k, s => s k
  | .lit n, _ => n % 256
  | .add a b, s => (ev a s + ev b s) % 256
  | .mul a b, s => (ev a s * ev b s) % 256
  | .lt a b, s => if ev a s < ev b s then 1 else 0

/-- The cells an expression looks at. -/
def rdE : Ex → List Nat
  | .cell k => [k]
  | .lit _ => []
  | .add a b => rdE a ++ rdE b
  | .mul a b => rdE a ++ rdE b
  | .lt a b => rdE a ++ rdE b

/-- An expression only depends on the cells it looks at. -/
theorem ev_local : ∀ (e : Ex) (s t : Store), (∀ k, k ∈ rdE e → s k = t k) → ev e s = ev e t
  | .cell k, s, t, h => by
      simp only [ev]
      exact h k (by simp [rdE])
  | .lit n, s, t, _ => by simp [ev]
  | .add a b, s, t, h => by
      have ha := ev_local a s t (fun k hk => h k (by simp [rdE, hk]))
      have hb := ev_local b s t (fun k hk => h k (by simp [rdE, hk]))
      simp only [ev, ha, hb]
  | .mul a b, s, t, h => by
      have ha := ev_local a s t (fun k hk => h k (by simp [rdE, hk]))
      have hb := ev_local b s t (fun k hk => h k (by simp [rdE, hk]))
      simp only [ev, ha, hb]
  | .lt a b, s, t, h => by
      have ha := ev_local a s t (fun k hk => h k (by simp [rdE, hk]))
      have hb := ev_local b s t (fun k hk => h k (by simp [rdE, hk]))
      simp only [ev, ha, hb]

/-! ### Commands -/

inductive Cmd where
  | skip   : Cmd
  /-- `assign c e`: cell c := e.  Tiny step 1: read.  Tiny step 2: write. -/
  | assign : Nat → Ex → Cmd
  /-- `store c v`: the second half of an assignment: write the number `v` into cell c. -/
  | store  : Nat → Nat → Cmd
  | seq    : Cmd → Cmd → Cmd
  /-- run both sides at the same time, any interleaving -/
  | par    : Cmd → Cmd → Cmd
  | ite    : Ex → Cmd → Cmd → Cmd

/-- Cells a command may WRITE. -/
def wr : Cmd → List Nat
  | .skip => []
  | .assign c _ => [c]
  | .store c _ => [c]
  | .seq p q => wr p ++ wr q
  | .par p q => wr p ++ wr q
  | .ite _ p q => wr p ++ wr q

/-- Cells a command may READ. -/
def rd : Cmd → List Nat
  | .skip => []
  | .assign _ e => rdE e
  | .store _ _ => []
  | .seq p q => rd p ++ rd q
  | .par p q => rd p ++ rd q
  | .ite e p q => rdE e ++ (rd p ++ rd q)

/-- The plain sequential reading of a command (the reference meaning).
    `par` is read as "left, then right".  The theorems below show the order never matters. -/
def den : Cmd → Store → Store
  | .skip, s => s
  | .assign c e, s => upd s c (ev e s)
  | .store c v, s => upd s c v
  | .seq p q, s => den q (den p s)
  | .par p q, s => den q (den p s)
  | .ite e p q, s => if ev e s = 0 then den q s else den p s

/-- THE FOOTPRINT RULE for two parts that run at the same time. -/
def Indep (p q : Cmd) : Prop :=
  (∀ k, k ∈ wr p → k ∉ rd q ∧ k ∉ wr q) ∧ (∀ k, k ∈ wr q → k ∉ rd p)

/-- Every `par` inside the command passes the footprint rule. -/
def RaceFree : Cmd → Prop
  | .skip => True
  | .assign _ _ => True
  | .store _ _ => True
  | .seq p q => RaceFree p ∧ RaceFree q
  | .par p q => RaceFree p ∧ RaceFree q ∧ Indep p q
  | .ite _ p q => RaceFree p ∧ RaceFree q

theorem Indep.monoL {p p' q : Cmd} (h : Indep p q)
    (hw : ∀ k, k ∈ wr p' → k ∈ wr p) (hr : ∀ k, k ∈ rd p' → k ∈ rd p) : Indep p' q :=
  ⟨fun k hk => h.1 k (hw k hk), fun k hk hrd => h.2 k hk (hr k hrd)⟩

theorem Indep.monoR {p q q' : Cmd} (h : Indep p q)
    (hw : ∀ k, k ∈ wr q' → k ∈ wr q) (hr : ∀ k, k ∈ rd q' → k ∈ rd q) : Indep p q' :=
  ⟨fun k hk => ⟨fun hk' => (h.1 k hk).1 (hr k hk'), fun hk' => (h.1 k hk).2 (hw k hk')⟩,
   fun k hk => h.2 k (hw k hk)⟩

/-! ### Two facts about what a command can do to the store -/

/-- FRAME: a command leaves every cell it does not write untouched. -/
theorem frame : ∀ (p : Cmd) (s : Store) (k : Nat), k ∉ wr p → den p s k = s k
  | .skip, _, _, _ => rfl
  | .assign c e, s, k, h => by
      have hk : k ≠ c := fun hc => h (by simp [wr, hc])
      simp [den, upd, hk]
  | .store c v, s, k, h => by
      have hk : k ≠ c := fun hc => h (by simp [wr, hc])
      simp [den, upd, hk]
  | .seq p q, s, k, h => by
      have h1 : k ∉ wr p := fun hh => h (by simp [wr, hh])
      have h2 : k ∉ wr q := fun hh => h (by simp [wr, hh])
      simp only [den]
      rw [frame q _ k h2, frame p s k h1]
  | .par p q, s, k, h => by
      have h1 : k ∉ wr p := fun hh => h (by simp [wr, hh])
      have h2 : k ∉ wr q := fun hh => h (by simp [wr, hh])
      simp only [den]
      rw [frame q _ k h2, frame p s k h1]
  | .ite e p q, s, k, h => by
      have h1 : k ∉ wr p := fun hh => h (by simp [wr, hh])
      have h2 : k ∉ wr q := fun hh => h (by simp [wr, hh])
      by_cases hc : ev e s = 0
      · simp [den, hc]
        exact frame q s k h2
      · simp [den, hc]
        exact frame p s k h1

/-- Running two commands one after the other keeps "agreeing" facts together. -/
theorem local_comp (p q : Cmd)
    (lp : ∀ s t : Store, (∀ j, j ∈ rd p ++ wr p → s j = t j) →
            ∀ k, k ∈ wr p → den p s k = den p t k)
    (lq : ∀ s t : Store, (∀ j, j ∈ rd q ++ wr q → s j = t j) →
            ∀ k, k ∈ wr q → den q s k = den q t k)
    (s t : Store) (h : ∀ j, j ∈ (rd p ++ rd q) ++ (wr p ++ wr q) → s j = t j) :
    ∀ k, k ∈ wr p ++ wr q → den q (den p s) k = den q (den p t) k := by
  have hp : ∀ j, j ∈ rd p ++ wr p → s j = t j := by
    intro j hj
    apply h
    rcases List.mem_append.mp hj with hj | hj <;> simp [hj]
  have hq : ∀ j, j ∈ rd q ++ wr q → den p s j = den p t j := by
    intro j hj
    by_cases hjw : j ∈ wr p
    · exact lp s t hp j hjw
    · rw [frame p s j hjw, frame p t j hjw]
      apply h
      rcases List.mem_append.mp hj with hj | hj <;> simp [hj]
  intro k hk
  by_cases hkq : k ∈ wr q
  · exact lq (den p s) (den p t) hq k hkq
  · rw [frame q _ k hkq, frame q _ k hkq]
    rcases List.mem_append.mp hk with hk | hk
    · exact lp s t hp k hk
    · exact absurd hk hkq

/-- LOCALITY: the cells a command writes get values that depend only on the cells it reads
    (and on its own cells' old values).  Nothing else can matter. -/
theorem local_ : ∀ (p : Cmd) (s t : Store),
    (∀ j, j ∈ rd p ++ wr p → s j = t j) → ∀ k, k ∈ wr p → den p s k = den p t k
  | .skip, _, _, _, k, hk => by simp [wr] at hk
  | .assign c e, s, t, h, k, hk => by
      have hkc : k = c := by simpa [wr] using hk
      subst hkc
      have : ev e s = ev e t := ev_local e s t (fun j hj => h j (by simp [rd, hj]))
      simp [den, upd, this]
  | .store c v, s, t, _, k, hk => by
      have hkc : k = c := by simpa [wr] using hk
      subst hkc
      simp [den, upd]
  | .seq p q, s, t, h, k, hk => local_comp p q (local_ p) (local_ q) s t h k hk
  | .par p q, s, t, h, k, hk => local_comp p q (local_ p) (local_ q) s t h k hk
  | .ite e p q, s, t, h, k, hk => by
      have hev : ev e s = ev e t := ev_local e s t (fun j hj => h j (by simp [rd, hj]))
      have hp : ∀ j, j ∈ rd p ++ wr p → s j = t j := by
        intro j hj
        apply h
        rcases List.mem_append.mp hj with hj | hj <;> simp [rd, wr, hj]
      have hq : ∀ j, j ∈ rd q ++ wr q → s j = t j := by
        intro j hj
        apply h
        rcases List.mem_append.mp hj with hj | hj <;> simp [rd, wr, hj]
      have hk' : k ∈ wr p ∨ k ∈ wr q := by simpa [wr] using hk
      by_cases hc : ev e s = 0
      · have hc' : ev e t = 0 := by rw [← hev]; exact hc
        simp only [den, hc, hc', ite_true]
        by_cases hkq : k ∈ wr q
        · exact local_ q s t hq k hkq
        · rw [frame q s k hkq, frame q t k hkq]
          rcases hk' with hk' | hk'
          · exact h k (by simp [rd, wr, hk'])
          · exact absurd hk' hkq
      · have hc' : ¬ ev e t = 0 := by rw [← hev]; exact hc
        simp only [den, hc, hc', ite_false]
        by_cases hkp : k ∈ wr p
        · exact local_ p s t hp k hkp
        · rw [frame p s k hkp, frame p t k hkp]
          rcases hk' with hk' | hk'
          · exact absurd hk' hkp
          · exact h k (by simp [rd, wr, hk'])

/-- THE KEY FACT: two independent commands can be run in either order with the same result. -/
theorem comm {p q : Cmd} (h : Indep p q) (s : Store) :
    den q (den p s) = den p (den q s) := by
  obtain ⟨h1, h2⟩ := h
  funext k
  by_cases hp : k ∈ wr p
  · have hq : k ∉ wr q := (h1 k hp).2
    rw [frame q _ k hq]
    refine local_ p s (den q s) ?_ k hp
    intro j hj
    have hjq : j ∉ wr q := by
      intro hjq
      rcases List.mem_append.mp hj with hj | hj
      · exact h2 j hjq hj
      · exact (h1 j hj).2 hjq
    exact (frame q s j hjq).symm
  · by_cases hq : k ∈ wr q
    · rw [frame p _ k hp]
      refine local_ q (den p s) s ?_ k hq
      intro j hj
      have hjp : j ∉ wr p := by
        intro hjp
        rcases List.mem_append.mp hj with hj | hj
        · exact (h1 j hjp).1 hj
        · exact (h1 j hjp).2 hj
      exact frame p s j hjp
    · rw [frame q _ k hq, frame p s k hp, frame p _ k hp, frame q s k hq]

/-! ### Tiny steps: ANY interleaving is allowed -/

inductive Step : Cmd → Store → Cmd → Store → Prop where
  /-- read everything the expression needs (the store does not change) -/
  | read  {c : Nat} {e : Ex} {s : Store} : Step (.assign c e) s (.store c (ev e s)) s
  /-- write the cell -/
  | write {c v : Nat} {s : Store} : Step (.store c v) s .skip (upd s c v)
  | seqL  {p p' q : Cmd} {s s' : Store} : Step p s p' s' → Step (.seq p q) s (.seq p' q) s'
  | seqD  {q : Cmd} {s : Store} : Step (.seq .skip q) s q s
  /-- the left side takes a step -/
  | parL  {p p' q : Cmd} {s s' : Store} : Step p s p' s' → Step (.par p q) s (.par p' q) s'
  /-- the right side takes a step -/
  | parR  {p q q' : Cmd} {s s' : Store} : Step q s q' s' → Step (.par p q) s (.par p q') s'
  | parDL {q : Cmd} {s : Store} : Step (.par .skip q) s q s
  | parDR {p : Cmd} {s : Store} : Step (.par p .skip) s p s
  | thenB {e : Ex} {p q : Cmd} {s : Store} (h : ev e s ≠ 0) : Step (.ite e p q) s p s
  | elseB {e : Ex} {p q : Cmd} {s : Store} (h : ev e s = 0) : Step (.ite e p q) s q s

/-- A run: any number of tiny steps. -/
inductive Steps : Cmd → Store → Cmd → Store → Prop where
  | refl {c : Cmd} {s : Store} : Steps c s c s
  | step {c c' c'' : Cmd} {s s' s'' : Store} :
      Step c s c' s' → Steps c' s' c'' s'' → Steps c s c'' s''

/-- A step never makes the footprint bigger. -/
theorem step_fp {c c' : Cmd} {s s' : Store} (h : Step c s c' s') :
    (∀ k, k ∈ wr c' → k ∈ wr c) ∧ (∀ k, k ∈ rd c' → k ∈ rd c) := by
  induction h with
  | read =>
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simpa [wr] using hk
    · simp [rd] at hk
  | write =>
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp [wr] at hk
    · simp [rd] at hk
  | seqL _ ih =>
    obtain ⟨iw, ir⟩ := ih
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp only [wr, List.mem_append] at hk ⊢
      rcases hk with hk | hk
      · exact Or.inl (iw k hk)
      · exact Or.inr hk
    · simp only [rd, List.mem_append] at hk ⊢
      rcases hk with hk | hk
      · exact Or.inl (ir k hk)
      · exact Or.inr hk
  | seqD =>
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp [wr, hk]
    · simp [rd, hk]
  | parL _ ih =>
    obtain ⟨iw, ir⟩ := ih
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp only [wr, List.mem_append] at hk ⊢
      rcases hk with hk | hk
      · exact Or.inl (iw k hk)
      · exact Or.inr hk
    · simp only [rd, List.mem_append] at hk ⊢
      rcases hk with hk | hk
      · exact Or.inl (ir k hk)
      · exact Or.inr hk
  | parR _ ih =>
    obtain ⟨iw, ir⟩ := ih
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp only [wr, List.mem_append] at hk ⊢
      rcases hk with hk | hk
      · exact Or.inl hk
      · exact Or.inr (iw k hk)
    · simp only [rd, List.mem_append] at hk ⊢
      rcases hk with hk | hk
      · exact Or.inl hk
      · exact Or.inr (ir k hk)
  | parDL =>
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp [wr, hk]
    · simp [rd, hk]
  | parDR =>
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp [wr, hk]
    · simp [rd, hk]
  | thenB _ =>
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp [wr, hk]
    · simp [rd, hk]
  | elseB _ =>
    refine ⟨fun k hk => ?_, fun k hk => ?_⟩
    · simp [wr, hk]
    · simp [rd, hk]

/-- Legal programs stay legal after a step. -/
theorem step_rf {c c' : Cmd} {s s' : Store} (h : Step c s c' s') : RaceFree c → RaceFree c' := by
  induction h with
  | read => intro _; trivial
  | write => intro _; trivial
  | seqL _ ih =>
    intro hr
    simp only [RaceFree] at hr ⊢
    exact ⟨ih hr.1, hr.2⟩
  | seqD =>
    intro hr
    simp only [RaceFree] at hr
    exact hr.2
  | @parL p p' q s s' hs ih =>
    intro hr
    simp only [RaceFree] at hr ⊢
    exact ⟨ih hr.1, hr.2.1, Indep.monoL hr.2.2 (step_fp hs).1 (step_fp hs).2⟩
  | @parR p q q' s s' hs ih =>
    intro hr
    simp only [RaceFree] at hr ⊢
    exact ⟨hr.1, ih hr.2.1, Indep.monoR hr.2.2 (step_fp hs).1 (step_fp hs).2⟩
  | parDL =>
    intro hr
    simp only [RaceFree] at hr
    exact hr.2.1
  | parDR =>
    intro hr
    simp only [RaceFree] at hr
    exact hr.1
  | thenB _ =>
    intro hr
    simp only [RaceFree] at hr
    exact hr.1
  | elseB _ =>
    intro hr
    simp only [RaceFree] at hr
    exact hr.2

/-- THE HEART: for a legal program, a tiny step never changes what the whole program will do. -/
theorem step_den {c c' : Cmd} {s s' : Store} (h : Step c s c' s') :
    RaceFree c → den c s = den c' s' := by
  induction h with
  | read => intro _; rfl
  | write => intro _; rfl
  | seqL _ ih =>
    intro hr
    simp only [RaceFree] at hr
    simp only [den]
    rw [ih hr.1]
  | seqD => intro _; rfl
  | parL _ ih =>
    intro hr
    simp only [RaceFree] at hr
    simp only [den]
    rw [ih hr.1]
  | @parR p q q' s s' hs ih =>
    intro hr
    simp only [RaceFree] at hr
    obtain ⟨_, hq, hi⟩ := hr
    have hq' := ih hq
    have hi' : Indep p q' := Indep.monoR hi (step_fp hs).1 (step_fp hs).2
    simp only [den]
    rw [comm hi s, hq']
    exact (comm hi' s').symm
  | parDL => intro _; rfl
  | parDR => intro _; rfl
  | thenB h => intro _; simp [den, h]
  | elseB h => intro _; simp [den, h]

theorem steps_den {c c'' : Cmd} {s s'' : Store} (h : Steps c s c'' s'') :
    RaceFree c → den c s = den c'' s'' := by
  induction h with
  | refl => intro _; rfl
  | step hs _ ih =>
    intro hr
    rw [step_den hs hr]
    exact ih (step_rf hs hr)

/-- EVERY INTERLEAVING of a legal program ends with the sequential result. -/
theorem run_result {c : Cmd} {s s' : Store} (hr : RaceFree c) (h : Steps c s .skip s') :
    s' = den c s :=
  (steps_den h hr).symm

/-- So any two complete runs of a legal program agree. -/
theorem deterministic {c : Cmd} {s s1 s2 : Store} (hr : RaceFree c)
    (h1 : Steps c s .skip s1) (h2 : Steps c s .skip s2) : s1 = s2 :=
  (run_result hr h1).trans (run_result hr h2).symm

/-! ### Every run finishes, nothing gets stuck -/

def size : Cmd → Nat
  | .skip => 0
  | .assign _ _ => 2
  | .store _ _ => 1
  | .seq p q => size p + size q + 1
  | .par p q => size p + size q + 1
  | .ite _ p q => size p + size q + 1

theorem step_size {c c' : Cmd} {s s' : Store} (h : Step c s c' s') : size c' < size c := by
  induction h with
  | read => simp [size]
  | write => simp [size]
  | seqL _ ih => simp only [size]; omega
  | seqD => simp [size]
  | parL _ ih => simp only [size]; omega
  | parR _ ih => simp only [size]; omega
  | parDL => simp [size]
  | parDR => simp [size]
  | thenB _ => simp only [size]; omega
  | elseB _ => simp only [size]; omega

/-- Nothing gets stuck: a command that is not finished can always take a step. -/
theorem progress : ∀ (c : Cmd) (s : Store), c ≠ .skip → ∃ c' s', Step c s c' s'
  | .skip, _, h => absurd rfl h
  | .assign _ _, _, _ => ⟨_, _, Step.read⟩
  | .store _ _, _, _ => ⟨_, _, Step.write⟩
  | .seq p q, s, _ => by
      by_cases hp : p = .skip
      · subst hp
        exact ⟨_, _, Step.seqD⟩
      · obtain ⟨p', s', hs⟩ := progress p s hp
        exact ⟨_, _, Step.seqL hs⟩
  | .par p q, s, _ => by
      by_cases hp : p = .skip
      · subst hp
        exact ⟨_, _, Step.parDL⟩
      · obtain ⟨p', s', hs⟩ := progress p s hp
        exact ⟨_, _, Step.parL hs⟩
  | .ite e p q, s, _ => by
      by_cases hc : ev e s = 0
      · exact ⟨_, _, Step.elseB hc⟩
      · exact ⟨_, _, Step.thenB hc⟩

theorem finishes_aux : ∀ (n : Nat) (c : Cmd) (s : Store), size c ≤ n → ∃ s', Steps c s .skip s' := by
  intro n
  induction n with
  | zero =>
    intro c s h
    by_cases hc : c = .skip
    · subst hc
      exact ⟨s, Steps.refl⟩
    · obtain ⟨c', s', hs⟩ := progress c s hc
      have := step_size hs
      omega
  | succ n ih =>
    intro c s h
    by_cases hc : c = .skip
    · subst hc
      exact ⟨s, Steps.refl⟩
    · obtain ⟨c', s', hs⟩ := progress c s hc
      have := step_size hs
      obtain ⟨s'', hs''⟩ := ih c' s' (by omega)
      exact ⟨s'', Steps.step hs hs''⟩

/-- Every command, run any way you like, can be run to the end. -/
theorem finishes (c : Cmd) (s : Store) : ∃ s', Steps c s .skip s' :=
  finishes_aux (size c) c s (Nat.le_refl _)

/-- There is no endless run. -/
theorem no_infinite_run (f : Nat → Cmd × Store)
    (hf : ∀ n, Step (f n).1 (f n).2 (f (n + 1)).1 (f (n + 1)).2) : False := by
  have key : ∀ n, size (f n).1 + n ≤ size (f 0).1 := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      have := step_size (hf n)
      omega
  have := key (size (f 0).1 + 1)
  omega

/-- Put together: a legal program always finishes, and ALL its runs end in the same store. -/
theorem race_free_deterministic {c : Cmd} (hr : RaceFree c) (s : Store) :
    ∃ s', Steps c s .skip s' ∧ ∀ s'', Steps c s .skip s'' → s'' = s' := by
  obtain ⟨s1, h1⟩ := finishes c s
  exact ⟨s1, h1, fun s'' h2 => deterministic hr h2 h1⟩

/-! ### The model can SEE races, and the rule STOPS them -/

abbrev incr : Cmd := .assign 0 (.add (.cell 0) (.lit 1))
abbrev racy : Cmd := .par incr incr
abbrev s0 : Store := fun _ => 0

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
  exact ⟨s1, s2, h1, h2, by omega⟩

/-- ... and the footprint rule rejects it. -/
theorem racy_rejected : ¬ RaceFree racy := by
  intro h
  simp only [RaceFree, Indep] at h
  have := h.2.2.1 0 (by simp [wr])
  simp [rd, rdE, wr] at this

/-- A race with NO write-write clash: the left side writes cell 0, the right side reads cell 0. -/
abbrev rw1 : Cmd := .par (.assign 0 (.lit 1)) (.assign 1 (.cell 0))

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
  exact ⟨s1, s2, h1, h2, by omega⟩

/-- rejected by the FIRST half of the rule (the left side writes what the right side reads) -/
theorem rw1_rejected : ¬ RaceFree rw1 := by
  intro h
  simp only [RaceFree, Indep] at h
  have := h.2.2.1 0 (by simp [wr])
  simp [rd, rdE, wr] at this

/-- The same race with the sides swapped: the left side reads cell 0, the right side writes it. -/
abbrev rw2 : Cmd := .par (.assign 1 (.cell 0)) (.assign 0 (.lit 1))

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
  exact ⟨s1, s2, h1, h2, by omega⟩

/-- rejected by the SECOND half of the rule (the right side writes what the left side reads) -/
theorem rw2_rejected : ¬ RaceFree rw2 := by
  intro h
  simp only [RaceFree, Indep] at h
  have := h.2.2.2 0 (by simp [wr])
  simp [rd, rdE] at this

/-- Two parts that only SHARE A READ (cell 0) and write different cells are fine. -/
abbrev safeProg : Cmd :=
  .par (.assign 1 (.add (.cell 0) (.lit 1))) (.assign 2 (.mul (.cell 0) (.lit 2)))

theorem safe_rejected_not : RaceFree safeProg := by
  simp [RaceFree, Indep, wr, rd, rdE]

/-- With cell 0 = 5, EVERY interleaving ends with cell 1 = 6 and cell 2 = 10. -/
theorem safe_result (s' : Store) (h : Steps safeProg (fun k => if k = 0 then 5 else 0) .skip s') :
    s' 1 = 6 ∧ s' 2 = 10 := by
  rw [run_result safe_rejected_not h]
  decide

/-! ### The same "legal split" idea as before, now with the independence check -/

/-- A contract for a command is the transformation of the store it must perform. -/
abbrev CC := Store → Store

/-- `BuiltC T c`: command `c` was made by LEGAL SPLITS of the contract `T`.
    Look at `par`: the two children are built independently from their own contracts, and the
    parent checks ONCE that they are independent (`hI`) and that the contracts compose (`hT`). -/
inductive BuiltC : CC → Cmd → Prop where
  | skip {T : CC} (hT : ∀ s, T s = s) : BuiltC T .skip
  | assign {T : CC} (c : Nat) (e : Ex) (hT : ∀ s, T s = upd s c (ev e s)) : BuiltC T (.assign c e)
  | store {T : CC} (c v : Nat) (hT : ∀ s, T s = upd s c v) : BuiltC T (.store c v)
  | seq {T A B : CC} {p q : Cmd} (hA : BuiltC A p) (hB : BuiltC B q)
      (hT : ∀ s, T s = B (A s)) : BuiltC T (.seq p q)
  | par {T A B : CC} {p q : Cmd} (hA : BuiltC A p) (hB : BuiltC B q) (hI : Indep p q)
      (hT : ∀ s, T s = B (A s)) : BuiltC T (.par p q)
  | ite {T A B : CC} {e : Ex} {p q : Cmd} (hA : BuiltC A p) (hB : BuiltC B q)
      (hT : ∀ s, T s = if ev e s = 0 then B s else A s) : BuiltC T (.ite e p q)

/-- SOUNDNESS: what is built by legal splits (in the plain reading) does exactly the contract. -/
theorem soundC {T : CC} {c : Cmd} (h : BuiltC T c) : ∀ s, den c s = T s := by
  induction h with
  | skip hT => intro s; simp [den, hT s]
  | assign c e hT => intro s; simp [den, hT s]
  | store c v hT => intro s; simp [den, hT s]
  | seq hA hB hT ihA ihB => intro s; simp only [den]; rw [ihB, ihA s, hT s]
  | par hA hB hI hT ihA ihB => intro s; simp only [den]; rw [ihB, ihA s, hT s]
  | @ite T A B e p q hA hB hT ihA ihB =>
    intro s
    by_cases hc : ev e s = 0
    · simp [den, hc, ihB s, hT s]
    · simp [den, hc, ihA s, hT s]

/-- Whatever is built by legal splits passes the footprint rule. -/
theorem builtC_rf {T : CC} {c : Cmd} (h : BuiltC T c) : RaceFree c := by
  induction h with
  | skip _ => trivial
  | assign _ _ _ => trivial
  | store _ _ _ => trivial
  | seq _ _ _ ihA ihB => exact ⟨ihA, ihB⟩
  | par _ _ hI _ ihA ihB => exact ⟨ihA, ihB, hI⟩
  | ite _ _ _ ihA ihB => exact ⟨ihA, ihB⟩

/-- COMPLETENESS: every legal program can be built by legal splits. -/
theorem completeC : ∀ c : Cmd, RaceFree c → BuiltC (den c) c
  | .skip, _ => BuiltC.skip (fun _ => rfl)
  | .assign c e, _ => BuiltC.assign c e (fun _ => rfl)
  | .store c v, _ => BuiltC.store c v (fun _ => rfl)
  | .seq p q, h => BuiltC.seq (completeC p h.1) (completeC q h.2) (fun _ => rfl)
  | .par p q, h => BuiltC.par (completeC p h.1) (completeC q h.2.1) h.2.2 (fun _ => rfl)
  | .ite _ p q, h => BuiltC.ite (completeC p h.1) (completeC q h.2) (fun _ => rfl)

/-- THE PAYOFF: a program built by legal splits does exactly its contract in EVERY interleaving. -/
theorem built_runs_correct {T : CC} {c : Cmd} (h : BuiltC T c) {s s' : Store}
    (hr : Steps c s .skip s') : s' = T s := by
  rw [run_result (builtC_rf h) hr, soundC h s]

end World2
