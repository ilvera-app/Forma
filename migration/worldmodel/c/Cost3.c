// Lean compiler output
// Module: Cost3
// Imports: public import Init public meta import Init public import World3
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
lean_object* lean_nat_add(lean_object*, lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Cost3_00_u03bc___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Cost3_00_u03bc___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Cost3_00_u03bc(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Cost3_00_u03bc___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Cost3_costOK___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Cost3_costOK___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Cost3_costOK(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Cost3_costOK___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Cost3_00_u03bc___redArg(lean_object* v_x_1_){
_start:
{
lean_object* v_p_3_; lean_object* v_q_4_; 
switch(lean_obj_tag(v_x_1_))
{
case 0:
{
lean_object* v___x_10_; 
v___x_10_ = lean_unsigned_to_nat(0u);
return v___x_10_;
}
case 1:
{
lean_object* v___x_11_; 
v___x_11_ = lean_unsigned_to_nat(2u);
return v___x_11_;
}
case 2:
{
lean_object* v___x_12_; 
v___x_12_ = lean_unsigned_to_nat(1u);
return v___x_12_;
}
case 5:
{
lean_object* v_a_13_; lean_object* v_a_14_; lean_object* v___x_15_; lean_object* v___x_16_; lean_object* v___x_17_; uint8_t v___x_18_; 
v_a_13_ = lean_ctor_get(v_x_1_, 1);
v_a_14_ = lean_ctor_get(v_x_1_, 2);
v___x_15_ = lean_unsigned_to_nat(1u);
v___x_16_ = l_Cost3_00_u03bc___redArg(v_a_13_);
v___x_17_ = l_Cost3_00_u03bc___redArg(v_a_14_);
v___x_18_ = lean_nat_dec_le(v___x_16_, v___x_17_);
if (v___x_18_ == 0)
{
lean_object* v___x_19_; 
lean_dec(v___x_17_);
v___x_19_ = lean_nat_add(v___x_15_, v___x_16_);
lean_dec(v___x_16_);
return v___x_19_;
}
else
{
lean_object* v___x_20_; 
lean_dec(v___x_16_);
v___x_20_ = lean_nat_add(v___x_15_, v___x_17_);
lean_dec(v___x_17_);
return v___x_20_;
}
}
default: 
{
lean_object* v_a_21_; lean_object* v_a_22_; 
v_a_21_ = lean_ctor_get(v_x_1_, 0);
v_a_22_ = lean_ctor_get(v_x_1_, 1);
v_p_3_ = v_a_21_;
v_q_4_ = v_a_22_;
goto v___jp_2_;
}
}
v___jp_2_:
{
lean_object* v___x_5_; lean_object* v___x_6_; lean_object* v___x_7_; lean_object* v___x_8_; lean_object* v___x_9_; 
v___x_5_ = l_Cost3_00_u03bc___redArg(v_p_3_);
v___x_6_ = lean_unsigned_to_nat(1u);
v___x_7_ = lean_nat_add(v___x_5_, v___x_6_);
lean_dec(v___x_5_);
v___x_8_ = l_Cost3_00_u03bc___redArg(v_q_4_);
v___x_9_ = lean_nat_add(v___x_7_, v___x_8_);
lean_dec(v___x_8_);
lean_dec(v___x_7_);
return v___x_9_;
}
}
}
LEAN_EXPORT lean_object* l_Cost3_00_u03bc___redArg___boxed(lean_object* v_x_23_){
_start:
{
lean_object* v_res_24_; 
v_res_24_ = l_Cost3_00_u03bc___redArg(v_x_23_);
lean_dec(v_x_23_);
return v_res_24_;
}
}
LEAN_EXPORT lean_object* l_Cost3_00_u03bc(lean_object* v_G_25_, lean_object* v_x_26_){
_start:
{
lean_object* v___x_27_; 
v___x_27_ = l_Cost3_00_u03bc___redArg(v_x_26_);
return v___x_27_;
}
}
LEAN_EXPORT lean_object* l_Cost3_00_u03bc___boxed(lean_object* v_G_28_, lean_object* v_x_29_){
_start:
{
lean_object* v_res_30_; 
v_res_30_ = l_Cost3_00_u03bc(v_G_28_, v_x_29_);
lean_dec(v_x_29_);
lean_dec_ref(v_G_28_);
return v_res_30_;
}
}
LEAN_EXPORT uint8_t l_Cost3_costOK___redArg(lean_object* v_c_31_, lean_object* v_n_32_){
_start:
{
lean_object* v___x_33_; uint8_t v___x_34_; 
v___x_33_ = l_Cost3_00_u03bc___redArg(v_c_31_);
v___x_34_ = lean_nat_dec_le(v___x_33_, v_n_32_);
lean_dec(v___x_33_);
return v___x_34_;
}
}
LEAN_EXPORT lean_object* l_Cost3_costOK___redArg___boxed(lean_object* v_c_35_, lean_object* v_n_36_){
_start:
{
uint8_t v_res_37_; lean_object* v_r_38_; 
v_res_37_ = l_Cost3_costOK___redArg(v_c_35_, v_n_36_);
lean_dec(v_n_36_);
lean_dec(v_c_35_);
v_r_38_ = lean_box(v_res_37_);
return v_r_38_;
}
}
LEAN_EXPORT uint8_t l_Cost3_costOK(lean_object* v_G_39_, lean_object* v_c_40_, lean_object* v_n_41_){
_start:
{
uint8_t v___x_42_; 
v___x_42_ = l_Cost3_costOK___redArg(v_c_40_, v_n_41_);
return v___x_42_;
}
}
LEAN_EXPORT lean_object* l_Cost3_costOK___boxed(lean_object* v_G_43_, lean_object* v_c_44_, lean_object* v_n_45_){
_start:
{
uint8_t v_res_46_; lean_object* v_r_47_; 
v_res_46_ = l_Cost3_costOK(v_G_43_, v_c_44_, v_n_45_);
lean_dec(v_n_45_);
lean_dec(v_c_44_);
lean_dec_ref(v_G_43_);
v_r_47_ = lean_box(v_res_46_);
return v_r_47_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_World3(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Cost3(uint8_t builtin) {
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
res = initialize_World3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
