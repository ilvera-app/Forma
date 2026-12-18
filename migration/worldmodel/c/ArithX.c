// Lean compiler output
// Module: ArithX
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
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* lean_nat_to_int(lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* lean_int_neg(lean_object*);
lean_object* lean_mk_empty_array_with_capacity(lean_object*);
lean_object* lean_array_push(lean_object*, lean_object*);
lean_object* lean_array_get_size(lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* l_Kernel_getAt___redArg(lean_object*, lean_object*);
lean_object* l_Kernel_sub___boxed(lean_object*, lean_object*, lean_object*);
lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
lean_object* l_Kernel_replaceAt___redArg(lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_c_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_c_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_add_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_add_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_mul_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_mul_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_neg_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_neg_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_ArithX_instDecidableEqOp_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_instDecidableEqOp_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_ArithX_instDecidableEqOp(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_instDecidableEqOp___boxed(lean_object*, lean_object*);
static lean_once_cell_t l_ArithX_I___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_I___closed__0;
LEAN_EXPORT lean_object* l_ArithX_I(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_I___boxed(lean_object*, lean_object*);
static const lean_closure_object l_ArithX_Th___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_ArithX_I___boxed, .m_arity = 2, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_ArithX_Th___closed__0 = (const lean_object*)&l_ArithX_Th___closed__0_value;
LEAN_EXPORT const lean_object* l_ArithX_Th = (const lean_object*)&l_ArithX_Th___closed__0_value;
LEAN_EXPORT lean_object* l_ArithX_v(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_lit(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_add(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_mul(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_neg(lean_object*);
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_I_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_I_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_ArithX_eqRule___redArg___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_eqRule___redArg___lam__0___boxed(lean_object*);
static const lean_closure_object l_ArithX_eqRule___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_ArithX_eqRule___redArg___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_ArithX_eqRule___redArg___closed__0 = (const lean_object*)&l_ArithX_eqRule___redArg___closed__0_value;
LEAN_EXPORT lean_object* l_ArithX_eqRule___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_eqRule(lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_ArithX_addComm___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_ArithX_addComm___closed__0 = (const lean_object*)&l_ArithX_addComm___closed__0_value;
static const lean_ctor_object l_ArithX_addComm___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_ArithX_addComm___closed__1 = (const lean_object*)&l_ArithX_addComm___closed__1_value;
static lean_once_cell_t l_ArithX_addComm___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addComm___closed__2;
static lean_once_cell_t l_ArithX_addComm___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addComm___closed__3;
static lean_once_cell_t l_ArithX_addComm___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addComm___closed__4;
LEAN_EXPORT lean_object* l_ArithX_addComm;
static const lean_ctor_object l_ArithX_addAssoc___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_ArithX_addAssoc___closed__0 = (const lean_object*)&l_ArithX_addAssoc___closed__0_value;
static lean_once_cell_t l_ArithX_addAssoc___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addAssoc___closed__1;
static lean_once_cell_t l_ArithX_addAssoc___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addAssoc___closed__2;
static lean_once_cell_t l_ArithX_addAssoc___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addAssoc___closed__3;
static lean_once_cell_t l_ArithX_addAssoc___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addAssoc___closed__4;
LEAN_EXPORT lean_object* l_ArithX_addAssoc;
static lean_once_cell_t l_ArithX_addZero___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addZero___closed__0;
static lean_once_cell_t l_ArithX_addZero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addZero___closed__1;
static lean_once_cell_t l_ArithX_addZero___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addZero___closed__2;
LEAN_EXPORT lean_object* l_ArithX_addZero;
static lean_once_cell_t l_ArithX_mulComm___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulComm___closed__0;
static lean_once_cell_t l_ArithX_mulComm___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulComm___closed__1;
static lean_once_cell_t l_ArithX_mulComm___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulComm___closed__2;
LEAN_EXPORT lean_object* l_ArithX_mulComm;
static lean_once_cell_t l_ArithX_mulAssoc___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulAssoc___closed__0;
static lean_once_cell_t l_ArithX_mulAssoc___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulAssoc___closed__1;
static lean_once_cell_t l_ArithX_mulAssoc___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulAssoc___closed__2;
static lean_once_cell_t l_ArithX_mulAssoc___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulAssoc___closed__3;
LEAN_EXPORT lean_object* l_ArithX_mulAssoc;
static lean_once_cell_t l_ArithX_mulOne___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulOne___closed__0;
static lean_once_cell_t l_ArithX_mulOne___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulOne___closed__1;
static lean_once_cell_t l_ArithX_mulOne___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulOne___closed__2;
static lean_once_cell_t l_ArithX_mulOne___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulOne___closed__3;
LEAN_EXPORT lean_object* l_ArithX_mulOne;
static lean_once_cell_t l_ArithX_mulZero___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulZero___closed__0;
static lean_once_cell_t l_ArithX_mulZero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulZero___closed__1;
LEAN_EXPORT lean_object* l_ArithX_mulZero;
static lean_once_cell_t l_ArithX_distrib___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_distrib___closed__0;
static lean_once_cell_t l_ArithX_distrib___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_distrib___closed__1;
static lean_once_cell_t l_ArithX_distrib___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_distrib___closed__2;
static lean_once_cell_t l_ArithX_distrib___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_distrib___closed__3;
LEAN_EXPORT lean_object* l_ArithX_distrib;
static lean_once_cell_t l_ArithX_negNeg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_negNeg___closed__0;
static lean_once_cell_t l_ArithX_negNeg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_negNeg___closed__1;
static lean_once_cell_t l_ArithX_negNeg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_negNeg___closed__2;
LEAN_EXPORT lean_object* l_ArithX_negNeg;
static lean_once_cell_t l_ArithX_addNeg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addNeg___closed__0;
static lean_once_cell_t l_ArithX_addNeg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_addNeg___closed__1;
LEAN_EXPORT lean_object* l_ArithX_addNeg;
static lean_once_cell_t l_ArithX_mulNegOne___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulNegOne___closed__0;
static lean_once_cell_t l_ArithX_mulNegOne___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulNegOne___closed__1;
static lean_once_cell_t l_ArithX_mulNegOne___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulNegOne___closed__2;
static lean_once_cell_t l_ArithX_mulNegOne___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_mulNegOne___closed__3;
LEAN_EXPORT lean_object* l_ArithX_mulNegOne;
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_foldAdd_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_foldAdd_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_ArithX_foldAdd___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_foldAdd___lam__0___boxed(lean_object*);
static const lean_closure_object l_ArithX_foldAdd___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_ArithX_foldAdd___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_ArithX_foldAdd___closed__0 = (const lean_object*)&l_ArithX_foldAdd___closed__0_value;
static lean_once_cell_t l_ArithX_foldAdd___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_foldAdd___closed__1;
LEAN_EXPORT lean_object* l_ArithX_foldAdd;
LEAN_EXPORT uint8_t l_ArithX_foldMul___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_ArithX_foldMul___lam__0___boxed(lean_object*);
static const lean_closure_object l_ArithX_foldMul___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_ArithX_foldMul___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_ArithX_foldMul___closed__0 = (const lean_object*)&l_ArithX_foldMul___closed__0_value;
static lean_once_cell_t l_ArithX_foldMul___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_foldMul___closed__1;
LEAN_EXPORT lean_object* l_ArithX_foldMul;
static lean_once_cell_t l_ArithX_rules___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_ArithX_rules___closed__0;
LEAN_EXPORT lean_object* l_ArithX_rules;
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1_spec__3(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1_spec__3___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00ArithX_check_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00ArithX_check_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_ArithX_check(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_check___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00ArithX_check_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00ArithX_check_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_ArithX_Op_ctorIdx___impl(lean_object* v_x_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_obj_tag_nat(v_x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_ctorIdx___impl___boxed(lean_object* v_x_3_){
_start:
{
lean_object* v_res_4_; 
v_res_4_ = l_ArithX_Op_ctorIdx___impl(v_x_3_);
lean_dec(v_x_3_);
return v_res_4_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_ctorElim___redArg(lean_object* v_t_5_, lean_object* v_k_6_){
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
LEAN_EXPORT lean_object* l_ArithX_Op_ctorElim(lean_object* v_motive_9_, lean_object* v_ctorIdx_10_, lean_object* v_t_11_, lean_object* v_h_12_, lean_object* v_k_13_){
_start:
{
lean_object* v___x_14_; 
v___x_14_ = l_ArithX_Op_ctorElim___redArg(v_t_11_, v_k_13_);
return v___x_14_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_ctorElim___boxed(lean_object* v_motive_15_, lean_object* v_ctorIdx_16_, lean_object* v_t_17_, lean_object* v_h_18_, lean_object* v_k_19_){
_start:
{
lean_object* v_res_20_; 
v_res_20_ = l_ArithX_Op_ctorElim(v_motive_15_, v_ctorIdx_16_, v_t_17_, v_h_18_, v_k_19_);
lean_dec(v_ctorIdx_16_);
return v_res_20_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_c_elim___redArg(lean_object* v_t_21_, lean_object* v_c_22_){
_start:
{
lean_object* v___x_23_; 
v___x_23_ = l_ArithX_Op_ctorElim___redArg(v_t_21_, v_c_22_);
return v___x_23_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_c_elim(lean_object* v_motive_24_, lean_object* v_t_25_, lean_object* v_h_26_, lean_object* v_c_27_){
_start:
{
lean_object* v___x_28_; 
v___x_28_ = l_ArithX_Op_ctorElim___redArg(v_t_25_, v_c_27_);
return v___x_28_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_add_elim___redArg(lean_object* v_t_29_, lean_object* v_add_30_){
_start:
{
lean_object* v___x_31_; 
v___x_31_ = l_ArithX_Op_ctorElim___redArg(v_t_29_, v_add_30_);
return v___x_31_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_add_elim(lean_object* v_motive_32_, lean_object* v_t_33_, lean_object* v_h_34_, lean_object* v_add_35_){
_start:
{
lean_object* v___x_36_; 
v___x_36_ = l_ArithX_Op_ctorElim___redArg(v_t_33_, v_add_35_);
return v___x_36_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_mul_elim___redArg(lean_object* v_t_37_, lean_object* v_mul_38_){
_start:
{
lean_object* v___x_39_; 
v___x_39_ = l_ArithX_Op_ctorElim___redArg(v_t_37_, v_mul_38_);
return v___x_39_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_mul_elim(lean_object* v_motive_40_, lean_object* v_t_41_, lean_object* v_h_42_, lean_object* v_mul_43_){
_start:
{
lean_object* v___x_44_; 
v___x_44_ = l_ArithX_Op_ctorElim___redArg(v_t_41_, v_mul_43_);
return v___x_44_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_neg_elim___redArg(lean_object* v_t_45_, lean_object* v_neg_46_){
_start:
{
lean_object* v___x_47_; 
v___x_47_ = l_ArithX_Op_ctorElim___redArg(v_t_45_, v_neg_46_);
return v___x_47_;
}
}
LEAN_EXPORT lean_object* l_ArithX_Op_neg_elim(lean_object* v_motive_48_, lean_object* v_t_49_, lean_object* v_h_50_, lean_object* v_neg_51_){
_start:
{
lean_object* v___x_52_; 
v___x_52_ = l_ArithX_Op_ctorElim___redArg(v_t_49_, v_neg_51_);
return v___x_52_;
}
}
LEAN_EXPORT uint8_t l_ArithX_instDecidableEqOp_decEq(lean_object* v_x_53_, lean_object* v_x_54_){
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
LEAN_EXPORT lean_object* l_ArithX_instDecidableEqOp_decEq___boxed(lean_object* v_x_65_, lean_object* v_x_66_){
_start:
{
uint8_t v_res_67_; lean_object* v_r_68_; 
v_res_67_ = l_ArithX_instDecidableEqOp_decEq(v_x_65_, v_x_66_);
lean_dec(v_x_66_);
lean_dec(v_x_65_);
v_r_68_ = lean_box(v_res_67_);
return v_r_68_;
}
}
LEAN_EXPORT uint8_t l_ArithX_instDecidableEqOp(lean_object* v_x_69_, lean_object* v_x_70_){
_start:
{
uint8_t v___x_71_; 
v___x_71_ = l_ArithX_instDecidableEqOp_decEq(v_x_69_, v_x_70_);
return v___x_71_;
}
}
LEAN_EXPORT lean_object* l_ArithX_instDecidableEqOp___boxed(lean_object* v_x_72_, lean_object* v_x_73_){
_start:
{
uint8_t v_res_74_; lean_object* v_r_75_; 
v_res_74_ = l_ArithX_instDecidableEqOp(v_x_72_, v_x_73_);
lean_dec(v_x_73_);
lean_dec(v_x_72_);
v_r_75_ = lean_box(v_res_74_);
return v_r_75_;
}
}
static lean_object* _init_l_ArithX_I___closed__0(void){
_start:
{
lean_object* v___x_76_; lean_object* v___x_77_; 
v___x_76_ = lean_unsigned_to_nat(0u);
v___x_77_ = lean_nat_to_int(v___x_76_);
return v___x_77_;
}
}
LEAN_EXPORT lean_object* l_ArithX_I(lean_object* v_x_78_, lean_object* v_x_79_){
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
v___x_81_ = lean_obj_once(&l_ArithX_I___closed__0, &l_ArithX_I___closed__0_once, _init_l_ArithX_I___closed__0);
return v___x_81_;
}
}
}
LEAN_EXPORT lean_object* l_ArithX_I___boxed(lean_object* v_x_96_, lean_object* v_x_97_){
_start:
{
lean_object* v_res_98_; 
v_res_98_ = l_ArithX_I(v_x_96_, v_x_97_);
lean_dec(v_x_97_);
lean_dec(v_x_96_);
return v_res_98_;
}
}
LEAN_EXPORT lean_object* l_ArithX_v(lean_object* v_i_101_){
_start:
{
lean_object* v___x_102_; 
v___x_102_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_102_, 0, v_i_101_);
return v___x_102_;
}
}
LEAN_EXPORT lean_object* l_ArithX_lit(lean_object* v_n_103_){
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
LEAN_EXPORT lean_object* l_ArithX_add(lean_object* v_a_107_, lean_object* v_b_108_){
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
LEAN_EXPORT lean_object* l_ArithX_mul(lean_object* v_a_114_, lean_object* v_b_115_){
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
LEAN_EXPORT lean_object* l_ArithX_neg(lean_object* v_a_121_){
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
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_I_match__1_splitter___redArg(lean_object* v_x_126_, lean_object* v_x_127_, lean_object* v_h__1_128_, lean_object* v_h__2_129_, lean_object* v_h__3_130_, lean_object* v_h__4_131_, lean_object* v_h__5_132_, lean_object* v_h__6_133_, lean_object* v_h__7_134_){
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
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_I_match__1_splitter(lean_object* v_motive_158_, lean_object* v_x_159_, lean_object* v_x_160_, lean_object* v_h__1_161_, lean_object* v_h__2_162_, lean_object* v_h__3_163_, lean_object* v_h__4_164_, lean_object* v_h__5_165_, lean_object* v_h__6_166_, lean_object* v_h__7_167_){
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
LEAN_EXPORT uint8_t l_ArithX_eqRule___redArg___lam__0(lean_object* v_x_191_){
_start:
{
uint8_t v___x_192_; 
v___x_192_ = 1;
return v___x_192_;
}
}
LEAN_EXPORT lean_object* l_ArithX_eqRule___redArg___lam__0___boxed(lean_object* v_x_193_){
_start:
{
uint8_t v_res_194_; lean_object* v_r_195_; 
v_res_194_ = l_ArithX_eqRule___redArg___lam__0(v_x_193_);
lean_dec(v_x_193_);
v_r_195_ = lean_box(v_res_194_);
return v_r_195_;
}
}
LEAN_EXPORT lean_object* l_ArithX_eqRule___redArg(lean_object* v_lhs_197_, lean_object* v_rhs_198_){
_start:
{
lean_object* v___f_199_; lean_object* v___x_200_; 
v___f_199_ = ((lean_object*)(l_ArithX_eqRule___redArg___closed__0));
v___x_200_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_200_, 0, v_lhs_197_);
lean_ctor_set(v___x_200_, 1, v_rhs_198_);
lean_ctor_set(v___x_200_, 2, v___f_199_);
return v___x_200_;
}
}
LEAN_EXPORT lean_object* l_ArithX_eqRule(lean_object* v_lhs_201_, lean_object* v_rhs_202_, lean_object* v_h_203_){
_start:
{
lean_object* v___x_204_; 
v___x_204_ = l_ArithX_eqRule___redArg(v_lhs_201_, v_rhs_202_);
return v___x_204_;
}
}
static lean_object* _init_l_ArithX_addComm___closed__2(void){
_start:
{
lean_object* v___x_209_; lean_object* v___x_210_; lean_object* v___x_211_; 
v___x_209_ = ((lean_object*)(l_ArithX_addComm___closed__1));
v___x_210_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_211_ = l_ArithX_add(v___x_210_, v___x_209_);
return v___x_211_;
}
}
static lean_object* _init_l_ArithX_addComm___closed__3(void){
_start:
{
lean_object* v___x_212_; lean_object* v___x_213_; lean_object* v___x_214_; 
v___x_212_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_213_ = ((lean_object*)(l_ArithX_addComm___closed__1));
v___x_214_ = l_ArithX_add(v___x_213_, v___x_212_);
return v___x_214_;
}
}
static lean_object* _init_l_ArithX_addComm___closed__4(void){
_start:
{
lean_object* v___x_215_; lean_object* v___x_216_; lean_object* v___x_217_; 
v___x_215_ = lean_obj_once(&l_ArithX_addComm___closed__3, &l_ArithX_addComm___closed__3_once, _init_l_ArithX_addComm___closed__3);
v___x_216_ = lean_obj_once(&l_ArithX_addComm___closed__2, &l_ArithX_addComm___closed__2_once, _init_l_ArithX_addComm___closed__2);
v___x_217_ = l_ArithX_eqRule___redArg(v___x_216_, v___x_215_);
return v___x_217_;
}
}
static lean_object* _init_l_ArithX_addComm(void){
_start:
{
lean_object* v___x_218_; 
v___x_218_ = lean_obj_once(&l_ArithX_addComm___closed__4, &l_ArithX_addComm___closed__4_once, _init_l_ArithX_addComm___closed__4);
return v___x_218_;
}
}
static lean_object* _init_l_ArithX_addAssoc___closed__1(void){
_start:
{
lean_object* v___x_221_; lean_object* v___x_222_; lean_object* v___x_223_; 
v___x_221_ = ((lean_object*)(l_ArithX_addAssoc___closed__0));
v___x_222_ = lean_obj_once(&l_ArithX_addComm___closed__2, &l_ArithX_addComm___closed__2_once, _init_l_ArithX_addComm___closed__2);
v___x_223_ = l_ArithX_add(v___x_222_, v___x_221_);
return v___x_223_;
}
}
static lean_object* _init_l_ArithX_addAssoc___closed__2(void){
_start:
{
lean_object* v___x_224_; lean_object* v___x_225_; lean_object* v___x_226_; 
v___x_224_ = ((lean_object*)(l_ArithX_addAssoc___closed__0));
v___x_225_ = ((lean_object*)(l_ArithX_addComm___closed__1));
v___x_226_ = l_ArithX_add(v___x_225_, v___x_224_);
return v___x_226_;
}
}
static lean_object* _init_l_ArithX_addAssoc___closed__3(void){
_start:
{
lean_object* v___x_227_; lean_object* v___x_228_; lean_object* v___x_229_; 
v___x_227_ = lean_obj_once(&l_ArithX_addAssoc___closed__2, &l_ArithX_addAssoc___closed__2_once, _init_l_ArithX_addAssoc___closed__2);
v___x_228_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_229_ = l_ArithX_add(v___x_228_, v___x_227_);
return v___x_229_;
}
}
static lean_object* _init_l_ArithX_addAssoc___closed__4(void){
_start:
{
lean_object* v___x_230_; lean_object* v___x_231_; lean_object* v___x_232_; 
v___x_230_ = lean_obj_once(&l_ArithX_addAssoc___closed__3, &l_ArithX_addAssoc___closed__3_once, _init_l_ArithX_addAssoc___closed__3);
v___x_231_ = lean_obj_once(&l_ArithX_addAssoc___closed__1, &l_ArithX_addAssoc___closed__1_once, _init_l_ArithX_addAssoc___closed__1);
v___x_232_ = l_ArithX_eqRule___redArg(v___x_231_, v___x_230_);
return v___x_232_;
}
}
static lean_object* _init_l_ArithX_addAssoc(void){
_start:
{
lean_object* v___x_233_; 
v___x_233_ = lean_obj_once(&l_ArithX_addAssoc___closed__4, &l_ArithX_addAssoc___closed__4_once, _init_l_ArithX_addAssoc___closed__4);
return v___x_233_;
}
}
static lean_object* _init_l_ArithX_addZero___closed__0(void){
_start:
{
lean_object* v___x_234_; lean_object* v___x_235_; 
v___x_234_ = lean_obj_once(&l_ArithX_I___closed__0, &l_ArithX_I___closed__0_once, _init_l_ArithX_I___closed__0);
v___x_235_ = l_ArithX_lit(v___x_234_);
return v___x_235_;
}
}
static lean_object* _init_l_ArithX_addZero___closed__1(void){
_start:
{
lean_object* v___x_236_; lean_object* v___x_237_; lean_object* v___x_238_; 
v___x_236_ = lean_obj_once(&l_ArithX_addZero___closed__0, &l_ArithX_addZero___closed__0_once, _init_l_ArithX_addZero___closed__0);
v___x_237_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_238_ = l_ArithX_add(v___x_237_, v___x_236_);
return v___x_238_;
}
}
static lean_object* _init_l_ArithX_addZero___closed__2(void){
_start:
{
lean_object* v___x_239_; lean_object* v___x_240_; lean_object* v___x_241_; 
v___x_239_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_240_ = lean_obj_once(&l_ArithX_addZero___closed__1, &l_ArithX_addZero___closed__1_once, _init_l_ArithX_addZero___closed__1);
v___x_241_ = l_ArithX_eqRule___redArg(v___x_240_, v___x_239_);
return v___x_241_;
}
}
static lean_object* _init_l_ArithX_addZero(void){
_start:
{
lean_object* v___x_242_; 
v___x_242_ = lean_obj_once(&l_ArithX_addZero___closed__2, &l_ArithX_addZero___closed__2_once, _init_l_ArithX_addZero___closed__2);
return v___x_242_;
}
}
static lean_object* _init_l_ArithX_mulComm___closed__0(void){
_start:
{
lean_object* v___x_243_; lean_object* v___x_244_; lean_object* v___x_245_; 
v___x_243_ = ((lean_object*)(l_ArithX_addComm___closed__1));
v___x_244_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_245_ = l_ArithX_mul(v___x_244_, v___x_243_);
return v___x_245_;
}
}
static lean_object* _init_l_ArithX_mulComm___closed__1(void){
_start:
{
lean_object* v___x_246_; lean_object* v___x_247_; lean_object* v___x_248_; 
v___x_246_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_247_ = ((lean_object*)(l_ArithX_addComm___closed__1));
v___x_248_ = l_ArithX_mul(v___x_247_, v___x_246_);
return v___x_248_;
}
}
static lean_object* _init_l_ArithX_mulComm___closed__2(void){
_start:
{
lean_object* v___x_249_; lean_object* v___x_250_; lean_object* v___x_251_; 
v___x_249_ = lean_obj_once(&l_ArithX_mulComm___closed__1, &l_ArithX_mulComm___closed__1_once, _init_l_ArithX_mulComm___closed__1);
v___x_250_ = lean_obj_once(&l_ArithX_mulComm___closed__0, &l_ArithX_mulComm___closed__0_once, _init_l_ArithX_mulComm___closed__0);
v___x_251_ = l_ArithX_eqRule___redArg(v___x_250_, v___x_249_);
return v___x_251_;
}
}
static lean_object* _init_l_ArithX_mulComm(void){
_start:
{
lean_object* v___x_252_; 
v___x_252_ = lean_obj_once(&l_ArithX_mulComm___closed__2, &l_ArithX_mulComm___closed__2_once, _init_l_ArithX_mulComm___closed__2);
return v___x_252_;
}
}
static lean_object* _init_l_ArithX_mulAssoc___closed__0(void){
_start:
{
lean_object* v___x_253_; lean_object* v___x_254_; lean_object* v___x_255_; 
v___x_253_ = ((lean_object*)(l_ArithX_addAssoc___closed__0));
v___x_254_ = lean_obj_once(&l_ArithX_mulComm___closed__0, &l_ArithX_mulComm___closed__0_once, _init_l_ArithX_mulComm___closed__0);
v___x_255_ = l_ArithX_mul(v___x_254_, v___x_253_);
return v___x_255_;
}
}
static lean_object* _init_l_ArithX_mulAssoc___closed__1(void){
_start:
{
lean_object* v___x_256_; lean_object* v___x_257_; lean_object* v___x_258_; 
v___x_256_ = ((lean_object*)(l_ArithX_addAssoc___closed__0));
v___x_257_ = ((lean_object*)(l_ArithX_addComm___closed__1));
v___x_258_ = l_ArithX_mul(v___x_257_, v___x_256_);
return v___x_258_;
}
}
static lean_object* _init_l_ArithX_mulAssoc___closed__2(void){
_start:
{
lean_object* v___x_259_; lean_object* v___x_260_; lean_object* v___x_261_; 
v___x_259_ = lean_obj_once(&l_ArithX_mulAssoc___closed__1, &l_ArithX_mulAssoc___closed__1_once, _init_l_ArithX_mulAssoc___closed__1);
v___x_260_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_261_ = l_ArithX_mul(v___x_260_, v___x_259_);
return v___x_261_;
}
}
static lean_object* _init_l_ArithX_mulAssoc___closed__3(void){
_start:
{
lean_object* v___x_262_; lean_object* v___x_263_; lean_object* v___x_264_; 
v___x_262_ = lean_obj_once(&l_ArithX_mulAssoc___closed__2, &l_ArithX_mulAssoc___closed__2_once, _init_l_ArithX_mulAssoc___closed__2);
v___x_263_ = lean_obj_once(&l_ArithX_mulAssoc___closed__0, &l_ArithX_mulAssoc___closed__0_once, _init_l_ArithX_mulAssoc___closed__0);
v___x_264_ = l_ArithX_eqRule___redArg(v___x_263_, v___x_262_);
return v___x_264_;
}
}
static lean_object* _init_l_ArithX_mulAssoc(void){
_start:
{
lean_object* v___x_265_; 
v___x_265_ = lean_obj_once(&l_ArithX_mulAssoc___closed__3, &l_ArithX_mulAssoc___closed__3_once, _init_l_ArithX_mulAssoc___closed__3);
return v___x_265_;
}
}
static lean_object* _init_l_ArithX_mulOne___closed__0(void){
_start:
{
lean_object* v___x_266_; lean_object* v___x_267_; 
v___x_266_ = lean_unsigned_to_nat(1u);
v___x_267_ = lean_nat_to_int(v___x_266_);
return v___x_267_;
}
}
static lean_object* _init_l_ArithX_mulOne___closed__1(void){
_start:
{
lean_object* v___x_268_; lean_object* v___x_269_; 
v___x_268_ = lean_obj_once(&l_ArithX_mulOne___closed__0, &l_ArithX_mulOne___closed__0_once, _init_l_ArithX_mulOne___closed__0);
v___x_269_ = l_ArithX_lit(v___x_268_);
return v___x_269_;
}
}
static lean_object* _init_l_ArithX_mulOne___closed__2(void){
_start:
{
lean_object* v___x_270_; lean_object* v___x_271_; lean_object* v___x_272_; 
v___x_270_ = lean_obj_once(&l_ArithX_mulOne___closed__1, &l_ArithX_mulOne___closed__1_once, _init_l_ArithX_mulOne___closed__1);
v___x_271_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_272_ = l_ArithX_mul(v___x_271_, v___x_270_);
return v___x_272_;
}
}
static lean_object* _init_l_ArithX_mulOne___closed__3(void){
_start:
{
lean_object* v___x_273_; lean_object* v___x_274_; lean_object* v___x_275_; 
v___x_273_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_274_ = lean_obj_once(&l_ArithX_mulOne___closed__2, &l_ArithX_mulOne___closed__2_once, _init_l_ArithX_mulOne___closed__2);
v___x_275_ = l_ArithX_eqRule___redArg(v___x_274_, v___x_273_);
return v___x_275_;
}
}
static lean_object* _init_l_ArithX_mulOne(void){
_start:
{
lean_object* v___x_276_; 
v___x_276_ = lean_obj_once(&l_ArithX_mulOne___closed__3, &l_ArithX_mulOne___closed__3_once, _init_l_ArithX_mulOne___closed__3);
return v___x_276_;
}
}
static lean_object* _init_l_ArithX_mulZero___closed__0(void){
_start:
{
lean_object* v___x_277_; lean_object* v___x_278_; lean_object* v___x_279_; 
v___x_277_ = lean_obj_once(&l_ArithX_addZero___closed__0, &l_ArithX_addZero___closed__0_once, _init_l_ArithX_addZero___closed__0);
v___x_278_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_279_ = l_ArithX_mul(v___x_278_, v___x_277_);
return v___x_279_;
}
}
static lean_object* _init_l_ArithX_mulZero___closed__1(void){
_start:
{
lean_object* v___x_280_; lean_object* v___x_281_; lean_object* v___x_282_; 
v___x_280_ = lean_obj_once(&l_ArithX_addZero___closed__0, &l_ArithX_addZero___closed__0_once, _init_l_ArithX_addZero___closed__0);
v___x_281_ = lean_obj_once(&l_ArithX_mulZero___closed__0, &l_ArithX_mulZero___closed__0_once, _init_l_ArithX_mulZero___closed__0);
v___x_282_ = l_ArithX_eqRule___redArg(v___x_281_, v___x_280_);
return v___x_282_;
}
}
static lean_object* _init_l_ArithX_mulZero(void){
_start:
{
lean_object* v___x_283_; 
v___x_283_ = lean_obj_once(&l_ArithX_mulZero___closed__1, &l_ArithX_mulZero___closed__1_once, _init_l_ArithX_mulZero___closed__1);
return v___x_283_;
}
}
static lean_object* _init_l_ArithX_distrib___closed__0(void){
_start:
{
lean_object* v___x_284_; lean_object* v___x_285_; lean_object* v___x_286_; 
v___x_284_ = lean_obj_once(&l_ArithX_addAssoc___closed__2, &l_ArithX_addAssoc___closed__2_once, _init_l_ArithX_addAssoc___closed__2);
v___x_285_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_286_ = l_ArithX_mul(v___x_285_, v___x_284_);
return v___x_286_;
}
}
static lean_object* _init_l_ArithX_distrib___closed__1(void){
_start:
{
lean_object* v___x_287_; lean_object* v___x_288_; lean_object* v___x_289_; 
v___x_287_ = ((lean_object*)(l_ArithX_addAssoc___closed__0));
v___x_288_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_289_ = l_ArithX_mul(v___x_288_, v___x_287_);
return v___x_289_;
}
}
static lean_object* _init_l_ArithX_distrib___closed__2(void){
_start:
{
lean_object* v___x_290_; lean_object* v___x_291_; lean_object* v___x_292_; 
v___x_290_ = lean_obj_once(&l_ArithX_distrib___closed__1, &l_ArithX_distrib___closed__1_once, _init_l_ArithX_distrib___closed__1);
v___x_291_ = lean_obj_once(&l_ArithX_mulComm___closed__0, &l_ArithX_mulComm___closed__0_once, _init_l_ArithX_mulComm___closed__0);
v___x_292_ = l_ArithX_add(v___x_291_, v___x_290_);
return v___x_292_;
}
}
static lean_object* _init_l_ArithX_distrib___closed__3(void){
_start:
{
lean_object* v___x_293_; lean_object* v___x_294_; lean_object* v___x_295_; 
v___x_293_ = lean_obj_once(&l_ArithX_distrib___closed__2, &l_ArithX_distrib___closed__2_once, _init_l_ArithX_distrib___closed__2);
v___x_294_ = lean_obj_once(&l_ArithX_distrib___closed__0, &l_ArithX_distrib___closed__0_once, _init_l_ArithX_distrib___closed__0);
v___x_295_ = l_ArithX_eqRule___redArg(v___x_294_, v___x_293_);
return v___x_295_;
}
}
static lean_object* _init_l_ArithX_distrib(void){
_start:
{
lean_object* v___x_296_; 
v___x_296_ = lean_obj_once(&l_ArithX_distrib___closed__3, &l_ArithX_distrib___closed__3_once, _init_l_ArithX_distrib___closed__3);
return v___x_296_;
}
}
static lean_object* _init_l_ArithX_negNeg___closed__0(void){
_start:
{
lean_object* v___x_297_; lean_object* v___x_298_; 
v___x_297_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_298_ = l_ArithX_neg(v___x_297_);
return v___x_298_;
}
}
static lean_object* _init_l_ArithX_negNeg___closed__1(void){
_start:
{
lean_object* v___x_299_; lean_object* v___x_300_; 
v___x_299_ = lean_obj_once(&l_ArithX_negNeg___closed__0, &l_ArithX_negNeg___closed__0_once, _init_l_ArithX_negNeg___closed__0);
v___x_300_ = l_ArithX_neg(v___x_299_);
return v___x_300_;
}
}
static lean_object* _init_l_ArithX_negNeg___closed__2(void){
_start:
{
lean_object* v___x_301_; lean_object* v___x_302_; lean_object* v___x_303_; 
v___x_301_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_302_ = lean_obj_once(&l_ArithX_negNeg___closed__1, &l_ArithX_negNeg___closed__1_once, _init_l_ArithX_negNeg___closed__1);
v___x_303_ = l_ArithX_eqRule___redArg(v___x_302_, v___x_301_);
return v___x_303_;
}
}
static lean_object* _init_l_ArithX_negNeg(void){
_start:
{
lean_object* v___x_304_; 
v___x_304_ = lean_obj_once(&l_ArithX_negNeg___closed__2, &l_ArithX_negNeg___closed__2_once, _init_l_ArithX_negNeg___closed__2);
return v___x_304_;
}
}
static lean_object* _init_l_ArithX_addNeg___closed__0(void){
_start:
{
lean_object* v___x_305_; lean_object* v___x_306_; lean_object* v___x_307_; 
v___x_305_ = lean_obj_once(&l_ArithX_negNeg___closed__0, &l_ArithX_negNeg___closed__0_once, _init_l_ArithX_negNeg___closed__0);
v___x_306_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_307_ = l_ArithX_add(v___x_306_, v___x_305_);
return v___x_307_;
}
}
static lean_object* _init_l_ArithX_addNeg___closed__1(void){
_start:
{
lean_object* v___x_308_; lean_object* v___x_309_; lean_object* v___x_310_; 
v___x_308_ = lean_obj_once(&l_ArithX_addZero___closed__0, &l_ArithX_addZero___closed__0_once, _init_l_ArithX_addZero___closed__0);
v___x_309_ = lean_obj_once(&l_ArithX_addNeg___closed__0, &l_ArithX_addNeg___closed__0_once, _init_l_ArithX_addNeg___closed__0);
v___x_310_ = l_ArithX_eqRule___redArg(v___x_309_, v___x_308_);
return v___x_310_;
}
}
static lean_object* _init_l_ArithX_addNeg(void){
_start:
{
lean_object* v___x_311_; 
v___x_311_ = lean_obj_once(&l_ArithX_addNeg___closed__1, &l_ArithX_addNeg___closed__1_once, _init_l_ArithX_addNeg___closed__1);
return v___x_311_;
}
}
static lean_object* _init_l_ArithX_mulNegOne___closed__0(void){
_start:
{
lean_object* v___x_312_; lean_object* v___x_313_; 
v___x_312_ = lean_obj_once(&l_ArithX_mulOne___closed__0, &l_ArithX_mulOne___closed__0_once, _init_l_ArithX_mulOne___closed__0);
v___x_313_ = lean_int_neg(v___x_312_);
return v___x_313_;
}
}
static lean_object* _init_l_ArithX_mulNegOne___closed__1(void){
_start:
{
lean_object* v___x_314_; lean_object* v___x_315_; 
v___x_314_ = lean_obj_once(&l_ArithX_mulNegOne___closed__0, &l_ArithX_mulNegOne___closed__0_once, _init_l_ArithX_mulNegOne___closed__0);
v___x_315_ = l_ArithX_lit(v___x_314_);
return v___x_315_;
}
}
static lean_object* _init_l_ArithX_mulNegOne___closed__2(void){
_start:
{
lean_object* v___x_316_; lean_object* v___x_317_; lean_object* v___x_318_; 
v___x_316_ = lean_obj_once(&l_ArithX_mulNegOne___closed__1, &l_ArithX_mulNegOne___closed__1_once, _init_l_ArithX_mulNegOne___closed__1);
v___x_317_ = ((lean_object*)(l_ArithX_addComm___closed__0));
v___x_318_ = l_ArithX_mul(v___x_317_, v___x_316_);
return v___x_318_;
}
}
static lean_object* _init_l_ArithX_mulNegOne___closed__3(void){
_start:
{
lean_object* v___x_319_; lean_object* v___x_320_; lean_object* v___x_321_; 
v___x_319_ = lean_obj_once(&l_ArithX_negNeg___closed__0, &l_ArithX_negNeg___closed__0_once, _init_l_ArithX_negNeg___closed__0);
v___x_320_ = lean_obj_once(&l_ArithX_mulNegOne___closed__2, &l_ArithX_mulNegOne___closed__2_once, _init_l_ArithX_mulNegOne___closed__2);
v___x_321_ = l_ArithX_eqRule___redArg(v___x_320_, v___x_319_);
return v___x_321_;
}
}
static lean_object* _init_l_ArithX_mulNegOne(void){
_start:
{
lean_object* v___x_322_; 
v___x_322_ = lean_obj_once(&l_ArithX_mulNegOne___closed__3, &l_ArithX_mulNegOne___closed__3_once, _init_l_ArithX_mulNegOne___closed__3);
return v___x_322_;
}
}
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_foldAdd_match__1_splitter___redArg(lean_object* v_00_u03c3l_323_, lean_object* v_h__1_324_, lean_object* v_h__2_325_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_323_) == 1)
{
lean_object* v_head_326_; 
v_head_326_ = lean_ctor_get(v_00_u03c3l_323_, 0);
if (lean_obj_tag(v_head_326_) == 1)
{
lean_object* v_a_327_; 
v_a_327_ = lean_ctor_get(v_head_326_, 0);
if (lean_obj_tag(v_a_327_) == 0)
{
lean_object* v_a_328_; 
v_a_328_ = lean_ctor_get(v_head_326_, 1);
if (lean_obj_tag(v_a_328_) == 0)
{
lean_object* v_tail_329_; 
v_tail_329_ = lean_ctor_get(v_00_u03c3l_323_, 1);
lean_inc(v_tail_329_);
if (lean_obj_tag(v_tail_329_) == 1)
{
lean_object* v_head_330_; 
v_head_330_ = lean_ctor_get(v_tail_329_, 0);
lean_inc(v_head_330_);
if (lean_obj_tag(v_head_330_) == 1)
{
lean_object* v_a_331_; 
v_a_331_ = lean_ctor_get(v_head_330_, 0);
lean_inc(v_a_331_);
if (lean_obj_tag(v_a_331_) == 0)
{
lean_object* v_a_332_; lean_object* v___x_334_; uint8_t v_isShared_335_; uint8_t v_isSharedCheck_428_; 
v_a_332_ = lean_ctor_get(v_head_330_, 1);
v_isSharedCheck_428_ = !lean_is_exclusive(v_head_330_);
if (v_isSharedCheck_428_ == 0)
{
lean_object* v_unused_429_; 
v_unused_429_ = lean_ctor_get(v_head_330_, 0);
lean_dec(v_unused_429_);
v___x_334_ = v_head_330_;
v_isShared_335_ = v_isSharedCheck_428_;
goto v_resetjp_333_;
}
else
{
lean_inc(v_a_332_);
lean_dec(v_head_330_);
v___x_334_ = lean_box(0);
v_isShared_335_ = v_isSharedCheck_428_;
goto v_resetjp_333_;
}
v_resetjp_333_:
{
if (lean_obj_tag(v_a_332_) == 0)
{
lean_object* v___x_337_; uint8_t v_isShared_338_; uint8_t v_isSharedCheck_424_; 
lean_inc_ref(v_a_327_);
v_isSharedCheck_424_ = !lean_is_exclusive(v_00_u03c3l_323_);
if (v_isSharedCheck_424_ == 0)
{
lean_object* v_unused_425_; lean_object* v_unused_426_; 
v_unused_425_ = lean_ctor_get(v_00_u03c3l_323_, 1);
lean_dec(v_unused_425_);
v_unused_426_ = lean_ctor_get(v_00_u03c3l_323_, 0);
lean_dec(v_unused_426_);
v___x_337_ = v_00_u03c3l_323_;
v_isShared_338_ = v_isSharedCheck_424_;
goto v_resetjp_336_;
}
else
{
lean_dec(v_00_u03c3l_323_);
v___x_337_ = lean_box(0);
v_isShared_338_ = v_isSharedCheck_424_;
goto v_resetjp_336_;
}
v_resetjp_336_:
{
lean_object* v_tail_339_; 
v_tail_339_ = lean_ctor_get(v_tail_329_, 1);
lean_inc(v_tail_339_);
if (lean_obj_tag(v_tail_339_) == 1)
{
lean_object* v_head_340_; 
v_head_340_ = lean_ctor_get(v_tail_339_, 0);
lean_inc(v_head_340_);
if (lean_obj_tag(v_head_340_) == 1)
{
lean_object* v_a_341_; 
v_a_341_ = lean_ctor_get(v_head_340_, 0);
if (lean_obj_tag(v_a_341_) == 0)
{
lean_object* v_a_342_; lean_object* v___x_344_; uint8_t v_isShared_345_; uint8_t v_isSharedCheck_383_; 
lean_inc_ref(v_a_341_);
v_a_342_ = lean_ctor_get(v_head_340_, 1);
v_isSharedCheck_383_ = !lean_is_exclusive(v_head_340_);
if (v_isSharedCheck_383_ == 0)
{
lean_object* v_unused_384_; 
v_unused_384_ = lean_ctor_get(v_head_340_, 0);
lean_dec(v_unused_384_);
v___x_344_ = v_head_340_;
v_isShared_345_ = v_isSharedCheck_383_;
goto v_resetjp_343_;
}
else
{
lean_inc(v_a_342_);
lean_dec(v_head_340_);
v___x_344_ = lean_box(0);
v_isShared_345_ = v_isSharedCheck_383_;
goto v_resetjp_343_;
}
v_resetjp_343_:
{
if (lean_obj_tag(v_a_342_) == 0)
{
lean_object* v___x_347_; uint8_t v_isShared_348_; uint8_t v_isSharedCheck_367_; 
v_isSharedCheck_367_ = !lean_is_exclusive(v_tail_329_);
if (v_isSharedCheck_367_ == 0)
{
lean_object* v_unused_368_; lean_object* v_unused_369_; 
v_unused_368_ = lean_ctor_get(v_tail_329_, 1);
lean_dec(v_unused_368_);
v_unused_369_ = lean_ctor_get(v_tail_329_, 0);
lean_dec(v_unused_369_);
v___x_347_ = v_tail_329_;
v_isShared_348_ = v_isSharedCheck_367_;
goto v_resetjp_346_;
}
else
{
lean_dec(v_tail_329_);
v___x_347_ = lean_box(0);
v_isShared_348_ = v_isSharedCheck_367_;
goto v_resetjp_346_;
}
v_resetjp_346_:
{
lean_object* v_tail_349_; 
v_tail_349_ = lean_ctor_get(v_tail_339_, 1);
if (lean_obj_tag(v_tail_349_) == 0)
{
lean_object* v_a_350_; lean_object* v_a_351_; lean_object* v_a_352_; lean_object* v___x_353_; 
lean_del_object(v___x_347_);
lean_del_object(v___x_344_);
lean_dec_ref_known(v_tail_339_, 2);
lean_del_object(v___x_337_);
lean_del_object(v___x_334_);
lean_dec(v_h__2_325_);
v_a_350_ = lean_ctor_get(v_a_327_, 0);
lean_inc(v_a_350_);
lean_dec_ref_known(v_a_327_, 1);
v_a_351_ = lean_ctor_get(v_a_331_, 0);
lean_inc(v_a_351_);
lean_dec_ref_known(v_a_331_, 1);
v_a_352_ = lean_ctor_get(v_a_341_, 0);
lean_inc(v_a_352_);
lean_dec_ref_known(v_a_341_, 1);
v___x_353_ = lean_apply_3(v_h__1_324_, v_a_350_, v_a_351_, v_a_352_);
return v___x_353_;
}
else
{
lean_object* v___x_355_; 
lean_dec_ref_known(v_a_341_, 1);
lean_dec(v_h__1_324_);
if (v_isShared_345_ == 0)
{
lean_ctor_set(v___x_344_, 0, v_a_327_);
v___x_355_ = v___x_344_;
goto v_reusejp_354_;
}
else
{
lean_object* v_reuseFailAlloc_366_; 
v_reuseFailAlloc_366_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_366_, 0, v_a_327_);
lean_ctor_set(v_reuseFailAlloc_366_, 1, v_a_342_);
v___x_355_ = v_reuseFailAlloc_366_;
goto v_reusejp_354_;
}
v_reusejp_354_:
{
lean_object* v___x_357_; 
if (v_isShared_335_ == 0)
{
lean_ctor_set(v___x_334_, 1, v_a_342_);
v___x_357_ = v___x_334_;
goto v_reusejp_356_;
}
else
{
lean_object* v_reuseFailAlloc_365_; 
v_reuseFailAlloc_365_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_365_, 0, v_a_331_);
lean_ctor_set(v_reuseFailAlloc_365_, 1, v_a_342_);
v___x_357_ = v_reuseFailAlloc_365_;
goto v_reusejp_356_;
}
v_reusejp_356_:
{
lean_object* v___x_359_; 
if (v_isShared_348_ == 0)
{
lean_ctor_set(v___x_347_, 0, v___x_357_);
v___x_359_ = v___x_347_;
goto v_reusejp_358_;
}
else
{
lean_object* v_reuseFailAlloc_364_; 
v_reuseFailAlloc_364_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_364_, 0, v___x_357_);
lean_ctor_set(v_reuseFailAlloc_364_, 1, v_tail_339_);
v___x_359_ = v_reuseFailAlloc_364_;
goto v_reusejp_358_;
}
v_reusejp_358_:
{
lean_object* v___x_361_; 
if (v_isShared_338_ == 0)
{
lean_ctor_set(v___x_337_, 1, v___x_359_);
lean_ctor_set(v___x_337_, 0, v___x_355_);
v___x_361_ = v___x_337_;
goto v_reusejp_360_;
}
else
{
lean_object* v_reuseFailAlloc_363_; 
v_reuseFailAlloc_363_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_363_, 0, v___x_355_);
lean_ctor_set(v_reuseFailAlloc_363_, 1, v___x_359_);
v___x_361_ = v_reuseFailAlloc_363_;
goto v_reusejp_360_;
}
v_reusejp_360_:
{
lean_object* v___x_362_; 
v___x_362_ = lean_apply_2(v_h__2_325_, v___x_361_, lean_box(0));
return v___x_362_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_371_; uint8_t v_isShared_372_; uint8_t v_isSharedCheck_380_; 
lean_dec(v_a_342_);
lean_dec_ref_known(v_a_341_, 1);
lean_del_object(v___x_337_);
lean_del_object(v___x_334_);
lean_dec_ref_known(v_a_331_, 1);
lean_dec(v_h__1_324_);
v_isSharedCheck_380_ = !lean_is_exclusive(v_tail_339_);
if (v_isSharedCheck_380_ == 0)
{
lean_object* v_unused_381_; lean_object* v_unused_382_; 
v_unused_381_ = lean_ctor_get(v_tail_339_, 1);
lean_dec(v_unused_381_);
v_unused_382_ = lean_ctor_get(v_tail_339_, 0);
lean_dec(v_unused_382_);
v___x_371_ = v_tail_339_;
v_isShared_372_ = v_isSharedCheck_380_;
goto v_resetjp_370_;
}
else
{
lean_dec(v_tail_339_);
v___x_371_ = lean_box(0);
v_isShared_372_ = v_isSharedCheck_380_;
goto v_resetjp_370_;
}
v_resetjp_370_:
{
lean_object* v___x_374_; 
if (v_isShared_345_ == 0)
{
lean_ctor_set(v___x_344_, 1, v_a_332_);
lean_ctor_set(v___x_344_, 0, v_a_327_);
v___x_374_ = v___x_344_;
goto v_reusejp_373_;
}
else
{
lean_object* v_reuseFailAlloc_379_; 
v_reuseFailAlloc_379_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_379_, 0, v_a_327_);
lean_ctor_set(v_reuseFailAlloc_379_, 1, v_a_332_);
v___x_374_ = v_reuseFailAlloc_379_;
goto v_reusejp_373_;
}
v_reusejp_373_:
{
lean_object* v___x_376_; 
if (v_isShared_372_ == 0)
{
lean_ctor_set(v___x_371_, 1, v_tail_329_);
lean_ctor_set(v___x_371_, 0, v___x_374_);
v___x_376_ = v___x_371_;
goto v_reusejp_375_;
}
else
{
lean_object* v_reuseFailAlloc_378_; 
v_reuseFailAlloc_378_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_378_, 0, v___x_374_);
lean_ctor_set(v_reuseFailAlloc_378_, 1, v_tail_329_);
v___x_376_ = v_reuseFailAlloc_378_;
goto v_reusejp_375_;
}
v_reusejp_375_:
{
lean_object* v___x_377_; 
v___x_377_ = lean_apply_2(v_h__2_325_, v___x_376_, lean_box(0));
return v___x_377_;
}
}
}
}
}
}
else
{
lean_object* v___x_386_; uint8_t v_isShared_387_; uint8_t v_isSharedCheck_401_; 
lean_del_object(v___x_337_);
lean_del_object(v___x_334_);
lean_dec_ref_known(v_a_331_, 1);
lean_dec(v_h__1_324_);
v_isSharedCheck_401_ = !lean_is_exclusive(v_tail_339_);
if (v_isSharedCheck_401_ == 0)
{
lean_object* v_unused_402_; lean_object* v_unused_403_; 
v_unused_402_ = lean_ctor_get(v_tail_339_, 1);
lean_dec(v_unused_402_);
v_unused_403_ = lean_ctor_get(v_tail_339_, 0);
lean_dec(v_unused_403_);
v___x_386_ = v_tail_339_;
v_isShared_387_ = v_isSharedCheck_401_;
goto v_resetjp_385_;
}
else
{
lean_dec(v_tail_339_);
v___x_386_ = lean_box(0);
v_isShared_387_ = v_isSharedCheck_401_;
goto v_resetjp_385_;
}
v_resetjp_385_:
{
lean_object* v___x_389_; uint8_t v_isShared_390_; uint8_t v_isSharedCheck_398_; 
v_isSharedCheck_398_ = !lean_is_exclusive(v_head_340_);
if (v_isSharedCheck_398_ == 0)
{
lean_object* v_unused_399_; lean_object* v_unused_400_; 
v_unused_399_ = lean_ctor_get(v_head_340_, 1);
lean_dec(v_unused_399_);
v_unused_400_ = lean_ctor_get(v_head_340_, 0);
lean_dec(v_unused_400_);
v___x_389_ = v_head_340_;
v_isShared_390_ = v_isSharedCheck_398_;
goto v_resetjp_388_;
}
else
{
lean_dec(v_head_340_);
v___x_389_ = lean_box(0);
v_isShared_390_ = v_isSharedCheck_398_;
goto v_resetjp_388_;
}
v_resetjp_388_:
{
lean_object* v___x_392_; 
if (v_isShared_390_ == 0)
{
lean_ctor_set(v___x_389_, 1, v_a_332_);
lean_ctor_set(v___x_389_, 0, v_a_327_);
v___x_392_ = v___x_389_;
goto v_reusejp_391_;
}
else
{
lean_object* v_reuseFailAlloc_397_; 
v_reuseFailAlloc_397_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_397_, 0, v_a_327_);
lean_ctor_set(v_reuseFailAlloc_397_, 1, v_a_332_);
v___x_392_ = v_reuseFailAlloc_397_;
goto v_reusejp_391_;
}
v_reusejp_391_:
{
lean_object* v___x_394_; 
if (v_isShared_387_ == 0)
{
lean_ctor_set(v___x_386_, 1, v_tail_329_);
lean_ctor_set(v___x_386_, 0, v___x_392_);
v___x_394_ = v___x_386_;
goto v_reusejp_393_;
}
else
{
lean_object* v_reuseFailAlloc_396_; 
v_reuseFailAlloc_396_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_396_, 0, v___x_392_);
lean_ctor_set(v_reuseFailAlloc_396_, 1, v_tail_329_);
v___x_394_ = v_reuseFailAlloc_396_;
goto v_reusejp_393_;
}
v_reusejp_393_:
{
lean_object* v___x_395_; 
v___x_395_ = lean_apply_2(v_h__2_325_, v___x_394_, lean_box(0));
return v___x_395_;
}
}
}
}
}
}
else
{
lean_object* v___x_405_; uint8_t v_isShared_406_; uint8_t v_isSharedCheck_414_; 
lean_dec(v_head_340_);
lean_del_object(v___x_337_);
lean_dec_ref_known(v_a_331_, 1);
lean_dec(v_h__1_324_);
v_isSharedCheck_414_ = !lean_is_exclusive(v_tail_339_);
if (v_isSharedCheck_414_ == 0)
{
lean_object* v_unused_415_; lean_object* v_unused_416_; 
v_unused_415_ = lean_ctor_get(v_tail_339_, 1);
lean_dec(v_unused_415_);
v_unused_416_ = lean_ctor_get(v_tail_339_, 0);
lean_dec(v_unused_416_);
v___x_405_ = v_tail_339_;
v_isShared_406_ = v_isSharedCheck_414_;
goto v_resetjp_404_;
}
else
{
lean_dec(v_tail_339_);
v___x_405_ = lean_box(0);
v_isShared_406_ = v_isSharedCheck_414_;
goto v_resetjp_404_;
}
v_resetjp_404_:
{
lean_object* v___x_408_; 
if (v_isShared_335_ == 0)
{
lean_ctor_set(v___x_334_, 0, v_a_327_);
v___x_408_ = v___x_334_;
goto v_reusejp_407_;
}
else
{
lean_object* v_reuseFailAlloc_413_; 
v_reuseFailAlloc_413_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_413_, 0, v_a_327_);
lean_ctor_set(v_reuseFailAlloc_413_, 1, v_a_332_);
v___x_408_ = v_reuseFailAlloc_413_;
goto v_reusejp_407_;
}
v_reusejp_407_:
{
lean_object* v___x_410_; 
if (v_isShared_406_ == 0)
{
lean_ctor_set(v___x_405_, 1, v_tail_329_);
lean_ctor_set(v___x_405_, 0, v___x_408_);
v___x_410_ = v___x_405_;
goto v_reusejp_409_;
}
else
{
lean_object* v_reuseFailAlloc_412_; 
v_reuseFailAlloc_412_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_412_, 0, v___x_408_);
lean_ctor_set(v_reuseFailAlloc_412_, 1, v_tail_329_);
v___x_410_ = v_reuseFailAlloc_412_;
goto v_reusejp_409_;
}
v_reusejp_409_:
{
lean_object* v___x_411_; 
v___x_411_ = lean_apply_2(v_h__2_325_, v___x_410_, lean_box(0));
return v___x_411_;
}
}
}
}
}
else
{
lean_object* v___x_418_; 
lean_dec(v_tail_339_);
lean_dec_ref_known(v_a_331_, 1);
lean_dec(v_h__1_324_);
if (v_isShared_335_ == 0)
{
lean_ctor_set(v___x_334_, 0, v_a_327_);
v___x_418_ = v___x_334_;
goto v_reusejp_417_;
}
else
{
lean_object* v_reuseFailAlloc_423_; 
v_reuseFailAlloc_423_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_423_, 0, v_a_327_);
lean_ctor_set(v_reuseFailAlloc_423_, 1, v_a_332_);
v___x_418_ = v_reuseFailAlloc_423_;
goto v_reusejp_417_;
}
v_reusejp_417_:
{
lean_object* v___x_420_; 
if (v_isShared_338_ == 0)
{
lean_ctor_set(v___x_337_, 0, v___x_418_);
v___x_420_ = v___x_337_;
goto v_reusejp_419_;
}
else
{
lean_object* v_reuseFailAlloc_422_; 
v_reuseFailAlloc_422_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_422_, 0, v___x_418_);
lean_ctor_set(v_reuseFailAlloc_422_, 1, v_tail_329_);
v___x_420_ = v_reuseFailAlloc_422_;
goto v_reusejp_419_;
}
v_reusejp_419_:
{
lean_object* v___x_421_; 
v___x_421_ = lean_apply_2(v_h__2_325_, v___x_420_, lean_box(0));
return v___x_421_;
}
}
}
}
}
else
{
lean_object* v___x_427_; 
lean_del_object(v___x_334_);
lean_dec_ref_known(v_a_331_, 1);
lean_dec(v_a_332_);
lean_dec_ref_known(v_tail_329_, 2);
lean_dec(v_h__1_324_);
v___x_427_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_427_;
}
}
}
else
{
lean_object* v___x_430_; 
lean_dec(v_a_331_);
lean_dec_ref_known(v_head_330_, 2);
lean_dec_ref_known(v_tail_329_, 2);
lean_dec(v_h__1_324_);
v___x_430_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_430_;
}
}
else
{
lean_object* v___x_431_; 
lean_dec_ref_known(v_tail_329_, 2);
lean_dec(v_head_330_);
lean_dec(v_h__1_324_);
v___x_431_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_431_;
}
}
else
{
lean_object* v___x_432_; 
lean_dec(v_tail_329_);
lean_dec(v_h__1_324_);
v___x_432_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_432_;
}
}
else
{
lean_object* v___x_433_; 
lean_dec(v_h__1_324_);
v___x_433_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_433_;
}
}
else
{
lean_object* v___x_434_; 
lean_dec(v_h__1_324_);
v___x_434_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_434_;
}
}
else
{
lean_object* v___x_435_; 
lean_dec(v_h__1_324_);
v___x_435_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_435_;
}
}
else
{
lean_object* v___x_436_; 
lean_dec(v_h__1_324_);
v___x_436_ = lean_apply_2(v_h__2_325_, v_00_u03c3l_323_, lean_box(0));
return v___x_436_;
}
}
}
LEAN_EXPORT lean_object* l___private_ArithX_0__ArithX_foldAdd_match__1_splitter(lean_object* v_motive_437_, lean_object* v_00_u03c3l_438_, lean_object* v_h__1_439_, lean_object* v_h__2_440_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_438_) == 1)
{
lean_object* v_head_441_; 
v_head_441_ = lean_ctor_get(v_00_u03c3l_438_, 0);
if (lean_obj_tag(v_head_441_) == 1)
{
lean_object* v_a_442_; 
v_a_442_ = lean_ctor_get(v_head_441_, 0);
if (lean_obj_tag(v_a_442_) == 0)
{
lean_object* v_a_443_; 
v_a_443_ = lean_ctor_get(v_head_441_, 1);
if (lean_obj_tag(v_a_443_) == 0)
{
lean_object* v_tail_444_; 
v_tail_444_ = lean_ctor_get(v_00_u03c3l_438_, 1);
lean_inc(v_tail_444_);
if (lean_obj_tag(v_tail_444_) == 1)
{
lean_object* v_head_445_; 
v_head_445_ = lean_ctor_get(v_tail_444_, 0);
lean_inc(v_head_445_);
if (lean_obj_tag(v_head_445_) == 1)
{
lean_object* v_a_446_; 
v_a_446_ = lean_ctor_get(v_head_445_, 0);
lean_inc(v_a_446_);
if (lean_obj_tag(v_a_446_) == 0)
{
lean_object* v_a_447_; lean_object* v___x_449_; uint8_t v_isShared_450_; uint8_t v_isSharedCheck_543_; 
v_a_447_ = lean_ctor_get(v_head_445_, 1);
v_isSharedCheck_543_ = !lean_is_exclusive(v_head_445_);
if (v_isSharedCheck_543_ == 0)
{
lean_object* v_unused_544_; 
v_unused_544_ = lean_ctor_get(v_head_445_, 0);
lean_dec(v_unused_544_);
v___x_449_ = v_head_445_;
v_isShared_450_ = v_isSharedCheck_543_;
goto v_resetjp_448_;
}
else
{
lean_inc(v_a_447_);
lean_dec(v_head_445_);
v___x_449_ = lean_box(0);
v_isShared_450_ = v_isSharedCheck_543_;
goto v_resetjp_448_;
}
v_resetjp_448_:
{
if (lean_obj_tag(v_a_447_) == 0)
{
lean_object* v___x_452_; uint8_t v_isShared_453_; uint8_t v_isSharedCheck_539_; 
lean_inc_ref(v_a_442_);
v_isSharedCheck_539_ = !lean_is_exclusive(v_00_u03c3l_438_);
if (v_isSharedCheck_539_ == 0)
{
lean_object* v_unused_540_; lean_object* v_unused_541_; 
v_unused_540_ = lean_ctor_get(v_00_u03c3l_438_, 1);
lean_dec(v_unused_540_);
v_unused_541_ = lean_ctor_get(v_00_u03c3l_438_, 0);
lean_dec(v_unused_541_);
v___x_452_ = v_00_u03c3l_438_;
v_isShared_453_ = v_isSharedCheck_539_;
goto v_resetjp_451_;
}
else
{
lean_dec(v_00_u03c3l_438_);
v___x_452_ = lean_box(0);
v_isShared_453_ = v_isSharedCheck_539_;
goto v_resetjp_451_;
}
v_resetjp_451_:
{
lean_object* v_tail_454_; 
v_tail_454_ = lean_ctor_get(v_tail_444_, 1);
lean_inc(v_tail_454_);
if (lean_obj_tag(v_tail_454_) == 1)
{
lean_object* v_head_455_; 
v_head_455_ = lean_ctor_get(v_tail_454_, 0);
lean_inc(v_head_455_);
if (lean_obj_tag(v_head_455_) == 1)
{
lean_object* v_a_456_; 
v_a_456_ = lean_ctor_get(v_head_455_, 0);
if (lean_obj_tag(v_a_456_) == 0)
{
lean_object* v_a_457_; lean_object* v___x_459_; uint8_t v_isShared_460_; uint8_t v_isSharedCheck_498_; 
lean_inc_ref(v_a_456_);
v_a_457_ = lean_ctor_get(v_head_455_, 1);
v_isSharedCheck_498_ = !lean_is_exclusive(v_head_455_);
if (v_isSharedCheck_498_ == 0)
{
lean_object* v_unused_499_; 
v_unused_499_ = lean_ctor_get(v_head_455_, 0);
lean_dec(v_unused_499_);
v___x_459_ = v_head_455_;
v_isShared_460_ = v_isSharedCheck_498_;
goto v_resetjp_458_;
}
else
{
lean_inc(v_a_457_);
lean_dec(v_head_455_);
v___x_459_ = lean_box(0);
v_isShared_460_ = v_isSharedCheck_498_;
goto v_resetjp_458_;
}
v_resetjp_458_:
{
if (lean_obj_tag(v_a_457_) == 0)
{
lean_object* v___x_462_; uint8_t v_isShared_463_; uint8_t v_isSharedCheck_482_; 
v_isSharedCheck_482_ = !lean_is_exclusive(v_tail_444_);
if (v_isSharedCheck_482_ == 0)
{
lean_object* v_unused_483_; lean_object* v_unused_484_; 
v_unused_483_ = lean_ctor_get(v_tail_444_, 1);
lean_dec(v_unused_483_);
v_unused_484_ = lean_ctor_get(v_tail_444_, 0);
lean_dec(v_unused_484_);
v___x_462_ = v_tail_444_;
v_isShared_463_ = v_isSharedCheck_482_;
goto v_resetjp_461_;
}
else
{
lean_dec(v_tail_444_);
v___x_462_ = lean_box(0);
v_isShared_463_ = v_isSharedCheck_482_;
goto v_resetjp_461_;
}
v_resetjp_461_:
{
lean_object* v_tail_464_; 
v_tail_464_ = lean_ctor_get(v_tail_454_, 1);
if (lean_obj_tag(v_tail_464_) == 0)
{
lean_object* v_a_465_; lean_object* v_a_466_; lean_object* v_a_467_; lean_object* v___x_468_; 
lean_del_object(v___x_462_);
lean_del_object(v___x_459_);
lean_dec_ref_known(v_tail_454_, 2);
lean_del_object(v___x_452_);
lean_del_object(v___x_449_);
lean_dec(v_h__2_440_);
v_a_465_ = lean_ctor_get(v_a_442_, 0);
lean_inc(v_a_465_);
lean_dec_ref_known(v_a_442_, 1);
v_a_466_ = lean_ctor_get(v_a_446_, 0);
lean_inc(v_a_466_);
lean_dec_ref_known(v_a_446_, 1);
v_a_467_ = lean_ctor_get(v_a_456_, 0);
lean_inc(v_a_467_);
lean_dec_ref_known(v_a_456_, 1);
v___x_468_ = lean_apply_3(v_h__1_439_, v_a_465_, v_a_466_, v_a_467_);
return v___x_468_;
}
else
{
lean_object* v___x_470_; 
lean_dec_ref_known(v_a_456_, 1);
lean_dec(v_h__1_439_);
if (v_isShared_460_ == 0)
{
lean_ctor_set(v___x_459_, 0, v_a_442_);
v___x_470_ = v___x_459_;
goto v_reusejp_469_;
}
else
{
lean_object* v_reuseFailAlloc_481_; 
v_reuseFailAlloc_481_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_481_, 0, v_a_442_);
lean_ctor_set(v_reuseFailAlloc_481_, 1, v_a_457_);
v___x_470_ = v_reuseFailAlloc_481_;
goto v_reusejp_469_;
}
v_reusejp_469_:
{
lean_object* v___x_472_; 
if (v_isShared_450_ == 0)
{
lean_ctor_set(v___x_449_, 1, v_a_457_);
v___x_472_ = v___x_449_;
goto v_reusejp_471_;
}
else
{
lean_object* v_reuseFailAlloc_480_; 
v_reuseFailAlloc_480_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_480_, 0, v_a_446_);
lean_ctor_set(v_reuseFailAlloc_480_, 1, v_a_457_);
v___x_472_ = v_reuseFailAlloc_480_;
goto v_reusejp_471_;
}
v_reusejp_471_:
{
lean_object* v___x_474_; 
if (v_isShared_463_ == 0)
{
lean_ctor_set(v___x_462_, 0, v___x_472_);
v___x_474_ = v___x_462_;
goto v_reusejp_473_;
}
else
{
lean_object* v_reuseFailAlloc_479_; 
v_reuseFailAlloc_479_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_479_, 0, v___x_472_);
lean_ctor_set(v_reuseFailAlloc_479_, 1, v_tail_454_);
v___x_474_ = v_reuseFailAlloc_479_;
goto v_reusejp_473_;
}
v_reusejp_473_:
{
lean_object* v___x_476_; 
if (v_isShared_453_ == 0)
{
lean_ctor_set(v___x_452_, 1, v___x_474_);
lean_ctor_set(v___x_452_, 0, v___x_470_);
v___x_476_ = v___x_452_;
goto v_reusejp_475_;
}
else
{
lean_object* v_reuseFailAlloc_478_; 
v_reuseFailAlloc_478_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_478_, 0, v___x_470_);
lean_ctor_set(v_reuseFailAlloc_478_, 1, v___x_474_);
v___x_476_ = v_reuseFailAlloc_478_;
goto v_reusejp_475_;
}
v_reusejp_475_:
{
lean_object* v___x_477_; 
v___x_477_ = lean_apply_2(v_h__2_440_, v___x_476_, lean_box(0));
return v___x_477_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_486_; uint8_t v_isShared_487_; uint8_t v_isSharedCheck_495_; 
lean_dec_ref_known(v_a_456_, 1);
lean_dec(v_a_457_);
lean_del_object(v___x_452_);
lean_del_object(v___x_449_);
lean_dec_ref_known(v_a_446_, 1);
lean_dec(v_h__1_439_);
v_isSharedCheck_495_ = !lean_is_exclusive(v_tail_454_);
if (v_isSharedCheck_495_ == 0)
{
lean_object* v_unused_496_; lean_object* v_unused_497_; 
v_unused_496_ = lean_ctor_get(v_tail_454_, 1);
lean_dec(v_unused_496_);
v_unused_497_ = lean_ctor_get(v_tail_454_, 0);
lean_dec(v_unused_497_);
v___x_486_ = v_tail_454_;
v_isShared_487_ = v_isSharedCheck_495_;
goto v_resetjp_485_;
}
else
{
lean_dec(v_tail_454_);
v___x_486_ = lean_box(0);
v_isShared_487_ = v_isSharedCheck_495_;
goto v_resetjp_485_;
}
v_resetjp_485_:
{
lean_object* v___x_489_; 
if (v_isShared_460_ == 0)
{
lean_ctor_set(v___x_459_, 1, v_a_447_);
lean_ctor_set(v___x_459_, 0, v_a_442_);
v___x_489_ = v___x_459_;
goto v_reusejp_488_;
}
else
{
lean_object* v_reuseFailAlloc_494_; 
v_reuseFailAlloc_494_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_494_, 0, v_a_442_);
lean_ctor_set(v_reuseFailAlloc_494_, 1, v_a_447_);
v___x_489_ = v_reuseFailAlloc_494_;
goto v_reusejp_488_;
}
v_reusejp_488_:
{
lean_object* v___x_491_; 
if (v_isShared_487_ == 0)
{
lean_ctor_set(v___x_486_, 1, v_tail_444_);
lean_ctor_set(v___x_486_, 0, v___x_489_);
v___x_491_ = v___x_486_;
goto v_reusejp_490_;
}
else
{
lean_object* v_reuseFailAlloc_493_; 
v_reuseFailAlloc_493_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_493_, 0, v___x_489_);
lean_ctor_set(v_reuseFailAlloc_493_, 1, v_tail_444_);
v___x_491_ = v_reuseFailAlloc_493_;
goto v_reusejp_490_;
}
v_reusejp_490_:
{
lean_object* v___x_492_; 
v___x_492_ = lean_apply_2(v_h__2_440_, v___x_491_, lean_box(0));
return v___x_492_;
}
}
}
}
}
}
else
{
lean_object* v___x_501_; uint8_t v_isShared_502_; uint8_t v_isSharedCheck_516_; 
lean_del_object(v___x_452_);
lean_del_object(v___x_449_);
lean_dec_ref_known(v_a_446_, 1);
lean_dec(v_h__1_439_);
v_isSharedCheck_516_ = !lean_is_exclusive(v_tail_454_);
if (v_isSharedCheck_516_ == 0)
{
lean_object* v_unused_517_; lean_object* v_unused_518_; 
v_unused_517_ = lean_ctor_get(v_tail_454_, 1);
lean_dec(v_unused_517_);
v_unused_518_ = lean_ctor_get(v_tail_454_, 0);
lean_dec(v_unused_518_);
v___x_501_ = v_tail_454_;
v_isShared_502_ = v_isSharedCheck_516_;
goto v_resetjp_500_;
}
else
{
lean_dec(v_tail_454_);
v___x_501_ = lean_box(0);
v_isShared_502_ = v_isSharedCheck_516_;
goto v_resetjp_500_;
}
v_resetjp_500_:
{
lean_object* v___x_504_; uint8_t v_isShared_505_; uint8_t v_isSharedCheck_513_; 
v_isSharedCheck_513_ = !lean_is_exclusive(v_head_455_);
if (v_isSharedCheck_513_ == 0)
{
lean_object* v_unused_514_; lean_object* v_unused_515_; 
v_unused_514_ = lean_ctor_get(v_head_455_, 1);
lean_dec(v_unused_514_);
v_unused_515_ = lean_ctor_get(v_head_455_, 0);
lean_dec(v_unused_515_);
v___x_504_ = v_head_455_;
v_isShared_505_ = v_isSharedCheck_513_;
goto v_resetjp_503_;
}
else
{
lean_dec(v_head_455_);
v___x_504_ = lean_box(0);
v_isShared_505_ = v_isSharedCheck_513_;
goto v_resetjp_503_;
}
v_resetjp_503_:
{
lean_object* v___x_507_; 
if (v_isShared_505_ == 0)
{
lean_ctor_set(v___x_504_, 1, v_a_447_);
lean_ctor_set(v___x_504_, 0, v_a_442_);
v___x_507_ = v___x_504_;
goto v_reusejp_506_;
}
else
{
lean_object* v_reuseFailAlloc_512_; 
v_reuseFailAlloc_512_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_512_, 0, v_a_442_);
lean_ctor_set(v_reuseFailAlloc_512_, 1, v_a_447_);
v___x_507_ = v_reuseFailAlloc_512_;
goto v_reusejp_506_;
}
v_reusejp_506_:
{
lean_object* v___x_509_; 
if (v_isShared_502_ == 0)
{
lean_ctor_set(v___x_501_, 1, v_tail_444_);
lean_ctor_set(v___x_501_, 0, v___x_507_);
v___x_509_ = v___x_501_;
goto v_reusejp_508_;
}
else
{
lean_object* v_reuseFailAlloc_511_; 
v_reuseFailAlloc_511_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_511_, 0, v___x_507_);
lean_ctor_set(v_reuseFailAlloc_511_, 1, v_tail_444_);
v___x_509_ = v_reuseFailAlloc_511_;
goto v_reusejp_508_;
}
v_reusejp_508_:
{
lean_object* v___x_510_; 
v___x_510_ = lean_apply_2(v_h__2_440_, v___x_509_, lean_box(0));
return v___x_510_;
}
}
}
}
}
}
else
{
lean_object* v___x_520_; uint8_t v_isShared_521_; uint8_t v_isSharedCheck_529_; 
lean_dec(v_head_455_);
lean_del_object(v___x_452_);
lean_dec_ref_known(v_a_446_, 1);
lean_dec(v_h__1_439_);
v_isSharedCheck_529_ = !lean_is_exclusive(v_tail_454_);
if (v_isSharedCheck_529_ == 0)
{
lean_object* v_unused_530_; lean_object* v_unused_531_; 
v_unused_530_ = lean_ctor_get(v_tail_454_, 1);
lean_dec(v_unused_530_);
v_unused_531_ = lean_ctor_get(v_tail_454_, 0);
lean_dec(v_unused_531_);
v___x_520_ = v_tail_454_;
v_isShared_521_ = v_isSharedCheck_529_;
goto v_resetjp_519_;
}
else
{
lean_dec(v_tail_454_);
v___x_520_ = lean_box(0);
v_isShared_521_ = v_isSharedCheck_529_;
goto v_resetjp_519_;
}
v_resetjp_519_:
{
lean_object* v___x_523_; 
if (v_isShared_450_ == 0)
{
lean_ctor_set(v___x_449_, 0, v_a_442_);
v___x_523_ = v___x_449_;
goto v_reusejp_522_;
}
else
{
lean_object* v_reuseFailAlloc_528_; 
v_reuseFailAlloc_528_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_528_, 0, v_a_442_);
lean_ctor_set(v_reuseFailAlloc_528_, 1, v_a_447_);
v___x_523_ = v_reuseFailAlloc_528_;
goto v_reusejp_522_;
}
v_reusejp_522_:
{
lean_object* v___x_525_; 
if (v_isShared_521_ == 0)
{
lean_ctor_set(v___x_520_, 1, v_tail_444_);
lean_ctor_set(v___x_520_, 0, v___x_523_);
v___x_525_ = v___x_520_;
goto v_reusejp_524_;
}
else
{
lean_object* v_reuseFailAlloc_527_; 
v_reuseFailAlloc_527_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_527_, 0, v___x_523_);
lean_ctor_set(v_reuseFailAlloc_527_, 1, v_tail_444_);
v___x_525_ = v_reuseFailAlloc_527_;
goto v_reusejp_524_;
}
v_reusejp_524_:
{
lean_object* v___x_526_; 
v___x_526_ = lean_apply_2(v_h__2_440_, v___x_525_, lean_box(0));
return v___x_526_;
}
}
}
}
}
else
{
lean_object* v___x_533_; 
lean_dec(v_tail_454_);
lean_dec_ref_known(v_a_446_, 1);
lean_dec(v_h__1_439_);
if (v_isShared_450_ == 0)
{
lean_ctor_set(v___x_449_, 0, v_a_442_);
v___x_533_ = v___x_449_;
goto v_reusejp_532_;
}
else
{
lean_object* v_reuseFailAlloc_538_; 
v_reuseFailAlloc_538_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_538_, 0, v_a_442_);
lean_ctor_set(v_reuseFailAlloc_538_, 1, v_a_447_);
v___x_533_ = v_reuseFailAlloc_538_;
goto v_reusejp_532_;
}
v_reusejp_532_:
{
lean_object* v___x_535_; 
if (v_isShared_453_ == 0)
{
lean_ctor_set(v___x_452_, 0, v___x_533_);
v___x_535_ = v___x_452_;
goto v_reusejp_534_;
}
else
{
lean_object* v_reuseFailAlloc_537_; 
v_reuseFailAlloc_537_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_537_, 0, v___x_533_);
lean_ctor_set(v_reuseFailAlloc_537_, 1, v_tail_444_);
v___x_535_ = v_reuseFailAlloc_537_;
goto v_reusejp_534_;
}
v_reusejp_534_:
{
lean_object* v___x_536_; 
v___x_536_ = lean_apply_2(v_h__2_440_, v___x_535_, lean_box(0));
return v___x_536_;
}
}
}
}
}
else
{
lean_object* v___x_542_; 
lean_del_object(v___x_449_);
lean_dec_ref_known(v_a_446_, 1);
lean_dec(v_a_447_);
lean_dec_ref_known(v_tail_444_, 2);
lean_dec(v_h__1_439_);
v___x_542_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_542_;
}
}
}
else
{
lean_object* v___x_545_; 
lean_dec_ref_known(v_head_445_, 2);
lean_dec(v_a_446_);
lean_dec_ref_known(v_tail_444_, 2);
lean_dec(v_h__1_439_);
v___x_545_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_545_;
}
}
else
{
lean_object* v___x_546_; 
lean_dec_ref_known(v_tail_444_, 2);
lean_dec(v_head_445_);
lean_dec(v_h__1_439_);
v___x_546_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_546_;
}
}
else
{
lean_object* v___x_547_; 
lean_dec(v_tail_444_);
lean_dec(v_h__1_439_);
v___x_547_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_547_;
}
}
else
{
lean_object* v___x_548_; 
lean_dec(v_h__1_439_);
v___x_548_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_548_;
}
}
else
{
lean_object* v___x_549_; 
lean_dec(v_h__1_439_);
v___x_549_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_549_;
}
}
else
{
lean_object* v___x_550_; 
lean_dec(v_h__1_439_);
v___x_550_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_550_;
}
}
else
{
lean_object* v___x_551_; 
lean_dec(v_h__1_439_);
v___x_551_ = lean_apply_2(v_h__2_440_, v_00_u03c3l_438_, lean_box(0));
return v___x_551_;
}
}
}
LEAN_EXPORT uint8_t l_ArithX_foldAdd___lam__0(lean_object* v_00_u03c3l_552_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_552_) == 1)
{
lean_object* v_head_553_; 
v_head_553_ = lean_ctor_get(v_00_u03c3l_552_, 0);
if (lean_obj_tag(v_head_553_) == 1)
{
lean_object* v_a_554_; 
v_a_554_ = lean_ctor_get(v_head_553_, 0);
if (lean_obj_tag(v_a_554_) == 0)
{
lean_object* v_a_555_; 
v_a_555_ = lean_ctor_get(v_head_553_, 1);
if (lean_obj_tag(v_a_555_) == 0)
{
lean_object* v_tail_556_; 
v_tail_556_ = lean_ctor_get(v_00_u03c3l_552_, 1);
if (lean_obj_tag(v_tail_556_) == 1)
{
lean_object* v_head_557_; 
v_head_557_ = lean_ctor_get(v_tail_556_, 0);
if (lean_obj_tag(v_head_557_) == 1)
{
lean_object* v_a_558_; 
v_a_558_ = lean_ctor_get(v_head_557_, 0);
if (lean_obj_tag(v_a_558_) == 0)
{
lean_object* v_a_559_; 
v_a_559_ = lean_ctor_get(v_head_557_, 1);
if (lean_obj_tag(v_a_559_) == 0)
{
lean_object* v_tail_560_; 
v_tail_560_ = lean_ctor_get(v_tail_556_, 1);
if (lean_obj_tag(v_tail_560_) == 1)
{
lean_object* v_head_561_; 
v_head_561_ = lean_ctor_get(v_tail_560_, 0);
if (lean_obj_tag(v_head_561_) == 1)
{
lean_object* v_a_562_; 
v_a_562_ = lean_ctor_get(v_head_561_, 0);
if (lean_obj_tag(v_a_562_) == 0)
{
lean_object* v_a_563_; 
v_a_563_ = lean_ctor_get(v_head_561_, 1);
if (lean_obj_tag(v_a_563_) == 0)
{
lean_object* v_tail_564_; 
v_tail_564_ = lean_ctor_get(v_tail_560_, 1);
if (lean_obj_tag(v_tail_564_) == 0)
{
lean_object* v_a_565_; lean_object* v_a_566_; lean_object* v_a_567_; lean_object* v___x_568_; uint8_t v___x_569_; 
v_a_565_ = lean_ctor_get(v_a_554_, 0);
v_a_566_ = lean_ctor_get(v_a_558_, 0);
v_a_567_ = lean_ctor_get(v_a_562_, 0);
v___x_568_ = lean_int_add(v_a_565_, v_a_566_);
v___x_569_ = lean_int_dec_eq(v_a_567_, v___x_568_);
lean_dec(v___x_568_);
return v___x_569_;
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
else
{
uint8_t v___x_572_; 
v___x_572_ = 0;
return v___x_572_;
}
}
else
{
uint8_t v___x_573_; 
v___x_573_ = 0;
return v___x_573_;
}
}
else
{
uint8_t v___x_574_; 
v___x_574_ = 0;
return v___x_574_;
}
}
else
{
uint8_t v___x_575_; 
v___x_575_ = 0;
return v___x_575_;
}
}
else
{
uint8_t v___x_576_; 
v___x_576_ = 0;
return v___x_576_;
}
}
else
{
uint8_t v___x_577_; 
v___x_577_ = 0;
return v___x_577_;
}
}
else
{
uint8_t v___x_578_; 
v___x_578_ = 0;
return v___x_578_;
}
}
else
{
uint8_t v___x_579_; 
v___x_579_ = 0;
return v___x_579_;
}
}
else
{
uint8_t v___x_580_; 
v___x_580_ = 0;
return v___x_580_;
}
}
else
{
uint8_t v___x_581_; 
v___x_581_ = 0;
return v___x_581_;
}
}
else
{
uint8_t v___x_582_; 
v___x_582_ = 0;
return v___x_582_;
}
}
}
LEAN_EXPORT lean_object* l_ArithX_foldAdd___lam__0___boxed(lean_object* v_00_u03c3l_583_){
_start:
{
uint8_t v_res_584_; lean_object* v_r_585_; 
v_res_584_ = l_ArithX_foldAdd___lam__0(v_00_u03c3l_583_);
lean_dec(v_00_u03c3l_583_);
v_r_585_ = lean_box(v_res_584_);
return v_r_585_;
}
}
static lean_object* _init_l_ArithX_foldAdd___closed__1(void){
_start:
{
lean_object* v___f_587_; lean_object* v___x_588_; lean_object* v___x_589_; lean_object* v___x_590_; 
v___f_587_ = ((lean_object*)(l_ArithX_foldAdd___closed__0));
v___x_588_ = ((lean_object*)(l_ArithX_addAssoc___closed__0));
v___x_589_ = lean_obj_once(&l_ArithX_addComm___closed__2, &l_ArithX_addComm___closed__2_once, _init_l_ArithX_addComm___closed__2);
v___x_590_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_590_, 0, v___x_589_);
lean_ctor_set(v___x_590_, 1, v___x_588_);
lean_ctor_set(v___x_590_, 2, v___f_587_);
return v___x_590_;
}
}
static lean_object* _init_l_ArithX_foldAdd(void){
_start:
{
lean_object* v___x_591_; 
v___x_591_ = lean_obj_once(&l_ArithX_foldAdd___closed__1, &l_ArithX_foldAdd___closed__1_once, _init_l_ArithX_foldAdd___closed__1);
return v___x_591_;
}
}
LEAN_EXPORT uint8_t l_ArithX_foldMul___lam__0(lean_object* v_00_u03c3l_592_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_592_) == 1)
{
lean_object* v_head_593_; 
v_head_593_ = lean_ctor_get(v_00_u03c3l_592_, 0);
if (lean_obj_tag(v_head_593_) == 1)
{
lean_object* v_a_594_; 
v_a_594_ = lean_ctor_get(v_head_593_, 0);
if (lean_obj_tag(v_a_594_) == 0)
{
lean_object* v_a_595_; 
v_a_595_ = lean_ctor_get(v_head_593_, 1);
if (lean_obj_tag(v_a_595_) == 0)
{
lean_object* v_tail_596_; 
v_tail_596_ = lean_ctor_get(v_00_u03c3l_592_, 1);
if (lean_obj_tag(v_tail_596_) == 1)
{
lean_object* v_head_597_; 
v_head_597_ = lean_ctor_get(v_tail_596_, 0);
if (lean_obj_tag(v_head_597_) == 1)
{
lean_object* v_a_598_; 
v_a_598_ = lean_ctor_get(v_head_597_, 0);
if (lean_obj_tag(v_a_598_) == 0)
{
lean_object* v_a_599_; 
v_a_599_ = lean_ctor_get(v_head_597_, 1);
if (lean_obj_tag(v_a_599_) == 0)
{
lean_object* v_tail_600_; 
v_tail_600_ = lean_ctor_get(v_tail_596_, 1);
if (lean_obj_tag(v_tail_600_) == 1)
{
lean_object* v_head_601_; 
v_head_601_ = lean_ctor_get(v_tail_600_, 0);
if (lean_obj_tag(v_head_601_) == 1)
{
lean_object* v_a_602_; 
v_a_602_ = lean_ctor_get(v_head_601_, 0);
if (lean_obj_tag(v_a_602_) == 0)
{
lean_object* v_a_603_; 
v_a_603_ = lean_ctor_get(v_head_601_, 1);
if (lean_obj_tag(v_a_603_) == 0)
{
lean_object* v_tail_604_; 
v_tail_604_ = lean_ctor_get(v_tail_600_, 1);
if (lean_obj_tag(v_tail_604_) == 0)
{
lean_object* v_a_605_; lean_object* v_a_606_; lean_object* v_a_607_; lean_object* v___x_608_; uint8_t v___x_609_; 
v_a_605_ = lean_ctor_get(v_a_594_, 0);
v_a_606_ = lean_ctor_get(v_a_598_, 0);
v_a_607_ = lean_ctor_get(v_a_602_, 0);
v___x_608_ = lean_int_mul(v_a_605_, v_a_606_);
v___x_609_ = lean_int_dec_eq(v_a_607_, v___x_608_);
lean_dec(v___x_608_);
return v___x_609_;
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
else
{
uint8_t v___x_612_; 
v___x_612_ = 0;
return v___x_612_;
}
}
else
{
uint8_t v___x_613_; 
v___x_613_ = 0;
return v___x_613_;
}
}
else
{
uint8_t v___x_614_; 
v___x_614_ = 0;
return v___x_614_;
}
}
else
{
uint8_t v___x_615_; 
v___x_615_ = 0;
return v___x_615_;
}
}
else
{
uint8_t v___x_616_; 
v___x_616_ = 0;
return v___x_616_;
}
}
else
{
uint8_t v___x_617_; 
v___x_617_ = 0;
return v___x_617_;
}
}
else
{
uint8_t v___x_618_; 
v___x_618_ = 0;
return v___x_618_;
}
}
else
{
uint8_t v___x_619_; 
v___x_619_ = 0;
return v___x_619_;
}
}
else
{
uint8_t v___x_620_; 
v___x_620_ = 0;
return v___x_620_;
}
}
else
{
uint8_t v___x_621_; 
v___x_621_ = 0;
return v___x_621_;
}
}
else
{
uint8_t v___x_622_; 
v___x_622_ = 0;
return v___x_622_;
}
}
}
LEAN_EXPORT lean_object* l_ArithX_foldMul___lam__0___boxed(lean_object* v_00_u03c3l_623_){
_start:
{
uint8_t v_res_624_; lean_object* v_r_625_; 
v_res_624_ = l_ArithX_foldMul___lam__0(v_00_u03c3l_623_);
lean_dec(v_00_u03c3l_623_);
v_r_625_ = lean_box(v_res_624_);
return v_r_625_;
}
}
static lean_object* _init_l_ArithX_foldMul___closed__1(void){
_start:
{
lean_object* v___f_627_; lean_object* v___x_628_; lean_object* v___x_629_; lean_object* v___x_630_; 
v___f_627_ = ((lean_object*)(l_ArithX_foldMul___closed__0));
v___x_628_ = ((lean_object*)(l_ArithX_addAssoc___closed__0));
v___x_629_ = lean_obj_once(&l_ArithX_mulComm___closed__0, &l_ArithX_mulComm___closed__0_once, _init_l_ArithX_mulComm___closed__0);
v___x_630_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_630_, 0, v___x_629_);
lean_ctor_set(v___x_630_, 1, v___x_628_);
lean_ctor_set(v___x_630_, 2, v___f_627_);
return v___x_630_;
}
}
static lean_object* _init_l_ArithX_foldMul(void){
_start:
{
lean_object* v___x_631_; 
v___x_631_ = lean_obj_once(&l_ArithX_foldMul___closed__1, &l_ArithX_foldMul___closed__1_once, _init_l_ArithX_foldMul___closed__1);
return v___x_631_;
}
}
static lean_object* _init_l_ArithX_rules___closed__0(void){
_start:
{
lean_object* v___x_632_; lean_object* v___x_633_; lean_object* v___x_634_; lean_object* v___x_635_; lean_object* v___x_636_; lean_object* v___x_637_; lean_object* v___x_638_; lean_object* v___x_639_; lean_object* v___x_640_; lean_object* v___x_641_; lean_object* v___x_642_; lean_object* v___x_643_; lean_object* v___x_644_; lean_object* v___x_645_; lean_object* v___x_646_; lean_object* v___x_647_; lean_object* v___x_648_; lean_object* v___x_649_; lean_object* v___x_650_; lean_object* v___x_651_; lean_object* v___x_652_; lean_object* v___x_653_; lean_object* v___x_654_; lean_object* v___x_655_; lean_object* v___x_656_; lean_object* v___x_657_; lean_object* v___x_658_; lean_object* v___x_659_; 
v___x_632_ = l_ArithX_mulNegOne;
v___x_633_ = l_ArithX_foldMul;
v___x_634_ = l_ArithX_foldAdd;
v___x_635_ = l_ArithX_addNeg;
v___x_636_ = l_ArithX_negNeg;
v___x_637_ = l_ArithX_distrib;
v___x_638_ = l_ArithX_mulZero;
v___x_639_ = l_ArithX_mulOne;
v___x_640_ = l_ArithX_mulAssoc;
v___x_641_ = l_ArithX_mulComm;
v___x_642_ = l_ArithX_addZero;
v___x_643_ = l_ArithX_addAssoc;
v___x_644_ = l_ArithX_addComm;
v___x_645_ = lean_unsigned_to_nat(13u);
v___x_646_ = lean_mk_empty_array_with_capacity(v___x_645_);
v___x_647_ = lean_array_push(v___x_646_, v___x_644_);
v___x_648_ = lean_array_push(v___x_647_, v___x_643_);
v___x_649_ = lean_array_push(v___x_648_, v___x_642_);
v___x_650_ = lean_array_push(v___x_649_, v___x_641_);
v___x_651_ = lean_array_push(v___x_650_, v___x_640_);
v___x_652_ = lean_array_push(v___x_651_, v___x_639_);
v___x_653_ = lean_array_push(v___x_652_, v___x_638_);
v___x_654_ = lean_array_push(v___x_653_, v___x_637_);
v___x_655_ = lean_array_push(v___x_654_, v___x_636_);
v___x_656_ = lean_array_push(v___x_655_, v___x_635_);
v___x_657_ = lean_array_push(v___x_656_, v___x_634_);
v___x_658_ = lean_array_push(v___x_657_, v___x_633_);
v___x_659_ = lean_array_push(v___x_658_, v___x_632_);
return v___x_659_;
}
}
static lean_object* _init_l_ArithX_rules(void){
_start:
{
lean_object* v___x_660_; 
v___x_660_ = lean_obj_once(&l_ArithX_rules___closed__0, &l_ArithX_rules___closed__0_once, _init_l_ArithX_rules___closed__0);
return v___x_660_;
}
}
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1_spec__3(lean_object* v_x_661_, lean_object* v_x_662_){
_start:
{
if (lean_obj_tag(v_x_661_) == 0)
{
if (lean_obj_tag(v_x_662_) == 0)
{
uint8_t v___x_663_; 
v___x_663_ = 1;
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
if (lean_obj_tag(v_x_662_) == 0)
{
uint8_t v___x_665_; 
v___x_665_ = 0;
return v___x_665_;
}
else
{
lean_object* v_head_666_; lean_object* v_tail_667_; lean_object* v_head_668_; lean_object* v_tail_669_; uint8_t v___x_670_; 
v_head_666_ = lean_ctor_get(v_x_661_, 0);
v_tail_667_ = lean_ctor_get(v_x_661_, 1);
v_head_668_ = lean_ctor_get(v_x_662_, 0);
v_tail_669_ = lean_ctor_get(v_x_662_, 1);
v___x_670_ = l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1(v_head_666_, v_head_668_);
if (v___x_670_ == 0)
{
return v___x_670_;
}
else
{
v_x_661_ = v_tail_667_;
v_x_662_ = v_tail_669_;
goto _start;
}
}
}
}
}
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1(lean_object* v_x_672_, lean_object* v_x_673_){
_start:
{
if (lean_obj_tag(v_x_672_) == 0)
{
if (lean_obj_tag(v_x_673_) == 0)
{
lean_object* v_a_674_; lean_object* v_a_675_; uint8_t v___x_676_; 
v_a_674_ = lean_ctor_get(v_x_672_, 0);
v_a_675_ = lean_ctor_get(v_x_673_, 0);
v___x_676_ = lean_nat_dec_eq(v_a_674_, v_a_675_);
return v___x_676_;
}
else
{
uint8_t v___x_677_; 
v___x_677_ = 0;
return v___x_677_;
}
}
else
{
if (lean_obj_tag(v_x_673_) == 0)
{
uint8_t v___x_678_; 
v___x_678_ = 0;
return v___x_678_;
}
else
{
lean_object* v_a_679_; lean_object* v_a_680_; lean_object* v_a_681_; lean_object* v_a_682_; uint8_t v___x_683_; 
v_a_679_ = lean_ctor_get(v_x_672_, 0);
v_a_680_ = lean_ctor_get(v_x_672_, 1);
v_a_681_ = lean_ctor_get(v_x_673_, 0);
v_a_682_ = lean_ctor_get(v_x_673_, 1);
v___x_683_ = l_ArithX_instDecidableEqOp_decEq(v_a_679_, v_a_681_);
if (v___x_683_ == 0)
{
return v___x_683_;
}
else
{
uint8_t v___x_684_; 
v___x_684_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1_spec__3(v_a_680_, v_a_682_);
return v___x_684_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1___boxed(lean_object* v_x_685_, lean_object* v_x_686_){
_start:
{
uint8_t v_res_687_; lean_object* v_r_688_; 
v_res_687_ = l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1(v_x_685_, v_x_686_);
lean_dec_ref(v_x_686_);
lean_dec_ref(v_x_685_);
v_r_688_ = lean_box(v_res_687_);
return v_r_688_;
}
}
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1_spec__3___boxed(lean_object* v_x_689_, lean_object* v_x_690_){
_start:
{
uint8_t v_res_691_; lean_object* v_r_692_; 
v_res_691_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1_spec__3(v_x_689_, v_x_690_);
lean_dec(v_x_690_);
lean_dec(v_x_689_);
v_r_692_ = lean_box(v_res_691_);
return v_r_692_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___redArg(lean_object* v_R_693_, lean_object* v_t_694_, lean_object* v_st_695_){
_start:
{
lean_object* v_rule_696_; uint8_t v_fwd_697_; lean_object* v_00_u03c3_698_; lean_object* v_path_699_; lean_object* v___x_700_; uint8_t v___x_701_; 
v_rule_696_ = lean_ctor_get(v_st_695_, 0);
lean_inc(v_rule_696_);
v_fwd_697_ = lean_ctor_get_uint8(v_st_695_, sizeof(void*)*3);
v_00_u03c3_698_ = lean_ctor_get(v_st_695_, 1);
lean_inc(v_00_u03c3_698_);
v_path_699_ = lean_ctor_get(v_st_695_, 2);
lean_inc(v_path_699_);
lean_dec_ref(v_st_695_);
v___x_700_ = lean_array_get_size(v_R_693_);
v___x_701_ = lean_nat_dec_lt(v_rule_696_, v___x_700_);
if (v___x_701_ == 0)
{
lean_object* v___x_702_; 
lean_dec(v_path_699_);
lean_dec(v_00_u03c3_698_);
lean_dec(v_rule_696_);
lean_dec_ref(v_t_694_);
v___x_702_ = lean_box(0);
return v___x_702_;
}
else
{
lean_object* v___x_703_; lean_object* v___y_705_; lean_object* v___y_706_; lean_object* v___y_720_; 
v___x_703_ = lean_array_fget_borrowed(v_R_693_, v_rule_696_);
lean_dec(v_rule_696_);
if (v_fwd_697_ == 0)
{
lean_object* v_rhs_723_; 
v_rhs_723_ = lean_ctor_get(v___x_703_, 1);
lean_inc_ref(v_rhs_723_);
v___y_720_ = v_rhs_723_;
goto v___jp_719_;
}
else
{
lean_object* v_lhs_724_; 
v_lhs_724_ = lean_ctor_get(v___x_703_, 0);
lean_inc_ref(v_lhs_724_);
v___y_720_ = v_lhs_724_;
goto v___jp_719_;
}
v___jp_704_:
{
lean_object* v_chk_707_; lean_object* v___x_708_; uint8_t v___x_709_; 
v_chk_707_ = lean_ctor_get(v___x_703_, 2);
lean_inc_ref(v_chk_707_);
lean_inc(v_00_u03c3_698_);
v___x_708_ = lean_apply_1(v_chk_707_, v_00_u03c3_698_);
v___x_709_ = lean_unbox(v___x_708_);
if (v___x_709_ == 0)
{
lean_object* v___x_710_; 
lean_dec_ref(v___y_706_);
lean_dec_ref(v___y_705_);
lean_dec(v_path_699_);
lean_dec(v_00_u03c3_698_);
lean_dec_ref(v_t_694_);
v___x_710_ = lean_box(0);
return v___x_710_;
}
else
{
lean_object* v___x_711_; 
lean_inc(v_path_699_);
lean_inc_ref(v_t_694_);
v___x_711_ = l_Kernel_getAt___redArg(v_t_694_, v_path_699_);
if (lean_obj_tag(v___x_711_) == 0)
{
lean_dec_ref(v___y_706_);
lean_dec_ref(v___y_705_);
lean_dec(v_path_699_);
lean_dec(v_00_u03c3_698_);
lean_dec_ref(v_t_694_);
return v___x_711_;
}
else
{
lean_object* v_val_712_; lean_object* v___x_713_; lean_object* v___x_714_; uint8_t v___x_715_; 
v_val_712_ = lean_ctor_get(v___x_711_, 0);
lean_inc(v_val_712_);
lean_dec_ref_known(v___x_711_, 1);
v___x_713_ = lean_alloc_closure((void*)(l_Kernel_sub___boxed), 3, 2);
lean_closure_set(v___x_713_, 0, lean_box(0));
lean_closure_set(v___x_713_, 1, v_00_u03c3_698_);
lean_inc_ref(v___x_713_);
v___x_714_ = l_Kernel_subst___redArg(v___x_713_, v___y_705_);
v___x_715_ = l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1(v_val_712_, v___x_714_);
lean_dec_ref(v___x_714_);
lean_dec(v_val_712_);
if (v___x_715_ == 0)
{
lean_object* v___x_716_; 
lean_dec_ref(v___x_713_);
lean_dec_ref(v___y_706_);
lean_dec(v_path_699_);
lean_dec_ref(v_t_694_);
v___x_716_ = lean_box(0);
return v___x_716_;
}
else
{
lean_object* v___x_717_; lean_object* v___x_718_; 
v___x_717_ = l_Kernel_subst___redArg(v___x_713_, v___y_706_);
v___x_718_ = l_Kernel_replaceAt___redArg(v_t_694_, v_path_699_, v___x_717_);
return v___x_718_;
}
}
}
}
v___jp_719_:
{
if (v_fwd_697_ == 0)
{
lean_object* v_lhs_721_; 
v_lhs_721_ = lean_ctor_get(v___x_703_, 0);
lean_inc_ref(v_lhs_721_);
v___y_705_ = v___y_720_;
v___y_706_ = v_lhs_721_;
goto v___jp_704_;
}
else
{
lean_object* v_rhs_722_; 
v_rhs_722_ = lean_ctor_get(v___x_703_, 1);
lean_inc_ref(v_rhs_722_);
v___y_705_ = v___y_720_;
v___y_706_ = v_rhs_722_;
goto v___jp_704_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object* v_R_725_, lean_object* v_t_726_, lean_object* v_st_727_){
_start:
{
lean_object* v_res_728_; 
v_res_728_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___redArg(v_R_725_, v_t_726_, v_st_727_);
lean_dec_ref(v_R_725_);
return v_res_728_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___redArg(lean_object* v_Th_729_, lean_object* v_R_730_, lean_object* v_x_731_, lean_object* v_x_732_){
_start:
{
if (lean_obj_tag(v_x_732_) == 0)
{
lean_object* v___x_733_; 
v___x_733_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_733_, 0, v_x_731_);
return v___x_733_;
}
else
{
lean_object* v_head_734_; lean_object* v_tail_735_; lean_object* v___x_736_; 
v_head_734_ = lean_ctor_get(v_x_732_, 0);
lean_inc(v_head_734_);
v_tail_735_ = lean_ctor_get(v_x_732_, 1);
lean_inc(v_tail_735_);
lean_dec_ref_known(v_x_732_, 2);
v___x_736_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___redArg(v_R_730_, v_x_731_, v_head_734_);
if (lean_obj_tag(v___x_736_) == 0)
{
lean_dec(v_tail_735_);
return v___x_736_;
}
else
{
lean_object* v_val_737_; 
v_val_737_ = lean_ctor_get(v___x_736_, 0);
lean_inc(v_val_737_);
lean_dec_ref_known(v___x_736_, 1);
v_x_731_ = v_val_737_;
v_x_732_ = v_tail_735_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___redArg___boxed(lean_object* v_Th_739_, lean_object* v_R_740_, lean_object* v_x_741_, lean_object* v_x_742_){
_start:
{
lean_object* v_res_743_; 
v_res_743_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___redArg(v_Th_739_, v_R_740_, v_x_741_, v_x_742_);
lean_dec_ref(v_R_740_);
lean_dec(v_Th_739_);
return v_res_743_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00ArithX_check_spec__0___redArg(lean_object* v_Th_744_, lean_object* v_R_745_, lean_object* v_t1_746_, lean_object* v_t2_747_, lean_object* v_sts_748_){
_start:
{
lean_object* v___x_749_; 
v___x_749_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___redArg(v_Th_744_, v_R_745_, v_t1_746_, v_sts_748_);
if (lean_obj_tag(v___x_749_) == 0)
{
uint8_t v___x_750_; 
v___x_750_ = 0;
return v___x_750_;
}
else
{
lean_object* v_val_751_; uint8_t v___x_752_; 
v_val_751_ = lean_ctor_get(v___x_749_, 0);
lean_inc(v_val_751_);
lean_dec_ref_known(v___x_749_, 1);
v___x_752_ = l_Kernel_beq___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__1(v_val_751_, v_t2_747_);
lean_dec(v_val_751_);
return v___x_752_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00ArithX_check_spec__0___redArg___boxed(lean_object* v_Th_753_, lean_object* v_R_754_, lean_object* v_t1_755_, lean_object* v_t2_756_, lean_object* v_sts_757_){
_start:
{
uint8_t v_res_758_; lean_object* v_r_759_; 
v_res_758_ = l_Kernel_checkEq___at___00ArithX_check_spec__0___redArg(v_Th_753_, v_R_754_, v_t1_755_, v_t2_756_, v_sts_757_);
lean_dec_ref(v_t2_756_);
lean_dec_ref(v_R_754_);
lean_dec(v_Th_753_);
v_r_759_ = lean_box(v_res_758_);
return v_r_759_;
}
}
LEAN_EXPORT uint8_t l_ArithX_check(lean_object* v_t1_760_, lean_object* v_t2_761_, lean_object* v_sts_762_){
_start:
{
lean_object* v___x_763_; lean_object* v___x_764_; uint8_t v___x_765_; 
v___x_763_ = ((lean_object*)(l_ArithX_Th___closed__0));
v___x_764_ = l_ArithX_rules;
v___x_765_ = l_Kernel_checkEq___at___00ArithX_check_spec__0___redArg(v___x_763_, v___x_764_, v_t1_760_, v_t2_761_, v_sts_762_);
return v___x_765_;
}
}
LEAN_EXPORT lean_object* l_ArithX_check___boxed(lean_object* v_t1_766_, lean_object* v_t2_767_, lean_object* v_sts_768_){
_start:
{
uint8_t v_res_769_; lean_object* v_r_770_; 
v_res_769_ = l_ArithX_check(v_t1_766_, v_t2_767_, v_sts_768_);
lean_dec_ref(v_t2_767_);
v_r_770_ = lean_box(v_res_769_);
return v_r_770_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00ArithX_check_spec__0(lean_object* v_V_771_, lean_object* v_Th_772_, lean_object* v_R_773_, lean_object* v_t1_774_, lean_object* v_t2_775_, lean_object* v_sts_776_){
_start:
{
uint8_t v___x_777_; 
v___x_777_ = l_Kernel_checkEq___at___00ArithX_check_spec__0___redArg(v_Th_772_, v_R_773_, v_t1_774_, v_t2_775_, v_sts_776_);
return v___x_777_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00ArithX_check_spec__0___boxed(lean_object* v_V_778_, lean_object* v_Th_779_, lean_object* v_R_780_, lean_object* v_t1_781_, lean_object* v_t2_782_, lean_object* v_sts_783_){
_start:
{
uint8_t v_res_784_; lean_object* v_r_785_; 
v_res_784_ = l_Kernel_checkEq___at___00ArithX_check_spec__0(v_V_778_, v_Th_779_, v_R_780_, v_t1_781_, v_t2_782_, v_sts_783_);
lean_dec_ref(v_t2_782_);
lean_dec_ref(v_R_780_);
lean_dec(v_Th_779_);
v_r_785_ = lean_box(v_res_784_);
return v_r_785_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0(lean_object* v_V_786_, lean_object* v_Th_787_, lean_object* v_R_788_, lean_object* v_x_789_, lean_object* v_x_790_){
_start:
{
lean_object* v___x_791_; 
v___x_791_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___redArg(v_Th_787_, v_R_788_, v_x_789_, v_x_790_);
return v___x_791_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0___boxed(lean_object* v_V_792_, lean_object* v_Th_793_, lean_object* v_R_794_, lean_object* v_x_795_, lean_object* v_x_796_){
_start:
{
lean_object* v_res_797_; 
v_res_797_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0(v_V_792_, v_Th_793_, v_R_794_, v_x_795_, v_x_796_);
lean_dec_ref(v_R_794_);
lean_dec(v_Th_793_);
return v_res_797_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1(lean_object* v_V_798_, lean_object* v_Th_799_, lean_object* v_R_800_, lean_object* v_t_801_, lean_object* v_st_802_){
_start:
{
lean_object* v___x_803_; 
v___x_803_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___redArg(v_R_800_, v_t_801_, v_st_802_);
return v___x_803_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1___boxed(lean_object* v_V_804_, lean_object* v_Th_805_, lean_object* v_R_806_, lean_object* v_t_807_, lean_object* v_st_808_){
_start:
{
lean_object* v_res_809_; 
v_res_809_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00ArithX_check_spec__0_spec__0_spec__1(v_V_804_, v_Th_805_, v_R_806_, v_t_807_, v_st_808_);
lean_dec_ref(v_R_806_);
lean_dec(v_Th_805_);
return v_res_809_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Kernel(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_ArithX(uint8_t builtin) {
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
l_ArithX_addComm = _init_l_ArithX_addComm();
lean_mark_persistent(l_ArithX_addComm);
l_ArithX_addAssoc = _init_l_ArithX_addAssoc();
lean_mark_persistent(l_ArithX_addAssoc);
l_ArithX_addZero = _init_l_ArithX_addZero();
lean_mark_persistent(l_ArithX_addZero);
l_ArithX_mulComm = _init_l_ArithX_mulComm();
lean_mark_persistent(l_ArithX_mulComm);
l_ArithX_mulAssoc = _init_l_ArithX_mulAssoc();
lean_mark_persistent(l_ArithX_mulAssoc);
l_ArithX_mulOne = _init_l_ArithX_mulOne();
lean_mark_persistent(l_ArithX_mulOne);
l_ArithX_mulZero = _init_l_ArithX_mulZero();
lean_mark_persistent(l_ArithX_mulZero);
l_ArithX_distrib = _init_l_ArithX_distrib();
lean_mark_persistent(l_ArithX_distrib);
l_ArithX_negNeg = _init_l_ArithX_negNeg();
lean_mark_persistent(l_ArithX_negNeg);
l_ArithX_addNeg = _init_l_ArithX_addNeg();
lean_mark_persistent(l_ArithX_addNeg);
l_ArithX_mulNegOne = _init_l_ArithX_mulNegOne();
lean_mark_persistent(l_ArithX_mulNegOne);
l_ArithX_foldAdd = _init_l_ArithX_foldAdd();
lean_mark_persistent(l_ArithX_foldAdd);
l_ArithX_foldMul = _init_l_ArithX_foldMul();
lean_mark_persistent(l_ArithX_foldMul);
l_ArithX_rules = _init_l_ArithX_rules();
lean_mark_persistent(l_ArithX_rules);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
