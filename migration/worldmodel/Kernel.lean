namespace Kernel

/-! ## Terms: first-order, with variables.  Generic over the operator type `Op`. -/

inductive Tm (Op : Type) where
  | var : Nat → Tm Op
  | app : Op → List (Tm Op) → Tm Op

variable {Op V : Type}

mutual
def eval (I : Op → List V → V) (ρ : Nat → V) : Tm Op → V
  | .var i => ρ i
  | .app f as => I f (evalL I ρ as)
def evalL (I : Op → List V → V) (ρ : Nat → V) : List (Tm Op) → List V
  | [] => []
  | t :: ts => eval I ρ t :: evalL I ρ ts
end

mutual
def subst (σ : Nat → Tm Op) : Tm Op → Tm Op
  | .var i => σ i
  | .app f as => .app f (substL σ as)
def substL (σ : Nat → Tm Op) : List (Tm Op) → List (Tm Op)
  | [] => []
  | t :: ts => subst σ t :: substL σ ts
end

/-- The substitution given by a list: variable `i` becomes the `i`-th term of the list. -/
def sub (l : List (Tm Op)) : Nat → Tm Op := fun i => l.getD i (.var i)

mutual
theorem eval_subst (I : Op → List V → V) (ρ : Nat → V) (σ : Nat → Tm Op) :
    ∀ t : Tm Op, eval I ρ (subst σ t) = eval I (fun i => eval I ρ (σ i)) t
  | .var i => by simp [subst, eval]
  | .app f as => by
      simp only [subst, eval]
      rw [evalL_substL I ρ σ as]
theorem evalL_substL (I : Op → List V → V) (ρ : Nat → V) (σ : Nat → Tm Op) :
    ∀ ts : List (Tm Op), evalL I ρ (substL σ ts) = evalL I (fun i => eval I ρ (σ i)) ts
  | [] => by simp [substL, evalL]
  | t :: ts => by
      simp only [substL, evalL]
      rw [eval_subst I ρ σ t, evalL_substL I ρ σ ts]
end

/-! ## Equality test on terms (written by hand; Lean cannot derive it for nested types) -/

mutual
def beq [BEq Op] : Tm Op → Tm Op → Bool
  | .var i, .var j => i == j
  | .app f as, .app g bs => f == g && beqL as bs
  | .var _, .app _ _ => false
  | .app _ _, .var _ => false
def beqL [BEq Op] : List (Tm Op) → List (Tm Op) → Bool
  | [], [] => true
  | a :: as, b :: bs => beq a b && beqL as bs
  | [], _ :: _ => false
  | _ :: _, [] => false
end

mutual
theorem beq_eq [BEq Op] [LawfulBEq Op] : ∀ a b : Tm Op, beq a b = true → a = b
  | .var i, .var j, h => by
      simp only [beq, beq_iff_eq] at h
      rw [h]
  | .app f as, .app g bs, h => by
      simp only [beq, Bool.and_eq_true, beq_iff_eq] at h
      obtain ⟨h1, h2⟩ := h
      rw [h1, beqL_eq as bs h2]
  | .var _, .app _ _, h => by simp [beq] at h
  | .app _ _, .var _, h => by simp [beq] at h
theorem beqL_eq [BEq Op] [LawfulBEq Op] : ∀ as bs : List (Tm Op), beqL as bs = true → as = bs
  | [], [], _ => rfl
  | a :: as, b :: bs, h => by
      simp only [beqL, Bool.and_eq_true] at h
      obtain ⟨h1, h2⟩ := h
      rw [beq_eq a b h1, beqL_eq as bs h2]
  | [], _ :: _, h => by simp [beqL] at h
  | _ :: _, [], h => by simp [beqL] at h
end

/-! ## A language definition ("theory") and its sound rules -/

/-- What a language must supply: what values are, what each operator means, and which
    environments are "good" (e.g. every variable holds a value of the right kind). -/
