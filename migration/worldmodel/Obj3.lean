import Bridge3
import Outside3
open Kernel World3 Loose TmLang Bridge3

/-! THE ONE OBJECT.  What the AI edits, and every way it may edit it, in one place.  Generic over the language.
    * the object is a program tree together with the wish it must meet;
    * it can only change by a move that a RUNNING check accepts (moveOKS);
    * a move keeps the object valid for ANY wish (loose wishes, slot drafts, sessions with a world);
    * history (undo/redo), fuel and an honest "can't" belong to the framework, not to the proposer. -/
namespace Obj3

variable {Op V : Type} [BEq Op] [LawfulBEq Op]

/-! ### 1. A wish the checker can decide:  "cell k ends equal to this term"  and  "nothing else changes" -/

inductive WAtom (Op : Type) where
  | eqT : Nat → Tm Op → WAtom Op
  | frame : List Nat → WAtom Op

variable (K : Calc Op V)

def WAtom.holds (s s' : Store K.G) : WAtom Op → Prop
  | .eqT k t => s' k = eval K.I s t
  | .frame ks => ∀ k, k ∉ ks → s' k = s k

def holdsD (w : List (WAtom Op)) : Wish K.G := fun s s' => ∀ a ∈ w, WAtom.holds K s s' a

def atomOK (p : Cmd K.G) (certs : List (Nat × List (Step Op))) : WAtom Op → Bool
  | .eqT k t => K.check (sym K p init k) t (certFor certs k)
  | .frame ks => (wr p).all (fun k => ks.contains k)

def wishOK (w : List (WAtom Op)) (p : Cmd K.G) (certs : List (Nat × List (Step Op))) : Bool :=
  w.all (atomOK K p certs)

theorem wishOK_sound {w : List (WAtom Op)} {p : Cmd K.G} {certs : List (Nat × List (Step Op))}
    (h : wishOK K w p certs = true) : ∀ s, holdsD K w s (den p s) := by
  intro s a ha
  have h1 := (List.all_eq_true.mp h) a ha
  cases a with
  | eqT k t =>
    simp only [atomOK] at h1
    have := K.check_sound _ _ _ h1 s
    rw [sym_sound K s p init k, eval_init K] at this
    exact this
  | frame ks =>
    simp only [atomOK] at h1
    intro k hk
    apply frame p s k
    intro hw
    have := (List.all_eq_true.mp h1) k hw
    exact hk (List.contains_iff_mem.mp this)

/-- A program is VALID for a decidable wish when it is race-free and the kernel proves it meets the wish. -/
def validD (w : List (WAtom Op)) (p : Cmd K.G) (certs : List (Nat × List (Step Op))) : Bool :=
  raceFreeB K p && wishOK K w p certs

theorem validD_sound {w : List (WAtom Op)} {p : Cmd K.G} {certs : List (Nat × List (Step Op))}
    (h : validD K w p certs = true) : BuiltL (holdsD K w) p := by
  simp only [validD, Bool.and_eq_true] at h
  rw [builtL_iff]
  exact ⟨raceFreeB_sound K p h.1, wishOK_sound K h.2⟩

/-! ### 2. Equality of programs, as a yes/no function, and moves that touch only what changed -/

mutual
theorem beq_refl_tm : ∀ t : Tm Op, Kernel.beq t t = true
  | .var i => by simp [Kernel.beq]
  | .app f as => by simp only [Kernel.beq, Bool.and_eq_true]; exact ⟨by simp, beqL_refl_tm as⟩
theorem beqL_refl_tm : ∀ ts : List (Tm Op), Kernel.beqL ts ts = true
  | [] => by simp [Kernel.beqL]
  | t :: ts => by simp only [Kernel.beqL, Bool.and_eq_true]; exact ⟨beq_refl_tm t, beqL_refl_tm ts⟩
end

def cmdBeq : Cmd K.G → Cmd K.G → Bool
  | .skip, .skip => true
  | .assign c e, .assign c' e' => c == c' && Kernel.beq e e'
  | .store c v, .store c' v' => c == c' && Kernel.beq (K.const v) (K.const v')
  | .seq a b, .seq a' b' => cmdBeq a a' && cmdBeq b b'
  | .par a b, .par a' b' => cmdBeq a a' && cmdBeq b b'
  | .ite e a b, .ite e' a' b' => Kernel.beq e e' && cmdBeq a a' && cmdBeq b b'
  | _, _ => false

