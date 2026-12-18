import InstPlanD
open Kernel World3 TmLang Bridge3 Obj3 Loose M8 Inst8 DPlan3 DPlan3.PlanD

/-! SPEED OF ZOOM.  A balanced plan with 2^d parts (all independent, all still holes), the first full check, then
    ONE zoom-in at the far end, ONE zoom-out, and a full re-check for comparison. -/

def timeIt {α} (f : Unit → α) : IO (α × Float) := do
  let t0 ← IO.monoNanosNow
  let r ← IO.lazyPure f
  let t1 ← IO.monoNanosNow
  pure (r, (t1 - t0).toFloat / 1.0e6)

abbrev WA := WAtom M8.Op
abbrev P := PlanD m8

/-- A part's wish: its own atom, and the frame for the one cell it writes. -/
def leafW (i : Nat) : List WA := [.eqT (2 * i) (tv (2 * i + 1)), .frame [2 * i]]

/-- Wish of a subtree: all the "cell = term" atoms, and ONE frame for all the cells written. -/
def eqs : List WA → List WA := fun w => w.filter (fun a => match a with | .eqT .. => true | _ => false)
def cells : List WA → List Nat := fun w => w.foldr (fun a acc => match a with | .frame ks => ks ++ acc | _ => acc) []
def join (a b : List WA) : List WA := eqs a ++ eqs b ++ [.frame (cells a ++ cells b)]

/-- Balanced tree over leaves lo..lo+n-1 (n a power of two), every part a hole. -/
def build : Nat → Nat → P
  | 0, lo => .hole (leafW lo) [2 * lo + 1] [2 * lo]
  | d + 1, lo =>
    let n := 2 ^ d
    let l := build d lo
    let r := build d (lo + n)
    .par (join l.wishD r.wishD) l.wishD r.wishD l r []

def path (d : Nat) : List Bool := List.replicate d true

/-- Build the whole tree from ONE hole by local refinements; only the time inside `refine` is counted. -/
partial def growIO (o : OkPlan m8) (path : List Bool) (d lo : Nat) (acc : IO.Ref Float) (cnt : IO.Ref Nat) : IO (OkPlan m8) := do
  match d with
  | 0 => pure o
  | d' + 1 =>
    let n := 2 ^ d'
    let l := build d' lo
    let r := build d' (lo + n)
    let node : P := .par (join l.wishD r.wishD) l.wishD r.wishD (.hole l.wishD l.rdD l.wrD) (.hole r.wishD r.rdD r.wrD) []
    let _ ← IO.lazyPure (fun _ => (node.wishD.length, node.rdD.length, node.wrD.length))
    let t0 ← IO.monoNanosNow
    let res ← IO.lazyPure (fun _ => o.refine path node)
    let _ ← IO.lazyPure (fun _ => res.isSome)
    let t1 ← IO.monoNanosNow
    acc.modify (· + (t1 - t0).toFloat / 1.0e6)
    cnt.modify (· + 1)
    match res with
    | none => pure o
    | some o' =>
      let o'' ← growIO o' (path ++ [false]) d' lo acc cnt
      growIO o'' (path ++ [true]) d' (lo + n) acc cnt

def main : IO Unit := do
  let o ← IO.getStdout
  for d in [4, 6, 8, 10] do
    let n := 2 ^ d
    let p := build d 0
    let _ ← IO.lazyPure (fun _ => p.okD)
    let (ok, tFull) ← timeIt (fun _ => p.okD)
    let c : Cmd G8 := .assign (2 * (n - 1)) (tv (2 * (n - 1) + 1))
    let reps := 2000
    let (ok2, tIn) ← timeIt (fun _ => Id.run do
      let mut b := true
      for _ in [0:reps] do
        b := b && (zoomInD p (path d) c []).isSome
      pure b)
    let q := (zoomInD p (path d) c []).getD p
    let (ok3, tOut) ← timeIt (fun _ => Id.run do
      let mut b := true
      for _ in [0:reps] do
        b := b && (zoomOutD q (path d)).isSome
      pure b)
    let top := build d 0
    let acc ← IO.mkRef (0.0 : Float)
    let cnt ← IO.mkRef (0 : Nat)
    let root : OkPlan m8 := OkPlan.start top.wishD top.rdD top.wrD
    let g ← growIO root [] d 0 acc cnt
    let tb ← acc.get
    let nr ← cnt.get
    o.putStrLn s!"  built from one hole by {nr} local refinements: {tb} ms total, {tb / nr.toFloat * 1000.0} us each on average"
    o.putStrLn s!"parts {n}: full check {tFull} ms ok={ok} | zoom-in {tIn / reps.toFloat * 1000.0} us ok={ok2} | zoom-out {tOut / reps.toFloat * 1000.0} us ok={ok3}"
    o.flush
