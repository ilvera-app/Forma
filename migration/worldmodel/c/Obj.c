// Lean compiler output
// Module: Obj
// Imports: public import Init public meta import Init public import Bridge public import Outside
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
uint8_t l_Bridge_raceFreeB(lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* l_Bridge_moveRec(lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* l_Bridge_sym(lean_object*, lean_object*, lean_object*);
lean_object* l_Bridge_certFor(lean_object*, lean_object*);
uint8_t l_M8_check(lean_object*, lean_object*, lean_object*);
lean_object* l_World2_wr(lean_object*);
uint8_t l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
lean_object* l_M8_tlt(lean_object*, lean_object*);
lean_object* l_M8_tite(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_instDecidableEqEx__obj_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_instDecidableEqEx__obj_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_instDecidableEqEx__obj(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_instDecidableEqEx__obj___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_instDecidableEqCmd__obj_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_instDecidableEqCmd__obj_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_instDecidableEqCmd__obj(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_instDecidableEqCmd__obj___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_eqT_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_eqT_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_frame_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_WAtom_frame_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_atomOK___lam__0(lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Obj_atomOK_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Obj_atomOK_spec__0___boxed(lean_object*, lean_object*);
static const lean_closure_object l_Obj_atomOK___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Obj_atomOK___lam__0, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Obj_atomOK___closed__0 = (const lean_object*)&l_Obj_atomOK___closed__0_value;
LEAN_EXPORT uint8_t l_Obj_atomOK(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_atomOK___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Obj_wishOK_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Obj_wishOK_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj_wishOK(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_wishOK___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj_validD(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_validD___boxed(lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_Obj_maxWish___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Obj_maxWish___closed__0 = (const lean_object*)&l_Obj_maxWish___closed__0_value;
static const lean_ctor_object l_Obj_maxWish___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_Obj_maxWish___closed__1 = (const lean_object*)&l_Obj_maxWish___closed__1_value;
static lean_once_cell_t l_Obj_maxWish___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Obj_maxWish___closed__2;
static lean_once_cell_t l_Obj_maxWish___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Obj_maxWish___closed__3;
static lean_once_cell_t l_Obj_maxWish___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Obj_maxWish___closed__4;
static const lean_ctor_object l_Obj_maxWish___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Obj_maxWish___closed__5 = (const lean_object*)&l_Obj_maxWish___closed__5_value;
static const lean_ctor_object l_Obj_maxWish___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_Obj_maxWish___closed__5_value)}};
static const lean_object* l_Obj_maxWish___closed__6 = (const lean_object*)&l_Obj_maxWish___closed__6_value;
static const lean_ctor_object l_Obj_maxWish___closed__7_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_Obj_maxWish___closed__6_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Obj_maxWish___closed__7 = (const lean_object*)&l_Obj_maxWish___closed__7_value;
static lean_once_cell_t l_Obj_maxWish___closed__8_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Obj_maxWish___closed__8;
LEAN_EXPORT lean_object* l_Obj_maxWish;
static const lean_ctor_object l_Obj_maxProg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Obj_maxProg___closed__0 = (const lean_object*)&l_Obj_maxProg___closed__0_value;
static const lean_ctor_object l_Obj_maxProg___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_Obj_maxProg___closed__1 = (const lean_object*)&l_Obj_maxProg___closed__1_value;
static const lean_ctor_object l_Obj_maxProg___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 4}, .m_objs = {((lean_object*)&l_Obj_maxProg___closed__0_value),((lean_object*)&l_Obj_maxProg___closed__1_value)}};
static const lean_object* l_Obj_maxProg___closed__2 = (const lean_object*)&l_Obj_maxProg___closed__2_value;
static const lean_ctor_object l_Obj_maxProg___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_Obj_maxProg___closed__1_value)}};
static const lean_object* l_Obj_maxProg___closed__3 = (const lean_object*)&l_Obj_maxProg___closed__3_value;
static const lean_ctor_object l_Obj_maxProg___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_Obj_maxProg___closed__0_value)}};
static const lean_object* l_Obj_maxProg___closed__4 = (const lean_object*)&l_Obj_maxProg___closed__4_value;
static const lean_ctor_object l_Obj_maxProg___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*3 + 0, .m_other = 3, .m_tag = 5}, .m_objs = {((lean_object*)&l_Obj_maxProg___closed__2_value),((lean_object*)&l_Obj_maxProg___closed__3_value),((lean_object*)&l_Obj_maxProg___closed__4_value)}};
static const lean_object* l_Obj_maxProg___closed__5 = (const lean_object*)&l_Obj_maxProg___closed__5_value;
LEAN_EXPORT const lean_object* l_Obj_maxProg = (const lean_object*)&l_Obj_maxProg___closed__5_value;
static const lean_ctor_object l_Obj_wrongProg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*3 + 0, .m_other = 3, .m_tag = 5}, .m_objs = {((lean_object*)&l_Obj_maxProg___closed__2_value),((lean_object*)&l_Obj_maxProg___closed__4_value),((lean_object*)&l_Obj_maxProg___closed__3_value)}};
static const lean_object* l_Obj_wrongProg___closed__0 = (const lean_object*)&l_Obj_wrongProg___closed__0_value;
LEAN_EXPORT const lean_object* l_Obj_wrongProg = (const lean_object*)&l_Obj_wrongProg___closed__0_value;
static const lean_ctor_object l_Obj_sideEffect___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_Obj_sideEffect___closed__0 = (const lean_object*)&l_Obj_sideEffect___closed__0_value;
static const lean_ctor_object l_Obj_sideEffect___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(7) << 1) | 1)),((lean_object*)&l_Obj_sideEffect___closed__0_value)}};
static const lean_object* l_Obj_sideEffect___closed__1 = (const lean_object*)&l_Obj_sideEffect___closed__1_value;
static const lean_ctor_object l_Obj_sideEffect___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 3}, .m_objs = {((lean_object*)&l_Obj_maxProg___closed__5_value),((lean_object*)&l_Obj_sideEffect___closed__1_value)}};
static const lean_object* l_Obj_sideEffect___closed__2 = (const lean_object*)&l_Obj_sideEffect___closed__2_value;
LEAN_EXPORT const lean_object* l_Obj_sideEffect = (const lean_object*)&l_Obj_sideEffect___closed__2_value;
LEAN_EXPORT lean_object* l_Obj_moveRecS(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_moveRecS_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_moveRecS_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj_moveOKS(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_moveOKS___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Object_move(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Hist_step(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Hist_undo(lean_object*);
LEAN_EXPORT lean_object* l_Obj_Hist_redo(lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_built_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_built_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_noProposal_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_noProposal_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_outOfFuel_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_Verdict_outOfFuel_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj_search(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_search_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_search_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_Hist_step_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_Hist_step_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_instDecidableEqEx__obj_decEq(lean_object* v_x_1_, lean_object* v_x_2_){
_start:
{
switch(lean_obj_tag(v_x_1_))
{
case 0:
{
if (lean_obj_tag(v_x_2_) == 0)
{
lean_object* v_a_3_; lean_object* v_a_4_; uint8_t v___x_5_; 
v_a_3_ = lean_ctor_get(v_x_1_, 0);
v_a_4_ = lean_ctor_get(v_x_2_, 0);
v___x_5_ = lean_nat_dec_eq(v_a_3_, v_a_4_);
return v___x_5_;
}
else
{
uint8_t v___x_6_; 
v___x_6_ = 0;
return v___x_6_;
}
}
case 1:
{
if (lean_obj_tag(v_x_2_) == 1)
{
lean_object* v_a_7_; lean_object* v_a_8_; uint8_t v___x_9_; 
v_a_7_ = lean_ctor_get(v_x_1_, 0);
v_a_8_ = lean_ctor_get(v_x_2_, 0);
v___x_9_ = lean_nat_dec_eq(v_a_7_, v_a_8_);
return v___x_9_;
}
else
{
uint8_t v___x_10_; 
v___x_10_ = 0;
return v___x_10_;
}
}
case 2:
{
if (lean_obj_tag(v_x_2_) == 2)
{
lean_object* v_a_11_; lean_object* v_a_12_; lean_object* v_a_13_; lean_object* v_a_14_; uint8_t v_inst_15_; 
v_a_11_ = lean_ctor_get(v_x_1_, 0);
v_a_12_ = lean_ctor_get(v_x_1_, 1);
v_a_13_ = lean_ctor_get(v_x_2_, 0);
v_a_14_ = lean_ctor_get(v_x_2_, 1);
v_inst_15_ = l_instDecidableEqEx__obj_decEq(v_a_11_, v_a_13_);
if (v_inst_15_ == 0)
{
return v_inst_15_;
}
else
{
v_x_1_ = v_a_12_;
v_x_2_ = v_a_14_;
goto _start;
}
}
else
{
uint8_t v___x_17_; 
v___x_17_ = 0;
return v___x_17_;
}
}
case 3:
{
if (lean_obj_tag(v_x_2_) == 3)
{
lean_object* v_a_18_; lean_object* v_a_19_; lean_object* v_a_20_; lean_object* v_a_21_; uint8_t v_inst_22_; 
v_a_18_ = lean_ctor_get(v_x_1_, 0);
v_a_19_ = lean_ctor_get(v_x_1_, 1);
v_a_20_ = lean_ctor_get(v_x_2_, 0);
v_a_21_ = lean_ctor_get(v_x_2_, 1);
v_inst_22_ = l_instDecidableEqEx__obj_decEq(v_a_18_, v_a_20_);
if (v_inst_22_ == 0)
{
return v_inst_22_;
}
else
{
v_x_1_ = v_a_19_;
v_x_2_ = v_a_21_;
goto _start;
}
}
else
{
uint8_t v___x_24_; 
v___x_24_ = 0;
return v___x_24_;
}
}
default: 
{
if (lean_obj_tag(v_x_2_) == 4)
{
lean_object* v_a_25_; lean_object* v_a_26_; lean_object* v_a_27_; lean_object* v_a_28_; uint8_t v_inst_29_; 
v_a_25_ = lean_ctor_get(v_x_1_, 0);
v_a_26_ = lean_ctor_get(v_x_1_, 1);
v_a_27_ = lean_ctor_get(v_x_2_, 0);
v_a_28_ = lean_ctor_get(v_x_2_, 1);
v_inst_29_ = l_instDecidableEqEx__obj_decEq(v_a_25_, v_a_27_);
if (v_inst_29_ == 0)
{
return v_inst_29_;
}
else
{
v_x_1_ = v_a_26_;
v_x_2_ = v_a_28_;
goto _start;
}
}
else
{
uint8_t v___x_31_; 
v___x_31_ = 0;
return v___x_31_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_instDecidableEqEx__obj_decEq___boxed(lean_object* v_x_32_, lean_object* v_x_33_){
_start:
{
uint8_t v_res_34_; lean_object* v_r_35_; 
v_res_34_ = l_instDecidableEqEx__obj_decEq(v_x_32_, v_x_33_);
lean_dec_ref(v_x_33_);
lean_dec_ref(v_x_32_);
v_r_35_ = lean_box(v_res_34_);
return v_r_35_;
}
}
LEAN_EXPORT uint8_t l_instDecidableEqEx__obj(lean_object* v_x_36_, lean_object* v_x_37_){
_start:
{
uint8_t v___x_38_; 
v___x_38_ = l_instDecidableEqEx__obj_decEq(v_x_36_, v_x_37_);
return v___x_38_;
}
}
LEAN_EXPORT lean_object* l_instDecidableEqEx__obj___boxed(lean_object* v_x_39_, lean_object* v_x_40_){
_start:
{
uint8_t v_res_41_; lean_object* v_r_42_; 
v_res_41_ = l_instDecidableEqEx__obj(v_x_39_, v_x_40_);
lean_dec_ref(v_x_40_);
lean_dec_ref(v_x_39_);
v_r_42_ = lean_box(v_res_41_);
return v_r_42_;
}
}
LEAN_EXPORT uint8_t l_instDecidableEqCmd__obj_decEq(lean_object* v_x_43_, lean_object* v_x_44_){
_start:
{
switch(lean_obj_tag(v_x_43_))
{
case 0:
{
if (lean_obj_tag(v_x_44_) == 0)
{
uint8_t v___x_45_; 
v___x_45_ = 1;
return v___x_45_;
}
else
{
uint8_t v___x_46_; 
v___x_46_ = 0;
return v___x_46_;
}
}
case 1:
{
if (lean_obj_tag(v_x_44_) == 1)
{
lean_object* v_a_47_; lean_object* v_a_48_; lean_object* v_a_49_; lean_object* v_a_50_; uint8_t v___x_51_; 
v_a_47_ = lean_ctor_get(v_x_43_, 0);
v_a_48_ = lean_ctor_get(v_x_43_, 1);
v_a_49_ = lean_ctor_get(v_x_44_, 0);
v_a_50_ = lean_ctor_get(v_x_44_, 1);
v___x_51_ = lean_nat_dec_eq(v_a_47_, v_a_49_);
if (v___x_51_ == 0)
{
return v___x_51_;
}
else
{
uint8_t v___x_52_; 
v___x_52_ = l_instDecidableEqEx__obj_decEq(v_a_48_, v_a_50_);
return v___x_52_;
}
}
else
{
uint8_t v___x_53_; 
v___x_53_ = 0;
return v___x_53_;
}
}
case 2:
{
if (lean_obj_tag(v_x_44_) == 2)
{
lean_object* v_a_54_; lean_object* v_a_55_; lean_object* v_a_56_; lean_object* v_a_57_; uint8_t v___x_58_; 
v_a_54_ = lean_ctor_get(v_x_43_, 0);
v_a_55_ = lean_ctor_get(v_x_43_, 1);
v_a_56_ = lean_ctor_get(v_x_44_, 0);
v_a_57_ = lean_ctor_get(v_x_44_, 1);
v___x_58_ = lean_nat_dec_eq(v_a_54_, v_a_56_);
if (v___x_58_ == 0)
{
return v___x_58_;
}
else
{
uint8_t v___x_59_; 
v___x_59_ = lean_nat_dec_eq(v_a_55_, v_a_57_);
return v___x_59_;
}
}
else
{
uint8_t v___x_60_; 
v___x_60_ = 0;
return v___x_60_;
}
}
case 3:
{
if (lean_obj_tag(v_x_44_) == 3)
{
lean_object* v_a_61_; lean_object* v_a_62_; lean_object* v_a_63_; lean_object* v_a_64_; uint8_t v_inst_65_; 
v_a_61_ = lean_ctor_get(v_x_43_, 0);
v_a_62_ = lean_ctor_get(v_x_43_, 1);
v_a_63_ = lean_ctor_get(v_x_44_, 0);
v_a_64_ = lean_ctor_get(v_x_44_, 1);
v_inst_65_ = l_instDecidableEqCmd__obj_decEq(v_a_61_, v_a_63_);
if (v_inst_65_ == 0)
{
return v_inst_65_;
}
else
{
v_x_43_ = v_a_62_;
v_x_44_ = v_a_64_;
goto _start;
}
}
else
{
uint8_t v___x_67_; 
v___x_67_ = 0;
return v___x_67_;
}
}
case 4:
{
if (lean_obj_tag(v_x_44_) == 4)
{
lean_object* v_a_68_; lean_object* v_a_69_; lean_object* v_a_70_; lean_object* v_a_71_; uint8_t v_inst_72_; 
v_a_68_ = lean_ctor_get(v_x_43_, 0);
v_a_69_ = lean_ctor_get(v_x_43_, 1);
v_a_70_ = lean_ctor_get(v_x_44_, 0);
v_a_71_ = lean_ctor_get(v_x_44_, 1);
v_inst_72_ = l_instDecidableEqCmd__obj_decEq(v_a_68_, v_a_70_);
if (v_inst_72_ == 0)
{
return v_inst_72_;
}
else
{
v_x_43_ = v_a_69_;
v_x_44_ = v_a_71_;
goto _start;
}
}
else
{
uint8_t v___x_74_; 
v___x_74_ = 0;
return v___x_74_;
}
}
default: 
{
if (lean_obj_tag(v_x_44_) == 5)
{
lean_object* v_a_75_; lean_object* v_a_76_; lean_object* v_a_77_; lean_object* v_a_78_; lean_object* v_a_79_; lean_object* v_a_80_; uint8_t v___x_81_; 
v_a_75_ = lean_ctor_get(v_x_43_, 0);
v_a_76_ = lean_ctor_get(v_x_43_, 1);
v_a_77_ = lean_ctor_get(v_x_43_, 2);
v_a_78_ = lean_ctor_get(v_x_44_, 0);
v_a_79_ = lean_ctor_get(v_x_44_, 1);
v_a_80_ = lean_ctor_get(v_x_44_, 2);
v___x_81_ = l_instDecidableEqEx__obj_decEq(v_a_75_, v_a_78_);
if (v___x_81_ == 0)
{
return v___x_81_;
}
else
{
uint8_t v_inst_82_; 
v_inst_82_ = l_instDecidableEqCmd__obj_decEq(v_a_76_, v_a_79_);
if (v_inst_82_ == 0)
{
return v_inst_82_;
}
else
{
v_x_43_ = v_a_77_;
v_x_44_ = v_a_80_;
goto _start;
}
}
}
else
{
uint8_t v___x_84_; 
v___x_84_ = 0;
return v___x_84_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_instDecidableEqCmd__obj_decEq___boxed(lean_object* v_x_85_, lean_object* v_x_86_){
_start:
{
uint8_t v_res_87_; lean_object* v_r_88_; 
v_res_87_ = l_instDecidableEqCmd__obj_decEq(v_x_85_, v_x_86_);
lean_dec(v_x_86_);
lean_dec(v_x_85_);
v_r_88_ = lean_box(v_res_87_);
return v_r_88_;
}
}
LEAN_EXPORT uint8_t l_instDecidableEqCmd__obj(lean_object* v_x_89_, lean_object* v_x_90_){
_start:
{
uint8_t v___x_91_; 
v___x_91_ = l_instDecidableEqCmd__obj_decEq(v_x_89_, v_x_90_);
return v___x_91_;
}
}
LEAN_EXPORT lean_object* l_instDecidableEqCmd__obj___boxed(lean_object* v_x_92_, lean_object* v_x_93_){
_start:
{
uint8_t v_res_94_; lean_object* v_r_95_; 
v_res_94_ = l_instDecidableEqCmd__obj(v_x_92_, v_x_93_);
lean_dec(v_x_93_);
lean_dec(v_x_92_);
v_r_95_ = lean_box(v_res_94_);
return v_r_95_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorIdx___impl(lean_object* v_x_96_){
_start:
{
lean_object* v___x_97_; 
v___x_97_ = lean_obj_tag_nat(v_x_96_);
return v___x_97_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorIdx___impl___boxed(lean_object* v_x_98_){
_start:
{
lean_object* v_res_99_; 
v_res_99_ = l_Obj_WAtom_ctorIdx___impl(v_x_98_);
lean_dec_ref(v_x_98_);
return v_res_99_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorElim___redArg(lean_object* v_t_100_, lean_object* v_k_101_){
_start:
{
if (lean_obj_tag(v_t_100_) == 0)
{
lean_object* v_a_102_; lean_object* v_a_103_; lean_object* v___x_104_; 
v_a_102_ = lean_ctor_get(v_t_100_, 0);
lean_inc(v_a_102_);
v_a_103_ = lean_ctor_get(v_t_100_, 1);
lean_inc_ref(v_a_103_);
lean_dec_ref_known(v_t_100_, 2);
v___x_104_ = lean_apply_2(v_k_101_, v_a_102_, v_a_103_);
return v___x_104_;
}
else
{
lean_object* v_a_105_; lean_object* v___x_106_; 
v_a_105_ = lean_ctor_get(v_t_100_, 0);
lean_inc(v_a_105_);
lean_dec_ref_known(v_t_100_, 1);
v___x_106_ = lean_apply_1(v_k_101_, v_a_105_);
return v___x_106_;
}
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorElim(lean_object* v_motive_107_, lean_object* v_ctorIdx_108_, lean_object* v_t_109_, lean_object* v_h_110_, lean_object* v_k_111_){
_start:
{
lean_object* v___x_112_; 
v___x_112_ = l_Obj_WAtom_ctorElim___redArg(v_t_109_, v_k_111_);
return v___x_112_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_ctorElim___boxed(lean_object* v_motive_113_, lean_object* v_ctorIdx_114_, lean_object* v_t_115_, lean_object* v_h_116_, lean_object* v_k_117_){
_start:
{
lean_object* v_res_118_; 
v_res_118_ = l_Obj_WAtom_ctorElim(v_motive_113_, v_ctorIdx_114_, v_t_115_, v_h_116_, v_k_117_);
lean_dec(v_ctorIdx_114_);
return v_res_118_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_eqT_elim___redArg(lean_object* v_t_119_, lean_object* v_eqT_120_){
_start:
{
lean_object* v___x_121_; 
v___x_121_ = l_Obj_WAtom_ctorElim___redArg(v_t_119_, v_eqT_120_);
return v___x_121_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_eqT_elim(lean_object* v_motive_122_, lean_object* v_t_123_, lean_object* v_h_124_, lean_object* v_eqT_125_){
_start:
{
lean_object* v___x_126_; 
v___x_126_ = l_Obj_WAtom_ctorElim___redArg(v_t_123_, v_eqT_125_);
return v___x_126_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_frame_elim___redArg(lean_object* v_t_127_, lean_object* v_frame_128_){
_start:
{
lean_object* v___x_129_; 
v___x_129_ = l_Obj_WAtom_ctorElim___redArg(v_t_127_, v_frame_128_);
return v___x_129_;
}
}
LEAN_EXPORT lean_object* l_Obj_WAtom_frame_elim(lean_object* v_motive_130_, lean_object* v_t_131_, lean_object* v_h_132_, lean_object* v_frame_133_){
_start:
{
lean_object* v___x_134_; 
v___x_134_ = l_Obj_WAtom_ctorElim___redArg(v_t_131_, v_frame_133_);
return v___x_134_;
}
}
LEAN_EXPORT lean_object* l_Obj_atomOK___lam__0(lean_object* v___y_135_){
_start:
{
lean_object* v___x_136_; 
v___x_136_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_136_, 0, v___y_135_);
return v___x_136_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Obj_atomOK_spec__0(lean_object* v_a_137_, lean_object* v_x_138_){
_start:
{
if (lean_obj_tag(v_x_138_) == 0)
{
uint8_t v___x_139_; 
v___x_139_ = 1;
return v___x_139_;
}
else
{
lean_object* v_head_140_; lean_object* v_tail_141_; uint8_t v___x_142_; 
v_head_140_ = lean_ctor_get(v_x_138_, 0);
v_tail_141_ = lean_ctor_get(v_x_138_, 1);
v___x_142_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_140_, v_a_137_);
if (v___x_142_ == 0)
{
return v___x_142_;
}
else
{
v_x_138_ = v_tail_141_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Obj_atomOK_spec__0___boxed(lean_object* v_a_144_, lean_object* v_x_145_){
_start:
{
uint8_t v_res_146_; lean_object* v_r_147_; 
v_res_146_ = l_List_all___at___00Obj_atomOK_spec__0(v_a_144_, v_x_145_);
lean_dec(v_x_145_);
lean_dec(v_a_144_);
v_r_147_ = lean_box(v_res_146_);
return v_r_147_;
}
}
LEAN_EXPORT uint8_t l_Obj_atomOK(lean_object* v_p_149_, lean_object* v_certs_150_, lean_object* v_x_151_){
_start:
{
if (lean_obj_tag(v_x_151_) == 0)
{
lean_object* v_a_152_; lean_object* v_a_153_; lean_object* v___f_154_; lean_object* v___x_155_; lean_object* v___x_156_; uint8_t v___x_157_; 
v_a_152_ = lean_ctor_get(v_x_151_, 0);
lean_inc_n(v_a_152_, 2);
v_a_153_ = lean_ctor_get(v_x_151_, 1);
lean_inc_ref(v_a_153_);
lean_dec_ref_known(v_x_151_, 2);
v___f_154_ = ((lean_object*)(l_Obj_atomOK___closed__0));
v___x_155_ = l_Bridge_sym(v_p_149_, v___f_154_, v_a_152_);
v___x_156_ = l_Bridge_certFor(v_certs_150_, v_a_152_);
lean_dec(v_a_152_);
v___x_157_ = l_M8_check(v___x_155_, v_a_153_, v___x_156_);
lean_dec_ref(v_a_153_);
return v___x_157_;
}
else
{
lean_object* v_a_158_; lean_object* v___x_159_; uint8_t v___x_160_; 
v_a_158_ = lean_ctor_get(v_x_151_, 0);
lean_inc(v_a_158_);
lean_dec_ref_known(v_x_151_, 1);
v___x_159_ = l_World2_wr(v_p_149_);
v___x_160_ = l_List_all___at___00Obj_atomOK_spec__0(v_a_158_, v___x_159_);
lean_dec(v___x_159_);
lean_dec(v_a_158_);
return v___x_160_;
}
}
}
LEAN_EXPORT lean_object* l_Obj_atomOK___boxed(lean_object* v_p_161_, lean_object* v_certs_162_, lean_object* v_x_163_){
_start:
{
uint8_t v_res_164_; lean_object* v_r_165_; 
v_res_164_ = l_Obj_atomOK(v_p_161_, v_certs_162_, v_x_163_);
lean_dec(v_certs_162_);
v_r_165_ = lean_box(v_res_164_);
return v_r_165_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Obj_wishOK_spec__0(lean_object* v_p_166_, lean_object* v_certs_167_, lean_object* v_x_168_){
_start:
{
if (lean_obj_tag(v_x_168_) == 0)
{
uint8_t v___x_169_; 
lean_dec(v_p_166_);
v___x_169_ = 1;
return v___x_169_;
}
else
{
lean_object* v_head_170_; lean_object* v_tail_171_; uint8_t v___x_172_; 
v_head_170_ = lean_ctor_get(v_x_168_, 0);
lean_inc(v_head_170_);
v_tail_171_ = lean_ctor_get(v_x_168_, 1);
lean_inc(v_tail_171_);
lean_dec_ref_known(v_x_168_, 2);
lean_inc(v_p_166_);
v___x_172_ = l_Obj_atomOK(v_p_166_, v_certs_167_, v_head_170_);
if (v___x_172_ == 0)
{
lean_dec(v_tail_171_);
lean_dec(v_p_166_);
return v___x_172_;
}
else
{
v_x_168_ = v_tail_171_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Obj_wishOK_spec__0___boxed(lean_object* v_p_174_, lean_object* v_certs_175_, lean_object* v_x_176_){
_start:
{
uint8_t v_res_177_; lean_object* v_r_178_; 
v_res_177_ = l_List_all___at___00Obj_wishOK_spec__0(v_p_174_, v_certs_175_, v_x_176_);
lean_dec(v_certs_175_);
v_r_178_ = lean_box(v_res_177_);
return v_r_178_;
}
}
LEAN_EXPORT uint8_t l_Obj_wishOK(lean_object* v_w_179_, lean_object* v_p_180_, lean_object* v_certs_181_){
_start:
{
uint8_t v___x_182_; 
v___x_182_ = l_List_all___at___00Obj_wishOK_spec__0(v_p_180_, v_certs_181_, v_w_179_);
return v___x_182_;
}
}
LEAN_EXPORT lean_object* l_Obj_wishOK___boxed(lean_object* v_w_183_, lean_object* v_p_184_, lean_object* v_certs_185_){
_start:
{
uint8_t v_res_186_; lean_object* v_r_187_; 
v_res_186_ = l_Obj_wishOK(v_w_183_, v_p_184_, v_certs_185_);
lean_dec(v_certs_185_);
v_r_187_ = lean_box(v_res_186_);
return v_r_187_;
}
}
LEAN_EXPORT uint8_t l_Obj_validD(lean_object* v_w_188_, lean_object* v_p_189_, lean_object* v_certs_190_){
_start:
{
uint8_t v___x_191_; 
lean_inc(v_p_189_);
v___x_191_ = l_Bridge_raceFreeB(v_p_189_);
if (v___x_191_ == 0)
{
lean_dec(v_p_189_);
lean_dec(v_w_188_);
return v___x_191_;
}
else
{
uint8_t v___x_192_; 
v___x_192_ = l_List_all___at___00Obj_wishOK_spec__0(v_p_189_, v_certs_190_, v_w_188_);
return v___x_192_;
}
}
}
LEAN_EXPORT lean_object* l_Obj_validD___boxed(lean_object* v_w_193_, lean_object* v_p_194_, lean_object* v_certs_195_){
_start:
{
uint8_t v_res_196_; lean_object* v_r_197_; 
v_res_196_ = l_Obj_validD(v_w_193_, v_p_194_, v_certs_195_);
lean_dec(v_certs_195_);
v_r_197_ = lean_box(v_res_196_);
return v_r_197_;
}
}
static lean_object* _init_l_Obj_maxWish___closed__2(void){
_start:
{
lean_object* v___x_202_; lean_object* v___x_203_; lean_object* v___x_204_; 
v___x_202_ = ((lean_object*)(l_Obj_maxWish___closed__1));
v___x_203_ = ((lean_object*)(l_Obj_maxWish___closed__0));
v___x_204_ = l_M8_tlt(v___x_203_, v___x_202_);
return v___x_204_;
}
}
static lean_object* _init_l_Obj_maxWish___closed__3(void){
_start:
{
lean_object* v___x_205_; lean_object* v___x_206_; lean_object* v___x_207_; lean_object* v___x_208_; 
v___x_205_ = ((lean_object*)(l_Obj_maxWish___closed__0));
v___x_206_ = ((lean_object*)(l_Obj_maxWish___closed__1));
v___x_207_ = lean_obj_once(&l_Obj_maxWish___closed__2, &l_Obj_maxWish___closed__2_once, _init_l_Obj_maxWish___closed__2);
v___x_208_ = l_M8_tite(v___x_207_, v___x_206_, v___x_205_);
return v___x_208_;
}
}
static lean_object* _init_l_Obj_maxWish___closed__4(void){
_start:
{
lean_object* v___x_209_; lean_object* v___x_210_; lean_object* v___x_211_; 
v___x_209_ = lean_obj_once(&l_Obj_maxWish___closed__3, &l_Obj_maxWish___closed__3_once, _init_l_Obj_maxWish___closed__3);
v___x_210_ = lean_unsigned_to_nat(2u);
v___x_211_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_211_, 0, v___x_210_);
lean_ctor_set(v___x_211_, 1, v___x_209_);
return v___x_211_;
}
}
static lean_object* _init_l_Obj_maxWish___closed__8(void){
_start:
{
lean_object* v___x_220_; lean_object* v___x_221_; lean_object* v___x_222_; 
v___x_220_ = ((lean_object*)(l_Obj_maxWish___closed__7));
v___x_221_ = lean_obj_once(&l_Obj_maxWish___closed__4, &l_Obj_maxWish___closed__4_once, _init_l_Obj_maxWish___closed__4);
v___x_222_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_222_, 0, v___x_221_);
lean_ctor_set(v___x_222_, 1, v___x_220_);
return v___x_222_;
}
}
static lean_object* _init_l_Obj_maxWish(void){
_start:
{
lean_object* v___x_223_; 
v___x_223_ = lean_obj_once(&l_Obj_maxWish___closed__8, &l_Obj_maxWish___closed__8_once, _init_l_Obj_maxWish___closed__8);
return v___x_223_;
}
}
LEAN_EXPORT lean_object* l_Obj_moveRecS(lean_object* v_x_256_, lean_object* v_x_257_, lean_object* v_x_258_){
_start:
{
lean_object* v_a_260_; lean_object* v_b_261_; lean_object* v_a_x27_262_; lean_object* v_b_x27_263_; lean_object* v_cs_264_; lean_object* v_p_271_; lean_object* v_q_272_; lean_object* v_cs_273_; 
switch(lean_obj_tag(v_x_256_))
{
case 3:
{
if (lean_obj_tag(v_x_257_) == 3)
{
lean_object* v_a_277_; lean_object* v_a_278_; lean_object* v_a_279_; lean_object* v_a_280_; 
v_a_277_ = lean_ctor_get(v_x_256_, 0);
lean_inc(v_a_277_);
v_a_278_ = lean_ctor_get(v_x_256_, 1);
lean_inc(v_a_278_);
lean_dec_ref_known(v_x_256_, 2);
v_a_279_ = lean_ctor_get(v_x_257_, 0);
lean_inc(v_a_279_);
v_a_280_ = lean_ctor_get(v_x_257_, 1);
lean_inc(v_a_280_);
lean_dec_ref_known(v_x_257_, 2);
v_a_260_ = v_a_277_;
v_b_261_ = v_a_278_;
v_a_x27_262_ = v_a_279_;
v_b_x27_263_ = v_a_280_;
v_cs_264_ = v_x_258_;
goto v___jp_259_;
}
else
{
v_p_271_ = v_x_256_;
v_q_272_ = v_x_257_;
v_cs_273_ = v_x_258_;
goto v___jp_270_;
}
}
case 4:
{
if (lean_obj_tag(v_x_257_) == 4)
{
lean_object* v_a_281_; lean_object* v_a_282_; lean_object* v_a_283_; lean_object* v_a_284_; 
v_a_281_ = lean_ctor_get(v_x_256_, 0);
lean_inc(v_a_281_);
v_a_282_ = lean_ctor_get(v_x_256_, 1);
lean_inc(v_a_282_);
lean_dec_ref_known(v_x_256_, 2);
v_a_283_ = lean_ctor_get(v_x_257_, 0);
lean_inc(v_a_283_);
v_a_284_ = lean_ctor_get(v_x_257_, 1);
lean_inc(v_a_284_);
lean_dec_ref_known(v_x_257_, 2);
v_a_260_ = v_a_281_;
v_b_261_ = v_a_282_;
v_a_x27_262_ = v_a_283_;
v_b_x27_263_ = v_a_284_;
v_cs_264_ = v_x_258_;
goto v___jp_259_;
}
else
{
v_p_271_ = v_x_256_;
v_q_272_ = v_x_257_;
v_cs_273_ = v_x_258_;
goto v___jp_270_;
}
}
default: 
{
v_p_271_ = v_x_256_;
v_q_272_ = v_x_257_;
v_cs_273_ = v_x_258_;
goto v___jp_270_;
}
}
v___jp_259_:
{
uint8_t v___x_265_; 
v___x_265_ = l_instDecidableEqCmd__obj_decEq(v_a_260_, v_a_x27_262_);
if (v___x_265_ == 0)
{
lean_object* v___x_266_; 
v___x_266_ = l_Obj_moveRecS(v_a_260_, v_a_x27_262_, v_cs_264_);
if (lean_obj_tag(v___x_266_) == 0)
{
lean_dec(v_b_x27_263_);
lean_dec(v_b_261_);
return v___x_266_;
}
else
{
lean_object* v_val_267_; 
v_val_267_ = lean_ctor_get(v___x_266_, 0);
lean_inc(v_val_267_);
lean_dec_ref_known(v___x_266_, 1);
v_x_256_ = v_b_261_;
v_x_257_ = v_b_x27_263_;
v_x_258_ = v_val_267_;
goto _start;
}
}
else
{
lean_dec(v_a_x27_262_);
lean_dec(v_a_260_);
v_x_256_ = v_b_261_;
v_x_257_ = v_b_x27_263_;
v_x_258_ = v_cs_264_;
goto _start;
}
}
v___jp_270_:
{
uint8_t v___x_274_; 
v___x_274_ = l_instDecidableEqCmd__obj_decEq(v_p_271_, v_q_272_);
if (v___x_274_ == 0)
{
lean_object* v___x_275_; 
v___x_275_ = l_Bridge_moveRec(v_p_271_, v_q_272_, v_cs_273_);
return v___x_275_;
}
else
{
lean_object* v___x_276_; 
lean_dec(v_q_272_);
lean_dec(v_p_271_);
v___x_276_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_276_, 0, v_cs_273_);
return v___x_276_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_moveRecS_match__1_splitter___redArg(lean_object* v_x_285_, lean_object* v_x_286_, lean_object* v_x_287_, lean_object* v_h__1_288_, lean_object* v_h__2_289_, lean_object* v_h__3_290_){
_start:
{
switch(lean_obj_tag(v_x_285_))
{
case 3:
{
lean_dec(v_h__2_289_);
if (lean_obj_tag(v_x_286_) == 3)
{
lean_object* v_a_291_; lean_object* v_a_292_; lean_object* v_a_293_; lean_object* v_a_294_; lean_object* v___x_295_; 
lean_dec(v_h__3_290_);
v_a_291_ = lean_ctor_get(v_x_285_, 0);
lean_inc(v_a_291_);
v_a_292_ = lean_ctor_get(v_x_285_, 1);
lean_inc(v_a_292_);
lean_dec_ref_known(v_x_285_, 2);
v_a_293_ = lean_ctor_get(v_x_286_, 0);
lean_inc(v_a_293_);
v_a_294_ = lean_ctor_get(v_x_286_, 1);
lean_inc(v_a_294_);
lean_dec_ref_known(v_x_286_, 2);
v___x_295_ = lean_apply_5(v_h__1_288_, v_a_291_, v_a_292_, v_a_293_, v_a_294_, v_x_287_);
return v___x_295_;
}
else
{
lean_object* v___x_296_; 
lean_dec(v_h__1_288_);
v___x_296_ = lean_apply_5(v_h__3_290_, v_x_285_, v_x_286_, v_x_287_, lean_box(0), lean_box(0));
return v___x_296_;
}
}
case 4:
{
lean_dec(v_h__1_288_);
if (lean_obj_tag(v_x_286_) == 4)
{
lean_object* v_a_297_; lean_object* v_a_298_; lean_object* v_a_299_; lean_object* v_a_300_; lean_object* v___x_301_; 
lean_dec(v_h__3_290_);
v_a_297_ = lean_ctor_get(v_x_285_, 0);
lean_inc(v_a_297_);
v_a_298_ = lean_ctor_get(v_x_285_, 1);
lean_inc(v_a_298_);
lean_dec_ref_known(v_x_285_, 2);
v_a_299_ = lean_ctor_get(v_x_286_, 0);
lean_inc(v_a_299_);
v_a_300_ = lean_ctor_get(v_x_286_, 1);
lean_inc(v_a_300_);
lean_dec_ref_known(v_x_286_, 2);
v___x_301_ = lean_apply_5(v_h__2_289_, v_a_297_, v_a_298_, v_a_299_, v_a_300_, v_x_287_);
return v___x_301_;
}
else
{
lean_object* v___x_302_; 
lean_dec(v_h__2_289_);
v___x_302_ = lean_apply_5(v_h__3_290_, v_x_285_, v_x_286_, v_x_287_, lean_box(0), lean_box(0));
return v___x_302_;
}
}
default: 
{
lean_object* v___x_303_; 
lean_dec(v_h__2_289_);
lean_dec(v_h__1_288_);
v___x_303_ = lean_apply_5(v_h__3_290_, v_x_285_, v_x_286_, v_x_287_, lean_box(0), lean_box(0));
return v___x_303_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_moveRecS_match__1_splitter(lean_object* v_motive_304_, lean_object* v_x_305_, lean_object* v_x_306_, lean_object* v_x_307_, lean_object* v_h__1_308_, lean_object* v_h__2_309_, lean_object* v_h__3_310_){
_start:
{
switch(lean_obj_tag(v_x_305_))
{
case 3:
{
lean_dec(v_h__2_309_);
if (lean_obj_tag(v_x_306_) == 3)
{
lean_object* v_a_311_; lean_object* v_a_312_; lean_object* v_a_313_; lean_object* v_a_314_; lean_object* v___x_315_; 
lean_dec(v_h__3_310_);
v_a_311_ = lean_ctor_get(v_x_305_, 0);
lean_inc(v_a_311_);
v_a_312_ = lean_ctor_get(v_x_305_, 1);
lean_inc(v_a_312_);
lean_dec_ref_known(v_x_305_, 2);
v_a_313_ = lean_ctor_get(v_x_306_, 0);
lean_inc(v_a_313_);
v_a_314_ = lean_ctor_get(v_x_306_, 1);
lean_inc(v_a_314_);
lean_dec_ref_known(v_x_306_, 2);
v___x_315_ = lean_apply_5(v_h__1_308_, v_a_311_, v_a_312_, v_a_313_, v_a_314_, v_x_307_);
return v___x_315_;
}
else
{
lean_object* v___x_316_; 
lean_dec(v_h__1_308_);
v___x_316_ = lean_apply_5(v_h__3_310_, v_x_305_, v_x_306_, v_x_307_, lean_box(0), lean_box(0));
return v___x_316_;
}
}
case 4:
{
lean_dec(v_h__1_308_);
if (lean_obj_tag(v_x_306_) == 4)
{
lean_object* v_a_317_; lean_object* v_a_318_; lean_object* v_a_319_; lean_object* v_a_320_; lean_object* v___x_321_; 
lean_dec(v_h__3_310_);
v_a_317_ = lean_ctor_get(v_x_305_, 0);
lean_inc(v_a_317_);
v_a_318_ = lean_ctor_get(v_x_305_, 1);
lean_inc(v_a_318_);
lean_dec_ref_known(v_x_305_, 2);
v_a_319_ = lean_ctor_get(v_x_306_, 0);
lean_inc(v_a_319_);
v_a_320_ = lean_ctor_get(v_x_306_, 1);
lean_inc(v_a_320_);
lean_dec_ref_known(v_x_306_, 2);
v___x_321_ = lean_apply_5(v_h__2_309_, v_a_317_, v_a_318_, v_a_319_, v_a_320_, v_x_307_);
return v___x_321_;
}
else
{
lean_object* v___x_322_; 
lean_dec(v_h__2_309_);
v___x_322_ = lean_apply_5(v_h__3_310_, v_x_305_, v_x_306_, v_x_307_, lean_box(0), lean_box(0));
return v___x_322_;
}
}
default: 
{
lean_object* v___x_323_; 
lean_dec(v_h__2_309_);
lean_dec(v_h__1_308_);
v___x_323_ = lean_apply_5(v_h__3_310_, v_x_305_, v_x_306_, v_x_307_, lean_box(0), lean_box(0));
return v___x_323_;
}
}
}
}
LEAN_EXPORT uint8_t l_Obj_moveOKS(lean_object* v_p_324_, lean_object* v_q_325_, lean_object* v_cs_326_){
_start:
{
uint8_t v___x_327_; 
lean_inc(v_q_325_);
v___x_327_ = l_Bridge_raceFreeB(v_q_325_);
if (v___x_327_ == 0)
{
lean_dec(v_cs_326_);
lean_dec(v_q_325_);
lean_dec(v_p_324_);
return v___x_327_;
}
else
{
lean_object* v___x_328_; 
v___x_328_ = l_Obj_moveRecS(v_p_324_, v_q_325_, v_cs_326_);
if (lean_obj_tag(v___x_328_) == 0)
{
uint8_t v___x_329_; 
v___x_329_ = 0;
return v___x_329_;
}
else
{
lean_dec_ref_known(v___x_328_, 1);
return v___x_327_;
}
}
}
}
LEAN_EXPORT lean_object* l_Obj_moveOKS___boxed(lean_object* v_p_330_, lean_object* v_q_331_, lean_object* v_cs_332_){
_start:
{
uint8_t v_res_333_; lean_object* v_r_334_; 
v_res_333_ = l_Obj_moveOKS(v_p_330_, v_q_331_, v_cs_332_);
v_r_334_ = lean_box(v_res_333_);
return v_r_334_;
}
}
LEAN_EXPORT lean_object* l_Obj_Object_move(lean_object* v_o_335_, lean_object* v_q_336_, lean_object* v_cs_337_){
_start:
{
uint8_t v___x_338_; 
lean_inc(v_q_336_);
v___x_338_ = l_Obj_moveOKS(v_o_335_, v_q_336_, v_cs_337_);
if (v___x_338_ == 0)
{
lean_object* v___x_339_; 
lean_dec(v_q_336_);
v___x_339_ = lean_box(0);
return v___x_339_;
}
else
{
lean_object* v___x_340_; 
v___x_340_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_340_, 0, v_q_336_);
return v___x_340_;
}
}
}
LEAN_EXPORT lean_object* l_Obj_Hist_step(lean_object* v_h_341_, lean_object* v_q_342_, lean_object* v_cs_343_){
_start:
{
lean_object* v_past_344_; lean_object* v_now_345_; lean_object* v___x_347_; uint8_t v_isShared_348_; uint8_t v_isSharedCheck_364_; 
v_past_344_ = lean_ctor_get(v_h_341_, 0);
v_now_345_ = lean_ctor_get(v_h_341_, 1);
v_isSharedCheck_364_ = !lean_is_exclusive(v_h_341_);
if (v_isSharedCheck_364_ == 0)
{
lean_object* v_unused_365_; 
v_unused_365_ = lean_ctor_get(v_h_341_, 2);
lean_dec(v_unused_365_);
v___x_347_ = v_h_341_;
v_isShared_348_ = v_isSharedCheck_364_;
goto v_resetjp_346_;
}
else
{
lean_inc(v_now_345_);
lean_inc(v_past_344_);
lean_dec(v_h_341_);
v___x_347_ = lean_box(0);
v_isShared_348_ = v_isSharedCheck_364_;
goto v_resetjp_346_;
}
v_resetjp_346_:
{
lean_object* v___x_349_; 
lean_inc(v_now_345_);
v___x_349_ = l_Obj_Object_move(v_now_345_, v_q_342_, v_cs_343_);
if (lean_obj_tag(v___x_349_) == 0)
{
lean_object* v___x_350_; 
lean_del_object(v___x_347_);
lean_dec(v_now_345_);
lean_dec(v_past_344_);
v___x_350_ = lean_box(0);
return v___x_350_;
}
else
{
lean_object* v_val_351_; lean_object* v___x_353_; uint8_t v_isShared_354_; uint8_t v_isSharedCheck_363_; 
v_val_351_ = lean_ctor_get(v___x_349_, 0);
v_isSharedCheck_363_ = !lean_is_exclusive(v___x_349_);
if (v_isSharedCheck_363_ == 0)
{
v___x_353_ = v___x_349_;
v_isShared_354_ = v_isSharedCheck_363_;
goto v_resetjp_352_;
}
else
{
lean_inc(v_val_351_);
lean_dec(v___x_349_);
v___x_353_ = lean_box(0);
v_isShared_354_ = v_isSharedCheck_363_;
goto v_resetjp_352_;
}
v_resetjp_352_:
{
lean_object* v___x_355_; lean_object* v___x_356_; lean_object* v___x_358_; 
v___x_355_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_355_, 0, v_now_345_);
lean_ctor_set(v___x_355_, 1, v_past_344_);
v___x_356_ = lean_box(0);
if (v_isShared_348_ == 0)
{
lean_ctor_set(v___x_347_, 2, v___x_356_);
lean_ctor_set(v___x_347_, 1, v_val_351_);
lean_ctor_set(v___x_347_, 0, v___x_355_);
v___x_358_ = v___x_347_;
goto v_reusejp_357_;
}
else
{
lean_object* v_reuseFailAlloc_362_; 
v_reuseFailAlloc_362_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v_reuseFailAlloc_362_, 0, v___x_355_);
lean_ctor_set(v_reuseFailAlloc_362_, 1, v_val_351_);
lean_ctor_set(v_reuseFailAlloc_362_, 2, v___x_356_);
v___x_358_ = v_reuseFailAlloc_362_;
goto v_reusejp_357_;
}
v_reusejp_357_:
{
lean_object* v___x_360_; 
if (v_isShared_354_ == 0)
{
lean_ctor_set(v___x_353_, 0, v___x_358_);
v___x_360_ = v___x_353_;
goto v_reusejp_359_;
}
else
{
lean_object* v_reuseFailAlloc_361_; 
v_reuseFailAlloc_361_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_361_, 0, v___x_358_);
v___x_360_ = v_reuseFailAlloc_361_;
goto v_reusejp_359_;
}
v_reusejp_359_:
{
return v___x_360_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Obj_Hist_undo(lean_object* v_h_366_){
_start:
{
lean_object* v_past_367_; 
v_past_367_ = lean_ctor_get(v_h_366_, 0);
lean_inc(v_past_367_);
if (lean_obj_tag(v_past_367_) == 0)
{
return v_h_366_;
}
else
{
lean_object* v_now_368_; lean_object* v_future_369_; lean_object* v___x_371_; uint8_t v_isShared_372_; uint8_t v_isSharedCheck_385_; 
v_now_368_ = lean_ctor_get(v_h_366_, 1);
v_future_369_ = lean_ctor_get(v_h_366_, 2);
v_isSharedCheck_385_ = !lean_is_exclusive(v_h_366_);
if (v_isSharedCheck_385_ == 0)
{
lean_object* v_unused_386_; 
v_unused_386_ = lean_ctor_get(v_h_366_, 0);
lean_dec(v_unused_386_);
v___x_371_ = v_h_366_;
v_isShared_372_ = v_isSharedCheck_385_;
goto v_resetjp_370_;
}
else
{
lean_inc(v_future_369_);
lean_inc(v_now_368_);
lean_dec(v_h_366_);
v___x_371_ = lean_box(0);
v_isShared_372_ = v_isSharedCheck_385_;
goto v_resetjp_370_;
}
v_resetjp_370_:
{
lean_object* v_head_373_; lean_object* v_tail_374_; lean_object* v___x_376_; uint8_t v_isShared_377_; uint8_t v_isSharedCheck_384_; 
v_head_373_ = lean_ctor_get(v_past_367_, 0);
v_tail_374_ = lean_ctor_get(v_past_367_, 1);
v_isSharedCheck_384_ = !lean_is_exclusive(v_past_367_);
if (v_isSharedCheck_384_ == 0)
{
v___x_376_ = v_past_367_;
v_isShared_377_ = v_isSharedCheck_384_;
goto v_resetjp_375_;
}
else
{
lean_inc(v_tail_374_);
lean_inc(v_head_373_);
lean_dec(v_past_367_);
v___x_376_ = lean_box(0);
v_isShared_377_ = v_isSharedCheck_384_;
goto v_resetjp_375_;
}
v_resetjp_375_:
{
lean_object* v___x_379_; 
if (v_isShared_377_ == 0)
{
lean_ctor_set(v___x_376_, 1, v_future_369_);
lean_ctor_set(v___x_376_, 0, v_now_368_);
v___x_379_ = v___x_376_;
goto v_reusejp_378_;
}
else
{
lean_object* v_reuseFailAlloc_383_; 
v_reuseFailAlloc_383_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_383_, 0, v_now_368_);
lean_ctor_set(v_reuseFailAlloc_383_, 1, v_future_369_);
v___x_379_ = v_reuseFailAlloc_383_;
goto v_reusejp_378_;
}
v_reusejp_378_:
{
lean_object* v___x_381_; 
if (v_isShared_372_ == 0)
{
lean_ctor_set(v___x_371_, 2, v___x_379_);
lean_ctor_set(v___x_371_, 1, v_head_373_);
lean_ctor_set(v___x_371_, 0, v_tail_374_);
v___x_381_ = v___x_371_;
goto v_reusejp_380_;
}
else
{
lean_object* v_reuseFailAlloc_382_; 
v_reuseFailAlloc_382_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v_reuseFailAlloc_382_, 0, v_tail_374_);
lean_ctor_set(v_reuseFailAlloc_382_, 1, v_head_373_);
lean_ctor_set(v_reuseFailAlloc_382_, 2, v___x_379_);
v___x_381_ = v_reuseFailAlloc_382_;
goto v_reusejp_380_;
}
v_reusejp_380_:
{
return v___x_381_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Obj_Hist_redo(lean_object* v_h_387_){
_start:
{
lean_object* v_future_388_; 
v_future_388_ = lean_ctor_get(v_h_387_, 2);
lean_inc(v_future_388_);
if (lean_obj_tag(v_future_388_) == 0)
{
return v_h_387_;
}
else
{
lean_object* v_past_389_; lean_object* v_now_390_; lean_object* v___x_392_; uint8_t v_isShared_393_; uint8_t v_isSharedCheck_406_; 
v_past_389_ = lean_ctor_get(v_h_387_, 0);
v_now_390_ = lean_ctor_get(v_h_387_, 1);
v_isSharedCheck_406_ = !lean_is_exclusive(v_h_387_);
if (v_isSharedCheck_406_ == 0)
{
lean_object* v_unused_407_; 
v_unused_407_ = lean_ctor_get(v_h_387_, 2);
lean_dec(v_unused_407_);
v___x_392_ = v_h_387_;
v_isShared_393_ = v_isSharedCheck_406_;
goto v_resetjp_391_;
}
else
{
lean_inc(v_now_390_);
lean_inc(v_past_389_);
lean_dec(v_h_387_);
v___x_392_ = lean_box(0);
v_isShared_393_ = v_isSharedCheck_406_;
goto v_resetjp_391_;
}
v_resetjp_391_:
{
lean_object* v_head_394_; lean_object* v_tail_395_; lean_object* v___x_397_; uint8_t v_isShared_398_; uint8_t v_isSharedCheck_405_; 
v_head_394_ = lean_ctor_get(v_future_388_, 0);
v_tail_395_ = lean_ctor_get(v_future_388_, 1);
v_isSharedCheck_405_ = !lean_is_exclusive(v_future_388_);
if (v_isSharedCheck_405_ == 0)
{
v___x_397_ = v_future_388_;
v_isShared_398_ = v_isSharedCheck_405_;
goto v_resetjp_396_;
}
else
{
lean_inc(v_tail_395_);
lean_inc(v_head_394_);
lean_dec(v_future_388_);
v___x_397_ = lean_box(0);
v_isShared_398_ = v_isSharedCheck_405_;
goto v_resetjp_396_;
}
v_resetjp_396_:
{
lean_object* v___x_400_; 
if (v_isShared_398_ == 0)
{
lean_ctor_set(v___x_397_, 1, v_past_389_);
lean_ctor_set(v___x_397_, 0, v_now_390_);
v___x_400_ = v___x_397_;
goto v_reusejp_399_;
}
else
{
lean_object* v_reuseFailAlloc_404_; 
v_reuseFailAlloc_404_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_404_, 0, v_now_390_);
lean_ctor_set(v_reuseFailAlloc_404_, 1, v_past_389_);
v___x_400_ = v_reuseFailAlloc_404_;
goto v_reusejp_399_;
}
v_reusejp_399_:
{
lean_object* v___x_402_; 
if (v_isShared_393_ == 0)
{
lean_ctor_set(v___x_392_, 2, v_tail_395_);
lean_ctor_set(v___x_392_, 1, v_head_394_);
lean_ctor_set(v___x_392_, 0, v___x_400_);
v___x_402_ = v___x_392_;
goto v_reusejp_401_;
}
else
{
lean_object* v_reuseFailAlloc_403_; 
v_reuseFailAlloc_403_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v_reuseFailAlloc_403_, 0, v___x_400_);
lean_ctor_set(v_reuseFailAlloc_403_, 1, v_head_394_);
lean_ctor_set(v_reuseFailAlloc_403_, 2, v_tail_395_);
v___x_402_ = v_reuseFailAlloc_403_;
goto v_reusejp_401_;
}
v_reusejp_401_:
{
return v___x_402_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorIdx___impl(lean_object* v_x_408_){
_start:
{
lean_object* v___x_409_; 
v___x_409_ = lean_obj_tag_nat(v_x_408_);
return v___x_409_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorIdx___impl___boxed(lean_object* v_x_410_){
_start:
{
lean_object* v_res_411_; 
v_res_411_ = l_Obj_Verdict_ctorIdx___impl(v_x_410_);
lean_dec(v_x_410_);
return v_res_411_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorElim___redArg(lean_object* v_t_412_, lean_object* v_k_413_){
_start:
{
if (lean_obj_tag(v_t_412_) == 0)
{
lean_object* v_o_414_; lean_object* v___x_415_; 
v_o_414_ = lean_ctor_get(v_t_412_, 0);
lean_inc(v_o_414_);
lean_dec_ref_known(v_t_412_, 1);
v___x_415_ = lean_apply_1(v_k_413_, v_o_414_);
return v___x_415_;
}
else
{
lean_dec(v_t_412_);
return v_k_413_;
}
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorElim(lean_object* v_motive_416_, lean_object* v_ctorIdx_417_, lean_object* v_t_418_, lean_object* v_h_419_, lean_object* v_k_420_){
_start:
{
lean_object* v___x_421_; 
v___x_421_ = l_Obj_Verdict_ctorElim___redArg(v_t_418_, v_k_420_);
return v___x_421_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_ctorElim___boxed(lean_object* v_motive_422_, lean_object* v_ctorIdx_423_, lean_object* v_t_424_, lean_object* v_h_425_, lean_object* v_k_426_){
_start:
{
lean_object* v_res_427_; 
v_res_427_ = l_Obj_Verdict_ctorElim(v_motive_422_, v_ctorIdx_423_, v_t_424_, v_h_425_, v_k_426_);
lean_dec(v_ctorIdx_423_);
return v_res_427_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_built_elim___redArg(lean_object* v_t_428_, lean_object* v_built_429_){
_start:
{
lean_object* v___x_430_; 
v___x_430_ = l_Obj_Verdict_ctorElim___redArg(v_t_428_, v_built_429_);
return v___x_430_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_built_elim(lean_object* v_motive_431_, lean_object* v_t_432_, lean_object* v_h_433_, lean_object* v_built_434_){
_start:
{
lean_object* v___x_435_; 
v___x_435_ = l_Obj_Verdict_ctorElim___redArg(v_t_432_, v_built_434_);
return v___x_435_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_noProposal_elim___redArg(lean_object* v_t_436_, lean_object* v_noProposal_437_){
_start:
{
lean_object* v___x_438_; 
v___x_438_ = l_Obj_Verdict_ctorElim___redArg(v_t_436_, v_noProposal_437_);
return v___x_438_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_noProposal_elim(lean_object* v_motive_439_, lean_object* v_t_440_, lean_object* v_h_441_, lean_object* v_noProposal_442_){
_start:
{
lean_object* v___x_443_; 
v___x_443_ = l_Obj_Verdict_ctorElim___redArg(v_t_440_, v_noProposal_442_);
return v___x_443_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_outOfFuel_elim___redArg(lean_object* v_t_444_, lean_object* v_outOfFuel_445_){
_start:
{
lean_object* v___x_446_; 
v___x_446_ = l_Obj_Verdict_ctorElim___redArg(v_t_444_, v_outOfFuel_445_);
return v___x_446_;
}
}
LEAN_EXPORT lean_object* l_Obj_Verdict_outOfFuel_elim(lean_object* v_motive_447_, lean_object* v_t_448_, lean_object* v_h_449_, lean_object* v_outOfFuel_450_){
_start:
{
lean_object* v___x_451_; 
v___x_451_ = l_Obj_Verdict_ctorElim___redArg(v_t_448_, v_outOfFuel_450_);
return v___x_451_;
}
}
LEAN_EXPORT lean_object* l_Obj_search(lean_object* v_prop_452_, lean_object* v_goal_453_, lean_object* v_x_454_, lean_object* v_x_455_){
_start:
{
lean_object* v_zero_456_; uint8_t v_isZero_457_; 
v_zero_456_ = lean_unsigned_to_nat(0u);
v_isZero_457_ = lean_nat_dec_eq(v_x_454_, v_zero_456_);
if (v_isZero_457_ == 1)
{
lean_object* v___x_458_; uint8_t v___x_459_; 
lean_dec(v_x_454_);
lean_dec_ref(v_prop_452_);
lean_inc(v_x_455_);
v___x_458_ = lean_apply_1(v_goal_453_, v_x_455_);
v___x_459_ = lean_unbox(v___x_458_);
if (v___x_459_ == 0)
{
lean_object* v___x_460_; 
lean_dec(v_x_455_);
v___x_460_ = lean_box(2);
return v___x_460_;
}
else
{
lean_object* v___x_461_; 
v___x_461_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_461_, 0, v_x_455_);
return v___x_461_;
}
}
else
{
lean_object* v___x_462_; uint8_t v___x_463_; 
lean_inc_ref(v_goal_453_);
lean_inc(v_x_455_);
v___x_462_ = lean_apply_1(v_goal_453_, v_x_455_);
v___x_463_ = lean_unbox(v___x_462_);
if (v___x_463_ == 0)
{
lean_object* v_one_464_; lean_object* v_n_465_; lean_object* v___x_466_; 
v_one_464_ = lean_unsigned_to_nat(1u);
v_n_465_ = lean_nat_sub(v_x_454_, v_one_464_);
lean_dec(v_x_454_);
lean_inc_ref(v_prop_452_);
lean_inc(v_n_465_);
lean_inc(v_x_455_);
v___x_466_ = lean_apply_2(v_prop_452_, v_x_455_, v_n_465_);
if (lean_obj_tag(v___x_466_) == 0)
{
lean_object* v___x_467_; 
lean_dec(v_n_465_);
lean_dec(v_x_455_);
lean_dec_ref(v_goal_453_);
lean_dec_ref(v_prop_452_);
v___x_467_ = lean_box(1);
return v___x_467_;
}
else
{
lean_object* v_val_468_; lean_object* v_fst_469_; lean_object* v_snd_470_; lean_object* v___x_471_; 
v_val_468_ = lean_ctor_get(v___x_466_, 0);
lean_inc(v_val_468_);
lean_dec_ref_known(v___x_466_, 1);
v_fst_469_ = lean_ctor_get(v_val_468_, 0);
lean_inc(v_fst_469_);
v_snd_470_ = lean_ctor_get(v_val_468_, 1);
lean_inc(v_snd_470_);
lean_dec(v_val_468_);
lean_inc(v_x_455_);
v___x_471_ = l_Obj_Object_move(v_x_455_, v_fst_469_, v_snd_470_);
if (lean_obj_tag(v___x_471_) == 0)
{
v_x_454_ = v_n_465_;
goto _start;
}
else
{
lean_object* v_val_473_; 
lean_dec(v_x_455_);
v_val_473_ = lean_ctor_get(v___x_471_, 0);
lean_inc(v_val_473_);
lean_dec_ref_known(v___x_471_, 1);
v_x_454_ = v_n_465_;
v_x_455_ = v_val_473_;
goto _start;
}
}
}
else
{
lean_object* v___x_475_; 
lean_dec(v_x_454_);
lean_dec_ref(v_goal_453_);
lean_dec_ref(v_prop_452_);
v___x_475_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_475_, 0, v_x_455_);
return v___x_475_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_search_match__1_splitter___redArg(lean_object* v_x_476_, lean_object* v_h__1_477_, lean_object* v_h__2_478_){
_start:
{
if (lean_obj_tag(v_x_476_) == 0)
{
lean_object* v___x_479_; lean_object* v___x_480_; 
lean_dec(v_h__2_478_);
v___x_479_ = lean_box(0);
v___x_480_ = lean_apply_1(v_h__1_477_, v___x_479_);
return v___x_480_;
}
else
{
lean_object* v_val_481_; lean_object* v_fst_482_; lean_object* v_snd_483_; lean_object* v___x_484_; 
lean_dec(v_h__1_477_);
v_val_481_ = lean_ctor_get(v_x_476_, 0);
lean_inc(v_val_481_);
lean_dec_ref_known(v_x_476_, 1);
v_fst_482_ = lean_ctor_get(v_val_481_, 0);
lean_inc(v_fst_482_);
v_snd_483_ = lean_ctor_get(v_val_481_, 1);
lean_inc(v_snd_483_);
lean_dec(v_val_481_);
v___x_484_ = lean_apply_2(v_h__2_478_, v_fst_482_, v_snd_483_);
return v___x_484_;
}
}
}
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_search_match__1_splitter(lean_object* v_motive_485_, lean_object* v_x_486_, lean_object* v_h__1_487_, lean_object* v_h__2_488_){
_start:
{
if (lean_obj_tag(v_x_486_) == 0)
{
lean_object* v___x_489_; lean_object* v___x_490_; 
lean_dec(v_h__2_488_);
v___x_489_ = lean_box(0);
v___x_490_ = lean_apply_1(v_h__1_487_, v___x_489_);
return v___x_490_;
}
else
{
lean_object* v_val_491_; lean_object* v_fst_492_; lean_object* v_snd_493_; lean_object* v___x_494_; 
lean_dec(v_h__1_487_);
v_val_491_ = lean_ctor_get(v_x_486_, 0);
lean_inc(v_val_491_);
lean_dec_ref_known(v_x_486_, 1);
v_fst_492_ = lean_ctor_get(v_val_491_, 0);
lean_inc(v_fst_492_);
v_snd_493_ = lean_ctor_get(v_val_491_, 1);
lean_inc(v_snd_493_);
lean_dec(v_val_491_);
v___x_494_ = lean_apply_2(v_h__2_488_, v_fst_492_, v_snd_493_);
return v___x_494_;
}
}
}
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_Hist_step_match__1_splitter___redArg(lean_object* v_x_495_, lean_object* v_h__1_496_, lean_object* v_h__2_497_){
_start:
{
if (lean_obj_tag(v_x_495_) == 0)
{
lean_object* v___x_498_; lean_object* v___x_499_; 
lean_dec(v_h__2_497_);
v___x_498_ = lean_box(0);
v___x_499_ = lean_apply_1(v_h__1_496_, v___x_498_);
return v___x_499_;
}
else
{
lean_object* v_val_500_; lean_object* v___x_501_; 
lean_dec(v_h__1_496_);
v_val_500_ = lean_ctor_get(v_x_495_, 0);
lean_inc(v_val_500_);
lean_dec_ref_known(v_x_495_, 1);
v___x_501_ = lean_apply_1(v_h__2_497_, v_val_500_);
return v___x_501_;
}
}
}
LEAN_EXPORT lean_object* l___private_Obj_0__Obj_Hist_step_match__1_splitter(lean_object* v_motive_502_, lean_object* v_x_503_, lean_object* v_h__1_504_, lean_object* v_h__2_505_){
_start:
{
if (lean_obj_tag(v_x_503_) == 0)
{
lean_object* v___x_506_; lean_object* v___x_507_; 
lean_dec(v_h__2_505_);
v___x_506_ = lean_box(0);
v___x_507_ = lean_apply_1(v_h__1_504_, v___x_506_);
return v___x_507_;
}
else
{
lean_object* v_val_508_; lean_object* v___x_509_; 
lean_dec(v_h__1_504_);
v_val_508_ = lean_ctor_get(v_x_503_, 0);
lean_inc(v_val_508_);
lean_dec_ref_known(v_x_503_, 1);
v___x_509_ = lean_apply_1(v_h__2_505_, v_val_508_);
return v___x_509_;
}
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Bridge(uint8_t builtin);
lean_object* initialize_Outside(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Obj(uint8_t builtin) {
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
res = initialize_Bridge(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Outside(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_Obj_maxWish = _init_l_Obj_maxWish();
lean_mark_persistent(l_Obj_maxWish);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