theorem cmdBeq_refl : ∀ p : Cmd K.G, cmdBeq K p p = true
  | .skip => rfl
  | .assign c e => by simp [cmdBeq, beq_refl_tm]
  | .store c v => by simp [cmdBeq, beq_refl_tm]
  | .seq a b => by simp [cmdBeq, cmdBeq_refl a, cmdBeq_refl b]
  | .par a b => by simp [cmdBeq, cmdBeq_refl a, cmdBeq_refl b]
  | .ite e a b => by simp [cmdBeq, beq_refl_tm, cmdBeq_refl a, cmdBeq_refl b]

theorem cmdBeq_eq : ∀ p q : Cmd K.G, cmdBeq K p q = true → p = q
  | .skip, .skip, _ => rfl
  | .assign c e, .assign c' e', h => by
      simp only [cmdBeq, Bool.and_eq_true, beq_iff_eq] at h
      obtain ⟨h1, h2⟩ := h
      subst h1
      rw [beq_eq _ _ h2]
  | .store c v, .store c' v', h => by
      simp only [cmdBeq, Bool.and_eq_true, beq_iff_eq] at h
      obtain ⟨h1, h2⟩ := h
      subst h1
      have h3 := beq_eq _ _ h2
      have h4 : v = v' := by
        have := congrArg (eval K.I (fun _ => v)) h3
        rw [K.ev_const, K.ev_const] at this
        exact this
      subst h4
      rfl
  | .seq a b, .seq a' b', h => by
      simp only [cmdBeq, Bool.and_eq_true] at h
      rw [cmdBeq_eq a a' h.1, cmdBeq_eq b b' h.2]
  | .par a b, .par a' b', h => by
      simp only [cmdBeq, Bool.and_eq_true] at h
      rw [cmdBeq_eq a a' h.1, cmdBeq_eq b b' h.2]
  | .ite e a b, .ite e' a' b', h => by
      simp only [cmdBeq, Bool.and_eq_true] at h
      rw [beq_eq _ _ h.1.1, cmdBeq_eq a a' h.1.2, cmdBeq_eq b b' h.2]
  | .skip, .assign _ _, h => by simp [cmdBeq] at h
  | .skip, .store _ _, h => by simp [cmdBeq] at h
  | .skip, .seq _ _, h => by simp [cmdBeq] at h
  | .skip, .par _ _, h => by simp [cmdBeq] at h
  | .skip, .ite _ _ _, h => by simp [cmdBeq] at h
  | .assign _ _, .skip, h => by simp [cmdBeq] at h
  | .assign _ _, .store _ _, h => by simp [cmdBeq] at h
  | .assign _ _, .seq _ _, h => by simp [cmdBeq] at h
  | .assign _ _, .par _ _, h => by simp [cmdBeq] at h
  | .assign _ _, .ite _ _ _, h => by simp [cmdBeq] at h
  | .store _ _, .skip, h => by simp [cmdBeq] at h
  | .store _ _, .assign _ _, h => by simp [cmdBeq] at h
  | .store _ _, .seq _ _, h => by simp [cmdBeq] at h
  | .store _ _, .par _ _, h => by simp [cmdBeq] at h
  | .store _ _, .ite _ _ _, h => by simp [cmdBeq] at h
  | .seq _ _, .skip, h => by simp [cmdBeq] at h
  | .seq _ _, .assign _ _, h => by simp [cmdBeq] at h
  | .seq _ _, .store _ _, h => by simp [cmdBeq] at h
  | .seq _ _, .par _ _, h => by simp [cmdBeq] at h
  | .seq _ _, .ite _ _ _, h => by simp [cmdBeq] at h
  | .par _ _, .skip, h => by simp [cmdBeq] at h
  | .par _ _, .assign _ _, h => by simp [cmdBeq] at h
  | .par _ _, .store _ _, h => by simp [cmdBeq] at h
  | .par _ _, .seq _ _, h => by simp [cmdBeq] at h
  | .par _ _, .ite _ _ _, h => by simp [cmdBeq] at h
  | .ite _ _ _, .skip, h => by simp [cmdBeq] at h
  | .ite _ _ _, .assign _ _, h => by simp [cmdBeq] at h
  | .ite _ _ _, .store _ _, h => by simp [cmdBeq] at h
  | .ite _ _ _, .seq _ _, h => by simp [cmdBeq] at h
  | .ite _ _ _, .par _ _, h => by simp [cmdBeq] at h