structure Theory (Op V : Type) where
  I : Op → List V → V
  Good : (Nat → V) → Prop

/-- A rewrite rule `lhs = rhs`, together with
    * `pre`: what it needs of the values it is used on, and a PROOF that under `pre` the two sides agree;
    * `chk`: the check that runs (on the terms put in the rule's variables), and a PROOF that when the
      check says yes, `pre` holds for every good environment. -/
structure Rule (Th : Theory Op V) where
  lhs : Tm Op
  rhs : Tm Op
  pre : (Nat → V) → Prop
  sound : ∀ ρ, pre ρ → eval Th.I ρ lhs = eval Th.I ρ rhs
  chk : List (Tm Op) → Bool
  chk_ok : ∀ σl, chk σl = true → ∀ ρ, Th.Good ρ → pre (fun i => eval Th.I ρ (sub σl i))

/-! ## Places inside a term, and replacing what is there -/

def getAt : Tm Op → List Nat → Option (Tm Op)
  | t, [] => some t
  | .var _, _ :: _ => none
  | .app _ as, i :: p =>
      match as[i]? with
      | none => none
      | some a => getAt a p

def replaceAt : Tm Op → List Nat → Tm Op → Option (Tm Op)
  | _, [], r => some r
  | .var _, _ :: _, _ => none
  | .app f as, i :: p, r =>
      match as[i]? with
      | none => none
      | some a =>
          match replaceAt a p r with
          | none => none
          | some a' => some (.app f (as.set i a'))

theorem evalL_set (I : Op → List V → V) (ρ : Nat → V) :
    ∀ (as : List (Tm Op)) (i : Nat) (a a' : Tm Op), as[i]? = some a →
      eval I ρ a' = eval I ρ a → evalL I ρ (as.set i a') = evalL I ρ as
  | [], _, _, _, h, _ => by simp at h
  | b :: bs, 0, a, a', h, he => by
      simp at h
      subst h
      simp [List.set, evalL, he]
  | b :: bs, i + 1, a, a', h, he => by
      simp only [List.set, evalL]
      have h' : bs[i]? = some a := by simpa using h
      rw [evalL_set I ρ bs i a a' h' he]

