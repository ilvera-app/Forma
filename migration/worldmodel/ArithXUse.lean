import ArithX
open Kernel ArithX
-- the new rule (number 12) used: x * (-1) = -x, one step, decided by the compiled checker
example : check (mul (v 0) (lit (-1))) (neg (v 0)) [⟨12, true, [], []⟩] = true := by decide
-- and an old rule still works
example : check (add (v 0) (v 1)) (add (v 1) (v 0)) [⟨0, true, [], []⟩] = true := by decide
