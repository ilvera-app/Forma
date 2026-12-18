import Bridge
import Outside
open Kernel World2 Loose M8 Bridge

deriving instance DecidableEq for World2.Ex
deriving instance DecidableEq for World2.Cmd

/-! THE ONE OBJECT.  What the AI edits, and every way it may edit it, in one place.
    * the object is a program tree together with the wish it must meet;
    * it can only change by a move that a RUNNING check accepts (Bridge.moveOK2);
    * a move keeps the object valid for ANY wish (so it works with loose wishes, slot drafts, and sessions with a world);
    * history (undo/redo), fuel and an honest "can't" belong to the framework, not to the proposer. -/
namespace Obj

/-! ### 1. A wish the checker can decide:  "cell k ends equal to this term"  and  "nothing else changes" -/

inductive WAtom where
  | eqT : Nat → T → WAtom
  | frame : List Nat → WAtom

def WAtom.holds (s s' : Store) : WAtom → Prop
  | .eqT k t => s' k = eval I s t
  | .frame K => ∀ k, k ∉ K → s' k = s k

abbrev WishD := List WAtom

def holdsD (w : WishD) : Wish := fun s s' => ∀ a ∈ w, WAtom.holds s s' a

def atomOK (p : Cmd) (certs : List (Nat × List (Step Op))) : WAtom → Bool
  | .eqT k t => check (sym p init k) t (certFor certs k)
  | .frame K => (wr p).all (fun k => K.contains k)

def wishOK (w : WishD) (p : Cmd) (certs : List (Nat × List (Step Op))) : Bool :=
  w.all (atomOK p certs)

theorem wishOK_sound {w : WishD} {p : Cmd} {certs : List (Nat × List (Step Op))}
    (h : wishOK w p certs = true) : ∀ s, holdsD w s (den p s) := by
  intro s a ha
  have h1 := (List.all_eq_true.mp h) a ha
  cases a with
  | eqT k t =>
    simp only [atomOK] at h1
    have := check_sound _ _ _ h1 s
    rw [sym_sound s p init k, eval_init] at this
    exact this
  | frame K =>
    simp only [atomOK] at h1
    intro k hk
    apply frame p s k
    intro hw
    have := (List.all_eq_true.mp h1) k hw
    exact hk (List.contains_iff_mem.mp this)

/-- A program is VALID for a decidable wish when it is race-free and the kernel proves it meets the wish. -/
def validD (w : WishD) (p : Cmd) (certs : List (Nat × List (Step Op))) : Bool :=
  raceFreeB p && wishOK w p certs

theorem validD_sound {w : WishD} {p : Cmd} {certs : List (Nat × List (Step Op))}
    (h : validD w p certs = true) : BuiltL (holdsD w) p := by
  simp only [validD, Bool.and_eq_true] at h
  rw [builtL_iff]
  exact ⟨raceFreeB_sound p h.1, wishOK_sound h.2⟩

/-- Building from a wish, decided inside: "cell 2 ends as the larger of cells 0 and 1, nothing else changes". -/
def maxWish : WishD := [.eqT 2 (tite (tlt (tv 0) (tv 1)) (tv 1) (tv 0)), .frame [2]]
def maxProg : Cmd := .ite (.lt (.cell 0) (.cell 1)) (.assign 2 (.cell 1)) (.assign 2 (.cell 0))
example : validD maxWish maxProg [] = true := by decide
example : BuiltL (holdsD maxWish) maxProg := validD_sound (certs := []) (by decide)
-- a wrong program is refused
def wrongProg : Cmd := .ite (.lt (.cell 0) (.cell 1)) (.assign 2 (.cell 0)) (.assign 2 (.cell 1))
example : validD maxWish wrongProg [] = false := by decide
-- a program that also changes another cell is refused by the "nothing else changes" part
def sideEffect : Cmd := .seq maxProg (.assign 7 (.lit 1))
example : validD maxWish sideEffect [] = false := by decide

/-! ### 2. Moves that touch only what changed -/

def moveRecS : Cmd → Cmd → List Cert → Option (List Cert)
  | .seq a b, .seq a' b', cs =>
      (if a = a' then some cs else moveRecS a a' cs).bind (moveRecS b b')
  | .par a b, .par a' b', cs =>
      (if a = a' then some cs else moveRecS a a' cs).bind (moveRecS b b')
  | p, q, cs => if p = q then some cs else moveRec p q cs

theorem moveRecS_sound : ∀ (p q : Cmd) (cs rest : List Cert), moveRecS p q cs = some rest →
    ∀ s, den p s = den q s := by
  intro p
  induction p with
  | skip =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : (Cmd.skip = q)
    · rw [← hpq]
    · simp only [hpq, if_false] at h
      exact moveRec_sound _ _ _ _ h s
  | assign c e =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : (Cmd.assign c e = q)
    · rw [← hpq]
    · simp only [hpq, if_false] at h
      exact moveRec_sound _ _ _ _ h s
  | store c v =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : (Cmd.store c v = q)
    · rw [← hpq]
    · simp only [hpq, if_false] at h
      exact moveRec_sound _ _ _ _ h s
  | ite e a b iha ihb =>
    intro q cs rest h s
    simp only [moveRecS] at h
    by_cases hpq : (Cmd.ite e a b = q)
    · rw [← hpq]
    · simp only [hpq, if_false] at h
      exact moveRec_sound _ _ _ _ h s
  | seq a b iha ihb =>
    intro q cs rest h s
    cases q with
    | seq a' b' =>
      simp only [moveRecS] at h
      cases h1 : (if a = a' then some cs else moveRecS a a' cs) with
      | none => simp [h1] at h
      | some mid =>
        simp only [h1, Option.bind_some] at h
        have ea : den a s = den a' s := by
          by_cases haa : a = a'
          · rw [haa]
          · simp only [haa, if_false] at h1
            exact iha a' cs mid h1 s
        simp only [den]
        rw [ea]
        exact ihb b' mid rest h _
    | skip =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.seq a b = Cmd.skip)
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | assign c e =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.seq a b = Cmd.assign c e)
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | store c v =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.seq a b = Cmd.store c v)
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | par a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.seq a b = Cmd.par a' b')
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | ite e a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.seq a b = Cmd.ite e a' b')
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
  | par a b iha ihb =>
    intro q cs rest h s
    cases q with
    | par a' b' =>
      simp only [moveRecS] at h
      cases h1 : (if a = a' then some cs else moveRecS a a' cs) with
      | none => simp [h1] at h
      | some mid =>
        simp only [h1, Option.bind_some] at h
        have ea : den a s = den a' s := by
          by_cases haa : a = a'
          · rw [haa]
          · simp only [haa, if_false] at h1
            exact iha a' cs mid h1 s
        simp only [den]
        rw [ea]
        exact ihb b' mid rest h _
    | skip =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.par a b = Cmd.skip)
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | assign c e =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.par a b = Cmd.assign c e)
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | store c v =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.par a b = Cmd.store c v)
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | seq a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.par a b = Cmd.seq a' b')
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s
    | ite e a' b' =>
      simp only [moveRecS] at h
      by_cases hpq : (Cmd.par a b = Cmd.ite e a' b')
      · rw [hpq]
      · simp only [hpq, if_false] at h
        exact moveRec_sound _ _ _ _ h s