/-- Replay only what changed: a part that is exactly the same is passed without any certificate. -/
def moveRecS : Cmd K.G → Cmd K.G → List (List (Step Op)) → Option (List (List (Step Op)))
  | .seq a b, .seq a' b', cs =>
      (if cmdBeq K a a' then some cs else moveRecS a a' cs).bind (moveRecS b b')
  | .par a b, .par a' b', cs =>
      (if cmdBeq K a a' then some cs else moveRecS a a' cs).bind (moveRecS b b')
  | p, q, cs => if cmdBeq K p q then some cs else moveRec K p q cs

theorem moveRecS_sound : ∀ (p q : Cmd K.G) (cs rest : List (List (Step Op))), moveRecS K p q cs = some rest →
    ∀ s, den p s = den q s := by
  intro p
  induction p with
  | skip =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : cmdBeq K .skip q = true
    · rw [← cmdBeq_eq K _ _ hpq]
    · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
      exact moveRec_sound K _ _ _ _ h s
  | assign c e =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : cmdBeq K (.assign c e) q = true
    · rw [← cmdBeq_eq K _ _ hpq]
    · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
      exact moveRec_sound K _ _ _ _ h s
  | store c v =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : cmdBeq K (.store c v) q = true
    · rw [← cmdBeq_eq K _ _ hpq]
    · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
      exact moveRec_sound K _ _ _ _ h s
  | ite e a b iha ihb =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : cmdBeq K (.ite e a b) q = true
    · rw [← cmdBeq_eq K _ _ hpq]
    · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
      exact moveRec_sound K _ _ _ _ h s
  | seq a b iha ihb =>
    intro q cs rest h s
    cases q with
    | seq a' b' =>
      simp only [moveRecS] at h
      cases h1 : (if cmdBeq K a a' then some cs else moveRecS K a a' cs) with
      | none => simp [h1] at h
      | some mid =>
        simp only [h1, Option.bind_some] at h
        have ea : den a s = den a' s := by
          by_cases haa : cmdBeq K a a' = true
          · rw [cmdBeq_eq K _ _ haa]
          · simp only [haa, Bool.false_eq_true, ↓reduceIte] at h1
            exact iha a' cs mid h1 s
        simp only [den]
        rw [ea]
        exact ihb b' mid rest h _
    | skip =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.seq a b) .skip = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | assign c e =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.seq a b) (.assign c e) = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | store c v =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.seq a b) (.store c v) = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | par a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.seq a b) (.par a' b') = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | ite e a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.seq a b) (.ite e a' b') = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
  | par a b iha ihb =>
    intro q cs rest h s
    cases q with
    | par a' b' =>
      simp only [moveRecS] at h
      cases h1 : (if cmdBeq K a a' then some cs else moveRecS K a a' cs) with
      | none => simp [h1] at h
      | some mid =>
        simp only [h1, Option.bind_some] at h
        have ea : den a s = den a' s := by
          by_cases haa : cmdBeq K a a' = true
          · rw [cmdBeq_eq K _ _ haa]
          · simp only [haa, Bool.false_eq_true, ↓reduceIte] at h1
            exact iha a' cs mid h1 s
        simp only [den]
        rw [ea]
        exact ihb b' mid rest h _
    | skip =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.par a b) .skip = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | assign c e =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.par a b) (.assign c e) = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | store c v =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.par a b) (.store c v) = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | seq a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.par a b) (.seq a' b') = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s
    | ite e a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : cmdBeq K (.par a b) (.ite e a' b') = true
      · rw [cmdBeq_eq K _ _ hpq]
      · simp only [hpq, Bool.false_eq_true, ↓reduceIte] at h
        exact moveRec_sound K _ _ _ _ h s

