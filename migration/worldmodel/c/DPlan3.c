// Lean compiler output
// Module: DPlan3
// Imports: public import Init public meta import Init public import Plan3 public import Obj3
#include <lean/lean.h>
#if defined(__clang__)
#pragma clang diagnostic ignored "-Wunused-parameter"
#pragma clang diagnostic ignored "-Wunused-label"
#elif defined(__GNUC__) && !defined(__CLANG__)
#pragma GCC diagnostic ignored "-Wunused-parameter"
#pragma GCC diagnostic ignored "-Wunused-label"
#pragma GCC diagnostic ignored "-Wunused-but-set-variable"
#endif
#ifdef __cplusplus
extern "C" {
#endif
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
uint8_t l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(lean_object*, lean_object*);
lean_object* l_TmLang_vars___redArg(lean_object*);
uint8_t l_Kernel_beq___redArg(lean_object*, lean_object*, lean_object*);
lean_object* l_instDecidableEqNat___boxed(lean_object*, lean_object*);
lean_object* l_instBEqOfDecidableEq___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*);
uint8_t l_List_beq___redArg(lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
lean_object* l_Bridge3_Calc_G___redArg(lean_object*);
lean_object* l_World3_rd(lean_object*, lean_object*);
lean_object* l_Bridge3_certFor___redArg(lean_object*, lean_object*);
uint8_t l_Bridge3_Calc_check___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t l_List_all___redArg(lean_object*, lean_object*);
lean_object* l_World3_wr___redArg(lean_object*);
uint8_t l_Obj3_validD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_DPlan3_atomBeq___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_atomBeq___redArg___closed__0;
LEAN_EXPORT uint8_t l_DPlan3_atomBeq___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_atomBeq___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_atomBeq(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_atomBeq___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_atomBeq_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_atomBeq_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_wishBeq___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_wishBeq___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_wishBeq(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_wishBeq___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_wishBeq_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_wishBeq_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_defOf___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_defOf___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_defOf(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_defOf___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_defOf_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_defOf_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_stableIn_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_stableIn_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_stableIn___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_stableIn___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_stableIn(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_stableIn___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_stableIn_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_stableIn_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_stableIn_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_stableIn_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg___lam__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_sumW_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_sumW_spec__0___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_sumW___redArg___lam__1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg___lam__1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumW(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_sumW_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_sumW_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg___lam__0(lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_id0___redArg___lam__1(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg___lam__1___boxed(lean_object*);
static const lean_closure_object l_DPlan3_id0___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_DPlan3_id0___redArg___lam__0, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_id0___redArg___closed__0 = (const lean_object*)&l_DPlan3_id0___redArg___closed__0_value;
static const lean_closure_object l_DPlan3_id0___redArg___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_DPlan3_id0___redArg___lam__1___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_id0___redArg___closed__1 = (const lean_object*)&l_DPlan3_id0___redArg___closed__1_value;
static const lean_ctor_object l_DPlan3_id0___redArg___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)&l_DPlan3_id0___redArg___closed__0_value),((lean_object*)&l_DPlan3_id0___redArg___closed__1_value)}};
static const lean_object* l_DPlan3_id0___redArg___closed__2 = (const lean_object*)&l_DPlan3_id0___redArg___closed__2_value;
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg();
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg___boxed(lean_object*);
static lean_once_cell_t l_DPlan3_id0___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_id0___closed__0;
LEAN_EXPORT lean_object* l_DPlan3_id0(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumSeq___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumSeq(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_subsetB_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_subsetB_spec__0___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_subsetB(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_subsetB___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithin_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_frameWithin___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_frameWithin___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_frameWithin(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_frameWithin___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithin_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithin_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___redArg___lam__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___redArg___lam__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitIteD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl___redArg(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_hole_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_hole_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_hole_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_leaf_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_leaf_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_leaf_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_seq_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_seq_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_seq_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_par_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_par_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_par_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ite_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ite_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ite_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD___redArg(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_rdD___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_rdD(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wrD___redArg(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wrD(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wrD___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP___redArg(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__1___redArg(lean_object*, lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__1___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__0___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepB___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepB___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepB(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepB___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_fillAt_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_fillAt_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_fillAt_match__1_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_OkPlan_refine_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_OkPlan_refine_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_OkPlan_refine_match__1_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_start___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_start(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_start___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_object* _init_l_DPlan3_atomBeq___redArg___closed__0(void){
_start:
{
lean_object* v___x_1_; lean_object* v___f_2_; 
v___x_1_ = lean_alloc_closure((void*)(l_instDecidableEqNat___boxed), 2, 0);
v___f_2_ = lean_alloc_closure((void*)(l_instBEqOfDecidableEq___redArg___lam__0___boxed), 3, 1);
lean_closure_set(v___f_2_, 0, v___x_1_);
return v___f_2_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_atomBeq___redArg(lean_object* v_inst_3_, lean_object* v_x_4_, lean_object* v_x_5_){
_start:
{
if (lean_obj_tag(v_x_4_) == 0)
{
if (lean_obj_tag(v_x_5_) == 0)
{
lean_object* v_a_6_; lean_object* v_a_7_; lean_object* v_a_8_; lean_object* v_a_9_; uint8_t v___x_10_; 
v_a_6_ = lean_ctor_get(v_x_4_, 0);
lean_inc(v_a_6_);
v_a_7_ = lean_ctor_get(v_x_4_, 1);
lean_inc_ref(v_a_7_);
lean_dec_ref_known(v_x_4_, 2);
v_a_8_ = lean_ctor_get(v_x_5_, 0);
lean_inc(v_a_8_);
v_a_9_ = lean_ctor_get(v_x_5_, 1);
lean_inc_ref(v_a_9_);
lean_dec_ref_known(v_x_5_, 2);
v___x_10_ = lean_nat_dec_eq(v_a_6_, v_a_8_);
lean_dec(v_a_8_);
lean_dec(v_a_6_);
if (v___x_10_ == 0)
{
lean_dec_ref(v_a_9_);
lean_dec_ref(v_a_7_);
lean_dec_ref(v_inst_3_);
return v___x_10_;
}
else
{
uint8_t v___x_11_; 
v___x_11_ = l_Kernel_beq___redArg(v_inst_3_, v_a_7_, v_a_9_);
return v___x_11_;
}
}
else
{
uint8_t v___x_12_; 
lean_dec_ref_known(v_x_4_, 2);
lean_dec_ref(v_x_5_);
lean_dec_ref(v_inst_3_);
v___x_12_ = 0;
return v___x_12_;
}
}
else
{
lean_dec_ref(v_inst_3_);
if (lean_obj_tag(v_x_5_) == 1)
{
lean_object* v_a_13_; lean_object* v_a_14_; lean_object* v___f_15_; uint8_t v___x_16_; 
v_a_13_ = lean_ctor_get(v_x_4_, 0);
lean_inc(v_a_13_);
lean_dec_ref_known(v_x_4_, 1);
v_a_14_ = lean_ctor_get(v_x_5_, 0);
lean_inc(v_a_14_);
lean_dec_ref_known(v_x_5_, 1);
v___f_15_ = lean_obj_once(&l_DPlan3_atomBeq___redArg___closed__0, &l_DPlan3_atomBeq___redArg___closed__0_once, _init_l_DPlan3_atomBeq___redArg___closed__0);
v___x_16_ = l_List_beq___redArg(v___f_15_, v_a_13_, v_a_14_);
return v___x_16_;
}
else
{
uint8_t v___x_17_; 
lean_dec_ref_known(v_x_4_, 1);
lean_dec_ref(v_x_5_);
v___x_17_ = 0;
return v___x_17_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_atomBeq___redArg___boxed(lean_object* v_inst_18_, lean_object* v_x_19_, lean_object* v_x_20_){
_start:
{
uint8_t v_res_21_; lean_object* v_r_22_; 
v_res_21_ = l_DPlan3_atomBeq___redArg(v_inst_18_, v_x_19_, v_x_20_);
v_r_22_ = lean_box(v_res_21_);
return v_r_22_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_atomBeq(lean_object* v_Op_23_, lean_object* v_inst_24_, lean_object* v_x_25_, lean_object* v_x_26_){
_start:
{
uint8_t v___x_27_; 
v___x_27_ = l_DPlan3_atomBeq___redArg(v_inst_24_, v_x_25_, v_x_26_);
return v___x_27_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_atomBeq___boxed(lean_object* v_Op_28_, lean_object* v_inst_29_, lean_object* v_x_30_, lean_object* v_x_31_){
_start:
{
uint8_t v_res_32_; lean_object* v_r_33_; 
v_res_32_ = l_DPlan3_atomBeq(v_Op_28_, v_inst_29_, v_x_30_, v_x_31_);
v_r_33_ = lean_box(v_res_32_);
return v_r_33_;
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_atomBeq_match__1_splitter___redArg(lean_object* v_x_34_, lean_object* v_x_35_, lean_object* v_h__1_36_, lean_object* v_h__2_37_, lean_object* v_h__3_38_){
_start:
{
if (lean_obj_tag(v_x_34_) == 0)
{
lean_dec(v_h__2_37_);
if (lean_obj_tag(v_x_35_) == 0)
{
lean_object* v_a_39_; lean_object* v_a_40_; lean_object* v_a_41_; lean_object* v_a_42_; lean_object* v___x_43_; 
lean_dec(v_h__3_38_);
v_a_39_ = lean_ctor_get(v_x_34_, 0);
lean_inc(v_a_39_);
v_a_40_ = lean_ctor_get(v_x_34_, 1);
lean_inc_ref(v_a_40_);
lean_dec_ref_known(v_x_34_, 2);
v_a_41_ = lean_ctor_get(v_x_35_, 0);
lean_inc(v_a_41_);
v_a_42_ = lean_ctor_get(v_x_35_, 1);
lean_inc_ref(v_a_42_);
lean_dec_ref_known(v_x_35_, 2);
v___x_43_ = lean_apply_4(v_h__1_36_, v_a_39_, v_a_40_, v_a_41_, v_a_42_);
return v___x_43_;
}
else
{
lean_object* v___x_44_; 
lean_dec(v_h__1_36_);
v___x_44_ = lean_apply_4(v_h__3_38_, v_x_34_, v_x_35_, lean_box(0), lean_box(0));
return v___x_44_;
}
}
else
{
lean_dec(v_h__1_36_);
if (lean_obj_tag(v_x_35_) == 1)
{
lean_object* v_a_45_; lean_object* v_a_46_; lean_object* v___x_47_; 
lean_dec(v_h__3_38_);
v_a_45_ = lean_ctor_get(v_x_34_, 0);
lean_inc(v_a_45_);
lean_dec_ref_known(v_x_34_, 1);
v_a_46_ = lean_ctor_get(v_x_35_, 0);
lean_inc(v_a_46_);
lean_dec_ref_known(v_x_35_, 1);
v___x_47_ = lean_apply_2(v_h__2_37_, v_a_45_, v_a_46_);
return v___x_47_;
}
else
{
lean_object* v___x_48_; 
lean_dec(v_h__2_37_);
v___x_48_ = lean_apply_4(v_h__3_38_, v_x_34_, v_x_35_, lean_box(0), lean_box(0));
return v___x_48_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_atomBeq_match__1_splitter(lean_object* v_Op_49_, lean_object* v_motive_50_, lean_object* v_x_51_, lean_object* v_x_52_, lean_object* v_h__1_53_, lean_object* v_h__2_54_, lean_object* v_h__3_55_){
_start:
{
if (lean_obj_tag(v_x_51_) == 0)
{
lean_dec(v_h__2_54_);
if (lean_obj_tag(v_x_52_) == 0)
{
lean_object* v_a_56_; lean_object* v_a_57_; lean_object* v_a_58_; lean_object* v_a_59_; lean_object* v___x_60_; 
lean_dec(v_h__3_55_);
v_a_56_ = lean_ctor_get(v_x_51_, 0);
lean_inc(v_a_56_);
v_a_57_ = lean_ctor_get(v_x_51_, 1);
lean_inc_ref(v_a_57_);
lean_dec_ref_known(v_x_51_, 2);
v_a_58_ = lean_ctor_get(v_x_52_, 0);
lean_inc(v_a_58_);
v_a_59_ = lean_ctor_get(v_x_52_, 1);
lean_inc_ref(v_a_59_);
lean_dec_ref_known(v_x_52_, 2);
v___x_60_ = lean_apply_4(v_h__1_53_, v_a_56_, v_a_57_, v_a_58_, v_a_59_);
return v___x_60_;
}
else
{
lean_object* v___x_61_; 
lean_dec(v_h__1_53_);
v___x_61_ = lean_apply_4(v_h__3_55_, v_x_51_, v_x_52_, lean_box(0), lean_box(0));
return v___x_61_;
}
}
else
{
lean_dec(v_h__1_53_);
if (lean_obj_tag(v_x_52_) == 1)
{
lean_object* v_a_62_; lean_object* v_a_63_; lean_object* v___x_64_; 
lean_dec(v_h__3_55_);
v_a_62_ = lean_ctor_get(v_x_51_, 0);
lean_inc(v_a_62_);
lean_dec_ref_known(v_x_51_, 1);
v_a_63_ = lean_ctor_get(v_x_52_, 0);
lean_inc(v_a_63_);
lean_dec_ref_known(v_x_52_, 1);
v___x_64_ = lean_apply_2(v_h__2_54_, v_a_62_, v_a_63_);
return v___x_64_;
}
else
{
lean_object* v___x_65_; 
lean_dec(v_h__2_54_);
v___x_65_ = lean_apply_4(v_h__3_55_, v_x_51_, v_x_52_, lean_box(0), lean_box(0));
return v___x_65_;
}
}
}
}
LEAN_EXPORT uint8_t l_DPlan3_wishBeq___redArg(lean_object* v_inst_66_, lean_object* v_x_67_, lean_object* v_x_68_){
_start:
{
if (lean_obj_tag(v_x_67_) == 0)
{
lean_dec_ref(v_inst_66_);
if (lean_obj_tag(v_x_68_) == 0)
{
uint8_t v___x_69_; 
v___x_69_ = 1;
return v___x_69_;
}
else
{
uint8_t v___x_70_; 
lean_dec(v_x_68_);
v___x_70_ = 0;
return v___x_70_;
}
}
else
{
if (lean_obj_tag(v_x_68_) == 1)
{
lean_object* v_head_71_; lean_object* v_tail_72_; lean_object* v_head_73_; lean_object* v_tail_74_; uint8_t v___x_75_; 
v_head_71_ = lean_ctor_get(v_x_67_, 0);
lean_inc(v_head_71_);
v_tail_72_ = lean_ctor_get(v_x_67_, 1);
lean_inc(v_tail_72_);
lean_dec_ref_known(v_x_67_, 2);
v_head_73_ = lean_ctor_get(v_x_68_, 0);
lean_inc(v_head_73_);
v_tail_74_ = lean_ctor_get(v_x_68_, 1);
lean_inc(v_tail_74_);
lean_dec_ref_known(v_x_68_, 2);
lean_inc_ref(v_inst_66_);
v___x_75_ = l_DPlan3_atomBeq___redArg(v_inst_66_, v_head_71_, v_head_73_);
if (v___x_75_ == 0)
{
lean_dec(v_tail_74_);
lean_dec(v_tail_72_);
lean_dec_ref(v_inst_66_);
return v___x_75_;
}
else
{
v_x_67_ = v_tail_72_;
v_x_68_ = v_tail_74_;
goto _start;
}
}
else
{
uint8_t v___x_77_; 
lean_dec_ref_known(v_x_67_, 2);
lean_dec(v_x_68_);
lean_dec_ref(v_inst_66_);
v___x_77_ = 0;
return v___x_77_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_wishBeq___redArg___boxed(lean_object* v_inst_78_, lean_object* v_x_79_, lean_object* v_x_80_){
_start:
{
uint8_t v_res_81_; lean_object* v_r_82_; 
v_res_81_ = l_DPlan3_wishBeq___redArg(v_inst_78_, v_x_79_, v_x_80_);
v_r_82_ = lean_box(v_res_81_);
return v_r_82_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_wishBeq(lean_object* v_Op_83_, lean_object* v_inst_84_, lean_object* v_x_85_, lean_object* v_x_86_){
_start:
{
uint8_t v___x_87_; 
v___x_87_ = l_DPlan3_wishBeq___redArg(v_inst_84_, v_x_85_, v_x_86_);
return v___x_87_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_wishBeq___boxed(lean_object* v_Op_88_, lean_object* v_inst_89_, lean_object* v_x_90_, lean_object* v_x_91_){
_start:
{
uint8_t v_res_92_; lean_object* v_r_93_; 
v_res_92_ = l_DPlan3_wishBeq(v_Op_88_, v_inst_89_, v_x_90_, v_x_91_);
v_r_93_ = lean_box(v_res_92_);
return v_r_93_;
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_wishBeq_match__1_splitter___redArg(lean_object* v_x_94_, lean_object* v_x_95_, lean_object* v_h__1_96_, lean_object* v_h__2_97_, lean_object* v_h__3_98_){
_start:
{
if (lean_obj_tag(v_x_94_) == 0)
{
lean_dec(v_h__2_97_);
if (lean_obj_tag(v_x_95_) == 0)
{
lean_object* v___x_99_; lean_object* v___x_100_; 
lean_dec(v_h__3_98_);
v___x_99_ = lean_box(0);
v___x_100_ = lean_apply_1(v_h__1_96_, v___x_99_);
return v___x_100_;
}
else
{
lean_object* v___x_101_; 
lean_dec(v_h__1_96_);
v___x_101_ = lean_apply_4(v_h__3_98_, v_x_94_, v_x_95_, lean_box(0), lean_box(0));
return v___x_101_;
}
}
else
{
lean_dec(v_h__1_96_);
if (lean_obj_tag(v_x_95_) == 1)
{
lean_object* v_head_102_; lean_object* v_tail_103_; lean_object* v_head_104_; lean_object* v_tail_105_; lean_object* v___x_106_; 
lean_dec(v_h__3_98_);
v_head_102_ = lean_ctor_get(v_x_94_, 0);
lean_inc(v_head_102_);
v_tail_103_ = lean_ctor_get(v_x_94_, 1);
lean_inc(v_tail_103_);
lean_dec_ref_known(v_x_94_, 2);
v_head_104_ = lean_ctor_get(v_x_95_, 0);
lean_inc(v_head_104_);
v_tail_105_ = lean_ctor_get(v_x_95_, 1);
lean_inc(v_tail_105_);
lean_dec_ref_known(v_x_95_, 2);
v___x_106_ = lean_apply_4(v_h__2_97_, v_head_102_, v_tail_103_, v_head_104_, v_tail_105_);
return v___x_106_;
}
else
{
lean_object* v___x_107_; 
lean_dec(v_h__2_97_);
v___x_107_ = lean_apply_4(v_h__3_98_, v_x_94_, v_x_95_, lean_box(0), lean_box(0));
return v___x_107_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_wishBeq_match__1_splitter(lean_object* v_Op_108_, lean_object* v_motive_109_, lean_object* v_x_110_, lean_object* v_x_111_, lean_object* v_h__1_112_, lean_object* v_h__2_113_, lean_object* v_h__3_114_){
_start:
{
if (lean_obj_tag(v_x_110_) == 0)
{
lean_dec(v_h__2_113_);
if (lean_obj_tag(v_x_111_) == 0)
{
lean_object* v___x_115_; lean_object* v___x_116_; 
lean_dec(v_h__3_114_);
v___x_115_ = lean_box(0);
v___x_116_ = lean_apply_1(v_h__1_112_, v___x_115_);
return v___x_116_;
}
else
{
lean_object* v___x_117_; 
lean_dec(v_h__1_112_);
v___x_117_ = lean_apply_4(v_h__3_114_, v_x_110_, v_x_111_, lean_box(0), lean_box(0));
return v___x_117_;
}
}
else
{
lean_dec(v_h__1_112_);
if (lean_obj_tag(v_x_111_) == 1)
{
lean_object* v_head_118_; lean_object* v_tail_119_; lean_object* v_head_120_; lean_object* v_tail_121_; lean_object* v___x_122_; 
lean_dec(v_h__3_114_);
v_head_118_ = lean_ctor_get(v_x_110_, 0);
lean_inc(v_head_118_);
v_tail_119_ = lean_ctor_get(v_x_110_, 1);
lean_inc(v_tail_119_);
lean_dec_ref_known(v_x_110_, 2);
v_head_120_ = lean_ctor_get(v_x_111_, 0);
lean_inc(v_head_120_);
v_tail_121_ = lean_ctor_get(v_x_111_, 1);
lean_inc(v_tail_121_);
lean_dec_ref_known(v_x_111_, 2);
v___x_122_ = lean_apply_4(v_h__2_113_, v_head_118_, v_tail_119_, v_head_120_, v_tail_121_);
return v___x_122_;
}
else
{
lean_object* v___x_123_; 
lean_dec(v_h__2_113_);
v___x_123_ = lean_apply_4(v_h__3_114_, v_x_110_, v_x_111_, lean_box(0), lean_box(0));
return v___x_123_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(lean_object* v_k_124_, lean_object* v_x_125_){
_start:
{
if (lean_obj_tag(v_x_125_) == 0)
{
lean_object* v___x_126_; 
v___x_126_ = lean_box(0);
return v___x_126_;
}
else
{
lean_object* v_head_127_; 
v_head_127_ = lean_ctor_get(v_x_125_, 0);
if (lean_obj_tag(v_head_127_) == 0)
{
lean_object* v_tail_128_; lean_object* v_a_129_; lean_object* v_a_130_; uint8_t v___x_131_; 
v_tail_128_ = lean_ctor_get(v_x_125_, 1);
v_a_129_ = lean_ctor_get(v_head_127_, 0);
v_a_130_ = lean_ctor_get(v_head_127_, 1);
v___x_131_ = lean_nat_dec_eq(v_a_129_, v_k_124_);
if (v___x_131_ == 0)
{
v_x_125_ = v_tail_128_;
goto _start;
}
else
{
lean_object* v___x_133_; 
lean_inc_ref(v_a_130_);
v___x_133_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_133_, 0, v_a_130_);
return v___x_133_;
}
}
else
{
lean_object* v_tail_134_; 
v_tail_134_ = lean_ctor_get(v_x_125_, 1);
v_x_125_ = v_tail_134_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg___boxed(lean_object* v_k_136_, lean_object* v_x_137_){
_start:
{
lean_object* v_res_138_; 
v_res_138_ = l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(v_k_136_, v_x_137_);
lean_dec(v_x_137_);
lean_dec(v_k_136_);
return v_res_138_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_defOf___redArg(lean_object* v_w_139_, lean_object* v_k_140_){
_start:
{
lean_object* v___x_141_; 
v___x_141_ = l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(v_k_140_, v_w_139_);
return v___x_141_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_defOf___redArg___boxed(lean_object* v_w_142_, lean_object* v_k_143_){
_start:
{
lean_object* v_res_144_; 
v_res_144_ = l_DPlan3_defOf___redArg(v_w_142_, v_k_143_);
lean_dec(v_k_143_);
lean_dec(v_w_142_);
return v_res_144_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_defOf(lean_object* v_Op_145_, lean_object* v_w_146_, lean_object* v_k_147_){
_start:
{
lean_object* v___x_148_; 
v___x_148_ = l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(v_k_147_, v_w_146_);
return v___x_148_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_defOf___boxed(lean_object* v_Op_149_, lean_object* v_w_150_, lean_object* v_k_151_){
_start:
{
lean_object* v_res_152_; 
v_res_152_ = l_DPlan3_defOf(v_Op_149_, v_w_150_, v_k_151_);
lean_dec(v_k_151_);
lean_dec(v_w_150_);
return v_res_152_;
}
}
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0(lean_object* v_Op_153_, lean_object* v_k_154_, lean_object* v_x_155_){
_start:
{
lean_object* v___x_156_; 
v___x_156_ = l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(v_k_154_, v_x_155_);
return v___x_156_;
}
}
LEAN_EXPORT lean_object* l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___boxed(lean_object* v_Op_157_, lean_object* v_k_158_, lean_object* v_x_159_){
_start:
{
lean_object* v_res_160_; 
v_res_160_ = l_List_findSome_x3f___at___00DPlan3_defOf_spec__0(v_Op_157_, v_k_158_, v_x_159_);
lean_dec(v_x_159_);
lean_dec(v_k_158_);
return v_res_160_;
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_defOf_match__1_splitter___redArg(lean_object* v_a_161_, lean_object* v_h__1_162_, lean_object* v_h__2_163_){
_start:
{
if (lean_obj_tag(v_a_161_) == 0)
{
lean_object* v_a_164_; lean_object* v_a_165_; lean_object* v___x_166_; 
lean_dec(v_h__2_163_);
v_a_164_ = lean_ctor_get(v_a_161_, 0);
lean_inc(v_a_164_);
v_a_165_ = lean_ctor_get(v_a_161_, 1);
lean_inc_ref(v_a_165_);
lean_dec_ref_known(v_a_161_, 2);
v___x_166_ = lean_apply_2(v_h__1_162_, v_a_164_, v_a_165_);
return v___x_166_;
}
else
{
lean_object* v___x_167_; 
lean_dec(v_h__1_162_);
v___x_167_ = lean_apply_2(v_h__2_163_, v_a_161_, lean_box(0));
return v___x_167_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_defOf_match__1_splitter(lean_object* v_Op_168_, lean_object* v_motive_169_, lean_object* v_a_170_, lean_object* v_h__1_171_, lean_object* v_h__2_172_){
_start:
{
if (lean_obj_tag(v_a_170_) == 0)
{
lean_object* v_a_173_; lean_object* v_a_174_; lean_object* v___x_175_; 
lean_dec(v_h__2_172_);
v_a_173_ = lean_ctor_get(v_a_170_, 0);
lean_inc(v_a_173_);
v_a_174_ = lean_ctor_get(v_a_170_, 1);
lean_inc_ref(v_a_174_);
lean_dec_ref_known(v_a_170_, 2);
v___x_175_ = lean_apply_2(v_h__1_171_, v_a_173_, v_a_174_);
return v___x_175_;
}
else
{
lean_object* v___x_176_; 
lean_dec(v_h__1_171_);
v___x_176_ = lean_apply_2(v_h__2_172_, v_a_170_, lean_box(0));
return v___x_176_;
}
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_stableIn_spec__0___redArg(lean_object* v_k_177_, lean_object* v_x_178_){
_start:
{
if (lean_obj_tag(v_x_178_) == 0)
{
uint8_t v___x_179_; 
v___x_179_ = 0;
return v___x_179_;
}
else
{
lean_object* v_head_180_; 
v_head_180_ = lean_ctor_get(v_x_178_, 0);
if (lean_obj_tag(v_head_180_) == 1)
{
lean_object* v_tail_181_; lean_object* v_a_182_; uint8_t v___x_183_; 
v_tail_181_ = lean_ctor_get(v_x_178_, 1);
v_a_182_ = lean_ctor_get(v_head_180_, 0);
v___x_183_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_k_177_, v_a_182_);
if (v___x_183_ == 0)
{
uint8_t v___x_184_; 
v___x_184_ = 1;
return v___x_184_;
}
else
{
v_x_178_ = v_tail_181_;
goto _start;
}
}
else
{
lean_object* v_tail_186_; 
v_tail_186_ = lean_ctor_get(v_x_178_, 1);
v_x_178_ = v_tail_186_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_stableIn_spec__0___redArg___boxed(lean_object* v_k_188_, lean_object* v_x_189_){
_start:
{
uint8_t v_res_190_; lean_object* v_r_191_; 
v_res_190_ = l_List_any___at___00DPlan3_stableIn_spec__0___redArg(v_k_188_, v_x_189_);
lean_dec(v_x_189_);
lean_dec(v_k_188_);
v_r_191_ = lean_box(v_res_190_);
return v_r_191_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_stableIn___redArg(lean_object* v_w_192_, lean_object* v_k_193_){
_start:
{
uint8_t v___x_194_; 
v___x_194_ = l_List_any___at___00DPlan3_stableIn_spec__0___redArg(v_k_193_, v_w_192_);
return v___x_194_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_stableIn___redArg___boxed(lean_object* v_w_195_, lean_object* v_k_196_){
_start:
{
uint8_t v_res_197_; lean_object* v_r_198_; 
v_res_197_ = l_DPlan3_stableIn___redArg(v_w_195_, v_k_196_);
lean_dec(v_k_196_);
lean_dec(v_w_195_);
v_r_198_ = lean_box(v_res_197_);
return v_r_198_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_stableIn(lean_object* v_Op_199_, lean_object* v_w_200_, lean_object* v_k_201_){
_start:
{
uint8_t v___x_202_; 
v___x_202_ = l_List_any___at___00DPlan3_stableIn_spec__0___redArg(v_k_201_, v_w_200_);
return v___x_202_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_stableIn___boxed(lean_object* v_Op_203_, lean_object* v_w_204_, lean_object* v_k_205_){
_start:
{
uint8_t v_res_206_; lean_object* v_r_207_; 
v_res_206_ = l_DPlan3_stableIn(v_Op_203_, v_w_204_, v_k_205_);
lean_dec(v_k_205_);
lean_dec(v_w_204_);
v_r_207_ = lean_box(v_res_206_);
return v_r_207_;
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_stableIn_spec__0(lean_object* v_Op_208_, lean_object* v_k_209_, lean_object* v_x_210_){
_start:
{
uint8_t v___x_211_; 
v___x_211_ = l_List_any___at___00DPlan3_stableIn_spec__0___redArg(v_k_209_, v_x_210_);
return v___x_211_;
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_stableIn_spec__0___boxed(lean_object* v_Op_212_, lean_object* v_k_213_, lean_object* v_x_214_){
_start:
{
uint8_t v_res_215_; lean_object* v_r_216_; 
v_res_215_ = l_List_any___at___00DPlan3_stableIn_spec__0(v_Op_212_, v_k_213_, v_x_214_);
lean_dec(v_x_214_);
lean_dec(v_k_213_);
v_r_216_ = lean_box(v_res_215_);
return v_r_216_;
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_stableIn_match__1_splitter___redArg(lean_object* v_a_217_, lean_object* v_h__1_218_, lean_object* v_h__2_219_){
_start:
{
if (lean_obj_tag(v_a_217_) == 1)
{
lean_object* v_a_220_; lean_object* v___x_221_; 
lean_dec(v_h__2_219_);
v_a_220_ = lean_ctor_get(v_a_217_, 0);
lean_inc(v_a_220_);
lean_dec_ref_known(v_a_217_, 1);
v___x_221_ = lean_apply_1(v_h__1_218_, v_a_220_);
return v___x_221_;
}
else
{
lean_object* v___x_222_; 
lean_dec(v_h__1_218_);
v___x_222_ = lean_apply_2(v_h__2_219_, v_a_217_, lean_box(0));
return v___x_222_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_stableIn_match__1_splitter(lean_object* v_Op_223_, lean_object* v_motive_224_, lean_object* v_a_225_, lean_object* v_h__1_226_, lean_object* v_h__2_227_){
_start:
{
if (lean_obj_tag(v_a_225_) == 1)
{
lean_object* v_a_228_; lean_object* v___x_229_; 
lean_dec(v_h__2_227_);
v_a_228_ = lean_ctor_get(v_a_225_, 0);
lean_inc(v_a_228_);
lean_dec_ref_known(v_a_225_, 1);
v___x_229_ = lean_apply_1(v_h__1_226_, v_a_228_);
return v___x_229_;
}
else
{
lean_object* v___x_230_; 
lean_dec(v_h__1_226_);
v___x_230_ = lean_apply_2(v_h__2_227_, v_a_225_, lean_box(0));
return v___x_230_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg___lam__0(lean_object* v_w_231_, lean_object* v_S_232_, lean_object* v_k_233_){
_start:
{
lean_object* v___x_234_; 
v___x_234_ = l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(v_k_233_, v_w_231_);
if (lean_obj_tag(v___x_234_) == 0)
{
lean_object* v___x_235_; 
v___x_235_ = lean_apply_1(v_S_232_, v_k_233_);
return v___x_235_;
}
else
{
lean_object* v_val_236_; lean_object* v___x_237_; 
lean_dec(v_k_233_);
v_val_236_ = lean_ctor_get(v___x_234_, 0);
lean_inc(v_val_236_);
lean_dec_ref_known(v___x_234_, 1);
v___x_237_ = l_Kernel_subst___redArg(v_S_232_, v_val_236_);
return v___x_237_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg___lam__0___boxed(lean_object* v_w_238_, lean_object* v_S_239_, lean_object* v_k_240_){
_start:
{
lean_object* v_res_241_; 
v_res_241_ = l_DPlan3_sumW___redArg___lam__0(v_w_238_, v_S_239_, v_k_240_);
lean_dec(v_w_238_);
return v_res_241_;
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_sumW_spec__0(lean_object* v_bad_242_, lean_object* v_x_243_){
_start:
{
if (lean_obj_tag(v_x_243_) == 0)
{
uint8_t v___x_244_; 
lean_dec_ref(v_bad_242_);
v___x_244_ = 0;
return v___x_244_;
}
else
{
lean_object* v_head_245_; lean_object* v_tail_246_; lean_object* v___x_247_; uint8_t v___x_248_; 
v_head_245_ = lean_ctor_get(v_x_243_, 0);
lean_inc(v_head_245_);
v_tail_246_ = lean_ctor_get(v_x_243_, 1);
lean_inc(v_tail_246_);
lean_dec_ref_known(v_x_243_, 2);
lean_inc_ref(v_bad_242_);
v___x_247_ = lean_apply_1(v_bad_242_, v_head_245_);
v___x_248_ = lean_unbox(v___x_247_);
if (v___x_248_ == 0)
{
v_x_243_ = v_tail_246_;
goto _start;
}
else
{
uint8_t v___x_250_; 
lean_dec(v_tail_246_);
lean_dec_ref(v_bad_242_);
v___x_250_ = lean_unbox(v___x_247_);
return v___x_250_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_sumW_spec__0___boxed(lean_object* v_bad_251_, lean_object* v_x_252_){
_start:
{
uint8_t v_res_253_; lean_object* v_r_254_; 
v_res_253_ = l_List_any___at___00DPlan3_sumW_spec__0(v_bad_251_, v_x_252_);
v_r_254_ = lean_box(v_res_253_);
return v_r_254_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_sumW___redArg___lam__1(lean_object* v_w_255_, lean_object* v_bad_256_, lean_object* v_k_257_){
_start:
{
lean_object* v___x_258_; 
v___x_258_ = l_List_findSome_x3f___at___00DPlan3_defOf_spec__0___redArg(v_k_257_, v_w_255_);
if (lean_obj_tag(v___x_258_) == 0)
{
uint8_t v___x_259_; 
v___x_259_ = l_List_any___at___00DPlan3_stableIn_spec__0___redArg(v_k_257_, v_w_255_);
if (v___x_259_ == 0)
{
uint8_t v___x_260_; 
lean_dec(v_k_257_);
lean_dec_ref(v_bad_256_);
v___x_260_ = 1;
return v___x_260_;
}
else
{
lean_object* v___x_261_; uint8_t v___x_262_; 
v___x_261_ = lean_apply_1(v_bad_256_, v_k_257_);
v___x_262_ = lean_unbox(v___x_261_);
return v___x_262_;
}
}
else
{
lean_object* v_val_263_; lean_object* v___x_264_; uint8_t v___x_265_; 
lean_dec(v_k_257_);
v_val_263_ = lean_ctor_get(v___x_258_, 0);
lean_inc(v_val_263_);
lean_dec_ref_known(v___x_258_, 1);
v___x_264_ = l_TmLang_vars___redArg(v_val_263_);
lean_dec(v_val_263_);
v___x_265_ = l_List_any___at___00DPlan3_sumW_spec__0(v_bad_256_, v___x_264_);
return v___x_265_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg___lam__1___boxed(lean_object* v_w_266_, lean_object* v_bad_267_, lean_object* v_k_268_){
_start:
{
uint8_t v_res_269_; lean_object* v_r_270_; 
v_res_269_ = l_DPlan3_sumW___redArg___lam__1(v_w_266_, v_bad_267_, v_k_268_);
lean_dec(v_w_266_);
v_r_270_ = lean_box(v_res_269_);
return v_r_270_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumW___redArg(lean_object* v_w_271_, lean_object* v_S_272_, lean_object* v_bad_273_){
_start:
{
lean_object* v___f_274_; lean_object* v___f_275_; lean_object* v___x_276_; 
lean_inc(v_w_271_);
v___f_274_ = lean_alloc_closure((void*)(l_DPlan3_sumW___redArg___lam__0___boxed), 3, 2);
lean_closure_set(v___f_274_, 0, v_w_271_);
lean_closure_set(v___f_274_, 1, v_S_272_);
v___f_275_ = lean_alloc_closure((void*)(l_DPlan3_sumW___redArg___lam__1___boxed), 3, 2);
lean_closure_set(v___f_275_, 0, v_w_271_);
lean_closure_set(v___f_275_, 1, v_bad_273_);
v___x_276_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_276_, 0, v___f_274_);
lean_ctor_set(v___x_276_, 1, v___f_275_);
return v___x_276_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumW(lean_object* v_Op_277_, lean_object* v_w_278_, lean_object* v_S_279_, lean_object* v_bad_280_){
_start:
{
lean_object* v___x_281_; 
v___x_281_ = l_DPlan3_sumW___redArg(v_w_278_, v_S_279_, v_bad_280_);
return v___x_281_;
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_sumW_match__1_splitter___redArg(lean_object* v_x_282_, lean_object* v_h__1_283_, lean_object* v_h__2_284_){
_start:
{
if (lean_obj_tag(v_x_282_) == 0)
{
lean_object* v___x_285_; lean_object* v___x_286_; 
lean_dec(v_h__1_283_);
v___x_285_ = lean_box(0);
v___x_286_ = lean_apply_1(v_h__2_284_, v___x_285_);
return v___x_286_;
}
else
{
lean_object* v_val_287_; lean_object* v___x_288_; 
lean_dec(v_h__2_284_);
v_val_287_ = lean_ctor_get(v_x_282_, 0);
lean_inc(v_val_287_);
lean_dec_ref_known(v_x_282_, 1);
v___x_288_ = lean_apply_1(v_h__1_283_, v_val_287_);
return v___x_288_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_sumW_match__1_splitter(lean_object* v_Op_289_, lean_object* v_motive_290_, lean_object* v_x_291_, lean_object* v_h__1_292_, lean_object* v_h__2_293_){
_start:
{
if (lean_obj_tag(v_x_291_) == 0)
{
lean_object* v___x_294_; lean_object* v___x_295_; 
lean_dec(v_h__1_292_);
v___x_294_ = lean_box(0);
v___x_295_ = lean_apply_1(v_h__2_293_, v___x_294_);
return v___x_295_;
}
else
{
lean_object* v_val_296_; lean_object* v___x_297_; 
lean_dec(v_h__2_293_);
v_val_296_ = lean_ctor_get(v_x_291_, 0);
lean_inc(v_val_296_);
lean_dec_ref_known(v_x_291_, 1);
v___x_297_ = lean_apply_1(v_h__1_292_, v_val_296_);
return v___x_297_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg___lam__0(lean_object* v_i_298_){
_start:
{
lean_object* v___x_299_; 
v___x_299_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_299_, 0, v_i_298_);
return v___x_299_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_id0___redArg___lam__1(lean_object* v_x_300_){
_start:
{
uint8_t v___x_301_; 
v___x_301_ = 0;
return v___x_301_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg___lam__1___boxed(lean_object* v_x_302_){
_start:
{
uint8_t v_res_303_; lean_object* v_r_304_; 
v_res_303_ = l_DPlan3_id0___redArg___lam__1(v_x_302_);
lean_dec(v_x_302_);
v_r_304_ = lean_box(v_res_303_);
return v_r_304_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg(){
_start:
{
lean_object* v___x_311_; 
v___x_311_ = ((lean_object*)(l_DPlan3_id0___redArg___closed__2));
return v___x_311_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_id0___redArg___boxed(lean_object* v___dummy_312_){
_start:
{
lean_object* v_res_313_; 
v_res_313_ = l_DPlan3_id0___redArg();
return v_res_313_;
}
}
static lean_object* _init_l_DPlan3_id0___closed__0(void){
_start:
{
lean_object* v___x_314_; 
v___x_314_ = l_DPlan3_id0___redArg();
return v___x_314_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_id0(lean_object* v_Op_315_){
_start:
{
lean_object* v___x_316_; 
v___x_316_ = lean_obj_once(&l_DPlan3_id0___closed__0, &l_DPlan3_id0___closed__0_once, _init_l_DPlan3_id0___closed__0);
return v___x_316_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumSeq___redArg(lean_object* v_A_317_, lean_object* v_B_318_){
_start:
{
lean_object* v___x_319_; lean_object* v_fst_320_; lean_object* v_snd_321_; lean_object* v_r1_322_; lean_object* v_fst_323_; lean_object* v_snd_324_; lean_object* v___x_325_; 
v___x_319_ = lean_obj_once(&l_DPlan3_id0___closed__0, &l_DPlan3_id0___closed__0_once, _init_l_DPlan3_id0___closed__0);
v_fst_320_ = lean_ctor_get(v___x_319_, 0);
v_snd_321_ = lean_ctor_get(v___x_319_, 1);
lean_inc(v_snd_321_);
lean_inc(v_fst_320_);
v_r1_322_ = l_DPlan3_sumW___redArg(v_A_317_, v_fst_320_, v_snd_321_);
v_fst_323_ = lean_ctor_get(v_r1_322_, 0);
lean_inc(v_fst_323_);
v_snd_324_ = lean_ctor_get(v_r1_322_, 1);
lean_inc(v_snd_324_);
lean_dec_ref(v_r1_322_);
v___x_325_ = l_DPlan3_sumW___redArg(v_B_318_, v_fst_323_, v_snd_324_);
return v___x_325_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumSeq(lean_object* v_Op_326_, lean_object* v_A_327_, lean_object* v_B_328_){
_start:
{
lean_object* v___x_329_; 
v___x_329_ = l_DPlan3_sumSeq___redArg(v_A_327_, v_B_328_);
return v___x_329_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_subsetB_spec__0(lean_object* v_b_330_, lean_object* v_x_331_){
_start:
{
if (lean_obj_tag(v_x_331_) == 0)
{
uint8_t v___x_332_; 
v___x_332_ = 1;
return v___x_332_;
}
else
{
lean_object* v_head_333_; lean_object* v_tail_334_; uint8_t v___x_335_; 
v_head_333_ = lean_ctor_get(v_x_331_, 0);
v_tail_334_ = lean_ctor_get(v_x_331_, 1);
v___x_335_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_333_, v_b_330_);
if (v___x_335_ == 0)
{
return v___x_335_;
}
else
{
v_x_331_ = v_tail_334_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_subsetB_spec__0___boxed(lean_object* v_b_337_, lean_object* v_x_338_){
_start:
{
uint8_t v_res_339_; lean_object* v_r_340_; 
v_res_339_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_b_337_, v_x_338_);
lean_dec(v_x_338_);
lean_dec(v_b_337_);
v_r_340_ = lean_box(v_res_339_);
return v_r_340_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_subsetB(lean_object* v_a_341_, lean_object* v_b_342_){
_start:
{
uint8_t v___x_343_; 
v___x_343_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_b_342_, v_a_341_);
return v___x_343_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_subsetB___boxed(lean_object* v_a_344_, lean_object* v_b_345_){
_start:
{
uint8_t v_res_346_; lean_object* v_r_347_; 
v_res_346_ = l_DPlan3_subsetB(v_a_344_, v_b_345_);
lean_dec(v_b_345_);
lean_dec(v_a_344_);
v_r_347_ = lean_box(v_res_346_);
return v_r_347_;
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(lean_object* v_ks_348_, lean_object* v_x_349_){
_start:
{
if (lean_obj_tag(v_x_349_) == 0)
{
uint8_t v___x_350_; 
v___x_350_ = 0;
return v___x_350_;
}
else
{
lean_object* v_head_351_; 
v_head_351_ = lean_ctor_get(v_x_349_, 0);
if (lean_obj_tag(v_head_351_) == 1)
{
lean_object* v_tail_352_; lean_object* v_a_353_; uint8_t v___x_354_; 
v_tail_352_ = lean_ctor_get(v_x_349_, 1);
v_a_353_ = lean_ctor_get(v_head_351_, 0);
v___x_354_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_ks_348_, v_a_353_);
if (v___x_354_ == 0)
{
v_x_349_ = v_tail_352_;
goto _start;
}
else
{
return v___x_354_;
}
}
else
{
lean_object* v_tail_356_; 
v_tail_356_ = lean_ctor_get(v_x_349_, 1);
v_x_349_ = v_tail_356_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithin_spec__0___redArg___boxed(lean_object* v_ks_358_, lean_object* v_x_359_){
_start:
{
uint8_t v_res_360_; lean_object* v_r_361_; 
v_res_360_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_ks_358_, v_x_359_);
lean_dec(v_x_359_);
lean_dec(v_ks_358_);
v_r_361_ = lean_box(v_res_360_);
return v_r_361_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_frameWithin___redArg(lean_object* v_A_362_, lean_object* v_ks_363_){
_start:
{
uint8_t v___x_364_; 
v___x_364_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_ks_363_, v_A_362_);
return v___x_364_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_frameWithin___redArg___boxed(lean_object* v_A_365_, lean_object* v_ks_366_){
_start:
{
uint8_t v_res_367_; lean_object* v_r_368_; 
v_res_367_ = l_DPlan3_frameWithin___redArg(v_A_365_, v_ks_366_);
lean_dec(v_ks_366_);
lean_dec(v_A_365_);
v_r_368_ = lean_box(v_res_367_);
return v_r_368_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_frameWithin(lean_object* v_Op_369_, lean_object* v_A_370_, lean_object* v_ks_371_){
_start:
{
uint8_t v___x_372_; 
v___x_372_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_ks_371_, v_A_370_);
return v___x_372_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_frameWithin___boxed(lean_object* v_Op_373_, lean_object* v_A_374_, lean_object* v_ks_375_){
_start:
{
uint8_t v_res_376_; lean_object* v_r_377_; 
v_res_376_ = l_DPlan3_frameWithin(v_Op_373_, v_A_374_, v_ks_375_);
lean_dec(v_ks_375_);
lean_dec(v_A_374_);
v_r_377_ = lean_box(v_res_376_);
return v_r_377_;
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithin_spec__0(lean_object* v_Op_378_, lean_object* v_ks_379_, lean_object* v_x_380_){
_start:
{
uint8_t v___x_381_; 
v___x_381_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_ks_379_, v_x_380_);
return v___x_381_;
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithin_spec__0___boxed(lean_object* v_Op_382_, lean_object* v_ks_383_, lean_object* v_x_384_){
_start:
{
uint8_t v_res_385_; lean_object* v_r_386_; 
v_res_385_ = l_List_any___at___00DPlan3_frameWithin_spec__0(v_Op_382_, v_ks_383_, v_x_384_);
lean_dec(v_x_384_);
lean_dec(v_ks_383_);
v_r_386_ = lean_box(v_res_385_);
return v_r_386_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___redArg___lam__0(lean_object* v_r_387_, lean_object* v_certs_388_, lean_object* v_inst_389_, lean_object* v_K_390_, lean_object* v_A_391_, lean_object* v_B_392_, lean_object* v_a_393_){
_start:
{
if (lean_obj_tag(v_a_393_) == 0)
{
lean_object* v_a_394_; lean_object* v_a_395_; lean_object* v_fst_396_; lean_object* v_snd_397_; lean_object* v___x_398_; uint8_t v___x_399_; 
v_a_394_ = lean_ctor_get(v_a_393_, 0);
lean_inc_n(v_a_394_, 2);
v_a_395_ = lean_ctor_get(v_a_393_, 1);
lean_inc_ref(v_a_395_);
lean_dec_ref_known(v_a_393_, 2);
v_fst_396_ = lean_ctor_get(v_r_387_, 0);
lean_inc(v_fst_396_);
v_snd_397_ = lean_ctor_get(v_r_387_, 1);
lean_inc(v_snd_397_);
lean_dec_ref(v_r_387_);
v___x_398_ = lean_apply_1(v_snd_397_, v_a_394_);
v___x_399_ = lean_unbox(v___x_398_);
if (v___x_399_ == 0)
{
lean_object* v___x_400_; lean_object* v___x_401_; uint8_t v___x_402_; 
lean_inc(v_a_394_);
v___x_400_ = lean_apply_1(v_fst_396_, v_a_394_);
v___x_401_ = l_Bridge3_certFor___redArg(v_certs_388_, v_a_394_);
lean_dec(v_a_394_);
v___x_402_ = l_Bridge3_Calc_check___redArg(v_inst_389_, v_K_390_, v___x_400_, v_a_395_, v___x_401_);
return v___x_402_;
}
else
{
uint8_t v___x_403_; 
lean_dec(v_fst_396_);
lean_dec_ref(v_a_395_);
lean_dec(v_a_394_);
lean_dec_ref(v_inst_389_);
v___x_403_ = 0;
return v___x_403_;
}
}
else
{
lean_object* v_a_404_; uint8_t v___x_405_; 
lean_dec_ref(v_inst_389_);
lean_dec_ref(v_r_387_);
v_a_404_ = lean_ctor_get(v_a_393_, 0);
lean_inc(v_a_404_);
lean_dec_ref_known(v_a_393_, 1);
v___x_405_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_404_, v_A_391_);
if (v___x_405_ == 0)
{
lean_dec(v_a_404_);
return v___x_405_;
}
else
{
uint8_t v___x_406_; 
v___x_406_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_404_, v_B_392_);
lean_dec(v_a_404_);
return v___x_406_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___redArg___lam__0___boxed(lean_object* v_r_407_, lean_object* v_certs_408_, lean_object* v_inst_409_, lean_object* v_K_410_, lean_object* v_A_411_, lean_object* v_B_412_, lean_object* v_a_413_){
_start:
{
uint8_t v_res_414_; lean_object* v_r_415_; 
v_res_414_ = l_DPlan3_splitSeqD___redArg___lam__0(v_r_407_, v_certs_408_, v_inst_409_, v_K_410_, v_A_411_, v_B_412_, v_a_413_);
lean_dec(v_B_412_);
lean_dec(v_A_411_);
lean_dec_ref(v_K_410_);
lean_dec(v_certs_408_);
v_r_415_ = lean_box(v_res_414_);
return v_r_415_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___redArg(lean_object* v_inst_416_, lean_object* v_K_417_, lean_object* v_L_418_, lean_object* v_A_419_, lean_object* v_B_420_, lean_object* v_certs_421_){
_start:
{
lean_object* v_r_422_; lean_object* v___f_423_; uint8_t v___x_424_; 
lean_inc(v_B_420_);
lean_inc(v_A_419_);
v_r_422_ = l_DPlan3_sumSeq___redArg(v_A_419_, v_B_420_);
v___f_423_ = lean_alloc_closure((void*)(l_DPlan3_splitSeqD___redArg___lam__0___boxed), 7, 6);
lean_closure_set(v___f_423_, 0, v_r_422_);
lean_closure_set(v___f_423_, 1, v_certs_421_);
lean_closure_set(v___f_423_, 2, v_inst_416_);
lean_closure_set(v___f_423_, 3, v_K_417_);
lean_closure_set(v___f_423_, 4, v_A_419_);
lean_closure_set(v___f_423_, 5, v_B_420_);
v___x_424_ = l_List_all___redArg(v_L_418_, v___f_423_);
return v___x_424_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___redArg___boxed(lean_object* v_inst_425_, lean_object* v_K_426_, lean_object* v_L_427_, lean_object* v_A_428_, lean_object* v_B_429_, lean_object* v_certs_430_){
_start:
{
uint8_t v_res_431_; lean_object* v_r_432_; 
v_res_431_ = l_DPlan3_splitSeqD___redArg(v_inst_425_, v_K_426_, v_L_427_, v_A_428_, v_B_429_, v_certs_430_);
v_r_432_ = lean_box(v_res_431_);
return v_r_432_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD(lean_object* v_Op_433_, lean_object* v_V_434_, lean_object* v_inst_435_, lean_object* v_K_436_, lean_object* v_L_437_, lean_object* v_A_438_, lean_object* v_B_439_, lean_object* v_certs_440_){
_start:
{
uint8_t v___x_441_; 
v___x_441_ = l_DPlan3_splitSeqD___redArg(v_inst_435_, v_K_436_, v_L_437_, v_A_438_, v_B_439_, v_certs_440_);
return v___x_441_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___boxed(lean_object* v_Op_442_, lean_object* v_V_443_, lean_object* v_inst_444_, lean_object* v_K_445_, lean_object* v_L_446_, lean_object* v_A_447_, lean_object* v_B_448_, lean_object* v_certs_449_){
_start:
{
uint8_t v_res_450_; lean_object* v_r_451_; 
v_res_450_ = l_DPlan3_splitSeqD(v_Op_442_, v_V_443_, v_inst_444_, v_K_445_, v_L_446_, v_A_447_, v_B_448_, v_certs_449_);
v_r_451_ = lean_box(v_res_450_);
return v_r_451_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___redArg___lam__0(lean_object* v_ra_452_, lean_object* v_rb_453_, lean_object* v_K_454_, lean_object* v_e_455_, lean_object* v_certs_456_, lean_object* v_inst_457_, lean_object* v_A_458_, lean_object* v_B_459_, lean_object* v_a_460_){
_start:
{
if (lean_obj_tag(v_a_460_) == 0)
{
lean_object* v_a_461_; lean_object* v_a_462_; lean_object* v_fst_463_; lean_object* v_snd_464_; lean_object* v___x_465_; uint8_t v___x_466_; 
v_a_461_ = lean_ctor_get(v_a_460_, 0);
lean_inc_n(v_a_461_, 2);
v_a_462_ = lean_ctor_get(v_a_460_, 1);
lean_inc_ref(v_a_462_);
lean_dec_ref_known(v_a_460_, 2);
v_fst_463_ = lean_ctor_get(v_ra_452_, 0);
lean_inc(v_fst_463_);
v_snd_464_ = lean_ctor_get(v_ra_452_, 1);
lean_inc(v_snd_464_);
lean_dec_ref(v_ra_452_);
v___x_465_ = lean_apply_1(v_snd_464_, v_a_461_);
v___x_466_ = lean_unbox(v___x_465_);
if (v___x_466_ == 0)
{
lean_object* v_fst_467_; lean_object* v_snd_468_; lean_object* v___x_469_; uint8_t v___x_470_; 
v_fst_467_ = lean_ctor_get(v_rb_453_, 0);
lean_inc(v_fst_467_);
v_snd_468_ = lean_ctor_get(v_rb_453_, 1);
lean_inc(v_snd_468_);
lean_dec_ref(v_rb_453_);
lean_inc(v_a_461_);
v___x_469_ = lean_apply_1(v_snd_468_, v_a_461_);
v___x_470_ = lean_unbox(v___x_469_);
if (v___x_470_ == 0)
{
lean_object* v_mkIte_471_; lean_object* v___x_472_; lean_object* v___x_473_; lean_object* v___x_474_; lean_object* v___x_475_; uint8_t v___x_476_; 
v_mkIte_471_ = lean_ctor_get(v_K_454_, 3);
lean_inc_n(v_a_461_, 2);
v___x_472_ = lean_apply_1(v_fst_463_, v_a_461_);
v___x_473_ = lean_apply_1(v_fst_467_, v_a_461_);
lean_inc_ref(v_mkIte_471_);
v___x_474_ = lean_apply_3(v_mkIte_471_, v_e_455_, v___x_472_, v___x_473_);
v___x_475_ = l_Bridge3_certFor___redArg(v_certs_456_, v_a_461_);
lean_dec(v_a_461_);
v___x_476_ = l_Bridge3_Calc_check___redArg(v_inst_457_, v_K_454_, v___x_474_, v_a_462_, v___x_475_);
lean_dec_ref(v_K_454_);
return v___x_476_;
}
else
{
uint8_t v___x_477_; 
lean_dec(v_fst_467_);
lean_dec(v_fst_463_);
lean_dec_ref(v_a_462_);
lean_dec(v_a_461_);
lean_dec_ref(v_inst_457_);
lean_dec_ref(v_e_455_);
lean_dec_ref(v_K_454_);
v___x_477_ = lean_unbox(v___x_465_);
return v___x_477_;
}
}
else
{
uint8_t v___x_478_; 
lean_dec(v_fst_463_);
lean_dec_ref(v_a_462_);
lean_dec(v_a_461_);
lean_dec_ref(v_inst_457_);
lean_dec_ref(v_e_455_);
lean_dec_ref(v_K_454_);
lean_dec_ref(v_rb_453_);
v___x_478_ = 0;
return v___x_478_;
}
}
else
{
lean_object* v_a_479_; uint8_t v___x_480_; 
lean_dec_ref(v_inst_457_);
lean_dec_ref(v_e_455_);
lean_dec_ref(v_K_454_);
lean_dec_ref(v_rb_453_);
lean_dec_ref(v_ra_452_);
v_a_479_ = lean_ctor_get(v_a_460_, 0);
lean_inc(v_a_479_);
lean_dec_ref_known(v_a_460_, 1);
v___x_480_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_479_, v_A_458_);
if (v___x_480_ == 0)
{
lean_dec(v_a_479_);
return v___x_480_;
}
else
{
uint8_t v___x_481_; 
v___x_481_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_479_, v_B_459_);
lean_dec(v_a_479_);
return v___x_481_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___redArg___lam__0___boxed(lean_object* v_ra_482_, lean_object* v_rb_483_, lean_object* v_K_484_, lean_object* v_e_485_, lean_object* v_certs_486_, lean_object* v_inst_487_, lean_object* v_A_488_, lean_object* v_B_489_, lean_object* v_a_490_){
_start:
{
uint8_t v_res_491_; lean_object* v_r_492_; 
v_res_491_ = l_DPlan3_splitIteD___redArg___lam__0(v_ra_482_, v_rb_483_, v_K_484_, v_e_485_, v_certs_486_, v_inst_487_, v_A_488_, v_B_489_, v_a_490_);
lean_dec(v_B_489_);
lean_dec(v_A_488_);
lean_dec(v_certs_486_);
v_r_492_ = lean_box(v_res_491_);
return v_r_492_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___redArg(lean_object* v_inst_493_, lean_object* v_K_494_, lean_object* v_L_495_, lean_object* v_A_496_, lean_object* v_B_497_, lean_object* v_e_498_, lean_object* v_certs_499_){
_start:
{
lean_object* v___x_500_; lean_object* v_fst_501_; lean_object* v_snd_502_; lean_object* v_ra_503_; lean_object* v_rb_504_; lean_object* v___f_505_; uint8_t v___x_506_; 
v___x_500_ = lean_obj_once(&l_DPlan3_id0___closed__0, &l_DPlan3_id0___closed__0_once, _init_l_DPlan3_id0___closed__0);
v_fst_501_ = lean_ctor_get(v___x_500_, 0);
v_snd_502_ = lean_ctor_get(v___x_500_, 1);
lean_inc_n(v_snd_502_, 2);
lean_inc_n(v_fst_501_, 2);
lean_inc(v_A_496_);
v_ra_503_ = l_DPlan3_sumW___redArg(v_A_496_, v_fst_501_, v_snd_502_);
lean_inc(v_B_497_);
v_rb_504_ = l_DPlan3_sumW___redArg(v_B_497_, v_fst_501_, v_snd_502_);
v___f_505_ = lean_alloc_closure((void*)(l_DPlan3_splitIteD___redArg___lam__0___boxed), 9, 8);
lean_closure_set(v___f_505_, 0, v_ra_503_);
lean_closure_set(v___f_505_, 1, v_rb_504_);
lean_closure_set(v___f_505_, 2, v_K_494_);
lean_closure_set(v___f_505_, 3, v_e_498_);
lean_closure_set(v___f_505_, 4, v_certs_499_);
lean_closure_set(v___f_505_, 5, v_inst_493_);
lean_closure_set(v___f_505_, 6, v_A_496_);
lean_closure_set(v___f_505_, 7, v_B_497_);
v___x_506_ = l_List_all___redArg(v_L_495_, v___f_505_);
return v___x_506_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___redArg___boxed(lean_object* v_inst_507_, lean_object* v_K_508_, lean_object* v_L_509_, lean_object* v_A_510_, lean_object* v_B_511_, lean_object* v_e_512_, lean_object* v_certs_513_){
_start:
{
uint8_t v_res_514_; lean_object* v_r_515_; 
v_res_514_ = l_DPlan3_splitIteD___redArg(v_inst_507_, v_K_508_, v_L_509_, v_A_510_, v_B_511_, v_e_512_, v_certs_513_);
v_r_515_ = lean_box(v_res_514_);
return v_r_515_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteD(lean_object* v_Op_516_, lean_object* v_V_517_, lean_object* v_inst_518_, lean_object* v_K_519_, lean_object* v_L_520_, lean_object* v_A_521_, lean_object* v_B_522_, lean_object* v_e_523_, lean_object* v_certs_524_){
_start:
{
uint8_t v___x_525_; 
v___x_525_ = l_DPlan3_splitIteD___redArg(v_inst_518_, v_K_519_, v_L_520_, v_A_521_, v_B_522_, v_e_523_, v_certs_524_);
return v___x_525_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___boxed(lean_object* v_Op_526_, lean_object* v_V_527_, lean_object* v_inst_528_, lean_object* v_K_529_, lean_object* v_L_530_, lean_object* v_A_531_, lean_object* v_B_532_, lean_object* v_e_533_, lean_object* v_certs_534_){
_start:
{
uint8_t v_res_535_; lean_object* v_r_536_; 
v_res_535_ = l_DPlan3_splitIteD(v_Op_526_, v_V_527_, v_inst_528_, v_K_529_, v_L_530_, v_A_531_, v_B_532_, v_e_533_, v_certs_534_);
v_r_536_ = lean_box(v_res_535_);
return v_r_536_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl___redArg(lean_object* v_x_537_){
_start:
{
lean_object* v___x_538_; 
v___x_538_ = lean_obj_tag_nat(v_x_537_);
return v___x_538_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl___redArg___boxed(lean_object* v_x_539_){
_start:
{
lean_object* v_res_540_; 
v_res_540_ = l_DPlan3_PlanD_ctorIdx___impl___redArg(v_x_539_);
lean_dec_ref(v_x_539_);
return v_res_540_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl(lean_object* v_Op_541_, lean_object* v_V_542_, lean_object* v_K_543_, lean_object* v_x_544_){
_start:
{
lean_object* v___x_545_; 
v___x_545_ = lean_obj_tag_nat(v_x_544_);
return v___x_545_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorIdx___impl___boxed(lean_object* v_Op_546_, lean_object* v_V_547_, lean_object* v_K_548_, lean_object* v_x_549_){
_start:
{
lean_object* v_res_550_; 
v_res_550_ = l_DPlan3_PlanD_ctorIdx___impl(v_Op_546_, v_V_547_, v_K_548_, v_x_549_);
lean_dec_ref(v_x_549_);
lean_dec_ref(v_K_548_);
return v_res_550_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorElim___redArg(lean_object* v_t_551_, lean_object* v_k_552_){
_start:
{
switch(lean_obj_tag(v_t_551_))
{
case 2:
{
lean_object* v_a_553_; lean_object* v_a_554_; lean_object* v_a_555_; lean_object* v_a_556_; lean_object* v_a_557_; lean_object* v_a_558_; lean_object* v___x_559_; 
v_a_553_ = lean_ctor_get(v_t_551_, 0);
lean_inc(v_a_553_);
v_a_554_ = lean_ctor_get(v_t_551_, 1);
lean_inc(v_a_554_);
v_a_555_ = lean_ctor_get(v_t_551_, 2);
lean_inc(v_a_555_);
v_a_556_ = lean_ctor_get(v_t_551_, 3);
lean_inc_ref(v_a_556_);
v_a_557_ = lean_ctor_get(v_t_551_, 4);
lean_inc_ref(v_a_557_);
v_a_558_ = lean_ctor_get(v_t_551_, 5);
lean_inc(v_a_558_);
lean_dec_ref_known(v_t_551_, 6);
v___x_559_ = lean_apply_6(v_k_552_, v_a_553_, v_a_554_, v_a_555_, v_a_556_, v_a_557_, v_a_558_);
return v___x_559_;
}
case 3:
{
lean_object* v_a_560_; lean_object* v_a_561_; lean_object* v_a_562_; lean_object* v_a_563_; lean_object* v_a_564_; lean_object* v_a_565_; lean_object* v___x_566_; 
v_a_560_ = lean_ctor_get(v_t_551_, 0);
lean_inc(v_a_560_);
v_a_561_ = lean_ctor_get(v_t_551_, 1);
lean_inc(v_a_561_);
v_a_562_ = lean_ctor_get(v_t_551_, 2);
lean_inc(v_a_562_);
v_a_563_ = lean_ctor_get(v_t_551_, 3);
lean_inc_ref(v_a_563_);
v_a_564_ = lean_ctor_get(v_t_551_, 4);
lean_inc_ref(v_a_564_);
v_a_565_ = lean_ctor_get(v_t_551_, 5);
lean_inc(v_a_565_);
lean_dec_ref_known(v_t_551_, 6);
v___x_566_ = lean_apply_6(v_k_552_, v_a_560_, v_a_561_, v_a_562_, v_a_563_, v_a_564_, v_a_565_);
return v___x_566_;
}
case 4:
{
lean_object* v_a_567_; lean_object* v_a_568_; lean_object* v_a_569_; lean_object* v_a_570_; lean_object* v_a_571_; lean_object* v_a_572_; lean_object* v_a_573_; lean_object* v___x_574_; 
v_a_567_ = lean_ctor_get(v_t_551_, 0);
lean_inc(v_a_567_);
v_a_568_ = lean_ctor_get(v_t_551_, 1);
lean_inc(v_a_568_);
v_a_569_ = lean_ctor_get(v_t_551_, 2);
lean_inc(v_a_569_);
v_a_570_ = lean_ctor_get(v_t_551_, 3);
lean_inc_ref(v_a_570_);
v_a_571_ = lean_ctor_get(v_t_551_, 4);
lean_inc_ref(v_a_571_);
v_a_572_ = lean_ctor_get(v_t_551_, 5);
lean_inc_ref(v_a_572_);
v_a_573_ = lean_ctor_get(v_t_551_, 6);
lean_inc(v_a_573_);
lean_dec_ref_known(v_t_551_, 7);
v___x_574_ = lean_apply_7(v_k_552_, v_a_567_, v_a_568_, v_a_569_, v_a_570_, v_a_571_, v_a_572_, v_a_573_);
return v___x_574_;
}
default: 
{
lean_object* v_a_575_; lean_object* v_a_576_; lean_object* v_a_577_; lean_object* v___x_578_; 
v_a_575_ = lean_ctor_get(v_t_551_, 0);
lean_inc(v_a_575_);
v_a_576_ = lean_ctor_get(v_t_551_, 1);
lean_inc(v_a_576_);
v_a_577_ = lean_ctor_get(v_t_551_, 2);
lean_inc(v_a_577_);
lean_dec_ref(v_t_551_);
v___x_578_ = lean_apply_3(v_k_552_, v_a_575_, v_a_576_, v_a_577_);
return v___x_578_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorElim(lean_object* v_Op_579_, lean_object* v_V_580_, lean_object* v_K_581_, lean_object* v_motive_582_, lean_object* v_ctorIdx_583_, lean_object* v_t_584_, lean_object* v_h_585_, lean_object* v_k_586_){
_start:
{
lean_object* v___x_587_; 
v___x_587_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_584_, v_k_586_);
return v___x_587_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ctorElim___boxed(lean_object* v_Op_588_, lean_object* v_V_589_, lean_object* v_K_590_, lean_object* v_motive_591_, lean_object* v_ctorIdx_592_, lean_object* v_t_593_, lean_object* v_h_594_, lean_object* v_k_595_){
_start:
{
lean_object* v_res_596_; 
v_res_596_ = l_DPlan3_PlanD_ctorElim(v_Op_588_, v_V_589_, v_K_590_, v_motive_591_, v_ctorIdx_592_, v_t_593_, v_h_594_, v_k_595_);
lean_dec(v_ctorIdx_592_);
lean_dec_ref(v_K_590_);
return v_res_596_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_hole_elim___redArg(lean_object* v_t_597_, lean_object* v_hole_598_){
_start:
{
lean_object* v___x_599_; 
v___x_599_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_597_, v_hole_598_);
return v___x_599_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_hole_elim(lean_object* v_Op_600_, lean_object* v_V_601_, lean_object* v_K_602_, lean_object* v_motive_603_, lean_object* v_t_604_, lean_object* v_h_605_, lean_object* v_hole_606_){
_start:
{
lean_object* v___x_607_; 
v___x_607_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_604_, v_hole_606_);
return v___x_607_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_hole_elim___boxed(lean_object* v_Op_608_, lean_object* v_V_609_, lean_object* v_K_610_, lean_object* v_motive_611_, lean_object* v_t_612_, lean_object* v_h_613_, lean_object* v_hole_614_){
_start:
{
lean_object* v_res_615_; 
v_res_615_ = l_DPlan3_PlanD_hole_elim(v_Op_608_, v_V_609_, v_K_610_, v_motive_611_, v_t_612_, v_h_613_, v_hole_614_);
lean_dec_ref(v_K_610_);
return v_res_615_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_leaf_elim___redArg(lean_object* v_t_616_, lean_object* v_leaf_617_){
_start:
{
lean_object* v___x_618_; 
v___x_618_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_616_, v_leaf_617_);
return v___x_618_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_leaf_elim(lean_object* v_Op_619_, lean_object* v_V_620_, lean_object* v_K_621_, lean_object* v_motive_622_, lean_object* v_t_623_, lean_object* v_h_624_, lean_object* v_leaf_625_){
_start:
{
lean_object* v___x_626_; 
v___x_626_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_623_, v_leaf_625_);
return v___x_626_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_leaf_elim___boxed(lean_object* v_Op_627_, lean_object* v_V_628_, lean_object* v_K_629_, lean_object* v_motive_630_, lean_object* v_t_631_, lean_object* v_h_632_, lean_object* v_leaf_633_){
_start:
{
lean_object* v_res_634_; 
v_res_634_ = l_DPlan3_PlanD_leaf_elim(v_Op_627_, v_V_628_, v_K_629_, v_motive_630_, v_t_631_, v_h_632_, v_leaf_633_);
lean_dec_ref(v_K_629_);
return v_res_634_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_seq_elim___redArg(lean_object* v_t_635_, lean_object* v_seq_636_){
_start:
{
lean_object* v___x_637_; 
v___x_637_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_635_, v_seq_636_);
return v___x_637_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_seq_elim(lean_object* v_Op_638_, lean_object* v_V_639_, lean_object* v_K_640_, lean_object* v_motive_641_, lean_object* v_t_642_, lean_object* v_h_643_, lean_object* v_seq_644_){
_start:
{
lean_object* v___x_645_; 
v___x_645_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_642_, v_seq_644_);
return v___x_645_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_seq_elim___boxed(lean_object* v_Op_646_, lean_object* v_V_647_, lean_object* v_K_648_, lean_object* v_motive_649_, lean_object* v_t_650_, lean_object* v_h_651_, lean_object* v_seq_652_){
_start:
{
lean_object* v_res_653_; 
v_res_653_ = l_DPlan3_PlanD_seq_elim(v_Op_646_, v_V_647_, v_K_648_, v_motive_649_, v_t_650_, v_h_651_, v_seq_652_);
lean_dec_ref(v_K_648_);
return v_res_653_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_par_elim___redArg(lean_object* v_t_654_, lean_object* v_par_655_){
_start:
{
lean_object* v___x_656_; 
v___x_656_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_654_, v_par_655_);
return v___x_656_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_par_elim(lean_object* v_Op_657_, lean_object* v_V_658_, lean_object* v_K_659_, lean_object* v_motive_660_, lean_object* v_t_661_, lean_object* v_h_662_, lean_object* v_par_663_){
_start:
{
lean_object* v___x_664_; 
v___x_664_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_661_, v_par_663_);
return v___x_664_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_par_elim___boxed(lean_object* v_Op_665_, lean_object* v_V_666_, lean_object* v_K_667_, lean_object* v_motive_668_, lean_object* v_t_669_, lean_object* v_h_670_, lean_object* v_par_671_){
_start:
{
lean_object* v_res_672_; 
v_res_672_ = l_DPlan3_PlanD_par_elim(v_Op_665_, v_V_666_, v_K_667_, v_motive_668_, v_t_669_, v_h_670_, v_par_671_);
lean_dec_ref(v_K_667_);
return v_res_672_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ite_elim___redArg(lean_object* v_t_673_, lean_object* v_ite_674_){
_start:
{
lean_object* v___x_675_; 
v___x_675_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_673_, v_ite_674_);
return v___x_675_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ite_elim(lean_object* v_Op_676_, lean_object* v_V_677_, lean_object* v_K_678_, lean_object* v_motive_679_, lean_object* v_t_680_, lean_object* v_h_681_, lean_object* v_ite_682_){
_start:
{
lean_object* v___x_683_; 
v___x_683_ = l_DPlan3_PlanD_ctorElim___redArg(v_t_680_, v_ite_682_);
return v___x_683_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_ite_elim___boxed(lean_object* v_Op_684_, lean_object* v_V_685_, lean_object* v_K_686_, lean_object* v_motive_687_, lean_object* v_t_688_, lean_object* v_h_689_, lean_object* v_ite_690_){
_start:
{
lean_object* v_res_691_; 
v_res_691_ = l_DPlan3_PlanD_ite_elim(v_Op_684_, v_V_685_, v_K_686_, v_motive_687_, v_t_688_, v_h_689_, v_ite_690_);
lean_dec_ref(v_K_686_);
return v_res_691_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD___redArg(lean_object* v_x_692_){
_start:
{
lean_object* v_a_693_; 
v_a_693_ = lean_ctor_get(v_x_692_, 0);
lean_inc(v_a_693_);
return v_a_693_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD___redArg___boxed(lean_object* v_x_694_){
_start:
{
lean_object* v_res_695_; 
v_res_695_ = l_DPlan3_PlanD_wishD___redArg(v_x_694_);
lean_dec_ref(v_x_694_);
return v_res_695_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD(lean_object* v_Op_696_, lean_object* v_V_697_, lean_object* v_K_698_, lean_object* v_x_699_){
_start:
{
lean_object* v_a_700_; 
v_a_700_ = lean_ctor_get(v_x_699_, 0);
lean_inc(v_a_700_);
return v_a_700_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wishD___boxed(lean_object* v_Op_701_, lean_object* v_V_702_, lean_object* v_K_703_, lean_object* v_x_704_){
_start:
{
lean_object* v_res_705_; 
v_res_705_ = l_DPlan3_PlanD_wishD(v_Op_701_, v_V_702_, v_K_703_, v_x_704_);
lean_dec_ref(v_x_704_);
lean_dec_ref(v_K_703_);
return v_res_705_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_rdD___redArg(lean_object* v_K_706_, lean_object* v_x_707_){
_start:
{
lean_object* v_p_709_; lean_object* v_q_710_; 
switch(lean_obj_tag(v_x_707_))
{
case 0:
{
lean_object* v_a_714_; 
lean_dec_ref(v_K_706_);
v_a_714_ = lean_ctor_get(v_x_707_, 1);
lean_inc(v_a_714_);
lean_dec_ref_known(v_x_707_, 3);
return v_a_714_;
}
case 1:
{
lean_object* v_a_715_; lean_object* v___x_716_; lean_object* v___x_717_; 
v_a_715_ = lean_ctor_get(v_x_707_, 1);
lean_inc(v_a_715_);
lean_dec_ref_known(v_x_707_, 3);
v___x_716_ = l_Bridge3_Calc_G___redArg(v_K_706_);
v___x_717_ = l_World3_rd(v___x_716_, v_a_715_);
return v___x_717_;
}
case 4:
{
lean_object* v_a_718_; lean_object* v_a_719_; lean_object* v_a_720_; lean_object* v___x_721_; lean_object* v___x_722_; lean_object* v___x_723_; lean_object* v___x_724_; lean_object* v___x_725_; 
v_a_718_ = lean_ctor_get(v_x_707_, 3);
lean_inc_ref(v_a_718_);
v_a_719_ = lean_ctor_get(v_x_707_, 4);
lean_inc_ref(v_a_719_);
v_a_720_ = lean_ctor_get(v_x_707_, 5);
lean_inc_ref(v_a_720_);
lean_dec_ref_known(v_x_707_, 7);
v___x_721_ = l_TmLang_vars___redArg(v_a_718_);
lean_dec_ref(v_a_718_);
lean_inc_ref(v_K_706_);
v___x_722_ = l_DPlan3_PlanD_rdD___redArg(v_K_706_, v_a_719_);
v___x_723_ = l_DPlan3_PlanD_rdD___redArg(v_K_706_, v_a_720_);
v___x_724_ = l_List_appendTR___redArg(v___x_722_, v___x_723_);
v___x_725_ = l_List_appendTR___redArg(v___x_721_, v___x_724_);
return v___x_725_;
}
default: 
{
lean_object* v_a_726_; lean_object* v_a_727_; 
v_a_726_ = lean_ctor_get(v_x_707_, 3);
lean_inc_ref(v_a_726_);
v_a_727_ = lean_ctor_get(v_x_707_, 4);
lean_inc_ref(v_a_727_);
lean_dec_ref(v_x_707_);
v_p_709_ = v_a_726_;
v_q_710_ = v_a_727_;
goto v___jp_708_;
}
}
v___jp_708_:
{
lean_object* v___x_711_; lean_object* v___x_712_; lean_object* v___x_713_; 
lean_inc_ref(v_K_706_);
v___x_711_ = l_DPlan3_PlanD_rdD___redArg(v_K_706_, v_p_709_);
v___x_712_ = l_DPlan3_PlanD_rdD___redArg(v_K_706_, v_q_710_);
v___x_713_ = l_List_appendTR___redArg(v___x_711_, v___x_712_);
return v___x_713_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_rdD(lean_object* v_Op_728_, lean_object* v_V_729_, lean_object* v_K_730_, lean_object* v_x_731_){
_start:
{
lean_object* v___x_732_; 
v___x_732_ = l_DPlan3_PlanD_rdD___redArg(v_K_730_, v_x_731_);
return v___x_732_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wrD___redArg(lean_object* v_x_733_){
_start:
{
lean_object* v_p_735_; lean_object* v_q_736_; 
switch(lean_obj_tag(v_x_733_))
{
case 0:
{
lean_object* v_a_740_; 
v_a_740_ = lean_ctor_get(v_x_733_, 2);
lean_inc(v_a_740_);
lean_dec_ref_known(v_x_733_, 3);
return v_a_740_;
}
case 1:
{
lean_object* v_a_741_; lean_object* v___x_742_; 
v_a_741_ = lean_ctor_get(v_x_733_, 1);
lean_inc(v_a_741_);
lean_dec_ref_known(v_x_733_, 3);
v___x_742_ = l_World3_wr___redArg(v_a_741_);
return v___x_742_;
}
case 4:
{
lean_object* v_a_743_; lean_object* v_a_744_; lean_object* v___x_745_; lean_object* v___x_746_; lean_object* v___x_747_; 
v_a_743_ = lean_ctor_get(v_x_733_, 4);
lean_inc_ref(v_a_743_);
v_a_744_ = lean_ctor_get(v_x_733_, 5);
lean_inc_ref(v_a_744_);
lean_dec_ref_known(v_x_733_, 7);
v___x_745_ = l_DPlan3_PlanD_wrD___redArg(v_a_743_);
v___x_746_ = l_DPlan3_PlanD_wrD___redArg(v_a_744_);
v___x_747_ = l_List_appendTR___redArg(v___x_745_, v___x_746_);
return v___x_747_;
}
default: 
{
lean_object* v_a_748_; lean_object* v_a_749_; 
v_a_748_ = lean_ctor_get(v_x_733_, 3);
lean_inc_ref(v_a_748_);
v_a_749_ = lean_ctor_get(v_x_733_, 4);
lean_inc_ref(v_a_749_);
lean_dec_ref(v_x_733_);
v_p_735_ = v_a_748_;
v_q_736_ = v_a_749_;
goto v___jp_734_;
}
}
v___jp_734_:
{
lean_object* v___x_737_; lean_object* v___x_738_; lean_object* v___x_739_; 
v___x_737_ = l_DPlan3_PlanD_wrD___redArg(v_p_735_);
v___x_738_ = l_DPlan3_PlanD_wrD___redArg(v_q_736_);
v___x_739_ = l_List_appendTR___redArg(v___x_737_, v___x_738_);
return v___x_739_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wrD(lean_object* v_Op_750_, lean_object* v_V_751_, lean_object* v_K_752_, lean_object* v_x_753_){
_start:
{
lean_object* v___x_754_; 
v___x_754_ = l_DPlan3_PlanD_wrD___redArg(v_x_753_);
return v___x_754_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_wrD___boxed(lean_object* v_Op_755_, lean_object* v_V_756_, lean_object* v_K_757_, lean_object* v_x_758_){
_start:
{
lean_object* v_res_759_; 
v_res_759_ = l_DPlan3_PlanD_wrD(v_Op_755_, v_V_756_, v_K_757_, v_x_758_);
lean_dec_ref(v_K_757_);
return v_res_759_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP___redArg(lean_object* v_x_760_){
_start:
{
switch(lean_obj_tag(v_x_760_))
{
case 0:
{
lean_object* v_a_761_; lean_object* v_a_762_; lean_object* v___x_763_; 
v_a_761_ = lean_ctor_get(v_x_760_, 1);
v_a_762_ = lean_ctor_get(v_x_760_, 2);
lean_inc(v_a_762_);
lean_inc(v_a_761_);
v___x_763_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_763_, 0, v_a_761_);
lean_ctor_set(v___x_763_, 1, v_a_762_);
return v___x_763_;
}
case 1:
{
lean_object* v_a_764_; lean_object* v___x_765_; 
v_a_764_ = lean_ctor_get(v_x_760_, 1);
lean_inc(v_a_764_);
v___x_765_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_765_, 0, v_a_764_);
return v___x_765_;
}
case 2:
{
lean_object* v_a_766_; lean_object* v_a_767_; lean_object* v___x_768_; lean_object* v___x_769_; lean_object* v___x_770_; 
v_a_766_ = lean_ctor_get(v_x_760_, 3);
v_a_767_ = lean_ctor_get(v_x_760_, 4);
v___x_768_ = l_DPlan3_PlanD_toP___redArg(v_a_766_);
v___x_769_ = l_DPlan3_PlanD_toP___redArg(v_a_767_);
v___x_770_ = lean_alloc_ctor(2, 2, 0);
lean_ctor_set(v___x_770_, 0, v___x_768_);
lean_ctor_set(v___x_770_, 1, v___x_769_);
return v___x_770_;
}
case 3:
{
lean_object* v_a_771_; lean_object* v_a_772_; lean_object* v___x_773_; lean_object* v___x_774_; lean_object* v___x_775_; 
v_a_771_ = lean_ctor_get(v_x_760_, 3);
v_a_772_ = lean_ctor_get(v_x_760_, 4);
v___x_773_ = l_DPlan3_PlanD_toP___redArg(v_a_771_);
v___x_774_ = l_DPlan3_PlanD_toP___redArg(v_a_772_);
v___x_775_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_775_, 0, v___x_773_);
lean_ctor_set(v___x_775_, 1, v___x_774_);
return v___x_775_;
}
default: 
{
lean_object* v_a_776_; lean_object* v_a_777_; lean_object* v_a_778_; lean_object* v___x_779_; lean_object* v___x_780_; lean_object* v___x_781_; 
v_a_776_ = lean_ctor_get(v_x_760_, 3);
v_a_777_ = lean_ctor_get(v_x_760_, 4);
v_a_778_ = lean_ctor_get(v_x_760_, 5);
v___x_779_ = l_DPlan3_PlanD_toP___redArg(v_a_777_);
v___x_780_ = l_DPlan3_PlanD_toP___redArg(v_a_778_);
lean_inc_ref(v_a_776_);
v___x_781_ = lean_alloc_ctor(4, 3, 0);
lean_ctor_set(v___x_781_, 0, v_a_776_);
lean_ctor_set(v___x_781_, 1, v___x_779_);
lean_ctor_set(v___x_781_, 2, v___x_780_);
return v___x_781_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP___redArg___boxed(lean_object* v_x_782_){
_start:
{
lean_object* v_res_783_; 
v_res_783_ = l_DPlan3_PlanD_toP___redArg(v_x_782_);
lean_dec_ref(v_x_782_);
return v_res_783_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP(lean_object* v_Op_784_, lean_object* v_V_785_, lean_object* v_K_786_, lean_object* v_x_787_){
_start:
{
lean_object* v___x_788_; 
v___x_788_ = l_DPlan3_PlanD_toP___redArg(v_x_787_);
return v___x_788_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_toP___boxed(lean_object* v_Op_789_, lean_object* v_V_790_, lean_object* v_K_791_, lean_object* v_x_792_){
_start:
{
lean_object* v_res_793_; 
v_res_793_ = l_DPlan3_PlanD_toP(v_Op_789_, v_V_790_, v_K_791_, v_x_792_);
lean_dec_ref(v_x_792_);
lean_dec_ref(v_K_791_);
return v_res_793_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__1___redArg(lean_object* v_K_794_, lean_object* v_p_795_, uint8_t v___x_796_, lean_object* v_x_797_){
_start:
{
if (lean_obj_tag(v_x_797_) == 0)
{
uint8_t v___x_798_; 
lean_dec_ref(v_p_795_);
lean_dec_ref(v_K_794_);
v___x_798_ = 1;
return v___x_798_;
}
else
{
lean_object* v_head_799_; lean_object* v_tail_800_; lean_object* v___x_801_; uint8_t v___x_802_; 
v_head_799_ = lean_ctor_get(v_x_797_, 0);
v_tail_800_ = lean_ctor_get(v_x_797_, 1);
lean_inc_ref(v_p_795_);
lean_inc_ref(v_K_794_);
v___x_801_ = l_DPlan3_PlanD_rdD___redArg(v_K_794_, v_p_795_);
v___x_802_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_799_, v___x_801_);
lean_dec(v___x_801_);
if (v___x_802_ == 0)
{
if (v___x_796_ == 0)
{
lean_dec_ref(v_p_795_);
lean_dec_ref(v_K_794_);
return v___x_796_;
}
else
{
v_x_797_ = v_tail_800_;
goto _start;
}
}
else
{
uint8_t v___x_804_; 
lean_dec_ref(v_p_795_);
lean_dec_ref(v_K_794_);
v___x_804_ = 0;
return v___x_804_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__1___redArg___boxed(lean_object* v_K_805_, lean_object* v_p_806_, lean_object* v___x_807_, lean_object* v_x_808_){
_start:
{
uint8_t v___x_164__boxed_809_; uint8_t v_res_810_; lean_object* v_r_811_; 
v___x_164__boxed_809_ = lean_unbox(v___x_807_);
v_res_810_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__1___redArg(v_K_805_, v_p_806_, v___x_164__boxed_809_, v_x_808_);
lean_dec(v_x_808_);
v_r_811_ = lean_box(v_res_810_);
return v_r_811_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__0___redArg(lean_object* v_K_812_, lean_object* v_q_813_, lean_object* v_x_814_){
_start:
{
if (lean_obj_tag(v_x_814_) == 0)
{
uint8_t v___x_815_; 
lean_dec_ref(v_q_813_);
lean_dec_ref(v_K_812_);
v___x_815_ = 1;
return v___x_815_;
}
else
{
lean_object* v_head_816_; lean_object* v_tail_817_; lean_object* v___x_818_; uint8_t v___x_819_; 
v_head_816_ = lean_ctor_get(v_x_814_, 0);
v_tail_817_ = lean_ctor_get(v_x_814_, 1);
lean_inc_ref(v_q_813_);
lean_inc_ref(v_K_812_);
v___x_818_ = l_DPlan3_PlanD_rdD___redArg(v_K_812_, v_q_813_);
v___x_819_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_816_, v___x_818_);
lean_dec(v___x_818_);
if (v___x_819_ == 0)
{
lean_object* v___x_820_; uint8_t v___x_821_; 
lean_inc_ref(v_q_813_);
v___x_820_ = l_DPlan3_PlanD_wrD___redArg(v_q_813_);
v___x_821_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_816_, v___x_820_);
lean_dec(v___x_820_);
if (v___x_821_ == 0)
{
v_x_814_ = v_tail_817_;
goto _start;
}
else
{
lean_dec_ref(v_q_813_);
lean_dec_ref(v_K_812_);
return v___x_819_;
}
}
else
{
uint8_t v___x_823_; 
lean_dec_ref(v_q_813_);
lean_dec_ref(v_K_812_);
v___x_823_ = 0;
return v___x_823_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__0___redArg___boxed(lean_object* v_K_824_, lean_object* v_q_825_, lean_object* v_x_826_){
_start:
{
uint8_t v_res_827_; lean_object* v_r_828_; 
v_res_827_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__0___redArg(v_K_824_, v_q_825_, v_x_826_);
lean_dec(v_x_826_);
v_r_828_ = lean_box(v_res_827_);
return v_r_828_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepB___redArg(lean_object* v_K_829_, lean_object* v_p_830_, lean_object* v_q_831_){
_start:
{
lean_object* v___x_832_; uint8_t v___x_833_; 
lean_inc_ref(v_p_830_);
v___x_832_ = l_DPlan3_PlanD_wrD___redArg(v_p_830_);
lean_inc_ref(v_q_831_);
lean_inc_ref(v_K_829_);
v___x_833_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__0___redArg(v_K_829_, v_q_831_, v___x_832_);
lean_dec(v___x_832_);
if (v___x_833_ == 0)
{
lean_dec_ref(v_q_831_);
lean_dec_ref(v_p_830_);
lean_dec_ref(v_K_829_);
return v___x_833_;
}
else
{
lean_object* v___x_834_; uint8_t v___x_835_; 
v___x_834_ = l_DPlan3_PlanD_wrD___redArg(v_q_831_);
v___x_835_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__1___redArg(v_K_829_, v_p_830_, v___x_833_, v___x_834_);
lean_dec(v___x_834_);
return v___x_835_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepB___redArg___boxed(lean_object* v_K_836_, lean_object* v_p_837_, lean_object* v_q_838_){
_start:
{
uint8_t v_res_839_; lean_object* v_r_840_; 
v_res_839_ = l_DPlan3_PlanD_indepB___redArg(v_K_836_, v_p_837_, v_q_838_);
v_r_840_ = lean_box(v_res_839_);
return v_r_840_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepB(lean_object* v_Op_841_, lean_object* v_V_842_, lean_object* v_K_843_, lean_object* v_p_844_, lean_object* v_q_845_){
_start:
{
uint8_t v___x_846_; 
v___x_846_ = l_DPlan3_PlanD_indepB___redArg(v_K_843_, v_p_844_, v_q_845_);
return v___x_846_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepB___boxed(lean_object* v_Op_847_, lean_object* v_V_848_, lean_object* v_K_849_, lean_object* v_p_850_, lean_object* v_q_851_){
_start:
{
uint8_t v_res_852_; lean_object* v_r_853_; 
v_res_852_ = l_DPlan3_PlanD_indepB(v_Op_847_, v_V_848_, v_K_849_, v_p_850_, v_q_851_);
v_r_853_ = lean_box(v_res_852_);
return v_r_853_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__0(lean_object* v_Op_854_, lean_object* v_V_855_, lean_object* v_K_856_, lean_object* v_q_857_, lean_object* v_x_858_){
_start:
{
uint8_t v___x_859_; 
v___x_859_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__0___redArg(v_K_856_, v_q_857_, v_x_858_);
return v___x_859_;
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__0___boxed(lean_object* v_Op_860_, lean_object* v_V_861_, lean_object* v_K_862_, lean_object* v_q_863_, lean_object* v_x_864_){
_start:
{
uint8_t v_res_865_; lean_object* v_r_866_; 
v_res_865_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__0(v_Op_860_, v_V_861_, v_K_862_, v_q_863_, v_x_864_);
lean_dec(v_x_864_);
v_r_866_ = lean_box(v_res_865_);
return v_r_866_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepB_spec__1(lean_object* v_Op_867_, lean_object* v_V_868_, lean_object* v_K_869_, lean_object* v_p_870_, uint8_t v___x_871_, lean_object* v_x_872_){
_start:
{
uint8_t v___x_873_; 
v___x_873_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__1___redArg(v_K_869_, v_p_870_, v___x_871_, v_x_872_);
return v___x_873_;
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepB_spec__1___boxed(lean_object* v_Op_874_, lean_object* v_V_875_, lean_object* v_K_876_, lean_object* v_p_877_, lean_object* v___x_878_, lean_object* v_x_879_){
_start:
{
uint8_t v___x_220__boxed_880_; uint8_t v_res_881_; lean_object* v_r_882_; 
v___x_220__boxed_880_ = lean_unbox(v___x_878_);
v_res_881_ = l_List_all___at___00DPlan3_PlanD_indepB_spec__1(v_Op_874_, v_V_875_, v_K_876_, v_p_877_, v___x_220__boxed_880_, v_x_879_);
lean_dec(v_x_879_);
v_r_882_ = lean_box(v_res_881_);
return v_r_882_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD___redArg(lean_object* v_inst_883_, lean_object* v_K_884_, lean_object* v_x_885_){
_start:
{
switch(lean_obj_tag(v_x_885_))
{
case 0:
{
uint8_t v___x_886_; 
lean_dec_ref_known(v_x_885_, 3);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
v___x_886_ = 1;
return v___x_886_;
}
case 1:
{
lean_object* v_a_887_; lean_object* v_a_888_; lean_object* v_a_889_; uint8_t v___x_890_; 
v_a_887_ = lean_ctor_get(v_x_885_, 0);
lean_inc(v_a_887_);
v_a_888_ = lean_ctor_get(v_x_885_, 1);
lean_inc(v_a_888_);
v_a_889_ = lean_ctor_get(v_x_885_, 2);
lean_inc(v_a_889_);
lean_dec_ref_known(v_x_885_, 3);
v___x_890_ = l_Obj3_validD___redArg(v_inst_883_, v_K_884_, v_a_887_, v_a_888_, v_a_889_);
return v___x_890_;
}
case 2:
{
lean_object* v_a_891_; lean_object* v_a_892_; lean_object* v_a_893_; lean_object* v_a_894_; lean_object* v_a_895_; lean_object* v_a_896_; uint8_t v___y_898_; lean_object* v___y_903_; lean_object* v_a_907_; 
v_a_891_ = lean_ctor_get(v_x_885_, 0);
lean_inc(v_a_891_);
v_a_892_ = lean_ctor_get(v_x_885_, 1);
lean_inc(v_a_892_);
v_a_893_ = lean_ctor_get(v_x_885_, 2);
lean_inc(v_a_893_);
v_a_894_ = lean_ctor_get(v_x_885_, 3);
lean_inc_ref(v_a_894_);
v_a_895_ = lean_ctor_get(v_x_885_, 4);
lean_inc_ref(v_a_895_);
v_a_896_ = lean_ctor_get(v_x_885_, 5);
lean_inc(v_a_896_);
lean_dec_ref_known(v_x_885_, 6);
v_a_907_ = lean_ctor_get(v_a_894_, 0);
lean_inc(v_a_907_);
v___y_903_ = v_a_907_;
goto v___jp_902_;
v___jp_897_:
{
if (v___y_898_ == 0)
{
lean_dec(v_a_896_);
lean_dec_ref(v_a_895_);
lean_dec_ref(v_a_894_);
lean_dec(v_a_893_);
lean_dec(v_a_892_);
lean_dec(v_a_891_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___y_898_;
}
else
{
uint8_t v___x_899_; 
lean_inc_ref(v_K_884_);
lean_inc_ref(v_inst_883_);
v___x_899_ = l_DPlan3_PlanD_okD___redArg(v_inst_883_, v_K_884_, v_a_894_);
if (v___x_899_ == 0)
{
lean_dec(v_a_896_);
lean_dec_ref(v_a_895_);
lean_dec(v_a_893_);
lean_dec(v_a_892_);
lean_dec(v_a_891_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_899_;
}
else
{
uint8_t v___x_900_; 
lean_inc_ref(v_K_884_);
lean_inc_ref(v_inst_883_);
v___x_900_ = l_DPlan3_PlanD_okD___redArg(v_inst_883_, v_K_884_, v_a_895_);
if (v___x_900_ == 0)
{
lean_dec(v_a_896_);
lean_dec(v_a_893_);
lean_dec(v_a_892_);
lean_dec(v_a_891_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_900_;
}
else
{
uint8_t v___x_901_; 
v___x_901_ = l_DPlan3_splitSeqD___redArg(v_inst_883_, v_K_884_, v_a_891_, v_a_892_, v_a_893_, v_a_896_);
return v___x_901_;
}
}
}
}
v___jp_902_:
{
uint8_t v___x_904_; 
lean_inc(v_a_892_);
lean_inc_ref(v_inst_883_);
v___x_904_ = l_DPlan3_wishBeq___redArg(v_inst_883_, v___y_903_, v_a_892_);
if (v___x_904_ == 0)
{
lean_dec(v_a_896_);
lean_dec_ref(v_a_895_);
lean_dec_ref(v_a_894_);
lean_dec(v_a_893_);
lean_dec(v_a_892_);
lean_dec(v_a_891_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_904_;
}
else
{
lean_object* v_a_905_; uint8_t v___x_906_; 
v_a_905_ = lean_ctor_get(v_a_895_, 0);
lean_inc(v_a_893_);
lean_inc(v_a_905_);
lean_inc_ref(v_inst_883_);
v___x_906_ = l_DPlan3_wishBeq___redArg(v_inst_883_, v_a_905_, v_a_893_);
v___y_898_ = v___x_906_;
goto v___jp_897_;
}
}
}
case 3:
{
lean_object* v_a_908_; lean_object* v_a_909_; lean_object* v_a_910_; lean_object* v_a_911_; lean_object* v_a_912_; lean_object* v_a_913_; uint8_t v___y_915_; lean_object* v___y_921_; lean_object* v_a_925_; 
v_a_908_ = lean_ctor_get(v_x_885_, 0);
lean_inc(v_a_908_);
v_a_909_ = lean_ctor_get(v_x_885_, 1);
lean_inc(v_a_909_);
v_a_910_ = lean_ctor_get(v_x_885_, 2);
lean_inc(v_a_910_);
v_a_911_ = lean_ctor_get(v_x_885_, 3);
lean_inc_ref(v_a_911_);
v_a_912_ = lean_ctor_get(v_x_885_, 4);
lean_inc_ref(v_a_912_);
v_a_913_ = lean_ctor_get(v_x_885_, 5);
lean_inc(v_a_913_);
lean_dec_ref_known(v_x_885_, 6);
v_a_925_ = lean_ctor_get(v_a_911_, 0);
lean_inc(v_a_925_);
v___y_921_ = v_a_925_;
goto v___jp_920_;
v___jp_914_:
{
if (v___y_915_ == 0)
{
lean_dec(v_a_913_);
lean_dec_ref(v_a_912_);
lean_dec_ref(v_a_911_);
lean_dec(v_a_910_);
lean_dec(v_a_909_);
lean_dec(v_a_908_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___y_915_;
}
else
{
uint8_t v___x_916_; 
lean_inc_ref(v_a_911_);
lean_inc_ref(v_K_884_);
lean_inc_ref(v_inst_883_);
v___x_916_ = l_DPlan3_PlanD_okD___redArg(v_inst_883_, v_K_884_, v_a_911_);
if (v___x_916_ == 0)
{
lean_dec(v_a_913_);
lean_dec_ref(v_a_912_);
lean_dec_ref(v_a_911_);
lean_dec(v_a_910_);
lean_dec(v_a_909_);
lean_dec(v_a_908_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_916_;
}
else
{
uint8_t v___x_917_; 
lean_inc_ref(v_a_912_);
lean_inc_ref(v_K_884_);
lean_inc_ref(v_inst_883_);
v___x_917_ = l_DPlan3_PlanD_okD___redArg(v_inst_883_, v_K_884_, v_a_912_);
if (v___x_917_ == 0)
{
lean_dec(v_a_913_);
lean_dec_ref(v_a_912_);
lean_dec_ref(v_a_911_);
lean_dec(v_a_910_);
lean_dec(v_a_909_);
lean_dec(v_a_908_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_917_;
}
else
{
uint8_t v___x_918_; 
lean_inc_ref(v_K_884_);
v___x_918_ = l_DPlan3_PlanD_indepB___redArg(v_K_884_, v_a_911_, v_a_912_);
if (v___x_918_ == 0)
{
lean_dec(v_a_913_);
lean_dec(v_a_910_);
lean_dec(v_a_909_);
lean_dec(v_a_908_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_918_;
}
else
{
uint8_t v___x_919_; 
v___x_919_ = l_DPlan3_splitSeqD___redArg(v_inst_883_, v_K_884_, v_a_908_, v_a_909_, v_a_910_, v_a_913_);
return v___x_919_;
}
}
}
}
}
v___jp_920_:
{
uint8_t v___x_922_; 
lean_inc(v_a_909_);
lean_inc_ref(v_inst_883_);
v___x_922_ = l_DPlan3_wishBeq___redArg(v_inst_883_, v___y_921_, v_a_909_);
if (v___x_922_ == 0)
{
lean_dec(v_a_913_);
lean_dec_ref(v_a_912_);
lean_dec_ref(v_a_911_);
lean_dec(v_a_910_);
lean_dec(v_a_909_);
lean_dec(v_a_908_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_922_;
}
else
{
lean_object* v_a_923_; uint8_t v___x_924_; 
v_a_923_ = lean_ctor_get(v_a_912_, 0);
lean_inc(v_a_910_);
lean_inc(v_a_923_);
lean_inc_ref(v_inst_883_);
v___x_924_ = l_DPlan3_wishBeq___redArg(v_inst_883_, v_a_923_, v_a_910_);
v___y_915_ = v___x_924_;
goto v___jp_914_;
}
}
}
default: 
{
lean_object* v_a_926_; lean_object* v_a_927_; lean_object* v_a_928_; lean_object* v_a_929_; lean_object* v_a_930_; lean_object* v_a_931_; lean_object* v_a_932_; uint8_t v___y_934_; lean_object* v___y_939_; lean_object* v_a_943_; 
v_a_926_ = lean_ctor_get(v_x_885_, 0);
lean_inc(v_a_926_);
v_a_927_ = lean_ctor_get(v_x_885_, 1);
lean_inc(v_a_927_);
v_a_928_ = lean_ctor_get(v_x_885_, 2);
lean_inc(v_a_928_);
v_a_929_ = lean_ctor_get(v_x_885_, 3);
lean_inc_ref(v_a_929_);
v_a_930_ = lean_ctor_get(v_x_885_, 4);
lean_inc_ref(v_a_930_);
v_a_931_ = lean_ctor_get(v_x_885_, 5);
lean_inc_ref(v_a_931_);
v_a_932_ = lean_ctor_get(v_x_885_, 6);
lean_inc(v_a_932_);
lean_dec_ref_known(v_x_885_, 7);
v_a_943_ = lean_ctor_get(v_a_930_, 0);
lean_inc(v_a_943_);
v___y_939_ = v_a_943_;
goto v___jp_938_;
v___jp_933_:
{
if (v___y_934_ == 0)
{
lean_dec(v_a_932_);
lean_dec_ref(v_a_931_);
lean_dec_ref(v_a_930_);
lean_dec_ref(v_a_929_);
lean_dec(v_a_928_);
lean_dec(v_a_927_);
lean_dec(v_a_926_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___y_934_;
}
else
{
uint8_t v___x_935_; 
lean_inc_ref(v_K_884_);
lean_inc_ref(v_inst_883_);
v___x_935_ = l_DPlan3_PlanD_okD___redArg(v_inst_883_, v_K_884_, v_a_930_);
if (v___x_935_ == 0)
{
lean_dec(v_a_932_);
lean_dec_ref(v_a_931_);
lean_dec_ref(v_a_929_);
lean_dec(v_a_928_);
lean_dec(v_a_927_);
lean_dec(v_a_926_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_935_;
}
else
{
uint8_t v___x_936_; 
lean_inc_ref(v_K_884_);
lean_inc_ref(v_inst_883_);
v___x_936_ = l_DPlan3_PlanD_okD___redArg(v_inst_883_, v_K_884_, v_a_931_);
if (v___x_936_ == 0)
{
lean_dec(v_a_932_);
lean_dec_ref(v_a_929_);
lean_dec(v_a_928_);
lean_dec(v_a_927_);
lean_dec(v_a_926_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_936_;
}
else
{
uint8_t v___x_937_; 
v___x_937_ = l_DPlan3_splitIteD___redArg(v_inst_883_, v_K_884_, v_a_926_, v_a_927_, v_a_928_, v_a_929_, v_a_932_);
return v___x_937_;
}
}
}
}
v___jp_938_:
{
uint8_t v___x_940_; 
lean_inc(v_a_927_);
lean_inc_ref(v_inst_883_);
v___x_940_ = l_DPlan3_wishBeq___redArg(v_inst_883_, v___y_939_, v_a_927_);
if (v___x_940_ == 0)
{
lean_dec(v_a_932_);
lean_dec_ref(v_a_931_);
lean_dec_ref(v_a_930_);
lean_dec_ref(v_a_929_);
lean_dec(v_a_928_);
lean_dec(v_a_927_);
lean_dec(v_a_926_);
lean_dec_ref(v_K_884_);
lean_dec_ref(v_inst_883_);
return v___x_940_;
}
else
{
lean_object* v_a_941_; uint8_t v___x_942_; 
v_a_941_ = lean_ctor_get(v_a_931_, 0);
lean_inc(v_a_928_);
lean_inc(v_a_941_);
lean_inc_ref(v_inst_883_);
v___x_942_ = l_DPlan3_wishBeq___redArg(v_inst_883_, v_a_941_, v_a_928_);
v___y_934_ = v___x_942_;
goto v___jp_933_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___redArg___boxed(lean_object* v_inst_944_, lean_object* v_K_945_, lean_object* v_x_946_){
_start:
{
uint8_t v_res_947_; lean_object* v_r_948_; 
v_res_947_ = l_DPlan3_PlanD_okD___redArg(v_inst_944_, v_K_945_, v_x_946_);
v_r_948_ = lean_box(v_res_947_);
return v_r_948_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD(lean_object* v_Op_949_, lean_object* v_V_950_, lean_object* v_inst_951_, lean_object* v_K_952_, lean_object* v_x_953_){
_start:
{
uint8_t v___x_954_; 
v___x_954_ = l_DPlan3_PlanD_okD___redArg(v_inst_951_, v_K_952_, v_x_953_);
return v___x_954_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___boxed(lean_object* v_Op_955_, lean_object* v_V_956_, lean_object* v_inst_957_, lean_object* v_K_958_, lean_object* v_x_959_){
_start:
{
uint8_t v_res_960_; lean_object* v_r_961_; 
v_res_960_ = l_DPlan3_PlanD_okD(v_Op_955_, v_V_956_, v_inst_957_, v_K_958_, v_x_959_);
v_r_961_ = lean_box(v_res_960_);
return v_r_961_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt___redArg(lean_object* v_x_962_, lean_object* v_x_963_){
_start:
{
if (lean_obj_tag(v_x_963_) == 0)
{
lean_object* v___x_964_; 
v___x_964_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_964_, 0, v_x_962_);
return v___x_964_;
}
else
{
lean_object* v_head_965_; uint8_t v___x_966_; 
v_head_965_ = lean_ctor_get(v_x_963_, 0);
v___x_966_ = lean_unbox(v_head_965_);
if (v___x_966_ == 0)
{
switch(lean_obj_tag(v_x_962_))
{
case 2:
{
lean_object* v_tail_967_; lean_object* v_a_968_; 
v_tail_967_ = lean_ctor_get(v_x_963_, 1);
v_a_968_ = lean_ctor_get(v_x_962_, 3);
lean_inc_ref(v_a_968_);
lean_dec_ref_known(v_x_962_, 6);
v_x_962_ = v_a_968_;
v_x_963_ = v_tail_967_;
goto _start;
}
case 3:
{
lean_object* v_tail_970_; lean_object* v_a_971_; 
v_tail_970_ = lean_ctor_get(v_x_963_, 1);
v_a_971_ = lean_ctor_get(v_x_962_, 3);
lean_inc_ref(v_a_971_);
lean_dec_ref_known(v_x_962_, 6);
v_x_962_ = v_a_971_;
v_x_963_ = v_tail_970_;
goto _start;
}
case 4:
{
lean_object* v_tail_973_; lean_object* v_a_974_; 
v_tail_973_ = lean_ctor_get(v_x_963_, 1);
v_a_974_ = lean_ctor_get(v_x_962_, 4);
lean_inc_ref(v_a_974_);
lean_dec_ref_known(v_x_962_, 7);
v_x_962_ = v_a_974_;
v_x_963_ = v_tail_973_;
goto _start;
}
default: 
{
lean_object* v___x_976_; 
lean_dec_ref(v_x_962_);
v___x_976_ = lean_box(0);
return v___x_976_;
}
}
}
else
{
switch(lean_obj_tag(v_x_962_))
{
case 2:
{
lean_object* v_tail_977_; lean_object* v_a_978_; 
v_tail_977_ = lean_ctor_get(v_x_963_, 1);
v_a_978_ = lean_ctor_get(v_x_962_, 4);
lean_inc_ref(v_a_978_);
lean_dec_ref_known(v_x_962_, 6);
v_x_962_ = v_a_978_;
v_x_963_ = v_tail_977_;
goto _start;
}
case 3:
{
lean_object* v_tail_980_; lean_object* v_a_981_; 
v_tail_980_ = lean_ctor_get(v_x_963_, 1);
v_a_981_ = lean_ctor_get(v_x_962_, 4);
lean_inc_ref(v_a_981_);
lean_dec_ref_known(v_x_962_, 6);
v_x_962_ = v_a_981_;
v_x_963_ = v_tail_980_;
goto _start;
}
case 4:
{
lean_object* v_tail_983_; lean_object* v_a_984_; 
v_tail_983_ = lean_ctor_get(v_x_963_, 1);
v_a_984_ = lean_ctor_get(v_x_962_, 5);
lean_inc_ref(v_a_984_);
lean_dec_ref_known(v_x_962_, 7);
v_x_962_ = v_a_984_;
v_x_963_ = v_tail_983_;
goto _start;
}
default: 
{
lean_object* v___x_986_; 
lean_dec_ref(v_x_962_);
v___x_986_ = lean_box(0);
return v___x_986_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt___redArg___boxed(lean_object* v_x_987_, lean_object* v_x_988_){
_start:
{
lean_object* v_res_989_; 
v_res_989_ = l_DPlan3_PlanD_getAt___redArg(v_x_987_, v_x_988_);
lean_dec(v_x_988_);
return v_res_989_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt(lean_object* v_Op_990_, lean_object* v_V_991_, lean_object* v_K_992_, lean_object* v_x_993_, lean_object* v_x_994_){
_start:
{
lean_object* v___x_995_; 
v___x_995_ = l_DPlan3_PlanD_getAt___redArg(v_x_993_, v_x_994_);
return v___x_995_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_getAt___boxed(lean_object* v_Op_996_, lean_object* v_V_997_, lean_object* v_K_998_, lean_object* v_x_999_, lean_object* v_x_1000_){
_start:
{
lean_object* v_res_1001_; 
v_res_1001_ = l_DPlan3_PlanD_getAt(v_Op_996_, v_V_997_, v_K_998_, v_x_999_, v_x_1000_);
lean_dec(v_x_1000_);
lean_dec_ref(v_K_998_);
return v_res_1001_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt___redArg(lean_object* v_x_1002_, lean_object* v_x_1003_, lean_object* v_x_1004_){
_start:
{
if (lean_obj_tag(v_x_1003_) == 0)
{
lean_dec_ref(v_x_1002_);
lean_inc_ref(v_x_1004_);
return v_x_1004_;
}
else
{
lean_object* v_head_1005_; uint8_t v___x_1006_; 
v_head_1005_ = lean_ctor_get(v_x_1003_, 0);
v___x_1006_ = lean_unbox(v_head_1005_);
if (v___x_1006_ == 0)
{
switch(lean_obj_tag(v_x_1002_))
{
case 2:
{
lean_object* v_tail_1007_; lean_object* v_a_1008_; lean_object* v_a_1009_; lean_object* v_a_1010_; lean_object* v_a_1011_; lean_object* v_a_1012_; lean_object* v_a_1013_; lean_object* v___x_1015_; uint8_t v_isShared_1016_; uint8_t v_isSharedCheck_1021_; 
v_tail_1007_ = lean_ctor_get(v_x_1003_, 1);
v_a_1008_ = lean_ctor_get(v_x_1002_, 0);
v_a_1009_ = lean_ctor_get(v_x_1002_, 1);
v_a_1010_ = lean_ctor_get(v_x_1002_, 2);
v_a_1011_ = lean_ctor_get(v_x_1002_, 3);
v_a_1012_ = lean_ctor_get(v_x_1002_, 4);
v_a_1013_ = lean_ctor_get(v_x_1002_, 5);
v_isSharedCheck_1021_ = !lean_is_exclusive(v_x_1002_);
if (v_isSharedCheck_1021_ == 0)
{
v___x_1015_ = v_x_1002_;
v_isShared_1016_ = v_isSharedCheck_1021_;
goto v_resetjp_1014_;
}
else
{
lean_inc(v_a_1013_);
lean_inc(v_a_1012_);
lean_inc(v_a_1011_);
lean_inc(v_a_1010_);
lean_inc(v_a_1009_);
lean_inc(v_a_1008_);
lean_dec(v_x_1002_);
v___x_1015_ = lean_box(0);
v_isShared_1016_ = v_isSharedCheck_1021_;
goto v_resetjp_1014_;
}
v_resetjp_1014_:
{
lean_object* v___x_1017_; lean_object* v___x_1019_; 
v___x_1017_ = l_DPlan3_PlanD_fillAt___redArg(v_a_1011_, v_tail_1007_, v_x_1004_);
if (v_isShared_1016_ == 0)
{
lean_ctor_set(v___x_1015_, 3, v___x_1017_);
v___x_1019_ = v___x_1015_;
goto v_reusejp_1018_;
}
else
{
lean_object* v_reuseFailAlloc_1020_; 
v_reuseFailAlloc_1020_ = lean_alloc_ctor(2, 6, 0);
lean_ctor_set(v_reuseFailAlloc_1020_, 0, v_a_1008_);
lean_ctor_set(v_reuseFailAlloc_1020_, 1, v_a_1009_);
lean_ctor_set(v_reuseFailAlloc_1020_, 2, v_a_1010_);
lean_ctor_set(v_reuseFailAlloc_1020_, 3, v___x_1017_);
lean_ctor_set(v_reuseFailAlloc_1020_, 4, v_a_1012_);
lean_ctor_set(v_reuseFailAlloc_1020_, 5, v_a_1013_);
v___x_1019_ = v_reuseFailAlloc_1020_;
goto v_reusejp_1018_;
}
v_reusejp_1018_:
{
return v___x_1019_;
}
}
}
case 3:
{
lean_object* v_tail_1022_; lean_object* v_a_1023_; lean_object* v_a_1024_; lean_object* v_a_1025_; lean_object* v_a_1026_; lean_object* v_a_1027_; lean_object* v_a_1028_; lean_object* v___x_1030_; uint8_t v_isShared_1031_; uint8_t v_isSharedCheck_1036_; 
v_tail_1022_ = lean_ctor_get(v_x_1003_, 1);
v_a_1023_ = lean_ctor_get(v_x_1002_, 0);
v_a_1024_ = lean_ctor_get(v_x_1002_, 1);
v_a_1025_ = lean_ctor_get(v_x_1002_, 2);
v_a_1026_ = lean_ctor_get(v_x_1002_, 3);
v_a_1027_ = lean_ctor_get(v_x_1002_, 4);
v_a_1028_ = lean_ctor_get(v_x_1002_, 5);
v_isSharedCheck_1036_ = !lean_is_exclusive(v_x_1002_);
if (v_isSharedCheck_1036_ == 0)
{
v___x_1030_ = v_x_1002_;
v_isShared_1031_ = v_isSharedCheck_1036_;
goto v_resetjp_1029_;
}
else
{
lean_inc(v_a_1028_);
lean_inc(v_a_1027_);
lean_inc(v_a_1026_);
lean_inc(v_a_1025_);
lean_inc(v_a_1024_);
lean_inc(v_a_1023_);
lean_dec(v_x_1002_);
v___x_1030_ = lean_box(0);
v_isShared_1031_ = v_isSharedCheck_1036_;
goto v_resetjp_1029_;
}
v_resetjp_1029_:
{
lean_object* v___x_1032_; lean_object* v___x_1034_; 
v___x_1032_ = l_DPlan3_PlanD_fillAt___redArg(v_a_1026_, v_tail_1022_, v_x_1004_);
if (v_isShared_1031_ == 0)
{
lean_ctor_set(v___x_1030_, 3, v___x_1032_);
v___x_1034_ = v___x_1030_;
goto v_reusejp_1033_;
}
else
{
lean_object* v_reuseFailAlloc_1035_; 
v_reuseFailAlloc_1035_ = lean_alloc_ctor(3, 6, 0);
lean_ctor_set(v_reuseFailAlloc_1035_, 0, v_a_1023_);
lean_ctor_set(v_reuseFailAlloc_1035_, 1, v_a_1024_);
lean_ctor_set(v_reuseFailAlloc_1035_, 2, v_a_1025_);
lean_ctor_set(v_reuseFailAlloc_1035_, 3, v___x_1032_);
lean_ctor_set(v_reuseFailAlloc_1035_, 4, v_a_1027_);
lean_ctor_set(v_reuseFailAlloc_1035_, 5, v_a_1028_);
v___x_1034_ = v_reuseFailAlloc_1035_;
goto v_reusejp_1033_;
}
v_reusejp_1033_:
{
return v___x_1034_;
}
}
}
case 4:
{
lean_object* v_tail_1037_; lean_object* v_a_1038_; lean_object* v_a_1039_; lean_object* v_a_1040_; lean_object* v_a_1041_; lean_object* v_a_1042_; lean_object* v_a_1043_; lean_object* v_a_1044_; lean_object* v___x_1046_; uint8_t v_isShared_1047_; uint8_t v_isSharedCheck_1052_; 
v_tail_1037_ = lean_ctor_get(v_x_1003_, 1);
v_a_1038_ = lean_ctor_get(v_x_1002_, 0);
v_a_1039_ = lean_ctor_get(v_x_1002_, 1);
v_a_1040_ = lean_ctor_get(v_x_1002_, 2);
v_a_1041_ = lean_ctor_get(v_x_1002_, 3);
v_a_1042_ = lean_ctor_get(v_x_1002_, 4);
v_a_1043_ = lean_ctor_get(v_x_1002_, 5);
v_a_1044_ = lean_ctor_get(v_x_1002_, 6);
v_isSharedCheck_1052_ = !lean_is_exclusive(v_x_1002_);
if (v_isSharedCheck_1052_ == 0)
{
v___x_1046_ = v_x_1002_;
v_isShared_1047_ = v_isSharedCheck_1052_;
goto v_resetjp_1045_;
}
else
{
lean_inc(v_a_1044_);
lean_inc(v_a_1043_);
lean_inc(v_a_1042_);
lean_inc(v_a_1041_);
lean_inc(v_a_1040_);
lean_inc(v_a_1039_);
lean_inc(v_a_1038_);
lean_dec(v_x_1002_);
v___x_1046_ = lean_box(0);
v_isShared_1047_ = v_isSharedCheck_1052_;
goto v_resetjp_1045_;
}
v_resetjp_1045_:
{
lean_object* v___x_1048_; lean_object* v___x_1050_; 
v___x_1048_ = l_DPlan3_PlanD_fillAt___redArg(v_a_1042_, v_tail_1037_, v_x_1004_);
if (v_isShared_1047_ == 0)
{
lean_ctor_set(v___x_1046_, 4, v___x_1048_);
v___x_1050_ = v___x_1046_;
goto v_reusejp_1049_;
}
else
{
lean_object* v_reuseFailAlloc_1051_; 
v_reuseFailAlloc_1051_ = lean_alloc_ctor(4, 7, 0);
lean_ctor_set(v_reuseFailAlloc_1051_, 0, v_a_1038_);
lean_ctor_set(v_reuseFailAlloc_1051_, 1, v_a_1039_);
lean_ctor_set(v_reuseFailAlloc_1051_, 2, v_a_1040_);
lean_ctor_set(v_reuseFailAlloc_1051_, 3, v_a_1041_);
lean_ctor_set(v_reuseFailAlloc_1051_, 4, v___x_1048_);
lean_ctor_set(v_reuseFailAlloc_1051_, 5, v_a_1043_);
lean_ctor_set(v_reuseFailAlloc_1051_, 6, v_a_1044_);
v___x_1050_ = v_reuseFailAlloc_1051_;
goto v_reusejp_1049_;
}
v_reusejp_1049_:
{
return v___x_1050_;
}
}
}
default: 
{
return v_x_1002_;
}
}
}
else
{
switch(lean_obj_tag(v_x_1002_))
{
case 2:
{
lean_object* v_tail_1053_; lean_object* v_a_1054_; lean_object* v_a_1055_; lean_object* v_a_1056_; lean_object* v_a_1057_; lean_object* v_a_1058_; lean_object* v_a_1059_; lean_object* v___x_1061_; uint8_t v_isShared_1062_; uint8_t v_isSharedCheck_1067_; 
v_tail_1053_ = lean_ctor_get(v_x_1003_, 1);
v_a_1054_ = lean_ctor_get(v_x_1002_, 0);
v_a_1055_ = lean_ctor_get(v_x_1002_, 1);
v_a_1056_ = lean_ctor_get(v_x_1002_, 2);
v_a_1057_ = lean_ctor_get(v_x_1002_, 3);
v_a_1058_ = lean_ctor_get(v_x_1002_, 4);
v_a_1059_ = lean_ctor_get(v_x_1002_, 5);
v_isSharedCheck_1067_ = !lean_is_exclusive(v_x_1002_);
if (v_isSharedCheck_1067_ == 0)
{
v___x_1061_ = v_x_1002_;
v_isShared_1062_ = v_isSharedCheck_1067_;
goto v_resetjp_1060_;
}
else
{
lean_inc(v_a_1059_);
lean_inc(v_a_1058_);
lean_inc(v_a_1057_);
lean_inc(v_a_1056_);
lean_inc(v_a_1055_);
lean_inc(v_a_1054_);
lean_dec(v_x_1002_);
v___x_1061_ = lean_box(0);
v_isShared_1062_ = v_isSharedCheck_1067_;
goto v_resetjp_1060_;
}
v_resetjp_1060_:
{
lean_object* v___x_1063_; lean_object* v___x_1065_; 
v___x_1063_ = l_DPlan3_PlanD_fillAt___redArg(v_a_1058_, v_tail_1053_, v_x_1004_);
if (v_isShared_1062_ == 0)
{
lean_ctor_set(v___x_1061_, 4, v___x_1063_);
v___x_1065_ = v___x_1061_;
goto v_reusejp_1064_;
}
else
{
lean_object* v_reuseFailAlloc_1066_; 
v_reuseFailAlloc_1066_ = lean_alloc_ctor(2, 6, 0);
lean_ctor_set(v_reuseFailAlloc_1066_, 0, v_a_1054_);
lean_ctor_set(v_reuseFailAlloc_1066_, 1, v_a_1055_);
lean_ctor_set(v_reuseFailAlloc_1066_, 2, v_a_1056_);
lean_ctor_set(v_reuseFailAlloc_1066_, 3, v_a_1057_);
lean_ctor_set(v_reuseFailAlloc_1066_, 4, v___x_1063_);
lean_ctor_set(v_reuseFailAlloc_1066_, 5, v_a_1059_);
v___x_1065_ = v_reuseFailAlloc_1066_;
goto v_reusejp_1064_;
}
v_reusejp_1064_:
{
return v___x_1065_;
}
}
}
case 3:
{
lean_object* v_tail_1068_; lean_object* v_a_1069_; lean_object* v_a_1070_; lean_object* v_a_1071_; lean_object* v_a_1072_; lean_object* v_a_1073_; lean_object* v_a_1074_; lean_object* v___x_1076_; uint8_t v_isShared_1077_; uint8_t v_isSharedCheck_1082_; 
v_tail_1068_ = lean_ctor_get(v_x_1003_, 1);
v_a_1069_ = lean_ctor_get(v_x_1002_, 0);
v_a_1070_ = lean_ctor_get(v_x_1002_, 1);
v_a_1071_ = lean_ctor_get(v_x_1002_, 2);
v_a_1072_ = lean_ctor_get(v_x_1002_, 3);
v_a_1073_ = lean_ctor_get(v_x_1002_, 4);
v_a_1074_ = lean_ctor_get(v_x_1002_, 5);
v_isSharedCheck_1082_ = !lean_is_exclusive(v_x_1002_);
if (v_isSharedCheck_1082_ == 0)
{
v___x_1076_ = v_x_1002_;
v_isShared_1077_ = v_isSharedCheck_1082_;
goto v_resetjp_1075_;
}
else
{
lean_inc(v_a_1074_);
lean_inc(v_a_1073_);
lean_inc(v_a_1072_);
lean_inc(v_a_1071_);
lean_inc(v_a_1070_);
lean_inc(v_a_1069_);
lean_dec(v_x_1002_);
v___x_1076_ = lean_box(0);
v_isShared_1077_ = v_isSharedCheck_1082_;
goto v_resetjp_1075_;
}
v_resetjp_1075_:
{
lean_object* v___x_1078_; lean_object* v___x_1080_; 
v___x_1078_ = l_DPlan3_PlanD_fillAt___redArg(v_a_1073_, v_tail_1068_, v_x_1004_);
if (v_isShared_1077_ == 0)
{
lean_ctor_set(v___x_1076_, 4, v___x_1078_);
v___x_1080_ = v___x_1076_;
goto v_reusejp_1079_;
}
else
{
lean_object* v_reuseFailAlloc_1081_; 
v_reuseFailAlloc_1081_ = lean_alloc_ctor(3, 6, 0);
lean_ctor_set(v_reuseFailAlloc_1081_, 0, v_a_1069_);
lean_ctor_set(v_reuseFailAlloc_1081_, 1, v_a_1070_);
lean_ctor_set(v_reuseFailAlloc_1081_, 2, v_a_1071_);
lean_ctor_set(v_reuseFailAlloc_1081_, 3, v_a_1072_);
lean_ctor_set(v_reuseFailAlloc_1081_, 4, v___x_1078_);
lean_ctor_set(v_reuseFailAlloc_1081_, 5, v_a_1074_);
v___x_1080_ = v_reuseFailAlloc_1081_;
goto v_reusejp_1079_;
}
v_reusejp_1079_:
{
return v___x_1080_;
}
}
}
case 4:
{
lean_object* v_tail_1083_; lean_object* v_a_1084_; lean_object* v_a_1085_; lean_object* v_a_1086_; lean_object* v_a_1087_; lean_object* v_a_1088_; lean_object* v_a_1089_; lean_object* v_a_1090_; lean_object* v___x_1092_; uint8_t v_isShared_1093_; uint8_t v_isSharedCheck_1098_; 
v_tail_1083_ = lean_ctor_get(v_x_1003_, 1);
v_a_1084_ = lean_ctor_get(v_x_1002_, 0);
v_a_1085_ = lean_ctor_get(v_x_1002_, 1);
v_a_1086_ = lean_ctor_get(v_x_1002_, 2);
v_a_1087_ = lean_ctor_get(v_x_1002_, 3);
v_a_1088_ = lean_ctor_get(v_x_1002_, 4);
v_a_1089_ = lean_ctor_get(v_x_1002_, 5);
v_a_1090_ = lean_ctor_get(v_x_1002_, 6);
v_isSharedCheck_1098_ = !lean_is_exclusive(v_x_1002_);
if (v_isSharedCheck_1098_ == 0)
{
v___x_1092_ = v_x_1002_;
v_isShared_1093_ = v_isSharedCheck_1098_;
goto v_resetjp_1091_;
}
else
{
lean_inc(v_a_1090_);
lean_inc(v_a_1089_);
lean_inc(v_a_1088_);
lean_inc(v_a_1087_);
lean_inc(v_a_1086_);
lean_inc(v_a_1085_);
lean_inc(v_a_1084_);
lean_dec(v_x_1002_);
v___x_1092_ = lean_box(0);
v_isShared_1093_ = v_isSharedCheck_1098_;
goto v_resetjp_1091_;
}
v_resetjp_1091_:
{
lean_object* v___x_1094_; lean_object* v___x_1096_; 
v___x_1094_ = l_DPlan3_PlanD_fillAt___redArg(v_a_1089_, v_tail_1083_, v_x_1004_);
if (v_isShared_1093_ == 0)
{
lean_ctor_set(v___x_1092_, 5, v___x_1094_);
v___x_1096_ = v___x_1092_;
goto v_reusejp_1095_;
}
else
{
lean_object* v_reuseFailAlloc_1097_; 
v_reuseFailAlloc_1097_ = lean_alloc_ctor(4, 7, 0);
lean_ctor_set(v_reuseFailAlloc_1097_, 0, v_a_1084_);
lean_ctor_set(v_reuseFailAlloc_1097_, 1, v_a_1085_);
lean_ctor_set(v_reuseFailAlloc_1097_, 2, v_a_1086_);
lean_ctor_set(v_reuseFailAlloc_1097_, 3, v_a_1087_);
lean_ctor_set(v_reuseFailAlloc_1097_, 4, v_a_1088_);
lean_ctor_set(v_reuseFailAlloc_1097_, 5, v___x_1094_);
lean_ctor_set(v_reuseFailAlloc_1097_, 6, v_a_1090_);
v___x_1096_ = v_reuseFailAlloc_1097_;
goto v_reusejp_1095_;
}
v_reusejp_1095_:
{
return v___x_1096_;
}
}
}
default: 
{
return v_x_1002_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt___redArg___boxed(lean_object* v_x_1099_, lean_object* v_x_1100_, lean_object* v_x_1101_){
_start:
{
lean_object* v_res_1102_; 
v_res_1102_ = l_DPlan3_PlanD_fillAt___redArg(v_x_1099_, v_x_1100_, v_x_1101_);
lean_dec_ref(v_x_1101_);
lean_dec(v_x_1100_);
return v_res_1102_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt(lean_object* v_Op_1103_, lean_object* v_V_1104_, lean_object* v_K_1105_, lean_object* v_x_1106_, lean_object* v_x_1107_, lean_object* v_x_1108_){
_start:
{
lean_object* v___x_1109_; 
v___x_1109_ = l_DPlan3_PlanD_fillAt___redArg(v_x_1106_, v_x_1107_, v_x_1108_);
return v___x_1109_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_fillAt___boxed(lean_object* v_Op_1110_, lean_object* v_V_1111_, lean_object* v_K_1112_, lean_object* v_x_1113_, lean_object* v_x_1114_, lean_object* v_x_1115_){
_start:
{
lean_object* v_res_1116_; 
v_res_1116_ = l_DPlan3_PlanD_fillAt(v_Op_1110_, v_V_1111_, v_K_1112_, v_x_1113_, v_x_1114_, v_x_1115_);
lean_dec_ref(v_x_1115_);
lean_dec(v_x_1114_);
lean_dec_ref(v_K_1112_);
return v_res_1116_;
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_fillAt_match__1_splitter___redArg(lean_object* v_x_1117_, lean_object* v_x_1118_, lean_object* v_x_1119_, lean_object* v_h__1_1120_, lean_object* v_h__2_1121_, lean_object* v_h__3_1122_, lean_object* v_h__4_1123_, lean_object* v_h__5_1124_, lean_object* v_h__6_1125_, lean_object* v_h__7_1126_, lean_object* v_h__8_1127_){
_start:
{
if (lean_obj_tag(v_x_1118_) == 0)
{
lean_object* v___x_1128_; 
lean_dec(v_h__8_1127_);
lean_dec(v_h__7_1126_);
lean_dec(v_h__6_1125_);
lean_dec(v_h__5_1124_);
lean_dec(v_h__4_1123_);
lean_dec(v_h__3_1122_);
lean_dec(v_h__2_1121_);
v___x_1128_ = lean_apply_2(v_h__1_1120_, v_x_1117_, v_x_1119_);
return v___x_1128_;
}
else
{
lean_object* v_head_1129_; uint8_t v___x_1130_; 
lean_dec(v_h__1_1120_);
v_head_1129_ = lean_ctor_get(v_x_1118_, 0);
v___x_1130_ = lean_unbox(v_head_1129_);
if (v___x_1130_ == 0)
{
lean_dec(v_h__7_1126_);
lean_dec(v_h__5_1124_);
lean_dec(v_h__3_1122_);
switch(lean_obj_tag(v_x_1117_))
{
case 2:
{
lean_object* v_tail_1131_; lean_object* v_a_1132_; lean_object* v_a_1133_; lean_object* v_a_1134_; lean_object* v_a_1135_; lean_object* v_a_1136_; lean_object* v_a_1137_; lean_object* v___x_1138_; 
lean_dec(v_h__8_1127_);
lean_dec(v_h__6_1125_);
lean_dec(v_h__4_1123_);
v_tail_1131_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1131_);
lean_dec_ref_known(v_x_1118_, 2);
v_a_1132_ = lean_ctor_get(v_x_1117_, 0);
lean_inc(v_a_1132_);
v_a_1133_ = lean_ctor_get(v_x_1117_, 1);
lean_inc(v_a_1133_);
v_a_1134_ = lean_ctor_get(v_x_1117_, 2);
lean_inc(v_a_1134_);
v_a_1135_ = lean_ctor_get(v_x_1117_, 3);
lean_inc_ref(v_a_1135_);
v_a_1136_ = lean_ctor_get(v_x_1117_, 4);
lean_inc_ref(v_a_1136_);
v_a_1137_ = lean_ctor_get(v_x_1117_, 5);
lean_inc(v_a_1137_);
lean_dec_ref_known(v_x_1117_, 6);
v___x_1138_ = lean_apply_8(v_h__2_1121_, v_a_1132_, v_a_1133_, v_a_1134_, v_a_1135_, v_a_1136_, v_a_1137_, v_tail_1131_, v_x_1119_);
return v___x_1138_;
}
case 3:
{
lean_object* v_tail_1139_; lean_object* v_a_1140_; lean_object* v_a_1141_; lean_object* v_a_1142_; lean_object* v_a_1143_; lean_object* v_a_1144_; lean_object* v_a_1145_; lean_object* v___x_1146_; 
lean_dec(v_h__8_1127_);
lean_dec(v_h__6_1125_);
lean_dec(v_h__2_1121_);
v_tail_1139_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1139_);
lean_dec_ref_known(v_x_1118_, 2);
v_a_1140_ = lean_ctor_get(v_x_1117_, 0);
lean_inc(v_a_1140_);
v_a_1141_ = lean_ctor_get(v_x_1117_, 1);
lean_inc(v_a_1141_);
v_a_1142_ = lean_ctor_get(v_x_1117_, 2);
lean_inc(v_a_1142_);
v_a_1143_ = lean_ctor_get(v_x_1117_, 3);
lean_inc_ref(v_a_1143_);
v_a_1144_ = lean_ctor_get(v_x_1117_, 4);
lean_inc_ref(v_a_1144_);
v_a_1145_ = lean_ctor_get(v_x_1117_, 5);
lean_inc(v_a_1145_);
lean_dec_ref_known(v_x_1117_, 6);
v___x_1146_ = lean_apply_8(v_h__4_1123_, v_a_1140_, v_a_1141_, v_a_1142_, v_a_1143_, v_a_1144_, v_a_1145_, v_tail_1139_, v_x_1119_);
return v___x_1146_;
}
case 4:
{
lean_object* v_tail_1147_; lean_object* v_a_1148_; lean_object* v_a_1149_; lean_object* v_a_1150_; lean_object* v_a_1151_; lean_object* v_a_1152_; lean_object* v_a_1153_; lean_object* v_a_1154_; lean_object* v___x_1155_; 
lean_dec(v_h__8_1127_);
lean_dec(v_h__4_1123_);
lean_dec(v_h__2_1121_);
v_tail_1147_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1147_);
lean_dec_ref_known(v_x_1118_, 2);
v_a_1148_ = lean_ctor_get(v_x_1117_, 0);
lean_inc(v_a_1148_);
v_a_1149_ = lean_ctor_get(v_x_1117_, 1);
lean_inc(v_a_1149_);
v_a_1150_ = lean_ctor_get(v_x_1117_, 2);
lean_inc(v_a_1150_);
v_a_1151_ = lean_ctor_get(v_x_1117_, 3);
lean_inc_ref(v_a_1151_);
v_a_1152_ = lean_ctor_get(v_x_1117_, 4);
lean_inc_ref(v_a_1152_);
v_a_1153_ = lean_ctor_get(v_x_1117_, 5);
lean_inc_ref(v_a_1153_);
v_a_1154_ = lean_ctor_get(v_x_1117_, 6);
lean_inc(v_a_1154_);
lean_dec_ref_known(v_x_1117_, 7);
v___x_1155_ = lean_apply_9(v_h__6_1125_, v_a_1148_, v_a_1149_, v_a_1150_, v_a_1151_, v_a_1152_, v_a_1153_, v_a_1154_, v_tail_1147_, v_x_1119_);
return v___x_1155_;
}
default: 
{
lean_object* v_tail_1156_; lean_object* v___x_1157_; 
lean_inc(v_head_1129_);
lean_dec(v_h__6_1125_);
lean_dec(v_h__4_1123_);
lean_dec(v_h__2_1121_);
v_tail_1156_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1156_);
lean_dec_ref_known(v_x_1118_, 2);
v___x_1157_ = lean_apply_10(v_h__8_1127_, v_x_1117_, v_head_1129_, v_tail_1156_, v_x_1119_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1157_;
}
}
}
else
{
lean_dec(v_h__6_1125_);
lean_dec(v_h__4_1123_);
lean_dec(v_h__2_1121_);
switch(lean_obj_tag(v_x_1117_))
{
case 2:
{
lean_object* v_tail_1158_; lean_object* v_a_1159_; lean_object* v_a_1160_; lean_object* v_a_1161_; lean_object* v_a_1162_; lean_object* v_a_1163_; lean_object* v_a_1164_; lean_object* v___x_1165_; 
lean_dec(v_h__8_1127_);
lean_dec(v_h__7_1126_);
lean_dec(v_h__5_1124_);
v_tail_1158_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1158_);
lean_dec_ref_known(v_x_1118_, 2);
v_a_1159_ = lean_ctor_get(v_x_1117_, 0);
lean_inc(v_a_1159_);
v_a_1160_ = lean_ctor_get(v_x_1117_, 1);
lean_inc(v_a_1160_);
v_a_1161_ = lean_ctor_get(v_x_1117_, 2);
lean_inc(v_a_1161_);
v_a_1162_ = lean_ctor_get(v_x_1117_, 3);
lean_inc_ref(v_a_1162_);
v_a_1163_ = lean_ctor_get(v_x_1117_, 4);
lean_inc_ref(v_a_1163_);
v_a_1164_ = lean_ctor_get(v_x_1117_, 5);
lean_inc(v_a_1164_);
lean_dec_ref_known(v_x_1117_, 6);
v___x_1165_ = lean_apply_8(v_h__3_1122_, v_a_1159_, v_a_1160_, v_a_1161_, v_a_1162_, v_a_1163_, v_a_1164_, v_tail_1158_, v_x_1119_);
return v___x_1165_;
}
case 3:
{
lean_object* v_tail_1166_; lean_object* v_a_1167_; lean_object* v_a_1168_; lean_object* v_a_1169_; lean_object* v_a_1170_; lean_object* v_a_1171_; lean_object* v_a_1172_; lean_object* v___x_1173_; 
lean_dec(v_h__8_1127_);
lean_dec(v_h__7_1126_);
lean_dec(v_h__3_1122_);
v_tail_1166_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1166_);
lean_dec_ref_known(v_x_1118_, 2);
v_a_1167_ = lean_ctor_get(v_x_1117_, 0);
lean_inc(v_a_1167_);
v_a_1168_ = lean_ctor_get(v_x_1117_, 1);
lean_inc(v_a_1168_);
v_a_1169_ = lean_ctor_get(v_x_1117_, 2);
lean_inc(v_a_1169_);
v_a_1170_ = lean_ctor_get(v_x_1117_, 3);
lean_inc_ref(v_a_1170_);
v_a_1171_ = lean_ctor_get(v_x_1117_, 4);
lean_inc_ref(v_a_1171_);
v_a_1172_ = lean_ctor_get(v_x_1117_, 5);
lean_inc(v_a_1172_);
lean_dec_ref_known(v_x_1117_, 6);
v___x_1173_ = lean_apply_8(v_h__5_1124_, v_a_1167_, v_a_1168_, v_a_1169_, v_a_1170_, v_a_1171_, v_a_1172_, v_tail_1166_, v_x_1119_);
return v___x_1173_;
}
case 4:
{
lean_object* v_tail_1174_; lean_object* v_a_1175_; lean_object* v_a_1176_; lean_object* v_a_1177_; lean_object* v_a_1178_; lean_object* v_a_1179_; lean_object* v_a_1180_; lean_object* v_a_1181_; lean_object* v___x_1182_; 
lean_dec(v_h__8_1127_);
lean_dec(v_h__5_1124_);
lean_dec(v_h__3_1122_);
v_tail_1174_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1174_);
lean_dec_ref_known(v_x_1118_, 2);
v_a_1175_ = lean_ctor_get(v_x_1117_, 0);
lean_inc(v_a_1175_);
v_a_1176_ = lean_ctor_get(v_x_1117_, 1);
lean_inc(v_a_1176_);
v_a_1177_ = lean_ctor_get(v_x_1117_, 2);
lean_inc(v_a_1177_);
v_a_1178_ = lean_ctor_get(v_x_1117_, 3);
lean_inc_ref(v_a_1178_);
v_a_1179_ = lean_ctor_get(v_x_1117_, 4);
lean_inc_ref(v_a_1179_);
v_a_1180_ = lean_ctor_get(v_x_1117_, 5);
lean_inc_ref(v_a_1180_);
v_a_1181_ = lean_ctor_get(v_x_1117_, 6);
lean_inc(v_a_1181_);
lean_dec_ref_known(v_x_1117_, 7);
v___x_1182_ = lean_apply_9(v_h__7_1126_, v_a_1175_, v_a_1176_, v_a_1177_, v_a_1178_, v_a_1179_, v_a_1180_, v_a_1181_, v_tail_1174_, v_x_1119_);
return v___x_1182_;
}
default: 
{
lean_object* v_tail_1183_; lean_object* v___x_1184_; 
lean_inc(v_head_1129_);
lean_dec(v_h__7_1126_);
lean_dec(v_h__5_1124_);
lean_dec(v_h__3_1122_);
v_tail_1183_ = lean_ctor_get(v_x_1118_, 1);
lean_inc(v_tail_1183_);
lean_dec_ref_known(v_x_1118_, 2);
v___x_1184_ = lean_apply_10(v_h__8_1127_, v_x_1117_, v_head_1129_, v_tail_1183_, v_x_1119_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1184_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_fillAt_match__1_splitter(lean_object* v_Op_1185_, lean_object* v_V_1186_, lean_object* v_K_1187_, lean_object* v_motive_1188_, lean_object* v_x_1189_, lean_object* v_x_1190_, lean_object* v_x_1191_, lean_object* v_h__1_1192_, lean_object* v_h__2_1193_, lean_object* v_h__3_1194_, lean_object* v_h__4_1195_, lean_object* v_h__5_1196_, lean_object* v_h__6_1197_, lean_object* v_h__7_1198_, lean_object* v_h__8_1199_){
_start:
{
if (lean_obj_tag(v_x_1190_) == 0)
{
lean_object* v___x_1200_; 
lean_dec(v_h__8_1199_);
lean_dec(v_h__7_1198_);
lean_dec(v_h__6_1197_);
lean_dec(v_h__5_1196_);
lean_dec(v_h__4_1195_);
lean_dec(v_h__3_1194_);
lean_dec(v_h__2_1193_);
v___x_1200_ = lean_apply_2(v_h__1_1192_, v_x_1189_, v_x_1191_);
return v___x_1200_;
}
else
{
lean_object* v_head_1201_; uint8_t v___x_1202_; 
lean_dec(v_h__1_1192_);
v_head_1201_ = lean_ctor_get(v_x_1190_, 0);
v___x_1202_ = lean_unbox(v_head_1201_);
if (v___x_1202_ == 0)
{
lean_dec(v_h__7_1198_);
lean_dec(v_h__5_1196_);
lean_dec(v_h__3_1194_);
switch(lean_obj_tag(v_x_1189_))
{
case 2:
{
lean_object* v_tail_1203_; lean_object* v_a_1204_; lean_object* v_a_1205_; lean_object* v_a_1206_; lean_object* v_a_1207_; lean_object* v_a_1208_; lean_object* v_a_1209_; lean_object* v___x_1210_; 
lean_dec(v_h__8_1199_);
lean_dec(v_h__6_1197_);
lean_dec(v_h__4_1195_);
v_tail_1203_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1203_);
lean_dec_ref_known(v_x_1190_, 2);
v_a_1204_ = lean_ctor_get(v_x_1189_, 0);
lean_inc(v_a_1204_);
v_a_1205_ = lean_ctor_get(v_x_1189_, 1);
lean_inc(v_a_1205_);
v_a_1206_ = lean_ctor_get(v_x_1189_, 2);
lean_inc(v_a_1206_);
v_a_1207_ = lean_ctor_get(v_x_1189_, 3);
lean_inc_ref(v_a_1207_);
v_a_1208_ = lean_ctor_get(v_x_1189_, 4);
lean_inc_ref(v_a_1208_);
v_a_1209_ = lean_ctor_get(v_x_1189_, 5);
lean_inc(v_a_1209_);
lean_dec_ref_known(v_x_1189_, 6);
v___x_1210_ = lean_apply_8(v_h__2_1193_, v_a_1204_, v_a_1205_, v_a_1206_, v_a_1207_, v_a_1208_, v_a_1209_, v_tail_1203_, v_x_1191_);
return v___x_1210_;
}
case 3:
{
lean_object* v_tail_1211_; lean_object* v_a_1212_; lean_object* v_a_1213_; lean_object* v_a_1214_; lean_object* v_a_1215_; lean_object* v_a_1216_; lean_object* v_a_1217_; lean_object* v___x_1218_; 
lean_dec(v_h__8_1199_);
lean_dec(v_h__6_1197_);
lean_dec(v_h__2_1193_);
v_tail_1211_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1211_);
lean_dec_ref_known(v_x_1190_, 2);
v_a_1212_ = lean_ctor_get(v_x_1189_, 0);
lean_inc(v_a_1212_);
v_a_1213_ = lean_ctor_get(v_x_1189_, 1);
lean_inc(v_a_1213_);
v_a_1214_ = lean_ctor_get(v_x_1189_, 2);
lean_inc(v_a_1214_);
v_a_1215_ = lean_ctor_get(v_x_1189_, 3);
lean_inc_ref(v_a_1215_);
v_a_1216_ = lean_ctor_get(v_x_1189_, 4);
lean_inc_ref(v_a_1216_);
v_a_1217_ = lean_ctor_get(v_x_1189_, 5);
lean_inc(v_a_1217_);
lean_dec_ref_known(v_x_1189_, 6);
v___x_1218_ = lean_apply_8(v_h__4_1195_, v_a_1212_, v_a_1213_, v_a_1214_, v_a_1215_, v_a_1216_, v_a_1217_, v_tail_1211_, v_x_1191_);
return v___x_1218_;
}
case 4:
{
lean_object* v_tail_1219_; lean_object* v_a_1220_; lean_object* v_a_1221_; lean_object* v_a_1222_; lean_object* v_a_1223_; lean_object* v_a_1224_; lean_object* v_a_1225_; lean_object* v_a_1226_; lean_object* v___x_1227_; 
lean_dec(v_h__8_1199_);
lean_dec(v_h__4_1195_);
lean_dec(v_h__2_1193_);
v_tail_1219_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1219_);
lean_dec_ref_known(v_x_1190_, 2);
v_a_1220_ = lean_ctor_get(v_x_1189_, 0);
lean_inc(v_a_1220_);
v_a_1221_ = lean_ctor_get(v_x_1189_, 1);
lean_inc(v_a_1221_);
v_a_1222_ = lean_ctor_get(v_x_1189_, 2);
lean_inc(v_a_1222_);
v_a_1223_ = lean_ctor_get(v_x_1189_, 3);
lean_inc_ref(v_a_1223_);
v_a_1224_ = lean_ctor_get(v_x_1189_, 4);
lean_inc_ref(v_a_1224_);
v_a_1225_ = lean_ctor_get(v_x_1189_, 5);
lean_inc_ref(v_a_1225_);
v_a_1226_ = lean_ctor_get(v_x_1189_, 6);
lean_inc(v_a_1226_);
lean_dec_ref_known(v_x_1189_, 7);
v___x_1227_ = lean_apply_9(v_h__6_1197_, v_a_1220_, v_a_1221_, v_a_1222_, v_a_1223_, v_a_1224_, v_a_1225_, v_a_1226_, v_tail_1219_, v_x_1191_);
return v___x_1227_;
}
default: 
{
lean_object* v_tail_1228_; lean_object* v___x_1229_; 
lean_inc(v_head_1201_);
lean_dec(v_h__6_1197_);
lean_dec(v_h__4_1195_);
lean_dec(v_h__2_1193_);
v_tail_1228_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1228_);
lean_dec_ref_known(v_x_1190_, 2);
v___x_1229_ = lean_apply_10(v_h__8_1199_, v_x_1189_, v_head_1201_, v_tail_1228_, v_x_1191_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1229_;
}
}
}
else
{
lean_dec(v_h__6_1197_);
lean_dec(v_h__4_1195_);
lean_dec(v_h__2_1193_);
switch(lean_obj_tag(v_x_1189_))
{
case 2:
{
lean_object* v_tail_1230_; lean_object* v_a_1231_; lean_object* v_a_1232_; lean_object* v_a_1233_; lean_object* v_a_1234_; lean_object* v_a_1235_; lean_object* v_a_1236_; lean_object* v___x_1237_; 
lean_dec(v_h__8_1199_);
lean_dec(v_h__7_1198_);
lean_dec(v_h__5_1196_);
v_tail_1230_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1230_);
lean_dec_ref_known(v_x_1190_, 2);
v_a_1231_ = lean_ctor_get(v_x_1189_, 0);
lean_inc(v_a_1231_);
v_a_1232_ = lean_ctor_get(v_x_1189_, 1);
lean_inc(v_a_1232_);
v_a_1233_ = lean_ctor_get(v_x_1189_, 2);
lean_inc(v_a_1233_);
v_a_1234_ = lean_ctor_get(v_x_1189_, 3);
lean_inc_ref(v_a_1234_);
v_a_1235_ = lean_ctor_get(v_x_1189_, 4);
lean_inc_ref(v_a_1235_);
v_a_1236_ = lean_ctor_get(v_x_1189_, 5);
lean_inc(v_a_1236_);
lean_dec_ref_known(v_x_1189_, 6);
v___x_1237_ = lean_apply_8(v_h__3_1194_, v_a_1231_, v_a_1232_, v_a_1233_, v_a_1234_, v_a_1235_, v_a_1236_, v_tail_1230_, v_x_1191_);
return v___x_1237_;
}
case 3:
{
lean_object* v_tail_1238_; lean_object* v_a_1239_; lean_object* v_a_1240_; lean_object* v_a_1241_; lean_object* v_a_1242_; lean_object* v_a_1243_; lean_object* v_a_1244_; lean_object* v___x_1245_; 
lean_dec(v_h__8_1199_);
lean_dec(v_h__7_1198_);
lean_dec(v_h__3_1194_);
v_tail_1238_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1238_);
lean_dec_ref_known(v_x_1190_, 2);
v_a_1239_ = lean_ctor_get(v_x_1189_, 0);
lean_inc(v_a_1239_);
v_a_1240_ = lean_ctor_get(v_x_1189_, 1);
lean_inc(v_a_1240_);
v_a_1241_ = lean_ctor_get(v_x_1189_, 2);
lean_inc(v_a_1241_);
v_a_1242_ = lean_ctor_get(v_x_1189_, 3);
lean_inc_ref(v_a_1242_);
v_a_1243_ = lean_ctor_get(v_x_1189_, 4);
lean_inc_ref(v_a_1243_);
v_a_1244_ = lean_ctor_get(v_x_1189_, 5);
lean_inc(v_a_1244_);
lean_dec_ref_known(v_x_1189_, 6);
v___x_1245_ = lean_apply_8(v_h__5_1196_, v_a_1239_, v_a_1240_, v_a_1241_, v_a_1242_, v_a_1243_, v_a_1244_, v_tail_1238_, v_x_1191_);
return v___x_1245_;
}
case 4:
{
lean_object* v_tail_1246_; lean_object* v_a_1247_; lean_object* v_a_1248_; lean_object* v_a_1249_; lean_object* v_a_1250_; lean_object* v_a_1251_; lean_object* v_a_1252_; lean_object* v_a_1253_; lean_object* v___x_1254_; 
lean_dec(v_h__8_1199_);
lean_dec(v_h__5_1196_);
lean_dec(v_h__3_1194_);
v_tail_1246_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1246_);
lean_dec_ref_known(v_x_1190_, 2);
v_a_1247_ = lean_ctor_get(v_x_1189_, 0);
lean_inc(v_a_1247_);
v_a_1248_ = lean_ctor_get(v_x_1189_, 1);
lean_inc(v_a_1248_);
v_a_1249_ = lean_ctor_get(v_x_1189_, 2);
lean_inc(v_a_1249_);
v_a_1250_ = lean_ctor_get(v_x_1189_, 3);
lean_inc_ref(v_a_1250_);
v_a_1251_ = lean_ctor_get(v_x_1189_, 4);
lean_inc_ref(v_a_1251_);
v_a_1252_ = lean_ctor_get(v_x_1189_, 5);
lean_inc_ref(v_a_1252_);
v_a_1253_ = lean_ctor_get(v_x_1189_, 6);
lean_inc(v_a_1253_);
lean_dec_ref_known(v_x_1189_, 7);
v___x_1254_ = lean_apply_9(v_h__7_1198_, v_a_1247_, v_a_1248_, v_a_1249_, v_a_1250_, v_a_1251_, v_a_1252_, v_a_1253_, v_tail_1246_, v_x_1191_);
return v___x_1254_;
}
default: 
{
lean_object* v_tail_1255_; lean_object* v___x_1256_; 
lean_inc(v_head_1201_);
lean_dec(v_h__7_1198_);
lean_dec(v_h__5_1196_);
lean_dec(v_h__3_1194_);
v_tail_1255_ = lean_ctor_get(v_x_1190_, 1);
lean_inc(v_tail_1255_);
lean_dec_ref_known(v_x_1190_, 2);
v___x_1256_ = lean_apply_10(v_h__8_1199_, v_x_1189_, v_head_1201_, v_tail_1255_, v_x_1191_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1256_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_fillAt_match__1_splitter___boxed(lean_object* v_Op_1257_, lean_object* v_V_1258_, lean_object* v_K_1259_, lean_object* v_motive_1260_, lean_object* v_x_1261_, lean_object* v_x_1262_, lean_object* v_x_1263_, lean_object* v_h__1_1264_, lean_object* v_h__2_1265_, lean_object* v_h__3_1266_, lean_object* v_h__4_1267_, lean_object* v_h__5_1268_, lean_object* v_h__6_1269_, lean_object* v_h__7_1270_, lean_object* v_h__8_1271_){
_start:
{
lean_object* v_res_1272_; 
v_res_1272_ = l___private_DPlan3_0__DPlan3_PlanD_fillAt_match__1_splitter(v_Op_1257_, v_V_1258_, v_K_1259_, v_motive_1260_, v_x_1261_, v_x_1262_, v_x_1263_, v_h__1_1264_, v_h__2_1265_, v_h__3_1266_, v_h__4_1267_, v_h__5_1268_, v_h__6_1269_, v_h__7_1270_, v_h__8_1271_);
lean_dec_ref(v_K_1259_);
return v_res_1272_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___redArg(lean_object* v_inst_1273_, lean_object* v_K_1274_, lean_object* v_p_1275_, lean_object* v_t_1276_, lean_object* v_c_1277_, lean_object* v_certs_1278_){
_start:
{
lean_object* v___x_1279_; 
lean_inc_ref(v_p_1275_);
v___x_1279_ = l_DPlan3_PlanD_getAt___redArg(v_p_1275_, v_t_1276_);
if (lean_obj_tag(v___x_1279_) == 1)
{
lean_object* v_val_1280_; lean_object* v___x_1282_; uint8_t v_isShared_1283_; uint8_t v_isSharedCheck_1308_; 
v_val_1280_ = lean_ctor_get(v___x_1279_, 0);
v_isSharedCheck_1308_ = !lean_is_exclusive(v___x_1279_);
if (v_isSharedCheck_1308_ == 0)
{
v___x_1282_ = v___x_1279_;
v_isShared_1283_ = v_isSharedCheck_1308_;
goto v_resetjp_1281_;
}
else
{
lean_inc(v_val_1280_);
lean_dec(v___x_1279_);
v___x_1282_ = lean_box(0);
v_isShared_1283_ = v_isSharedCheck_1308_;
goto v_resetjp_1281_;
}
v_resetjp_1281_:
{
if (lean_obj_tag(v_val_1280_) == 0)
{
lean_object* v_a_1284_; lean_object* v_a_1285_; lean_object* v_a_1286_; lean_object* v___x_1288_; uint8_t v_isShared_1289_; uint8_t v_isSharedCheck_1306_; 
v_a_1284_ = lean_ctor_get(v_val_1280_, 0);
v_a_1285_ = lean_ctor_get(v_val_1280_, 1);
v_a_1286_ = lean_ctor_get(v_val_1280_, 2);
v_isSharedCheck_1306_ = !lean_is_exclusive(v_val_1280_);
if (v_isSharedCheck_1306_ == 0)
{
v___x_1288_ = v_val_1280_;
v_isShared_1289_ = v_isSharedCheck_1306_;
goto v_resetjp_1287_;
}
else
{
lean_inc(v_a_1286_);
lean_inc(v_a_1285_);
lean_inc(v_a_1284_);
lean_dec(v_val_1280_);
v___x_1288_ = lean_box(0);
v_isShared_1289_ = v_isSharedCheck_1306_;
goto v_resetjp_1287_;
}
v_resetjp_1287_:
{
uint8_t v___x_1290_; 
lean_inc(v_certs_1278_);
lean_inc(v_c_1277_);
lean_inc(v_a_1284_);
lean_inc_ref(v_K_1274_);
v___x_1290_ = l_Obj3_validD___redArg(v_inst_1273_, v_K_1274_, v_a_1284_, v_c_1277_, v_certs_1278_);
if (v___x_1290_ == 0)
{
lean_object* v___x_1291_; 
lean_del_object(v___x_1288_);
lean_dec(v_a_1286_);
lean_dec(v_a_1285_);
lean_dec(v_a_1284_);
lean_del_object(v___x_1282_);
lean_dec(v_certs_1278_);
lean_dec(v_c_1277_);
lean_dec_ref(v_p_1275_);
lean_dec_ref(v_K_1274_);
v___x_1291_ = lean_box(0);
return v___x_1291_;
}
else
{
lean_object* v___x_1292_; lean_object* v___x_1293_; uint8_t v___x_1294_; 
v___x_1292_ = l_Bridge3_Calc_G___redArg(v_K_1274_);
lean_inc(v_c_1277_);
v___x_1293_ = l_World3_rd(v___x_1292_, v_c_1277_);
v___x_1294_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_1285_, v___x_1293_);
lean_dec(v___x_1293_);
lean_dec(v_a_1285_);
if (v___x_1294_ == 0)
{
lean_object* v___x_1295_; 
lean_del_object(v___x_1288_);
lean_dec(v_a_1286_);
lean_dec(v_a_1284_);
lean_del_object(v___x_1282_);
lean_dec(v_certs_1278_);
lean_dec(v_c_1277_);
lean_dec_ref(v_p_1275_);
v___x_1295_ = lean_box(0);
return v___x_1295_;
}
else
{
lean_object* v___x_1296_; uint8_t v___x_1297_; 
lean_inc(v_c_1277_);
v___x_1296_ = l_World3_wr___redArg(v_c_1277_);
v___x_1297_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_1286_, v___x_1296_);
lean_dec(v___x_1296_);
lean_dec(v_a_1286_);
if (v___x_1297_ == 0)
{
lean_object* v___x_1298_; 
lean_del_object(v___x_1288_);
lean_dec(v_a_1284_);
lean_del_object(v___x_1282_);
lean_dec(v_certs_1278_);
lean_dec(v_c_1277_);
lean_dec_ref(v_p_1275_);
v___x_1298_ = lean_box(0);
return v___x_1298_;
}
else
{
lean_object* v___x_1300_; 
if (v_isShared_1289_ == 0)
{
lean_ctor_set_tag(v___x_1288_, 1);
lean_ctor_set(v___x_1288_, 2, v_certs_1278_);
lean_ctor_set(v___x_1288_, 1, v_c_1277_);
v___x_1300_ = v___x_1288_;
goto v_reusejp_1299_;
}
else
{
lean_object* v_reuseFailAlloc_1305_; 
v_reuseFailAlloc_1305_ = lean_alloc_ctor(1, 3, 0);
lean_ctor_set(v_reuseFailAlloc_1305_, 0, v_a_1284_);
lean_ctor_set(v_reuseFailAlloc_1305_, 1, v_c_1277_);
lean_ctor_set(v_reuseFailAlloc_1305_, 2, v_certs_1278_);
v___x_1300_ = v_reuseFailAlloc_1305_;
goto v_reusejp_1299_;
}
v_reusejp_1299_:
{
lean_object* v___x_1301_; lean_object* v___x_1303_; 
v___x_1301_ = l_DPlan3_PlanD_fillAt___redArg(v_p_1275_, v_t_1276_, v___x_1300_);
lean_dec_ref(v___x_1300_);
if (v_isShared_1283_ == 0)
{
lean_ctor_set(v___x_1282_, 0, v___x_1301_);
v___x_1303_ = v___x_1282_;
goto v_reusejp_1302_;
}
else
{
lean_object* v_reuseFailAlloc_1304_; 
v_reuseFailAlloc_1304_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_1304_, 0, v___x_1301_);
v___x_1303_ = v_reuseFailAlloc_1304_;
goto v_reusejp_1302_;
}
v_reusejp_1302_:
{
return v___x_1303_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_1307_; 
lean_del_object(v___x_1282_);
lean_dec(v_val_1280_);
lean_dec(v_certs_1278_);
lean_dec(v_c_1277_);
lean_dec_ref(v_p_1275_);
lean_dec_ref(v_K_1274_);
lean_dec_ref(v_inst_1273_);
v___x_1307_ = lean_box(0);
return v___x_1307_;
}
}
}
else
{
lean_object* v___x_1309_; 
lean_dec(v___x_1279_);
lean_dec(v_certs_1278_);
lean_dec(v_c_1277_);
lean_dec_ref(v_p_1275_);
lean_dec_ref(v_K_1274_);
lean_dec_ref(v_inst_1273_);
v___x_1309_ = lean_box(0);
return v___x_1309_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___redArg___boxed(lean_object* v_inst_1310_, lean_object* v_K_1311_, lean_object* v_p_1312_, lean_object* v_t_1313_, lean_object* v_c_1314_, lean_object* v_certs_1315_){
_start:
{
lean_object* v_res_1316_; 
v_res_1316_ = l_DPlan3_PlanD_zoomInD___redArg(v_inst_1310_, v_K_1311_, v_p_1312_, v_t_1313_, v_c_1314_, v_certs_1315_);
lean_dec(v_t_1313_);
return v_res_1316_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD(lean_object* v_Op_1317_, lean_object* v_V_1318_, lean_object* v_inst_1319_, lean_object* v_K_1320_, lean_object* v_p_1321_, lean_object* v_t_1322_, lean_object* v_c_1323_, lean_object* v_certs_1324_){
_start:
{
lean_object* v___x_1325_; 
v___x_1325_ = l_DPlan3_PlanD_zoomInD___redArg(v_inst_1319_, v_K_1320_, v_p_1321_, v_t_1322_, v_c_1323_, v_certs_1324_);
return v___x_1325_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___boxed(lean_object* v_Op_1326_, lean_object* v_V_1327_, lean_object* v_inst_1328_, lean_object* v_K_1329_, lean_object* v_p_1330_, lean_object* v_t_1331_, lean_object* v_c_1332_, lean_object* v_certs_1333_){
_start:
{
lean_object* v_res_1334_; 
v_res_1334_ = l_DPlan3_PlanD_zoomInD(v_Op_1326_, v_V_1327_, v_inst_1328_, v_K_1329_, v_p_1330_, v_t_1331_, v_c_1332_, v_certs_1333_);
lean_dec(v_t_1331_);
return v_res_1334_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD___redArg(lean_object* v_K_1335_, lean_object* v_p_1336_, lean_object* v_t_1337_){
_start:
{
lean_object* v___x_1338_; 
lean_inc_ref(v_p_1336_);
v___x_1338_ = l_DPlan3_PlanD_getAt___redArg(v_p_1336_, v_t_1337_);
if (lean_obj_tag(v___x_1338_) == 0)
{
lean_dec_ref(v_p_1336_);
lean_dec_ref(v_K_1335_);
return v___x_1338_;
}
else
{
lean_object* v_val_1339_; lean_object* v___x_1341_; uint8_t v_isShared_1342_; uint8_t v_isSharedCheck_1353_; 
v_val_1339_ = lean_ctor_get(v___x_1338_, 0);
v_isSharedCheck_1353_ = !lean_is_exclusive(v___x_1338_);
if (v_isSharedCheck_1353_ == 0)
{
v___x_1341_ = v___x_1338_;
v_isShared_1342_ = v_isSharedCheck_1353_;
goto v_resetjp_1340_;
}
else
{
lean_inc(v_val_1339_);
lean_dec(v___x_1338_);
v___x_1341_ = lean_box(0);
v_isShared_1342_ = v_isSharedCheck_1353_;
goto v_resetjp_1340_;
}
v_resetjp_1340_:
{
lean_object* v___y_1344_; lean_object* v_a_1352_; 
v_a_1352_ = lean_ctor_get(v_val_1339_, 0);
lean_inc(v_a_1352_);
v___y_1344_ = v_a_1352_;
goto v___jp_1343_;
v___jp_1343_:
{
lean_object* v___x_1345_; lean_object* v___x_1346_; lean_object* v___x_1347_; lean_object* v___x_1348_; lean_object* v___x_1350_; 
lean_inc(v_val_1339_);
v___x_1345_ = l_DPlan3_PlanD_rdD___redArg(v_K_1335_, v_val_1339_);
v___x_1346_ = l_DPlan3_PlanD_wrD___redArg(v_val_1339_);
v___x_1347_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1347_, 0, v___y_1344_);
lean_ctor_set(v___x_1347_, 1, v___x_1345_);
lean_ctor_set(v___x_1347_, 2, v___x_1346_);
v___x_1348_ = l_DPlan3_PlanD_fillAt___redArg(v_p_1336_, v_t_1337_, v___x_1347_);
lean_dec_ref_known(v___x_1347_, 3);
if (v_isShared_1342_ == 0)
{
lean_ctor_set(v___x_1341_, 0, v___x_1348_);
v___x_1350_ = v___x_1341_;
goto v_reusejp_1349_;
}
else
{
lean_object* v_reuseFailAlloc_1351_; 
v_reuseFailAlloc_1351_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_1351_, 0, v___x_1348_);
v___x_1350_ = v_reuseFailAlloc_1351_;
goto v_reusejp_1349_;
}
v_reusejp_1349_:
{
return v___x_1350_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD___redArg___boxed(lean_object* v_K_1354_, lean_object* v_p_1355_, lean_object* v_t_1356_){
_start:
{
lean_object* v_res_1357_; 
v_res_1357_ = l_DPlan3_PlanD_zoomOutD___redArg(v_K_1354_, v_p_1355_, v_t_1356_);
lean_dec(v_t_1356_);
return v_res_1357_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD(lean_object* v_Op_1358_, lean_object* v_V_1359_, lean_object* v_K_1360_, lean_object* v_p_1361_, lean_object* v_t_1362_){
_start:
{
lean_object* v___x_1363_; 
v___x_1363_ = l_DPlan3_PlanD_zoomOutD___redArg(v_K_1360_, v_p_1361_, v_t_1362_);
return v___x_1363_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomOutD___boxed(lean_object* v_Op_1364_, lean_object* v_V_1365_, lean_object* v_K_1366_, lean_object* v_p_1367_, lean_object* v_t_1368_){
_start:
{
lean_object* v_res_1369_; 
v_res_1369_ = l_DPlan3_PlanD_zoomOutD(v_Op_1364_, v_V_1365_, v_K_1366_, v_p_1367_, v_t_1368_);
lean_dec(v_t_1368_);
return v_res_1369_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___redArg(lean_object* v_inst_1370_, lean_object* v_K_1371_, lean_object* v_p_1372_, lean_object* v_t_1373_, lean_object* v_r_1374_){
_start:
{
lean_object* v___x_1375_; 
lean_inc_ref(v_p_1372_);
v___x_1375_ = l_DPlan3_PlanD_getAt___redArg(v_p_1372_, v_t_1373_);
if (lean_obj_tag(v___x_1375_) == 1)
{
lean_object* v_val_1376_; lean_object* v___x_1378_; uint8_t v_isShared_1379_; uint8_t v_isSharedCheck_1401_; 
v_val_1376_ = lean_ctor_get(v___x_1375_, 0);
v_isSharedCheck_1401_ = !lean_is_exclusive(v___x_1375_);
if (v_isSharedCheck_1401_ == 0)
{
v___x_1378_ = v___x_1375_;
v_isShared_1379_ = v_isSharedCheck_1401_;
goto v_resetjp_1377_;
}
else
{
lean_inc(v_val_1376_);
lean_dec(v___x_1375_);
v___x_1378_ = lean_box(0);
v_isShared_1379_ = v_isSharedCheck_1401_;
goto v_resetjp_1377_;
}
v_resetjp_1377_:
{
if (lean_obj_tag(v_val_1376_) == 0)
{
lean_object* v_a_1380_; lean_object* v_a_1381_; lean_object* v_a_1382_; uint8_t v___y_1384_; uint8_t v___x_1396_; 
v_a_1380_ = lean_ctor_get(v_val_1376_, 0);
lean_inc(v_a_1380_);
v_a_1381_ = lean_ctor_get(v_val_1376_, 1);
lean_inc(v_a_1381_);
v_a_1382_ = lean_ctor_get(v_val_1376_, 2);
lean_inc(v_a_1382_);
lean_dec_ref_known(v_val_1376_, 3);
lean_inc_ref(v_r_1374_);
lean_inc_ref(v_K_1371_);
lean_inc_ref(v_inst_1370_);
v___x_1396_ = l_DPlan3_PlanD_okD___redArg(v_inst_1370_, v_K_1371_, v_r_1374_);
if (v___x_1396_ == 0)
{
lean_object* v___x_1397_; 
lean_dec(v_a_1382_);
lean_dec(v_a_1381_);
lean_dec(v_a_1380_);
lean_del_object(v___x_1378_);
lean_dec_ref(v_r_1374_);
lean_dec_ref(v_p_1372_);
lean_dec_ref(v_K_1371_);
lean_dec_ref(v_inst_1370_);
v___x_1397_ = lean_box(0);
return v___x_1397_;
}
else
{
lean_object* v_a_1398_; uint8_t v___x_1399_; 
v_a_1398_ = lean_ctor_get(v_r_1374_, 0);
lean_inc(v_a_1398_);
v___x_1399_ = l_DPlan3_wishBeq___redArg(v_inst_1370_, v_a_1398_, v_a_1380_);
v___y_1384_ = v___x_1399_;
goto v___jp_1383_;
}
v___jp_1383_:
{
if (v___y_1384_ == 0)
{
lean_object* v___x_1385_; 
lean_dec(v_a_1382_);
lean_dec(v_a_1381_);
lean_del_object(v___x_1378_);
lean_dec_ref(v_r_1374_);
lean_dec_ref(v_p_1372_);
lean_dec_ref(v_K_1371_);
v___x_1385_ = lean_box(0);
return v___x_1385_;
}
else
{
lean_object* v___x_1386_; uint8_t v___x_1387_; 
lean_inc_ref(v_r_1374_);
v___x_1386_ = l_DPlan3_PlanD_rdD___redArg(v_K_1371_, v_r_1374_);
v___x_1387_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_1381_, v___x_1386_);
lean_dec(v___x_1386_);
lean_dec(v_a_1381_);
if (v___x_1387_ == 0)
{
lean_object* v___x_1388_; 
lean_dec(v_a_1382_);
lean_del_object(v___x_1378_);
lean_dec_ref(v_r_1374_);
lean_dec_ref(v_p_1372_);
v___x_1388_ = lean_box(0);
return v___x_1388_;
}
else
{
lean_object* v___x_1389_; uint8_t v___x_1390_; 
lean_inc_ref(v_r_1374_);
v___x_1389_ = l_DPlan3_PlanD_wrD___redArg(v_r_1374_);
v___x_1390_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_1382_, v___x_1389_);
lean_dec(v___x_1389_);
lean_dec(v_a_1382_);
if (v___x_1390_ == 0)
{
lean_object* v___x_1391_; 
lean_del_object(v___x_1378_);
lean_dec_ref(v_r_1374_);
lean_dec_ref(v_p_1372_);
v___x_1391_ = lean_box(0);
return v___x_1391_;
}
else
{
lean_object* v___x_1392_; lean_object* v___x_1394_; 
v___x_1392_ = l_DPlan3_PlanD_fillAt___redArg(v_p_1372_, v_t_1373_, v_r_1374_);
lean_dec_ref(v_r_1374_);
if (v_isShared_1379_ == 0)
{
lean_ctor_set(v___x_1378_, 0, v___x_1392_);
v___x_1394_ = v___x_1378_;
goto v_reusejp_1393_;
}
else
{
lean_object* v_reuseFailAlloc_1395_; 
v_reuseFailAlloc_1395_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_1395_, 0, v___x_1392_);
v___x_1394_ = v_reuseFailAlloc_1395_;
goto v_reusejp_1393_;
}
v_reusejp_1393_:
{
return v___x_1394_;
}
}
}
}
}
}
else
{
lean_object* v___x_1400_; 
lean_del_object(v___x_1378_);
lean_dec(v_val_1376_);
lean_dec_ref(v_r_1374_);
lean_dec_ref(v_p_1372_);
lean_dec_ref(v_K_1371_);
lean_dec_ref(v_inst_1370_);
v___x_1400_ = lean_box(0);
return v___x_1400_;
}
}
}
else
{
lean_object* v___x_1402_; 
lean_dec(v___x_1375_);
lean_dec_ref(v_r_1374_);
lean_dec_ref(v_p_1372_);
lean_dec_ref(v_K_1371_);
lean_dec_ref(v_inst_1370_);
v___x_1402_ = lean_box(0);
return v___x_1402_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___redArg___boxed(lean_object* v_inst_1403_, lean_object* v_K_1404_, lean_object* v_p_1405_, lean_object* v_t_1406_, lean_object* v_r_1407_){
_start:
{
lean_object* v_res_1408_; 
v_res_1408_ = l_DPlan3_PlanD_refineD___redArg(v_inst_1403_, v_K_1404_, v_p_1405_, v_t_1406_, v_r_1407_);
lean_dec(v_t_1406_);
return v_res_1408_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD(lean_object* v_Op_1409_, lean_object* v_V_1410_, lean_object* v_inst_1411_, lean_object* v_K_1412_, lean_object* v_p_1413_, lean_object* v_t_1414_, lean_object* v_r_1415_){
_start:
{
lean_object* v___x_1416_; 
v___x_1416_ = l_DPlan3_PlanD_refineD___redArg(v_inst_1411_, v_K_1412_, v_p_1413_, v_t_1414_, v_r_1415_);
return v___x_1416_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___boxed(lean_object* v_Op_1417_, lean_object* v_V_1418_, lean_object* v_inst_1419_, lean_object* v_K_1420_, lean_object* v_p_1421_, lean_object* v_t_1422_, lean_object* v_r_1423_){
_start:
{
lean_object* v_res_1424_; 
v_res_1424_ = l_DPlan3_PlanD_refineD(v_Op_1417_, v_V_1418_, v_inst_1419_, v_K_1420_, v_p_1421_, v_t_1422_, v_r_1423_);
lean_dec(v_t_1422_);
return v_res_1424_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___redArg(lean_object* v_inst_1425_, lean_object* v_K_1426_, lean_object* v_o_1427_, lean_object* v_t_1428_, lean_object* v_r_1429_){
_start:
{
lean_object* v___x_1430_; 
v___x_1430_ = l_DPlan3_PlanD_refineD___redArg(v_inst_1425_, v_K_1426_, v_o_1427_, v_t_1428_, v_r_1429_);
if (lean_obj_tag(v___x_1430_) == 0)
{
lean_object* v___x_1431_; 
v___x_1431_ = lean_box(0);
return v___x_1431_;
}
else
{
lean_object* v_val_1432_; lean_object* v___x_1434_; uint8_t v_isShared_1435_; uint8_t v_isSharedCheck_1439_; 
v_val_1432_ = lean_ctor_get(v___x_1430_, 0);
v_isSharedCheck_1439_ = !lean_is_exclusive(v___x_1430_);
if (v_isSharedCheck_1439_ == 0)
{
v___x_1434_ = v___x_1430_;
v_isShared_1435_ = v_isSharedCheck_1439_;
goto v_resetjp_1433_;
}
else
{
lean_inc(v_val_1432_);
lean_dec(v___x_1430_);
v___x_1434_ = lean_box(0);
v_isShared_1435_ = v_isSharedCheck_1439_;
goto v_resetjp_1433_;
}
v_resetjp_1433_:
{
lean_object* v___x_1437_; 
if (v_isShared_1435_ == 0)
{
v___x_1437_ = v___x_1434_;
goto v_reusejp_1436_;
}
else
{
lean_object* v_reuseFailAlloc_1438_; 
v_reuseFailAlloc_1438_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_1438_, 0, v_val_1432_);
v___x_1437_ = v_reuseFailAlloc_1438_;
goto v_reusejp_1436_;
}
v_reusejp_1436_:
{
return v___x_1437_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___redArg___boxed(lean_object* v_inst_1440_, lean_object* v_K_1441_, lean_object* v_o_1442_, lean_object* v_t_1443_, lean_object* v_r_1444_){
_start:
{
lean_object* v_res_1445_; 
v_res_1445_ = l_DPlan3_PlanD_OkPlan_refine___redArg(v_inst_1440_, v_K_1441_, v_o_1442_, v_t_1443_, v_r_1444_);
lean_dec(v_t_1443_);
return v_res_1445_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine(lean_object* v_Op_1446_, lean_object* v_V_1447_, lean_object* v_inst_1448_, lean_object* v_inst_1449_, lean_object* v_K_1450_, lean_object* v_o_1451_, lean_object* v_t_1452_, lean_object* v_r_1453_){
_start:
{
lean_object* v___x_1454_; 
v___x_1454_ = l_DPlan3_PlanD_OkPlan_refine___redArg(v_inst_1448_, v_K_1450_, v_o_1451_, v_t_1452_, v_r_1453_);
return v___x_1454_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___boxed(lean_object* v_Op_1455_, lean_object* v_V_1456_, lean_object* v_inst_1457_, lean_object* v_inst_1458_, lean_object* v_K_1459_, lean_object* v_o_1460_, lean_object* v_t_1461_, lean_object* v_r_1462_){
_start:
{
lean_object* v_res_1463_; 
v_res_1463_ = l_DPlan3_PlanD_OkPlan_refine(v_Op_1455_, v_V_1456_, v_inst_1457_, v_inst_1458_, v_K_1459_, v_o_1460_, v_t_1461_, v_r_1462_);
lean_dec(v_t_1461_);
return v_res_1463_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___redArg(lean_object* v_inst_1464_, lean_object* v_K_1465_, lean_object* v_o_1466_, lean_object* v_t_1467_, lean_object* v_c_1468_, lean_object* v_certs_1469_){
_start:
{
lean_object* v___x_1470_; 
v___x_1470_ = l_DPlan3_PlanD_zoomInD___redArg(v_inst_1464_, v_K_1465_, v_o_1466_, v_t_1467_, v_c_1468_, v_certs_1469_);
if (lean_obj_tag(v___x_1470_) == 0)
{
lean_object* v___x_1471_; 
v___x_1471_ = lean_box(0);
return v___x_1471_;
}
else
{
lean_object* v_val_1472_; lean_object* v___x_1474_; uint8_t v_isShared_1475_; uint8_t v_isSharedCheck_1479_; 
v_val_1472_ = lean_ctor_get(v___x_1470_, 0);
v_isSharedCheck_1479_ = !lean_is_exclusive(v___x_1470_);
if (v_isSharedCheck_1479_ == 0)
{
v___x_1474_ = v___x_1470_;
v_isShared_1475_ = v_isSharedCheck_1479_;
goto v_resetjp_1473_;
}
else
{
lean_inc(v_val_1472_);
lean_dec(v___x_1470_);
v___x_1474_ = lean_box(0);
v_isShared_1475_ = v_isSharedCheck_1479_;
goto v_resetjp_1473_;
}
v_resetjp_1473_:
{
lean_object* v___x_1477_; 
if (v_isShared_1475_ == 0)
{
v___x_1477_ = v___x_1474_;
goto v_reusejp_1476_;
}
else
{
lean_object* v_reuseFailAlloc_1478_; 
v_reuseFailAlloc_1478_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_1478_, 0, v_val_1472_);
v___x_1477_ = v_reuseFailAlloc_1478_;
goto v_reusejp_1476_;
}
v_reusejp_1476_:
{
return v___x_1477_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___redArg___boxed(lean_object* v_inst_1480_, lean_object* v_K_1481_, lean_object* v_o_1482_, lean_object* v_t_1483_, lean_object* v_c_1484_, lean_object* v_certs_1485_){
_start:
{
lean_object* v_res_1486_; 
v_res_1486_ = l_DPlan3_PlanD_OkPlan_zoomIn___redArg(v_inst_1480_, v_K_1481_, v_o_1482_, v_t_1483_, v_c_1484_, v_certs_1485_);
lean_dec(v_t_1483_);
return v_res_1486_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn(lean_object* v_Op_1487_, lean_object* v_V_1488_, lean_object* v_inst_1489_, lean_object* v_inst_1490_, lean_object* v_K_1491_, lean_object* v_o_1492_, lean_object* v_t_1493_, lean_object* v_c_1494_, lean_object* v_certs_1495_){
_start:
{
lean_object* v___x_1496_; 
v___x_1496_ = l_DPlan3_PlanD_OkPlan_zoomIn___redArg(v_inst_1489_, v_K_1491_, v_o_1492_, v_t_1493_, v_c_1494_, v_certs_1495_);
return v___x_1496_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___boxed(lean_object* v_Op_1497_, lean_object* v_V_1498_, lean_object* v_inst_1499_, lean_object* v_inst_1500_, lean_object* v_K_1501_, lean_object* v_o_1502_, lean_object* v_t_1503_, lean_object* v_c_1504_, lean_object* v_certs_1505_){
_start:
{
lean_object* v_res_1506_; 
v_res_1506_ = l_DPlan3_PlanD_OkPlan_zoomIn(v_Op_1497_, v_V_1498_, v_inst_1499_, v_inst_1500_, v_K_1501_, v_o_1502_, v_t_1503_, v_c_1504_, v_certs_1505_);
lean_dec(v_t_1503_);
return v_res_1506_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut___redArg(lean_object* v_K_1507_, lean_object* v_o_1508_, lean_object* v_t_1509_){
_start:
{
lean_object* v___x_1510_; 
v___x_1510_ = l_DPlan3_PlanD_zoomOutD___redArg(v_K_1507_, v_o_1508_, v_t_1509_);
if (lean_obj_tag(v___x_1510_) == 0)
{
lean_object* v___x_1511_; 
v___x_1511_ = lean_box(0);
return v___x_1511_;
}
else
{
lean_object* v_val_1512_; lean_object* v___x_1514_; uint8_t v_isShared_1515_; uint8_t v_isSharedCheck_1519_; 
v_val_1512_ = lean_ctor_get(v___x_1510_, 0);
v_isSharedCheck_1519_ = !lean_is_exclusive(v___x_1510_);
if (v_isSharedCheck_1519_ == 0)
{
v___x_1514_ = v___x_1510_;
v_isShared_1515_ = v_isSharedCheck_1519_;
goto v_resetjp_1513_;
}
else
{
lean_inc(v_val_1512_);
lean_dec(v___x_1510_);
v___x_1514_ = lean_box(0);
v_isShared_1515_ = v_isSharedCheck_1519_;
goto v_resetjp_1513_;
}
v_resetjp_1513_:
{
lean_object* v___x_1517_; 
if (v_isShared_1515_ == 0)
{
v___x_1517_ = v___x_1514_;
goto v_reusejp_1516_;
}
else
{
lean_object* v_reuseFailAlloc_1518_; 
v_reuseFailAlloc_1518_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_1518_, 0, v_val_1512_);
v___x_1517_ = v_reuseFailAlloc_1518_;
goto v_reusejp_1516_;
}
v_reusejp_1516_:
{
return v___x_1517_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut___redArg___boxed(lean_object* v_K_1520_, lean_object* v_o_1521_, lean_object* v_t_1522_){
_start:
{
lean_object* v_res_1523_; 
v_res_1523_ = l_DPlan3_PlanD_OkPlan_zoomOut___redArg(v_K_1520_, v_o_1521_, v_t_1522_);
lean_dec(v_t_1522_);
return v_res_1523_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut(lean_object* v_Op_1524_, lean_object* v_V_1525_, lean_object* v_inst_1526_, lean_object* v_inst_1527_, lean_object* v_K_1528_, lean_object* v_o_1529_, lean_object* v_t_1530_){
_start:
{
lean_object* v___x_1531_; 
v___x_1531_ = l_DPlan3_PlanD_OkPlan_zoomOut___redArg(v_K_1528_, v_o_1529_, v_t_1530_);
return v___x_1531_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomOut___boxed(lean_object* v_Op_1532_, lean_object* v_V_1533_, lean_object* v_inst_1534_, lean_object* v_inst_1535_, lean_object* v_K_1536_, lean_object* v_o_1537_, lean_object* v_t_1538_){
_start:
{
lean_object* v_res_1539_; 
v_res_1539_ = l_DPlan3_PlanD_OkPlan_zoomOut(v_Op_1532_, v_V_1533_, v_inst_1534_, v_inst_1535_, v_K_1536_, v_o_1537_, v_t_1538_);
lean_dec(v_t_1538_);
lean_dec_ref(v_inst_1534_);
return v_res_1539_;
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_OkPlan_refine_match__1_splitter___redArg(lean_object* v_x_1540_, lean_object* v_h__1_1541_, lean_object* v_h__2_1542_){
_start:
{
if (lean_obj_tag(v_x_1540_) == 0)
{
lean_object* v___x_1543_; 
lean_dec(v_h__1_1541_);
v___x_1543_ = lean_apply_1(v_h__2_1542_, lean_box(0));
return v___x_1543_;
}
else
{
lean_object* v_val_1544_; lean_object* v___x_1545_; 
lean_dec(v_h__2_1542_);
v_val_1544_ = lean_ctor_get(v_x_1540_, 0);
lean_inc(v_val_1544_);
lean_dec_ref_known(v_x_1540_, 1);
v___x_1545_ = lean_apply_2(v_h__1_1541_, v_val_1544_, lean_box(0));
return v___x_1545_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_OkPlan_refine_match__1_splitter(lean_object* v_Op_1546_, lean_object* v_V_1547_, lean_object* v_K_1548_, lean_object* v_motive_1549_, lean_object* v_x_1550_, lean_object* v_h__1_1551_, lean_object* v_h__2_1552_){
_start:
{
if (lean_obj_tag(v_x_1550_) == 0)
{
lean_object* v___x_1553_; 
lean_dec(v_h__1_1551_);
v___x_1553_ = lean_apply_1(v_h__2_1552_, lean_box(0));
return v___x_1553_;
}
else
{
lean_object* v_val_1554_; lean_object* v___x_1555_; 
lean_dec(v_h__2_1552_);
v_val_1554_ = lean_ctor_get(v_x_1550_, 0);
lean_inc(v_val_1554_);
lean_dec_ref_known(v_x_1550_, 1);
v___x_1555_ = lean_apply_2(v_h__1_1551_, v_val_1554_, lean_box(0));
return v___x_1555_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlan3_0__DPlan3_PlanD_OkPlan_refine_match__1_splitter___boxed(lean_object* v_Op_1556_, lean_object* v_V_1557_, lean_object* v_K_1558_, lean_object* v_motive_1559_, lean_object* v_x_1560_, lean_object* v_h__1_1561_, lean_object* v_h__2_1562_){
_start:
{
lean_object* v_res_1563_; 
v_res_1563_ = l___private_DPlan3_0__DPlan3_PlanD_OkPlan_refine_match__1_splitter(v_Op_1556_, v_V_1557_, v_K_1558_, v_motive_1559_, v_x_1560_, v_h__1_1561_, v_h__2_1562_);
lean_dec_ref(v_K_1558_);
return v_res_1563_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_start___redArg(lean_object* v_w_1564_, lean_object* v_R_1565_, lean_object* v_W_1566_){
_start:
{
lean_object* v___x_1567_; 
v___x_1567_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1567_, 0, v_w_1564_);
lean_ctor_set(v___x_1567_, 1, v_R_1565_);
lean_ctor_set(v___x_1567_, 2, v_W_1566_);
return v___x_1567_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_start(lean_object* v_Op_1568_, lean_object* v_V_1569_, lean_object* v_K_1570_, lean_object* v_w_1571_, lean_object* v_R_1572_, lean_object* v_W_1573_){
_start:
{
lean_object* v___x_1574_; 
v___x_1574_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1574_, 0, v_w_1571_);
lean_ctor_set(v___x_1574_, 1, v_R_1572_);
lean_ctor_set(v___x_1574_, 2, v_W_1573_);
return v___x_1574_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_start___boxed(lean_object* v_Op_1575_, lean_object* v_V_1576_, lean_object* v_K_1577_, lean_object* v_w_1578_, lean_object* v_R_1579_, lean_object* v_W_1580_){
_start:
{
lean_object* v_res_1581_; 
v_res_1581_ = l_DPlan3_PlanD_OkPlan_start(v_Op_1575_, v_V_1576_, v_K_1577_, v_w_1578_, v_R_1579_, v_W_1580_);
lean_dec_ref(v_K_1577_);
return v_res_1581_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Plan3(uint8_t builtin);
lean_object* initialize_Obj3(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_DPlan3(uint8_t builtin) {
lean_object * res;
if (_G_initialized) return lean_io_result_mk_ok(lean_box(0));
_G_initialized = true;
lean_initialize_runtime_module();
res = initialize_Init(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Init(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Plan3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Obj3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
