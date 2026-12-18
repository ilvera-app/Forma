import Obj
open Kernel World2 Loose M8 Bridge Obj

/-! SPEED OF A MOVE ON A BIG PROGRAM when only ONE part changed.
    Program = N assignments in a row.  Change the middle one (swap the sides of an addition), one derivation. -/

def say (m : String) : IO Unit := do
  let o ← IO.getStdout
  o.putStrLn m
  o.flush

def comm01 : Step Op := ⟨0, true, [tv 0, tv 1], []⟩

def mkProg : Nat → Nat → Bool → Cmd
  | 0, _, _ => .skip
  | n + 1, i, swap =>
    let e : Ex := if swap && n == 0 then .add (.cell 1) (.cell 0) else .add (.cell 0) (.cell 1)
    .seq (.assign (10 + n) e) (mkProg n (i + 1) swap)

-- changed one is the LAST in the chain (index n=0 deepest): worst case for walking; also test a middle one
def mkProgAt : Nat → Nat → Bool → Cmd
  | 0, _, _ => .skip
  | n + 1, at_, swap =>
    let e : Ex := if swap && n == at_ then .add (.cell 1) (.cell 0) else .add (.cell 0) (.cell 1)
    .seq (.assign (10 + n) e) (mkProgAt n at_ swap)

def timeIt {α} (f : Unit → α) : IO (α × Float) := do
  let t0 ← IO.monoNanosNow
  let r ← IO.lazyPure f
  let t1 ← IO.monoNanosNow
  pure (r, (t1 - t0).toFloat / 1.0e6)

def main : IO Unit := do
  for n in [100, 1000, 10000, 100000] do
    let p := mkProgAt n (n / 2) false
    let q := mkProgAt n (n / 2) true
    let reps := if n ≥ 100000 then 3 else 20
    -- forces both programs to exist before timing
    let _ ← IO.lazyPure (fun _ => (p == p, q == q))
    -- (a) locality-aware move check: unchanged parts cost nothing, one certificate
    let (ra, ta) ← timeIt (fun _ => Id.run do
      let mut ok := true
      for _ in [0:reps] do
        ok := ok && moveOKS p q [[comm01]]
      pure ok)
    -- (b) check every part (needs one certificate per assignment, most of them empty)
    let allCerts : List Cert := (List.range n).map (fun i => if i == (n - 1 - n / 2) then [comm01] else [])
    let (rb, tb) ← timeIt (fun _ => Id.run do
      let mut ok := true
      for _ in [0:reps] do
        ok := ok && moveOK2 p q allCerts
      pure ok)
    say s!"N={n} assignments, one changed: locality-aware {ta / reps.toFloat} ms (ok {ra});  every-part {tb / reps.toFloat} ms (ok {rb})"
  -- a wish checked inside, many small ones
  let (rw, tw) ← timeIt (fun _ => Id.run do
    let mut ok := true
    for i in [0:100000] do
      ok := ok && validD [WAtom.eqT 2 (tite (tlt (tv 0) (tv 1)) (tv 1) (tv 0)), WAtom.frame [2, i]] maxProg []
    pure ok)
  say s!"validD (wish decided inside): 100000 checks in {tw} ms ({tw * 1000000.0 / 100000.0 / 1000.0} us each) ok {rw}"