def moveOKS (p q : Cmd K.G) (cs : List (List (Step Op))) : Bool :=
  raceFreeB K q && (moveRecS K p q cs).isSome

theorem moveS_sound {L : Wish K.G} {p q : Cmd K.G} {cs : List (List (Step Op))}
    (hb : BuiltL L p) (h : moveOKS K p q cs = true) : BuiltL L q := by
  simp only [moveOKS, Bool.and_eq_true] at h
  obtain ⟨h1, h2⟩ := h
  obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp h2
  have hden := moveRecS_sound K p q cs rest hr
  rw [builtL_iff] at hb ⊢
  refine ⟨raceFreeB_sound K q h1, fun s => ?_⟩
  rw [← hden s]
  exact hb.2 s

/-- LOCALITY: a part that did not change is passed without using any certificate. -/
theorem unchanged_free (p : Cmd K.G) (cs : List (List (Step Op))) : moveRecS K p p cs = some cs := by
  induction p generalizing cs with
  | skip => simp [moveRecS, cmdBeq_refl]
  | assign c e => simp [moveRecS, cmdBeq_refl]
  | store c v => simp [moveRecS, cmdBeq_refl]
  | ite e a b _ _ => simp [moveRecS, cmdBeq_refl]
  | seq a b iha ihb => simp [moveRecS, cmdBeq_refl, ihb]
  | par a b iha ihb => simp [moveRecS, cmdBeq_refl, ihb]

