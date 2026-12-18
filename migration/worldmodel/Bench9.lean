import InstPlanD
import DPlanFast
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


def vmHWM : IO String := do
  let t ← IO.FS.readFile "/proc/self/status"
  let ls := t.splitOn "\n"
  pure ((ls.filter (fun l => l.startsWith "VmHWM")).headD "")

def main (args : List String) : IO Unit := do
  let o ← IO.getStdout
  let ds := [args.head!.toNat!]
  let reps := args.getD 1 "2000" |>.toNat!
  for d in ds do
    let n := 2 ^ d
    let (p, tBuild) ← timeIt (fun _ => let p := build d 0; (p.wishD.length, p))
    let p := p.2
    let (ok, tFull) ← timeIt (fun _ => p.okFastD)
    let c : Cmd G8 := .assign (2 * (n - 1)) (tv (2 * (n - 1) + 1))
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
    let m ← vmHWM
    o.putStrLn s!"parts {n}: build {tBuild} ms | full check {tFull} ms ok={ok} | zoom-in {tIn / reps.toFloat * 1000.0} us ok={ok2} | zoom-out {tOut / reps.toFloat * 1000.0} us ok={ok3} | {m}"
    o.flush
