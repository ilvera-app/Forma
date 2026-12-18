/-
  WORLD MODEL v1  =  v0 + lists + ONE loop that always finishes

  What is new compared to v0:
    * Programs can read a list of inputs (`Env`) and build finite lists (`nil`, `cons`, `range`).
    * ONE loop: `fold l init body` goes through the finite list `l`, carrying one number.
      Inside the body, variable 0 is the number carried so far, variable 1 is the current list item,
      and the old variables are shifted by two.
    * The loop has a split rule like every other move: the body is built from its OWN contract and
      never sees the other parts; the parent checks once that the exact loop of the children equals
      the parent's contract.  No "loop invariant" has to be guessed.

  What Lean's checker will establish if this file compiles:
    1. `evalN` / `evalL` are TOTAL: every program finishes, loops included
       (Lean refuses the definition otherwise: a loop can only go through a finite list).
    2. `soundN` / `soundL`: anything built by legal splits does EXACTLY what its contract says.
    3. `completeN` / `completeL`: every program can be built that way (the moves lose nothing).
    4. `meaning_uniqueN` / `meaning_uniqueL`: a program has only one meaning.

  CHECKED by Lean 4.36.0 on 2026-11-22: exit code 0, no errors, no warnings, no `sorry`.
  #print axioms: only Lean's standard ones (propext, Quot.sound); none for completeN / completeL.
  Six negative controls, all correctly REJECTED by Lean:
    - a false `soundN` (claims the result is T + 1)
    - the loop rule with carried number and item swapped
    - the loop rule going through the list from the wrong end (foldr)
    - an evaluator whose loop calls itself forever (Lean: "fail to show termination")
    - a wrong sanity example (sum of 0..4 claimed to be 11)
    - the `range` rule broken (mod 255 instead of mod 256)

  SCOPE (what this does NOT cover yet):
    - The loop carries ONE number and goes through a FINITE list.  A loop that carries a list,
      or several values, is not in yet.
    - No shared data, no parallel parts, no outside world.
    - Soundness/completeness here are about the exact meaning of the language, not about how
      fast or how well a learned proposer finds splits.
-/

namespace World1

/-- The variables a program can read.  Variable `k` is the `k`-th number in the list (0 if missing). -/
abbrev Env := List Nat

mutual
  /-- Programs that give a number. Numbers wrap at 256 (like v0). -/
  inductive NumE where
    | var  : Nat → NumE
    | lit  : Nat → NumE
    | add  : NumE → NumE → NumE
    | mul  : NumE → NumE → NumE
    | lt   : NumE → NumE → NumE
    | ite  : NumE → NumE → NumE → NumE
    /-- `fold l init body`: start with `init`; for each item of `l`, the new carried number is
        `body` evaluated with (carried number, item, old variables...). -/
    | fold : ListE → NumE → NumE → NumE
  /-- Programs that give a finite list of numbers. -/
  inductive ListE where
    | nil   : ListE
    | cons  : NumE → ListE → ListE
    /-- `range n` = [0, 1, ..., (n mod 256) - 1]: always finite, at most 255 items. -/
    | range : NumE → ListE
end

mutual
  /-- Exact meaning of a number program.  Lean only accepts this if it always terminates. -/
  def evalN : NumE → Env → Nat
    | .var k, env => env.getD k 0
    | .lit n, _ => n % 256
    | .add a b, env => (evalN a env + evalN b env) % 256
    | .mul a b, env => (evalN a env * evalN b env) % 256
    | .lt a b, env => if evalN a env < evalN b env then 1 else 0
    | .ite c t e, env => if evalN c env = 0 then evalN e env else evalN t env
    | .fold l i b, env =>
        (evalL l env).foldl (fun acc el => evalN b (acc :: el :: env)) (evalN i env)
  /-- Exact meaning of a list program. -/
  def evalL : ListE → Env → List Nat
    | .nil, _ => []
    | .cons h t, env => evalN h env :: evalL t env
    | .range n, env => List.range (evalN n env % 256)
end

/-- A contract is the behavior a part must have: what it gives for every setting of the variables. -/
abbrev NC := Env → Nat
abbrev LC := Env → List Nat

mutual
  /-- `BuiltN T e`: number program `e` was made by LEGAL SPLITS of the contract `T`. -/
  inductive BuiltN : NC → NumE → Prop where
    | var {T : NC} (k : Nat) (hT : ∀ env, T env = env.getD k 0) : BuiltN T (NumE.var k)
    | lit {T : NC} (n : Nat) (hT : ∀ env, T env = n % 256) : BuiltN T (NumE.lit n)
    | add {T A B : NC} {ea eb : NumE}
        (hA : BuiltN A ea) (hB : BuiltN B eb)
        (hT : ∀ env, T env = (A env + B env) % 256) : BuiltN T (NumE.add ea eb)
    | mul {T A B : NC} {ea eb : NumE}
        (hA : BuiltN A ea) (hB : BuiltN B eb)
        (hT : ∀ env, T env = (A env * B env) % 256) : BuiltN T (NumE.mul ea eb)
    | lt  {T A B : NC} {ea eb : NumE}
        (hA : BuiltN A ea) (hB : BuiltN B eb)
        (hT : ∀ env, T env = if A env < B env then 1 else 0) : BuiltN T (NumE.lt ea eb)
    | ite {T C A B : NC} {ec ea eb : NumE}
        (hC : BuiltN C ec) (hA : BuiltN A ea) (hB : BuiltN B eb)
        (hT : ∀ env, T env = if C env = 0 then B env else A env) :
        BuiltN T (NumE.ite ec ea eb)
    /-- THE LOOP SPLIT.  The list, the start value and the body are each built from their own
        contract.  The body's contract `Tb` is about (carried, item, old variables...). -/
    | fold {T Ti Tb : NC} {Tl : LC} {l : ListE} {i b : NumE}
        (hl : BuiltL Tl l) (hi : BuiltN Ti i) (hb : BuiltN Tb b)
        (hT : ∀ env, T env = (Tl env).foldl (fun acc el => Tb (acc :: el :: env)) (Ti env)) :
        BuiltN T (NumE.fold l i b)
  /-- `BuiltL T e`: list program `e` was made by LEGAL SPLITS of the list contract `T`. -/
  inductive BuiltL : LC → ListE → Prop where
    | nil {T : LC} (hT : ∀ env, T env = []) : BuiltL T ListE.nil
    | cons {T : LC} {H : NC} {R : LC} {h : NumE} {t : ListE}
        (hH : BuiltN H h) (hR : BuiltL R t)
        (hT : ∀ env, T env = H env :: R env) : BuiltL T (ListE.cons h t)
    | range {T : LC} {N : NC} {n : NumE}
        (hN : BuiltN N n) (hT : ∀ env, T env = List.range (N env % 256)) :
        BuiltL T (ListE.range n)
