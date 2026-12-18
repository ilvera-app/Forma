import InstPlan
open Kernel World3 TmLang Bridge3 M8 Inst8 Loose Plan3 Inst8L InstPlan
attribute [local simp] G_ev M8.ev_var M8.ev_lit M8.ev_add M8.ev_mul M8.ev_lt M8.ev_ite m8_I m8_isZero

-- K1: zoom in with code that does not meet the hole's wish (cell 2 := 7)
example : (top.fillAt [false] (.leaf W2 (.assign 2 (tlit 7)))).ok ∧ (top.fillAt [false] (.leaf W2 (.assign 2 (tlit 7)))).wish = top.wish :=
  zoom_in_ok [false] top W2 [0] [2] (.assign 2 (tlit 7)) top_ok rfl part2_ok (fun k hk => by simpa using hk) (fun k hk => hk)

-- K2: zoom in with code that writes outside the cells the hole promised (writes cell 3 into the left hole)
example : (top.fillAt [false] (.leaf W2 (.assign 3 (tv 0)))).ok :=
  (zoom_in_ok [false] top W2 [0] [2] (.assign 3 (tv 0)) top_ok rfl part2_ok (fun k hk => hk) (fun k hk => hk)).1

-- K3: say there is a program while a hole is still there
example : BuiltL top.wish (Cmd.skip : Cmd G8) := ok_sound top .skip top_ok rfl

-- K4: edit at a place that does not exist (below a hole)
example : (top.fillAt [false, false] (.leaf W2 (.assign 2 (tv 0)))).ok :=
  (fillAt_ok [false, false] top (.hole W2 [0] [2]) (.leaf W2 (.assign 2 (tv 0))) top_ok rfl part2_ok rfl (fun _ h => h) (fun _ h => h)).1

theorem indep : IndepP (Plan.hole W2 [0] [2] : Plan G8) (Plan.hole W3 [1] [3]) := by
  refine ⟨fun k hk => ?_, fun k hk => ?_⟩
  · simp [Plan.wrP, Plan.rdP] at hk ⊢; subst hk; decide
  · simp [Plan.wrP, Plan.rdP] at hk ⊢; subst hk; decide

-- K5: a parent whose children are listed in the wrong order
example : (Plan.par W23 W3 W2 (.hole W2 [0] [2]) (.hole W3 [1] [3]) : Plan G8).ok :=
  ⟨rfl, rfl, trivial, trivial, indep, split23⟩

-- K6: two parallel holes that both write cell 2
example : (Plan.par (fun _ _ => True) W2 W2 (.hole W2 [0] [2]) (.hole W2 [1] [2]) : Plan G8).ok := by
  refine ⟨rfl, rfl, trivial, trivial, ?_, fun _ _ _ _ _ => trivial⟩
  refine ⟨fun k hk => ?_, fun k hk => ?_⟩
  · simp [Plan.wrP, Plan.rdP] at hk ⊢; subst hk; decide
  · simp [Plan.wrP, Plan.rdP] at hk ⊢; subst hk; decide

-- K7: zoom out claimed at a place that holds nothing like it (path leaves the tree)
example : (top.fillAt [true, true] (.hole W3 [1] [3])).ok ∧ (top.fillAt [true, true] (.hole W3 [1] [3])).wish = top.wish :=
  zoom_out_ok [true, true] top (.hole W3 [1] [3]) top_ok rfl

-- K8: zoom in a leaf whose wish is a DIFFERENT wish than the hole's, claiming same wish
example : (top.fillAt [false] (.leaf W3 (.assign 3 (tv 1)))).ok ∧ (top.fillAt [false] (.leaf W3 (.assign 3 (tv 1)))).wish = top.wish :=
  zoom_in_ok [false] top W2 [0] [2] (.assign 3 (tv 1)) top_ok rfl part3_ok (fun k hk => by simp [rd, vars, M8.tv] at hk ⊢; exact hk) (fun k hk => hk)
