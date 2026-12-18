import InstPlanD
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3 Plan3 DPlan3 DPlan3.PlanD InstPlanD

-- L1: the check says yes to a parent that forgets the first part's result
example : flowBad.okD = true := by decide

-- L2: the check says yes to a rewrite with no certificate
example : flow2_nocert.okD = true := by decide

-- L3: the check says yes to code that does not meet the hole's wish
example : (zoomInD top [false] (.assign 2 (tlit 7)) []).isSome = true := by decide

-- L4: the check says yes to a choice with its two branches swapped
example : choiceBad.okD = true := by decide

-- L5: the check says yes to two parts that both write the same cell at the same time
example : (PlanD.par [.eqT 2 (tv 0), .frame [2]] aW aW (.hole aW [0] [2]) (.hole aW [1] [2]) [] : P).okD = true := by decide

-- L6: use the soundness theorem for a plan that did not pass the check
example : (flowBad.toP).ok := okD_sound flowBad (by decide)

-- L7: claim a zoom-out is sound for a plan that did not pass the check
example : ∀ p', zoomOutD flowBad [false] = some p' → p'.toP.ok := fun p' h => (zoomOutD_sound flowBad [false] p' (okD_sound flowBad (by decide)) h).1

-- L8: claim there is already a program while holes are still there
example : top.toP.toCmd.isSome = true := by decide

-- L9: refine a hole with a sub-plan that has a different wish
example : ((OkPlan.start [.eqT 2 (tv 0), .frame [2, 3]] [0, 1] [2, 3] : OkPlan m8).refine [] top).isSome = true := by decide

-- L10: refine a hole with a sub-plan that touches a cell the hole did not promise
example : ((OkPlan.start rootW [0, 1] [2] : OkPlan m8).refine [] top).isSome = true := by decide

-- L11: refine a hole with a sub-plan that does not pass its own check
example : ((OkPlan.start fRootBad [0] [2, 3] : OkPlan m8).refine [] flowBad).isSome = true := by decide
