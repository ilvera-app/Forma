// Lean compiler output
// Module: Intent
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
lean_object* l_List_filterTR_loop___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Intent_ask___redArg___lam__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Intent_ask___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Intent_ask___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Intent_ask(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Intent_run___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Intent_run(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Intent_ask___redArg___lam__0(lean_object* v_c_1_, lean_object* v_inst_2_, lean_object* v_a_3_, lean_object* v_b_4_){
_start:
{
lean_object* v___x_5_; lean_object* v___x_6_; uint8_t v___x_7_; 
v___x_5_ = lean_apply_1(v_b_4_, v_c_1_);
v___x_6_ = lean_apply_2(v_inst_2_, v___x_5_, v_a_3_);
v___x_7_ = lean_unbox(v___x_6_);
return v___x_7_;
}
}
LEAN_EXPORT lean_object* l_Intent_ask___redArg___lam__0___boxed(lean_object* v_c_8_, lean_object* v_inst_9_, lean_object* v_a_10_, lean_object* v_b_11_){
_start:
{
uint8_t v_res_12_; lean_object* v_r_13_; 
v_res_12_ = l_Intent_ask___redArg___lam__0(v_c_8_, v_inst_9_, v_a_10_, v_b_11_);
v_r_13_ = lean_box(v_res_12_);
return v_r_13_;
}
}
LEAN_EXPORT lean_object* l_Intent_ask___redArg(lean_object* v_inst_14_, lean_object* v_V_15_, lean_object* v_c_16_, lean_object* v_a_17_){
_start:
{
lean_object* v___f_18_; lean_object* v___x_19_; lean_object* v___x_20_; 
v___f_18_ = lean_alloc_closure((void*)(l_Intent_ask___redArg___lam__0___boxed), 4, 3);
lean_closure_set(v___f_18_, 0, v_c_16_);
lean_closure_set(v___f_18_, 1, v_inst_14_);
lean_closure_set(v___f_18_, 2, v_a_17_);
v___x_19_ = lean_box(0);
v___x_20_ = l_List_filterTR_loop___redArg(v___f_18_, v_V_15_, v___x_19_);
return v___x_20_;
}
}
LEAN_EXPORT lean_object* l_Intent_ask(lean_object* v_I_21_, lean_object* v_O_22_, lean_object* v_inst_23_, lean_object* v_V_24_, lean_object* v_c_25_, lean_object* v_a_26_){
_start:
{
lean_object* v___x_27_; 
v___x_27_ = l_Intent_ask___redArg(v_inst_23_, v_V_24_, v_c_25_, v_a_26_);
return v___x_27_;
}
}
LEAN_EXPORT lean_object* l_Intent_run___redArg(lean_object* v_inst_28_, lean_object* v_t_29_, lean_object* v_x_30_, lean_object* v_x_31_){
_start:
{
if (lean_obj_tag(v_x_31_) == 0)
{
lean_dec(v_t_29_);
lean_dec_ref(v_inst_28_);
return v_x_30_;
}
else
{
lean_object* v_head_32_; lean_object* v_tail_33_; lean_object* v___x_34_; lean_object* v___x_35_; 
v_head_32_ = lean_ctor_get(v_x_31_, 0);
lean_inc_n(v_head_32_, 2);
v_tail_33_ = lean_ctor_get(v_x_31_, 1);
lean_inc(v_tail_33_);
lean_dec_ref_known(v_x_31_, 2);
lean_inc(v_t_29_);
v___x_34_ = lean_apply_1(v_t_29_, v_head_32_);
lean_inc_ref(v_inst_28_);
v___x_35_ = l_Intent_ask___redArg(v_inst_28_, v_x_30_, v_head_32_, v___x_34_);
v_x_30_ = v___x_35_;
v_x_31_ = v_tail_33_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* l_Intent_run(lean_object* v_I_37_, lean_object* v_O_38_, lean_object* v_inst_39_, lean_object* v_t_40_, lean_object* v_x_41_, lean_object* v_x_42_){
_start:
{
lean_object* v___x_43_; 
v___x_43_ = l_Intent_run___redArg(v_inst_39_, v_t_40_, v_x_41_, v_x_42_);
return v___x_43_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Intent(uint8_t builtin) {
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