/-- LOCALITY: when only the right part of a sequence changes, only its certificates are used. -/
theorem seq_left_unchanged (a b b' : Cmd K.G) (cs : List (List (Step Op))) :
    moveRecS K (.seq a b) (.seq a b') cs = moveRecS K b b' cs := by
  simp [moveRecS, cmdBeq_refl]

/-- LOCALITY: when only the left part of a sequence changes, the right part uses none. -/
theorem seq_right_unchanged (a a' b : Cmd K.G) (cs : List (List (Step Op))) :
    moveRecS K (.seq a b) (.seq a' b) cs = moveRecS K a a' cs := by
  by_cases h : cmdBeq K a a' = true
  · rw [cmdBeq_eq K _ _ h]
    simp [moveRecS, cmdBeq_refl, unchanged_free]
  · simp only [moveRecS, h, Bool.false_eq_true, ↓reduceIte]
    cases moveRecS K a a' cs with
    | none => rfl
    | some r => simp [unchanged_free]

/-! ### 3. The object, and what it is to be valid -/

structure Object where
  wish : Wish K.G
  prog : Cmd K.G

def Object.valid (o : Object K) : Prop := BuiltL o.wish o.prog

def Object.move (o : Object K) (q : Cmd K.G) (cs : List (List (Step Op))) : Option (Object K) :=
  if moveOKS K o.prog q cs then some { o with prog := q } else none

theorem move_valid {o o' : Object K} {q : Cmd K.G} {cs : List (List (Step Op))}
    (hv : o.valid K) (h : o.move K q cs = some o') : o'.valid K := by
  unfold Object.move at h
  by_cases hc : moveOKS K o.prog q cs = true
  · simp only [hc, ↓reduceIte] at h
    injection h with h
    subst h
    exact moveS_sound K hv hc
  · simp [hc] at h

/-- Everything that can be reached is valid: a start that is valid, then moves that the checker accepts. -/
inductive Reach : Object K → Prop where
  | start {o : Object K} : o.valid K → Reach o
  | step {o o' : Object K} (q : Cmd K.G) (cs : List (List (Step Op))) : Reach o → o.move K q cs = some o' → Reach o'

theorem reach_valid {o : Object K} (h : Reach K o) : o.valid K := by
  induction h with
  | start hv => exact hv
  | step q cs _ hm ih => exact move_valid K ih hm

/-! ### 4. History: undo and redo give back the exact earlier object -/

structure Hist where
  past : List (Object K)
  now : Object K
  future : List (Object K)

def Hist.step (h : Hist K) (q : Cmd K.G) (cs : List (List (Step Op))) : Option (Hist K) :=
  match h.now.move K q cs with
  | none => none
  | some o' => some { past := h.now :: h.past, now := o', future := [] }

def Hist.undo (h : Hist K) : Hist K :=
  match h.past with
  | [] => h
  | o :: ps => { past := ps, now := o, future := h.now :: h.future }

def Hist.redo (h : Hist K) : Hist K :=
  match h.future with
  | [] => h
  | o :: fs => { past := h.now :: h.past, now := o, future := fs }

def Hist.valid (h : Hist K) : Prop :=
  h.now.valid K ∧ (∀ o ∈ h.past, o.valid K) ∧ (∀ o ∈ h.future, o.valid K)

theorem step_valid {h h' : Hist K} {q : Cmd K.G} {cs : List (List (Step Op))} (hv : h.valid K)
    (hs : h.step K q cs = some h') : h'.valid K := by
  unfold Hist.step at hs
  cases hm : h.now.move K q cs with
  | none => simp [hm] at hs
  | some o' =>
    simp only [hm] at hs
    injection hs with hs
    subst hs
    refine ⟨move_valid K hv.1 hm, ?_, by simp⟩
    intro o ho
    rcases List.mem_cons.mp ho with rfl | ho
    · exact hv.1
    · exact hv.2.1 o ho

theorem undo_valid {h : Hist K} (hv : h.valid K) : (h.undo K).valid K := by
  unfold Hist.undo
  cases hp : h.past with
  | nil => simpa [hp] using hv
  | cons o ps =>
    simp only
    refine ⟨hv.2.1 o (by simp [hp]), fun x hx => hv.2.1 x (by simp [hp, hx]), ?_⟩
    intro x hx
    rcases List.mem_cons.mp hx with rfl | hx
    · exact hv.1
    · exact hv.2.2 x hx

theorem redo_valid {h : Hist K} (hv : h.valid K) : (h.redo K).valid K := by
  unfold Hist.redo
  cases hf : h.future with
  | nil => simpa [hf] using hv
  | cons o fs =>
    simp only
    refine ⟨hv.2.2 o (by simp [hf]), ?_, fun x hx => hv.2.2 x (by simp [hf, hx])⟩
    intro x hx
    rcases List.mem_cons.mp hx with rfl | hx
    · exact hv.1
    · exact hv.2.1 x hx

/-- UNDO after a move gives back exactly the object before it (same program, same wish, same earlier history). -/
theorem undo_step {h h' : Hist K} {q : Cmd K.G} {cs : List (List (Step Op))}
    (hs : h.step K q cs = some h') : (h'.undo K).now = h.now ∧ (h'.undo K).past = h.past := by
  unfold Hist.step at hs
  cases hm : h.now.move K q cs with
  | none => simp [hm] at hs
  | some o' =>
    simp only [hm] at hs
    injection hs with hs
    subst hs
    simp [Hist.undo]

/-- REDO after that undo gives back exactly the moved object. -/
theorem redo_undo_step {h h' : Hist K} {q : Cmd K.G} {cs : List (List (Step Op))}
    (hs : h.step K q cs = some h') : (h'.undo K).redo K = h' := by
  unfold Hist.step at hs
  cases hm : h.now.move K q cs with
  | none => simp [hm] at hs
  | some o' =>
    simp only [hm] at hs
    injection hs with hs
    subst hs
    simp [Hist.undo, Hist.redo]

/-! ### 5. Fuel and an honest "can't" -/

/-- A proposer is anything at all: it looks at the object and the attempt number and proposes a program and derivations. -/
abbrev Proposer := Object K → Nat → Option (Cmd K.G × List (List (Step Op)))

inductive Verdict where
  | built (o : Object K)
  | noProposal
  | outOfFuel

/-- Try for at most `fuel` attempts.  A proposal the checker refuses costs one attempt and changes nothing. -/
def search (prop : Proposer K) (goal : Object K → Bool) : Nat → Object K → Verdict K
  | 0, o => if goal o then .built o else .outOfFuel
  | fuel + 1, o =>
    if goal o then .built o else
    match prop o fuel with
    | none => .noProposal
    | some (q, cs) =>
      match o.move K q cs with
      | none => search prop goal fuel o
      | some o' => search prop goal fuel o'

/-- WHATEVER THE PROPOSER DOES, a result of `built` is valid and meets the goal. -/
theorem search_built_valid (prop : Proposer K) (goal : Object K → Bool) :
    ∀ (fuel : Nat) (o o' : Object K), o.valid K → search K prop goal fuel o = .built o' →
      o'.valid K ∧ goal o' = true := by
  intro fuel
  induction fuel with
  | zero =>
    intro o o' hv h
    simp only [search] at h
    by_cases hg : goal o = true
    · simp only [hg, ↓reduceIte] at h
      injection h with h
      subst h
      exact ⟨hv, hg⟩
    · simp [hg] at h
  | succ n ih =>
    intro o o' hv h
    simp only [search] at h
    by_cases hg : goal o = true
    · simp only [hg, ↓reduceIte] at h
      injection h with h
      subst h
      exact ⟨hv, hg⟩
    · simp only [hg, Bool.false_eq_true, ↓reduceIte] at h
      cases hp : prop o n with
      | none => simp [hp] at h
      | some pr =>
        simp only [hp] at h
        cases hm : o.move K pr.1 pr.2 with
        | none => simp only [hm] at h; exact ih o o' hv h
        | some o2 => simp only [hm] at h; exact ih o2 o' (move_valid K hv hm) h

/-- The framework never says "built" for a wish that nothing can meet. -/
theorem no_built_when_impossible (o : Object K) (hv : o.valid K) (hi : Impossible o.wish) : False :=
  absurd hv (impossible_not_built hi o.prog)

/-! ### 6. A move works for ANY wish, so it also works inside a session with an outside world -/

theorem session_move {Wc : Nat → Prop} {Env : Outside.Assume K.G} {L : Wish K.G} {p p' : Cmd K.G}
    {r : Outside.Sess K.G} {n : Nat} {cs : List (List (Step Op))}
    (hs : Outside.BuiltS Wc Env L (.next p r) n) (h : moveOKS K p p' cs = true) :
    Outside.BuiltS Wc Env L (.next p' r) n := by
  cases hs with
  | next hA hB hL => exact Outside.BuiltS.next (moveS_sound K hA h) hB hL

theorem session_move_last {Wc : Nat → Prop} {Env : Outside.Assume K.G} {L : Wish K.G} {p p' : Cmd K.G}
    {n : Nat} {cs : List (List (Step Op))}
    (hs : Outside.BuiltS Wc Env L (.last p) n) (h : moveOKS K p p' cs = true) :
    Outside.BuiltS Wc Env L (.last p') n := by
  cases hs with
  | last hp => exact Outside.BuiltS.last (moveS_sound K hp h)

/-! ### 7. The result does not depend on which valid object, or which interleaving -/

theorem same_behavior {T : CC K.G} {p q : Cmd K.G} (hp : BuiltL (exactly T) p) (hq : BuiltL (exactly T) q) :
    ∀ s, den p s = den q s := by
  intro s
  rw [soundL hp s, soundL hq s]

theorem every_run_same {T : CC K.G} {p : Cmd K.G} (hp : BuiltL (exactly T) p) {s s' : Store K.G}
    (hr : Steps p s .skip s') : s' = T s :=
  runs_meet hp hr

end Obj3
