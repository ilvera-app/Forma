import Sec3
import Cost3
import Inst8
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3 Sec3 Cost3

namespace InstSec

def st (r : Nat) (fwd : Bool) (σ : List M8.T) (path : List Nat := []) : Kernel.Step M8.Op := ⟨r, fwd, σ, path⟩

/-- Cell 7 is the secret, cell 0 is public, cell 1 is what the outside world sees. -/
def safe    : Cmd G8 := .assign 1 (tadd (tv 0) (tlit 1))
def direct  : Cmd G8 := .assign 1 (tv 7)
def implicit : Cmd G8 := .ite (tv 7) (.assign 1 (tlit 1)) (.assign 1 (tlit 0))
def masked  : Cmd G8 := .assign 1 (tmul (tv 7) (tlit 0))
def both    : Cmd G8 := .par (.assign 1 (tadd (tv 0) (tlit 1))) (.assign 2 (tmul (tv 7) (tlit 2)))

theorem safe_ok : noDep m8 safe 1 7 = true := by decide
theorem direct_refused : noDep m8 direct 1 7 = false := by decide
theorem implicit_refused : noDep m8 implicit 1 7 = false := by decide
theorem masked_plain_refused : noDep m8 masked 1 7 = false := by decide
/-- The kernel's own rule (x * 0 = 0) shows the secret is gone: accepted with ONE certificate. -/
theorem masked_cert_ok : noDepCert m8 masked 1 7 (tlit 0) [st 5 true [tv 7]] = true := by decide
theorem masked_cert_wrong_term : noDepCert m8 masked 1 7 (tlit 1) [st 5 true [tv 7]] = false := by decide

/-- The refused programs REALLY leak: two starts that differ only in the secret give different outputs. -/
theorem direct_really_leaks : ∃ s s' : Store G8, (∀ k, k ≠ 7 → s k = s' k) ∧ den direct s 1 ≠ den direct s' 1 :=
  ⟨fun _ => 0, fun k => if k = 7 then 1 else 0, by intro k hk; simp [hk], by decide⟩
theorem implicit_really_leaks : ∃ s s' : Store G8, (∀ k, k ≠ 7 → s k = s' k) ∧ den implicit s 1 ≠ den implicit s' 1 :=
  ⟨fun _ => 0, fun k => if k = 7 then 1 else 0, by intro k hk; simp [hk], by decide⟩

/-- A program that passes: the output is the same for ANY secret and ANY order of the two parts. -/
theorem both_ok : noDep m8 both 1 7 = true := by decide
theorem both_race_free : RaceFree both := by
  simp [both, RaceFree, Indep, wr, rd, m8_rdE, vars, varsL, M8.tv, M8.tlit, M8.tadd, M8.tmul]
theorem both_every_run {s s' r r' : Store G8} (hs : ∀ k, k ≠ 7 → s k = s' k)
    (h1 : Steps both s .skip r) (h2 : Steps both s' .skip r') : r 1 = r' 1 :=
  every_run_secret_free m8 both_race_free both_ok hs h1 h2

/-! ### Cost -/
def three : Cmd G8 := .seq (.assign 1 (tv 0)) (.seq (.assign 2 (tv 1)) (.assign 3 (tv 2)))
theorem three_cost : μ three = 8 := by decide
theorem three_within_8 : costOK three 8 = true := by decide
theorem three_not_within_7 : costOK three 7 = false := by decide
/-- The bound is not just a number: every run of `three` that ends has at most 8 steps. -/
theorem three_run_bound {k : Nat} {s s' : Store G8} (h : StepsN k three s .skip s') : k ≤ 8 := costOK_sound three_within_8 h

end InstSec
