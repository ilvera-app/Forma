// Lean compiler output
// Module: InstL
// Imports: public import Init public meta import Init public import Obj3 public import Lst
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
lean_object* lean_nat_to_int(lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* l_Lst_tfn(lean_object*);
lean_object* l_Lst_rules___redArg();
lean_object* l_Lst_asN(lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* l_Lst_I(lean_object*, lean_object*, lean_object*);
lean_object* l_Lst_tite(lean_object*, lean_object*, lean_object*);
lean_object* l_Lst_tconst(lean_object*);
lean_object* l_Bridge3_Calc_G___redArg(lean_object*);
lean_object* l_Lst_tsum(lean_object*);
lean_object* l_Lst_tmap(lean_object*, lean_object*);
extern lean_object* l_Lst_tnil;
lean_object* l_Lst_tcomp(lean_object*, lean_object*);
lean_object* l_Lst_tnum(lean_object*);
lean_object* l_Lst_tcons(lean_object*, lean_object*);
lean_object* l_Lst_tget(lean_object*, lean_object*);
lean_object* l_Lst_tset(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_InstL_lst___lam__0___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_lst___lam__0___closed__0;
LEAN_EXPORT uint8_t l_InstL_lst___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_InstL_lst___lam__0___boxed(lean_object*);
static const lean_closure_object l_InstL_lst___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_InstL_lst___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_InstL_lst___closed__0 = (const lean_object*)&l_InstL_lst___closed__0_value;
static lean_once_cell_t l_InstL_lst___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_lst___closed__1;
static const lean_closure_object l_InstL_lst___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Lst_tite, .m_arity = 3, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_InstL_lst___closed__2 = (const lean_object*)&l_InstL_lst___closed__2_value;
static const lean_closure_object l_InstL_lst___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Lst_tconst, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_InstL_lst___closed__3 = (const lean_object*)&l_InstL_lst___closed__3_value;
LEAN_EXPORT lean_object* l_InstL_lst(lean_object*);
static lean_once_cell_t l_InstL_tbl0___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_tbl0___closed__0;
static lean_once_cell_t l_InstL_tbl0___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_tbl0___closed__1;
LEAN_EXPORT lean_object* l_InstL_tbl0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_InstL_tbl0___boxed(lean_object*, lean_object*);
static const lean_closure_object l_InstL_GL___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_InstL_tbl0___boxed, .m_arity = 2, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_InstL_GL___closed__0 = (const lean_object*)&l_InstL_GL___closed__0_value;
static lean_once_cell_t l_InstL_GL___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_GL___closed__1;
static lean_once_cell_t l_InstL_GL___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_GL___closed__2;
LEAN_EXPORT lean_object* l_InstL_GL;
static lean_once_cell_t l_InstL_f___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_f___closed__0;
LEAN_EXPORT lean_object* l_InstL_f;
static lean_once_cell_t l_InstL_g___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_g___closed__0;
LEAN_EXPORT lean_object* l_InstL_g;
static const lean_ctor_object l_InstL_P___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstL_P___closed__0 = (const lean_object*)&l_InstL_P___closed__0_value;
static lean_once_cell_t l_InstL_P___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_P___closed__1;
static lean_once_cell_t l_InstL_P___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_P___closed__2;
static lean_once_cell_t l_InstL_P___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_P___closed__3;
static const lean_ctor_object l_InstL_P___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_InstL_P___closed__4 = (const lean_object*)&l_InstL_P___closed__4_value;
static lean_once_cell_t l_InstL_P___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_P___closed__5;
static lean_once_cell_t l_InstL_P___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_P___closed__6;
static lean_once_cell_t l_InstL_P___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_P___closed__7;
LEAN_EXPORT lean_object* l_InstL_P;
static lean_once_cell_t l_InstL_Q___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Q___closed__0;
static lean_once_cell_t l_InstL_Q___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Q___closed__1;
static lean_once_cell_t l_InstL_Q___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Q___closed__2;
static lean_once_cell_t l_InstL_Q___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Q___closed__3;
LEAN_EXPORT lean_object* l_InstL_Q;
LEAN_EXPORT lean_object* l_InstL_st(lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_InstL_csPQ___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstL_P___closed__0_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstL_csPQ___closed__0 = (const lean_object*)&l_InstL_csPQ___closed__0_value;
static lean_once_cell_t l_InstL_csPQ___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_csPQ___closed__1;
static lean_once_cell_t l_InstL_csPQ___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_csPQ___closed__2;
static lean_once_cell_t l_InstL_csPQ___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_csPQ___closed__3;
static lean_once_cell_t l_InstL_csPQ___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_csPQ___closed__4;
static lean_once_cell_t l_InstL_csPQ___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_csPQ___closed__5;
LEAN_EXPORT lean_object* l_InstL_csPQ;
static lean_once_cell_t l_InstL_Qbad___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Qbad___closed__0;
static lean_once_cell_t l_InstL_Qbad___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Qbad___closed__1;
static lean_once_cell_t l_InstL_Qbad___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Qbad___closed__2;
static lean_once_cell_t l_InstL_Qbad___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_Qbad___closed__3;
LEAN_EXPORT lean_object* l_InstL_Qbad;
static lean_once_cell_t l_InstL_W___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_W___closed__0;
static lean_once_cell_t l_InstL_W___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_W___closed__1;
static const lean_ctor_object l_InstL_W___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstL_W___closed__2 = (const lean_object*)&l_InstL_W___closed__2_value;
static const lean_ctor_object l_InstL_W___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_InstL_W___closed__2_value)}};
static const lean_object* l_InstL_W___closed__3 = (const lean_object*)&l_InstL_W___closed__3_value;
static const lean_ctor_object l_InstL_W___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstL_W___closed__3_value)}};
static const lean_object* l_InstL_W___closed__4 = (const lean_object*)&l_InstL_W___closed__4_value;
static const lean_ctor_object l_InstL_W___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstL_W___closed__4_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstL_W___closed__5 = (const lean_object*)&l_InstL_W___closed__5_value;
static lean_once_cell_t l_InstL_W___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_W___closed__6;
LEAN_EXPORT lean_object* l_InstL_W;
static lean_once_cell_t l_InstL_par1___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_par1___closed__0;
static lean_once_cell_t l_InstL_par1___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_par1___closed__1;
static const lean_ctor_object l_InstL_par1___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_InstL_par1___closed__2 = (const lean_object*)&l_InstL_par1___closed__2_value;
static lean_once_cell_t l_InstL_par1___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_par1___closed__3;
static lean_once_cell_t l_InstL_par1___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_par1___closed__4;
static lean_once_cell_t l_InstL_par1___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_par1___closed__5;
LEAN_EXPORT lean_object* l_InstL_par1;
static lean_once_cell_t l_InstL_par2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_par2___closed__0;
static lean_once_cell_t l_InstL_par2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_par2___closed__1;
LEAN_EXPORT lean_object* l_InstL_par2;
static lean_once_cell_t l_InstL_L3___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__0;
static lean_once_cell_t l_InstL_L3___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__1;
static lean_once_cell_t l_InstL_L3___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__2;
static lean_once_cell_t l_InstL_L3___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__3;
static lean_once_cell_t l_InstL_L3___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__4;
static lean_once_cell_t l_InstL_L3___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__5;
static lean_once_cell_t l_InstL_L3___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__6;
static lean_once_cell_t l_InstL_L3___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__7;
static lean_once_cell_t l_InstL_L3___closed__8_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_L3___closed__8;
LEAN_EXPORT lean_object* l_InstL_L3;
static lean_once_cell_t l_InstL_RW___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__0;
static lean_once_cell_t l_InstL_RW___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__1;
static lean_once_cell_t l_InstL_RW___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__2;
static lean_once_cell_t l_InstL_RW___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__3;
static lean_once_cell_t l_InstL_RW___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__4;
static lean_once_cell_t l_InstL_RW___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__5;
static lean_once_cell_t l_InstL_RW___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__6;
static lean_once_cell_t l_InstL_RW___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_RW___closed__7;
LEAN_EXPORT lean_object* l_InstL_RW;
static lean_once_cell_t l_InstL_W2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_W2___closed__0;
static lean_once_cell_t l_InstL_W2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstL_W2___closed__1;
LEAN_EXPORT lean_object* l_InstL_W2;
static lean_object* _init_l_InstL_lst___lam__0___closed__0(void){
_start:
{
lean_object* v___x_1_; lean_object* v___x_2_; 
v___x_1_ = lean_unsigned_to_nat(0u);
v___x_2_ = lean_nat_to_int(v___x_1_);
return v___x_2_;
}
}
LEAN_EXPORT uint8_t l_InstL_lst___lam__0(lean_object* v_v_3_){
_start:
{
lean_object* v___x_4_; lean_object* v___x_5_; uint8_t v___x_6_; 
v___x_4_ = l_Lst_asN(v_v_3_);
v___x_5_ = lean_obj_once(&l_InstL_lst___lam__0___closed__0, &l_InstL_lst___lam__0___closed__0_once, _init_l_InstL_lst___lam__0___closed__0);
v___x_6_ = lean_int_dec_eq(v___x_4_, v___x_5_);
lean_dec(v___x_4_);
return v___x_6_;
}
}
LEAN_EXPORT lean_object* l_InstL_lst___lam__0___boxed(lean_object* v_v_7_){
_start:
{
uint8_t v_res_8_; lean_object* v_r_9_; 
v_res_8_ = l_InstL_lst___lam__0(v_v_7_);
lean_dec_ref(v_v_7_);
v_r_9_ = lean_box(v_res_8_);
return v_r_9_;
}
}
static lean_object* _init_l_InstL_lst___closed__1(void){
_start:
{
lean_object* v___x_11_; 
v___x_11_ = l_Lst_rules___redArg();
return v___x_11_;
}
}
LEAN_EXPORT lean_object* l_InstL_lst(lean_object* v_tbl_14_){
_start:
{
lean_object* v___f_15_; lean_object* v___x_16_; lean_object* v___x_17_; lean_object* v___x_18_; lean_object* v___x_19_; lean_object* v___x_20_; 
v___f_15_ = ((lean_object*)(l_InstL_lst___closed__0));
v___x_16_ = lean_alloc_closure((void*)(l_Lst_I), 3, 1);
lean_closure_set(v___x_16_, 0, v_tbl_14_);
v___x_17_ = lean_obj_once(&l_InstL_lst___closed__1, &l_InstL_lst___closed__1_once, _init_l_InstL_lst___closed__1);
v___x_18_ = ((lean_object*)(l_InstL_lst___closed__2));
v___x_19_ = ((lean_object*)(l_InstL_lst___closed__3));
v___x_20_ = lean_alloc_ctor(0, 5, 0);
lean_ctor_set(v___x_20_, 0, v___x_16_);
lean_ctor_set(v___x_20_, 1, v___f_15_);
lean_ctor_set(v___x_20_, 2, v___x_17_);
lean_ctor_set(v___x_20_, 3, v___x_18_);
lean_ctor_set(v___x_20_, 4, v___x_19_);
return v___x_20_;
}
}
static lean_object* _init_l_InstL_tbl0___closed__0(void){
_start:
{
lean_object* v___x_21_; lean_object* v___x_22_; 
v___x_21_ = lean_unsigned_to_nat(2u);
v___x_22_ = lean_nat_to_int(v___x_21_);
return v___x_22_;
}
}
static lean_object* _init_l_InstL_tbl0___closed__1(void){
_start:
{
lean_object* v___x_23_; lean_object* v___x_24_; 
v___x_23_ = lean_unsigned_to_nat(1u);
v___x_24_ = lean_nat_to_int(v___x_23_);
return v___x_24_;
}
}
LEAN_EXPORT lean_object* l_InstL_tbl0(lean_object* v_k_25_, lean_object* v_x_26_){
_start:
{
lean_object* v___x_27_; uint8_t v___x_28_; 
v___x_27_ = lean_unsigned_to_nat(0u);
v___x_28_ = lean_nat_dec_eq(v_k_25_, v___x_27_);
if (v___x_28_ == 0)
{
lean_object* v___x_29_; lean_object* v___x_30_; 
v___x_29_ = lean_obj_once(&l_InstL_tbl0___closed__0, &l_InstL_tbl0___closed__0_once, _init_l_InstL_tbl0___closed__0);
v___x_30_ = lean_int_mul(v___x_29_, v_x_26_);
return v___x_30_;
}
else
{
lean_object* v___x_31_; lean_object* v___x_32_; 
v___x_31_ = lean_obj_once(&l_InstL_tbl0___closed__1, &l_InstL_tbl0___closed__1_once, _init_l_InstL_tbl0___closed__1);
v___x_32_ = lean_int_add(v_x_26_, v___x_31_);
return v___x_32_;
}
}
}
LEAN_EXPORT lean_object* l_InstL_tbl0___boxed(lean_object* v_k_33_, lean_object* v_x_34_){
_start:
{
lean_object* v_res_35_; 
v_res_35_ = l_InstL_tbl0(v_k_33_, v_x_34_);
lean_dec(v_x_34_);
lean_dec(v_k_33_);
return v_res_35_;
}
}
static lean_object* _init_l_InstL_GL___closed__1(void){
_start:
{
lean_object* v___x_37_; lean_object* v___x_38_; 
v___x_37_ = ((lean_object*)(l_InstL_GL___closed__0));
v___x_38_ = l_InstL_lst(v___x_37_);
return v___x_38_;
}
}
static lean_object* _init_l_InstL_GL___closed__2(void){
_start:
{
lean_object* v___x_39_; lean_object* v___x_40_; 
v___x_39_ = lean_obj_once(&l_InstL_GL___closed__1, &l_InstL_GL___closed__1_once, _init_l_InstL_GL___closed__1);
v___x_40_ = l_Bridge3_Calc_G___redArg(v___x_39_);
return v___x_40_;
}
}
static lean_object* _init_l_InstL_GL(void){
_start:
{
lean_object* v___x_41_; 
v___x_41_ = lean_obj_once(&l_InstL_GL___closed__2, &l_InstL_GL___closed__2_once, _init_l_InstL_GL___closed__2);
return v___x_41_;
}
}
static lean_object* _init_l_InstL_f___closed__0(void){
_start:
{
lean_object* v___x_42_; lean_object* v___x_43_; 
v___x_42_ = lean_unsigned_to_nat(0u);
v___x_43_ = l_Lst_tfn(v___x_42_);
return v___x_43_;
}
}
static lean_object* _init_l_InstL_f(void){
_start:
{
lean_object* v___x_44_; 
v___x_44_ = lean_obj_once(&l_InstL_f___closed__0, &l_InstL_f___closed__0_once, _init_l_InstL_f___closed__0);
return v___x_44_;
}
}
static lean_object* _init_l_InstL_g___closed__0(void){
_start:
{
lean_object* v___x_45_; lean_object* v___x_46_; 
v___x_45_ = lean_unsigned_to_nat(1u);
v___x_46_ = l_Lst_tfn(v___x_45_);
return v___x_46_;
}
}
static lean_object* _init_l_InstL_g(void){
_start:
{
lean_object* v___x_47_; 
v___x_47_ = lean_obj_once(&l_InstL_g___closed__0, &l_InstL_g___closed__0_once, _init_l_InstL_g___closed__0);
return v___x_47_;
}
}
static lean_object* _init_l_InstL_P___closed__1(void){
_start:
{
lean_object* v___x_50_; lean_object* v___x_51_; lean_object* v___x_52_; 
v___x_50_ = ((lean_object*)(l_InstL_P___closed__0));
v___x_51_ = l_InstL_g;
v___x_52_ = l_Lst_tmap(v___x_51_, v___x_50_);
return v___x_52_;
}
}
static lean_object* _init_l_InstL_P___closed__2(void){
_start:
{
lean_object* v___x_53_; lean_object* v___x_54_; lean_object* v___x_55_; 
v___x_53_ = lean_obj_once(&l_InstL_P___closed__1, &l_InstL_P___closed__1_once, _init_l_InstL_P___closed__1);
v___x_54_ = l_InstL_f;
v___x_55_ = l_Lst_tmap(v___x_54_, v___x_53_);
return v___x_55_;
}
}
static lean_object* _init_l_InstL_P___closed__3(void){
_start:
{
lean_object* v___x_56_; lean_object* v___x_57_; lean_object* v___x_58_; 
v___x_56_ = lean_obj_once(&l_InstL_P___closed__2, &l_InstL_P___closed__2_once, _init_l_InstL_P___closed__2);
v___x_57_ = lean_unsigned_to_nat(2u);
v___x_58_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_58_, 0, v___x_57_);
lean_ctor_set(v___x_58_, 1, v___x_56_);
return v___x_58_;
}
}
static lean_object* _init_l_InstL_P___closed__5(void){
_start:
{
lean_object* v___x_61_; lean_object* v___x_62_; 
v___x_61_ = ((lean_object*)(l_InstL_P___closed__4));
v___x_62_ = l_Lst_tsum(v___x_61_);
return v___x_62_;
}
}
static lean_object* _init_l_InstL_P___closed__6(void){
_start:
{
lean_object* v___x_63_; lean_object* v___x_64_; lean_object* v___x_65_; 
v___x_63_ = lean_obj_once(&l_InstL_P___closed__5, &l_InstL_P___closed__5_once, _init_l_InstL_P___closed__5);
v___x_64_ = lean_unsigned_to_nat(3u);
v___x_65_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_65_, 0, v___x_64_);
lean_ctor_set(v___x_65_, 1, v___x_63_);
return v___x_65_;
}
}
static lean_object* _init_l_InstL_P___closed__7(void){
_start:
{
lean_object* v___x_66_; lean_object* v___x_67_; lean_object* v___x_68_; 
v___x_66_ = lean_obj_once(&l_InstL_P___closed__6, &l_InstL_P___closed__6_once, _init_l_InstL_P___closed__6);
v___x_67_ = lean_obj_once(&l_InstL_P___closed__3, &l_InstL_P___closed__3_once, _init_l_InstL_P___closed__3);
v___x_68_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_68_, 0, v___x_67_);
lean_ctor_set(v___x_68_, 1, v___x_66_);
return v___x_68_;
}
}
static lean_object* _init_l_InstL_P(void){
_start:
{
lean_object* v___x_69_; 
v___x_69_ = lean_obj_once(&l_InstL_P___closed__7, &l_InstL_P___closed__7_once, _init_l_InstL_P___closed__7);
return v___x_69_;
}
}
static lean_object* _init_l_InstL_Q___closed__0(void){
_start:
{
lean_object* v___x_70_; lean_object* v___x_71_; lean_object* v___x_72_; 
v___x_70_ = l_InstL_g;
v___x_71_ = l_InstL_f;
v___x_72_ = l_Lst_tcomp(v___x_71_, v___x_70_);
return v___x_72_;
}
}
static lean_object* _init_l_InstL_Q___closed__1(void){
_start:
{
lean_object* v___x_73_; lean_object* v___x_74_; lean_object* v___x_75_; 
v___x_73_ = ((lean_object*)(l_InstL_P___closed__0));
v___x_74_ = lean_obj_once(&l_InstL_Q___closed__0, &l_InstL_Q___closed__0_once, _init_l_InstL_Q___closed__0);
v___x_75_ = l_Lst_tmap(v___x_74_, v___x_73_);
return v___x_75_;
}
}
static lean_object* _init_l_InstL_Q___closed__2(void){
_start:
{
lean_object* v___x_76_; lean_object* v___x_77_; lean_object* v___x_78_; 
v___x_76_ = lean_obj_once(&l_InstL_Q___closed__1, &l_InstL_Q___closed__1_once, _init_l_InstL_Q___closed__1);
v___x_77_ = lean_unsigned_to_nat(2u);
v___x_78_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_78_, 0, v___x_77_);
lean_ctor_set(v___x_78_, 1, v___x_76_);
return v___x_78_;
}
}
static lean_object* _init_l_InstL_Q___closed__3(void){
_start:
{
lean_object* v___x_79_; lean_object* v___x_80_; lean_object* v___x_81_; 
v___x_79_ = lean_obj_once(&l_InstL_P___closed__6, &l_InstL_P___closed__6_once, _init_l_InstL_P___closed__6);
v___x_80_ = lean_obj_once(&l_InstL_Q___closed__2, &l_InstL_Q___closed__2_once, _init_l_InstL_Q___closed__2);
v___x_81_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_81_, 0, v___x_80_);
lean_ctor_set(v___x_81_, 1, v___x_79_);
return v___x_81_;
}
}
static lean_object* _init_l_InstL_Q(void){
_start:
{
lean_object* v___x_82_; 
v___x_82_ = lean_obj_once(&l_InstL_Q___closed__3, &l_InstL_Q___closed__3_once, _init_l_InstL_Q___closed__3);
return v___x_82_;
}
}
LEAN_EXPORT lean_object* l_InstL_st(lean_object* v_r_83_, lean_object* v_00_u03c3_84_, lean_object* v_path_85_){
_start:
{
uint8_t v___x_86_; lean_object* v___x_87_; 
v___x_86_ = 1;
v___x_87_ = lean_alloc_ctor(0, 3, 1);
lean_ctor_set(v___x_87_, 0, v_r_83_);
lean_ctor_set(v___x_87_, 1, v_00_u03c3_84_);
lean_ctor_set(v___x_87_, 2, v_path_85_);
lean_ctor_set_uint8(v___x_87_, sizeof(void*)*3, v___x_86_);
return v___x_87_;
}
}
static lean_object* _init_l_InstL_csPQ___closed__1(void){
_start:
{
lean_object* v___x_91_; lean_object* v___x_92_; lean_object* v___x_93_; 
v___x_91_ = ((lean_object*)(l_InstL_csPQ___closed__0));
v___x_92_ = l_InstL_g;
v___x_93_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_93_, 0, v___x_92_);
lean_ctor_set(v___x_93_, 1, v___x_91_);
return v___x_93_;
}
}
static lean_object* _init_l_InstL_csPQ___closed__2(void){
_start:
{
lean_object* v___x_94_; lean_object* v___x_95_; lean_object* v___x_96_; 
v___x_94_ = lean_obj_once(&l_InstL_csPQ___closed__1, &l_InstL_csPQ___closed__1_once, _init_l_InstL_csPQ___closed__1);
v___x_95_ = l_InstL_f;
v___x_96_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_96_, 0, v___x_95_);
lean_ctor_set(v___x_96_, 1, v___x_94_);
return v___x_96_;
}
}
static lean_object* _init_l_InstL_csPQ___closed__3(void){
_start:
{
lean_object* v___x_97_; lean_object* v___x_98_; lean_object* v___x_99_; lean_object* v___x_100_; 
v___x_97_ = lean_box(0);
v___x_98_ = lean_obj_once(&l_InstL_csPQ___closed__2, &l_InstL_csPQ___closed__2_once, _init_l_InstL_csPQ___closed__2);
v___x_99_ = lean_unsigned_to_nat(6u);
v___x_100_ = l_InstL_st(v___x_99_, v___x_98_, v___x_97_);
return v___x_100_;
}
}
static lean_object* _init_l_InstL_csPQ___closed__4(void){
_start:
{
lean_object* v___x_101_; lean_object* v___x_102_; lean_object* v___x_103_; 
v___x_101_ = lean_box(0);
v___x_102_ = lean_obj_once(&l_InstL_csPQ___closed__3, &l_InstL_csPQ___closed__3_once, _init_l_InstL_csPQ___closed__3);
v___x_103_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_103_, 0, v___x_102_);
lean_ctor_set(v___x_103_, 1, v___x_101_);
return v___x_103_;
}
}
static lean_object* _init_l_InstL_csPQ___closed__5(void){
_start:
{
lean_object* v___x_104_; lean_object* v___x_105_; lean_object* v___x_106_; 
v___x_104_ = lean_box(0);
v___x_105_ = lean_obj_once(&l_InstL_csPQ___closed__4, &l_InstL_csPQ___closed__4_once, _init_l_InstL_csPQ___closed__4);
v___x_106_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_106_, 0, v___x_105_);
lean_ctor_set(v___x_106_, 1, v___x_104_);
return v___x_106_;
}
}
static lean_object* _init_l_InstL_csPQ(void){
_start:
{
lean_object* v___x_107_; 
v___x_107_ = lean_obj_once(&l_InstL_csPQ___closed__5, &l_InstL_csPQ___closed__5_once, _init_l_InstL_csPQ___closed__5);
return v___x_107_;
}
}
static lean_object* _init_l_InstL_Qbad___closed__0(void){
_start:
{
lean_object* v___x_108_; lean_object* v___x_109_; lean_object* v___x_110_; 
v___x_108_ = l_InstL_f;
v___x_109_ = l_InstL_g;
v___x_110_ = l_Lst_tcomp(v___x_109_, v___x_108_);
return v___x_110_;
}
}
static lean_object* _init_l_InstL_Qbad___closed__1(void){
_start:
{
lean_object* v___x_111_; lean_object* v___x_112_; lean_object* v___x_113_; 
v___x_111_ = ((lean_object*)(l_InstL_P___closed__0));
v___x_112_ = lean_obj_once(&l_InstL_Qbad___closed__0, &l_InstL_Qbad___closed__0_once, _init_l_InstL_Qbad___closed__0);
v___x_113_ = l_Lst_tmap(v___x_112_, v___x_111_);
return v___x_113_;
}
}
static lean_object* _init_l_InstL_Qbad___closed__2(void){
_start:
{
lean_object* v___x_114_; lean_object* v___x_115_; lean_object* v___x_116_; 
v___x_114_ = lean_obj_once(&l_InstL_Qbad___closed__1, &l_InstL_Qbad___closed__1_once, _init_l_InstL_Qbad___closed__1);
v___x_115_ = lean_unsigned_to_nat(2u);
v___x_116_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_116_, 0, v___x_115_);
lean_ctor_set(v___x_116_, 1, v___x_114_);
return v___x_116_;
}
}
static lean_object* _init_l_InstL_Qbad___closed__3(void){
_start:
{
lean_object* v___x_117_; lean_object* v___x_118_; lean_object* v___x_119_; 
v___x_117_ = lean_obj_once(&l_InstL_P___closed__6, &l_InstL_P___closed__6_once, _init_l_InstL_P___closed__6);
v___x_118_ = lean_obj_once(&l_InstL_Qbad___closed__2, &l_InstL_Qbad___closed__2_once, _init_l_InstL_Qbad___closed__2);
v___x_119_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_119_, 0, v___x_118_);
lean_ctor_set(v___x_119_, 1, v___x_117_);
return v___x_119_;
}
}
static lean_object* _init_l_InstL_Qbad(void){
_start:
{
lean_object* v___x_120_; 
v___x_120_ = lean_obj_once(&l_InstL_Qbad___closed__3, &l_InstL_Qbad___closed__3_once, _init_l_InstL_Qbad___closed__3);
return v___x_120_;
}
}
static lean_object* _init_l_InstL_W___closed__0(void){
_start:
{
lean_object* v___x_121_; lean_object* v___x_122_; 
v___x_121_ = lean_obj_once(&l_InstL_Q___closed__1, &l_InstL_Q___closed__1_once, _init_l_InstL_Q___closed__1);
v___x_122_ = l_Lst_tsum(v___x_121_);
return v___x_122_;
}
}
static lean_object* _init_l_InstL_W___closed__1(void){
_start:
{
lean_object* v___x_123_; lean_object* v___x_124_; lean_object* v___x_125_; 
v___x_123_ = lean_obj_once(&l_InstL_W___closed__0, &l_InstL_W___closed__0_once, _init_l_InstL_W___closed__0);
v___x_124_ = lean_unsigned_to_nat(3u);
v___x_125_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_125_, 0, v___x_124_);
lean_ctor_set(v___x_125_, 1, v___x_123_);
return v___x_125_;
}
}
static lean_object* _init_l_InstL_W___closed__6(void){
_start:
{
lean_object* v___x_137_; lean_object* v___x_138_; lean_object* v___x_139_; 
v___x_137_ = ((lean_object*)(l_InstL_W___closed__5));
v___x_138_ = lean_obj_once(&l_InstL_W___closed__1, &l_InstL_W___closed__1_once, _init_l_InstL_W___closed__1);
v___x_139_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_139_, 0, v___x_138_);
lean_ctor_set(v___x_139_, 1, v___x_137_);
return v___x_139_;
}
}
static lean_object* _init_l_InstL_W(void){
_start:
{
lean_object* v___x_140_; 
v___x_140_ = lean_obj_once(&l_InstL_W___closed__6, &l_InstL_W___closed__6_once, _init_l_InstL_W___closed__6);
return v___x_140_;
}
}
static lean_object* _init_l_InstL_par1___closed__0(void){
_start:
{
lean_object* v___x_141_; lean_object* v___x_142_; lean_object* v___x_143_; 
v___x_141_ = ((lean_object*)(l_InstL_P___closed__0));
v___x_142_ = l_InstL_f;
v___x_143_ = l_Lst_tmap(v___x_142_, v___x_141_);
return v___x_143_;
}
}
static lean_object* _init_l_InstL_par1___closed__1(void){
_start:
{
lean_object* v___x_144_; lean_object* v___x_145_; lean_object* v___x_146_; 
v___x_144_ = lean_obj_once(&l_InstL_par1___closed__0, &l_InstL_par1___closed__0_once, _init_l_InstL_par1___closed__0);
v___x_145_ = lean_unsigned_to_nat(2u);
v___x_146_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_146_, 0, v___x_145_);
lean_ctor_set(v___x_146_, 1, v___x_144_);
return v___x_146_;
}
}
static lean_object* _init_l_InstL_par1___closed__3(void){
_start:
{
lean_object* v___x_149_; lean_object* v___x_150_; lean_object* v___x_151_; 
v___x_149_ = ((lean_object*)(l_InstL_par1___closed__2));
v___x_150_ = l_InstL_g;
v___x_151_ = l_Lst_tmap(v___x_150_, v___x_149_);
return v___x_151_;
}
}
static lean_object* _init_l_InstL_par1___closed__4(void){
_start:
{
lean_object* v___x_152_; lean_object* v___x_153_; lean_object* v___x_154_; 
v___x_152_ = lean_obj_once(&l_InstL_par1___closed__3, &l_InstL_par1___closed__3_once, _init_l_InstL_par1___closed__3);
v___x_153_ = lean_unsigned_to_nat(3u);
v___x_154_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_154_, 0, v___x_153_);
lean_ctor_set(v___x_154_, 1, v___x_152_);
return v___x_154_;
}
}
static lean_object* _init_l_InstL_par1___closed__5(void){
_start:
{
lean_object* v___x_155_; lean_object* v___x_156_; lean_object* v___x_157_; 
v___x_155_ = lean_obj_once(&l_InstL_par1___closed__4, &l_InstL_par1___closed__4_once, _init_l_InstL_par1___closed__4);
v___x_156_ = lean_obj_once(&l_InstL_par1___closed__1, &l_InstL_par1___closed__1_once, _init_l_InstL_par1___closed__1);
v___x_157_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_157_, 0, v___x_156_);
lean_ctor_set(v___x_157_, 1, v___x_155_);
return v___x_157_;
}
}
static lean_object* _init_l_InstL_par1(void){
_start:
{
lean_object* v___x_158_; 
v___x_158_ = lean_obj_once(&l_InstL_par1___closed__5, &l_InstL_par1___closed__5_once, _init_l_InstL_par1___closed__5);
return v___x_158_;
}
}
static lean_object* _init_l_InstL_par2___closed__0(void){
_start:
{
lean_object* v___x_159_; lean_object* v___x_160_; lean_object* v___x_161_; 
v___x_159_ = l_Lst_tnil;
v___x_160_ = lean_unsigned_to_nat(0u);
v___x_161_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_161_, 0, v___x_160_);
lean_ctor_set(v___x_161_, 1, v___x_159_);
return v___x_161_;
}
}
static lean_object* _init_l_InstL_par2___closed__1(void){
_start:
{
lean_object* v___x_162_; lean_object* v___x_163_; lean_object* v___x_164_; 
v___x_162_ = lean_obj_once(&l_InstL_par2___closed__0, &l_InstL_par2___closed__0_once, _init_l_InstL_par2___closed__0);
v___x_163_ = lean_obj_once(&l_InstL_par1___closed__1, &l_InstL_par1___closed__1_once, _init_l_InstL_par1___closed__1);
v___x_164_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_164_, 0, v___x_163_);
lean_ctor_set(v___x_164_, 1, v___x_162_);
return v___x_164_;
}
}
static lean_object* _init_l_InstL_par2(void){
_start:
{
lean_object* v___x_165_; 
v___x_165_ = lean_obj_once(&l_InstL_par2___closed__1, &l_InstL_par2___closed__1_once, _init_l_InstL_par2___closed__1);
return v___x_165_;
}
}
static lean_object* _init_l_InstL_L3___closed__0(void){
_start:
{
lean_object* v___x_166_; lean_object* v___x_167_; 
v___x_166_ = lean_unsigned_to_nat(5u);
v___x_167_ = lean_nat_to_int(v___x_166_);
return v___x_167_;
}
}
static lean_object* _init_l_InstL_L3___closed__1(void){
_start:
{
lean_object* v___x_168_; lean_object* v___x_169_; 
v___x_168_ = lean_obj_once(&l_InstL_L3___closed__0, &l_InstL_L3___closed__0_once, _init_l_InstL_L3___closed__0);
v___x_169_ = l_Lst_tnum(v___x_168_);
return v___x_169_;
}
}
static lean_object* _init_l_InstL_L3___closed__2(void){
_start:
{
lean_object* v___x_170_; lean_object* v___x_171_; 
v___x_170_ = lean_unsigned_to_nat(6u);
v___x_171_ = lean_nat_to_int(v___x_170_);
return v___x_171_;
}
}
static lean_object* _init_l_InstL_L3___closed__3(void){
_start:
{
lean_object* v___x_172_; lean_object* v___x_173_; 
v___x_172_ = lean_obj_once(&l_InstL_L3___closed__2, &l_InstL_L3___closed__2_once, _init_l_InstL_L3___closed__2);
v___x_173_ = l_Lst_tnum(v___x_172_);
return v___x_173_;
}
}
static lean_object* _init_l_InstL_L3___closed__4(void){
_start:
{
lean_object* v___x_174_; lean_object* v___x_175_; 
v___x_174_ = lean_unsigned_to_nat(7u);
v___x_175_ = lean_nat_to_int(v___x_174_);
return v___x_175_;
}
}
static lean_object* _init_l_InstL_L3___closed__5(void){
_start:
{
lean_object* v___x_176_; lean_object* v___x_177_; 
v___x_176_ = lean_obj_once(&l_InstL_L3___closed__4, &l_InstL_L3___closed__4_once, _init_l_InstL_L3___closed__4);
v___x_177_ = l_Lst_tnum(v___x_176_);
return v___x_177_;
}
}
static lean_object* _init_l_InstL_L3___closed__6(void){
_start:
{
lean_object* v___x_178_; lean_object* v___x_179_; lean_object* v___x_180_; 
v___x_178_ = ((lean_object*)(l_InstL_par1___closed__2));
v___x_179_ = lean_obj_once(&l_InstL_L3___closed__5, &l_InstL_L3___closed__5_once, _init_l_InstL_L3___closed__5);
v___x_180_ = l_Lst_tcons(v___x_179_, v___x_178_);
return v___x_180_;
}
}
static lean_object* _init_l_InstL_L3___closed__7(void){
_start:
{
lean_object* v___x_181_; lean_object* v___x_182_; lean_object* v___x_183_; 
v___x_181_ = lean_obj_once(&l_InstL_L3___closed__6, &l_InstL_L3___closed__6_once, _init_l_InstL_L3___closed__6);
v___x_182_ = lean_obj_once(&l_InstL_L3___closed__3, &l_InstL_L3___closed__3_once, _init_l_InstL_L3___closed__3);
v___x_183_ = l_Lst_tcons(v___x_182_, v___x_181_);
return v___x_183_;
}
}
static lean_object* _init_l_InstL_L3___closed__8(void){
_start:
{
lean_object* v___x_184_; lean_object* v___x_185_; lean_object* v___x_186_; 
v___x_184_ = lean_obj_once(&l_InstL_L3___closed__7, &l_InstL_L3___closed__7_once, _init_l_InstL_L3___closed__7);
v___x_185_ = lean_obj_once(&l_InstL_L3___closed__1, &l_InstL_L3___closed__1_once, _init_l_InstL_L3___closed__1);
v___x_186_ = l_Lst_tcons(v___x_185_, v___x_184_);
return v___x_186_;
}
}
static lean_object* _init_l_InstL_L3(void){
_start:
{
lean_object* v___x_187_; 
v___x_187_ = lean_obj_once(&l_InstL_L3___closed__8, &l_InstL_L3___closed__8_once, _init_l_InstL_L3___closed__8);
return v___x_187_;
}
}
static lean_object* _init_l_InstL_RW___closed__0(void){
_start:
{
lean_object* v___x_188_; lean_object* v___x_189_; 
v___x_188_ = lean_obj_once(&l_InstL_tbl0___closed__1, &l_InstL_tbl0___closed__1_once, _init_l_InstL_tbl0___closed__1);
v___x_189_ = l_Lst_tnum(v___x_188_);
return v___x_189_;
}
}
static lean_object* _init_l_InstL_RW___closed__1(void){
_start:
{
lean_object* v___x_190_; lean_object* v___x_191_; 
v___x_190_ = lean_unsigned_to_nat(9u);
v___x_191_ = lean_nat_to_int(v___x_190_);
return v___x_191_;
}
}
static lean_object* _init_l_InstL_RW___closed__2(void){
_start:
{
lean_object* v___x_192_; lean_object* v___x_193_; 
v___x_192_ = lean_obj_once(&l_InstL_RW___closed__1, &l_InstL_RW___closed__1_once, _init_l_InstL_RW___closed__1);
v___x_193_ = l_Lst_tnum(v___x_192_);
return v___x_193_;
}
}
static lean_object* _init_l_InstL_RW___closed__3(void){
_start:
{
lean_object* v___x_194_; lean_object* v___x_195_; lean_object* v___x_196_; lean_object* v___x_197_; 
v___x_194_ = lean_obj_once(&l_InstL_RW___closed__2, &l_InstL_RW___closed__2_once, _init_l_InstL_RW___closed__2);
v___x_195_ = lean_obj_once(&l_InstL_RW___closed__0, &l_InstL_RW___closed__0_once, _init_l_InstL_RW___closed__0);
v___x_196_ = l_InstL_L3;
v___x_197_ = l_Lst_tset(v___x_196_, v___x_195_, v___x_194_);
return v___x_197_;
}
}
static lean_object* _init_l_InstL_RW___closed__4(void){
_start:
{
lean_object* v___x_198_; lean_object* v___x_199_; lean_object* v___x_200_; 
v___x_198_ = lean_obj_once(&l_InstL_RW___closed__3, &l_InstL_RW___closed__3_once, _init_l_InstL_RW___closed__3);
v___x_199_ = lean_unsigned_to_nat(2u);
v___x_200_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_200_, 0, v___x_199_);
lean_ctor_set(v___x_200_, 1, v___x_198_);
return v___x_200_;
}
}
static lean_object* _init_l_InstL_RW___closed__5(void){
_start:
{
lean_object* v___x_201_; lean_object* v___x_202_; lean_object* v___x_203_; 
v___x_201_ = lean_obj_once(&l_InstL_RW___closed__0, &l_InstL_RW___closed__0_once, _init_l_InstL_RW___closed__0);
v___x_202_ = ((lean_object*)(l_InstL_P___closed__4));
v___x_203_ = l_Lst_tget(v___x_202_, v___x_201_);
return v___x_203_;
}
}
static lean_object* _init_l_InstL_RW___closed__6(void){
_start:
{
lean_object* v___x_204_; lean_object* v___x_205_; lean_object* v___x_206_; 
v___x_204_ = lean_obj_once(&l_InstL_RW___closed__5, &l_InstL_RW___closed__5_once, _init_l_InstL_RW___closed__5);
v___x_205_ = lean_unsigned_to_nat(3u);
v___x_206_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_206_, 0, v___x_205_);
lean_ctor_set(v___x_206_, 1, v___x_204_);
return v___x_206_;
}
}
static lean_object* _init_l_InstL_RW___closed__7(void){
_start:
{
lean_object* v___x_207_; lean_object* v___x_208_; lean_object* v___x_209_; 
v___x_207_ = lean_obj_once(&l_InstL_RW___closed__6, &l_InstL_RW___closed__6_once, _init_l_InstL_RW___closed__6);
v___x_208_ = lean_obj_once(&l_InstL_RW___closed__4, &l_InstL_RW___closed__4_once, _init_l_InstL_RW___closed__4);
v___x_209_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_209_, 0, v___x_208_);
lean_ctor_set(v___x_209_, 1, v___x_207_);
return v___x_209_;
}
}
static lean_object* _init_l_InstL_RW(void){
_start:
{
lean_object* v___x_210_; 
v___x_210_ = lean_obj_once(&l_InstL_RW___closed__7, &l_InstL_RW___closed__7_once, _init_l_InstL_RW___closed__7);
return v___x_210_;
}
}
static lean_object* _init_l_InstL_W2___closed__0(void){
_start:
{
lean_object* v___x_211_; lean_object* v___x_212_; lean_object* v___x_213_; 
v___x_211_ = lean_obj_once(&l_InstL_RW___closed__2, &l_InstL_RW___closed__2_once, _init_l_InstL_RW___closed__2);
v___x_212_ = lean_unsigned_to_nat(3u);
v___x_213_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_213_, 0, v___x_212_);
lean_ctor_set(v___x_213_, 1, v___x_211_);
return v___x_213_;
}
}
static lean_object* _init_l_InstL_W2___closed__1(void){
_start:
{
lean_object* v___x_214_; lean_object* v___x_215_; lean_object* v___x_216_; 
v___x_214_ = ((lean_object*)(l_InstL_W___closed__5));
v___x_215_ = lean_obj_once(&l_InstL_W2___closed__0, &l_InstL_W2___closed__0_once, _init_l_InstL_W2___closed__0);
v___x_216_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_216_, 0, v___x_215_);
lean_ctor_set(v___x_216_, 1, v___x_214_);
return v___x_216_;
}
}
static lean_object* _init_l_InstL_W2(void){
_start:
{
lean_object* v___x_217_; 
v___x_217_ = lean_obj_once(&l_InstL_W2___closed__1, &l_InstL_W2___closed__1_once, _init_l_InstL_W2___closed__1);
return v___x_217_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Obj3(uint8_t builtin);
lean_object* initialize_Lst(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_InstL(uint8_t builtin) {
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
res = initialize_Obj3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Lst(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_InstL_GL = _init_l_InstL_GL();
lean_mark_persistent(l_InstL_GL);
l_InstL_f = _init_l_InstL_f();
lean_mark_persistent(l_InstL_f);
l_InstL_g = _init_l_InstL_g();
lean_mark_persistent(l_InstL_g);
l_InstL_P = _init_l_InstL_P();
lean_mark_persistent(l_InstL_P);
l_InstL_Q = _init_l_InstL_Q();
lean_mark_persistent(l_InstL_Q);
l_InstL_csPQ = _init_l_InstL_csPQ();
lean_mark_persistent(l_InstL_csPQ);
l_InstL_Qbad = _init_l_InstL_Qbad();
lean_mark_persistent(l_InstL_Qbad);
l_InstL_W = _init_l_InstL_W();
lean_mark_persistent(l_InstL_W);
l_InstL_par1 = _init_l_InstL_par1();
lean_mark_persistent(l_InstL_par1);
l_InstL_par2 = _init_l_InstL_par2();
lean_mark_persistent(l_InstL_par2);
l_InstL_L3 = _init_l_InstL_L3();
lean_mark_persistent(l_InstL_L3);
l_InstL_RW = _init_l_InstL_RW();
lean_mark_persistent(l_InstL_RW);
l_InstL_W2 = _init_l_InstL_W2();
lean_mark_persistent(l_InstL_W2);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
