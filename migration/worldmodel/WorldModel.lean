/-
  WORLD MODEL v0  (checked by Lean 4.36.0 on 2026-11-21 - see note at the bottom)

  A tiny language, its exact meaning, and the "split the intent" rule.
  Everything here is plain Lean 4, no extra libraries.

  What Lean's checker will establish if this file compiles:
    1. `eval` is TOTAL: every program finishes (Lean refuses a definition that might not).
    2. `sound`: any program built by legal splits does EXACTLY what its contract says.
    3. `complete`: every program can be built that way (the legal moves lose nothing).
    4. `meaning_unique`: a program has only one meaning (same behavior = same numbers).
-/

namespace World

/-- Programs: two inputs, constants, add, multiply, less-than, if.  Numbers wrap at 256. -/
inductive Expr where
  | x : Expr
  | y : Expr
  | lit : Nat → Expr
  | add : Expr → Expr → Expr
  | mul : Expr → Expr → Expr
  | lt  : Expr → Expr → Expr
  | ite : Expr → Expr → Expr → Expr   -- ite c t e : if c is not 0 then t else e

/-- The exact meaning of a program.  Lean only accepts this if it always terminates. -/
def eval : Expr → Nat → Nat → Nat
  | .x, i, _ => i
  | .y, _, j => j
  | .lit n, _, _ => n % 256
  | .add a b, i, j => (eval a i j + eval b i j) % 256
  | .mul a b, i, j => (eval a i j * eval b i j) % 256
  | .lt a b, i, j => if eval a i j < eval b i j then 1 else 0
  | .ite c t e, i, j => if eval c i j = 0 then eval e i j else eval t i j

/-- A contract is the behavior a part must have: what it outputs for every input. -/
abbrev Contract := Nat → Nat → Nat

/--
  `Built T e` means: program `e` was made by LEGAL SPLITS of the contract `T`.
  Each constructor is one legal move.  Look at `add`: the two children are built from their
  OWN contracts `A` and `B` and never see each other.  The only link between them is the
  split rule `hT`, which is checked once, at the parent.
-/
inductive Built : Contract → Expr → Prop where
  | x   {T : Contract} (hT : ∀ i j, T i j = i) : Built T Expr.x
  | y   {T : Contract} (hT : ∀ i j, T i j = j) : Built T Expr.y
  | lit {T : Contract} (n : Nat) (hT : ∀ i j, T i j = n % 256) : Built T (Expr.lit n)
  | add {T A B : Contract} {ea eb : Expr}
      (hA : Built A ea) (hB : Built B eb)
      (hT : ∀ i j, T i j = (A i j + B i j) % 256) : Built T (Expr.add ea eb)
  | mul {T A B : Contract} {ea eb : Expr}
      (hA : Built A ea) (hB : Built B eb)
      (hT : ∀ i j, T i j = (A i j * B i j) % 256) : Built T (Expr.mul ea eb)
  | lt  {T A B : Contract} {ea eb : Expr}
      (hA : Built A ea) (hB : Built B eb)
      (hT : ∀ i j, T i j = if A i j < B i j then 1 else 0) : Built T (Expr.lt ea eb)
  | ite {T C A B : Contract} {ec ea eb : Expr}
      (hC : Built C ec) (hA : Built A ea) (hB : Built B eb)
      (hT : ∀ i j, T i j = if C i j = 0 then B i j else A i j) : Built T (Expr.ite ec ea eb)

/-- SOUNDNESS: whatever is built by legal splits does exactly what the contract says. -/
theorem sound {T : Contract} {e : Expr} (h : Built T e) : ∀ i j, eval e i j = T i j := by
  induction h with
  | x hT => intro i j; simp [eval, hT]
  | y hT => intro i j; simp [eval, hT]
  | lit n hT => intro i j; simp [eval, hT]
  | add hA hB hT ihA ihB => intro i j; simp [eval, ihA i j, ihB i j, hT i j]
  | mul hA hB hT ihA ihB => intro i j; simp [eval, ihA i j, ihB i j, hT i j]
  | lt hA hB hT ihA ihB => intro i j; simp [eval, ihA i j, ihB i j, hT i j]
  | ite hC hA hB hT ihC ihA ihB => intro i j; simp [eval, ihC i j, ihA i j, ihB i j, hT i j]

/-- COMPLETENESS: every program can be built by legal splits, from its own exact meaning. -/
theorem complete (e : Expr) : Built (eval e) e := by
  induction e with
  | x => exact Built.x (fun i j => rfl)
  | y => exact Built.y (fun i j => rfl)
  | lit n => exact Built.lit n (fun i j => rfl)
  | add a b iha ihb => exact Built.add iha ihb (fun i j => rfl)
  | mul a b iha ihb => exact Built.mul iha ihb (fun i j => rfl)
  | lt a b iha ihb => exact Built.lt iha ihb (fun i j => rfl)
  | ite c t e ihc iht ihe => exact Built.ite ihc iht ihe (fun i j => rfl)

/-- SAME BEHAVIOR, SAME NUMBERS: a program can only ever be built for one meaning. -/
theorem meaning_unique {T T' : Contract} {e : Expr}
    (h : Built T e) (h' : Built T' e) : ∀ i j, T i j = T' i j := by
  intro i j
  rw [← sound h i j, ← sound h' i j]

end World

/-
  CHECK RESULT (Lean 4.36.0, 2026-11-21): the file compiles with exit code 0, no errors, no warnings.
    #print axioms:  eval -> none,  complete -> none,  sound -> [propext],  meaning_unique -> [propext]
    (propext is a standard axiom built into Lean; no `sorry` anywhere.)
  Negative controls, both correctly REJECTED by Lean:
    - a false version of `sound` (claims eval e = T + 1)
    - `sound` with the add split rule broken (T = A * B instead of A + B)
  SCOPE: this proves the four statements for THIS tiny language only (no state, no loops, no I/O).
-/
