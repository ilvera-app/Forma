// Lean compiler output
// Module: InstPlanD
// Imports: public import Init public meta import Init public import DPlan3 public import Inst8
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
extern lean_object* l_Inst8_m8;
lean_object* l_DPlan3_PlanD_getAt___redArg(lean_object*, lean_object*);
lean_object* l_DPlan3_PlanD_rdD___redArg(lean_object*, lean_object*);
uint8_t l_List_all___at___00DPlan3_subsetB_spec__0(lean_object*, lean_object*);
lean_object* l_DPlan3_PlanD_wrD___redArg(lean_object*);
lean_object* l_DPlan3_PlanD_fillAt___redArg(lean_object*, lean_object*, lean_object*);
uint8_t l_Bridge3_raceFreeB___redArg(lean_object*, lean_object*);
lean_object* l_Bridge3_sym___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Bridge3_certFor___redArg(lean_object*, lean_object*);
uint8_t l_Kernel_checkEq___at___00M8_check_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_World3_wr___redArg(lean_object*);
lean_object* l_DPlan3_sumSeq___redArg(lean_object*, lean_object*);
uint8_t l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(lean_object*, lean_object*);
uint8_t l_DPlan3_PlanD_indepB___redArg(lean_object*, lean_object*, lean_object*);
lean_object* l_DPlan3_id0___redArg();
lean_object* l_DPlan3_sumW___redArg(lean_object*, lean_object*, lean_object*);
lean_object* l_Bridge3_Calc_G___redArg(lean_object*);
lean_object* l_World3_rd(lean_object*, lean_object*);
lean_object* l_M8_tlit(lean_object*);
lean_object* l_M8_tadd(lean_object*, lean_object*);
lean_object* l_M8_tite(lean_object*, lean_object*, lean_object*);
lean_object* l_M8_tmul(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_InstPlanD_st(lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_InstPlanD_rootW___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_rootW___closed__0 = (const lean_object*)&l_InstPlanD_rootW___closed__0_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_InstPlanD_rootW___closed__0_value)}};
static const lean_object* l_InstPlanD_rootW___closed__1 = (const lean_object*)&l_InstPlanD_rootW___closed__1_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_InstPlanD_rootW___closed__2 = (const lean_object*)&l_InstPlanD_rootW___closed__2_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1)),((lean_object*)&l_InstPlanD_rootW___closed__2_value)}};
static const lean_object* l_InstPlanD_rootW___closed__3 = (const lean_object*)&l_InstPlanD_rootW___closed__3_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_rootW___closed__4 = (const lean_object*)&l_InstPlanD_rootW___closed__4_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_InstPlanD_rootW___closed__4_value)}};
static const lean_object* l_InstPlanD_rootW___closed__5 = (const lean_object*)&l_InstPlanD_rootW___closed__5_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__5_value)}};
static const lean_object* l_InstPlanD_rootW___closed__6 = (const lean_object*)&l_InstPlanD_rootW___closed__6_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__7_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__6_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_rootW___closed__7 = (const lean_object*)&l_InstPlanD_rootW___closed__7_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__8_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__3_value),((lean_object*)&l_InstPlanD_rootW___closed__7_value)}};
static const lean_object* l_InstPlanD_rootW___closed__8 = (const lean_object*)&l_InstPlanD_rootW___closed__8_value;
static const lean_ctor_object l_InstPlanD_rootW___closed__9_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__1_value),((lean_object*)&l_InstPlanD_rootW___closed__8_value)}};
static const lean_object* l_InstPlanD_rootW___closed__9 = (const lean_object*)&l_InstPlanD_rootW___closed__9_value;
LEAN_EXPORT const lean_object* l_InstPlanD_rootW = (const lean_object*)&l_InstPlanD_rootW___closed__9_value;
static const lean_ctor_object l_InstPlanD_aW___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_aW___closed__0 = (const lean_object*)&l_InstPlanD_aW___closed__0_value;
static const lean_ctor_object l_InstPlanD_aW___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_aW___closed__0_value)}};
static const lean_object* l_InstPlanD_aW___closed__1 = (const lean_object*)&l_InstPlanD_aW___closed__1_value;
static const lean_ctor_object l_InstPlanD_aW___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_aW___closed__1_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_aW___closed__2 = (const lean_object*)&l_InstPlanD_aW___closed__2_value;
static const lean_ctor_object l_InstPlanD_aW___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__1_value),((lean_object*)&l_InstPlanD_aW___closed__2_value)}};
static const lean_object* l_InstPlanD_aW___closed__3 = (const lean_object*)&l_InstPlanD_aW___closed__3_value;
LEAN_EXPORT const lean_object* l_InstPlanD_aW = (const lean_object*)&l_InstPlanD_aW___closed__3_value;
static const lean_ctor_object l_InstPlanD_bW___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__4_value)}};
static const lean_object* l_InstPlanD_bW___closed__0 = (const lean_object*)&l_InstPlanD_bW___closed__0_value;
static const lean_ctor_object l_InstPlanD_bW___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_bW___closed__0_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_bW___closed__1 = (const lean_object*)&l_InstPlanD_bW___closed__1_value;
static const lean_ctor_object l_InstPlanD_bW___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__3_value),((lean_object*)&l_InstPlanD_bW___closed__1_value)}};
static const lean_object* l_InstPlanD_bW___closed__2 = (const lean_object*)&l_InstPlanD_bW___closed__2_value;
LEAN_EXPORT const lean_object* l_InstPlanD_bW = (const lean_object*)&l_InstPlanD_bW___closed__2_value;
static const lean_ctor_object l_InstPlanD_top___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_top___closed__0 = (const lean_object*)&l_InstPlanD_top___closed__0_value;
static const lean_ctor_object l_InstPlanD_top___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*3 + 0, .m_other = 3, .m_tag = 0}, .m_objs = {((lean_object*)&l_InstPlanD_aW___closed__3_value),((lean_object*)&l_InstPlanD_top___closed__0_value),((lean_object*)&l_InstPlanD_aW___closed__0_value)}};
static const lean_object* l_InstPlanD_top___closed__1 = (const lean_object*)&l_InstPlanD_top___closed__1_value;
static const lean_ctor_object l_InstPlanD_top___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_top___closed__2 = (const lean_object*)&l_InstPlanD_top___closed__2_value;
static const lean_ctor_object l_InstPlanD_top___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*3 + 0, .m_other = 3, .m_tag = 0}, .m_objs = {((lean_object*)&l_InstPlanD_bW___closed__2_value),((lean_object*)&l_InstPlanD_top___closed__2_value),((lean_object*)&l_InstPlanD_rootW___closed__4_value)}};
static const lean_object* l_InstPlanD_top___closed__3 = (const lean_object*)&l_InstPlanD_top___closed__3_value;
static const lean_ctor_object l_InstPlanD_top___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*6 + 0, .m_other = 6, .m_tag = 3}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__9_value),((lean_object*)&l_InstPlanD_aW___closed__3_value),((lean_object*)&l_InstPlanD_bW___closed__2_value),((lean_object*)&l_InstPlanD_top___closed__1_value),((lean_object*)&l_InstPlanD_top___closed__3_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_top___closed__4 = (const lean_object*)&l_InstPlanD_top___closed__4_value;
LEAN_EXPORT const lean_object* l_InstPlanD_top = (const lean_object*)&l_InstPlanD_top___closed__4_value;
static const lean_ctor_object l_InstPlanD_c1___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_InstPlanD_rootW___closed__0_value)}};
static const lean_object* l_InstPlanD_c1___closed__0 = (const lean_object*)&l_InstPlanD_c1___closed__0_value;
LEAN_EXPORT const lean_object* l_InstPlanD_c1 = (const lean_object*)&l_InstPlanD_c1___closed__0_value;
static const lean_ctor_object l_InstPlanD_c2___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1)),((lean_object*)&l_InstPlanD_rootW___closed__2_value)}};
static const lean_object* l_InstPlanD_c2___closed__0 = (const lean_object*)&l_InstPlanD_c2___closed__0_value;
LEAN_EXPORT const lean_object* l_InstPlanD_c2 = (const lean_object*)&l_InstPlanD_c2___closed__0_value;
LEAN_EXPORT uint8_t l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___lam__0(lean_object*);
static const lean_closure_object l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___lam__0, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___closed__0 = (const lean_object*)&l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___closed__0_value;
LEAN_EXPORT uint8_t l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_InstPlanD_left__in___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_left__in___closed__0 = (const lean_object*)&l_InstPlanD_left__in___closed__0_value;
static lean_once_cell_t l_InstPlanD_left__in___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_left__in___closed__1;
LEAN_EXPORT lean_object* l_InstPlanD_left__in;
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_InstPlanD_both__in___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlanD_both__in___closed__0 = (const lean_object*)&l_InstPlanD_both__in___closed__0_value;
static lean_once_cell_t l_InstPlanD_both__in___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_both__in___closed__1;
LEAN_EXPORT lean_object* l_InstPlanD_both__in;
static const lean_ctor_object l_InstPlanD_start___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)&l_InstPlanD_top___closed__2_value)}};
static const lean_object* l_InstPlanD_start___closed__0 = (const lean_object*)&l_InstPlanD_start___closed__0_value;
static const lean_ctor_object l_InstPlanD_start___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*3 + 0, .m_other = 3, .m_tag = 0}, .m_objs = {((lean_object*)&l_InstPlanD_rootW___closed__9_value),((lean_object*)&l_InstPlanD_start___closed__0_value),((lean_object*)&l_InstPlanD_rootW___closed__5_value)}};
static const lean_object* l_InstPlanD_start___closed__1 = (const lean_object*)&l_InstPlanD_start___closed__1_value;
LEAN_EXPORT const lean_object* l_InstPlanD_start = (const lean_object*)&l_InstPlanD_start___closed__1_value;
LEAN_EXPORT uint8_t l_List_beq___at___00DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5_spec__8(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_beq___at___00DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5_spec__8___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___closed__0;
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_InstPlanD_s1___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_s1___closed__0;
LEAN_EXPORT lean_object* l_InstPlanD_s1;
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_InstPlanD_s2;
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_InstPlanD_s3;
static lean_once_cell_t l_InstPlanD_fA___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fA___closed__0;
static lean_once_cell_t l_InstPlanD_fA___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fA___closed__1;
static lean_once_cell_t l_InstPlanD_fA___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fA___closed__2;
static lean_once_cell_t l_InstPlanD_fA___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fA___closed__3;
LEAN_EXPORT lean_object* l_InstPlanD_fA;
static const lean_ctor_object l_InstPlanD_fB___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_InstPlanD_fB___closed__0 = (const lean_object*)&l_InstPlanD_fB___closed__0_value;
static lean_once_cell_t l_InstPlanD_fB___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fB___closed__1;
static lean_once_cell_t l_InstPlanD_fB___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fB___closed__2;
static lean_once_cell_t l_InstPlanD_fB___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fB___closed__3;
static lean_once_cell_t l_InstPlanD_fB___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fB___closed__4;
LEAN_EXPORT lean_object* l_InstPlanD_fB;
static lean_once_cell_t l_InstPlanD_fRoot___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot___closed__0;
static lean_once_cell_t l_InstPlanD_fRoot___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot___closed__1;
static lean_once_cell_t l_InstPlanD_fRoot___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot___closed__2;
static lean_once_cell_t l_InstPlanD_fRoot___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot___closed__3;
LEAN_EXPORT lean_object* l_InstPlanD_fRoot;
static lean_once_cell_t l_InstPlanD_flow___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow___closed__0;
static lean_once_cell_t l_InstPlanD_flow___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow___closed__1;
static lean_once_cell_t l_InstPlanD_flow___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow___closed__2;
LEAN_EXPORT lean_object* l_InstPlanD_flow;
static lean_once_cell_t l_InstPlanD_fRoot2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot2___closed__0;
static lean_once_cell_t l_InstPlanD_fRoot2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot2___closed__1;
static lean_once_cell_t l_InstPlanD_fRoot2___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot2___closed__2;
static lean_once_cell_t l_InstPlanD_fRoot2___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRoot2___closed__3;
LEAN_EXPORT lean_object* l_InstPlanD_fRoot2;
static lean_once_cell_t l_InstPlanD_flow2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2___closed__0;
static lean_once_cell_t l_InstPlanD_flow2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2___closed__1;
static lean_once_cell_t l_InstPlanD_flow2___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2___closed__2;
static lean_once_cell_t l_InstPlanD_flow2___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2___closed__3;
static lean_once_cell_t l_InstPlanD_flow2___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2___closed__4;
static lean_once_cell_t l_InstPlanD_flow2___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2___closed__5;
static lean_once_cell_t l_InstPlanD_flow2___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2___closed__6;
LEAN_EXPORT lean_object* l_InstPlanD_flow2;
static lean_once_cell_t l_InstPlanD_flow2__nocert___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flow2__nocert___closed__0;
LEAN_EXPORT lean_object* l_InstPlanD_flow2__nocert;
static lean_once_cell_t l_InstPlanD_fRootBad___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRootBad___closed__0;
static lean_once_cell_t l_InstPlanD_fRootBad___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRootBad___closed__1;
static lean_once_cell_t l_InstPlanD_fRootBad___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRootBad___closed__2;
static lean_once_cell_t l_InstPlanD_fRootBad___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRootBad___closed__3;
LEAN_EXPORT lean_object* l_InstPlanD_fRootBad;
static lean_once_cell_t l_InstPlanD_flowBad___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flowBad___closed__0;
LEAN_EXPORT lean_object* l_InstPlanD_flowBad;
static lean_once_cell_t l_InstPlanD_fRootSmall___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRootSmall___closed__0;
static lean_once_cell_t l_InstPlanD_fRootSmall___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_fRootSmall___closed__1;
LEAN_EXPORT lean_object* l_InstPlanD_fRootSmall;
static lean_once_cell_t l_InstPlanD_flowSmall___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_flowSmall___closed__0;
LEAN_EXPORT lean_object* l_InstPlanD_flowSmall;
static lean_once_cell_t l_InstPlanD_iRoot___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_iRoot___closed__0;
static lean_once_cell_t l_InstPlanD_iRoot___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_iRoot___closed__1;
static lean_once_cell_t l_InstPlanD_iRoot___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_iRoot___closed__2;
static lean_once_cell_t l_InstPlanD_iRoot___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_iRoot___closed__3;
LEAN_EXPORT lean_object* l_InstPlanD_iRoot;
static const lean_ctor_object l_InstPlanD_iA___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_InstPlanD_rootW___closed__2_value)}};
static const lean_object* l_InstPlanD_iA___closed__0 = (const lean_object*)&l_InstPlanD_iA___closed__0_value;
static const lean_ctor_object l_InstPlanD_iA___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlanD_iA___closed__0_value),((lean_object*)&l_InstPlanD_aW___closed__2_value)}};
static const lean_object* l_InstPlanD_iA___closed__1 = (const lean_object*)&l_InstPlanD_iA___closed__1_value;
LEAN_EXPORT const lean_object* l_InstPlanD_iA = (const lean_object*)&l_InstPlanD_iA___closed__1_value;
static lean_once_cell_t l_InstPlanD_iB___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_iB___closed__0;
static lean_once_cell_t l_InstPlanD_iB___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_iB___closed__1;
LEAN_EXPORT lean_object* l_InstPlanD_iB;
static const lean_ctor_object l_InstPlanD_choice___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*3 + 0, .m_other = 3, .m_tag = 0}, .m_objs = {((lean_object*)&l_InstPlanD_iA___closed__1_value),((lean_object*)&l_InstPlanD_top___closed__2_value),((lean_object*)&l_InstPlanD_aW___closed__0_value)}};
static const lean_object* l_InstPlanD_choice___closed__0 = (const lean_object*)&l_InstPlanD_choice___closed__0_value;
static lean_once_cell_t l_InstPlanD_choice___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_choice___closed__1;
static lean_once_cell_t l_InstPlanD_choice___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_choice___closed__2;
LEAN_EXPORT lean_object* l_InstPlanD_choice;
static lean_once_cell_t l_InstPlanD_choiceBad___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlanD_choiceBad___closed__0;
LEAN_EXPORT lean_object* l_InstPlanD_choiceBad;
LEAN_EXPORT lean_object* l_InstPlanD_st(lean_object* v_r_1_, lean_object* v_00_u03c3_2_, lean_object* v_path_3_){
_start:
{
uint8_t v___x_4_; lean_object* v___x_5_; 
v___x_4_ = 1;
v___x_5_ = lean_alloc_ctor(0, 3, 1);
lean_ctor_set(v___x_5_, 0, v_r_1_);
lean_ctor_set(v___x_5_, 1, v_00_u03c3_2_);
lean_ctor_set(v___x_5_, 2, v_path_3_);
lean_ctor_set_uint8(v___x_5_, sizeof(void*)*3, v___x_4_);
return v___x_5_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(lean_object* v_K_85_, lean_object* v_t1_86_, lean_object* v_t2_87_, lean_object* v_sts_88_){
_start:
{
lean_object* v_I_89_; lean_object* v_R_90_; uint8_t v___x_91_; 
v_I_89_ = lean_ctor_get(v_K_85_, 0);
v_R_90_ = lean_ctor_get(v_K_85_, 2);
v___x_91_ = l_Kernel_checkEq___at___00M8_check_spec__0___redArg(v_I_89_, v_R_90_, v_t1_86_, v_t2_87_, v_sts_88_);
return v___x_91_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg___boxed(lean_object* v_K_92_, lean_object* v_t1_93_, lean_object* v_t2_94_, lean_object* v_sts_95_){
_start:
{
uint8_t v_res_96_; lean_object* v_r_97_; 
v_res_96_ = l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_K_92_, v_t1_93_, v_t2_94_, v_sts_95_);
lean_dec_ref(v_t2_94_);
lean_dec_ref(v_K_92_);
v_r_97_ = lean_box(v_res_96_);
return v_r_97_;
}
}
LEAN_EXPORT lean_object* l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___lam__0(lean_object* v___y_98_){
_start:
{
lean_object* v___x_99_; 
v___x_99_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_99_, 0, v___y_98_);
return v___x_99_;
}
}
LEAN_EXPORT uint8_t l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg(lean_object* v_K_101_, lean_object* v_p_102_, lean_object* v_certs_103_, lean_object* v_x_104_){
_start:
{
if (lean_obj_tag(v_x_104_) == 0)
{
lean_object* v_a_105_; lean_object* v_a_106_; lean_object* v___f_107_; lean_object* v___x_108_; lean_object* v___x_109_; uint8_t v___x_110_; 
v_a_105_ = lean_ctor_get(v_x_104_, 0);
lean_inc_n(v_a_105_, 2);
v_a_106_ = lean_ctor_get(v_x_104_, 1);
lean_inc_ref(v_a_106_);
lean_dec_ref_known(v_x_104_, 2);
v___f_107_ = ((lean_object*)(l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___closed__0));
lean_inc_ref(v_K_101_);
v___x_108_ = l_Bridge3_sym___redArg(v_K_101_, v_p_102_, v___f_107_, v_a_105_);
v___x_109_ = l_Bridge3_certFor___redArg(v_certs_103_, v_a_105_);
lean_dec(v_a_105_);
v___x_110_ = l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_K_101_, v___x_108_, v_a_106_, v___x_109_);
lean_dec_ref(v_a_106_);
lean_dec_ref(v_K_101_);
return v___x_110_;
}
else
{
lean_object* v_a_111_; lean_object* v___x_112_; uint8_t v___x_113_; 
lean_dec_ref(v_K_101_);
v_a_111_ = lean_ctor_get(v_x_104_, 0);
lean_inc(v_a_111_);
lean_dec_ref_known(v_x_104_, 1);
v___x_112_ = l_World3_wr___redArg(v_p_102_);
v___x_113_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_111_, v___x_112_);
lean_dec(v___x_112_);
lean_dec(v_a_111_);
return v___x_113_;
}
}
}
LEAN_EXPORT lean_object* l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg___boxed(lean_object* v_K_114_, lean_object* v_p_115_, lean_object* v_certs_116_, lean_object* v_x_117_){
_start:
{
uint8_t v_res_118_; lean_object* v_r_119_; 
v_res_118_ = l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg(v_K_114_, v_p_115_, v_certs_116_, v_x_117_);
lean_dec(v_certs_116_);
v_r_119_ = lean_box(v_res_118_);
return v_r_119_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg(lean_object* v_K_120_, lean_object* v_p_121_, lean_object* v_certs_122_, lean_object* v_x_123_){
_start:
{
if (lean_obj_tag(v_x_123_) == 0)
{
uint8_t v___x_124_; 
lean_dec(v_p_121_);
lean_dec_ref(v_K_120_);
v___x_124_ = 1;
return v___x_124_;
}
else
{
lean_object* v_head_125_; lean_object* v_tail_126_; uint8_t v___x_127_; 
v_head_125_ = lean_ctor_get(v_x_123_, 0);
lean_inc(v_head_125_);
v_tail_126_ = lean_ctor_get(v_x_123_, 1);
lean_inc(v_tail_126_);
lean_dec_ref_known(v_x_123_, 2);
lean_inc(v_p_121_);
lean_inc_ref(v_K_120_);
v___x_127_ = l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg(v_K_120_, v_p_121_, v_certs_122_, v_head_125_);
if (v___x_127_ == 0)
{
lean_dec(v_tail_126_);
lean_dec(v_p_121_);
lean_dec_ref(v_K_120_);
return v___x_127_;
}
else
{
v_x_123_ = v_tail_126_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg___boxed(lean_object* v_K_129_, lean_object* v_p_130_, lean_object* v_certs_131_, lean_object* v_x_132_){
_start:
{
uint8_t v_res_133_; lean_object* v_r_134_; 
v_res_133_ = l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg(v_K_129_, v_p_130_, v_certs_131_, v_x_132_);
lean_dec(v_certs_131_);
v_r_134_ = lean_box(v_res_133_);
return v_r_134_;
}
}
LEAN_EXPORT uint8_t l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg(lean_object* v_K_135_, lean_object* v_w_136_, lean_object* v_p_137_, lean_object* v_certs_138_){
_start:
{
uint8_t v___x_139_; 
lean_inc(v_p_137_);
lean_inc_ref(v_K_135_);
v___x_139_ = l_Bridge3_raceFreeB___redArg(v_K_135_, v_p_137_);
if (v___x_139_ == 0)
{
lean_dec(v_p_137_);
lean_dec(v_w_136_);
lean_dec_ref(v_K_135_);
return v___x_139_;
}
else
{
uint8_t v___x_140_; 
v___x_140_ = l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg(v_K_135_, v_p_137_, v_certs_138_, v_w_136_);
return v___x_140_;
}
}
}
LEAN_EXPORT lean_object* l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg___boxed(lean_object* v_K_141_, lean_object* v_w_142_, lean_object* v_p_143_, lean_object* v_certs_144_){
_start:
{
uint8_t v_res_145_; lean_object* v_r_146_; 
v_res_145_ = l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg(v_K_141_, v_w_142_, v_p_143_, v_certs_144_);
lean_dec(v_certs_144_);
v_r_146_ = lean_box(v_res_145_);
return v_r_146_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg(lean_object* v_K_147_, lean_object* v_p_148_, lean_object* v_t_149_, lean_object* v_c_150_, lean_object* v_certs_151_){
_start:
{
lean_object* v___x_152_; 
lean_inc_ref(v_p_148_);
v___x_152_ = l_DPlan3_PlanD_getAt___redArg(v_p_148_, v_t_149_);
if (lean_obj_tag(v___x_152_) == 1)
{
lean_object* v_val_153_; lean_object* v___x_155_; uint8_t v_isShared_156_; uint8_t v_isSharedCheck_181_; 
v_val_153_ = lean_ctor_get(v___x_152_, 0);
v_isSharedCheck_181_ = !lean_is_exclusive(v___x_152_);
if (v_isSharedCheck_181_ == 0)
{
v___x_155_ = v___x_152_;
v_isShared_156_ = v_isSharedCheck_181_;
goto v_resetjp_154_;
}
else
{
lean_inc(v_val_153_);
lean_dec(v___x_152_);
v___x_155_ = lean_box(0);
v_isShared_156_ = v_isSharedCheck_181_;
goto v_resetjp_154_;
}
v_resetjp_154_:
{
if (lean_obj_tag(v_val_153_) == 0)
{
lean_object* v_a_157_; lean_object* v_a_158_; lean_object* v_a_159_; lean_object* v___x_161_; uint8_t v_isShared_162_; uint8_t v_isSharedCheck_179_; 
v_a_157_ = lean_ctor_get(v_val_153_, 0);
v_a_158_ = lean_ctor_get(v_val_153_, 1);
v_a_159_ = lean_ctor_get(v_val_153_, 2);
v_isSharedCheck_179_ = !lean_is_exclusive(v_val_153_);
if (v_isSharedCheck_179_ == 0)
{
v___x_161_ = v_val_153_;
v_isShared_162_ = v_isSharedCheck_179_;
goto v_resetjp_160_;
}
else
{
lean_inc(v_a_159_);
lean_inc(v_a_158_);
lean_inc(v_a_157_);
lean_dec(v_val_153_);
v___x_161_ = lean_box(0);
v_isShared_162_ = v_isSharedCheck_179_;
goto v_resetjp_160_;
}
v_resetjp_160_:
{
uint8_t v___x_163_; 
lean_inc(v_c_150_);
lean_inc(v_a_157_);
lean_inc_ref(v_K_147_);
v___x_163_ = l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg(v_K_147_, v_a_157_, v_c_150_, v_certs_151_);
if (v___x_163_ == 0)
{
lean_object* v___x_164_; 
lean_del_object(v___x_161_);
lean_dec(v_a_159_);
lean_dec(v_a_158_);
lean_dec(v_a_157_);
lean_del_object(v___x_155_);
lean_dec(v_certs_151_);
lean_dec(v_c_150_);
lean_dec_ref(v_p_148_);
lean_dec_ref(v_K_147_);
v___x_164_ = lean_box(0);
return v___x_164_;
}
else
{
lean_object* v___x_165_; lean_object* v___x_166_; uint8_t v___x_167_; 
v___x_165_ = l_Bridge3_Calc_G___redArg(v_K_147_);
lean_inc(v_c_150_);
v___x_166_ = l_World3_rd(v___x_165_, v_c_150_);
v___x_167_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_158_, v___x_166_);
lean_dec(v___x_166_);
lean_dec(v_a_158_);
if (v___x_167_ == 0)
{
lean_object* v___x_168_; 
lean_del_object(v___x_161_);
lean_dec(v_a_159_);
lean_dec(v_a_157_);
lean_del_object(v___x_155_);
lean_dec(v_certs_151_);
lean_dec(v_c_150_);
lean_dec_ref(v_p_148_);
v___x_168_ = lean_box(0);
return v___x_168_;
}
else
{
lean_object* v___x_169_; uint8_t v___x_170_; 
lean_inc(v_c_150_);
v___x_169_ = l_World3_wr___redArg(v_c_150_);
v___x_170_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_159_, v___x_169_);
lean_dec(v___x_169_);
lean_dec(v_a_159_);
if (v___x_170_ == 0)
{
lean_object* v___x_171_; 
lean_del_object(v___x_161_);
lean_dec(v_a_157_);
lean_del_object(v___x_155_);
lean_dec(v_certs_151_);
lean_dec(v_c_150_);
lean_dec_ref(v_p_148_);
v___x_171_ = lean_box(0);
return v___x_171_;
}
else
{
lean_object* v___x_173_; 
if (v_isShared_162_ == 0)
{
lean_ctor_set_tag(v___x_161_, 1);
lean_ctor_set(v___x_161_, 2, v_certs_151_);
lean_ctor_set(v___x_161_, 1, v_c_150_);
v___x_173_ = v___x_161_;
goto v_reusejp_172_;
}
else
{
lean_object* v_reuseFailAlloc_178_; 
v_reuseFailAlloc_178_ = lean_alloc_ctor(1, 3, 0);
lean_ctor_set(v_reuseFailAlloc_178_, 0, v_a_157_);
lean_ctor_set(v_reuseFailAlloc_178_, 1, v_c_150_);
lean_ctor_set(v_reuseFailAlloc_178_, 2, v_certs_151_);
v___x_173_ = v_reuseFailAlloc_178_;
goto v_reusejp_172_;
}
v_reusejp_172_:
{
lean_object* v___x_174_; lean_object* v___x_176_; 
v___x_174_ = l_DPlan3_PlanD_fillAt___redArg(v_p_148_, v_t_149_, v___x_173_);
lean_dec_ref(v___x_173_);
if (v_isShared_156_ == 0)
{
lean_ctor_set(v___x_155_, 0, v___x_174_);
v___x_176_ = v___x_155_;
goto v_reusejp_175_;
}
else
{
lean_object* v_reuseFailAlloc_177_; 
v_reuseFailAlloc_177_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_177_, 0, v___x_174_);
v___x_176_ = v_reuseFailAlloc_177_;
goto v_reusejp_175_;
}
v_reusejp_175_:
{
return v___x_176_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_180_; 
lean_del_object(v___x_155_);
lean_dec(v_val_153_);
lean_dec(v_certs_151_);
lean_dec(v_c_150_);
lean_dec_ref(v_p_148_);
lean_dec_ref(v_K_147_);
v___x_180_ = lean_box(0);
return v___x_180_;
}
}
}
else
{
lean_object* v___x_182_; 
lean_dec(v___x_152_);
lean_dec(v_certs_151_);
lean_dec(v_c_150_);
lean_dec_ref(v_p_148_);
lean_dec_ref(v_K_147_);
v___x_182_ = lean_box(0);
return v___x_182_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg___boxed(lean_object* v_K_183_, lean_object* v_p_184_, lean_object* v_t_185_, lean_object* v_c_186_, lean_object* v_certs_187_){
_start:
{
lean_object* v_res_188_; 
v_res_188_ = l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg(v_K_183_, v_p_184_, v_t_185_, v_c_186_, v_certs_187_);
lean_dec(v_t_185_);
return v_res_188_;
}
}
static lean_object* _init_l_InstPlanD_left__in___closed__1(void){
_start:
{
lean_object* v___x_193_; lean_object* v___x_194_; lean_object* v___x_195_; lean_object* v___x_196_; lean_object* v___x_197_; lean_object* v___x_198_; 
v___x_193_ = lean_box(0);
v___x_194_ = ((lean_object*)(l_InstPlanD_c1));
v___x_195_ = ((lean_object*)(l_InstPlanD_left__in___closed__0));
v___x_196_ = ((lean_object*)(l_InstPlanD_top));
v___x_197_ = l_Inst8_m8;
v___x_198_ = l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg(v___x_197_, v___x_196_, v___x_195_, v___x_194_, v___x_193_);
return v___x_198_;
}
}
static lean_object* _init_l_InstPlanD_left__in(void){
_start:
{
lean_object* v___x_199_; lean_object* v___x_200_; 
v___x_199_ = ((lean_object*)(l_InstPlanD_top));
v___x_200_ = lean_obj_once(&l_InstPlanD_left__in___closed__1, &l_InstPlanD_left__in___closed__1_once, _init_l_InstPlanD_left__in___closed__1);
if (lean_obj_tag(v___x_200_) == 0)
{
return v___x_199_;
}
else
{
lean_object* v_val_201_; 
v_val_201_ = lean_ctor_get(v___x_200_, 0);
lean_inc(v_val_201_);
return v_val_201_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0(lean_object* v_V_202_, lean_object* v_K_203_, lean_object* v_p_204_, lean_object* v_t_205_, lean_object* v_c_206_, lean_object* v_certs_207_){
_start:
{
lean_object* v___x_208_; 
v___x_208_ = l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg(v_K_203_, v_p_204_, v_t_205_, v_c_206_, v_certs_207_);
return v___x_208_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___boxed(lean_object* v_V_209_, lean_object* v_K_210_, lean_object* v_p_211_, lean_object* v_t_212_, lean_object* v_c_213_, lean_object* v_certs_214_){
_start:
{
lean_object* v_res_215_; 
v_res_215_ = l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0(v_V_209_, v_K_210_, v_p_211_, v_t_212_, v_c_213_, v_certs_214_);
lean_dec(v_t_212_);
return v_res_215_;
}
}
LEAN_EXPORT uint8_t l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0(lean_object* v_V_216_, lean_object* v_K_217_, lean_object* v_w_218_, lean_object* v_p_219_, lean_object* v_certs_220_){
_start:
{
uint8_t v___x_221_; 
v___x_221_ = l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg(v_K_217_, v_w_218_, v_p_219_, v_certs_220_);
return v___x_221_;
}
}
LEAN_EXPORT lean_object* l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___boxed(lean_object* v_V_222_, lean_object* v_K_223_, lean_object* v_w_224_, lean_object* v_p_225_, lean_object* v_certs_226_){
_start:
{
uint8_t v_res_227_; lean_object* v_r_228_; 
v_res_227_ = l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0(v_V_222_, v_K_223_, v_w_224_, v_p_225_, v_certs_226_);
lean_dec(v_certs_226_);
v_r_228_ = lean_box(v_res_227_);
return v_r_228_;
}
}
LEAN_EXPORT uint8_t l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1___redArg(lean_object* v_K_229_, lean_object* v_w_230_, lean_object* v_p_231_, lean_object* v_certs_232_){
_start:
{
uint8_t v___x_233_; 
v___x_233_ = l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg(v_K_229_, v_p_231_, v_certs_232_, v_w_230_);
return v___x_233_;
}
}
LEAN_EXPORT lean_object* l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1___redArg___boxed(lean_object* v_K_234_, lean_object* v_w_235_, lean_object* v_p_236_, lean_object* v_certs_237_){
_start:
{
uint8_t v_res_238_; lean_object* v_r_239_; 
v_res_238_ = l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1___redArg(v_K_234_, v_w_235_, v_p_236_, v_certs_237_);
lean_dec(v_certs_237_);
v_r_239_ = lean_box(v_res_238_);
return v_r_239_;
}
}
LEAN_EXPORT uint8_t l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1(lean_object* v_V_240_, lean_object* v_K_241_, lean_object* v_w_242_, lean_object* v_p_243_, lean_object* v_certs_244_){
_start:
{
uint8_t v___x_245_; 
v___x_245_ = l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg(v_K_241_, v_p_243_, v_certs_244_, v_w_242_);
return v___x_245_;
}
}
LEAN_EXPORT lean_object* l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1___boxed(lean_object* v_V_246_, lean_object* v_K_247_, lean_object* v_w_248_, lean_object* v_p_249_, lean_object* v_certs_250_){
_start:
{
uint8_t v_res_251_; lean_object* v_r_252_; 
v_res_251_ = l_Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1(v_V_246_, v_K_247_, v_w_248_, v_p_249_, v_certs_250_);
lean_dec(v_certs_250_);
v_r_252_ = lean_box(v_res_251_);
return v_r_252_;
}
}
LEAN_EXPORT uint8_t l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2(lean_object* v_V_253_, lean_object* v_K_254_, lean_object* v_p_255_, lean_object* v_certs_256_, lean_object* v_x_257_){
_start:
{
uint8_t v___x_258_; 
v___x_258_ = l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___redArg(v_K_254_, v_p_255_, v_certs_256_, v_x_257_);
return v___x_258_;
}
}
LEAN_EXPORT lean_object* l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2___boxed(lean_object* v_V_259_, lean_object* v_K_260_, lean_object* v_p_261_, lean_object* v_certs_262_, lean_object* v_x_263_){
_start:
{
uint8_t v_res_264_; lean_object* v_r_265_; 
v_res_264_ = l_Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2(v_V_259_, v_K_260_, v_p_261_, v_certs_262_, v_x_263_);
lean_dec(v_certs_262_);
v_r_265_ = lean_box(v_res_264_);
return v_r_265_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3(lean_object* v_V_266_, lean_object* v_K_267_, lean_object* v_p_268_, lean_object* v_certs_269_, lean_object* v_x_270_){
_start:
{
uint8_t v___x_271_; 
v___x_271_ = l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___redArg(v_K_267_, v_p_268_, v_certs_269_, v_x_270_);
return v___x_271_;
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3___boxed(lean_object* v_V_272_, lean_object* v_K_273_, lean_object* v_p_274_, lean_object* v_certs_275_, lean_object* v_x_276_){
_start:
{
uint8_t v_res_277_; lean_object* v_r_278_; 
v_res_277_ = l_List_all___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__3(v_V_272_, v_K_273_, v_p_274_, v_certs_275_, v_x_276_);
lean_dec(v_certs_275_);
v_r_278_ = lean_box(v_res_277_);
return v_r_278_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3(lean_object* v_V_279_, lean_object* v_K_280_, lean_object* v_t1_281_, lean_object* v_t2_282_, lean_object* v_sts_283_){
_start:
{
uint8_t v___x_284_; 
v___x_284_ = l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_K_280_, v_t1_281_, v_t2_282_, v_sts_283_);
return v___x_284_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___boxed(lean_object* v_V_285_, lean_object* v_K_286_, lean_object* v_t1_287_, lean_object* v_t2_288_, lean_object* v_sts_289_){
_start:
{
uint8_t v_res_290_; lean_object* v_r_291_; 
v_res_290_ = l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3(v_V_285_, v_K_286_, v_t1_287_, v_t2_288_, v_sts_289_);
lean_dec_ref(v_t2_288_);
lean_dec_ref(v_K_286_);
v_r_291_ = lean_box(v_res_290_);
return v_r_291_;
}
}
static lean_object* _init_l_InstPlanD_both__in___closed__1(void){
_start:
{
lean_object* v___x_296_; lean_object* v___x_297_; lean_object* v___x_298_; lean_object* v___x_299_; lean_object* v___x_300_; lean_object* v___x_301_; 
v___x_296_ = lean_box(0);
v___x_297_ = ((lean_object*)(l_InstPlanD_c2));
v___x_298_ = ((lean_object*)(l_InstPlanD_both__in___closed__0));
v___x_299_ = l_InstPlanD_left__in;
v___x_300_ = l_Inst8_m8;
v___x_301_ = l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg(v___x_300_, v___x_299_, v___x_298_, v___x_297_, v___x_296_);
return v___x_301_;
}
}
static lean_object* _init_l_InstPlanD_both__in(void){
_start:
{
lean_object* v___x_302_; lean_object* v___x_303_; 
v___x_302_ = l_InstPlanD_left__in;
v___x_303_ = lean_obj_once(&l_InstPlanD_both__in___closed__1, &l_InstPlanD_both__in___closed__1_once, _init_l_InstPlanD_both__in___closed__1);
if (lean_obj_tag(v___x_303_) == 0)
{
return v___x_302_;
}
else
{
lean_object* v_val_304_; 
v_val_304_ = lean_ctor_get(v___x_303_, 0);
lean_inc(v_val_304_);
return v_val_304_;
}
}
}
LEAN_EXPORT uint8_t l_List_beq___at___00DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5_spec__8(lean_object* v_x_313_, lean_object* v_x_314_){
_start:
{
if (lean_obj_tag(v_x_313_) == 0)
{
if (lean_obj_tag(v_x_314_) == 0)
{
uint8_t v___x_315_; 
v___x_315_ = 1;
return v___x_315_;
}
else
{
uint8_t v___x_316_; 
v___x_316_ = 0;
return v___x_316_;
}
}
else
{
if (lean_obj_tag(v_x_314_) == 0)
{
uint8_t v___x_317_; 
v___x_317_ = 0;
return v___x_317_;
}
else
{
lean_object* v_head_318_; lean_object* v_tail_319_; lean_object* v_head_320_; lean_object* v_tail_321_; uint8_t v___x_322_; 
v_head_318_ = lean_ctor_get(v_x_313_, 0);
v_tail_319_ = lean_ctor_get(v_x_313_, 1);
v_head_320_ = lean_ctor_get(v_x_314_, 0);
v_tail_321_ = lean_ctor_get(v_x_314_, 1);
v___x_322_ = lean_nat_dec_eq(v_head_318_, v_head_320_);
if (v___x_322_ == 0)
{
return v___x_322_;
}
else
{
v_x_313_ = v_tail_319_;
v_x_314_ = v_tail_321_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* l_List_beq___at___00DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5_spec__8___boxed(lean_object* v_x_324_, lean_object* v_x_325_){
_start:
{
uint8_t v_res_326_; lean_object* v_r_327_; 
v_res_326_ = l_List_beq___at___00DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5_spec__8(v_x_324_, v_x_325_);
lean_dec(v_x_325_);
lean_dec(v_x_324_);
v_r_327_ = lean_box(v_res_326_);
return v_r_327_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5(lean_object* v_x_328_, lean_object* v_x_329_){
_start:
{
if (lean_obj_tag(v_x_328_) == 0)
{
if (lean_obj_tag(v_x_329_) == 0)
{
lean_object* v_a_330_; lean_object* v_a_331_; lean_object* v_a_332_; lean_object* v_a_333_; uint8_t v___x_334_; 
v_a_330_ = lean_ctor_get(v_x_328_, 0);
v_a_331_ = lean_ctor_get(v_x_328_, 1);
v_a_332_ = lean_ctor_get(v_x_329_, 0);
v_a_333_ = lean_ctor_get(v_x_329_, 1);
v___x_334_ = lean_nat_dec_eq(v_a_330_, v_a_332_);
if (v___x_334_ == 0)
{
return v___x_334_;
}
else
{
uint8_t v___x_335_; 
v___x_335_ = l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(v_a_331_, v_a_333_);
return v___x_335_;
}
}
else
{
uint8_t v___x_336_; 
v___x_336_ = 0;
return v___x_336_;
}
}
else
{
if (lean_obj_tag(v_x_329_) == 1)
{
lean_object* v_a_337_; lean_object* v_a_338_; uint8_t v___x_339_; 
v_a_337_ = lean_ctor_get(v_x_328_, 0);
v_a_338_ = lean_ctor_get(v_x_329_, 0);
v___x_339_ = l_List_beq___at___00DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5_spec__8(v_a_337_, v_a_338_);
return v___x_339_;
}
else
{
uint8_t v___x_340_; 
v___x_340_ = 0;
return v___x_340_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5___boxed(lean_object* v_x_341_, lean_object* v_x_342_){
_start:
{
uint8_t v_res_343_; lean_object* v_r_344_; 
v_res_343_ = l_DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5(v_x_341_, v_x_342_);
lean_dec_ref(v_x_342_);
lean_dec_ref(v_x_341_);
v_r_344_ = lean_box(v_res_343_);
return v_r_344_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(lean_object* v_x_345_, lean_object* v_x_346_){
_start:
{
if (lean_obj_tag(v_x_345_) == 0)
{
if (lean_obj_tag(v_x_346_) == 0)
{
uint8_t v___x_347_; 
v___x_347_ = 1;
return v___x_347_;
}
else
{
uint8_t v___x_348_; 
v___x_348_ = 0;
return v___x_348_;
}
}
else
{
if (lean_obj_tag(v_x_346_) == 1)
{
lean_object* v_head_349_; lean_object* v_tail_350_; lean_object* v_head_351_; lean_object* v_tail_352_; uint8_t v___x_353_; 
v_head_349_ = lean_ctor_get(v_x_345_, 0);
v_tail_350_ = lean_ctor_get(v_x_345_, 1);
v_head_351_ = lean_ctor_get(v_x_346_, 0);
v_tail_352_ = lean_ctor_get(v_x_346_, 1);
v___x_353_ = l_DPlan3_atomBeq___at___00DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2_spec__5(v_head_349_, v_head_351_);
if (v___x_353_ == 0)
{
return v___x_353_;
}
else
{
v_x_345_ = v_tail_350_;
v_x_346_ = v_tail_352_;
goto _start;
}
}
else
{
uint8_t v___x_355_; 
v___x_355_ = 0;
return v___x_355_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2___boxed(lean_object* v_x_356_, lean_object* v_x_357_){
_start:
{
uint8_t v_res_358_; lean_object* v_r_359_; 
v_res_358_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v_x_356_, v_x_357_);
lean_dec(v_x_357_);
lean_dec(v_x_356_);
v_r_359_ = lean_box(v_res_358_);
return v_r_359_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(lean_object* v_r_360_, lean_object* v_certs_361_, lean_object* v_K_362_, lean_object* v_A_363_, lean_object* v_B_364_, lean_object* v_x_365_){
_start:
{
if (lean_obj_tag(v_x_365_) == 0)
{
uint8_t v___x_366_; 
lean_dec_ref(v_r_360_);
v___x_366_ = 1;
return v___x_366_;
}
else
{
lean_object* v_head_367_; lean_object* v_tail_368_; uint8_t v___y_370_; 
v_head_367_ = lean_ctor_get(v_x_365_, 0);
lean_inc(v_head_367_);
v_tail_368_ = lean_ctor_get(v_x_365_, 1);
lean_inc(v_tail_368_);
lean_dec_ref_known(v_x_365_, 2);
if (lean_obj_tag(v_head_367_) == 0)
{
lean_object* v_a_372_; lean_object* v_a_373_; lean_object* v_fst_374_; lean_object* v_snd_375_; lean_object* v___x_376_; uint8_t v___x_377_; 
v_a_372_ = lean_ctor_get(v_head_367_, 0);
lean_inc_n(v_a_372_, 2);
v_a_373_ = lean_ctor_get(v_head_367_, 1);
lean_inc_ref(v_a_373_);
lean_dec_ref_known(v_head_367_, 2);
v_fst_374_ = lean_ctor_get(v_r_360_, 0);
v_snd_375_ = lean_ctor_get(v_r_360_, 1);
lean_inc(v_snd_375_);
v___x_376_ = lean_apply_1(v_snd_375_, v_a_372_);
v___x_377_ = lean_unbox(v___x_376_);
if (v___x_377_ == 0)
{
lean_object* v___x_378_; lean_object* v___x_379_; uint8_t v___x_380_; 
lean_inc(v_fst_374_);
lean_inc(v_a_372_);
v___x_378_ = lean_apply_1(v_fst_374_, v_a_372_);
v___x_379_ = l_Bridge3_certFor___redArg(v_certs_361_, v_a_372_);
lean_dec(v_a_372_);
v___x_380_ = l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_K_362_, v___x_378_, v_a_373_, v___x_379_);
lean_dec_ref(v_a_373_);
v___y_370_ = v___x_380_;
goto v___jp_369_;
}
else
{
uint8_t v___x_381_; 
lean_dec_ref(v_a_373_);
lean_dec(v_a_372_);
lean_dec(v_tail_368_);
lean_dec_ref(v_r_360_);
v___x_381_ = 0;
return v___x_381_;
}
}
else
{
lean_object* v_a_382_; uint8_t v___x_383_; 
v_a_382_ = lean_ctor_get(v_head_367_, 0);
lean_inc(v_a_382_);
lean_dec_ref_known(v_head_367_, 1);
v___x_383_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_382_, v_A_363_);
if (v___x_383_ == 0)
{
lean_dec(v_a_382_);
lean_dec(v_tail_368_);
lean_dec_ref(v_r_360_);
return v___x_383_;
}
else
{
uint8_t v___x_384_; 
v___x_384_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_382_, v_B_364_);
lean_dec(v_a_382_);
v___y_370_ = v___x_384_;
goto v___jp_369_;
}
}
v___jp_369_:
{
if (v___y_370_ == 0)
{
lean_dec(v_tail_368_);
lean_dec_ref(v_r_360_);
return v___y_370_;
}
else
{
v_x_365_ = v_tail_368_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___redArg___boxed(lean_object* v_r_385_, lean_object* v_certs_386_, lean_object* v_K_387_, lean_object* v_A_388_, lean_object* v_B_389_, lean_object* v_x_390_){
_start:
{
uint8_t v_res_391_; lean_object* v_r_392_; 
v_res_391_ = l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_r_385_, v_certs_386_, v_K_387_, v_A_388_, v_B_389_, v_x_390_);
lean_dec(v_B_389_);
lean_dec(v_A_388_);
lean_dec_ref(v_K_387_);
lean_dec(v_certs_386_);
v_r_392_ = lean_box(v_res_391_);
return v_r_392_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg(lean_object* v_K_393_, lean_object* v_L_394_, lean_object* v_A_395_, lean_object* v_B_396_, lean_object* v_certs_397_){
_start:
{
lean_object* v_r_398_; uint8_t v___x_399_; 
lean_inc(v_B_396_);
lean_inc(v_A_395_);
v_r_398_ = l_DPlan3_sumSeq___redArg(v_A_395_, v_B_396_);
v___x_399_ = l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_r_398_, v_certs_397_, v_K_393_, v_A_395_, v_B_396_, v_L_394_);
lean_dec(v_B_396_);
lean_dec(v_A_395_);
return v___x_399_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg___boxed(lean_object* v_K_400_, lean_object* v_L_401_, lean_object* v_A_402_, lean_object* v_B_403_, lean_object* v_certs_404_){
_start:
{
uint8_t v_res_405_; lean_object* v_r_406_; 
v_res_405_ = l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg(v_K_400_, v_L_401_, v_A_402_, v_B_403_, v_certs_404_);
lean_dec(v_certs_404_);
lean_dec_ref(v_K_400_);
v_r_406_ = lean_box(v_res_405_);
return v_r_406_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___redArg(lean_object* v_ra_407_, lean_object* v_rb_408_, lean_object* v_K_409_, lean_object* v_e_410_, lean_object* v_certs_411_, lean_object* v_A_412_, lean_object* v_B_413_, lean_object* v_x_414_){
_start:
{
if (lean_obj_tag(v_x_414_) == 0)
{
uint8_t v___x_415_; 
lean_dec_ref(v_e_410_);
lean_dec_ref(v_K_409_);
lean_dec_ref(v_rb_408_);
lean_dec_ref(v_ra_407_);
v___x_415_ = 1;
return v___x_415_;
}
else
{
lean_object* v_head_416_; lean_object* v_tail_417_; uint8_t v___y_419_; 
v_head_416_ = lean_ctor_get(v_x_414_, 0);
lean_inc(v_head_416_);
v_tail_417_ = lean_ctor_get(v_x_414_, 1);
lean_inc(v_tail_417_);
lean_dec_ref_known(v_x_414_, 2);
if (lean_obj_tag(v_head_416_) == 0)
{
lean_object* v_a_421_; lean_object* v_a_422_; lean_object* v_fst_423_; lean_object* v_snd_424_; lean_object* v___x_425_; uint8_t v___x_426_; 
v_a_421_ = lean_ctor_get(v_head_416_, 0);
lean_inc_n(v_a_421_, 2);
v_a_422_ = lean_ctor_get(v_head_416_, 1);
lean_inc_ref(v_a_422_);
lean_dec_ref_known(v_head_416_, 2);
v_fst_423_ = lean_ctor_get(v_ra_407_, 0);
v_snd_424_ = lean_ctor_get(v_ra_407_, 1);
lean_inc(v_snd_424_);
v___x_425_ = lean_apply_1(v_snd_424_, v_a_421_);
v___x_426_ = lean_unbox(v___x_425_);
if (v___x_426_ == 0)
{
lean_object* v_fst_427_; lean_object* v_snd_428_; lean_object* v___x_429_; uint8_t v___x_430_; 
v_fst_427_ = lean_ctor_get(v_rb_408_, 0);
v_snd_428_ = lean_ctor_get(v_rb_408_, 1);
lean_inc(v_snd_428_);
lean_inc(v_a_421_);
v___x_429_ = lean_apply_1(v_snd_428_, v_a_421_);
v___x_430_ = lean_unbox(v___x_429_);
if (v___x_430_ == 0)
{
lean_object* v_mkIte_431_; lean_object* v___x_432_; lean_object* v___x_433_; lean_object* v___x_434_; lean_object* v___x_435_; uint8_t v___x_436_; 
v_mkIte_431_ = lean_ctor_get(v_K_409_, 3);
lean_inc(v_fst_423_);
lean_inc_n(v_a_421_, 2);
v___x_432_ = lean_apply_1(v_fst_423_, v_a_421_);
lean_inc(v_fst_427_);
v___x_433_ = lean_apply_1(v_fst_427_, v_a_421_);
lean_inc_ref(v_mkIte_431_);
lean_inc_ref(v_e_410_);
v___x_434_ = lean_apply_3(v_mkIte_431_, v_e_410_, v___x_432_, v___x_433_);
v___x_435_ = l_Bridge3_certFor___redArg(v_certs_411_, v_a_421_);
lean_dec(v_a_421_);
v___x_436_ = l_Bridge3_Calc_check___at___00Obj3_atomOK___at___00Obj3_wishOK___at___00Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_K_409_, v___x_434_, v_a_422_, v___x_435_);
lean_dec_ref(v_a_422_);
v___y_419_ = v___x_436_;
goto v___jp_418_;
}
else
{
uint8_t v___x_437_; 
lean_dec_ref(v_a_422_);
lean_dec(v_a_421_);
lean_dec(v_tail_417_);
lean_dec_ref(v_e_410_);
lean_dec_ref(v_K_409_);
lean_dec_ref(v_rb_408_);
lean_dec_ref(v_ra_407_);
v___x_437_ = lean_unbox(v___x_425_);
return v___x_437_;
}
}
else
{
uint8_t v___x_438_; 
lean_dec_ref(v_a_422_);
lean_dec(v_a_421_);
lean_dec(v_tail_417_);
lean_dec_ref(v_e_410_);
lean_dec_ref(v_K_409_);
lean_dec_ref(v_rb_408_);
lean_dec_ref(v_ra_407_);
v___x_438_ = 0;
return v___x_438_;
}
}
else
{
lean_object* v_a_439_; uint8_t v___x_440_; 
v_a_439_ = lean_ctor_get(v_head_416_, 0);
lean_inc(v_a_439_);
lean_dec_ref_known(v_head_416_, 1);
v___x_440_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_439_, v_A_412_);
if (v___x_440_ == 0)
{
lean_dec(v_a_439_);
lean_dec(v_tail_417_);
lean_dec_ref(v_e_410_);
lean_dec_ref(v_K_409_);
lean_dec_ref(v_rb_408_);
lean_dec_ref(v_ra_407_);
return v___x_440_;
}
else
{
uint8_t v___x_441_; 
v___x_441_ = l_List_any___at___00DPlan3_frameWithin_spec__0___redArg(v_a_439_, v_B_413_);
lean_dec(v_a_439_);
v___y_419_ = v___x_441_;
goto v___jp_418_;
}
}
v___jp_418_:
{
if (v___y_419_ == 0)
{
lean_dec(v_tail_417_);
lean_dec_ref(v_e_410_);
lean_dec_ref(v_K_409_);
lean_dec_ref(v_rb_408_);
lean_dec_ref(v_ra_407_);
return v___y_419_;
}
else
{
v_x_414_ = v_tail_417_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___redArg___boxed(lean_object* v_ra_442_, lean_object* v_rb_443_, lean_object* v_K_444_, lean_object* v_e_445_, lean_object* v_certs_446_, lean_object* v_A_447_, lean_object* v_B_448_, lean_object* v_x_449_){
_start:
{
uint8_t v_res_450_; lean_object* v_r_451_; 
v_res_450_ = l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___redArg(v_ra_442_, v_rb_443_, v_K_444_, v_e_445_, v_certs_446_, v_A_447_, v_B_448_, v_x_449_);
lean_dec(v_B_448_);
lean_dec(v_A_447_);
lean_dec(v_certs_446_);
v_r_451_ = lean_box(v_res_450_);
return v_r_451_;
}
}
static lean_object* _init_l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___closed__0(void){
_start:
{
lean_object* v___x_452_; 
v___x_452_ = l_DPlan3_id0___redArg();
return v___x_452_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg(lean_object* v_K_453_, lean_object* v_L_454_, lean_object* v_A_455_, lean_object* v_B_456_, lean_object* v_e_457_, lean_object* v_certs_458_){
_start:
{
lean_object* v___x_459_; lean_object* v_fst_460_; lean_object* v_snd_461_; lean_object* v_ra_462_; lean_object* v_rb_463_; uint8_t v___x_464_; 
v___x_459_ = lean_obj_once(&l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___closed__0, &l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___closed__0_once, _init_l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___closed__0);
v_fst_460_ = lean_ctor_get(v___x_459_, 0);
v_snd_461_ = lean_ctor_get(v___x_459_, 1);
lean_inc_n(v_snd_461_, 2);
lean_inc_n(v_fst_460_, 2);
lean_inc(v_A_455_);
v_ra_462_ = l_DPlan3_sumW___redArg(v_A_455_, v_fst_460_, v_snd_461_);
lean_inc(v_B_456_);
v_rb_463_ = l_DPlan3_sumW___redArg(v_B_456_, v_fst_460_, v_snd_461_);
v___x_464_ = l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___redArg(v_ra_462_, v_rb_463_, v_K_453_, v_e_457_, v_certs_458_, v_A_455_, v_B_456_, v_L_454_);
lean_dec(v_B_456_);
lean_dec(v_A_455_);
return v___x_464_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg___boxed(lean_object* v_K_465_, lean_object* v_L_466_, lean_object* v_A_467_, lean_object* v_B_468_, lean_object* v_e_469_, lean_object* v_certs_470_){
_start:
{
uint8_t v_res_471_; lean_object* v_r_472_; 
v_res_471_ = l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg(v_K_465_, v_L_466_, v_A_467_, v_B_468_, v_e_469_, v_certs_470_);
lean_dec(v_certs_470_);
v_r_472_ = lean_box(v_res_471_);
return v_r_472_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(lean_object* v_K_473_, lean_object* v_x_474_){
_start:
{
switch(lean_obj_tag(v_x_474_))
{
case 0:
{
uint8_t v___x_475_; 
lean_dec_ref_known(v_x_474_, 3);
lean_dec_ref(v_K_473_);
v___x_475_ = 1;
return v___x_475_;
}
case 1:
{
lean_object* v_a_476_; lean_object* v_a_477_; lean_object* v_a_478_; uint8_t v___x_479_; 
v_a_476_ = lean_ctor_get(v_x_474_, 0);
lean_inc(v_a_476_);
v_a_477_ = lean_ctor_get(v_x_474_, 1);
lean_inc(v_a_477_);
v_a_478_ = lean_ctor_get(v_x_474_, 2);
lean_inc(v_a_478_);
lean_dec_ref_known(v_x_474_, 3);
v___x_479_ = l_Obj3_validD___at___00DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0_spec__0___redArg(v_K_473_, v_a_476_, v_a_477_, v_a_478_);
lean_dec(v_a_478_);
return v___x_479_;
}
case 2:
{
lean_object* v_a_480_; lean_object* v_a_481_; lean_object* v_a_482_; lean_object* v_a_483_; lean_object* v_a_484_; lean_object* v_a_485_; uint8_t v___y_487_; lean_object* v___y_492_; lean_object* v_a_496_; 
v_a_480_ = lean_ctor_get(v_x_474_, 0);
lean_inc(v_a_480_);
v_a_481_ = lean_ctor_get(v_x_474_, 1);
lean_inc(v_a_481_);
v_a_482_ = lean_ctor_get(v_x_474_, 2);
lean_inc(v_a_482_);
v_a_483_ = lean_ctor_get(v_x_474_, 3);
lean_inc_ref(v_a_483_);
v_a_484_ = lean_ctor_get(v_x_474_, 4);
lean_inc_ref(v_a_484_);
v_a_485_ = lean_ctor_get(v_x_474_, 5);
lean_inc(v_a_485_);
lean_dec_ref_known(v_x_474_, 6);
v_a_496_ = lean_ctor_get(v_a_483_, 0);
lean_inc(v_a_496_);
v___y_492_ = v_a_496_;
goto v___jp_491_;
v___jp_486_:
{
if (v___y_487_ == 0)
{
lean_dec(v_a_485_);
lean_dec_ref(v_a_484_);
lean_dec_ref(v_a_483_);
lean_dec(v_a_482_);
lean_dec(v_a_481_);
lean_dec(v_a_480_);
lean_dec_ref(v_K_473_);
return v___y_487_;
}
else
{
uint8_t v___x_488_; 
lean_inc_ref(v_K_473_);
v___x_488_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_473_, v_a_483_);
if (v___x_488_ == 0)
{
lean_dec(v_a_485_);
lean_dec_ref(v_a_484_);
lean_dec(v_a_482_);
lean_dec(v_a_481_);
lean_dec(v_a_480_);
lean_dec_ref(v_K_473_);
return v___x_488_;
}
else
{
uint8_t v___x_489_; 
lean_inc_ref(v_K_473_);
v___x_489_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_473_, v_a_484_);
if (v___x_489_ == 0)
{
lean_dec(v_a_485_);
lean_dec(v_a_482_);
lean_dec(v_a_481_);
lean_dec(v_a_480_);
lean_dec_ref(v_K_473_);
return v___x_489_;
}
else
{
uint8_t v___x_490_; 
v___x_490_ = l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg(v_K_473_, v_a_480_, v_a_481_, v_a_482_, v_a_485_);
lean_dec(v_a_485_);
lean_dec_ref(v_K_473_);
return v___x_490_;
}
}
}
}
v___jp_491_:
{
uint8_t v___x_493_; 
v___x_493_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v___y_492_, v_a_481_);
lean_dec(v___y_492_);
if (v___x_493_ == 0)
{
lean_dec(v_a_485_);
lean_dec_ref(v_a_484_);
lean_dec_ref(v_a_483_);
lean_dec(v_a_482_);
lean_dec(v_a_481_);
lean_dec(v_a_480_);
lean_dec_ref(v_K_473_);
return v___x_493_;
}
else
{
lean_object* v_a_494_; uint8_t v___x_495_; 
v_a_494_ = lean_ctor_get(v_a_484_, 0);
v___x_495_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v_a_494_, v_a_482_);
v___y_487_ = v___x_495_;
goto v___jp_486_;
}
}
}
case 3:
{
lean_object* v_a_497_; lean_object* v_a_498_; lean_object* v_a_499_; lean_object* v_a_500_; lean_object* v_a_501_; lean_object* v_a_502_; uint8_t v___y_504_; lean_object* v___y_510_; lean_object* v_a_514_; 
v_a_497_ = lean_ctor_get(v_x_474_, 0);
lean_inc(v_a_497_);
v_a_498_ = lean_ctor_get(v_x_474_, 1);
lean_inc(v_a_498_);
v_a_499_ = lean_ctor_get(v_x_474_, 2);
lean_inc(v_a_499_);
v_a_500_ = lean_ctor_get(v_x_474_, 3);
lean_inc_ref(v_a_500_);
v_a_501_ = lean_ctor_get(v_x_474_, 4);
lean_inc_ref(v_a_501_);
v_a_502_ = lean_ctor_get(v_x_474_, 5);
lean_inc(v_a_502_);
lean_dec_ref_known(v_x_474_, 6);
v_a_514_ = lean_ctor_get(v_a_500_, 0);
lean_inc(v_a_514_);
v___y_510_ = v_a_514_;
goto v___jp_509_;
v___jp_503_:
{
if (v___y_504_ == 0)
{
lean_dec(v_a_502_);
lean_dec_ref(v_a_501_);
lean_dec_ref(v_a_500_);
lean_dec(v_a_499_);
lean_dec(v_a_498_);
lean_dec(v_a_497_);
lean_dec_ref(v_K_473_);
return v___y_504_;
}
else
{
uint8_t v___x_505_; 
lean_inc_ref(v_a_500_);
lean_inc_ref(v_K_473_);
v___x_505_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_473_, v_a_500_);
if (v___x_505_ == 0)
{
lean_dec(v_a_502_);
lean_dec_ref(v_a_501_);
lean_dec_ref(v_a_500_);
lean_dec(v_a_499_);
lean_dec(v_a_498_);
lean_dec(v_a_497_);
lean_dec_ref(v_K_473_);
return v___x_505_;
}
else
{
uint8_t v___x_506_; 
lean_inc_ref(v_a_501_);
lean_inc_ref(v_K_473_);
v___x_506_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_473_, v_a_501_);
if (v___x_506_ == 0)
{
lean_dec(v_a_502_);
lean_dec_ref(v_a_501_);
lean_dec_ref(v_a_500_);
lean_dec(v_a_499_);
lean_dec(v_a_498_);
lean_dec(v_a_497_);
lean_dec_ref(v_K_473_);
return v___x_506_;
}
else
{
uint8_t v___x_507_; 
lean_inc_ref(v_K_473_);
v___x_507_ = l_DPlan3_PlanD_indepB___redArg(v_K_473_, v_a_500_, v_a_501_);
if (v___x_507_ == 0)
{
lean_dec(v_a_502_);
lean_dec(v_a_499_);
lean_dec(v_a_498_);
lean_dec(v_a_497_);
lean_dec_ref(v_K_473_);
return v___x_507_;
}
else
{
uint8_t v___x_508_; 
v___x_508_ = l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg(v_K_473_, v_a_497_, v_a_498_, v_a_499_, v_a_502_);
lean_dec(v_a_502_);
lean_dec_ref(v_K_473_);
return v___x_508_;
}
}
}
}
}
v___jp_509_:
{
uint8_t v___x_511_; 
v___x_511_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v___y_510_, v_a_498_);
lean_dec(v___y_510_);
if (v___x_511_ == 0)
{
lean_dec(v_a_502_);
lean_dec_ref(v_a_501_);
lean_dec_ref(v_a_500_);
lean_dec(v_a_499_);
lean_dec(v_a_498_);
lean_dec(v_a_497_);
lean_dec_ref(v_K_473_);
return v___x_511_;
}
else
{
lean_object* v_a_512_; uint8_t v___x_513_; 
v_a_512_ = lean_ctor_get(v_a_501_, 0);
v___x_513_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v_a_512_, v_a_499_);
v___y_504_ = v___x_513_;
goto v___jp_503_;
}
}
}
default: 
{
lean_object* v_a_515_; lean_object* v_a_516_; lean_object* v_a_517_; lean_object* v_a_518_; lean_object* v_a_519_; lean_object* v_a_520_; lean_object* v_a_521_; uint8_t v___y_523_; lean_object* v___y_528_; lean_object* v_a_532_; 
v_a_515_ = lean_ctor_get(v_x_474_, 0);
lean_inc(v_a_515_);
v_a_516_ = lean_ctor_get(v_x_474_, 1);
lean_inc(v_a_516_);
v_a_517_ = lean_ctor_get(v_x_474_, 2);
lean_inc(v_a_517_);
v_a_518_ = lean_ctor_get(v_x_474_, 3);
lean_inc_ref(v_a_518_);
v_a_519_ = lean_ctor_get(v_x_474_, 4);
lean_inc_ref(v_a_519_);
v_a_520_ = lean_ctor_get(v_x_474_, 5);
lean_inc_ref(v_a_520_);
v_a_521_ = lean_ctor_get(v_x_474_, 6);
lean_inc(v_a_521_);
lean_dec_ref_known(v_x_474_, 7);
v_a_532_ = lean_ctor_get(v_a_519_, 0);
lean_inc(v_a_532_);
v___y_528_ = v_a_532_;
goto v___jp_527_;
v___jp_522_:
{
if (v___y_523_ == 0)
{
lean_dec(v_a_521_);
lean_dec_ref(v_a_520_);
lean_dec_ref(v_a_519_);
lean_dec_ref(v_a_518_);
lean_dec(v_a_517_);
lean_dec(v_a_516_);
lean_dec(v_a_515_);
lean_dec_ref(v_K_473_);
return v___y_523_;
}
else
{
uint8_t v___x_524_; 
lean_inc_ref(v_K_473_);
v___x_524_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_473_, v_a_519_);
if (v___x_524_ == 0)
{
lean_dec(v_a_521_);
lean_dec_ref(v_a_520_);
lean_dec_ref(v_a_518_);
lean_dec(v_a_517_);
lean_dec(v_a_516_);
lean_dec(v_a_515_);
lean_dec_ref(v_K_473_);
return v___x_524_;
}
else
{
uint8_t v___x_525_; 
lean_inc_ref(v_K_473_);
v___x_525_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_473_, v_a_520_);
if (v___x_525_ == 0)
{
lean_dec(v_a_521_);
lean_dec_ref(v_a_518_);
lean_dec(v_a_517_);
lean_dec(v_a_516_);
lean_dec(v_a_515_);
lean_dec_ref(v_K_473_);
return v___x_525_;
}
else
{
uint8_t v___x_526_; 
v___x_526_ = l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg(v_K_473_, v_a_515_, v_a_516_, v_a_517_, v_a_518_, v_a_521_);
lean_dec(v_a_521_);
return v___x_526_;
}
}
}
}
v___jp_527_:
{
uint8_t v___x_529_; 
v___x_529_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v___y_528_, v_a_516_);
lean_dec(v___y_528_);
if (v___x_529_ == 0)
{
lean_dec(v_a_521_);
lean_dec_ref(v_a_520_);
lean_dec_ref(v_a_519_);
lean_dec_ref(v_a_518_);
lean_dec(v_a_517_);
lean_dec(v_a_516_);
lean_dec(v_a_515_);
lean_dec_ref(v_K_473_);
return v___x_529_;
}
else
{
lean_object* v_a_530_; uint8_t v___x_531_; 
v_a_530_ = lean_ctor_get(v_a_520_, 0);
v___x_531_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v_a_530_, v_a_517_);
v___y_523_ = v___x_531_;
goto v___jp_522_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg___boxed(lean_object* v_K_533_, lean_object* v_x_534_){
_start:
{
uint8_t v_res_535_; lean_object* v_r_536_; 
v_res_535_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_533_, v_x_534_);
v_r_536_ = lean_box(v_res_535_);
return v_r_536_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___redArg(lean_object* v_K_537_, lean_object* v_p_538_, lean_object* v_t_539_, lean_object* v_r_540_){
_start:
{
lean_object* v___x_541_; 
lean_inc_ref(v_p_538_);
v___x_541_ = l_DPlan3_PlanD_getAt___redArg(v_p_538_, v_t_539_);
if (lean_obj_tag(v___x_541_) == 1)
{
lean_object* v_val_542_; lean_object* v___x_544_; uint8_t v_isShared_545_; uint8_t v_isSharedCheck_567_; 
v_val_542_ = lean_ctor_get(v___x_541_, 0);
v_isSharedCheck_567_ = !lean_is_exclusive(v___x_541_);
if (v_isSharedCheck_567_ == 0)
{
v___x_544_ = v___x_541_;
v_isShared_545_ = v_isSharedCheck_567_;
goto v_resetjp_543_;
}
else
{
lean_inc(v_val_542_);
lean_dec(v___x_541_);
v___x_544_ = lean_box(0);
v_isShared_545_ = v_isSharedCheck_567_;
goto v_resetjp_543_;
}
v_resetjp_543_:
{
if (lean_obj_tag(v_val_542_) == 0)
{
lean_object* v_a_546_; lean_object* v_a_547_; lean_object* v_a_548_; uint8_t v___y_550_; uint8_t v___x_562_; 
v_a_546_ = lean_ctor_get(v_val_542_, 0);
lean_inc(v_a_546_);
v_a_547_ = lean_ctor_get(v_val_542_, 1);
lean_inc(v_a_547_);
v_a_548_ = lean_ctor_get(v_val_542_, 2);
lean_inc(v_a_548_);
lean_dec_ref_known(v_val_542_, 3);
lean_inc_ref(v_r_540_);
lean_inc_ref(v_K_537_);
v___x_562_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_537_, v_r_540_);
if (v___x_562_ == 0)
{
lean_object* v___x_563_; 
lean_dec(v_a_548_);
lean_dec(v_a_547_);
lean_dec(v_a_546_);
lean_del_object(v___x_544_);
lean_dec_ref(v_r_540_);
lean_dec_ref(v_p_538_);
lean_dec_ref(v_K_537_);
v___x_563_ = lean_box(0);
return v___x_563_;
}
else
{
lean_object* v_a_564_; uint8_t v___x_565_; 
v_a_564_ = lean_ctor_get(v_r_540_, 0);
v___x_565_ = l_DPlan3_wishBeq___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__2(v_a_564_, v_a_546_);
lean_dec(v_a_546_);
v___y_550_ = v___x_565_;
goto v___jp_549_;
}
v___jp_549_:
{
if (v___y_550_ == 0)
{
lean_object* v___x_551_; 
lean_dec(v_a_548_);
lean_dec(v_a_547_);
lean_del_object(v___x_544_);
lean_dec_ref(v_r_540_);
lean_dec_ref(v_p_538_);
lean_dec_ref(v_K_537_);
v___x_551_ = lean_box(0);
return v___x_551_;
}
else
{
lean_object* v___x_552_; uint8_t v___x_553_; 
lean_inc_ref(v_r_540_);
v___x_552_ = l_DPlan3_PlanD_rdD___redArg(v_K_537_, v_r_540_);
v___x_553_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_547_, v___x_552_);
lean_dec(v___x_552_);
lean_dec(v_a_547_);
if (v___x_553_ == 0)
{
lean_object* v___x_554_; 
lean_dec(v_a_548_);
lean_del_object(v___x_544_);
lean_dec_ref(v_r_540_);
lean_dec_ref(v_p_538_);
v___x_554_ = lean_box(0);
return v___x_554_;
}
else
{
lean_object* v___x_555_; uint8_t v___x_556_; 
lean_inc_ref(v_r_540_);
v___x_555_ = l_DPlan3_PlanD_wrD___redArg(v_r_540_);
v___x_556_ = l_List_all___at___00DPlan3_subsetB_spec__0(v_a_548_, v___x_555_);
lean_dec(v___x_555_);
lean_dec(v_a_548_);
if (v___x_556_ == 0)
{
lean_object* v___x_557_; 
lean_del_object(v___x_544_);
lean_dec_ref(v_r_540_);
lean_dec_ref(v_p_538_);
v___x_557_ = lean_box(0);
return v___x_557_;
}
else
{
lean_object* v___x_558_; lean_object* v___x_560_; 
v___x_558_ = l_DPlan3_PlanD_fillAt___redArg(v_p_538_, v_t_539_, v_r_540_);
lean_dec_ref(v_r_540_);
if (v_isShared_545_ == 0)
{
lean_ctor_set(v___x_544_, 0, v___x_558_);
v___x_560_ = v___x_544_;
goto v_reusejp_559_;
}
else
{
lean_object* v_reuseFailAlloc_561_; 
v_reuseFailAlloc_561_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_561_, 0, v___x_558_);
v___x_560_ = v_reuseFailAlloc_561_;
goto v_reusejp_559_;
}
v_reusejp_559_:
{
return v___x_560_;
}
}
}
}
}
}
else
{
lean_object* v___x_566_; 
lean_del_object(v___x_544_);
lean_dec(v_val_542_);
lean_dec_ref(v_r_540_);
lean_dec_ref(v_p_538_);
lean_dec_ref(v_K_537_);
v___x_566_ = lean_box(0);
return v___x_566_;
}
}
}
else
{
lean_object* v___x_568_; 
lean_dec(v___x_541_);
lean_dec_ref(v_r_540_);
lean_dec_ref(v_p_538_);
lean_dec_ref(v_K_537_);
v___x_568_ = lean_box(0);
return v___x_568_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___redArg___boxed(lean_object* v_K_569_, lean_object* v_p_570_, lean_object* v_t_571_, lean_object* v_r_572_){
_start:
{
lean_object* v_res_573_; 
v_res_573_ = l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___redArg(v_K_569_, v_p_570_, v_t_571_, v_r_572_);
lean_dec(v_t_571_);
return v_res_573_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___redArg(lean_object* v_K_574_, lean_object* v_o_575_, lean_object* v_t_576_, lean_object* v_r_577_){
_start:
{
lean_object* v___x_578_; 
v___x_578_ = l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___redArg(v_K_574_, v_o_575_, v_t_576_, v_r_577_);
if (lean_obj_tag(v___x_578_) == 0)
{
lean_object* v___x_579_; 
v___x_579_ = lean_box(0);
return v___x_579_;
}
else
{
lean_object* v_val_580_; lean_object* v___x_582_; uint8_t v_isShared_583_; uint8_t v_isSharedCheck_587_; 
v_val_580_ = lean_ctor_get(v___x_578_, 0);
v_isSharedCheck_587_ = !lean_is_exclusive(v___x_578_);
if (v_isSharedCheck_587_ == 0)
{
v___x_582_ = v___x_578_;
v_isShared_583_ = v_isSharedCheck_587_;
goto v_resetjp_581_;
}
else
{
lean_inc(v_val_580_);
lean_dec(v___x_578_);
v___x_582_ = lean_box(0);
v_isShared_583_ = v_isSharedCheck_587_;
goto v_resetjp_581_;
}
v_resetjp_581_:
{
lean_object* v___x_585_; 
if (v_isShared_583_ == 0)
{
v___x_585_ = v___x_582_;
goto v_reusejp_584_;
}
else
{
lean_object* v_reuseFailAlloc_586_; 
v_reuseFailAlloc_586_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_586_, 0, v_val_580_);
v___x_585_ = v_reuseFailAlloc_586_;
goto v_reusejp_584_;
}
v_reusejp_584_:
{
return v___x_585_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___redArg___boxed(lean_object* v_K_588_, lean_object* v_o_589_, lean_object* v_t_590_, lean_object* v_r_591_){
_start:
{
lean_object* v_res_592_; 
v_res_592_ = l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___redArg(v_K_588_, v_o_589_, v_t_590_, v_r_591_);
lean_dec(v_t_590_);
return v_res_592_;
}
}
static lean_object* _init_l_InstPlanD_s1___closed__0(void){
_start:
{
lean_object* v___x_593_; lean_object* v___x_594_; lean_object* v___x_595_; lean_object* v___x_596_; lean_object* v___x_597_; 
v___x_593_ = ((lean_object*)(l_InstPlanD_top));
v___x_594_ = lean_box(0);
v___x_595_ = ((lean_object*)(l_InstPlanD_start));
v___x_596_ = l_Inst8_m8;
v___x_597_ = l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___redArg(v___x_596_, v___x_595_, v___x_594_, v___x_593_);
return v___x_597_;
}
}
static lean_object* _init_l_InstPlanD_s1(void){
_start:
{
lean_object* v___x_598_; 
v___x_598_ = lean_obj_once(&l_InstPlanD_s1___closed__0, &l_InstPlanD_s1___closed__0_once, _init_l_InstPlanD_s1___closed__0);
return v___x_598_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0(lean_object* v_V_599_, lean_object* v_inst_600_, lean_object* v_K_601_, lean_object* v_o_602_, lean_object* v_t_603_, lean_object* v_r_604_){
_start:
{
lean_object* v___x_605_; 
v___x_605_ = l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___redArg(v_K_601_, v_o_602_, v_t_603_, v_r_604_);
return v___x_605_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0___boxed(lean_object* v_V_606_, lean_object* v_inst_607_, lean_object* v_K_608_, lean_object* v_o_609_, lean_object* v_t_610_, lean_object* v_r_611_){
_start:
{
lean_object* v_res_612_; 
v_res_612_ = l_DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0(v_V_606_, v_inst_607_, v_K_608_, v_o_609_, v_t_610_, v_r_611_);
lean_dec(v_t_610_);
return v_res_612_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0(lean_object* v_V_613_, lean_object* v_K_614_, lean_object* v_p_615_, lean_object* v_t_616_, lean_object* v_r_617_){
_start:
{
lean_object* v___x_618_; 
v___x_618_ = l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___redArg(v_K_614_, v_p_615_, v_t_616_, v_r_617_);
return v___x_618_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0___boxed(lean_object* v_V_619_, lean_object* v_K_620_, lean_object* v_p_621_, lean_object* v_t_622_, lean_object* v_r_623_){
_start:
{
lean_object* v_res_624_; 
v_res_624_ = l_DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0(v_V_619_, v_K_620_, v_p_621_, v_t_622_, v_r_623_);
lean_dec(v_t_622_);
return v_res_624_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1(lean_object* v_V_625_, lean_object* v_K_626_, lean_object* v_x_627_){
_start:
{
uint8_t v___x_628_; 
v___x_628_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___redArg(v_K_626_, v_x_627_);
return v___x_628_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1___boxed(lean_object* v_V_629_, lean_object* v_K_630_, lean_object* v_x_631_){
_start:
{
uint8_t v_res_632_; lean_object* v_r_633_; 
v_res_632_ = l_DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1(v_V_629_, v_K_630_, v_x_631_);
v_r_633_ = lean_box(v_res_632_);
return v_r_633_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2(lean_object* v_V_634_, lean_object* v_K_635_, lean_object* v_L_636_, lean_object* v_A_637_, lean_object* v_B_638_, lean_object* v_certs_639_){
_start:
{
uint8_t v___x_640_; 
v___x_640_ = l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___redArg(v_K_635_, v_L_636_, v_A_637_, v_B_638_, v_certs_639_);
return v___x_640_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2___boxed(lean_object* v_V_641_, lean_object* v_K_642_, lean_object* v_L_643_, lean_object* v_A_644_, lean_object* v_B_645_, lean_object* v_certs_646_){
_start:
{
uint8_t v_res_647_; lean_object* v_r_648_; 
v_res_647_ = l_DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2(v_V_641_, v_K_642_, v_L_643_, v_A_644_, v_B_645_, v_certs_646_);
lean_dec(v_certs_646_);
lean_dec_ref(v_K_642_);
v_r_648_ = lean_box(v_res_647_);
return v_r_648_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3(lean_object* v_V_649_, lean_object* v_K_650_, lean_object* v_L_651_, lean_object* v_A_652_, lean_object* v_B_653_, lean_object* v_e_654_, lean_object* v_certs_655_){
_start:
{
uint8_t v___x_656_; 
v___x_656_ = l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___redArg(v_K_650_, v_L_651_, v_A_652_, v_B_653_, v_e_654_, v_certs_655_);
return v___x_656_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3___boxed(lean_object* v_V_657_, lean_object* v_K_658_, lean_object* v_L_659_, lean_object* v_A_660_, lean_object* v_B_661_, lean_object* v_e_662_, lean_object* v_certs_663_){
_start:
{
uint8_t v_res_664_; lean_object* v_r_665_; 
v_res_664_ = l_DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3(v_V_657_, v_K_658_, v_L_659_, v_A_660_, v_B_661_, v_e_662_, v_certs_663_);
lean_dec(v_certs_663_);
v_r_665_ = lean_box(v_res_664_);
return v_r_665_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3(lean_object* v_r_666_, lean_object* v_certs_667_, lean_object* v_V_668_, lean_object* v_K_669_, lean_object* v_A_670_, lean_object* v_B_671_, lean_object* v_x_672_){
_start:
{
uint8_t v___x_673_; 
v___x_673_ = l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___redArg(v_r_666_, v_certs_667_, v_K_669_, v_A_670_, v_B_671_, v_x_672_);
return v___x_673_;
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3___boxed(lean_object* v_r_674_, lean_object* v_certs_675_, lean_object* v_V_676_, lean_object* v_K_677_, lean_object* v_A_678_, lean_object* v_B_679_, lean_object* v_x_680_){
_start:
{
uint8_t v_res_681_; lean_object* v_r_682_; 
v_res_681_ = l_List_all___at___00DPlan3_splitSeqD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__2_spec__3(v_r_674_, v_certs_675_, v_V_676_, v_K_677_, v_A_678_, v_B_679_, v_x_680_);
lean_dec(v_B_679_);
lean_dec(v_A_678_);
lean_dec_ref(v_K_677_);
lean_dec(v_certs_675_);
v_r_682_ = lean_box(v_res_681_);
return v_r_682_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5(lean_object* v_ra_683_, lean_object* v_rb_684_, lean_object* v_V_685_, lean_object* v_K_686_, lean_object* v_e_687_, lean_object* v_certs_688_, lean_object* v_A_689_, lean_object* v_B_690_, lean_object* v_x_691_){
_start:
{
uint8_t v___x_692_; 
v___x_692_ = l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___redArg(v_ra_683_, v_rb_684_, v_K_686_, v_e_687_, v_certs_688_, v_A_689_, v_B_690_, v_x_691_);
return v___x_692_;
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5___boxed(lean_object* v_ra_693_, lean_object* v_rb_694_, lean_object* v_V_695_, lean_object* v_K_696_, lean_object* v_e_697_, lean_object* v_certs_698_, lean_object* v_A_699_, lean_object* v_B_700_, lean_object* v_x_701_){
_start:
{
uint8_t v_res_702_; lean_object* v_r_703_; 
v_res_702_ = l_List_all___at___00DPlan3_splitIteD___at___00DPlan3_PlanD_okD___at___00DPlan3_PlanD_refineD___at___00DPlan3_PlanD_OkPlan_refine___at___00InstPlanD_s1_spec__0_spec__0_spec__1_spec__3_spec__5(v_ra_693_, v_rb_694_, v_V_695_, v_K_696_, v_e_697_, v_certs_698_, v_A_699_, v_B_700_, v_x_701_);
lean_dec(v_B_700_);
lean_dec(v_A_699_);
lean_dec(v_certs_698_);
v_r_703_ = lean_box(v_res_702_);
return v_r_703_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg(lean_object* v_K_704_, lean_object* v_o_705_, lean_object* v_t_706_, lean_object* v_c_707_, lean_object* v_certs_708_){
_start:
{
lean_object* v___x_709_; 
v___x_709_ = l_DPlan3_PlanD_zoomInD___at___00InstPlanD_left__in_spec__0___redArg(v_K_704_, v_o_705_, v_t_706_, v_c_707_, v_certs_708_);
if (lean_obj_tag(v___x_709_) == 0)
{
lean_object* v___x_710_; 
v___x_710_ = lean_box(0);
return v___x_710_;
}
else
{
lean_object* v_val_711_; lean_object* v___x_713_; uint8_t v_isShared_714_; uint8_t v_isSharedCheck_718_; 
v_val_711_ = lean_ctor_get(v___x_709_, 0);
v_isSharedCheck_718_ = !lean_is_exclusive(v___x_709_);
if (v_isSharedCheck_718_ == 0)
{
v___x_713_ = v___x_709_;
v_isShared_714_ = v_isSharedCheck_718_;
goto v_resetjp_712_;
}
else
{
lean_inc(v_val_711_);
lean_dec(v___x_709_);
v___x_713_ = lean_box(0);
v_isShared_714_ = v_isSharedCheck_718_;
goto v_resetjp_712_;
}
v_resetjp_712_:
{
lean_object* v___x_716_; 
if (v_isShared_714_ == 0)
{
v___x_716_ = v___x_713_;
goto v_reusejp_715_;
}
else
{
lean_object* v_reuseFailAlloc_717_; 
v_reuseFailAlloc_717_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_717_, 0, v_val_711_);
v___x_716_ = v_reuseFailAlloc_717_;
goto v_reusejp_715_;
}
v_reusejp_715_:
{
return v___x_716_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg___boxed(lean_object* v_K_719_, lean_object* v_o_720_, lean_object* v_t_721_, lean_object* v_c_722_, lean_object* v_certs_723_){
_start:
{
lean_object* v_res_724_; 
v_res_724_ = l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg(v_K_719_, v_o_720_, v_t_721_, v_c_722_, v_certs_723_);
lean_dec(v_t_721_);
return v_res_724_;
}
}
static lean_object* _init_l_InstPlanD_s2(void){
_start:
{
lean_object* v___x_725_; 
v___x_725_ = l_InstPlanD_s1;
if (lean_obj_tag(v___x_725_) == 0)
{
return v___x_725_;
}
else
{
lean_object* v_val_726_; lean_object* v___x_727_; lean_object* v___x_728_; lean_object* v___x_729_; lean_object* v___x_730_; lean_object* v___x_731_; 
v_val_726_ = lean_ctor_get(v___x_725_, 0);
v___x_727_ = l_Inst8_m8;
v___x_728_ = lean_box(0);
v___x_729_ = ((lean_object*)(l_InstPlanD_left__in___closed__0));
v___x_730_ = ((lean_object*)(l_InstPlanD_c1));
lean_inc(v_val_726_);
v___x_731_ = l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg(v___x_727_, v_val_726_, v___x_729_, v___x_730_, v___x_728_);
return v___x_731_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0(lean_object* v_V_732_, lean_object* v_inst_733_, lean_object* v_K_734_, lean_object* v_o_735_, lean_object* v_t_736_, lean_object* v_c_737_, lean_object* v_certs_738_){
_start:
{
lean_object* v___x_739_; 
v___x_739_ = l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg(v_K_734_, v_o_735_, v_t_736_, v_c_737_, v_certs_738_);
return v___x_739_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___boxed(lean_object* v_V_740_, lean_object* v_inst_741_, lean_object* v_K_742_, lean_object* v_o_743_, lean_object* v_t_744_, lean_object* v_c_745_, lean_object* v_certs_746_){
_start:
{
lean_object* v_res_747_; 
v_res_747_ = l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0(v_V_740_, v_inst_741_, v_K_742_, v_o_743_, v_t_744_, v_c_745_, v_certs_746_);
lean_dec(v_t_744_);
return v_res_747_;
}
}
static lean_object* _init_l_InstPlanD_s3(void){
_start:
{
lean_object* v___x_748_; 
v___x_748_ = l_InstPlanD_s2;
if (lean_obj_tag(v___x_748_) == 0)
{
return v___x_748_;
}
else
{
lean_object* v_val_749_; lean_object* v___x_750_; lean_object* v___x_751_; lean_object* v___x_752_; lean_object* v___x_753_; lean_object* v___x_754_; 
v_val_749_ = lean_ctor_get(v___x_748_, 0);
v___x_750_ = l_Inst8_m8;
v___x_751_ = lean_box(0);
v___x_752_ = ((lean_object*)(l_InstPlanD_both__in___closed__0));
v___x_753_ = ((lean_object*)(l_InstPlanD_c2));
lean_inc(v_val_749_);
v___x_754_ = l_DPlan3_PlanD_OkPlan_zoomIn___at___00InstPlanD_s2_spec__0___redArg(v___x_750_, v_val_749_, v___x_752_, v___x_753_, v___x_751_);
return v___x_754_;
}
}
}
static lean_object* _init_l_InstPlanD_fA___closed__0(void){
_start:
{
lean_object* v___x_755_; lean_object* v___x_756_; 
v___x_755_ = lean_unsigned_to_nat(1u);
v___x_756_ = l_M8_tlit(v___x_755_);
return v___x_756_;
}
}
static lean_object* _init_l_InstPlanD_fA___closed__1(void){
_start:
{
lean_object* v___x_757_; lean_object* v___x_758_; lean_object* v___x_759_; 
v___x_757_ = lean_obj_once(&l_InstPlanD_fA___closed__0, &l_InstPlanD_fA___closed__0_once, _init_l_InstPlanD_fA___closed__0);
v___x_758_ = ((lean_object*)(l_InstPlanD_rootW___closed__0));
v___x_759_ = l_M8_tadd(v___x_758_, v___x_757_);
return v___x_759_;
}
}
static lean_object* _init_l_InstPlanD_fA___closed__2(void){
_start:
{
lean_object* v___x_760_; lean_object* v___x_761_; lean_object* v___x_762_; 
v___x_760_ = lean_obj_once(&l_InstPlanD_fA___closed__1, &l_InstPlanD_fA___closed__1_once, _init_l_InstPlanD_fA___closed__1);
v___x_761_ = lean_unsigned_to_nat(2u);
v___x_762_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_762_, 0, v___x_761_);
lean_ctor_set(v___x_762_, 1, v___x_760_);
return v___x_762_;
}
}
static lean_object* _init_l_InstPlanD_fA___closed__3(void){
_start:
{
lean_object* v___x_763_; lean_object* v___x_764_; lean_object* v___x_765_; 
v___x_763_ = ((lean_object*)(l_InstPlanD_aW___closed__2));
v___x_764_ = lean_obj_once(&l_InstPlanD_fA___closed__2, &l_InstPlanD_fA___closed__2_once, _init_l_InstPlanD_fA___closed__2);
v___x_765_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_765_, 0, v___x_764_);
lean_ctor_set(v___x_765_, 1, v___x_763_);
return v___x_765_;
}
}
static lean_object* _init_l_InstPlanD_fA(void){
_start:
{
lean_object* v___x_766_; 
v___x_766_ = lean_obj_once(&l_InstPlanD_fA___closed__3, &l_InstPlanD_fA___closed__3_once, _init_l_InstPlanD_fA___closed__3);
return v___x_766_;
}
}
static lean_object* _init_l_InstPlanD_fB___closed__1(void){
_start:
{
lean_object* v___x_769_; lean_object* v___x_770_; 
v___x_769_ = lean_unsigned_to_nat(2u);
v___x_770_ = l_M8_tlit(v___x_769_);
return v___x_770_;
}
}
static lean_object* _init_l_InstPlanD_fB___closed__2(void){
_start:
{
lean_object* v___x_771_; lean_object* v___x_772_; lean_object* v___x_773_; 
v___x_771_ = lean_obj_once(&l_InstPlanD_fB___closed__1, &l_InstPlanD_fB___closed__1_once, _init_l_InstPlanD_fB___closed__1);
v___x_772_ = ((lean_object*)(l_InstPlanD_fB___closed__0));
v___x_773_ = l_M8_tmul(v___x_772_, v___x_771_);
return v___x_773_;
}
}
static lean_object* _init_l_InstPlanD_fB___closed__3(void){
_start:
{
lean_object* v___x_774_; lean_object* v___x_775_; lean_object* v___x_776_; 
v___x_774_ = lean_obj_once(&l_InstPlanD_fB___closed__2, &l_InstPlanD_fB___closed__2_once, _init_l_InstPlanD_fB___closed__2);
v___x_775_ = lean_unsigned_to_nat(3u);
v___x_776_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_776_, 0, v___x_775_);
lean_ctor_set(v___x_776_, 1, v___x_774_);
return v___x_776_;
}
}
static lean_object* _init_l_InstPlanD_fB___closed__4(void){
_start:
{
lean_object* v___x_777_; lean_object* v___x_778_; lean_object* v___x_779_; 
v___x_777_ = ((lean_object*)(l_InstPlanD_bW___closed__1));
v___x_778_ = lean_obj_once(&l_InstPlanD_fB___closed__3, &l_InstPlanD_fB___closed__3_once, _init_l_InstPlanD_fB___closed__3);
v___x_779_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_779_, 0, v___x_778_);
lean_ctor_set(v___x_779_, 1, v___x_777_);
return v___x_779_;
}
}
static lean_object* _init_l_InstPlanD_fB(void){
_start:
{
lean_object* v___x_780_; 
v___x_780_ = lean_obj_once(&l_InstPlanD_fB___closed__4, &l_InstPlanD_fB___closed__4_once, _init_l_InstPlanD_fB___closed__4);
return v___x_780_;
}
}
static lean_object* _init_l_InstPlanD_fRoot___closed__0(void){
_start:
{
lean_object* v___x_781_; lean_object* v___x_782_; lean_object* v___x_783_; 
v___x_781_ = lean_obj_once(&l_InstPlanD_fB___closed__1, &l_InstPlanD_fB___closed__1_once, _init_l_InstPlanD_fB___closed__1);
v___x_782_ = lean_obj_once(&l_InstPlanD_fA___closed__1, &l_InstPlanD_fA___closed__1_once, _init_l_InstPlanD_fA___closed__1);
v___x_783_ = l_M8_tmul(v___x_782_, v___x_781_);
return v___x_783_;
}
}
static lean_object* _init_l_InstPlanD_fRoot___closed__1(void){
_start:
{
lean_object* v___x_784_; lean_object* v___x_785_; lean_object* v___x_786_; 
v___x_784_ = lean_obj_once(&l_InstPlanD_fRoot___closed__0, &l_InstPlanD_fRoot___closed__0_once, _init_l_InstPlanD_fRoot___closed__0);
v___x_785_ = lean_unsigned_to_nat(3u);
v___x_786_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_786_, 0, v___x_785_);
lean_ctor_set(v___x_786_, 1, v___x_784_);
return v___x_786_;
}
}
static lean_object* _init_l_InstPlanD_fRoot___closed__2(void){
_start:
{
lean_object* v___x_787_; lean_object* v___x_788_; lean_object* v___x_789_; 
v___x_787_ = ((lean_object*)(l_InstPlanD_rootW___closed__7));
v___x_788_ = lean_obj_once(&l_InstPlanD_fRoot___closed__1, &l_InstPlanD_fRoot___closed__1_once, _init_l_InstPlanD_fRoot___closed__1);
v___x_789_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_789_, 0, v___x_788_);
lean_ctor_set(v___x_789_, 1, v___x_787_);
return v___x_789_;
}
}
static lean_object* _init_l_InstPlanD_fRoot___closed__3(void){
_start:
{
lean_object* v___x_790_; lean_object* v___x_791_; lean_object* v___x_792_; 
v___x_790_ = lean_obj_once(&l_InstPlanD_fRoot___closed__2, &l_InstPlanD_fRoot___closed__2_once, _init_l_InstPlanD_fRoot___closed__2);
v___x_791_ = lean_obj_once(&l_InstPlanD_fA___closed__2, &l_InstPlanD_fA___closed__2_once, _init_l_InstPlanD_fA___closed__2);
v___x_792_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_792_, 0, v___x_791_);
lean_ctor_set(v___x_792_, 1, v___x_790_);
return v___x_792_;
}
}
static lean_object* _init_l_InstPlanD_fRoot(void){
_start:
{
lean_object* v___x_793_; 
v___x_793_ = lean_obj_once(&l_InstPlanD_fRoot___closed__3, &l_InstPlanD_fRoot___closed__3_once, _init_l_InstPlanD_fRoot___closed__3);
return v___x_793_;
}
}
static lean_object* _init_l_InstPlanD_flow___closed__0(void){
_start:
{
lean_object* v___x_794_; lean_object* v___x_795_; lean_object* v___x_796_; lean_object* v___x_797_; 
v___x_794_ = ((lean_object*)(l_InstPlanD_aW___closed__0));
v___x_795_ = ((lean_object*)(l_InstPlanD_top___closed__0));
v___x_796_ = l_InstPlanD_fA;
v___x_797_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_797_, 0, v___x_796_);
lean_ctor_set(v___x_797_, 1, v___x_795_);
lean_ctor_set(v___x_797_, 2, v___x_794_);
return v___x_797_;
}
}
static lean_object* _init_l_InstPlanD_flow___closed__1(void){
_start:
{
lean_object* v___x_798_; lean_object* v___x_799_; lean_object* v___x_800_; lean_object* v___x_801_; 
v___x_798_ = ((lean_object*)(l_InstPlanD_rootW___closed__4));
v___x_799_ = ((lean_object*)(l_InstPlanD_aW___closed__0));
v___x_800_ = l_InstPlanD_fB;
v___x_801_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_801_, 0, v___x_800_);
lean_ctor_set(v___x_801_, 1, v___x_799_);
lean_ctor_set(v___x_801_, 2, v___x_798_);
return v___x_801_;
}
}
static lean_object* _init_l_InstPlanD_flow___closed__2(void){
_start:
{
lean_object* v___x_802_; lean_object* v___x_803_; lean_object* v___x_804_; lean_object* v___x_805_; lean_object* v___x_806_; lean_object* v___x_807_; lean_object* v___x_808_; 
v___x_802_ = lean_box(0);
v___x_803_ = lean_obj_once(&l_InstPlanD_flow___closed__1, &l_InstPlanD_flow___closed__1_once, _init_l_InstPlanD_flow___closed__1);
v___x_804_ = lean_obj_once(&l_InstPlanD_flow___closed__0, &l_InstPlanD_flow___closed__0_once, _init_l_InstPlanD_flow___closed__0);
v___x_805_ = l_InstPlanD_fB;
v___x_806_ = l_InstPlanD_fA;
v___x_807_ = l_InstPlanD_fRoot;
v___x_808_ = lean_alloc_ctor(2, 6, 0);
lean_ctor_set(v___x_808_, 0, v___x_807_);
lean_ctor_set(v___x_808_, 1, v___x_806_);
lean_ctor_set(v___x_808_, 2, v___x_805_);
lean_ctor_set(v___x_808_, 3, v___x_804_);
lean_ctor_set(v___x_808_, 4, v___x_803_);
lean_ctor_set(v___x_808_, 5, v___x_802_);
return v___x_808_;
}
}
static lean_object* _init_l_InstPlanD_flow(void){
_start:
{
lean_object* v___x_809_; 
v___x_809_ = lean_obj_once(&l_InstPlanD_flow___closed__2, &l_InstPlanD_flow___closed__2_once, _init_l_InstPlanD_flow___closed__2);
return v___x_809_;
}
}
static lean_object* _init_l_InstPlanD_fRoot2___closed__0(void){
_start:
{
lean_object* v___x_810_; lean_object* v___x_811_; lean_object* v___x_812_; 
v___x_810_ = lean_obj_once(&l_InstPlanD_fA___closed__1, &l_InstPlanD_fA___closed__1_once, _init_l_InstPlanD_fA___closed__1);
v___x_811_ = lean_obj_once(&l_InstPlanD_fB___closed__1, &l_InstPlanD_fB___closed__1_once, _init_l_InstPlanD_fB___closed__1);
v___x_812_ = l_M8_tmul(v___x_811_, v___x_810_);
return v___x_812_;
}
}
static lean_object* _init_l_InstPlanD_fRoot2___closed__1(void){
_start:
{
lean_object* v___x_813_; lean_object* v___x_814_; lean_object* v___x_815_; 
v___x_813_ = lean_obj_once(&l_InstPlanD_fRoot2___closed__0, &l_InstPlanD_fRoot2___closed__0_once, _init_l_InstPlanD_fRoot2___closed__0);
v___x_814_ = lean_unsigned_to_nat(3u);
v___x_815_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_815_, 0, v___x_814_);
lean_ctor_set(v___x_815_, 1, v___x_813_);
return v___x_815_;
}
}
static lean_object* _init_l_InstPlanD_fRoot2___closed__2(void){
_start:
{
lean_object* v___x_816_; lean_object* v___x_817_; lean_object* v___x_818_; 
v___x_816_ = ((lean_object*)(l_InstPlanD_rootW___closed__7));
v___x_817_ = lean_obj_once(&l_InstPlanD_fRoot2___closed__1, &l_InstPlanD_fRoot2___closed__1_once, _init_l_InstPlanD_fRoot2___closed__1);
v___x_818_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_818_, 0, v___x_817_);
lean_ctor_set(v___x_818_, 1, v___x_816_);
return v___x_818_;
}
}
static lean_object* _init_l_InstPlanD_fRoot2___closed__3(void){
_start:
{
lean_object* v___x_819_; lean_object* v___x_820_; lean_object* v___x_821_; 
v___x_819_ = lean_obj_once(&l_InstPlanD_fRoot2___closed__2, &l_InstPlanD_fRoot2___closed__2_once, _init_l_InstPlanD_fRoot2___closed__2);
v___x_820_ = lean_obj_once(&l_InstPlanD_fA___closed__2, &l_InstPlanD_fA___closed__2_once, _init_l_InstPlanD_fA___closed__2);
v___x_821_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_821_, 0, v___x_820_);
lean_ctor_set(v___x_821_, 1, v___x_819_);
return v___x_821_;
}
}
static lean_object* _init_l_InstPlanD_fRoot2(void){
_start:
{
lean_object* v___x_822_; 
v___x_822_ = lean_obj_once(&l_InstPlanD_fRoot2___closed__3, &l_InstPlanD_fRoot2___closed__3_once, _init_l_InstPlanD_fRoot2___closed__3);
return v___x_822_;
}
}
static lean_object* _init_l_InstPlanD_flow2___closed__0(void){
_start:
{
lean_object* v___x_823_; lean_object* v___x_824_; lean_object* v___x_825_; 
v___x_823_ = lean_box(0);
v___x_824_ = lean_obj_once(&l_InstPlanD_fB___closed__1, &l_InstPlanD_fB___closed__1_once, _init_l_InstPlanD_fB___closed__1);
v___x_825_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_825_, 0, v___x_824_);
lean_ctor_set(v___x_825_, 1, v___x_823_);
return v___x_825_;
}
}
static lean_object* _init_l_InstPlanD_flow2___closed__1(void){
_start:
{
lean_object* v___x_826_; lean_object* v___x_827_; lean_object* v___x_828_; 
v___x_826_ = lean_obj_once(&l_InstPlanD_flow2___closed__0, &l_InstPlanD_flow2___closed__0_once, _init_l_InstPlanD_flow2___closed__0);
v___x_827_ = lean_obj_once(&l_InstPlanD_fA___closed__1, &l_InstPlanD_fA___closed__1_once, _init_l_InstPlanD_fA___closed__1);
v___x_828_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_828_, 0, v___x_827_);
lean_ctor_set(v___x_828_, 1, v___x_826_);
return v___x_828_;
}
}
static lean_object* _init_l_InstPlanD_flow2___closed__2(void){
_start:
{
lean_object* v___x_829_; lean_object* v___x_830_; lean_object* v___x_831_; lean_object* v___x_832_; 
v___x_829_ = lean_box(0);
v___x_830_ = lean_obj_once(&l_InstPlanD_flow2___closed__1, &l_InstPlanD_flow2___closed__1_once, _init_l_InstPlanD_flow2___closed__1);
v___x_831_ = lean_unsigned_to_nat(2u);
v___x_832_ = l_InstPlanD_st(v___x_831_, v___x_830_, v___x_829_);
return v___x_832_;
}
}
static lean_object* _init_l_InstPlanD_flow2___closed__3(void){
_start:
{
lean_object* v___x_833_; lean_object* v___x_834_; lean_object* v___x_835_; 
v___x_833_ = lean_box(0);
v___x_834_ = lean_obj_once(&l_InstPlanD_flow2___closed__2, &l_InstPlanD_flow2___closed__2_once, _init_l_InstPlanD_flow2___closed__2);
v___x_835_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_835_, 0, v___x_834_);
lean_ctor_set(v___x_835_, 1, v___x_833_);
return v___x_835_;
}
}
static lean_object* _init_l_InstPlanD_flow2___closed__4(void){
_start:
{
lean_object* v___x_836_; lean_object* v___x_837_; lean_object* v___x_838_; 
v___x_836_ = lean_obj_once(&l_InstPlanD_flow2___closed__3, &l_InstPlanD_flow2___closed__3_once, _init_l_InstPlanD_flow2___closed__3);
v___x_837_ = lean_unsigned_to_nat(3u);
v___x_838_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_838_, 0, v___x_837_);
lean_ctor_set(v___x_838_, 1, v___x_836_);
return v___x_838_;
}
}
static lean_object* _init_l_InstPlanD_flow2___closed__5(void){
_start:
{
lean_object* v___x_839_; lean_object* v___x_840_; lean_object* v___x_841_; 
v___x_839_ = lean_box(0);
v___x_840_ = lean_obj_once(&l_InstPlanD_flow2___closed__4, &l_InstPlanD_flow2___closed__4_once, _init_l_InstPlanD_flow2___closed__4);
v___x_841_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_841_, 0, v___x_840_);
lean_ctor_set(v___x_841_, 1, v___x_839_);
return v___x_841_;
}
}
static lean_object* _init_l_InstPlanD_flow2___closed__6(void){
_start:
{
lean_object* v___x_842_; lean_object* v___x_843_; lean_object* v___x_844_; lean_object* v___x_845_; lean_object* v___x_846_; lean_object* v___x_847_; lean_object* v___x_848_; 
v___x_842_ = lean_obj_once(&l_InstPlanD_flow2___closed__5, &l_InstPlanD_flow2___closed__5_once, _init_l_InstPlanD_flow2___closed__5);
v___x_843_ = lean_obj_once(&l_InstPlanD_flow___closed__1, &l_InstPlanD_flow___closed__1_once, _init_l_InstPlanD_flow___closed__1);
v___x_844_ = lean_obj_once(&l_InstPlanD_flow___closed__0, &l_InstPlanD_flow___closed__0_once, _init_l_InstPlanD_flow___closed__0);
v___x_845_ = l_InstPlanD_fB;
v___x_846_ = l_InstPlanD_fA;
v___x_847_ = l_InstPlanD_fRoot2;
v___x_848_ = lean_alloc_ctor(2, 6, 0);
lean_ctor_set(v___x_848_, 0, v___x_847_);
lean_ctor_set(v___x_848_, 1, v___x_846_);
lean_ctor_set(v___x_848_, 2, v___x_845_);
lean_ctor_set(v___x_848_, 3, v___x_844_);
lean_ctor_set(v___x_848_, 4, v___x_843_);
lean_ctor_set(v___x_848_, 5, v___x_842_);
return v___x_848_;
}
}
static lean_object* _init_l_InstPlanD_flow2(void){
_start:
{
lean_object* v___x_849_; 
v___x_849_ = lean_obj_once(&l_InstPlanD_flow2___closed__6, &l_InstPlanD_flow2___closed__6_once, _init_l_InstPlanD_flow2___closed__6);
return v___x_849_;
}
}
static lean_object* _init_l_InstPlanD_flow2__nocert___closed__0(void){
_start:
{
lean_object* v___x_850_; lean_object* v___x_851_; lean_object* v___x_852_; lean_object* v___x_853_; lean_object* v___x_854_; lean_object* v___x_855_; lean_object* v___x_856_; 
v___x_850_ = lean_box(0);
v___x_851_ = lean_obj_once(&l_InstPlanD_flow___closed__1, &l_InstPlanD_flow___closed__1_once, _init_l_InstPlanD_flow___closed__1);
v___x_852_ = lean_obj_once(&l_InstPlanD_flow___closed__0, &l_InstPlanD_flow___closed__0_once, _init_l_InstPlanD_flow___closed__0);
v___x_853_ = l_InstPlanD_fB;
v___x_854_ = l_InstPlanD_fA;
v___x_855_ = l_InstPlanD_fRoot2;
v___x_856_ = lean_alloc_ctor(2, 6, 0);
lean_ctor_set(v___x_856_, 0, v___x_855_);
lean_ctor_set(v___x_856_, 1, v___x_854_);
lean_ctor_set(v___x_856_, 2, v___x_853_);
lean_ctor_set(v___x_856_, 3, v___x_852_);
lean_ctor_set(v___x_856_, 4, v___x_851_);
lean_ctor_set(v___x_856_, 5, v___x_850_);
return v___x_856_;
}
}
static lean_object* _init_l_InstPlanD_flow2__nocert(void){
_start:
{
lean_object* v___x_857_; 
v___x_857_ = lean_obj_once(&l_InstPlanD_flow2__nocert___closed__0, &l_InstPlanD_flow2__nocert___closed__0_once, _init_l_InstPlanD_flow2__nocert___closed__0);
return v___x_857_;
}
}
static lean_object* _init_l_InstPlanD_fRootBad___closed__0(void){
_start:
{
lean_object* v___x_858_; lean_object* v___x_859_; lean_object* v___x_860_; 
v___x_858_ = lean_obj_once(&l_InstPlanD_fB___closed__1, &l_InstPlanD_fB___closed__1_once, _init_l_InstPlanD_fB___closed__1);
v___x_859_ = ((lean_object*)(l_InstPlanD_rootW___closed__0));
v___x_860_ = l_M8_tmul(v___x_859_, v___x_858_);
return v___x_860_;
}
}
static lean_object* _init_l_InstPlanD_fRootBad___closed__1(void){
_start:
{
lean_object* v___x_861_; lean_object* v___x_862_; lean_object* v___x_863_; 
v___x_861_ = lean_obj_once(&l_InstPlanD_fRootBad___closed__0, &l_InstPlanD_fRootBad___closed__0_once, _init_l_InstPlanD_fRootBad___closed__0);
v___x_862_ = lean_unsigned_to_nat(3u);
v___x_863_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_863_, 0, v___x_862_);
lean_ctor_set(v___x_863_, 1, v___x_861_);
return v___x_863_;
}
}
static lean_object* _init_l_InstPlanD_fRootBad___closed__2(void){
_start:
{
lean_object* v___x_864_; lean_object* v___x_865_; lean_object* v___x_866_; 
v___x_864_ = ((lean_object*)(l_InstPlanD_rootW___closed__7));
v___x_865_ = lean_obj_once(&l_InstPlanD_fRootBad___closed__1, &l_InstPlanD_fRootBad___closed__1_once, _init_l_InstPlanD_fRootBad___closed__1);
v___x_866_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_866_, 0, v___x_865_);
lean_ctor_set(v___x_866_, 1, v___x_864_);
return v___x_866_;
}
}
static lean_object* _init_l_InstPlanD_fRootBad___closed__3(void){
_start:
{
lean_object* v___x_867_; lean_object* v___x_868_; lean_object* v___x_869_; 
v___x_867_ = lean_obj_once(&l_InstPlanD_fRootBad___closed__2, &l_InstPlanD_fRootBad___closed__2_once, _init_l_InstPlanD_fRootBad___closed__2);
v___x_868_ = lean_obj_once(&l_InstPlanD_fA___closed__2, &l_InstPlanD_fA___closed__2_once, _init_l_InstPlanD_fA___closed__2);
v___x_869_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_869_, 0, v___x_868_);
lean_ctor_set(v___x_869_, 1, v___x_867_);
return v___x_869_;
}
}
static lean_object* _init_l_InstPlanD_fRootBad(void){
_start:
{
lean_object* v___x_870_; 
v___x_870_ = lean_obj_once(&l_InstPlanD_fRootBad___closed__3, &l_InstPlanD_fRootBad___closed__3_once, _init_l_InstPlanD_fRootBad___closed__3);
return v___x_870_;
}
}
static lean_object* _init_l_InstPlanD_flowBad___closed__0(void){
_start:
{
lean_object* v___x_871_; lean_object* v___x_872_; lean_object* v___x_873_; lean_object* v___x_874_; lean_object* v___x_875_; lean_object* v___x_876_; lean_object* v___x_877_; 
v___x_871_ = lean_box(0);
v___x_872_ = lean_obj_once(&l_InstPlanD_flow___closed__1, &l_InstPlanD_flow___closed__1_once, _init_l_InstPlanD_flow___closed__1);
v___x_873_ = lean_obj_once(&l_InstPlanD_flow___closed__0, &l_InstPlanD_flow___closed__0_once, _init_l_InstPlanD_flow___closed__0);
v___x_874_ = l_InstPlanD_fB;
v___x_875_ = l_InstPlanD_fA;
v___x_876_ = l_InstPlanD_fRootBad;
v___x_877_ = lean_alloc_ctor(2, 6, 0);
lean_ctor_set(v___x_877_, 0, v___x_876_);
lean_ctor_set(v___x_877_, 1, v___x_875_);
lean_ctor_set(v___x_877_, 2, v___x_874_);
lean_ctor_set(v___x_877_, 3, v___x_873_);
lean_ctor_set(v___x_877_, 4, v___x_872_);
lean_ctor_set(v___x_877_, 5, v___x_871_);
return v___x_877_;
}
}
static lean_object* _init_l_InstPlanD_flowBad(void){
_start:
{
lean_object* v___x_878_; 
v___x_878_ = lean_obj_once(&l_InstPlanD_flowBad___closed__0, &l_InstPlanD_flowBad___closed__0_once, _init_l_InstPlanD_flowBad___closed__0);
return v___x_878_;
}
}
static lean_object* _init_l_InstPlanD_fRootSmall___closed__0(void){
_start:
{
lean_object* v___x_879_; lean_object* v___x_880_; lean_object* v___x_881_; 
v___x_879_ = ((lean_object*)(l_InstPlanD_aW___closed__2));
v___x_880_ = lean_obj_once(&l_InstPlanD_fRoot___closed__1, &l_InstPlanD_fRoot___closed__1_once, _init_l_InstPlanD_fRoot___closed__1);
v___x_881_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_881_, 0, v___x_880_);
lean_ctor_set(v___x_881_, 1, v___x_879_);
return v___x_881_;
}
}
static lean_object* _init_l_InstPlanD_fRootSmall___closed__1(void){
_start:
{
lean_object* v___x_882_; lean_object* v___x_883_; lean_object* v___x_884_; 
v___x_882_ = lean_obj_once(&l_InstPlanD_fRootSmall___closed__0, &l_InstPlanD_fRootSmall___closed__0_once, _init_l_InstPlanD_fRootSmall___closed__0);
v___x_883_ = lean_obj_once(&l_InstPlanD_fA___closed__2, &l_InstPlanD_fA___closed__2_once, _init_l_InstPlanD_fA___closed__2);
v___x_884_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_884_, 0, v___x_883_);
lean_ctor_set(v___x_884_, 1, v___x_882_);
return v___x_884_;
}
}
static lean_object* _init_l_InstPlanD_fRootSmall(void){
_start:
{
lean_object* v___x_885_; 
v___x_885_ = lean_obj_once(&l_InstPlanD_fRootSmall___closed__1, &l_InstPlanD_fRootSmall___closed__1_once, _init_l_InstPlanD_fRootSmall___closed__1);
return v___x_885_;
}
}
static lean_object* _init_l_InstPlanD_flowSmall___closed__0(void){
_start:
{
lean_object* v___x_886_; lean_object* v___x_887_; lean_object* v___x_888_; lean_object* v___x_889_; lean_object* v___x_890_; lean_object* v___x_891_; lean_object* v___x_892_; 
v___x_886_ = lean_box(0);
v___x_887_ = lean_obj_once(&l_InstPlanD_flow___closed__1, &l_InstPlanD_flow___closed__1_once, _init_l_InstPlanD_flow___closed__1);
v___x_888_ = lean_obj_once(&l_InstPlanD_flow___closed__0, &l_InstPlanD_flow___closed__0_once, _init_l_InstPlanD_flow___closed__0);
v___x_889_ = l_InstPlanD_fB;
v___x_890_ = l_InstPlanD_fA;
v___x_891_ = l_InstPlanD_fRootSmall;
v___x_892_ = lean_alloc_ctor(2, 6, 0);
lean_ctor_set(v___x_892_, 0, v___x_891_);
lean_ctor_set(v___x_892_, 1, v___x_890_);
lean_ctor_set(v___x_892_, 2, v___x_889_);
lean_ctor_set(v___x_892_, 3, v___x_888_);
lean_ctor_set(v___x_892_, 4, v___x_887_);
lean_ctor_set(v___x_892_, 5, v___x_886_);
return v___x_892_;
}
}
static lean_object* _init_l_InstPlanD_flowSmall(void){
_start:
{
lean_object* v___x_893_; 
v___x_893_ = lean_obj_once(&l_InstPlanD_flowSmall___closed__0, &l_InstPlanD_flowSmall___closed__0_once, _init_l_InstPlanD_flowSmall___closed__0);
return v___x_893_;
}
}
static lean_object* _init_l_InstPlanD_iRoot___closed__0(void){
_start:
{
lean_object* v___x_894_; lean_object* v___x_895_; 
v___x_894_ = lean_unsigned_to_nat(5u);
v___x_895_ = l_M8_tlit(v___x_894_);
return v___x_895_;
}
}
static lean_object* _init_l_InstPlanD_iRoot___closed__1(void){
_start:
{
lean_object* v___x_896_; lean_object* v___x_897_; lean_object* v___x_898_; lean_object* v___x_899_; 
v___x_896_ = lean_obj_once(&l_InstPlanD_iRoot___closed__0, &l_InstPlanD_iRoot___closed__0_once, _init_l_InstPlanD_iRoot___closed__0);
v___x_897_ = ((lean_object*)(l_InstPlanD_rootW___closed__2));
v___x_898_ = ((lean_object*)(l_InstPlanD_rootW___closed__0));
v___x_899_ = l_M8_tite(v___x_898_, v___x_897_, v___x_896_);
return v___x_899_;
}
}
static lean_object* _init_l_InstPlanD_iRoot___closed__2(void){
_start:
{
lean_object* v___x_900_; lean_object* v___x_901_; lean_object* v___x_902_; 
v___x_900_ = lean_obj_once(&l_InstPlanD_iRoot___closed__1, &l_InstPlanD_iRoot___closed__1_once, _init_l_InstPlanD_iRoot___closed__1);
v___x_901_ = lean_unsigned_to_nat(2u);
v___x_902_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_902_, 0, v___x_901_);
lean_ctor_set(v___x_902_, 1, v___x_900_);
return v___x_902_;
}
}
static lean_object* _init_l_InstPlanD_iRoot___closed__3(void){
_start:
{
lean_object* v___x_903_; lean_object* v___x_904_; lean_object* v___x_905_; 
v___x_903_ = ((lean_object*)(l_InstPlanD_aW___closed__2));
v___x_904_ = lean_obj_once(&l_InstPlanD_iRoot___closed__2, &l_InstPlanD_iRoot___closed__2_once, _init_l_InstPlanD_iRoot___closed__2);
v___x_905_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_905_, 0, v___x_904_);
lean_ctor_set(v___x_905_, 1, v___x_903_);
return v___x_905_;
}
}
static lean_object* _init_l_InstPlanD_iRoot(void){
_start:
{
lean_object* v___x_906_; 
v___x_906_ = lean_obj_once(&l_InstPlanD_iRoot___closed__3, &l_InstPlanD_iRoot___closed__3_once, _init_l_InstPlanD_iRoot___closed__3);
return v___x_906_;
}
}
static lean_object* _init_l_InstPlanD_iB___closed__0(void){
_start:
{
lean_object* v___x_914_; lean_object* v___x_915_; lean_object* v___x_916_; 
v___x_914_ = lean_obj_once(&l_InstPlanD_iRoot___closed__0, &l_InstPlanD_iRoot___closed__0_once, _init_l_InstPlanD_iRoot___closed__0);
v___x_915_ = lean_unsigned_to_nat(2u);
v___x_916_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_916_, 0, v___x_915_);
lean_ctor_set(v___x_916_, 1, v___x_914_);
return v___x_916_;
}
}
static lean_object* _init_l_InstPlanD_iB___closed__1(void){
_start:
{
lean_object* v___x_917_; lean_object* v___x_918_; lean_object* v___x_919_; 
v___x_917_ = ((lean_object*)(l_InstPlanD_aW___closed__2));
v___x_918_ = lean_obj_once(&l_InstPlanD_iB___closed__0, &l_InstPlanD_iB___closed__0_once, _init_l_InstPlanD_iB___closed__0);
v___x_919_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_919_, 0, v___x_918_);
lean_ctor_set(v___x_919_, 1, v___x_917_);
return v___x_919_;
}
}
static lean_object* _init_l_InstPlanD_iB(void){
_start:
{
lean_object* v___x_920_; 
v___x_920_ = lean_obj_once(&l_InstPlanD_iB___closed__1, &l_InstPlanD_iB___closed__1_once, _init_l_InstPlanD_iB___closed__1);
return v___x_920_;
}
}
static lean_object* _init_l_InstPlanD_choice___closed__1(void){
_start:
{
lean_object* v___x_925_; lean_object* v___x_926_; lean_object* v___x_927_; lean_object* v___x_928_; 
v___x_925_ = ((lean_object*)(l_InstPlanD_aW___closed__0));
v___x_926_ = lean_box(0);
v___x_927_ = l_InstPlanD_iB;
v___x_928_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_928_, 0, v___x_927_);
lean_ctor_set(v___x_928_, 1, v___x_926_);
lean_ctor_set(v___x_928_, 2, v___x_925_);
return v___x_928_;
}
}
static lean_object* _init_l_InstPlanD_choice___closed__2(void){
_start:
{
lean_object* v___x_929_; lean_object* v___x_930_; lean_object* v___x_931_; lean_object* v___x_932_; lean_object* v___x_933_; lean_object* v___x_934_; lean_object* v___x_935_; lean_object* v___x_936_; 
v___x_929_ = lean_box(0);
v___x_930_ = lean_obj_once(&l_InstPlanD_choice___closed__1, &l_InstPlanD_choice___closed__1_once, _init_l_InstPlanD_choice___closed__1);
v___x_931_ = ((lean_object*)(l_InstPlanD_choice___closed__0));
v___x_932_ = ((lean_object*)(l_InstPlanD_rootW___closed__0));
v___x_933_ = l_InstPlanD_iB;
v___x_934_ = ((lean_object*)(l_InstPlanD_iA));
v___x_935_ = l_InstPlanD_iRoot;
v___x_936_ = lean_alloc_ctor(4, 7, 0);
lean_ctor_set(v___x_936_, 0, v___x_935_);
lean_ctor_set(v___x_936_, 1, v___x_934_);
lean_ctor_set(v___x_936_, 2, v___x_933_);
lean_ctor_set(v___x_936_, 3, v___x_932_);
lean_ctor_set(v___x_936_, 4, v___x_931_);
lean_ctor_set(v___x_936_, 5, v___x_930_);
lean_ctor_set(v___x_936_, 6, v___x_929_);
return v___x_936_;
}
}
static lean_object* _init_l_InstPlanD_choice(void){
_start:
{
lean_object* v___x_937_; 
v___x_937_ = lean_obj_once(&l_InstPlanD_choice___closed__2, &l_InstPlanD_choice___closed__2_once, _init_l_InstPlanD_choice___closed__2);
return v___x_937_;
}
}
static lean_object* _init_l_InstPlanD_choiceBad___closed__0(void){
_start:
{
lean_object* v___x_938_; lean_object* v___x_939_; lean_object* v___x_940_; lean_object* v___x_941_; lean_object* v___x_942_; lean_object* v___x_943_; lean_object* v___x_944_; lean_object* v___x_945_; 
v___x_938_ = lean_box(0);
v___x_939_ = ((lean_object*)(l_InstPlanD_choice___closed__0));
v___x_940_ = lean_obj_once(&l_InstPlanD_choice___closed__1, &l_InstPlanD_choice___closed__1_once, _init_l_InstPlanD_choice___closed__1);
v___x_941_ = ((lean_object*)(l_InstPlanD_rootW___closed__0));
v___x_942_ = ((lean_object*)(l_InstPlanD_iA));
v___x_943_ = l_InstPlanD_iB;
v___x_944_ = l_InstPlanD_iRoot;
v___x_945_ = lean_alloc_ctor(4, 7, 0);
lean_ctor_set(v___x_945_, 0, v___x_944_);
lean_ctor_set(v___x_945_, 1, v___x_943_);
lean_ctor_set(v___x_945_, 2, v___x_942_);
lean_ctor_set(v___x_945_, 3, v___x_941_);
lean_ctor_set(v___x_945_, 4, v___x_940_);
lean_ctor_set(v___x_945_, 5, v___x_939_);
lean_ctor_set(v___x_945_, 6, v___x_938_);
return v___x_945_;
}
}
static lean_object* _init_l_InstPlanD_choiceBad(void){
_start:
{
lean_object* v___x_946_; 
v___x_946_ = lean_obj_once(&l_InstPlanD_choiceBad___closed__0, &l_InstPlanD_choiceBad___closed__0_once, _init_l_InstPlanD_choiceBad___closed__0);
return v___x_946_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_DPlan3(uint8_t builtin);
lean_object* initialize_Inst8(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_InstPlanD(uint8_t builtin) {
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
res = initialize_DPlan3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Inst8(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_InstPlanD_left__in = _init_l_InstPlanD_left__in();
lean_mark_persistent(l_InstPlanD_left__in);
l_InstPlanD_both__in = _init_l_InstPlanD_both__in();
lean_mark_persistent(l_InstPlanD_both__in);
l_InstPlanD_s1 = _init_l_InstPlanD_s1();
lean_mark_persistent(l_InstPlanD_s1);
l_InstPlanD_s2 = _init_l_InstPlanD_s2();
lean_mark_persistent(l_InstPlanD_s2);
l_InstPlanD_s3 = _init_l_InstPlanD_s3();
lean_mark_persistent(l_InstPlanD_s3);
l_InstPlanD_fA = _init_l_InstPlanD_fA();
lean_mark_persistent(l_InstPlanD_fA);
l_InstPlanD_fB = _init_l_InstPlanD_fB();
lean_mark_persistent(l_InstPlanD_fB);
l_InstPlanD_fRoot = _init_l_InstPlanD_fRoot();
lean_mark_persistent(l_InstPlanD_fRoot);
l_InstPlanD_flow = _init_l_InstPlanD_flow();
lean_mark_persistent(l_InstPlanD_flow);
l_InstPlanD_fRoot2 = _init_l_InstPlanD_fRoot2();
lean_mark_persistent(l_InstPlanD_fRoot2);
l_InstPlanD_flow2 = _init_l_InstPlanD_flow2();
lean_mark_persistent(l_InstPlanD_flow2);
l_InstPlanD_flow2__nocert = _init_l_InstPlanD_flow2__nocert();
lean_mark_persistent(l_InstPlanD_flow2__nocert);
l_InstPlanD_fRootBad = _init_l_InstPlanD_fRootBad();
lean_mark_persistent(l_InstPlanD_fRootBad);
l_InstPlanD_flowBad = _init_l_InstPlanD_flowBad();
lean_mark_persistent(l_InstPlanD_flowBad);
l_InstPlanD_fRootSmall = _init_l_InstPlanD_fRootSmall();
lean_mark_persistent(l_InstPlanD_fRootSmall);
l_InstPlanD_flowSmall = _init_l_InstPlanD_flowSmall();
lean_mark_persistent(l_InstPlanD_flowSmall);
l_InstPlanD_iRoot = _init_l_InstPlanD_iRoot();
lean_mark_persistent(l_InstPlanD_iRoot);
l_InstPlanD_iB = _init_l_InstPlanD_iB();
lean_mark_persistent(l_InstPlanD_iB);
l_InstPlanD_choice = _init_l_InstPlanD_choice();
lean_mark_persistent(l_InstPlanD_choice);
l_InstPlanD_choiceBad = _init_l_InstPlanD_choiceBad();
lean_mark_persistent(l_InstPlanD_choiceBad);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