def moveOKS (p q : Cmd) (cs : List Cert) : Bool :=
  raceFreeB q && (moveRecS p q cs).isSome

theorem moveS_sound {L : Wish} {p q : Cmd} {cs : List Cert}
    (hb : BuiltL L p) (h : moveOKS p q cs = true) : BuiltL L q := by
  simp only [moveOKS, Bool.and_eq_true] at h
  obtain ⟨h1, h2⟩ := h
  obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp h2
  have hden := moveRecS_sound p q cs rest hr
  rw [builtL_iff] at hb ⊢
  refine ⟨raceFreeB_sound q h1, fun s => ?_⟩
  rw [← hden s]
  exact hb.2 s

/-- LOCALITY: a part that did not change is passed without using any certificate. -/
theorem unchanged_free (p : Cmd) (cs : List Cert) : moveRecS p p cs = some cs := by
  induction p generalizing cs with
  | skip => simp [moveRecS]
  | assign c e => simp [moveRecS]
  | store c v => simp [moveRecS]
  | ite e a b _ _ => simp [moveRecS]
  | seq a b iha ihb => simp [moveRecS, ihb]
  | par a b iha ihb => simp [moveRecS, ihb]

/-- LOCALITY: when only the right part of a sequence changes, only its certificates are used. -/
theorem seq_left_unchanged (a b b' : Cmd) (cs : List Cert) :
    moveRecS (.seq a b) (.seq a b') cs = moveRecS b b' cs := by
  simp [moveRecS]

/-- LOCALITY: when only the left part of a sequence changes, the right part uses none. -/
theorem seq_right_unchanged (a a' b : Cmd) (cs : List Cert) :
    moveRecS (.seq a b) (.seq a' b) cs = moveRecS a a' cs := by
  by_cases h : a = a'
  · subst h; simp [moveRecS, unchanged_free]
  · simp only [moveRecS, h, if_false]
    cases moveRecS a a' cs with
    | none => rfl
    | some r => simp [unchanged_free]

/-! ### 3. The object, and what it is to be valid -/

structure Object where
  wish : Wish
  prog : Cmd

def Object.valid (o : Object) : Prop := BuiltL o.wish o.prog

def Object.move (o : Object) (q : Cmd) (cs : List Cert) : Option Object :=
  if moveOKS o.prog q cs then some { o with prog := q } else none

theorem move_valid {o o' : Object} {q : Cmd} {cs : List Cert}
    (hv : o.valid) (h : o.move q cs = some o') : o'.valid := by
  unfold Object.move at h
  by_cases hc : moveOKS o.prog q cs = true
  · simp only [hc, if_true] at h
    injection h with h
    subst h
    exact moveS_sound hv hc
  · simp [hc] at h

/-- Everything that can be reached is valid: a start that is valid, then moves that the checker accepts. -/
inductive Reach : Object → Prop where
  | start {o : Object} : o.valid → Reach o
  | step {o o' : Object} (q : Cmd) (cs : List Cert) : Reach o → o.move q cs = some o' → Reach o'

theorem reach_valid {o : Object} (h : Reach o) : o.valid := by
  induction h with
  | start hv => exact hv
  | step q cs _ hm ih => exact move_valid ih hm

/-! ### 4. History: undo and redo give back the exact earlier object -/

structure Hist where
  past : List Object
  now : Object
  future : List Object

def Hist.step (h : Hist) (q : Cmd) (cs : List Cert) : Option Hist :=
  match h.now.move q cs with
  | none => none
  | some o' => some { past := h.now :: h.past, now := o', future := [] }

def Hist.undo (h : Hist) : Hist :=
  match h.past with
  | [] => h
  | o :: ps => { past := ps, now := o, future := h.now :: h.future }

def Hist.redo (h : Hist) : Hist :=
  match h.future with
  | [] => h
  | o :: fs => { past := h.now :: h.past, now := o, future := fs }

def Hist.valid (h : Hist) : Prop :=
  h.now.valid ∧ (∀ o ∈ h.past, o.valid) ∧ (∀ o ∈ h.future, o.valid)

theorem step_valid {h h' : Hist} {q : Cmd} {cs : List Cert} (hv : h.valid) (hs : h.step q cs = some h') :
    h'.valid := by
  unfold Hist.step at hs
  cases hm : h.now.move q cs with
  | none => simp [hm] at hs
  | some o' =>
    simp only [hm] at hs
    injection hs with hs
    subst hs
    refine ⟨move_valid hv.1 hm, ?_, by simp⟩
    intro o ho
    rcases List.mem_cons.mp ho with rfl | ho
    · exact hv.1
    · exact hv.2.1 o ho

theorem undo_valid {h : Hist} (hv : h.valid) : h.undo.valid := by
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

theorem redo_valid {h : Hist} (hv : h.valid) : h.redo.valid := by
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
theorem undo_step {h h' : Hist} {q : Cmd} {cs : List Cert} (hs : h.step q cs = some h') :
    h'.undo.now = h.now ∧ h'.undo.past = h.past := by
  unfold Hist.step at hs
  cases hm : h.now.move q cs with
  | none => simp [hm] at hs
  | some o' =>
    simp only [hm] at hs
    injection hs with hs
    subst hs
    simp [Hist.undo]

/-- REDO after that undo gives back exactly the moved object. -/
theorem redo_undo_step {h h' : Hist} {q : Cmd} {cs : List Cert} (hs : h.step q cs = some h') :
    h'.undo.redo = h' := by
  unfold Hist.step at hs
  cases hm : h.now.move q cs with
  | none => simp [hm] at hs
  | some o' =>
    simp only [hm] at hs
    injection hs with hs
    subst hs
    simp [Hist.undo, Hist.redo]

/-! ### 5. Fuel and an honest "can't" -/

/-- A proposer is anything at all: it looks at the object and the attempt number and proposes a program and derivations. -/
abbrev Proposer := Object → Nat → Option (Cmd × List Cert)

inductive Verdict where
  | built (o : Object)
  | noProposal
  | outOfFuel

/-- Try for at most `fuel` attempts.  A proposal the checker refuses costs one attempt and changes nothing. -/
def search (prop : Proposer) (goal : Object → Bool) : Nat → Object → Verdict
  | 0, o => if goal o then .built o else .outOfFuel
  | fuel + 1, o =>
    if goal o then .built o else
    match prop o fuel with
    | none => .noProposal
    | some (q, cs) =>
      match o.move q cs with
      | none => search prop goal fuel o
      | some o' => search prop goal fuel o'

/-- WHATEVER THE PROPOSER DOES, a result of `built` is valid and meets the goal. -/
theorem search_built_valid (prop : Proposer) (goal : Object → Bool) :
    ∀ (fuel : Nat) (o o' : Object), o.valid → search prop goal fuel o = .built o' → o'.valid ∧ goal o' = true := by
  intro fuel
  induction fuel with
  | zero =>
    intro o o' hv h
    simp only [search] at h
    by_cases hg : goal o = true
    · simp only [hg, if_true] at h
      injection h with h
      subst h
      exact ⟨hv, hg⟩
    · simp [hg] at h
  | succ n ih =>
    intro o o' hv h
    simp only [search] at h
    by_cases hg : goal o = true
    · simp only [hg, if_true] at h
      injection h with h
      subst h
      exact ⟨hv, hg⟩
    · simp only [hg] at h
      simp only [Bool.not_eq_true] at hg
      simp only [hg, Bool.false_eq_true, if_false] at h
      cases hp : prop o n with
      | none => simp [hp] at h
      | some pr =>
        simp only [hp] at h
        cases hm : o.move pr.1 pr.2 with
        | none => simp only [hm] at h; exact ih o o' hv h
        | some o2 => simp only [hm] at h; exact ih o2 o' (move_valid hv hm) h

/-- The framework never says "built" for a wish that nothing can meet. -/
theorem no_built_when_impossible (prop : Proposer) (goal : Object → Bool) (o o' : Object) (fuel : Nat)
    (hv : o.valid) (hi : Impossible o.wish) (h : search prop goal fuel o = .built o') : False := by
  exact absurd hv (impossible_not_built hi o.prog)

/-! ### 6. A move works for ANY wish, so it also works inside a session with an outside world -/

theorem session_move {Wc : Nat → Prop} {Env : Outside.Assume} {L : Wish} {p p' : Cmd} {r : Outside.Sess} {n : Nat}
    {cs : List Cert} (hs : Outside.BuiltS Wc Env L (.next p r) n) (h : moveOKS p p' cs = true) :
    Outside.BuiltS Wc Env L (.next p' r) n := by
  cases hs with
  | next hA hB hL => exact Outside.BuiltS.next (moveS_sound hA h) hB hL

theorem session_move_last {Wc : Nat → Prop} {Env : Outside.Assume} {L : Wish} {p p' : Cmd} {n : Nat}
    {cs : List Cert} (hs : Outside.BuiltS Wc Env L (.last p) n) (h : moveOKS p p' cs = true) :
    Outside.BuiltS Wc Env L (.last p') n := by
  cases hs with
  | last hp => exact Outside.BuiltS.last (moveS_sound hp h)

/-! ### 7. The result does not depend on which valid object, or which interleaving -/

theorem same_behavior {T : CC} {p q : Cmd} (hp : BuiltL (exactly T) p) (hq : BuiltL (exactly T) q) :
    ∀ s, den p s = den q s := by
  intro s
  rw [soundL hp s, soundL hq s]

theorem every_run_same {T : CC} {p : Cmd} (hp : BuiltL (exactly T) p) {s s' : Store}
    (hr : Steps p s .skip s') : s' = T s :=
  runs_meet hp hr

end Obj
