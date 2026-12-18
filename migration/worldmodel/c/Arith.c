// Lean compiler output
// Module: Arith
// Imports: public import Init public meta import Init public import Kernel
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
lean_object* lean_int_add(lean_object*, lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* lean_nat_to_int(lean_object*);
lean_object* lean_mk_empty_array_with_capacity(lean_object*);
lean_object* lean_array_push(lean_object*, lean_object*);
lean_object* lean_int_neg(lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_array_get_size(lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* l_Kernel_getAt___redArg(lean_object*, lean_object*);
lean_object* l_Kernel_sub___boxed(lean_object*, lean_object*, lean_object*);
lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
lean_object* l_Kernel_replaceAt___redArg(lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_c_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_c_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_add_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_add_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_mul_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_mul_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_neg_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_neg_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Arith_instDecidableEqOp_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_instDecidableEqOp_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Arith_instDecidableEqOp(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_instDecidableEqOp___boxed(lean_object*, lean_object*);
static lean_once_cell_t l_Arith_I___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_I___closed__0;
LEAN_EXPORT lean_object* l_Arith_I(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_I___boxed(lean_object*, lean_object*);
static const lean_closure_object l_Arith_Th___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Arith_I___boxed, .m_arity = 2, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Arith_Th___closed__0 = (const lean_object*)&l_Arith_Th___closed__0_value;
LEAN_EXPORT const lean_object* l_Arith_Th = (const lean_object*)&l_Arith_Th___closed__0_value;
LEAN_EXPORT lean_object* l_Arith_v(lean_object*);
LEAN_EXPORT lean_object* l_Arith_lit(lean_object*);
LEAN_EXPORT lean_object* l_Arith_add(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_mul(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_neg(lean_object*);
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_I_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_I_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Arith_eqRule___redArg___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_Arith_eqRule___redArg___lam__0___boxed(lean_object*);
static const lean_closure_object l_Arith_eqRule___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Arith_eqRule___redArg___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Arith_eqRule___redArg___closed__0 = (const lean_object*)&l_Arith_eqRule___redArg___closed__0_value;
LEAN_EXPORT lean_object* l_Arith_eqRule___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_eqRule(lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_Arith_addComm___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Arith_addComm___closed__0 = (const lean_object*)&l_Arith_addComm___closed__0_value;
static const lean_ctor_object l_Arith_addComm___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_Arith_addComm___closed__1 = (const lean_object*)&l_Arith_addComm___closed__1_value;
static lean_once_cell_t l_Arith_addComm___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addComm___closed__2;
static lean_once_cell_t l_Arith_addComm___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addComm___closed__3;
static lean_once_cell_t l_Arith_addComm___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addComm___closed__4;
LEAN_EXPORT lean_object* l_Arith_addComm;
static const lean_ctor_object l_Arith_addAssoc___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_Arith_addAssoc___closed__0 = (const lean_object*)&l_Arith_addAssoc___closed__0_value;
static lean_once_cell_t l_Arith_addAssoc___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addAssoc___closed__1;
static lean_once_cell_t l_Arith_addAssoc___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addAssoc___closed__2;
static lean_once_cell_t l_Arith_addAssoc___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addAssoc___closed__3;
static lean_once_cell_t l_Arith_addAssoc___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addAssoc___closed__4;
LEAN_EXPORT lean_object* l_Arith_addAssoc;
static lean_once_cell_t l_Arith_addZero___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addZero___closed__0;
static lean_once_cell_t l_Arith_addZero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addZero___closed__1;
static lean_once_cell_t l_Arith_addZero___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addZero___closed__2;
LEAN_EXPORT lean_object* l_Arith_addZero;
static lean_once_cell_t l_Arith_mulComm___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulComm___closed__0;
static lean_once_cell_t l_Arith_mulComm___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulComm___closed__1;
static lean_once_cell_t l_Arith_mulComm___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulComm___closed__2;
LEAN_EXPORT lean_object* l_Arith_mulComm;
static lean_once_cell_t l_Arith_mulAssoc___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulAssoc___closed__0;
static lean_once_cell_t l_Arith_mulAssoc___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulAssoc___closed__1;
static lean_once_cell_t l_Arith_mulAssoc___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulAssoc___closed__2;
static lean_once_cell_t l_Arith_mulAssoc___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulAssoc___closed__3;
LEAN_EXPORT lean_object* l_Arith_mulAssoc;
static lean_once_cell_t l_Arith_mulOne___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulOne___closed__0;
static lean_once_cell_t l_Arith_mulOne___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulOne___closed__1;
static lean_once_cell_t l_Arith_mulOne___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulOne___closed__2;
static lean_once_cell_t l_Arith_mulOne___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulOne___closed__3;
LEAN_EXPORT lean_object* l_Arith_mulOne;
static lean_once_cell_t l_Arith_mulZero___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulZero___closed__0;
static lean_once_cell_t l_Arith_mulZero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_mulZero___closed__1;
LEAN_EXPORT lean_object* l_Arith_mulZero;
static lean_once_cell_t l_Arith_distrib___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_distrib___closed__0;
static lean_once_cell_t l_Arith_distrib___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_distrib___closed__1;
static lean_once_cell_t l_Arith_distrib___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_distrib___closed__2;
static lean_once_cell_t l_Arith_distrib___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_distrib___closed__3;
LEAN_EXPORT lean_object* l_Arith_distrib;
static lean_once_cell_t l_Arith_negNeg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_negNeg___closed__0;
static lean_once_cell_t l_Arith_negNeg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_negNeg___closed__1;
static lean_once_cell_t l_Arith_negNeg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_negNeg___closed__2;
LEAN_EXPORT lean_object* l_Arith_negNeg;
static lean_once_cell_t l_Arith_addNeg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addNeg___closed__0;
static lean_once_cell_t l_Arith_addNeg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_addNeg___closed__1;
LEAN_EXPORT lean_object* l_Arith_addNeg;
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_foldAdd_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_foldAdd_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Arith_foldAdd___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_Arith_foldAdd___lam__0___boxed(lean_object*);
static const lean_closure_object l_Arith_foldAdd___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Arith_foldAdd___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Arith_foldAdd___closed__0 = (const lean_object*)&l_Arith_foldAdd___closed__0_value;
static lean_once_cell_t l_Arith_foldAdd___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_foldAdd___closed__1;
LEAN_EXPORT lean_object* l_Arith_foldAdd;
LEAN_EXPORT uint8_t l_Arith_foldMul___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_Arith_foldMul___lam__0___boxed(lean_object*);
static const lean_closure_object l_Arith_foldMul___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Arith_foldMul___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Arith_foldMul___closed__0 = (const lean_object*)&l_Arith_foldMul___closed__0_value;
static lean_once_cell_t l_Arith_foldMul___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_foldMul___closed__1;
LEAN_EXPORT lean_object* l_Arith_foldMul;
static lean_once_cell_t l_Arith_rules___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Arith_rules___closed__0;
LEAN_EXPORT lean_object* l_Arith_rules;
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1_spec__3(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1_spec__3___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Arith_check_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Arith_check_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Arith_check(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_check___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Arith_check_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Arith_check_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Arith_Op_ctorIdx___impl(lean_object* v_x_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_obj_tag_nat(v_x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_ctorIdx___impl___boxed(lean_object* v_x_3_){
_start:
{
lean_object* v_res_4_; 
v_res_4_ = l_Arith_Op_ctorIdx___impl(v_x_3_);
lean_dec(v_x_3_);
return v_res_4_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_ctorElim___redArg(lean_object* v_t_5_, lean_object* v_k_6_){
_start:
{
if (lean_obj_tag(v_t_5_) == 0)
{
lean_object* v_a_7_; lean_object* v___x_8_; 
v_a_7_ = lean_ctor_get(v_t_5_, 0);
lean_inc(v_a_7_);
lean_dec_ref_known(v_t_5_, 1);
v___x_8_ = lean_apply_1(v_k_6_, v_a_7_);
return v___x_8_;
}
else
{
lean_dec(v_t_5_);
return v_k_6_;
}
}
}
LEAN_EXPORT lean_object* l_Arith_Op_ctorElim(lean_object* v_motive_9_, lean_object* v_ctorIdx_10_, lean_object* v_t_11_, lean_object* v_h_12_, lean_object* v_k_13_){
_start:
{
lean_object* v___x_14_; 
v___x_14_ = l_Arith_Op_ctorElim___redArg(v_t_11_, v_k_13_);
return v___x_14_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_ctorElim___boxed(lean_object* v_motive_15_, lean_object* v_ctorIdx_16_, lean_object* v_t_17_, lean_object* v_h_18_, lean_object* v_k_19_){
_start:
{
lean_object* v_res_20_; 
v_res_20_ = l_Arith_Op_ctorElim(v_motive_15_, v_ctorIdx_16_, v_t_17_, v_h_18_, v_k_19_);
lean_dec(v_ctorIdx_16_);
return v_res_20_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_c_elim___redArg(lean_object* v_t_21_, lean_object* v_c_22_){
_start:
{
lean_object* v___x_23_; 
v___x_23_ = l_Arith_Op_ctorElim___redArg(v_t_21_, v_c_22_);
return v___x_23_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_c_elim(lean_object* v_motive_24_, lean_object* v_t_25_, lean_object* v_h_26_, lean_object* v_c_27_){
_start:
{
lean_object* v___x_28_; 
v___x_28_ = l_Arith_Op_ctorElim___redArg(v_t_25_, v_c_27_);
return v___x_28_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_add_elim___redArg(lean_object* v_t_29_, lean_object* v_add_30_){
_start:
{
lean_object* v___x_31_; 
v___x_31_ = l_Arith_Op_ctorElim___redArg(v_t_29_, v_add_30_);
return v___x_31_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_add_elim(lean_object* v_motive_32_, lean_object* v_t_33_, lean_object* v_h_34_, lean_object* v_add_35_){
_start:
{
lean_object* v___x_36_; 
v___x_36_ = l_Arith_Op_ctorElim___redArg(v_t_33_, v_add_35_);
return v___x_36_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_mul_elim___redArg(lean_object* v_t_37_, lean_object* v_mul_38_){
_start:
{
lean_object* v___x_39_; 
v___x_39_ = l_Arith_Op_ctorElim___redArg(v_t_37_, v_mul_38_);
return v___x_39_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_mul_elim(lean_object* v_motive_40_, lean_object* v_t_41_, lean_object* v_h_42_, lean_object* v_mul_43_){
_start:
{
lean_object* v___x_44_; 
v___x_44_ = l_Arith_Op_ctorElim___redArg(v_t_41_, v_mul_43_);
return v___x_44_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_neg_elim___redArg(lean_object* v_t_45_, lean_object* v_neg_46_){
_start:
{
lean_object* v___x_47_; 
v___x_47_ = l_Arith_Op_ctorElim___redArg(v_t_45_, v_neg_46_);
return v___x_47_;
}
}
LEAN_EXPORT lean_object* l_Arith_Op_neg_elim(lean_object* v_motive_48_, lean_object* v_t_49_, lean_object* v_h_50_, lean_object* v_neg_51_){
_start:
{
lean_object* v___x_52_; 
v___x_52_ = l_Arith_Op_ctorElim___redArg(v_t_49_, v_neg_51_);
return v___x_52_;
}
}
LEAN_EXPORT uint8_t l_Arith_instDecidableEqOp_decEq(lean_object* v_x_53_, lean_object* v_x_54_){
_start:
{
switch(lean_obj_tag(v_x_53_))
{
case 0:
{
if (lean_obj_tag(v_x_54_) == 0)
{
lean_object* v_a_55_; lean_object* v_a_56_; uint8_t v___x_57_; 
v_a_55_ = lean_ctor_get(v_x_53_, 0);
v_a_56_ = lean_ctor_get(v_x_54_, 0);
v___x_57_ = lean_int_dec_eq(v_a_55_, v_a_56_);
return v___x_57_;
}
else
{
uint8_t v___x_58_; 
v___x_58_ = 0;
return v___x_58_;
}
}
case 1:
{
if (lean_obj_tag(v_x_54_) == 1)
{
uint8_t v___x_59_; 
v___x_59_ = 1;
return v___x_59_;
}
else
{
uint8_t v___x_60_; 
v___x_60_ = 0;
return v___x_60_;
}
}
case 2:
{
if (lean_obj_tag(v_x_54_) == 2)
{
uint8_t v___x_61_; 
v___x_61_ = 1;
return v___x_61_;
}
else
{
uint8_t v___x_62_; 
v___x_62_ = 0;
return v___x_62_;
}
}
default: 
{
if (lean_obj_tag(v_x_54_) == 3)
{
uint8_t v___x_63_; 
v___x_63_ = 1;
return v___x_63_;
}
else
{
uint8_t v___x_64_; 
v___x_64_ = 0;
return v___x_64_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Arith_instDecidableEqOp_decEq___boxed(lean_object* v_x_65_, lean_object* v_x_66_){
_start:
{
uint8_t v_res_67_; lean_object* v_r_68_; 
v_res_67_ = l_Arith_instDecidableEqOp_decEq(v_x_65_, v_x_66_);
lean_dec(v_x_66_);
lean_dec(v_x_65_);
v_r_68_ = lean_box(v_res_67_);
return v_r_68_;
}
}
LEAN_EXPORT uint8_t l_Arith_instDecidableEqOp(lean_object* v_x_69_, lean_object* v_x_70_){
_start:
{
uint8_t v___x_71_; 
v___x_71_ = l_Arith_instDecidableEqOp_decEq(v_x_69_, v_x_70_);
return v___x_71_;
}
}
LEAN_EXPORT lean_object* l_Arith_instDecidableEqOp___boxed(lean_object* v_x_72_, lean_object* v_x_73_){
_start:
{
uint8_t v_res_74_; lean_object* v_r_75_; 
v_res_74_ = l_Arith_instDecidableEqOp(v_x_72_, v_x_73_);
lean_dec(v_x_73_);
lean_dec(v_x_72_);
v_r_75_ = lean_box(v_res_74_);
return v_r_75_;
}
}
static lean_object* _init_l_Arith_I___closed__0(void){
_start:
{
lean_object* v___x_76_; lean_object* v___x_77_; 
v___x_76_ = lean_unsigned_to_nat(0u);
v___x_77_ = lean_nat_to_int(v___x_76_);
return v___x_77_;
}
}
LEAN_EXPORT lean_object* l_Arith_I(lean_object* v_x_78_, lean_object* v_x_79_){
_start:
{
switch(lean_obj_tag(v_x_78_))
{
case 0:
{
lean_object* v_a_82_; 
v_a_82_ = lean_ctor_get(v_x_78_, 0);
lean_inc(v_a_82_);
return v_a_82_;
}
case 1:
{
if (lean_obj_tag(v_x_79_) == 1)
{
lean_object* v_tail_83_; 
v_tail_83_ = lean_ctor_get(v_x_79_, 1);
if (lean_obj_tag(v_tail_83_) == 1)
{
lean_object* v_tail_84_; 
v_tail_84_ = lean_ctor_get(v_tail_83_, 1);
if (lean_obj_tag(v_tail_84_) == 0)
{
lean_object* v_head_85_; lean_object* v_head_86_; lean_object* v___x_87_; 
v_head_85_ = lean_ctor_get(v_x_79_, 0);
v_head_86_ = lean_ctor_get(v_tail_83_, 0);
v___x_87_ = lean_int_add(v_head_85_, v_head_86_);
return v___x_87_;
}
else
{
goto v___jp_80_;
}
}
else
{
goto v___jp_80_;
}
}
else
{
goto v___jp_80_;
}
}
case 2:
{
if (lean_obj_tag(v_x_79_) == 1)
{
lean_object* v_tail_88_; 
v_tail_88_ = lean_ctor_get(v_x_79_, 1);
if (lean_obj_tag(v_tail_88_) == 1)
{
lean_object* v_tail_89_; 
v_tail_89_ = lean_ctor_get(v_tail_88_, 1);
if (lean_obj_tag(v_tail_89_) == 0)
{
lean_object* v_head_90_; lean_object* v_head_91_; lean_object* v___x_92_; 
v_head_90_ = lean_ctor_get(v_x_79_, 0);
v_head_91_ = lean_ctor_get(v_tail_88_, 0);
v___x_92_ = lean_int_mul(v_head_90_, v_head_91_);
return v___x_92_;
}
else
{
goto v___jp_80_;
}
}
else
{
goto v___jp_80_;
}
}
else
{
goto v___jp_80_;
}
}
default: 
{
if (lean_obj_tag(v_x_79_) == 1)
{
lean_object* v_tail_93_; 
v_tail_93_ = lean_ctor_get(v_x_79_, 1);
if (lean_obj_tag(v_tail_93_) == 0)
{
lean_object* v_head_94_; lean_object* v___x_95_; 
v_head_94_ = lean_ctor_get(v_x_79_, 0);
v___x_95_ = lean_int_neg(v_head_94_);
return v___x_95_;
}
else
{
goto v___jp_80_;
}
}
else
{
goto v___jp_80_;
}
}
}
v___jp_80_:
{
lean_object* v___x_81_; 
v___x_81_ = lean_obj_once(&l_Arith_I___closed__0, &l_Arith_I___closed__0_once, _init_l_Arith_I___closed__0);
return v___x_81_;
}
}
}
LEAN_EXPORT lean_object* l_Arith_I___boxed(lean_object* v_x_96_, lean_object* v_x_97_){
_start:
{
lean_object* v_res_98_; 
v_res_98_ = l_Arith_I(v_x_96_, v_x_97_);
lean_dec(v_x_97_);
lean_dec(v_x_96_);
return v_res_98_;
}
}
LEAN_EXPORT lean_object* l_Arith_v(lean_object* v_i_101_){
_start:
{
lean_object* v___x_102_; 
v___x_102_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_102_, 0, v_i_101_);
return v___x_102_;
}
}
LEAN_EXPORT lean_object* l_Arith_lit(lean_object* v_n_103_){
_start:
{
lean_object* v___x_104_; lean_object* v___x_105_; lean_object* v___x_106_; 
v___x_104_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_104_, 0, v_n_103_);
v___x_105_ = lean_box(0);
v___x_106_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_106_, 0, v___x_104_);
lean_ctor_set(v___x_106_, 1, v___x_105_);
return v___x_106_;
}
}
LEAN_EXPORT lean_object* l_Arith_add(lean_object* v_a_107_, lean_object* v_b_108_){
_start:
{
lean_object* v___x_109_; lean_object* v___x_110_; lean_object* v___x_111_; lean_object* v___x_112_; lean_object* v___x_113_; 
v___x_109_ = lean_box(1);
v___x_110_ = lean_box(0);
v___x_111_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_111_, 0, v_b_108_);
lean_ctor_set(v___x_111_, 1, v___x_110_);
v___x_112_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_112_, 0, v_a_107_);
lean_ctor_set(v___x_112_, 1, v___x_111_);
v___x_113_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_113_, 0, v___x_109_);
lean_ctor_set(v___x_113_, 1, v___x_112_);
return v___x_113_;
}
}
LEAN_EXPORT lean_object* l_Arith_mul(lean_object* v_a_114_, lean_object* v_b_115_){
_start:
{
lean_object* v___x_116_; lean_object* v___x_117_; lean_object* v___x_118_; lean_object* v___x_119_; lean_object* v___x_120_; 
v___x_116_ = lean_box(2);
v___x_117_ = lean_box(0);
v___x_118_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_118_, 0, v_b_115_);
lean_ctor_set(v___x_118_, 1, v___x_117_);
v___x_119_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_119_, 0, v_a_114_);
lean_ctor_set(v___x_119_, 1, v___x_118_);
v___x_120_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_120_, 0, v___x_116_);
lean_ctor_set(v___x_120_, 1, v___x_119_);
return v___x_120_;
}
}
LEAN_EXPORT lean_object* l_Arith_neg(lean_object* v_a_121_){
_start:
{
lean_object* v___x_122_; lean_object* v___x_123_; lean_object* v___x_124_; lean_object* v___x_125_; 
v___x_122_ = lean_box(3);
v___x_123_ = lean_box(0);
v___x_124_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_124_, 0, v_a_121_);
lean_ctor_set(v___x_124_, 1, v___x_123_);
v___x_125_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_125_, 0, v___x_122_);
lean_ctor_set(v___x_125_, 1, v___x_124_);
return v___x_125_;
}
}
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_I_match__1_splitter___redArg(lean_object* v_x_126_, lean_object* v_x_127_, lean_object* v_h__1_128_, lean_object* v_h__2_129_, lean_object* v_h__3_130_, lean_object* v_h__4_131_, lean_object* v_h__5_132_, lean_object* v_h__6_133_, lean_object* v_h__7_134_){
_start:
{
switch(lean_obj_tag(v_x_126_))
{
case 0:
{
lean_object* v_a_135_; lean_object* v___x_136_; 
lean_dec(v_h__7_134_);
lean_dec(v_h__6_133_);
lean_dec(v_h__5_132_);
lean_dec(v_h__4_131_);
lean_dec(v_h__3_130_);
lean_dec(v_h__2_129_);
v_a_135_ = lean_ctor_get(v_x_126_, 0);
lean_inc(v_a_135_);
lean_dec_ref_known(v_x_126_, 1);
v___x_136_ = lean_apply_2(v_h__1_128_, v_a_135_, v_x_127_);
return v___x_136_;
}
case 1:
{
lean_dec(v_h__7_134_);
lean_dec(v_h__6_133_);
lean_dec(v_h__5_132_);
lean_dec(v_h__4_131_);
lean_dec(v_h__1_128_);
if (lean_obj_tag(v_x_127_) == 1)
{
lean_object* v_tail_137_; 
v_tail_137_ = lean_ctor_get(v_x_127_, 1);
if (lean_obj_tag(v_tail_137_) == 1)
{
lean_object* v_tail_138_; 
v_tail_138_ = lean_ctor_get(v_tail_137_, 1);
if (lean_obj_tag(v_tail_138_) == 0)
{
lean_object* v_head_139_; lean_object* v_head_140_; lean_object* v___x_141_; 
lean_inc_ref(v_tail_137_);
lean_dec(v_h__3_130_);
v_head_139_ = lean_ctor_get(v_x_127_, 0);
lean_inc(v_head_139_);
lean_dec_ref_known(v_x_127_, 2);
v_head_140_ = lean_ctor_get(v_tail_137_, 0);
lean_inc(v_head_140_);
lean_dec_ref_known(v_tail_137_, 2);
v___x_141_ = lean_apply_2(v_h__2_129_, v_head_139_, v_head_140_);
return v___x_141_;
}
else
{
lean_object* v___x_142_; 
lean_dec(v_h__2_129_);
v___x_142_ = lean_apply_2(v_h__3_130_, v_x_127_, lean_box(0));
return v___x_142_;
}
}
else
{
lean_object* v___x_143_; 
lean_dec(v_h__2_129_);
v___x_143_ = lean_apply_2(v_h__3_130_, v_x_127_, lean_box(0));
return v___x_143_;
}
}
else
{
lean_object* v___x_144_; 
lean_dec(v_h__2_129_);
v___x_144_ = lean_apply_2(v_h__3_130_, v_x_127_, lean_box(0));
return v___x_144_;
}
}
case 2:
{
lean_dec(v_h__7_134_);
lean_dec(v_h__6_133_);
lean_dec(v_h__3_130_);
lean_dec(v_h__2_129_);
lean_dec(v_h__1_128_);
if (lean_obj_tag(v_x_127_) == 1)
{
lean_object* v_tail_145_; 
v_tail_145_ = lean_ctor_get(v_x_127_, 1);
if (lean_obj_tag(v_tail_145_) == 1)
{
lean_object* v_tail_146_; 
v_tail_146_ = lean_ctor_get(v_tail_145_, 1);
if (lean_obj_tag(v_tail_146_) == 0)
{
lean_object* v_head_147_; lean_object* v_head_148_; lean_object* v___x_149_; 
lean_inc_ref(v_tail_145_);
lean_dec(v_h__5_132_);
v_head_147_ = lean_ctor_get(v_x_127_, 0);
lean_inc(v_head_147_);
lean_dec_ref_known(v_x_127_, 2);
v_head_148_ = lean_ctor_get(v_tail_145_, 0);
lean_inc(v_head_148_);
lean_dec_ref_known(v_tail_145_, 2);
v___x_149_ = lean_apply_2(v_h__4_131_, v_head_147_, v_head_148_);
return v___x_149_;
}
else
{
lean_object* v___x_150_; 
lean_dec(v_h__4_131_);
v___x_150_ = lean_apply_2(v_h__5_132_, v_x_127_, lean_box(0));
return v___x_150_;
}
}
else
{
lean_object* v___x_151_; 
lean_dec(v_h__4_131_);
v___x_151_ = lean_apply_2(v_h__5_132_, v_x_127_, lean_box(0));
return v___x_151_;
}
}
else
{
lean_object* v___x_152_; 
lean_dec(v_h__4_131_);
v___x_152_ = lean_apply_2(v_h__5_132_, v_x_127_, lean_box(0));
return v___x_152_;
}
}
default: 
{
lean_dec(v_h__5_132_);
lean_dec(v_h__4_131_);
lean_dec(v_h__3_130_);
lean_dec(v_h__2_129_);
lean_dec(v_h__1_128_);
if (lean_obj_tag(v_x_127_) == 1)
{
lean_object* v_tail_153_; 
v_tail_153_ = lean_ctor_get(v_x_127_, 1);
if (lean_obj_tag(v_tail_153_) == 0)
{
lean_object* v_head_154_; lean_object* v___x_155_; 
lean_dec(v_h__7_134_);
v_head_154_ = lean_ctor_get(v_x_127_, 0);
lean_inc(v_head_154_);
lean_dec_ref_known(v_x_127_, 2);
v___x_155_ = lean_apply_1(v_h__6_133_, v_head_154_);
return v___x_155_;
}
else
{
lean_object* v___x_156_; 
lean_dec(v_h__6_133_);
v___x_156_ = lean_apply_2(v_h__7_134_, v_x_127_, lean_box(0));
return v___x_156_;
}
}
else
{
lean_object* v___x_157_; 
lean_dec(v_h__6_133_);
v___x_157_ = lean_apply_2(v_h__7_134_, v_x_127_, lean_box(0));
return v___x_157_;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_I_match__1_splitter(lean_object* v_motive_158_, lean_object* v_x_159_, lean_object* v_x_160_, lean_object* v_h__1_161_, lean_object* v_h__2_162_, lean_object* v_h__3_163_, lean_object* v_h__4_164_, lean_object* v_h__5_165_, lean_object* v_h__6_166_, lean_object* v_h__7_167_){
_start:
{
switch(lean_obj_tag(v_x_159_))
{
case 0:
{
lean_object* v_a_168_; lean_object* v___x_169_; 
lean_dec(v_h__7_167_);
lean_dec(v_h__6_166_);
lean_dec(v_h__5_165_);
lean_dec(v_h__4_164_);
lean_dec(v_h__3_163_);
lean_dec(v_h__2_162_);
v_a_168_ = lean_ctor_get(v_x_159_, 0);
lean_inc(v_a_168_);
lean_dec_ref_known(v_x_159_, 1);
v___x_169_ = lean_apply_2(v_h__1_161_, v_a_168_, v_x_160_);
return v___x_169_;
}
case 1:
{
lean_dec(v_h__7_167_);
lean_dec(v_h__6_166_);
lean_dec(v_h__5_165_);
lean_dec(v_h__4_164_);
lean_dec(v_h__1_161_);
if (lean_obj_tag(v_x_160_) == 1)
{
lean_object* v_tail_170_; 
v_tail_170_ = lean_ctor_get(v_x_160_, 1);
if (lean_obj_tag(v_tail_170_) == 1)
{
lean_object* v_tail_171_; 
v_tail_171_ = lean_ctor_get(v_tail_170_, 1);
if (lean_obj_tag(v_tail_171_) == 0)
{
lean_object* v_head_172_; lean_object* v_head_173_; lean_object* v___x_174_; 
lean_inc_ref(v_tail_170_);
lean_dec(v_h__3_163_);
v_head_172_ = lean_ctor_get(v_x_160_, 0);
lean_inc(v_head_172_);
lean_dec_ref_known(v_x_160_, 2);
v_head_173_ = lean_ctor_get(v_tail_170_, 0);
lean_inc(v_head_173_);
lean_dec_ref_known(v_tail_170_, 2);
v___x_174_ = lean_apply_2(v_h__2_162_, v_head_172_, v_head_173_);
return v___x_174_;
}
else
{
lean_object* v___x_175_; 
lean_dec(v_h__2_162_);
v___x_175_ = lean_apply_2(v_h__3_163_, v_x_160_, lean_box(0));
return v___x_175_;
}
}
else
{
lean_object* v___x_176_; 
lean_dec(v_h__2_162_);
v___x_176_ = lean_apply_2(v_h__3_163_, v_x_160_, lean_box(0));
return v___x_176_;
}
}
else
{
lean_object* v___x_177_; 
lean_dec(v_h__2_162_);
v___x_177_ = lean_apply_2(v_h__3_163_, v_x_160_, lean_box(0));
return v___x_177_;
}
}
case 2:
{
lean_dec(v_h__7_167_);
lean_dec(v_h__6_166_);
lean_dec(v_h__3_163_);
lean_dec(v_h__2_162_);
lean_dec(v_h__1_161_);
if (lean_obj_tag(v_x_160_) == 1)
{
lean_object* v_tail_178_; 
v_tail_178_ = lean_ctor_get(v_x_160_, 1);
if (lean_obj_tag(v_tail_178_) == 1)
{
lean_object* v_tail_179_; 
v_tail_179_ = lean_ctor_get(v_tail_178_, 1);
if (lean_obj_tag(v_tail_179_) == 0)
{
lean_object* v_head_180_; lean_object* v_head_181_; lean_object* v___x_182_; 
lean_inc_ref(v_tail_178_);
lean_dec(v_h__5_165_);
v_head_180_ = lean_ctor_get(v_x_160_, 0);
lean_inc(v_head_180_);
lean_dec_ref_known(v_x_160_, 2);
v_head_181_ = lean_ctor_get(v_tail_178_, 0);
lean_inc(v_head_181_);
lean_dec_ref_known(v_tail_178_, 2);
v___x_182_ = lean_apply_2(v_h__4_164_, v_head_180_, v_head_181_);
return v___x_182_;
}
else
{
lean_object* v___x_183_; 
lean_dec(v_h__4_164_);
v___x_183_ = lean_apply_2(v_h__5_165_, v_x_160_, lean_box(0));
return v___x_183_;
}
}
else
{
lean_object* v___x_184_; 
lean_dec(v_h__4_164_);
v___x_184_ = lean_apply_2(v_h__5_165_, v_x_160_, lean_box(0));
return v___x_184_;
}
}
else
{
lean_object* v___x_185_; 
lean_dec(v_h__4_164_);
v___x_185_ = lean_apply_2(v_h__5_165_, v_x_160_, lean_box(0));
return v___x_185_;
}
}
default: 
{
lean_dec(v_h__5_165_);
lean_dec(v_h__4_164_);
lean_dec(v_h__3_163_);
lean_dec(v_h__2_162_);
lean_dec(v_h__1_161_);
if (lean_obj_tag(v_x_160_) == 1)
{
lean_object* v_tail_186_; 
v_tail_186_ = lean_ctor_get(v_x_160_, 1);
if (lean_obj_tag(v_tail_186_) == 0)
{
lean_object* v_head_187_; lean_object* v___x_188_; 
lean_dec(v_h__7_167_);
v_head_187_ = lean_ctor_get(v_x_160_, 0);
lean_inc(v_head_187_);
lean_dec_ref_known(v_x_160_, 2);
v___x_188_ = lean_apply_1(v_h__6_166_, v_head_187_);
return v___x_188_;
}
else
{
lean_object* v___x_189_; 
lean_dec(v_h__6_166_);
v___x_189_ = lean_apply_2(v_h__7_167_, v_x_160_, lean_box(0));
return v___x_189_;
}
}
else
{
lean_object* v___x_190_; 
lean_dec(v_h__6_166_);
v___x_190_ = lean_apply_2(v_h__7_167_, v_x_160_, lean_box(0));
return v___x_190_;
}
}
}
}
}
LEAN_EXPORT uint8_t l_Arith_eqRule___redArg___lam__0(lean_object* v_x_191_){
_start:
{
uint8_t v___x_192_; 
v___x_192_ = 1;
return v___x_192_;
}
}
LEAN_EXPORT lean_object* l_Arith_eqRule___redArg___lam__0___boxed(lean_object* v_x_193_){
_start:
{
uint8_t v_res_194_; lean_object* v_r_195_; 
v_res_194_ = l_Arith_eqRule___redArg___lam__0(v_x_193_);
lean_dec(v_x_193_);
v_r_195_ = lean_box(v_res_194_);
return v_r_195_;
}
}
LEAN_EXPORT lean_object* l_Arith_eqRule___redArg(lean_object* v_lhs_197_, lean_object* v_rhs_198_){
_start:
{
lean_object* v___f_199_; lean_object* v___x_200_; 
v___f_199_ = ((lean_object*)(l_Arith_eqRule___redArg___closed__0));
v___x_200_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_200_, 0, v_lhs_197_);
lean_ctor_set(v___x_200_, 1, v_rhs_198_);
lean_ctor_set(v___x_200_, 2, v___f_199_);
return v___x_200_;
}
}
LEAN_EXPORT lean_object* l_Arith_eqRule(lean_object* v_lhs_201_, lean_object* v_rhs_202_, lean_object* v_h_203_){
_start:
{
lean_object* v___x_204_; 
v___x_204_ = l_Arith_eqRule___redArg(v_lhs_201_, v_rhs_202_);
return v___x_204_;
}
}
static lean_object* _init_l_Arith_addComm___closed__2(void){
_start:
{
lean_object* v___x_209_; lean_object* v___x_210_; lean_object* v___x_211_; 
v___x_209_ = ((lean_object*)(l_Arith_addComm___closed__1));
v___x_210_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_211_ = l_Arith_add(v___x_210_, v___x_209_);
return v___x_211_;
}
}
static lean_object* _init_l_Arith_addComm___closed__3(void){
_start:
{
lean_object* v___x_212_; lean_object* v___x_213_; lean_object* v___x_214_; 
v___x_212_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_213_ = ((lean_object*)(l_Arith_addComm___closed__1));
v___x_214_ = l_Arith_add(v___x_213_, v___x_212_);
return v___x_214_;
}
}
static lean_object* _init_l_Arith_addComm___closed__4(void){
_start:
{
lean_object* v___x_215_; lean_object* v___x_216_; lean_object* v___x_217_; 
v___x_215_ = lean_obj_once(&l_Arith_addComm___closed__3, &l_Arith_addComm___closed__3_once, _init_l_Arith_addComm___closed__3);
v___x_216_ = lean_obj_once(&l_Arith_addComm___closed__2, &l_Arith_addComm___closed__2_once, _init_l_Arith_addComm___closed__2);
v___x_217_ = l_Arith_eqRule___redArg(v___x_216_, v___x_215_);
return v___x_217_;
}
}
static lean_object* _init_l_Arith_addComm(void){
_start:
{
lean_object* v___x_218_; 
v___x_218_ = lean_obj_once(&l_Arith_addComm___closed__4, &l_Arith_addComm___closed__4_once, _init_l_Arith_addComm___closed__4);
return v___x_218_;
}
}
static lean_object* _init_l_Arith_addAssoc___closed__1(void){
_start:
{
lean_object* v___x_221_; lean_object* v___x_222_; lean_object* v___x_223_; 
v___x_221_ = ((lean_object*)(l_Arith_addAssoc___closed__0));
v___x_222_ = lean_obj_once(&l_Arith_addComm___closed__2, &l_Arith_addComm___closed__2_once, _init_l_Arith_addComm___closed__2);
v___x_223_ = l_Arith_add(v___x_222_, v___x_221_);
return v___x_223_;
}
}
static lean_object* _init_l_Arith_addAssoc___closed__2(void){
_start:
{
lean_object* v___x_224_; lean_object* v___x_225_; lean_object* v___x_226_; 
v___x_224_ = ((lean_object*)(l_Arith_addAssoc___closed__0));
v___x_225_ = ((lean_object*)(l_Arith_addComm___closed__1));
v___x_226_ = l_Arith_add(v___x_225_, v___x_224_);
return v___x_226_;
}
}
static lean_object* _init_l_Arith_addAssoc___closed__3(void){
_start:
{
lean_object* v___x_227_; lean_object* v___x_228_; lean_object* v___x_229_; 
v___x_227_ = lean_obj_once(&l_Arith_addAssoc___closed__2, &l_Arith_addAssoc___closed__2_once, _init_l_Arith_addAssoc___closed__2);
v___x_228_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_229_ = l_Arith_add(v___x_228_, v___x_227_);
return v___x_229_;
}
}
static lean_object* _init_l_Arith_addAssoc___closed__4(void){
_start:
{
lean_object* v___x_230_; lean_object* v___x_231_; lean_object* v___x_232_; 
v___x_230_ = lean_obj_once(&l_Arith_addAssoc___closed__3, &l_Arith_addAssoc___closed__3_once, _init_l_Arith_addAssoc___closed__3);
v___x_231_ = lean_obj_once(&l_Arith_addAssoc___closed__1, &l_Arith_addAssoc___closed__1_once, _init_l_Arith_addAssoc___closed__1);
v___x_232_ = l_Arith_eqRule___redArg(v___x_231_, v___x_230_);
return v___x_232_;
}
}
static lean_object* _init_l_Arith_addAssoc(void){
_start:
{
lean_object* v___x_233_; 
v___x_233_ = lean_obj_once(&l_Arith_addAssoc___closed__4, &l_Arith_addAssoc___closed__4_once, _init_l_Arith_addAssoc___closed__4);
return v___x_233_;
}
}
static lean_object* _init_l_Arith_addZero___closed__0(void){
_start:
{
lean_object* v___x_234_; lean_object* v___x_235_; 
v___x_234_ = lean_obj_once(&l_Arith_I___closed__0, &l_Arith_I___closed__0_once, _init_l_Arith_I___closed__0);
v___x_235_ = l_Arith_lit(v___x_234_);
return v___x_235_;
}
}
static lean_object* _init_l_Arith_addZero___closed__1(void){
_start:
{
lean_object* v___x_236_; lean_object* v___x_237_; lean_object* v___x_238_; 
v___x_236_ = lean_obj_once(&l_Arith_addZero___closed__0, &l_Arith_addZero___closed__0_once, _init_l_Arith_addZero___closed__0);
v___x_237_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_238_ = l_Arith_add(v___x_237_, v___x_236_);
return v___x_238_;
}
}
static lean_object* _init_l_Arith_addZero___closed__2(void){
_start:
{
lean_object* v___x_239_; lean_object* v___x_240_; lean_object* v___x_241_; 
v___x_239_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_240_ = lean_obj_once(&l_Arith_addZero___closed__1, &l_Arith_addZero___closed__1_once, _init_l_Arith_addZero___closed__1);
v___x_241_ = l_Arith_eqRule___redArg(v___x_240_, v___x_239_);
return v___x_241_;
}
}
static lean_object* _init_l_Arith_addZero(void){
_start:
{
lean_object* v___x_242_; 
v___x_242_ = lean_obj_once(&l_Arith_addZero___closed__2, &l_Arith_addZero___closed__2_once, _init_l_Arith_addZero___closed__2);
return v___x_242_;
}
}
static lean_object* _init_l_Arith_mulComm___closed__0(void){
_start:
{
lean_object* v___x_243_; lean_object* v___x_244_; lean_object* v___x_245_; 
v___x_243_ = ((lean_object*)(l_Arith_addComm___closed__1));
v___x_244_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_245_ = l_Arith_mul(v___x_244_, v___x_243_);
return v___x_245_;
}
}
static lean_object* _init_l_Arith_mulComm___closed__1(void){
_start:
{
lean_object* v___x_246_; lean_object* v___x_247_; lean_object* v___x_248_; 
v___x_246_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_247_ = ((lean_object*)(l_Arith_addComm___closed__1));
v___x_248_ = l_Arith_mul(v___x_247_, v___x_246_);
return v___x_248_;
}
}
static lean_object* _init_l_Arith_mulComm___closed__2(void){
_start:
{
lean_object* v___x_249_; lean_object* v___x_250_; lean_object* v___x_251_; 
v___x_249_ = lean_obj_once(&l_Arith_mulComm___closed__1, &l_Arith_mulComm___closed__1_once, _init_l_Arith_mulComm___closed__1);
v___x_250_ = lean_obj_once(&l_Arith_mulComm___closed__0, &l_Arith_mulComm___closed__0_once, _init_l_Arith_mulComm___closed__0);
v___x_251_ = l_Arith_eqRule___redArg(v___x_250_, v___x_249_);
return v___x_251_;
}
}
static lean_object* _init_l_Arith_mulComm(void){
_start:
{
lean_object* v___x_252_; 
v___x_252_ = lean_obj_once(&l_Arith_mulComm___closed__2, &l_Arith_mulComm___closed__2_once, _init_l_Arith_mulComm___closed__2);
return v___x_252_;
}
}
static lean_object* _init_l_Arith_mulAssoc___closed__0(void){
_start:
{
lean_object* v___x_253_; lean_object* v___x_254_; lean_object* v___x_255_; 
v___x_253_ = ((lean_object*)(l_Arith_addAssoc___closed__0));
v___x_254_ = lean_obj_once(&l_Arith_mulComm___closed__0, &l_Arith_mulComm___closed__0_once, _init_l_Arith_mulComm___closed__0);
v___x_255_ = l_Arith_mul(v___x_254_, v___x_253_);
return v___x_255_;
}
}
static lean_object* _init_l_Arith_mulAssoc___closed__1(void){
_start:
{
lean_object* v___x_256_; lean_object* v___x_257_; lean_object* v___x_258_; 
v___x_256_ = ((lean_object*)(l_Arith_addAssoc___closed__0));
v___x_257_ = ((lean_object*)(l_Arith_addComm___closed__1));
v___x_258_ = l_Arith_mul(v___x_257_, v___x_256_);
return v___x_258_;
}
}
static lean_object* _init_l_Arith_mulAssoc___closed__2(void){
_start:
{
lean_object* v___x_259_; lean_object* v___x_260_; lean_object* v___x_261_; 
v___x_259_ = lean_obj_once(&l_Arith_mulAssoc___closed__1, &l_Arith_mulAssoc___closed__1_once, _init_l_Arith_mulAssoc___closed__1);
v___x_260_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_261_ = l_Arith_mul(v___x_260_, v___x_259_);
return v___x_261_;
}
}
static lean_object* _init_l_Arith_mulAssoc___closed__3(void){
_start:
{
lean_object* v___x_262_; lean_object* v___x_263_; lean_object* v___x_264_; 
v___x_262_ = lean_obj_once(&l_Arith_mulAssoc___closed__2, &l_Arith_mulAssoc___closed__2_once, _init_l_Arith_mulAssoc___closed__2);
v___x_263_ = lean_obj_once(&l_Arith_mulAssoc___closed__0, &l_Arith_mulAssoc___closed__0_once, _init_l_Arith_mulAssoc___closed__0);
v___x_264_ = l_Arith_eqRule___redArg(v___x_263_, v___x_262_);
return v___x_264_;
}
}
static lean_object* _init_l_Arith_mulAssoc(void){
_start:
{
lean_object* v___x_265_; 
v___x_265_ = lean_obj_once(&l_Arith_mulAssoc___closed__3, &l_Arith_mulAssoc___closed__3_once, _init_l_Arith_mulAssoc___closed__3);
return v___x_265_;
}
}
static lean_object* _init_l_Arith_mulOne___closed__0(void){
_start:
{
lean_object* v___x_266_; lean_object* v___x_267_; 
v___x_266_ = lean_unsigned_to_nat(1u);
v___x_267_ = lean_nat_to_int(v___x_266_);
return v___x_267_;
}
}
static lean_object* _init_l_Arith_mulOne___closed__1(void){
_start:
{
lean_object* v___x_268_; lean_object* v___x_269_; 
v___x_268_ = lean_obj_once(&l_Arith_mulOne___closed__0, &l_Arith_mulOne___closed__0_once, _init_l_Arith_mulOne___closed__0);
v___x_269_ = l_Arith_lit(v___x_268_);
return v___x_269_;
}
}
static lean_object* _init_l_Arith_mulOne___closed__2(void){
_start:
{
lean_object* v___x_270_; lean_object* v___x_271_; lean_object* v___x_272_; 
v___x_270_ = lean_obj_once(&l_Arith_mulOne___closed__1, &l_Arith_mulOne___closed__1_once, _init_l_Arith_mulOne___closed__1);
v___x_271_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_272_ = l_Arith_mul(v___x_271_, v___x_270_);
return v___x_272_;
}
}
static lean_object* _init_l_Arith_mulOne___closed__3(void){
_start:
{
lean_object* v___x_273_; lean_object* v___x_274_; lean_object* v___x_275_; 
v___x_273_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_274_ = lean_obj_once(&l_Arith_mulOne___closed__2, &l_Arith_mulOne___closed__2_once, _init_l_Arith_mulOne___closed__2);
v___x_275_ = l_Arith_eqRule___redArg(v___x_274_, v___x_273_);
return v___x_275_;
}
}
static lean_object* _init_l_Arith_mulOne(void){
_start:
{
lean_object* v___x_276_; 
v___x_276_ = lean_obj_once(&l_Arith_mulOne___closed__3, &l_Arith_mulOne___closed__3_once, _init_l_Arith_mulOne___closed__3);
return v___x_276_;
}
}
static lean_object* _init_l_Arith_mulZero___closed__0(void){
_start:
{
lean_object* v___x_277_; lean_object* v___x_278_; lean_object* v___x_279_; 
v___x_277_ = lean_obj_once(&l_Arith_addZero___closed__0, &l_Arith_addZero___closed__0_once, _init_l_Arith_addZero___closed__0);
v___x_278_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_279_ = l_Arith_mul(v___x_278_, v___x_277_);
return v___x_279_;
}
}
static lean_object* _init_l_Arith_mulZero___closed__1(void){
_start:
{
lean_object* v___x_280_; lean_object* v___x_281_; lean_object* v___x_282_; 
v___x_280_ = lean_obj_once(&l_Arith_addZero___closed__0, &l_Arith_addZero___closed__0_once, _init_l_Arith_addZero___closed__0);
v___x_281_ = lean_obj_once(&l_Arith_mulZero___closed__0, &l_Arith_mulZero___closed__0_once, _init_l_Arith_mulZero___closed__0);
v___x_282_ = l_Arith_eqRule___redArg(v___x_281_, v___x_280_);
return v___x_282_;
}
}
static lean_object* _init_l_Arith_mulZero(void){
_start:
{
lean_object* v___x_283_; 
v___x_283_ = lean_obj_once(&l_Arith_mulZero___closed__1, &l_Arith_mulZero___closed__1_once, _init_l_Arith_mulZero___closed__1);
return v___x_283_;
}
}
static lean_object* _init_l_Arith_distrib___closed__0(void){
_start:
{
lean_object* v___x_284_; lean_object* v___x_285_; lean_object* v___x_286_; 
v___x_284_ = lean_obj_once(&l_Arith_addAssoc___closed__2, &l_Arith_addAssoc___closed__2_once, _init_l_Arith_addAssoc___closed__2);
v___x_285_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_286_ = l_Arith_mul(v___x_285_, v___x_284_);
return v___x_286_;
}
}
static lean_object* _init_l_Arith_distrib___closed__1(void){
_start:
{
lean_object* v___x_287_; lean_object* v___x_288_; lean_object* v___x_289_; 
v___x_287_ = ((lean_object*)(l_Arith_addAssoc___closed__0));
v___x_288_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_289_ = l_Arith_mul(v___x_288_, v___x_287_);
return v___x_289_;
}
}
static lean_object* _init_l_Arith_distrib___closed__2(void){
_start:
{
lean_object* v___x_290_; lean_object* v___x_291_; lean_object* v___x_292_; 
v___x_290_ = lean_obj_once(&l_Arith_distrib___closed__1, &l_Arith_distrib___closed__1_once, _init_l_Arith_distrib___closed__1);
v___x_291_ = lean_obj_once(&l_Arith_mulComm___closed__0, &l_Arith_mulComm___closed__0_once, _init_l_Arith_mulComm___closed__0);
v___x_292_ = l_Arith_add(v___x_291_, v___x_290_);
return v___x_292_;
}
}
static lean_object* _init_l_Arith_distrib___closed__3(void){
_start:
{
lean_object* v___x_293_; lean_object* v___x_294_; lean_object* v___x_295_; 
v___x_293_ = lean_obj_once(&l_Arith_distrib___closed__2, &l_Arith_distrib___closed__2_once, _init_l_Arith_distrib___closed__2);
v___x_294_ = lean_obj_once(&l_Arith_distrib___closed__0, &l_Arith_distrib___closed__0_once, _init_l_Arith_distrib___closed__0);
v___x_295_ = l_Arith_eqRule___redArg(v___x_294_, v___x_293_);
return v___x_295_;
}
}
static lean_object* _init_l_Arith_distrib(void){
_start:
{
lean_object* v___x_296_; 
v___x_296_ = lean_obj_once(&l_Arith_distrib___closed__3, &l_Arith_distrib___closed__3_once, _init_l_Arith_distrib___closed__3);
return v___x_296_;
}
}
static lean_object* _init_l_Arith_negNeg___closed__0(void){
_start:
{
lean_object* v___x_297_; lean_object* v___x_298_; 
v___x_297_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_298_ = l_Arith_neg(v___x_297_);
return v___x_298_;
}
}
static lean_object* _init_l_Arith_negNeg___closed__1(void){
_start:
{
lean_object* v___x_299_; lean_object* v___x_300_; 
v___x_299_ = lean_obj_once(&l_Arith_negNeg___closed__0, &l_Arith_negNeg___closed__0_once, _init_l_Arith_negNeg___closed__0);
v___x_300_ = l_Arith_neg(v___x_299_);
return v___x_300_;
}
}
static lean_object* _init_l_Arith_negNeg___closed__2(void){
_start:
{
lean_object* v___x_301_; lean_object* v___x_302_; lean_object* v___x_303_; 
v___x_301_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_302_ = lean_obj_once(&l_Arith_negNeg___closed__1, &l_Arith_negNeg___closed__1_once, _init_l_Arith_negNeg___closed__1);
v___x_303_ = l_Arith_eqRule___redArg(v___x_302_, v___x_301_);
return v___x_303_;
}
}
static lean_object* _init_l_Arith_negNeg(void){
_start:
{
lean_object* v___x_304_; 
v___x_304_ = lean_obj_once(&l_Arith_negNeg___closed__2, &l_Arith_negNeg___closed__2_once, _init_l_Arith_negNeg___closed__2);
return v___x_304_;
}
}
static lean_object* _init_l_Arith_addNeg___closed__0(void){
_start:
{
lean_object* v___x_305_; lean_object* v___x_306_; lean_object* v___x_307_; 
v___x_305_ = lean_obj_once(&l_Arith_negNeg___closed__0, &l_Arith_negNeg___closed__0_once, _init_l_Arith_negNeg___closed__0);
v___x_306_ = ((lean_object*)(l_Arith_addComm___closed__0));
v___x_307_ = l_Arith_add(v___x_306_, v___x_305_);
return v___x_307_;
}
}
static lean_object* _init_l_Arith_addNeg___closed__1(void){
_start:
{
lean_object* v___x_308_; lean_object* v___x_309_; lean_object* v___x_310_; 
v___x_308_ = lean_obj_once(&l_Arith_addZero___closed__0, &l_Arith_addZero___closed__0_once, _init_l_Arith_addZero___closed__0);
v___x_309_ = lean_obj_once(&l_Arith_addNeg___closed__0, &l_Arith_addNeg___closed__0_once, _init_l_Arith_addNeg___closed__0);
v___x_310_ = l_Arith_eqRule___redArg(v___x_309_, v___x_308_);
return v___x_310_;
}
}
static lean_object* _init_l_Arith_addNeg(void){
_start:
{
lean_object* v___x_311_; 
v___x_311_ = lean_obj_once(&l_Arith_addNeg___closed__1, &l_Arith_addNeg___closed__1_once, _init_l_Arith_addNeg___closed__1);
return v___x_311_;
}
}
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_foldAdd_match__1_splitter___redArg(lean_object* v_00_u03c3l_312_, lean_object* v_h__1_313_, lean_object* v_h__2_314_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_312_) == 1)
{
lean_object* v_head_315_; 
v_head_315_ = lean_ctor_get(v_00_u03c3l_312_, 0);
if (lean_obj_tag(v_head_315_) == 1)
{
lean_object* v_a_316_; 
v_a_316_ = lean_ctor_get(v_head_315_, 0);
if (lean_obj_tag(v_a_316_) == 0)
{
lean_object* v_a_317_; 
v_a_317_ = lean_ctor_get(v_head_315_, 1);
if (lean_obj_tag(v_a_317_) == 0)
{
lean_object* v_tail_318_; 
v_tail_318_ = lean_ctor_get(v_00_u03c3l_312_, 1);
lean_inc(v_tail_318_);
if (lean_obj_tag(v_tail_318_) == 1)
{
lean_object* v_head_319_; 
v_head_319_ = lean_ctor_get(v_tail_318_, 0);
lean_inc(v_head_319_);
if (lean_obj_tag(v_head_319_) == 1)
{
lean_object* v_a_320_; 
v_a_320_ = lean_ctor_get(v_head_319_, 0);
lean_inc(v_a_320_);
if (lean_obj_tag(v_a_320_) == 0)
{
lean_object* v_a_321_; lean_object* v___x_323_; uint8_t v_isShared_324_; uint8_t v_isSharedCheck_417_; 
v_a_321_ = lean_ctor_get(v_head_319_, 1);
v_isSharedCheck_417_ = !lean_is_exclusive(v_head_319_);
if (v_isSharedCheck_417_ == 0)
{
lean_object* v_unused_418_; 
v_unused_418_ = lean_ctor_get(v_head_319_, 0);
lean_dec(v_unused_418_);
v___x_323_ = v_head_319_;
v_isShared_324_ = v_isSharedCheck_417_;
goto v_resetjp_322_;
}
else
{
lean_inc(v_a_321_);
lean_dec(v_head_319_);
v___x_323_ = lean_box(0);
v_isShared_324_ = v_isSharedCheck_417_;
goto v_resetjp_322_;
}
v_resetjp_322_:
{
if (lean_obj_tag(v_a_321_) == 0)
{
lean_object* v___x_326_; uint8_t v_isShared_327_; uint8_t v_isSharedCheck_413_; 
lean_inc_ref(v_a_316_);
v_isSharedCheck_413_ = !lean_is_exclusive(v_00_u03c3l_312_);
if (v_isSharedCheck_413_ == 0)
{
lean_object* v_unused_414_; lean_object* v_unused_415_; 
v_unused_414_ = lean_ctor_get(v_00_u03c3l_312_, 1);
lean_dec(v_unused_414_);
v_unused_415_ = lean_ctor_get(v_00_u03c3l_312_, 0);
lean_dec(v_unused_415_);
v___x_326_ = v_00_u03c3l_312_;
v_isShared_327_ = v_isSharedCheck_413_;
goto v_resetjp_325_;
}
else
{
lean_dec(v_00_u03c3l_312_);
v___x_326_ = lean_box(0);
v_isShared_327_ = v_isSharedCheck_413_;
goto v_resetjp_325_;
}
v_resetjp_325_:
{
lean_object* v_tail_328_; 
v_tail_328_ = lean_ctor_get(v_tail_318_, 1);
lean_inc(v_tail_328_);
if (lean_obj_tag(v_tail_328_) == 1)
{
lean_object* v_head_329_; 
v_head_329_ = lean_ctor_get(v_tail_328_, 0);
lean_inc(v_head_329_);
if (lean_obj_tag(v_head_329_) == 1)
{
lean_object* v_a_330_; 
v_a_330_ = lean_ctor_get(v_head_329_, 0);
if (lean_obj_tag(v_a_330_) == 0)
{
lean_object* v_a_331_; lean_object* v___x_333_; uint8_t v_isShared_334_; uint8_t v_isSharedCheck_372_; 
lean_inc_ref(v_a_330_);
v_a_331_ = lean_ctor_get(v_head_329_, 1);
v_isSharedCheck_372_ = !lean_is_exclusive(v_head_329_);
if (v_isSharedCheck_372_ == 0)
{
lean_object* v_unused_373_; 
v_unused_373_ = lean_ctor_get(v_head_329_, 0);
lean_dec(v_unused_373_);
v___x_333_ = v_head_329_;
v_isShared_334_ = v_isSharedCheck_372_;
goto v_resetjp_332_;
}
else
{
lean_inc(v_a_331_);
lean_dec(v_head_329_);
v___x_333_ = lean_box(0);
v_isShared_334_ = v_isSharedCheck_372_;
goto v_resetjp_332_;
}
v_resetjp_332_:
{
if (lean_obj_tag(v_a_331_) == 0)
{
lean_object* v___x_336_; uint8_t v_isShared_337_; uint8_t v_isSharedCheck_356_; 
v_isSharedCheck_356_ = !lean_is_exclusive(v_tail_318_);
if (v_isSharedCheck_356_ == 0)
{
lean_object* v_unused_357_; lean_object* v_unused_358_; 
v_unused_357_ = lean_ctor_get(v_tail_318_, 1);
lean_dec(v_unused_357_);
v_unused_358_ = lean_ctor_get(v_tail_318_, 0);
lean_dec(v_unused_358_);
v___x_336_ = v_tail_318_;
v_isShared_337_ = v_isSharedCheck_356_;
goto v_resetjp_335_;
}
else
{
lean_dec(v_tail_318_);
v___x_336_ = lean_box(0);
v_isShared_337_ = v_isSharedCheck_356_;
goto v_resetjp_335_;
}
v_resetjp_335_:
{
lean_object* v_tail_338_; 
v_tail_338_ = lean_ctor_get(v_tail_328_, 1);
if (lean_obj_tag(v_tail_338_) == 0)
{
lean_object* v_a_339_; lean_object* v_a_340_; lean_object* v_a_341_; lean_object* v___x_342_; 
lean_del_object(v___x_336_);
lean_del_object(v___x_333_);
lean_dec_ref_known(v_tail_328_, 2);
lean_del_object(v___x_326_);
lean_del_object(v___x_323_);
lean_dec(v_h__2_314_);
v_a_339_ = lean_ctor_get(v_a_316_, 0);
lean_inc(v_a_339_);
lean_dec_ref_known(v_a_316_, 1);
v_a_340_ = lean_ctor_get(v_a_320_, 0);
lean_inc(v_a_340_);
lean_dec_ref_known(v_a_320_, 1);
v_a_341_ = lean_ctor_get(v_a_330_, 0);
lean_inc(v_a_341_);
lean_dec_ref_known(v_a_330_, 1);
v___x_342_ = lean_apply_3(v_h__1_313_, v_a_339_, v_a_340_, v_a_341_);
return v___x_342_;
}
else
{
lean_object* v___x_344_; 
lean_dec_ref_known(v_a_330_, 1);
lean_dec(v_h__1_313_);
if (v_isShared_334_ == 0)
{
lean_ctor_set(v___x_333_, 0, v_a_316_);
v___x_344_ = v___x_333_;
goto v_reusejp_343_;
}
else
{
lean_object* v_reuseFailAlloc_355_; 
v_reuseFailAlloc_355_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_355_, 0, v_a_316_);
lean_ctor_set(v_reuseFailAlloc_355_, 1, v_a_331_);
v___x_344_ = v_reuseFailAlloc_355_;
goto v_reusejp_343_;
}
v_reusejp_343_:
{
lean_object* v___x_346_; 
if (v_isShared_324_ == 0)
{
lean_ctor_set(v___x_323_, 1, v_a_331_);
v___x_346_ = v___x_323_;
goto v_reusejp_345_;
}
else
{
lean_object* v_reuseFailAlloc_354_; 
v_reuseFailAlloc_354_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_354_, 0, v_a_320_);
lean_ctor_set(v_reuseFailAlloc_354_, 1, v_a_331_);
v___x_346_ = v_reuseFailAlloc_354_;
goto v_reusejp_345_;
}
v_reusejp_345_:
{
lean_object* v___x_348_; 
if (v_isShared_337_ == 0)
{
lean_ctor_set(v___x_336_, 0, v___x_346_);
v___x_348_ = v___x_336_;
goto v_reusejp_347_;
}
else
{
lean_object* v_reuseFailAlloc_353_; 
v_reuseFailAlloc_353_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_353_, 0, v___x_346_);
lean_ctor_set(v_reuseFailAlloc_353_, 1, v_tail_328_);
v___x_348_ = v_reuseFailAlloc_353_;
goto v_reusejp_347_;
}
v_reusejp_347_:
{
lean_object* v___x_350_; 
if (v_isShared_327_ == 0)
{
lean_ctor_set(v___x_326_, 1, v___x_348_);
lean_ctor_set(v___x_326_, 0, v___x_344_);
v___x_350_ = v___x_326_;
goto v_reusejp_349_;
}
else
{
lean_object* v_reuseFailAlloc_352_; 
v_reuseFailAlloc_352_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_352_, 0, v___x_344_);
lean_ctor_set(v_reuseFailAlloc_352_, 1, v___x_348_);
v___x_350_ = v_reuseFailAlloc_352_;
goto v_reusejp_349_;
}
v_reusejp_349_:
{
lean_object* v___x_351_; 
v___x_351_ = lean_apply_2(v_h__2_314_, v___x_350_, lean_box(0));
return v___x_351_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_360_; uint8_t v_isShared_361_; uint8_t v_isSharedCheck_369_; 
lean_dec(v_a_331_);
lean_dec_ref_known(v_a_330_, 1);
lean_del_object(v___x_326_);
lean_del_object(v___x_323_);
lean_dec_ref_known(v_a_320_, 1);
lean_dec(v_h__1_313_);
v_isSharedCheck_369_ = !lean_is_exclusive(v_tail_328_);
if (v_isSharedCheck_369_ == 0)
{
lean_object* v_unused_370_; lean_object* v_unused_371_; 
v_unused_370_ = lean_ctor_get(v_tail_328_, 1);
lean_dec(v_unused_370_);
v_unused_371_ = lean_ctor_get(v_tail_328_, 0);
lean_dec(v_unused_371_);
v___x_360_ = v_tail_328_;
v_isShared_361_ = v_isSharedCheck_369_;
goto v_resetjp_359_;
}
else
{
lean_dec(v_tail_328_);
v___x_360_ = lean_box(0);
v_isShared_361_ = v_isSharedCheck_369_;
goto v_resetjp_359_;
}
v_resetjp_359_:
{
lean_object* v___x_363_; 
if (v_isShared_334_ == 0)
{
lean_ctor_set(v___x_333_, 1, v_a_321_);
lean_ctor_set(v___x_333_, 0, v_a_316_);
v___x_363_ = v___x_333_;
goto v_reusejp_362_;
}
else
{
lean_object* v_reuseFailAlloc_368_; 
v_reuseFailAlloc_368_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_368_, 0, v_a_316_);
lean_ctor_set(v_reuseFailAlloc_368_, 1, v_a_321_);
v___x_363_ = v_reuseFailAlloc_368_;
goto v_reusejp_362_;
}
v_reusejp_362_:
{
lean_object* v___x_365_; 
if (v_isShared_361_ == 0)
{
lean_ctor_set(v___x_360_, 1, v_tail_318_);
lean_ctor_set(v___x_360_, 0, v___x_363_);
v___x_365_ = v___x_360_;
goto v_reusejp_364_;
}
else
{
lean_object* v_reuseFailAlloc_367_; 
v_reuseFailAlloc_367_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_367_, 0, v___x_363_);
lean_ctor_set(v_reuseFailAlloc_367_, 1, v_tail_318_);
v___x_365_ = v_reuseFailAlloc_367_;
goto v_reusejp_364_;
}
v_reusejp_364_:
{
lean_object* v___x_366_; 
v___x_366_ = lean_apply_2(v_h__2_314_, v___x_365_, lean_box(0));
return v___x_366_;
}
}
}
}
}
}
else
{
lean_object* v___x_375_; uint8_t v_isShared_376_; uint8_t v_isSharedCheck_390_; 
lean_del_object(v___x_326_);
lean_del_object(v___x_323_);
lean_dec_ref_known(v_a_320_, 1);
lean_dec(v_h__1_313_);
v_isSharedCheck_390_ = !lean_is_exclusive(v_tail_328_);
if (v_isSharedCheck_390_ == 0)
{
lean_object* v_unused_391_; lean_object* v_unused_392_; 
v_unused_391_ = lean_ctor_get(v_tail_328_, 1);
lean_dec(v_unused_391_);
v_unused_392_ = lean_ctor_get(v_tail_328_, 0);
lean_dec(v_unused_392_);
v___x_375_ = v_tail_328_;
v_isShared_376_ = v_isSharedCheck_390_;
goto v_resetjp_374_;
}
else
{
lean_dec(v_tail_328_);
v___x_375_ = lean_box(0);
v_isShared_376_ = v_isSharedCheck_390_;
goto v_resetjp_374_;
}
v_resetjp_374_:
{
lean_object* v___x_378_; uint8_t v_isShared_379_; uint8_t v_isSharedCheck_387_; 
v_isSharedCheck_387_ = !lean_is_exclusive(v_head_329_);
if (v_isSharedCheck_387_ == 0)
{
lean_object* v_unused_388_; lean_object* v_unused_389_; 
v_unused_388_ = lean_ctor_get(v_head_329_, 1);
lean_dec(v_unused_388_);
v_unused_389_ = lean_ctor_get(v_head_329_, 0);
lean_dec(v_unused_389_);
v___x_378_ = v_head_329_;
v_isShared_379_ = v_isSharedCheck_387_;
goto v_resetjp_377_;
}
else
{
lean_dec(v_head_329_);
v___x_378_ = lean_box(0);
v_isShared_379_ = v_isSharedCheck_387_;
goto v_resetjp_377_;
}
v_resetjp_377_:
{
lean_object* v___x_381_; 
if (v_isShared_379_ == 0)
{
lean_ctor_set(v___x_378_, 1, v_a_321_);
lean_ctor_set(v___x_378_, 0, v_a_316_);
v___x_381_ = v___x_378_;
goto v_reusejp_380_;
}
else
{
lean_object* v_reuseFailAlloc_386_; 
v_reuseFailAlloc_386_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_386_, 0, v_a_316_);
lean_ctor_set(v_reuseFailAlloc_386_, 1, v_a_321_);
v___x_381_ = v_reuseFailAlloc_386_;
goto v_reusejp_380_;
}
v_reusejp_380_:
{
lean_object* v___x_383_; 
if (v_isShared_376_ == 0)
{
lean_ctor_set(v___x_375_, 1, v_tail_318_);
lean_ctor_set(v___x_375_, 0, v___x_381_);
v___x_383_ = v___x_375_;
goto v_reusejp_382_;
}
else
{
lean_object* v_reuseFailAlloc_385_; 
v_reuseFailAlloc_385_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_385_, 0, v___x_381_);
lean_ctor_set(v_reuseFailAlloc_385_, 1, v_tail_318_);
v___x_383_ = v_reuseFailAlloc_385_;
goto v_reusejp_382_;
}
v_reusejp_382_:
{
lean_object* v___x_384_; 
v___x_384_ = lean_apply_2(v_h__2_314_, v___x_383_, lean_box(0));
return v___x_384_;
}
}
}
}
}
}
else
{
lean_object* v___x_394_; uint8_t v_isShared_395_; uint8_t v_isSharedCheck_403_; 
lean_dec(v_head_329_);
lean_del_object(v___x_326_);
lean_dec_ref_known(v_a_320_, 1);
lean_dec(v_h__1_313_);
v_isSharedCheck_403_ = !lean_is_exclusive(v_tail_328_);
if (v_isSharedCheck_403_ == 0)
{
lean_object* v_unused_404_; lean_object* v_unused_405_; 
v_unused_404_ = lean_ctor_get(v_tail_328_, 1);
lean_dec(v_unused_404_);
v_unused_405_ = lean_ctor_get(v_tail_328_, 0);
lean_dec(v_unused_405_);
v___x_394_ = v_tail_328_;
v_isShared_395_ = v_isSharedCheck_403_;
goto v_resetjp_393_;
}
else
{
lean_dec(v_tail_328_);
v___x_394_ = lean_box(0);
v_isShared_395_ = v_isSharedCheck_403_;
goto v_resetjp_393_;
}
v_resetjp_393_:
{
lean_object* v___x_397_; 
if (v_isShared_324_ == 0)
{
lean_ctor_set(v___x_323_, 0, v_a_316_);
v___x_397_ = v___x_323_;
goto v_reusejp_396_;
}
else
{
lean_object* v_reuseFailAlloc_402_; 
v_reuseFailAlloc_402_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_402_, 0, v_a_316_);
lean_ctor_set(v_reuseFailAlloc_402_, 1, v_a_321_);
v___x_397_ = v_reuseFailAlloc_402_;
goto v_reusejp_396_;
}
v_reusejp_396_:
{
lean_object* v___x_399_; 
if (v_isShared_395_ == 0)
{
lean_ctor_set(v___x_394_, 1, v_tail_318_);
lean_ctor_set(v___x_394_, 0, v___x_397_);
v___x_399_ = v___x_394_;
goto v_reusejp_398_;
}
else
{
lean_object* v_reuseFailAlloc_401_; 
v_reuseFailAlloc_401_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_401_, 0, v___x_397_);
lean_ctor_set(v_reuseFailAlloc_401_, 1, v_tail_318_);
v___x_399_ = v_reuseFailAlloc_401_;
goto v_reusejp_398_;
}
v_reusejp_398_:
{
lean_object* v___x_400_; 
v___x_400_ = lean_apply_2(v_h__2_314_, v___x_399_, lean_box(0));
return v___x_400_;
}
}
}
}
}
else
{
lean_object* v___x_407_; 
lean_dec(v_tail_328_);
lean_dec_ref_known(v_a_320_, 1);
lean_dec(v_h__1_313_);
if (v_isShared_324_ == 0)
{
lean_ctor_set(v___x_323_, 0, v_a_316_);
v___x_407_ = v___x_323_;
goto v_reusejp_406_;
}
else
{
lean_object* v_reuseFailAlloc_412_; 
v_reuseFailAlloc_412_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_412_, 0, v_a_316_);
lean_ctor_set(v_reuseFailAlloc_412_, 1, v_a_321_);
v___x_407_ = v_reuseFailAlloc_412_;
goto v_reusejp_406_;
}
v_reusejp_406_:
{
lean_object* v___x_409_; 
if (v_isShared_327_ == 0)
{
lean_ctor_set(v___x_326_, 0, v___x_407_);
v___x_409_ = v___x_326_;
goto v_reusejp_408_;
}
else
{
lean_object* v_reuseFailAlloc_411_; 
v_reuseFailAlloc_411_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_411_, 0, v___x_407_);
lean_ctor_set(v_reuseFailAlloc_411_, 1, v_tail_318_);
v___x_409_ = v_reuseFailAlloc_411_;
goto v_reusejp_408_;
}
v_reusejp_408_:
{
lean_object* v___x_410_; 
v___x_410_ = lean_apply_2(v_h__2_314_, v___x_409_, lean_box(0));
return v___x_410_;
}
}
}
}
}
else
{
lean_object* v___x_416_; 
lean_del_object(v___x_323_);
lean_dec_ref_known(v_a_320_, 1);
lean_dec(v_a_321_);
lean_dec_ref_known(v_tail_318_, 2);
lean_dec(v_h__1_313_);
v___x_416_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_416_;
}
}
}
else
{
lean_object* v___x_419_; 
lean_dec(v_a_320_);
lean_dec_ref_known(v_head_319_, 2);
lean_dec_ref_known(v_tail_318_, 2);
lean_dec(v_h__1_313_);
v___x_419_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_419_;
}
}
else
{
lean_object* v___x_420_; 
lean_dec_ref_known(v_tail_318_, 2);
lean_dec(v_head_319_);
lean_dec(v_h__1_313_);
v___x_420_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_420_;
}
}
else
{
lean_object* v___x_421_; 
lean_dec(v_tail_318_);
lean_dec(v_h__1_313_);
v___x_421_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_421_;
}
}
else
{
lean_object* v___x_422_; 
lean_dec(v_h__1_313_);
v___x_422_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_422_;
}
}
else
{
lean_object* v___x_423_; 
lean_dec(v_h__1_313_);
v___x_423_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_423_;
}
}
else
{
lean_object* v___x_424_; 
lean_dec(v_h__1_313_);
v___x_424_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_424_;
}
}
else
{
lean_object* v___x_425_; 
lean_dec(v_h__1_313_);
v___x_425_ = lean_apply_2(v_h__2_314_, v_00_u03c3l_312_, lean_box(0));
return v___x_425_;
}
}
}
LEAN_EXPORT lean_object* l___private_Arith_0__Arith_foldAdd_match__1_splitter(lean_object* v_motive_426_, lean_object* v_00_u03c3l_427_, lean_object* v_h__1_428_, lean_object* v_h__2_429_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_427_) == 1)
{
lean_object* v_head_430_; 
v_head_430_ = lean_ctor_get(v_00_u03c3l_427_, 0);
if (lean_obj_tag(v_head_430_) == 1)
{
lean_object* v_a_431_; 
v_a_431_ = lean_ctor_get(v_head_430_, 0);
if (lean_obj_tag(v_a_431_) == 0)
{
lean_object* v_a_432_; 
v_a_432_ = lean_ctor_get(v_head_430_, 1);
if (lean_obj_tag(v_a_432_) == 0)
{
lean_object* v_tail_433_; 
v_tail_433_ = lean_ctor_get(v_00_u03c3l_427_, 1);
lean_inc(v_tail_433_);
if (lean_obj_tag(v_tail_433_) == 1)
{
lean_object* v_head_434_; 
v_head_434_ = lean_ctor_get(v_tail_433_, 0);
lean_inc(v_head_434_);
if (lean_obj_tag(v_head_434_) == 1)
{
lean_object* v_a_435_; 
v_a_435_ = lean_ctor_get(v_head_434_, 0);
lean_inc(v_a_435_);
if (lean_obj_tag(v_a_435_) == 0)
{
lean_object* v_a_436_; lean_object* v___x_438_; uint8_t v_isShared_439_; uint8_t v_isSharedCheck_532_; 
v_a_436_ = lean_ctor_get(v_head_434_, 1);
v_isSharedCheck_532_ = !lean_is_exclusive(v_head_434_);
if (v_isSharedCheck_532_ == 0)
{
lean_object* v_unused_533_; 
v_unused_533_ = lean_ctor_get(v_head_434_, 0);
lean_dec(v_unused_533_);
v___x_438_ = v_head_434_;
v_isShared_439_ = v_isSharedCheck_532_;
goto v_resetjp_437_;
}
else
{
lean_inc(v_a_436_);
lean_dec(v_head_434_);
v___x_438_ = lean_box(0);
v_isShared_439_ = v_isSharedCheck_532_;
goto v_resetjp_437_;
}
v_resetjp_437_:
{
if (lean_obj_tag(v_a_436_) == 0)
{
lean_object* v___x_441_; uint8_t v_isShared_442_; uint8_t v_isSharedCheck_528_; 
lean_inc_ref(v_a_431_);
v_isSharedCheck_528_ = !lean_is_exclusive(v_00_u03c3l_427_);
if (v_isSharedCheck_528_ == 0)
{
lean_object* v_unused_529_; lean_object* v_unused_530_; 
v_unused_529_ = lean_ctor_get(v_00_u03c3l_427_, 1);
lean_dec(v_unused_529_);
v_unused_530_ = lean_ctor_get(v_00_u03c3l_427_, 0);
lean_dec(v_unused_530_);
v___x_441_ = v_00_u03c3l_427_;
v_isShared_442_ = v_isSharedCheck_528_;
goto v_resetjp_440_;
}
else
{
lean_dec(v_00_u03c3l_427_);
v___x_441_ = lean_box(0);
v_isShared_442_ = v_isSharedCheck_528_;
goto v_resetjp_440_;
}
v_resetjp_440_:
{
lean_object* v_tail_443_; 
v_tail_443_ = lean_ctor_get(v_tail_433_, 1);
lean_inc(v_tail_443_);
if (lean_obj_tag(v_tail_443_) == 1)
{
lean_object* v_head_444_; 
v_head_444_ = lean_ctor_get(v_tail_443_, 0);
lean_inc(v_head_444_);
if (lean_obj_tag(v_head_444_) == 1)
{
lean_object* v_a_445_; 
v_a_445_ = lean_ctor_get(v_head_444_, 0);
if (lean_obj_tag(v_a_445_) == 0)
{
lean_object* v_a_446_; lean_object* v___x_448_; uint8_t v_isShared_449_; uint8_t v_isSharedCheck_487_; 
lean_inc_ref(v_a_445_);
v_a_446_ = lean_ctor_get(v_head_444_, 1);
v_isSharedCheck_487_ = !lean_is_exclusive(v_head_444_);
if (v_isSharedCheck_487_ == 0)
{
lean_object* v_unused_488_; 
v_unused_488_ = lean_ctor_get(v_head_444_, 0);
lean_dec(v_unused_488_);
v___x_448_ = v_head_444_;
v_isShared_449_ = v_isSharedCheck_487_;
goto v_resetjp_447_;
}
else
{
lean_inc(v_a_446_);
lean_dec(v_head_444_);
v___x_448_ = lean_box(0);
v_isShared_449_ = v_isSharedCheck_487_;
goto v_resetjp_447_;
}
v_resetjp_447_:
{
if (lean_obj_tag(v_a_446_) == 0)
{
lean_object* v___x_451_; uint8_t v_isShared_452_; uint8_t v_isSharedCheck_471_; 
v_isSharedCheck_471_ = !lean_is_exclusive(v_tail_433_);
if (v_isSharedCheck_471_ == 0)
{
lean_object* v_unused_472_; lean_object* v_unused_473_; 
v_unused_472_ = lean_ctor_get(v_tail_433_, 1);
lean_dec(v_unused_472_);
v_unused_473_ = lean_ctor_get(v_tail_433_, 0);
lean_dec(v_unused_473_);
v___x_451_ = v_tail_433_;
v_isShared_452_ = v_isSharedCheck_471_;
goto v_resetjp_450_;
}
else
{
lean_dec(v_tail_433_);
v___x_451_ = lean_box(0);
v_isShared_452_ = v_isSharedCheck_471_;
goto v_resetjp_450_;
}
v_resetjp_450_:
{
lean_object* v_tail_453_; 
v_tail_453_ = lean_ctor_get(v_tail_443_, 1);
if (lean_obj_tag(v_tail_453_) == 0)
{
lean_object* v_a_454_; lean_object* v_a_455_; lean_object* v_a_456_; lean_object* v___x_457_; 
lean_del_object(v___x_451_);
lean_del_object(v___x_448_);
lean_dec_ref_known(v_tail_443_, 2);
lean_del_object(v___x_441_);
lean_del_object(v___x_438_);
lean_dec(v_h__2_429_);
v_a_454_ = lean_ctor_get(v_a_431_, 0);
lean_inc(v_a_454_);
lean_dec_ref_known(v_a_431_, 1);
v_a_455_ = lean_ctor_get(v_a_435_, 0);
lean_inc(v_a_455_);
lean_dec_ref_known(v_a_435_, 1);
v_a_456_ = lean_ctor_get(v_a_445_, 0);
lean_inc(v_a_456_);
lean_dec_ref_known(v_a_445_, 1);
v___x_457_ = lean_apply_3(v_h__1_428_, v_a_454_, v_a_455_, v_a_456_);
return v___x_457_;
}
else
{
lean_object* v___x_459_; 
lean_dec_ref_known(v_a_445_, 1);
lean_dec(v_h__1_428_);
if (v_isShared_449_ == 0)
{
lean_ctor_set(v___x_448_, 0, v_a_431_);
v___x_459_ = v___x_448_;
goto v_reusejp_458_;
}
else
{
lean_object* v_reuseFailAlloc_470_; 
v_reuseFailAlloc_470_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_470_, 0, v_a_431_);
lean_ctor_set(v_reuseFailAlloc_470_, 1, v_a_446_);
v___x_459_ = v_reuseFailAlloc_470_;
goto v_reusejp_458_;
}
v_reusejp_458_:
{
lean_object* v___x_461_; 
if (v_isShared_439_ == 0)
{
lean_ctor_set(v___x_438_, 1, v_a_446_);
v___x_461_ = v___x_438_;
goto v_reusejp_460_;
}
else
{
lean_object* v_reuseFailAlloc_469_; 
v_reuseFailAlloc_469_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_469_, 0, v_a_435_);
lean_ctor_set(v_reuseFailAlloc_469_, 1, v_a_446_);
v___x_461_ = v_reuseFailAlloc_469_;
goto v_reusejp_460_;
}
v_reusejp_460_:
{
lean_object* v___x_463_; 
if (v_isShared_452_ == 0)
{
lean_ctor_set(v___x_451_, 0, v___x_461_);
v___x_463_ = v___x_451_;
goto v_reusejp_462_;
}
else
{
lean_object* v_reuseFailAlloc_468_; 
v_reuseFailAlloc_468_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_468_, 0, v___x_461_);
lean_ctor_set(v_reuseFailAlloc_468_, 1, v_tail_443_);
v___x_463_ = v_reuseFailAlloc_468_;
goto v_reusejp_462_;
}
v_reusejp_462_:
{
lean_object* v___x_465_; 
if (v_isShared_442_ == 0)
{
lean_ctor_set(v___x_441_, 1, v___x_463_);
lean_ctor_set(v___x_441_, 0, v___x_459_);
v___x_465_ = v___x_441_;
goto v_reusejp_464_;
}
else
{
lean_object* v_reuseFailAlloc_467_; 
v_reuseFailAlloc_467_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_467_, 0, v___x_459_);
lean_ctor_set(v_reuseFailAlloc_467_, 1, v___x_463_);
v___x_465_ = v_reuseFailAlloc_467_;
goto v_reusejp_464_;
}
v_reusejp_464_:
{
lean_object* v___x_466_; 
v___x_466_ = lean_apply_2(v_h__2_429_, v___x_465_, lean_box(0));
return v___x_466_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_475_; uint8_t v_isShared_476_; uint8_t v_isSharedCheck_484_; 
lean_dec_ref_known(v_a_445_, 1);
lean_dec(v_a_446_);
lean_del_object(v___x_441_);
lean_del_object(v___x_438_);
lean_dec_ref_known(v_a_435_, 1);
lean_dec(v_h__1_428_);
v_isSharedCheck_484_ = !lean_is_exclusive(v_tail_443_);
if (v_isSharedCheck_484_ == 0)
{
lean_object* v_unused_485_; lean_object* v_unused_486_; 
v_unused_485_ = lean_ctor_get(v_tail_443_, 1);
lean_dec(v_unused_485_);
v_unused_486_ = lean_ctor_get(v_tail_443_, 0);
lean_dec(v_unused_486_);
v___x_475_ = v_tail_443_;
v_isShared_476_ = v_isSharedCheck_484_;
goto v_resetjp_474_;
}
else
{
lean_dec(v_tail_443_);
v___x_475_ = lean_box(0);
v_isShared_476_ = v_isSharedCheck_484_;
goto v_resetjp_474_;
}
v_resetjp_474_:
{
lean_object* v___x_478_; 
if (v_isShared_449_ == 0)
{
lean_ctor_set(v___x_448_, 1, v_a_436_);
lean_ctor_set(v___x_448_, 0, v_a_431_);
v___x_478_ = v___x_448_;
goto v_reusejp_477_;
}
else
{
lean_object* v_reuseFailAlloc_483_; 
v_reuseFailAlloc_483_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_483_, 0, v_a_431_);
lean_ctor_set(v_reuseFailAlloc_483_, 1, v_a_436_);
v___x_478_ = v_reuseFailAlloc_483_;
goto v_reusejp_477_;
}
v_reusejp_477_:
{
lean_object* v___x_480_; 
if (v_isShared_476_ == 0)
{
lean_ctor_set(v___x_475_, 1, v_tail_433_);
lean_ctor_set(v___x_475_, 0, v___x_478_);
v___x_480_ = v___x_475_;
goto v_reusejp_479_;
}
else
{
lean_object* v_reuseFailAlloc_482_; 
v_reuseFailAlloc_482_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_482_, 0, v___x_478_);
lean_ctor_set(v_reuseFailAlloc_482_, 1, v_tail_433_);
v___x_480_ = v_reuseFailAlloc_482_;
goto v_reusejp_479_;
}
v_reusejp_479_:
{
lean_object* v___x_481_; 
v___x_481_ = lean_apply_2(v_h__2_429_, v___x_480_, lean_box(0));
return v___x_481_;
}
}
}
}
}
}
else
{
lean_object* v___x_490_; uint8_t v_isShared_491_; uint8_t v_isSharedCheck_505_; 
lean_del_object(v___x_441_);
lean_del_object(v___x_438_);
lean_dec_ref_known(v_a_435_, 1);
lean_dec(v_h__1_428_);
v_isSharedCheck_505_ = !lean_is_exclusive(v_tail_443_);
if (v_isSharedCheck_505_ == 0)
{
lean_object* v_unused_506_; lean_object* v_unused_507_; 
v_unused_506_ = lean_ctor_get(v_tail_443_, 1);
lean_dec(v_unused_506_);
v_unused_507_ = lean_ctor_get(v_tail_443_, 0);
lean_dec(v_unused_507_);
v___x_490_ = v_tail_443_;
v_isShared_491_ = v_isSharedCheck_505_;
goto v_resetjp_489_;
}
else
{
lean_dec(v_tail_443_);
v___x_490_ = lean_box(0);
v_isShared_491_ = v_isSharedCheck_505_;
goto v_resetjp_489_;
}
v_resetjp_489_:
{
lean_object* v___x_493_; uint8_t v_isShared_494_; uint8_t v_isSharedCheck_502_; 
v_isSharedCheck_502_ = !lean_is_exclusive(v_head_444_);
if (v_isSharedCheck_502_ == 0)
{
lean_object* v_unused_503_; lean_object* v_unused_504_; 
v_unused_503_ = lean_ctor_get(v_head_444_, 1);
lean_dec(v_unused_503_);
v_unused_504_ = lean_ctor_get(v_head_444_, 0);
lean_dec(v_unused_504_);
v___x_493_ = v_head_444_;
v_isShared_494_ = v_isSharedCheck_502_;
goto v_resetjp_492_;
}
else
{
lean_dec(v_head_444_);
v___x_493_ = lean_box(0);
v_isShared_494_ = v_isSharedCheck_502_;
goto v_resetjp_492_;
}
v_resetjp_492_:
{
lean_object* v___x_496_; 
if (v_isShared_494_ == 0)
{
lean_ctor_set(v___x_493_, 1, v_a_436_);
lean_ctor_set(v___x_493_, 0, v_a_431_);
v___x_496_ = v___x_493_;
goto v_reusejp_495_;
}
else
{
lean_object* v_reuseFailAlloc_501_; 
v_reuseFailAlloc_501_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_501_, 0, v_a_431_);
lean_ctor_set(v_reuseFailAlloc_501_, 1, v_a_436_);
v___x_496_ = v_reuseFailAlloc_501_;
goto v_reusejp_495_;
}
v_reusejp_495_:
{
lean_object* v___x_498_; 
if (v_isShared_491_ == 0)
{
lean_ctor_set(v___x_490_, 1, v_tail_433_);
lean_ctor_set(v___x_490_, 0, v___x_496_);
v___x_498_ = v___x_490_;
goto v_reusejp_497_;
}
else
{
lean_object* v_reuseFailAlloc_500_; 
v_reuseFailAlloc_500_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_500_, 0, v___x_496_);
lean_ctor_set(v_reuseFailAlloc_500_, 1, v_tail_433_);
v___x_498_ = v_reuseFailAlloc_500_;
goto v_reusejp_497_;
}
v_reusejp_497_:
{
lean_object* v___x_499_; 
v___x_499_ = lean_apply_2(v_h__2_429_, v___x_498_, lean_box(0));
return v___x_499_;
}
}
}
}
}
}
else
{
lean_object* v___x_509_; uint8_t v_isShared_510_; uint8_t v_isSharedCheck_518_; 
lean_dec(v_head_444_);
lean_del_object(v___x_441_);
lean_dec_ref_known(v_a_435_, 1);
lean_dec(v_h__1_428_);
v_isSharedCheck_518_ = !lean_is_exclusive(v_tail_443_);
if (v_isSharedCheck_518_ == 0)
{
lean_object* v_unused_519_; lean_object* v_unused_520_; 
v_unused_519_ = lean_ctor_get(v_tail_443_, 1);
lean_dec(v_unused_519_);
v_unused_520_ = lean_ctor_get(v_tail_443_, 0);
lean_dec(v_unused_520_);
v___x_509_ = v_tail_443_;
v_isShared_510_ = v_isSharedCheck_518_;
goto v_resetjp_508_;
}
else
{
lean_dec(v_tail_443_);
v___x_509_ = lean_box(0);
v_isShared_510_ = v_isSharedCheck_518_;
goto v_resetjp_508_;
}
v_resetjp_508_:
{
lean_object* v___x_512_; 
if (v_isShared_439_ == 0)
{
lean_ctor_set(v___x_438_, 0, v_a_431_);
v___x_512_ = v___x_438_;
goto v_reusejp_511_;
}
else
{
lean_object* v_reuseFailAlloc_517_; 
v_reuseFailAlloc_517_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_517_, 0, v_a_431_);
lean_ctor_set(v_reuseFailAlloc_517_, 1, v_a_436_);
v___x_512_ = v_reuseFailAlloc_517_;
goto v_reusejp_511_;
}
v_reusejp_511_:
{
lean_object* v___x_514_; 
if (v_isShared_510_ == 0)
{
lean_ctor_set(v___x_509_, 1, v_tail_433_);
lean_ctor_set(v___x_509_, 0, v___x_512_);
v___x_514_ = v___x_509_;
goto v_reusejp_513_;
}
else
{
lean_object* v_reuseFailAlloc_516_; 
v_reuseFailAlloc_516_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_516_, 0, v___x_512_);
lean_ctor_set(v_reuseFailAlloc_516_, 1, v_tail_433_);
v___x_514_ = v_reuseFailAlloc_516_;
goto v_reusejp_513_;
}
v_reusejp_513_:
{
lean_object* v___x_515_; 
v___x_515_ = lean_apply_2(v_h__2_429_, v___x_514_, lean_box(0));
return v___x_515_;
}
}
}
}
}
else
{
lean_object* v___x_522_; 
lean_dec(v_tail_443_);
lean_dec_ref_known(v_a_435_, 1);
lean_dec(v_h__1_428_);
if (v_isShared_439_ == 0)
{
lean_ctor_set(v___x_438_, 0, v_a_431_);
v___x_522_ = v___x_438_;
goto v_reusejp_521_;
}
else
{
lean_object* v_reuseFailAlloc_527_; 
v_reuseFailAlloc_527_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_527_, 0, v_a_431_);
lean_ctor_set(v_reuseFailAlloc_527_, 1, v_a_436_);
v___x_522_ = v_reuseFailAlloc_527_;
goto v_reusejp_521_;
}
v_reusejp_521_:
{
lean_object* v___x_524_; 
if (v_isShared_442_ == 0)
{
lean_ctor_set(v___x_441_, 0, v___x_522_);
v___x_524_ = v___x_441_;
goto v_reusejp_523_;
}
else
{
lean_object* v_reuseFailAlloc_526_; 
v_reuseFailAlloc_526_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_526_, 0, v___x_522_);
lean_ctor_set(v_reuseFailAlloc_526_, 1, v_tail_433_);
v___x_524_ = v_reuseFailAlloc_526_;
goto v_reusejp_523_;
}
v_reusejp_523_:
{
lean_object* v___x_525_; 
v___x_525_ = lean_apply_2(v_h__2_429_, v___x_524_, lean_box(0));
return v___x_525_;
}
}
}
}
}
else
{
lean_object* v___x_531_; 
lean_del_object(v___x_438_);
lean_dec_ref_known(v_a_435_, 1);
lean_dec(v_a_436_);
lean_dec_ref_known(v_tail_433_, 2);
lean_dec(v_h__1_428_);
v___x_531_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_531_;
}
}
}
else
{
lean_object* v___x_534_; 
lean_dec_ref_known(v_head_434_, 2);
lean_dec(v_a_435_);
lean_dec_ref_known(v_tail_433_, 2);
lean_dec(v_h__1_428_);
v___x_534_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_534_;
}
}
else
{
lean_object* v___x_535_; 
lean_dec_ref_known(v_tail_433_, 2);
lean_dec(v_head_434_);
lean_dec(v_h__1_428_);
v___x_535_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_535_;
}
}
else
{
lean_object* v___x_536_; 
lean_dec(v_tail_433_);
lean_dec(v_h__1_428_);
v___x_536_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_536_;
}
}
else
{
lean_object* v___x_537_; 
lean_dec(v_h__1_428_);
v___x_537_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_537_;
}
}
else
{
lean_object* v___x_538_; 
lean_dec(v_h__1_428_);
v___x_538_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_538_;
}
}
else
{
lean_object* v___x_539_; 
lean_dec(v_h__1_428_);
v___x_539_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_539_;
}
}
else
{
lean_object* v___x_540_; 
lean_dec(v_h__1_428_);
v___x_540_ = lean_apply_2(v_h__2_429_, v_00_u03c3l_427_, lean_box(0));
return v___x_540_;
}
}
}
LEAN_EXPORT uint8_t l_Arith_foldAdd___lam__0(lean_object* v_00_u03c3l_541_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_541_) == 1)
{
lean_object* v_head_542_; 
v_head_542_ = lean_ctor_get(v_00_u03c3l_541_, 0);
if (lean_obj_tag(v_head_542_) == 1)
{
lean_object* v_a_543_; 
v_a_543_ = lean_ctor_get(v_head_542_, 0);
if (lean_obj_tag(v_a_543_) == 0)
{
lean_object* v_a_544_; 
v_a_544_ = lean_ctor_get(v_head_542_, 1);
if (lean_obj_tag(v_a_544_) == 0)
{
lean_object* v_tail_545_; 
v_tail_545_ = lean_ctor_get(v_00_u03c3l_541_, 1);
if (lean_obj_tag(v_tail_545_) == 1)
{
lean_object* v_head_546_; 
v_head_546_ = lean_ctor_get(v_tail_545_, 0);
if (lean_obj_tag(v_head_546_) == 1)
{
lean_object* v_a_547_; 
v_a_547_ = lean_ctor_get(v_head_546_, 0);
if (lean_obj_tag(v_a_547_) == 0)
{
lean_object* v_a_548_; 
v_a_548_ = lean_ctor_get(v_head_546_, 1);
if (lean_obj_tag(v_a_548_) == 0)
{
lean_object* v_tail_549_; 
v_tail_549_ = lean_ctor_get(v_tail_545_, 1);
if (lean_obj_tag(v_tail_549_) == 1)
{
lean_object* v_head_550_; 
v_head_550_ = lean_ctor_get(v_tail_549_, 0);
if (lean_obj_tag(v_head_550_) == 1)
{
lean_object* v_a_551_; 
v_a_551_ = lean_ctor_get(v_head_550_, 0);
if (lean_obj_tag(v_a_551_) == 0)
{
lean_object* v_a_552_; 
v_a_552_ = lean_ctor_get(v_head_550_, 1);
if (lean_obj_tag(v_a_552_) == 0)
{
lean_object* v_tail_553_; 
v_tail_553_ = lean_ctor_get(v_tail_549_, 1);
if (lean_obj_tag(v_tail_553_) == 0)
{
lean_object* v_a_554_; lean_object* v_a_555_; lean_object* v_a_556_; lean_object* v___x_557_; uint8_t v___x_558_; 
v_a_554_ = lean_ctor_get(v_a_543_, 0);
v_a_555_ = lean_ctor_get(v_a_547_, 0);
v_a_556_ = lean_ctor_get(v_a_551_, 0);
v___x_557_ = lean_int_add(v_a_554_, v_a_555_);
v___x_558_ = lean_int_dec_eq(v_a_556_, v___x_557_);
lean_dec(v___x_557_);
return v___x_558_;
}
else
{
uint8_t v___x_559_; 
v___x_559_ = 0;
return v___x_559_;
}
}
else
{
uint8_t v___x_560_; 
v___x_560_ = 0;
return v___x_560_;
}
}
else
{
uint8_t v___x_561_; 
v___x_561_ = 0;
return v___x_561_;
}
}
else
{
uint8_t v___x_562_; 
v___x_562_ = 0;
return v___x_562_;
}
}
else
{
uint8_t v___x_563_; 
v___x_563_ = 0;
return v___x_563_;
}
}
else
{
uint8_t v___x_564_; 
v___x_564_ = 0;
return v___x_564_;
}
}
else
{
uint8_t v___x_565_; 
v___x_565_ = 0;
return v___x_565_;
}
}
else
{
uint8_t v___x_566_; 
v___x_566_ = 0;
return v___x_566_;
}
}
else
{
uint8_t v___x_567_; 
v___x_567_ = 0;
return v___x_567_;
}
}
else
{
uint8_t v___x_568_; 
v___x_568_ = 0;
return v___x_568_;
}
}
else
{
uint8_t v___x_569_; 
v___x_569_ = 0;
return v___x_569_;
}
}
else
{
uint8_t v___x_570_; 
v___x_570_ = 0;
return v___x_570_;
}
}
else
{
uint8_t v___x_571_; 
v___x_571_ = 0;
return v___x_571_;
}
}
}
LEAN_EXPORT lean_object* l_Arith_foldAdd___lam__0___boxed(lean_object* v_00_u03c3l_572_){
_start:
{
uint8_t v_res_573_; lean_object* v_r_574_; 
v_res_573_ = l_Arith_foldAdd___lam__0(v_00_u03c3l_572_);
lean_dec(v_00_u03c3l_572_);
v_r_574_ = lean_box(v_res_573_);
return v_r_574_;
}
}
static lean_object* _init_l_Arith_foldAdd___closed__1(void){
_start:
{
lean_object* v___f_576_; lean_object* v___x_577_; lean_object* v___x_578_; lean_object* v___x_579_; 
v___f_576_ = ((lean_object*)(l_Arith_foldAdd___closed__0));
v___x_577_ = ((lean_object*)(l_Arith_addAssoc___closed__0));
v___x_578_ = lean_obj_once(&l_Arith_addComm___closed__2, &l_Arith_addComm___closed__2_once, _init_l_Arith_addComm___closed__2);
v___x_579_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_579_, 0, v___x_578_);
lean_ctor_set(v___x_579_, 1, v___x_577_);
lean_ctor_set(v___x_579_, 2, v___f_576_);
return v___x_579_;
}
}
static lean_object* _init_l_Arith_foldAdd(void){
_start:
{
lean_object* v___x_580_; 
v___x_580_ = lean_obj_once(&l_Arith_foldAdd___closed__1, &l_Arith_foldAdd___closed__1_once, _init_l_Arith_foldAdd___closed__1);
return v___x_580_;
}
}
LEAN_EXPORT uint8_t l_Arith_foldMul___lam__0(lean_object* v_00_u03c3l_581_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_581_) == 1)
{
lean_object* v_head_582_; 
v_head_582_ = lean_ctor_get(v_00_u03c3l_581_, 0);
if (lean_obj_tag(v_head_582_) == 1)
{
lean_object* v_a_583_; 
v_a_583_ = lean_ctor_get(v_head_582_, 0);
if (lean_obj_tag(v_a_583_) == 0)
{
lean_object* v_a_584_; 
v_a_584_ = lean_ctor_get(v_head_582_, 1);
if (lean_obj_tag(v_a_584_) == 0)
{
lean_object* v_tail_585_; 
v_tail_585_ = lean_ctor_get(v_00_u03c3l_581_, 1);
if (lean_obj_tag(v_tail_585_) == 1)
{
lean_object* v_head_586_; 
v_head_586_ = lean_ctor_get(v_tail_585_, 0);
if (lean_obj_tag(v_head_586_) == 1)
{
lean_object* v_a_587_; 
v_a_587_ = lean_ctor_get(v_head_586_, 0);
if (lean_obj_tag(v_a_587_) == 0)
{
lean_object* v_a_588_; 
v_a_588_ = lean_ctor_get(v_head_586_, 1);
if (lean_obj_tag(v_a_588_) == 0)
{
lean_object* v_tail_589_; 
v_tail_589_ = lean_ctor_get(v_tail_585_, 1);
if (lean_obj_tag(v_tail_589_) == 1)
{
lean_object* v_head_590_; 
v_head_590_ = lean_ctor_get(v_tail_589_, 0);
if (lean_obj_tag(v_head_590_) == 1)
{
lean_object* v_a_591_; 
v_a_591_ = lean_ctor_get(v_head_590_, 0);
if (lean_obj_tag(v_a_591_) == 0)
{
lean_object* v_a_592_; 
v_a_592_ = lean_ctor_get(v_head_590_, 1);
if (lean_obj_tag(v_a_592_) == 0)
{
lean_object* v_tail_593_; 
v_tail_593_ = lean_ctor_get(v_tail_589_, 1);
if (lean_obj_tag(v_tail_593_) == 0)
{
lean_object* v_a_594_; lean_object* v_a_595_; lean_object* v_a_596_; lean_object* v___x_597_; uint8_t v___x_598_; 
v_a_594_ = lean_ctor_get(v_a_583_, 0);
v_a_595_ = lean_ctor_get(v_a_587_, 0);
v_a_596_ = lean_ctor_get(v_a_591_, 0);
v___x_597_ = lean_int_mul(v_a_594_, v_a_595_);
v___x_598_ = lean_int_dec_eq(v_a_596_, v___x_597_);
lean_dec(v___x_597_);
return v___x_598_;
}
else
{
uint8_t v___x_599_; 
v___x_599_ = 0;
return v___x_599_;
}
}
else
{
uint8_t v___x_600_; 
v___x_600_ = 0;
return v___x_600_;
}
}
else
{
uint8_t v___x_601_; 
v___x_601_ = 0;
return v___x_601_;
}
}
else
{
uint8_t v___x_602_; 
v___x_602_ = 0;
return v___x_602_;
}
}
else
{
uint8_t v___x_603_; 
v___x_603_ = 0;
return v___x_603_;
}
}
else
{
uint8_t v___x_604_; 
v___x_604_ = 0;
return v___x_604_;
}
}
else
{
uint8_t v___x_605_; 
v___x_605_ = 0;
return v___x_605_;
}
}
else
{
uint8_t v___x_606_; 
v___x_606_ = 0;
return v___x_606_;
}
}
else
{
uint8_t v___x_607_; 
v___x_607_ = 0;
return v___x_607_;
}
}
else
{
uint8_t v___x_608_; 
v___x_608_ = 0;
return v___x_608_;
}
}
else
{
uint8_t v___x_609_; 
v___x_609_ = 0;
return v___x_609_;
}
}
else
{
uint8_t v___x_610_; 
v___x_610_ = 0;
return v___x_610_;
}
}
else
{
uint8_t v___x_611_; 
v___x_611_ = 0;
return v___x_611_;
}
}
}
LEAN_EXPORT lean_object* l_Arith_foldMul___lam__0___boxed(lean_object* v_00_u03c3l_612_){
_start:
{
uint8_t v_res_613_; lean_object* v_r_614_; 
v_res_613_ = l_Arith_foldMul___lam__0(v_00_u03c3l_612_);
lean_dec(v_00_u03c3l_612_);
v_r_614_ = lean_box(v_res_613_);
return v_r_614_;
}
}
static lean_object* _init_l_Arith_foldMul___closed__1(void){
_start:
{
lean_object* v___f_616_; lean_object* v___x_617_; lean_object* v___x_618_; lean_object* v___x_619_; 
v___f_616_ = ((lean_object*)(l_Arith_foldMul___closed__0));
v___x_617_ = ((lean_object*)(l_Arith_addAssoc___closed__0));
v___x_618_ = lean_obj_once(&l_Arith_mulComm___closed__0, &l_Arith_mulComm___closed__0_once, _init_l_Arith_mulComm___closed__0);
v___x_619_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_619_, 0, v___x_618_);
lean_ctor_set(v___x_619_, 1, v___x_617_);
lean_ctor_set(v___x_619_, 2, v___f_616_);
return v___x_619_;
}
}
static lean_object* _init_l_Arith_foldMul(void){
_start:
{
lean_object* v___x_620_; 
v___x_620_ = lean_obj_once(&l_Arith_foldMul___closed__1, &l_Arith_foldMul___closed__1_once, _init_l_Arith_foldMul___closed__1);
return v___x_620_;
}
}
static lean_object* _init_l_Arith_rules___closed__0(void){
_start:
{
lean_object* v___x_621_; lean_object* v___x_622_; lean_object* v___x_623_; lean_object* v___x_624_; lean_object* v___x_625_; lean_object* v___x_626_; lean_object* v___x_627_; lean_object* v___x_628_; lean_object* v___x_629_; lean_object* v___x_630_; lean_object* v___x_631_; lean_object* v___x_632_; lean_object* v___x_633_; lean_object* v___x_634_; lean_object* v___x_635_; lean_object* v___x_636_; lean_object* v___x_637_; lean_object* v___x_638_; lean_object* v___x_639_; lean_object* v___x_640_; lean_object* v___x_641_; lean_object* v___x_642_; lean_object* v___x_643_; lean_object* v___x_644_; lean_object* v___x_645_; lean_object* v___x_646_; 
v___x_621_ = l_Arith_foldMul;
v___x_622_ = l_Arith_foldAdd;
v___x_623_ = l_Arith_addNeg;
v___x_624_ = l_Arith_negNeg;
v___x_625_ = l_Arith_distrib;
v___x_626_ = l_Arith_mulZero;
v___x_627_ = l_Arith_mulOne;
v___x_628_ = l_Arith_mulAssoc;
v___x_629_ = l_Arith_mulComm;
v___x_630_ = l_Arith_addZero;
v___x_631_ = l_Arith_addAssoc;
v___x_632_ = l_Arith_addComm;
v___x_633_ = lean_unsigned_to_nat(12u);
v___x_634_ = lean_mk_empty_array_with_capacity(v___x_633_);
v___x_635_ = lean_array_push(v___x_634_, v___x_632_);
v___x_636_ = lean_array_push(v___x_635_, v___x_631_);
v___x_637_ = lean_array_push(v___x_636_, v___x_630_);
v___x_638_ = lean_array_push(v___x_637_, v___x_629_);
v___x_639_ = lean_array_push(v___x_638_, v___x_628_);
v___x_640_ = lean_array_push(v___x_639_, v___x_627_);
v___x_641_ = lean_array_push(v___x_640_, v___x_626_);
v___x_642_ = lean_array_push(v___x_641_, v___x_625_);
v___x_643_ = lean_array_push(v___x_642_, v___x_624_);
v___x_644_ = lean_array_push(v___x_643_, v___x_623_);
v___x_645_ = lean_array_push(v___x_644_, v___x_622_);
v___x_646_ = lean_array_push(v___x_645_, v___x_621_);
return v___x_646_;
}
}
static lean_object* _init_l_Arith_rules(void){
_start:
{
lean_object* v___x_647_; 
v___x_647_ = lean_obj_once(&l_Arith_rules___closed__0, &l_Arith_rules___closed__0_once, _init_l_Arith_rules___closed__0);
return v___x_647_;
}
}
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1_spec__3(lean_object* v_x_648_, lean_object* v_x_649_){
_start:
{
if (lean_obj_tag(v_x_648_) == 0)
{
if (lean_obj_tag(v_x_649_) == 0)
{
uint8_t v___x_650_; 
v___x_650_ = 1;
return v___x_650_;
}
else
{
uint8_t v___x_651_; 
v___x_651_ = 0;
return v___x_651_;
}
}
else
{
if (lean_obj_tag(v_x_649_) == 0)
{
uint8_t v___x_652_; 
v___x_652_ = 0;
return v___x_652_;
}
else
{
lean_object* v_head_653_; lean_object* v_tail_654_; lean_object* v_head_655_; lean_object* v_tail_656_; uint8_t v___x_657_; 
v_head_653_ = lean_ctor_get(v_x_648_, 0);
v_tail_654_ = lean_ctor_get(v_x_648_, 1);
v_head_655_ = lean_ctor_get(v_x_649_, 0);
v_tail_656_ = lean_ctor_get(v_x_649_, 1);
v___x_657_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1(v_head_653_, v_head_655_);
if (v___x_657_ == 0)
{
return v___x_657_;
}
else
{
v_x_648_ = v_tail_654_;
v_x_649_ = v_tail_656_;
goto _start;
}
}
}
}
}
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1(lean_object* v_x_659_, lean_object* v_x_660_){
_start:
{
if (lean_obj_tag(v_x_659_) == 0)
{
if (lean_obj_tag(v_x_660_) == 0)
{
lean_object* v_a_661_; lean_object* v_a_662_; uint8_t v___x_663_; 
v_a_661_ = lean_ctor_get(v_x_659_, 0);
v_a_662_ = lean_ctor_get(v_x_660_, 0);
v___x_663_ = lean_nat_dec_eq(v_a_661_, v_a_662_);
return v___x_663_;
}
else
{
uint8_t v___x_664_; 
v___x_664_ = 0;
return v___x_664_;
}
}
else
{
if (lean_obj_tag(v_x_660_) == 0)
{
uint8_t v___x_665_; 
v___x_665_ = 0;
return v___x_665_;
}
else
{
lean_object* v_a_666_; lean_object* v_a_667_; lean_object* v_a_668_; lean_object* v_a_669_; uint8_t v___x_670_; 
v_a_666_ = lean_ctor_get(v_x_659_, 0);
v_a_667_ = lean_ctor_get(v_x_659_, 1);
v_a_668_ = lean_ctor_get(v_x_660_, 0);
v_a_669_ = lean_ctor_get(v_x_660_, 1);
v___x_670_ = l_Arith_instDecidableEqOp_decEq(v_a_666_, v_a_668_);
if (v___x_670_ == 0)
{
return v___x_670_;
}
else
{
uint8_t v___x_671_; 
v___x_671_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1_spec__3(v_a_667_, v_a_669_);
return v___x_671_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1___boxed(lean_object* v_x_672_, lean_object* v_x_673_){
_start:
{
uint8_t v_res_674_; lean_object* v_r_675_; 
v_res_674_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1(v_x_672_, v_x_673_);
lean_dec_ref(v_x_673_);
lean_dec_ref(v_x_672_);
v_r_675_ = lean_box(v_res_674_);
return v_r_675_;
}
}
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1_spec__3___boxed(lean_object* v_x_676_, lean_object* v_x_677_){
_start:
{
uint8_t v_res_678_; lean_object* v_r_679_; 
v_res_678_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1_spec__3(v_x_676_, v_x_677_);
lean_dec(v_x_677_);
lean_dec(v_x_676_);
v_r_679_ = lean_box(v_res_678_);
return v_r_679_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___redArg(lean_object* v_R_680_, lean_object* v_t_681_, lean_object* v_st_682_){
_start:
{
lean_object* v_rule_683_; uint8_t v_fwd_684_; lean_object* v_00_u03c3_685_; lean_object* v_path_686_; lean_object* v___x_687_; uint8_t v___x_688_; 
v_rule_683_ = lean_ctor_get(v_st_682_, 0);
lean_inc(v_rule_683_);
v_fwd_684_ = lean_ctor_get_uint8(v_st_682_, sizeof(void*)*3);
v_00_u03c3_685_ = lean_ctor_get(v_st_682_, 1);
lean_inc(v_00_u03c3_685_);
v_path_686_ = lean_ctor_get(v_st_682_, 2);
lean_inc(v_path_686_);
lean_dec_ref(v_st_682_);
v___x_687_ = lean_array_get_size(v_R_680_);
v___x_688_ = lean_nat_dec_lt(v_rule_683_, v___x_687_);
if (v___x_688_ == 0)
{
lean_object* v___x_689_; 
lean_dec(v_path_686_);
lean_dec(v_00_u03c3_685_);
lean_dec(v_rule_683_);
lean_dec_ref(v_t_681_);
v___x_689_ = lean_box(0);
return v___x_689_;
}
else
{
lean_object* v___x_690_; lean_object* v___y_692_; lean_object* v___y_693_; lean_object* v___y_707_; 
v___x_690_ = lean_array_fget_borrowed(v_R_680_, v_rule_683_);
lean_dec(v_rule_683_);
if (v_fwd_684_ == 0)
{
lean_object* v_rhs_710_; 
v_rhs_710_ = lean_ctor_get(v___x_690_, 1);
lean_inc_ref(v_rhs_710_);
v___y_707_ = v_rhs_710_;
goto v___jp_706_;
}
else
{
lean_object* v_lhs_711_; 
v_lhs_711_ = lean_ctor_get(v___x_690_, 0);
lean_inc_ref(v_lhs_711_);
v___y_707_ = v_lhs_711_;
goto v___jp_706_;
}
v___jp_691_:
{
lean_object* v_chk_694_; lean_object* v___x_695_; uint8_t v___x_696_; 
v_chk_694_ = lean_ctor_get(v___x_690_, 2);
lean_inc_ref(v_chk_694_);
lean_inc(v_00_u03c3_685_);
v___x_695_ = lean_apply_1(v_chk_694_, v_00_u03c3_685_);
v___x_696_ = lean_unbox(v___x_695_);
if (v___x_696_ == 0)
{
lean_object* v___x_697_; 
lean_dec_ref(v___y_693_);
lean_dec_ref(v___y_692_);
lean_dec(v_path_686_);
lean_dec(v_00_u03c3_685_);
lean_dec_ref(v_t_681_);
v___x_697_ = lean_box(0);
return v___x_697_;
}
else
{
lean_object* v___x_698_; 
lean_inc(v_path_686_);
lean_inc_ref(v_t_681_);
v___x_698_ = l_Kernel_getAt___redArg(v_t_681_, v_path_686_);
if (lean_obj_tag(v___x_698_) == 0)
{
lean_dec_ref(v___y_693_);
lean_dec_ref(v___y_692_);
lean_dec(v_path_686_);
lean_dec(v_00_u03c3_685_);
lean_dec_ref(v_t_681_);
return v___x_698_;
}
else
{
lean_object* v_val_699_; lean_object* v___x_700_; lean_object* v___x_701_; uint8_t v___x_702_; 
v_val_699_ = lean_ctor_get(v___x_698_, 0);
lean_inc(v_val_699_);
lean_dec_ref_known(v___x_698_, 1);
v___x_700_ = lean_alloc_closure((void*)(l_Kernel_sub___boxed), 3, 2);
lean_closure_set(v___x_700_, 0, lean_box(0));
lean_closure_set(v___x_700_, 1, v_00_u03c3_685_);
lean_inc_ref(v___x_700_);
v___x_701_ = l_Kernel_subst___redArg(v___x_700_, v___y_692_);
v___x_702_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1(v_val_699_, v___x_701_);
lean_dec_ref(v___x_701_);
lean_dec(v_val_699_);
if (v___x_702_ == 0)
{
lean_object* v___x_703_; 
lean_dec_ref(v___x_700_);
lean_dec_ref(v___y_693_);
lean_dec(v_path_686_);
lean_dec_ref(v_t_681_);
v___x_703_ = lean_box(0);
return v___x_703_;
}
else
{
lean_object* v___x_704_; lean_object* v___x_705_; 
v___x_704_ = l_Kernel_subst___redArg(v___x_700_, v___y_693_);
v___x_705_ = l_Kernel_replaceAt___redArg(v_t_681_, v_path_686_, v___x_704_);
return v___x_705_;
}
}
}
}
v___jp_706_:
{
if (v_fwd_684_ == 0)
{
lean_object* v_lhs_708_; 
v_lhs_708_ = lean_ctor_get(v___x_690_, 0);
lean_inc_ref(v_lhs_708_);
v___y_692_ = v___y_707_;
v___y_693_ = v_lhs_708_;
goto v___jp_691_;
}
else
{
lean_object* v_rhs_709_; 
v_rhs_709_ = lean_ctor_get(v___x_690_, 1);
lean_inc_ref(v_rhs_709_);
v___y_692_ = v___y_707_;
v___y_693_ = v_rhs_709_;
goto v___jp_691_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object* v_R_712_, lean_object* v_t_713_, lean_object* v_st_714_){
_start:
{
lean_object* v_res_715_; 
v_res_715_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___redArg(v_R_712_, v_t_713_, v_st_714_);
lean_dec_ref(v_R_712_);
return v_res_715_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___redArg(lean_object* v_Th_716_, lean_object* v_R_717_, lean_object* v_x_718_, lean_object* v_x_719_){
_start:
{
if (lean_obj_tag(v_x_719_) == 0)
{
lean_object* v___x_720_; 
v___x_720_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_720_, 0, v_x_718_);
return v___x_720_;
}
else
{
lean_object* v_head_721_; lean_object* v_tail_722_; lean_object* v___x_723_; 
v_head_721_ = lean_ctor_get(v_x_719_, 0);
lean_inc(v_head_721_);
v_tail_722_ = lean_ctor_get(v_x_719_, 1);
lean_inc(v_tail_722_);
lean_dec_ref_known(v_x_719_, 2);
v___x_723_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___redArg(v_R_717_, v_x_718_, v_head_721_);
if (lean_obj_tag(v___x_723_) == 0)
{
lean_dec(v_tail_722_);
return v___x_723_;
}
else
{
lean_object* v_val_724_; 
v_val_724_ = lean_ctor_get(v___x_723_, 0);
lean_inc(v_val_724_);
lean_dec_ref_known(v___x_723_, 1);
v_x_718_ = v_val_724_;
v_x_719_ = v_tail_722_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___redArg___boxed(lean_object* v_Th_726_, lean_object* v_R_727_, lean_object* v_x_728_, lean_object* v_x_729_){
_start:
{
lean_object* v_res_730_; 
v_res_730_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___redArg(v_Th_726_, v_R_727_, v_x_728_, v_x_729_);
lean_dec_ref(v_R_727_);
lean_dec(v_Th_726_);
return v_res_730_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Arith_check_spec__0___redArg(lean_object* v_Th_731_, lean_object* v_R_732_, lean_object* v_t1_733_, lean_object* v_t2_734_, lean_object* v_sts_735_){
_start:
{
lean_object* v___x_736_; 
v___x_736_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___redArg(v_Th_731_, v_R_732_, v_t1_733_, v_sts_735_);
if (lean_obj_tag(v___x_736_) == 0)
{
uint8_t v___x_737_; 
v___x_737_ = 0;
return v___x_737_;
}
else
{
lean_object* v_val_738_; uint8_t v___x_739_; 
v_val_738_ = lean_ctor_get(v___x_736_, 0);
lean_inc(v_val_738_);
lean_dec_ref_known(v___x_736_, 1);
v___x_739_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__1(v_val_738_, v_t2_734_);
lean_dec(v_val_738_);
return v___x_739_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Arith_check_spec__0___redArg___boxed(lean_object* v_Th_740_, lean_object* v_R_741_, lean_object* v_t1_742_, lean_object* v_t2_743_, lean_object* v_sts_744_){
_start:
{
uint8_t v_res_745_; lean_object* v_r_746_; 
v_res_745_ = l_Kernel_checkEq___at___00Arith_check_spec__0___redArg(v_Th_740_, v_R_741_, v_t1_742_, v_t2_743_, v_sts_744_);
lean_dec_ref(v_t2_743_);
lean_dec_ref(v_R_741_);
lean_dec(v_Th_740_);
v_r_746_ = lean_box(v_res_745_);
return v_r_746_;
}
}
LEAN_EXPORT uint8_t l_Arith_check(lean_object* v_t1_747_, lean_object* v_t2_748_, lean_object* v_sts_749_){
_start:
{
lean_object* v___x_750_; lean_object* v___x_751_; uint8_t v___x_752_; 
v___x_750_ = ((lean_object*)(l_Arith_Th___closed__0));
v___x_751_ = l_Arith_rules;
v___x_752_ = l_Kernel_checkEq___at___00Arith_check_spec__0___redArg(v___x_750_, v___x_751_, v_t1_747_, v_t2_748_, v_sts_749_);
return v___x_752_;
}
}
LEAN_EXPORT lean_object* l_Arith_check___boxed(lean_object* v_t1_753_, lean_object* v_t2_754_, lean_object* v_sts_755_){
_start:
{
uint8_t v_res_756_; lean_object* v_r_757_; 
v_res_756_ = l_Arith_check(v_t1_753_, v_t2_754_, v_sts_755_);
lean_dec_ref(v_t2_754_);
v_r_757_ = lean_box(v_res_756_);
return v_r_757_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Arith_check_spec__0(lean_object* v_V_758_, lean_object* v_Th_759_, lean_object* v_R_760_, lean_object* v_t1_761_, lean_object* v_t2_762_, lean_object* v_sts_763_){
_start:
{
uint8_t v___x_764_; 
v___x_764_ = l_Kernel_checkEq___at___00Arith_check_spec__0___redArg(v_Th_759_, v_R_760_, v_t1_761_, v_t2_762_, v_sts_763_);
return v___x_764_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Arith_check_spec__0___boxed(lean_object* v_V_765_, lean_object* v_Th_766_, lean_object* v_R_767_, lean_object* v_t1_768_, lean_object* v_t2_769_, lean_object* v_sts_770_){
_start:
{
uint8_t v_res_771_; lean_object* v_r_772_; 
v_res_771_ = l_Kernel_checkEq___at___00Arith_check_spec__0(v_V_765_, v_Th_766_, v_R_767_, v_t1_768_, v_t2_769_, v_sts_770_);
lean_dec_ref(v_t2_769_);
lean_dec_ref(v_R_767_);
lean_dec(v_Th_766_);
v_r_772_ = lean_box(v_res_771_);
return v_r_772_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0(lean_object* v_V_773_, lean_object* v_Th_774_, lean_object* v_R_775_, lean_object* v_x_776_, lean_object* v_x_777_){
_start:
{
lean_object* v___x_778_; 
v___x_778_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___redArg(v_Th_774_, v_R_775_, v_x_776_, v_x_777_);
return v___x_778_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0___boxed(lean_object* v_V_779_, lean_object* v_Th_780_, lean_object* v_R_781_, lean_object* v_x_782_, lean_object* v_x_783_){
_start:
{
lean_object* v_res_784_; 
v_res_784_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0(v_V_779_, v_Th_780_, v_R_781_, v_x_782_, v_x_783_);
lean_dec_ref(v_R_781_);
lean_dec(v_Th_780_);
return v_res_784_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1(lean_object* v_V_785_, lean_object* v_Th_786_, lean_object* v_R_787_, lean_object* v_t_788_, lean_object* v_st_789_){
_start:
{
lean_object* v___x_790_; 
v___x_790_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___redArg(v_R_787_, v_t_788_, v_st_789_);
return v___x_790_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1___boxed(lean_object* v_V_791_, lean_object* v_Th_792_, lean_object* v_R_793_, lean_object* v_t_794_, lean_object* v_st_795_){
_start:
{
lean_object* v_res_796_; 
v_res_796_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Arith_check_spec__0_spec__0_spec__1(v_V_791_, v_Th_792_, v_R_793_, v_t_794_, v_st_795_);
lean_dec_ref(v_R_793_);
lean_dec(v_Th_792_);
return v_res_796_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Kernel(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Arith(uint8_t builtin) {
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
res = initialize_Kernel(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_Arith_addComm = _init_l_Arith_addComm();
lean_mark_persistent(l_Arith_addComm);
l_Arith_addAssoc = _init_l_Arith_addAssoc();
lean_mark_persistent(l_Arith_addAssoc);
l_Arith_addZero = _init_l_Arith_addZero();
lean_mark_persistent(l_Arith_addZero);
l_Arith_mulComm = _init_l_Arith_mulComm();
lean_mark_persistent(l_Arith_mulComm);
l_Arith_mulAssoc = _init_l_Arith_mulAssoc();
lean_mark_persistent(l_Arith_mulAssoc);
l_Arith_mulOne = _init_l_Arith_mulOne();
lean_mark_persistent(l_Arith_mulOne);
l_Arith_mulZero = _init_l_Arith_mulZero();
lean_mark_persistent(l_Arith_mulZero);
l_Arith_distrib = _init_l_Arith_distrib();
lean_mark_persistent(l_Arith_distrib);
l_Arith_negNeg = _init_l_Arith_negNeg();
lean_mark_persistent(l_Arith_negNeg);
l_Arith_addNeg = _init_l_Arith_addNeg();
lean_mark_persistent(l_Arith_addNeg);
l_Arith_foldAdd = _init_l_Arith_foldAdd();
lean_mark_persistent(l_Arith_foldAdd);
l_Arith_foldMul = _init_l_Arith_foldMul();
lean_mark_persistent(l_Arith_foldMul);
l_Arith_rules = _init_l_Arith_rules();
lean_mark_persistent(l_Arith_rules);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
