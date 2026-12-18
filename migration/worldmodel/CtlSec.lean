import InstSec
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3 Sec3 Cost3 InstSec
-- S1: a direct leak passes
example : noDep m8 direct 1 7 = true := by decide
-- S2: a leak through a choice made on the secret passes
example : noDep m8 implicit 1 7 = true := by decide
-- S3: the cancel-out certificate with the rule used the wrong way round passes
example : noDepCert m8 masked 1 7 (tlit 0) [st 5 false [tv 7]] = true := by decide
-- S4: a budget that is too small passes
example : costOK three 7 = true := by decide
-- S5: a run-length claim for a budget the program does not meet
example : ∀ {k : Nat} {s s' : Store G8}, StepsN k three s .skip s' → k ≤ 7 :=
  fun h => costOK_sound (by decide : costOK three 7 = true) h
-- S6: claim the secret is not in a cell that is computed from it
example : noDep m8 both 2 7 = true := by decide
-- S7: wrong step count
example : μ three = 7 := by decide
-- S8: the secret-free claim used on a program that leaks
example {s s' r r' : Store G8} (hs : ∀ k, k ≠ 7 → s k = s' k) (h1 : Steps direct s .skip r) (h2 : Steps direct s' .skip r') : r 1 = r' 1 :=
  every_run_secret_free m8 (by simp [direct, RaceFree]) (by decide : noDep m8 direct 1 7 = true) hs h1 h2
