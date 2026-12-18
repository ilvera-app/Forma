// Lean compiler output
// Module: WorldModel2
// Imports: public import Init public meta import Init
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
lean_object* lean_nat_mod(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
LEAN_EXPORT lean_object* l_World2_upd(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_upd___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_cell_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_cell_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_lit_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_lit_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_add_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_add_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_mul_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_mul_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_lt_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Ex_lt_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_ev(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_rdE(lean_object*);
LEAN_EXPORT lean_object* l_World2_rdE___boxed(lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_skip_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_skip_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_assign_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_assign_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_store_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_store_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_seq_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_seq_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_par_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_par_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_ite_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_Cmd_ite_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_wr(lean_object*);
LEAN_EXPORT lean_object* l_World2_rd(lean_object*);
LEAN_EXPORT lean_object* l_World2_rd___boxed(lean_object*);
LEAN_EXPORT lean_object* l_World2_den(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World2_size(lean_object*);
LEAN_EXPORT lean_object* l_World2_size___boxed(lean_object*);
static const lean_ctor_object l_World2_incr___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_World2_incr___closed__0 = (const lean_object*)&l_World2_incr___closed__0_value;
static const lean_ctor_object l_World2_incr___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_World2_incr___closed__1 = (const lean_object*)&l_World2_incr___closed__1_value;
static const lean_ctor_object l_World2_incr___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 2}, .m_objs = {((lean_object*)&l_World2_incr___closed__0_value),((lean_object*)&l_World2_incr___closed__1_value)}};
static const lean_object* l_World2_incr___closed__2 = (const lean_object*)&l_World2_incr___closed__2_value;
static const lean_ctor_object l_World2_incr___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)&l_World2_incr___closed__2_value)}};
static const lean_object* l_World2_incr___closed__3 = (const lean_object*)&l_World2_incr___closed__3_value;
LEAN_EXPORT const lean_object* l_World2_incr = (const lean_object*)&l_World2_incr___closed__3_value;
static const lean_ctor_object l_World2_racy___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 4}, .m_objs = {((lean_object*)&l_World2_incr___closed__3_value),((lean_object*)&l_World2_incr___closed__3_value)}};
static const lean_object* l_World2_racy___closed__0 = (const lean_object*)&l_World2_racy___closed__0_value;
LEAN_EXPORT const lean_object* l_World2_racy = (const lean_object*)&l_World2_racy___closed__0_value;
LEAN_EXPORT lean_object* l_World2_s0___redArg();
LEAN_EXPORT lean_object* l_World2_s0___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_World2_s0(lean_object*);
LEAN_EXPORT lean_object* l_World2_s0___boxed(lean_object*);
static const lean_ctor_object l_World2_rw1___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)&l_World2_incr___closed__1_value)}};
static const lean_object* l_World2_rw1___closed__0 = (const lean_object*)&l_World2_rw1___closed__0_value;
static const lean_ctor_object l_World2_rw1___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)&l_World2_incr___closed__0_value)}};
static const lean_object* l_World2_rw1___closed__1 = (const lean_object*)&l_World2_rw1___closed__1_value;
static const lean_ctor_object l_World2_rw1___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 4}, .m_objs = {((lean_object*)&l_World2_rw1___closed__0_value),((lean_object*)&l_World2_rw1___closed__1_value)}};
static const lean_object* l_World2_rw1___closed__2 = (const lean_object*)&l_World2_rw1___closed__2_value;
LEAN_EXPORT const lean_object* l_World2_rw1 = (const lean_object*)&l_World2_rw1___closed__2_value;
static const lean_ctor_object l_World2_rw2___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 4}, .m_objs = {((lean_object*)&l_World2_rw1___closed__1_value),((lean_object*)&l_World2_rw1___closed__0_value)}};
static const lean_object* l_World2_rw2___closed__0 = (const lean_object*)&l_World2_rw2___closed__0_value;
LEAN_EXPORT const lean_object* l_World2_rw2 = (const lean_object*)&l_World2_rw2___closed__0_value;
static const lean_ctor_object l_World2_safeProg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)&l_World2_incr___closed__2_value)}};
static const lean_object* l_World2_safeProg___closed__0 = (const lean_object*)&l_World2_safeProg___closed__0_value;
static const lean_ctor_object l_World2_safeProg___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_World2_safeProg___closed__1 = (const lean_object*)&l_World2_safeProg___closed__1_value;
static const lean_ctor_object l_World2_safeProg___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 3}, .m_objs = {((lean_object*)&l_World2_incr___closed__0_value),((lean_object*)&l_World2_safeProg___closed__1_value)}};
static const lean_object* l_World2_safeProg___closed__2 = (const lean_object*)&l_World2_safeProg___closed__2_value;
static const lean_ctor_object l_World2_safeProg___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_World2_safeProg___closed__2_value)}};
static const lean_object* l_World2_safeProg___closed__3 = (const lean_object*)&l_World2_safeProg___closed__3_value;
static const lean_ctor_object l_World2_safeProg___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 4}, .m_objs = {((lean_object*)&l_World2_safeProg___closed__0_value),((lean_object*)&l_World2_safeProg___closed__3_value)}};
static const lean_object* l_World2_safeProg___closed__4 = (const lean_object*)&l_World2_safeProg___closed__4_value;
LEAN_EXPORT const lean_object* l_World2_safeProg = (const lean_object*)&l_World2_safeProg___closed__4_value;
LEAN_EXPORT lean_object* l_World2_upd(lean_object* v_s_1_, lean_object* v_c_2_, lean_object* v_v_3_, lean_object* v_k_4_){
_start:
{
uint8_t v___x_5_; 
v___x_5_ = lean_nat_dec_eq(v_k_4_, v_c_2_);
if (v___x_5_ == 0)
{
lean_object* v___x_6_; 
v___x_6_ = lean_apply_1(v_s_1_, v_k_4_);
return v___x_6_;
}
else
{
lean_dec(v_k_4_);
lean_dec_ref(v_s_1_);
lean_inc(v_v_3_);
return v_v_3_;
}
}
}
LEAN_EXPORT lean_object* l_World2_upd___boxed(lean_object* v_s_7_, lean_object* v_c_8_, lean_object* v_v_9_, lean_object* v_k_10_){
_start:
{
lean_object* v_res_11_; 
v_res_11_ = l_World2_upd(v_s_7_, v_c_8_, v_v_9_, v_k_10_);
lean_dec(v_v_9_);
lean_dec(v_c_8_);
return v_res_11_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_ctorIdx___impl(lean_object* v_x_12_){
_start:
{
lean_object* v___x_13_; 
v___x_13_ = lean_obj_tag_nat(v_x_12_);
return v___x_13_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_ctorIdx___impl___boxed(lean_object* v_x_14_){
_start:
{
lean_object* v_res_15_; 
v_res_15_ = l_World2_Ex_ctorIdx___impl(v_x_14_);
lean_dec_ref(v_x_14_);
return v_res_15_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_ctorElim___redArg(lean_object* v_t_16_, lean_object* v_k_17_){
_start:
{
switch(lean_obj_tag(v_t_16_))
{
case 0:
{
lean_object* v_a_18_; lean_object* v___x_19_; 
v_a_18_ = lean_ctor_get(v_t_16_, 0);
lean_inc(v_a_18_);
lean_dec_ref_known(v_t_16_, 1);
v___x_19_ = lean_apply_1(v_k_17_, v_a_18_);
return v___x_19_;
}
case 1:
{
lean_object* v_a_20_; lean_object* v___x_21_; 
v_a_20_ = lean_ctor_get(v_t_16_, 0);
lean_inc(v_a_20_);
lean_dec_ref_known(v_t_16_, 1);
v___x_21_ = lean_apply_1(v_k_17_, v_a_20_);
return v___x_21_;
}
default: 
{
lean_object* v_a_22_; lean_object* v_a_23_; lean_object* v___x_24_; 
v_a_22_ = lean_ctor_get(v_t_16_, 0);
lean_inc_ref(v_a_22_);
v_a_23_ = lean_ctor_get(v_t_16_, 1);
lean_inc_ref(v_a_23_);
lean_dec_ref(v_t_16_);
v___x_24_ = lean_apply_2(v_k_17_, v_a_22_, v_a_23_);
return v___x_24_;
}
}
}
}
LEAN_EXPORT lean_object* l_World2_Ex_ctorElim(lean_object* v_motive_25_, lean_object* v_ctorIdx_26_, lean_object* v_t_27_, lean_object* v_h_28_, lean_object* v_k_29_){
_start:
{
lean_object* v___x_30_; 
v___x_30_ = l_World2_Ex_ctorElim___redArg(v_t_27_, v_k_29_);
return v___x_30_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_ctorElim___boxed(lean_object* v_motive_31_, lean_object* v_ctorIdx_32_, lean_object* v_t_33_, lean_object* v_h_34_, lean_object* v_k_35_){
_start:
{
lean_object* v_res_36_; 
v_res_36_ = l_World2_Ex_ctorElim(v_motive_31_, v_ctorIdx_32_, v_t_33_, v_h_34_, v_k_35_);
lean_dec(v_ctorIdx_32_);
return v_res_36_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_cell_elim___redArg(lean_object* v_t_37_, lean_object* v_cell_38_){
_start:
{
lean_object* v___x_39_; 
v___x_39_ = l_World2_Ex_ctorElim___redArg(v_t_37_, v_cell_38_);
return v___x_39_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_cell_elim(lean_object* v_motive_40_, lean_object* v_t_41_, lean_object* v_h_42_, lean_object* v_cell_43_){
_start:
{
lean_object* v___x_44_; 
v___x_44_ = l_World2_Ex_ctorElim___redArg(v_t_41_, v_cell_43_);
return v___x_44_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_lit_elim___redArg(lean_object* v_t_45_, lean_object* v_lit_46_){
_start:
{
lean_object* v___x_47_; 
v___x_47_ = l_World2_Ex_ctorElim___redArg(v_t_45_, v_lit_46_);
return v___x_47_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_lit_elim(lean_object* v_motive_48_, lean_object* v_t_49_, lean_object* v_h_50_, lean_object* v_lit_51_){
_start:
{
lean_object* v___x_52_; 
v___x_52_ = l_World2_Ex_ctorElim___redArg(v_t_49_, v_lit_51_);
return v___x_52_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_add_elim___redArg(lean_object* v_t_53_, lean_object* v_add_54_){
_start:
{
lean_object* v___x_55_; 
v___x_55_ = l_World2_Ex_ctorElim___redArg(v_t_53_, v_add_54_);
return v___x_55_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_add_elim(lean_object* v_motive_56_, lean_object* v_t_57_, lean_object* v_h_58_, lean_object* v_add_59_){
_start:
{
lean_object* v___x_60_; 
v___x_60_ = l_World2_Ex_ctorElim___redArg(v_t_57_, v_add_59_);
return v___x_60_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_mul_elim___redArg(lean_object* v_t_61_, lean_object* v_mul_62_){
_start:
{
lean_object* v___x_63_; 
v___x_63_ = l_World2_Ex_ctorElim___redArg(v_t_61_, v_mul_62_);
return v___x_63_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_mul_elim(lean_object* v_motive_64_, lean_object* v_t_65_, lean_object* v_h_66_, lean_object* v_mul_67_){
_start:
{
lean_object* v___x_68_; 
v___x_68_ = l_World2_Ex_ctorElim___redArg(v_t_65_, v_mul_67_);
return v___x_68_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_lt_elim___redArg(lean_object* v_t_69_, lean_object* v_lt_70_){
_start:
{
lean_object* v___x_71_; 
v___x_71_ = l_World2_Ex_ctorElim___redArg(v_t_69_, v_lt_70_);
return v___x_71_;
}
}
LEAN_EXPORT lean_object* l_World2_Ex_lt_elim(lean_object* v_motive_72_, lean_object* v_t_73_, lean_object* v_h_74_, lean_object* v_lt_75_){
_start:
{
lean_object* v___x_76_; 
v___x_76_ = l_World2_Ex_ctorElim___redArg(v_t_73_, v_lt_75_);
return v___x_76_;
}
}
LEAN_EXPORT lean_object* l_World2_ev(lean_object* v_x_77_, lean_object* v_x_78_){
_start:
{
switch(lean_obj_tag(v_x_77_))
{
case 0:
{
lean_object* v_a_79_; lean_object* v___x_80_; 
v_a_79_ = lean_ctor_get(v_x_77_, 0);
lean_inc(v_a_79_);
lean_dec_ref_known(v_x_77_, 1);
v___x_80_ = lean_apply_1(v_x_78_, v_a_79_);
return v___x_80_;
}
case 1:
{
lean_object* v_a_81_; lean_object* v___x_82_; lean_object* v___x_83_; 
lean_dec_ref(v_x_78_);
v_a_81_ = lean_ctor_get(v_x_77_, 0);
lean_inc(v_a_81_);
lean_dec_ref_known(v_x_77_, 1);
v___x_82_ = lean_unsigned_to_nat(256u);
v___x_83_ = lean_nat_mod(v_a_81_, v___x_82_);
lean_dec(v_a_81_);
return v___x_83_;
}
case 2:
{
lean_object* v_a_84_; lean_object* v_a_85_; lean_object* v___x_86_; lean_object* v___x_87_; lean_object* v___x_88_; lean_object* v___x_89_; lean_object* v___x_90_; 
v_a_84_ = lean_ctor_get(v_x_77_, 0);
lean_inc_ref(v_a_84_);
v_a_85_ = lean_ctor_get(v_x_77_, 1);
lean_inc_ref(v_a_85_);
lean_dec_ref_known(v_x_77_, 2);
lean_inc_ref(v_x_78_);
v___x_86_ = l_World2_ev(v_a_84_, v_x_78_);
v___x_87_ = l_World2_ev(v_a_85_, v_x_78_);
v___x_88_ = lean_nat_add(v___x_86_, v___x_87_);
lean_dec(v___x_87_);
lean_dec(v___x_86_);
v___x_89_ = lean_unsigned_to_nat(256u);
v___x_90_ = lean_nat_mod(v___x_88_, v___x_89_);
lean_dec(v___x_88_);
return v___x_90_;
}
case 3:
{
lean_object* v_a_91_; lean_object* v_a_92_; lean_object* v___x_93_; lean_object* v___x_94_; lean_object* v___x_95_; lean_object* v___x_96_; lean_object* v___x_97_; 
v_a_91_ = lean_ctor_get(v_x_77_, 0);
lean_inc_ref(v_a_91_);
v_a_92_ = lean_ctor_get(v_x_77_, 1);
lean_inc_ref(v_a_92_);
lean_dec_ref_known(v_x_77_, 2);
lean_inc_ref(v_x_78_);
v___x_93_ = l_World2_ev(v_a_91_, v_x_78_);
v___x_94_ = l_World2_ev(v_a_92_, v_x_78_);
v___x_95_ = lean_nat_mul(v___x_93_, v___x_94_);
lean_dec(v___x_94_);
lean_dec(v___x_93_);
v___x_96_ = lean_unsigned_to_nat(256u);
v___x_97_ = lean_nat_mod(v___x_95_, v___x_96_);
lean_dec(v___x_95_);
return v___x_97_;
}
default: 
{
lean_object* v_a_98_; lean_object* v_a_99_; lean_object* v___x_100_; lean_object* v___x_101_; uint8_t v___x_102_; 
v_a_98_ = lean_ctor_get(v_x_77_, 0);
lean_inc_ref(v_a_98_);
v_a_99_ = lean_ctor_get(v_x_77_, 1);
lean_inc_ref(v_a_99_);
lean_dec_ref_known(v_x_77_, 2);
lean_inc_ref(v_x_78_);
v___x_100_ = l_World2_ev(v_a_98_, v_x_78_);
v___x_101_ = l_World2_ev(v_a_99_, v_x_78_);
v___x_102_ = lean_nat_dec_lt(v___x_100_, v___x_101_);
lean_dec(v___x_101_);
lean_dec(v___x_100_);
if (v___x_102_ == 0)
{
lean_object* v___x_103_; 
v___x_103_ = lean_unsigned_to_nat(0u);
return v___x_103_;
}
else
{
lean_object* v___x_104_; 
v___x_104_ = lean_unsigned_to_nat(1u);
return v___x_104_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_World2_rdE(lean_object* v_x_105_){
_start:
{
lean_object* v_a_107_; lean_object* v_b_108_; 
switch(lean_obj_tag(v_x_105_))
{
case 0:
{
lean_object* v_a_112_; lean_object* v___x_113_; lean_object* v___x_114_; 
v_a_112_ = lean_ctor_get(v_x_105_, 0);
v___x_113_ = lean_box(0);
lean_inc(v_a_112_);
v___x_114_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_114_, 0, v_a_112_);
lean_ctor_set(v___x_114_, 1, v___x_113_);
return v___x_114_;
}
case 1:
{
lean_object* v___x_115_; 
v___x_115_ = lean_box(0);
return v___x_115_;
}
default: 
{
lean_object* v_a_116_; lean_object* v_a_117_; 
v_a_116_ = lean_ctor_get(v_x_105_, 0);
v_a_117_ = lean_ctor_get(v_x_105_, 1);
v_a_107_ = v_a_116_;
v_b_108_ = v_a_117_;
goto v___jp_106_;
}
}
v___jp_106_:
{
lean_object* v___x_109_; lean_object* v___x_110_; lean_object* v___x_111_; 
v___x_109_ = l_World2_rdE(v_a_107_);
v___x_110_ = l_World2_rdE(v_b_108_);
v___x_111_ = l_List_appendTR___redArg(v___x_109_, v___x_110_);
return v___x_111_;
}
}
}
LEAN_EXPORT lean_object* l_World2_rdE___boxed(lean_object* v_x_118_){
_start:
{
lean_object* v_res_119_; 
v_res_119_ = l_World2_rdE(v_x_118_);
lean_dec_ref(v_x_118_);
return v_res_119_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_ctorIdx___impl(lean_object* v_x_120_){
_start:
{
lean_object* v___x_121_; 
v___x_121_ = lean_obj_tag_nat(v_x_120_);
return v___x_121_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_ctorIdx___impl___boxed(lean_object* v_x_122_){
_start:
{
lean_object* v_res_123_; 
v_res_123_ = l_World2_Cmd_ctorIdx___impl(v_x_122_);
lean_dec(v_x_122_);
return v_res_123_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_ctorElim___redArg(lean_object* v_t_124_, lean_object* v_k_125_){
_start:
{
switch(lean_obj_tag(v_t_124_))
{
case 0:
{
return v_k_125_;
}
case 1:
{
lean_object* v_a_126_; lean_object* v_a_127_; lean_object* v___x_128_; 
v_a_126_ = lean_ctor_get(v_t_124_, 0);
lean_inc(v_a_126_);
v_a_127_ = lean_ctor_get(v_t_124_, 1);
lean_inc_ref(v_a_127_);
lean_dec_ref_known(v_t_124_, 2);
v___x_128_ = lean_apply_2(v_k_125_, v_a_126_, v_a_127_);
return v___x_128_;
}
case 5:
{
lean_object* v_a_129_; lean_object* v_a_130_; lean_object* v_a_131_; lean_object* v___x_132_; 
v_a_129_ = lean_ctor_get(v_t_124_, 0);
lean_inc_ref(v_a_129_);
v_a_130_ = lean_ctor_get(v_t_124_, 1);
lean_inc(v_a_130_);
v_a_131_ = lean_ctor_get(v_t_124_, 2);
lean_inc(v_a_131_);
lean_dec_ref_known(v_t_124_, 3);
v___x_132_ = lean_apply_3(v_k_125_, v_a_129_, v_a_130_, v_a_131_);
return v___x_132_;
}
default: 
{
lean_object* v_a_133_; lean_object* v_a_134_; lean_object* v___x_135_; 
v_a_133_ = lean_ctor_get(v_t_124_, 0);
lean_inc(v_a_133_);
v_a_134_ = lean_ctor_get(v_t_124_, 1);
lean_inc(v_a_134_);
lean_dec(v_t_124_);
v___x_135_ = lean_apply_2(v_k_125_, v_a_133_, v_a_134_);
return v___x_135_;
}
}
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_ctorElim(lean_object* v_motive_136_, lean_object* v_ctorIdx_137_, lean_object* v_t_138_, lean_object* v_h_139_, lean_object* v_k_140_){
_start:
{
lean_object* v___x_141_; 
v___x_141_ = l_World2_Cmd_ctorElim___redArg(v_t_138_, v_k_140_);
return v___x_141_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_ctorElim___boxed(lean_object* v_motive_142_, lean_object* v_ctorIdx_143_, lean_object* v_t_144_, lean_object* v_h_145_, lean_object* v_k_146_){
_start:
{
lean_object* v_res_147_; 
v_res_147_ = l_World2_Cmd_ctorElim(v_motive_142_, v_ctorIdx_143_, v_t_144_, v_h_145_, v_k_146_);
lean_dec(v_ctorIdx_143_);
return v_res_147_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_skip_elim___redArg(lean_object* v_t_148_, lean_object* v_skip_149_){
_start:
{
lean_object* v___x_150_; 
v___x_150_ = l_World2_Cmd_ctorElim___redArg(v_t_148_, v_skip_149_);
return v___x_150_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_skip_elim(lean_object* v_motive_151_, lean_object* v_t_152_, lean_object* v_h_153_, lean_object* v_skip_154_){
_start:
{
lean_object* v___x_155_; 
v___x_155_ = l_World2_Cmd_ctorElim___redArg(v_t_152_, v_skip_154_);
return v___x_155_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_assign_elim___redArg(lean_object* v_t_156_, lean_object* v_assign_157_){
_start:
{
lean_object* v___x_158_; 
v___x_158_ = l_World2_Cmd_ctorElim___redArg(v_t_156_, v_assign_157_);
return v___x_158_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_assign_elim(lean_object* v_motive_159_, lean_object* v_t_160_, lean_object* v_h_161_, lean_object* v_assign_162_){
_start:
{
lean_object* v___x_163_; 
v___x_163_ = l_World2_Cmd_ctorElim___redArg(v_t_160_, v_assign_162_);
return v___x_163_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_store_elim___redArg(lean_object* v_t_164_, lean_object* v_store_165_){
_start:
{
lean_object* v___x_166_; 
v___x_166_ = l_World2_Cmd_ctorElim___redArg(v_t_164_, v_store_165_);
return v___x_166_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_store_elim(lean_object* v_motive_167_, lean_object* v_t_168_, lean_object* v_h_169_, lean_object* v_store_170_){
_start:
{
lean_object* v___x_171_; 
v___x_171_ = l_World2_Cmd_ctorElim___redArg(v_t_168_, v_store_170_);
return v___x_171_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_seq_elim___redArg(lean_object* v_t_172_, lean_object* v_seq_173_){
_start:
{
lean_object* v___x_174_; 
v___x_174_ = l_World2_Cmd_ctorElim___redArg(v_t_172_, v_seq_173_);
return v___x_174_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_seq_elim(lean_object* v_motive_175_, lean_object* v_t_176_, lean_object* v_h_177_, lean_object* v_seq_178_){
_start:
{
lean_object* v___x_179_; 
v___x_179_ = l_World2_Cmd_ctorElim___redArg(v_t_176_, v_seq_178_);
return v___x_179_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_par_elim___redArg(lean_object* v_t_180_, lean_object* v_par_181_){
_start:
{
lean_object* v___x_182_; 
v___x_182_ = l_World2_Cmd_ctorElim___redArg(v_t_180_, v_par_181_);
return v___x_182_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_par_elim(lean_object* v_motive_183_, lean_object* v_t_184_, lean_object* v_h_185_, lean_object* v_par_186_){
_start:
{
lean_object* v___x_187_; 
v___x_187_ = l_World2_Cmd_ctorElim___redArg(v_t_184_, v_par_186_);
return v___x_187_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_ite_elim___redArg(lean_object* v_t_188_, lean_object* v_ite_189_){
_start:
{
lean_object* v___x_190_; 
v___x_190_ = l_World2_Cmd_ctorElim___redArg(v_t_188_, v_ite_189_);
return v___x_190_;
}
}
LEAN_EXPORT lean_object* l_World2_Cmd_ite_elim(lean_object* v_motive_191_, lean_object* v_t_192_, lean_object* v_h_193_, lean_object* v_ite_194_){
_start:
{
lean_object* v___x_195_; 
v___x_195_ = l_World2_Cmd_ctorElim___redArg(v_t_192_, v_ite_194_);
return v___x_195_;
}
}
LEAN_EXPORT lean_object* l_World2_wr(lean_object* v_x_196_){
_start:
{
lean_object* v_p_198_; lean_object* v_q_199_; 
switch(lean_obj_tag(v_x_196_))
{
case 0:
{
lean_object* v___x_203_; 
v___x_203_ = lean_box(0);
return v___x_203_;
}
case 1:
{
lean_object* v_a_204_; lean_object* v___x_206_; uint8_t v_isShared_207_; uint8_t v_isSharedCheck_212_; 
v_a_204_ = lean_ctor_get(v_x_196_, 0);
v_isSharedCheck_212_ = !lean_is_exclusive(v_x_196_);
if (v_isSharedCheck_212_ == 0)
{
lean_object* v_unused_213_; 
v_unused_213_ = lean_ctor_get(v_x_196_, 1);
lean_dec(v_unused_213_);
v___x_206_ = v_x_196_;
v_isShared_207_ = v_isSharedCheck_212_;
goto v_resetjp_205_;
}
else
{
lean_inc(v_a_204_);
lean_dec(v_x_196_);
v___x_206_ = lean_box(0);
v_isShared_207_ = v_isSharedCheck_212_;
goto v_resetjp_205_;
}
v_resetjp_205_:
{
lean_object* v___x_208_; lean_object* v___x_210_; 
v___x_208_ = lean_box(0);
if (v_isShared_207_ == 0)
{
lean_ctor_set(v___x_206_, 1, v___x_208_);
v___x_210_ = v___x_206_;
goto v_reusejp_209_;
}
else
{
lean_object* v_reuseFailAlloc_211_; 
v_reuseFailAlloc_211_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_211_, 0, v_a_204_);
lean_ctor_set(v_reuseFailAlloc_211_, 1, v___x_208_);
v___x_210_ = v_reuseFailAlloc_211_;
goto v_reusejp_209_;
}
v_reusejp_209_:
{
return v___x_210_;
}
}
}
case 2:
{
lean_object* v_a_214_; lean_object* v___x_216_; uint8_t v_isShared_217_; uint8_t v_isSharedCheck_222_; 
v_a_214_ = lean_ctor_get(v_x_196_, 0);
v_isSharedCheck_222_ = !lean_is_exclusive(v_x_196_);
if (v_isSharedCheck_222_ == 0)
{
lean_object* v_unused_223_; 
v_unused_223_ = lean_ctor_get(v_x_196_, 1);
lean_dec(v_unused_223_);
v___x_216_ = v_x_196_;
v_isShared_217_ = v_isSharedCheck_222_;
goto v_resetjp_215_;
}
else
{
lean_inc(v_a_214_);
lean_dec(v_x_196_);
v___x_216_ = lean_box(0);
v_isShared_217_ = v_isSharedCheck_222_;
goto v_resetjp_215_;
}
v_resetjp_215_:
{
lean_object* v___x_218_; lean_object* v___x_220_; 
v___x_218_ = lean_box(0);
if (v_isShared_217_ == 0)
{
lean_ctor_set_tag(v___x_216_, 1);
lean_ctor_set(v___x_216_, 1, v___x_218_);
v___x_220_ = v___x_216_;
goto v_reusejp_219_;
}
else
{
lean_object* v_reuseFailAlloc_221_; 
v_reuseFailAlloc_221_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_221_, 0, v_a_214_);
lean_ctor_set(v_reuseFailAlloc_221_, 1, v___x_218_);
v___x_220_ = v_reuseFailAlloc_221_;
goto v_reusejp_219_;
}
v_reusejp_219_:
{
return v___x_220_;
}
}
}
case 5:
{
lean_object* v_a_224_; lean_object* v_a_225_; lean_object* v___x_226_; lean_object* v___x_227_; lean_object* v___x_228_; 
v_a_224_ = lean_ctor_get(v_x_196_, 1);
lean_inc(v_a_224_);
v_a_225_ = lean_ctor_get(v_x_196_, 2);
lean_inc(v_a_225_);
lean_dec_ref_known(v_x_196_, 3);
v___x_226_ = l_World2_wr(v_a_224_);
v___x_227_ = l_World2_wr(v_a_225_);
v___x_228_ = l_List_appendTR___redArg(v___x_226_, v___x_227_);
return v___x_228_;
}
default: 
{
lean_object* v_a_229_; lean_object* v_a_230_; 
v_a_229_ = lean_ctor_get(v_x_196_, 0);
lean_inc(v_a_229_);
v_a_230_ = lean_ctor_get(v_x_196_, 1);
lean_inc(v_a_230_);
lean_dec(v_x_196_);
v_p_198_ = v_a_229_;
v_q_199_ = v_a_230_;
goto v___jp_197_;
}
}
v___jp_197_:
{
lean_object* v___x_200_; lean_object* v___x_201_; lean_object* v___x_202_; 
v___x_200_ = l_World2_wr(v_p_198_);
v___x_201_ = l_World2_wr(v_q_199_);
v___x_202_ = l_List_appendTR___redArg(v___x_200_, v___x_201_);
return v___x_202_;
}
}
}
LEAN_EXPORT lean_object* l_World2_rd(lean_object* v_x_231_){
_start:
{
lean_object* v_p_233_; lean_object* v_q_234_; 
switch(lean_obj_tag(v_x_231_))
{
case 1:
{
lean_object* v_a_238_; lean_object* v___x_239_; 
v_a_238_ = lean_ctor_get(v_x_231_, 1);
v___x_239_ = l_World2_rdE(v_a_238_);
return v___x_239_;
}
case 3:
{
lean_object* v_a_240_; lean_object* v_a_241_; 
v_a_240_ = lean_ctor_get(v_x_231_, 0);
v_a_241_ = lean_ctor_get(v_x_231_, 1);
v_p_233_ = v_a_240_;
v_q_234_ = v_a_241_;
goto v___jp_232_;
}
case 4:
{
lean_object* v_a_242_; lean_object* v_a_243_; 
v_a_242_ = lean_ctor_get(v_x_231_, 0);
v_a_243_ = lean_ctor_get(v_x_231_, 1);
v_p_233_ = v_a_242_;
v_q_234_ = v_a_243_;
goto v___jp_232_;
}
case 5:
{
lean_object* v_a_244_; lean_object* v_a_245_; lean_object* v_a_246_; lean_object* v___x_247_; lean_object* v___x_248_; lean_object* v___x_249_; lean_object* v___x_250_; lean_object* v___x_251_; 
v_a_244_ = lean_ctor_get(v_x_231_, 0);
v_a_245_ = lean_ctor_get(v_x_231_, 1);
v_a_246_ = lean_ctor_get(v_x_231_, 2);
v___x_247_ = l_World2_rdE(v_a_244_);
v___x_248_ = l_World2_rd(v_a_245_);
v___x_249_ = l_World2_rd(v_a_246_);
v___x_250_ = l_List_appendTR___redArg(v___x_248_, v___x_249_);
v___x_251_ = l_List_appendTR___redArg(v___x_247_, v___x_250_);
return v___x_251_;
}
default: 
{
lean_object* v___x_252_; 
v___x_252_ = lean_box(0);
return v___x_252_;
}
}
v___jp_232_:
{
lean_object* v___x_235_; lean_object* v___x_236_; lean_object* v___x_237_; 
v___x_235_ = l_World2_rd(v_p_233_);
v___x_236_ = l_World2_rd(v_q_234_);
v___x_237_ = l_List_appendTR___redArg(v___x_235_, v___x_236_);
return v___x_237_;
}
}
}
LEAN_EXPORT lean_object* l_World2_rd___boxed(lean_object* v_x_253_){
_start:
{
lean_object* v_res_254_; 
v_res_254_ = l_World2_rd(v_x_253_);
lean_dec(v_x_253_);
return v_res_254_;
}
}
LEAN_EXPORT lean_object* l_World2_den(lean_object* v_x_255_, lean_object* v_x_256_, lean_object* v_a_257_){
_start:
{
lean_object* v_p_259_; lean_object* v_q_260_; lean_object* v_s_261_; lean_object* v___y_262_; 
switch(lean_obj_tag(v_x_255_))
{
case 0:
{
lean_object* v___x_265_; 
v___x_265_ = lean_apply_1(v_x_256_, v_a_257_);
return v___x_265_;
}
case 1:
{
lean_object* v_a_266_; lean_object* v_a_267_; lean_object* v___x_268_; lean_object* v___x_269_; 
v_a_266_ = lean_ctor_get(v_x_255_, 0);
lean_inc(v_a_266_);
v_a_267_ = lean_ctor_get(v_x_255_, 1);
lean_inc_ref(v_a_267_);
lean_dec_ref_known(v_x_255_, 2);
lean_inc_ref(v_x_256_);
v___x_268_ = l_World2_ev(v_a_267_, v_x_256_);
v___x_269_ = l_World2_upd(v_x_256_, v_a_266_, v___x_268_, v_a_257_);
lean_dec(v___x_268_);
lean_dec(v_a_266_);
return v___x_269_;
}
case 2:
{
lean_object* v_a_270_; lean_object* v_a_271_; lean_object* v___x_272_; 
v_a_270_ = lean_ctor_get(v_x_255_, 0);
lean_inc(v_a_270_);
v_a_271_ = lean_ctor_get(v_x_255_, 1);
lean_inc(v_a_271_);
lean_dec_ref_known(v_x_255_, 2);
v___x_272_ = l_World2_upd(v_x_256_, v_a_270_, v_a_271_, v_a_257_);
lean_dec(v_a_271_);
lean_dec(v_a_270_);
return v___x_272_;
}
case 5:
{
lean_object* v_a_273_; lean_object* v_a_274_; lean_object* v_a_275_; lean_object* v___x_276_; lean_object* v___x_277_; uint8_t v___x_278_; 
v_a_273_ = lean_ctor_get(v_x_255_, 0);
lean_inc_ref(v_a_273_);
v_a_274_ = lean_ctor_get(v_x_255_, 1);
lean_inc(v_a_274_);
v_a_275_ = lean_ctor_get(v_x_255_, 2);
lean_inc(v_a_275_);
lean_dec_ref_known(v_x_255_, 3);
lean_inc_ref(v_x_256_);
v___x_276_ = l_World2_ev(v_a_273_, v_x_256_);
v___x_277_ = lean_unsigned_to_nat(0u);
v___x_278_ = lean_nat_dec_eq(v___x_276_, v___x_277_);
lean_dec(v___x_276_);
if (v___x_278_ == 0)
{
lean_dec(v_a_275_);
v_x_255_ = v_a_274_;
goto _start;
}
else
{
lean_dec(v_a_274_);
v_x_255_ = v_a_275_;
goto _start;
}
}
default: 
{
lean_object* v_a_281_; lean_object* v_a_282_; 
v_a_281_ = lean_ctor_get(v_x_255_, 0);
lean_inc(v_a_281_);
v_a_282_ = lean_ctor_get(v_x_255_, 1);
lean_inc(v_a_282_);
lean_dec(v_x_255_);
v_p_259_ = v_a_281_;
v_q_260_ = v_a_282_;
v_s_261_ = v_x_256_;
v___y_262_ = v_a_257_;
goto v___jp_258_;
}
}
v___jp_258_:
{
lean_object* v___x_263_; 
v___x_263_ = lean_alloc_closure((void*)(l_World2_den), 3, 2);
lean_closure_set(v___x_263_, 0, v_p_259_);
lean_closure_set(v___x_263_, 1, v_s_261_);
v_x_255_ = v_q_260_;
v_x_256_ = v___x_263_;
v_a_257_ = v___y_262_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* l_World2_size(lean_object* v_x_283_){
_start:
{
lean_object* v_p_285_; lean_object* v_q_286_; 
switch(lean_obj_tag(v_x_283_))
{
case 0:
{
lean_object* v___x_292_; 
v___x_292_ = lean_unsigned_to_nat(0u);
return v___x_292_;
}
case 1:
{
lean_object* v___x_293_; 
v___x_293_ = lean_unsigned_to_nat(2u);
return v___x_293_;
}
case 2:
{
lean_object* v___x_294_; 
v___x_294_ = lean_unsigned_to_nat(1u);
return v___x_294_;
}
case 5:
{
lean_object* v_a_295_; lean_object* v_a_296_; lean_object* v___x_297_; lean_object* v___x_298_; lean_object* v___x_299_; lean_object* v___x_300_; lean_object* v___x_301_; 
v_a_295_ = lean_ctor_get(v_x_283_, 1);
v_a_296_ = lean_ctor_get(v_x_283_, 2);
v___x_297_ = l_World2_size(v_a_295_);
v___x_298_ = l_World2_size(v_a_296_);
v___x_299_ = lean_nat_add(v___x_297_, v___x_298_);
lean_dec(v___x_298_);
lean_dec(v___x_297_);
v___x_300_ = lean_unsigned_to_nat(1u);
v___x_301_ = lean_nat_add(v___x_299_, v___x_300_);
lean_dec(v___x_299_);
return v___x_301_;
}
default: 
{
lean_object* v_a_302_; lean_object* v_a_303_; 
v_a_302_ = lean_ctor_get(v_x_283_, 0);
v_a_303_ = lean_ctor_get(v_x_283_, 1);
v_p_285_ = v_a_302_;
v_q_286_ = v_a_303_;
goto v___jp_284_;
}
}
v___jp_284_:
{
lean_object* v___x_287_; lean_object* v___x_288_; lean_object* v___x_289_; lean_object* v___x_290_; lean_object* v___x_291_; 
v___x_287_ = l_World2_size(v_p_285_);
v___x_288_ = l_World2_size(v_q_286_);
v___x_289_ = lean_nat_add(v___x_287_, v___x_288_);
lean_dec(v___x_288_);
lean_dec(v___x_287_);
v___x_290_ = lean_unsigned_to_nat(1u);
v___x_291_ = lean_nat_add(v___x_289_, v___x_290_);
lean_dec(v___x_289_);
return v___x_291_;
}
}
}
LEAN_EXPORT lean_object* l_World2_size___boxed(lean_object* v_x_304_){
_start:
{
lean_object* v_res_305_; 
v_res_305_ = l_World2_size(v_x_304_);
lean_dec(v_x_304_);
return v_res_305_;
}
}
LEAN_EXPORT lean_object* l_World2_s0___redArg(){
_start:
{
lean_object* v___x_321_; 
v___x_321_ = lean_unsigned_to_nat(0u);
return v___x_321_;
}
}
LEAN_EXPORT lean_object* l_World2_s0___redArg___boxed(lean_object* v___dummy_322_){
_start:
{
lean_object* v_res_323_; 
v_res_323_ = l_World2_s0___redArg();
return v_res_323_;
}
}
LEAN_EXPORT lean_object* l_World2_s0(lean_object* v_x_324_){
_start:
{
lean_object* v___x_325_; 
v___x_325_ = lean_unsigned_to_nat(0u);
return v___x_325_;
}
}
LEAN_EXPORT lean_object* l_World2_s0___boxed(lean_object* v_x_326_){
_start:
{
lean_object* v_res_327_; 
v_res_327_ = l_World2_s0(v_x_326_);
lean_dec(v_x_326_);
return v_res_327_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_WorldModel2(uint8_t builtin) {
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
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