theorem replaceAt_eval (I : Op → List V → V) (ρ : Nat → V) :
    ∀ (p : List Nat) (t u r t' : Tm Op), getAt t p = some u → replaceAt t p r = some t' →
      eval I ρ r = eval I ρ u → eval I ρ t' = eval I ρ t
  | [], t, u, r, t', hg, hr, he => by
      simp [getAt] at hg
      simp [replaceAt] at hr
      subst hg
      subst hr
      exact he
  | i :: p, .var _, u, r, t', hg, _, _ => by simp [getAt] at hg
  | i :: p, .app f as, u, r, t', hg, hr, he => by
      simp only [getAt] at hg
      simp only [replaceAt] at hr
      cases hA : as[i]? with
      | none => simp [hA] at hg
      | some a =>
        simp only [hA] at hg hr
        cases hR : replaceAt a p r with
        | none => simp [hR] at hr
        | some a' =>
          simp only [hR] at hr
          injection hr with hr
          subst hr
          have ih := replaceAt_eval I ρ p a u r a' hg hR he
          simp only [eval]
          rw [evalL_set I ρ as i a a' hA ih]

/-! ## The kernel: replay a proposed derivation, one step at a time -/

/-- One proposed step: which rule, which way, what to put in its variables, where in the term. -/
structure Step (Op : Type) where
  rule : Nat
  fwd : Bool
  σ : List (Tm Op)
  path : List Nat

variable [BEq Op] [LawfulBEq Op]

def checkStep (Th : Theory Op V) (R : Array (Rule Th)) (t : Tm Op) (st : Step Op) : Option (Tm Op) :=
  match R[st.rule]? with
  | none => none
  | some r =>
    let a := if st.fwd then r.lhs else r.rhs
    let b := if st.fwd then r.rhs else r.lhs
    if r.chk st.σ then
      match getAt t st.path with
      | none => none
      | some u => if beq u (subst (sub st.σ) a) then replaceAt t st.path (subst (sub st.σ) b) else none
    else none

theorem checkStep_sound (Th : Theory Op V) (R : Array (Rule Th)) (t t' : Tm Op) (st : Step Op)
    (h : checkStep Th R t st = some t') : ∀ ρ, Th.Good ρ → eval Th.I ρ t' = eval Th.I ρ t := by
  intro ρ hg
  unfold checkStep at h
  cases hr : R[st.rule]? with
  | none => simp [hr] at h
  | some r =>
    simp only [hr] at h
    by_cases hc : r.chk st.σ = true
    · simp only [hc, ↓reduceIte] at h
      cases hu : getAt t st.path with
      | none => simp [hu] at h
      | some u =>
        simp only [hu] at h
        by_cases hb : beq u (subst (sub st.σ) (if st.fwd then r.lhs else r.rhs)) = true
        · simp only [hb, ↓reduceIte] at h
          have hue := beq_eq _ _ hb
          have hpre := r.chk_ok st.σ hc ρ hg
          have hs := r.sound _ hpre
          have e1 : eval Th.I ρ (subst (sub st.σ) r.lhs) = eval Th.I ρ (subst (sub st.σ) r.rhs) := by
            rw [eval_subst, eval_subst]
            exact hs
          have e2 : eval Th.I ρ (subst (sub st.σ) (if st.fwd then r.rhs else r.lhs)) =
              eval Th.I ρ u := by
            rw [hue]
            cases st.fwd <;> simp [e1]
          exact replaceAt_eval Th.I ρ st.path t u _ t' hu h e2
        · simp [hb] at h
    · simp [hc] at h

def checkTrace (Th : Theory Op V) (R : Array (Rule Th)) : Tm Op → List (Step Op) → Option (Tm Op)
  | t, [] => some t
  | t, st :: sts =>
      match checkStep Th R t st with
      | none => none
      | some t' => checkTrace Th R t' sts

theorem checkTrace_sound (Th : Theory Op V) (R : Array (Rule Th)) :
    ∀ (sts : List (Step Op)) (t t' : Tm Op), checkTrace Th R t sts = some t' →
      ∀ ρ, Th.Good ρ → eval Th.I ρ t' = eval Th.I ρ t
  | [], t, t', h, ρ, _ => by simp [checkTrace] at h; subst h; rfl
  | st :: sts, t, t', h, ρ, hg => by
      simp only [checkTrace] at h
      cases hs : checkStep Th R t st with
      | none => simp [hs] at h
      | some t1 =>
        simp only [hs] at h
        rw [checkTrace_sound Th R sts t1 t' h ρ hg, checkStep_sound Th R t t1 st hs ρ hg]

/-- THE KERNEL'S ANSWER: yes only if the derivation really leads from `t1` to `t2`. -/
def checkEq (Th : Theory Op V) (R : Array (Rule Th)) (t1 t2 : Tm Op) (sts : List (Step Op)) : Bool :=
  match checkTrace Th R t1 sts with
  | none => false
  | some t => beq t t2

/-- SOUNDNESS: if the kernel says yes, the two terms mean the same in every good environment. -/
theorem checkEq_sound (Th : Theory Op V) (R : Array (Rule Th)) (t1 t2 : Tm Op) (sts : List (Step Op))
    (h : checkEq Th R t1 t2 sts = true) : ∀ ρ, Th.Good ρ → eval Th.I ρ t1 = eval Th.I ρ t2 := by
  intro ρ hg
  unfold checkEq at h
  cases ht : checkTrace Th R t1 sts with
  | none => simp [ht] at h
  | some t =>
    simp only [ht] at h
    have e := beq_eq _ _ h
    subst e
    exact (checkTrace_sound Th R sts t1 _ ht ρ hg).symm

end Kernel