end

mutual
  /-- SOUNDNESS (numbers): whatever is built by legal splits does exactly what the contract says. -/
  theorem soundN : ∀ {T : NC} {e : NumE}, BuiltN T e → ∀ env, evalN e env = T env
    | _, _, .var k hT, env => by simp [evalN, hT env]
    | _, _, .lit n hT, env => by simp [evalN, hT env]
    | _, _, .add hA hB hT, env => by simp [evalN, soundN hA env, soundN hB env, hT env]
    | _, _, .mul hA hB hT, env => by simp [evalN, soundN hA env, soundN hB env, hT env]
    | _, _, .lt hA hB hT, env => by simp [evalN, soundN hA env, soundN hB env, hT env]
    | _, _, .ite hC hA hB hT, env => by
        simp [evalN, soundN hC env, soundN hA env, soundN hB env, hT env]
    | _, _, @BuiltN.fold T Ti Tb Tl l i b hl hi hb hT, env => by
        have h1 : evalL l env = Tl env := soundL hl env
        have h2 : evalN i env = Ti env := soundN hi env
        have h3 : (fun acc el => evalN b (acc :: el :: env))
                    = (fun acc el => Tb (acc :: el :: env)) := by
          funext acc el
          exact soundN hb _
        simp only [evalN]
        rw [h1, h2, h3, hT env]
  /-- SOUNDNESS (lists). -/
  theorem soundL : ∀ {T : LC} {e : ListE}, BuiltL T e → ∀ env, evalL e env = T env
    | _, _, .nil hT, env => by simp [evalL, hT env]
    | _, _, .cons hH hR hT, env => by simp [evalL, soundN hH env, soundL hR env, hT env]
    | _, _, .range hN hT, env => by simp [evalL, soundN hN env, hT env]
end

mutual
  /-- COMPLETENESS (numbers): every program can be built by legal splits, from its own meaning. -/
  theorem completeN : ∀ e : NumE, BuiltN (evalN e) e
    | .var k => BuiltN.var k (fun _ => rfl)
    | .lit n => BuiltN.lit n (fun _ => rfl)
    | .add a b => BuiltN.add (completeN a) (completeN b) (fun _ => rfl)
    | .mul a b => BuiltN.mul (completeN a) (completeN b) (fun _ => rfl)
    | .lt a b => BuiltN.lt (completeN a) (completeN b) (fun _ => rfl)
    | .ite c t e => BuiltN.ite (completeN c) (completeN t) (completeN e) (fun _ => rfl)
    | .fold l i b =>
        BuiltN.fold (completeL l) (completeN i) (completeN b) (fun _ => rfl)
  /-- COMPLETENESS (lists). -/
  theorem completeL : ∀ e : ListE, BuiltL (evalL e) e
    | .nil => BuiltL.nil (fun _ => rfl)
    | .cons h t => BuiltL.cons (completeN h) (completeL t) (fun _ => rfl)
    | .range n => BuiltL.range (completeN n) (fun _ => rfl)
end

/-- SAME BEHAVIOR, SAME NUMBERS (numbers): a program can only ever be built for one meaning. -/
theorem meaning_uniqueN {T T' : NC} {e : NumE}
    (h : BuiltN T e) (h' : BuiltN T' e) : ∀ env, T env = T' env := by
  intro env
  rw [← soundN h env, ← soundN h' env]

/-- SAME BEHAVIOR, SAME NUMBERS (lists). -/
theorem meaning_uniqueL {T T' : LC} {e : ListE}
    (h : BuiltL T e) (h' : BuiltL T' e) : ∀ env, T env = T' env := by
  intro env
  rw [← soundL h env, ← soundL h' env]

/-! ### Sanity checks: the loop really computes what we expect -/

/-- sum of 0+1+2+3 = 6 -/
example : evalN (.fold (.range (.lit 4)) (.lit 0) (.add (.var 0) (.var 1))) [] = 6 := by decide

/-- the same loop, but the length comes from the input: sum of 0..4 = 10 -/
example : evalN (.fold (.range (.var 0)) (.lit 0) (.add (.var 0) (.var 1))) [5] = 10 := by decide

/-- an empty list gives back the start value -/
example : evalN (.fold .nil (.lit 7) (.mul (.var 0) (.lit 3))) [] = 7 := by decide

/-- order matters (carried*2 + item over [1,0,1] gives 5), so this is a real left-to-right loop -/
example : evalN
    (.fold (.cons (.lit 1) (.cons (.lit 0) (.cons (.lit 1) .nil))) (.lit 0)
      (.add (.mul (.var 0) (.lit 2)) (.var 1))) [] = 5 := by decide

end World1
