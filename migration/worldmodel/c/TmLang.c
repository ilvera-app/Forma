// Lean compiler output
// Module: TmLang
// Imports: public import Init public meta import Init public import Kernel public import World3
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
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
lean_object* l_Kernel_eval___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_TmLang_varsL___redArg(lean_object*);
LEAN_EXPORT lean_object* l_TmLang_vars___redArg(lean_object*);
LEAN_EXPORT lean_object* l_TmLang_vars___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_TmLang_varsL___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_TmLang_vars(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_TmLang_vars___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_TmLang_varsL(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_TmLang_varsL___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_TmLang_lang___redArg___lam__0(lean_object*, lean_object*, lean_object*);
static const lean_closure_object l_TmLang_lang___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_TmLang_vars___boxed, .m_arity = 2, .m_num_fixed = 1, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))} };
static const lean_object* l_TmLang_lang___redArg___closed__0 = (const lean_object*)&l_TmLang_lang___redArg___closed__0_value;
LEAN_EXPORT lean_object* l_TmLang_lang___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_TmLang_lang(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_TmLang_varsL___redArg(lean_object* v_x_1_){
_start:
{
if (lean_obj_tag(v_x_1_) == 0)
{
lean_object* v___x_2_; 
v___x_2_ = lean_box(0);
return v___x_2_;
}
else
{
lean_object* v_head_3_; lean_object* v_tail_4_; lean_object* v___x_5_; lean_object* v___x_6_; lean_object* v___x_7_; 
v_head_3_ = lean_ctor_get(v_x_1_, 0);
v_tail_4_ = lean_ctor_get(v_x_1_, 1);
v___x_5_ = l_TmLang_vars___redArg(v_head_3_);
v___x_6_ = l_TmLang_varsL___redArg(v_tail_4_);
v___x_7_ = l_List_appendTR___redArg(v___x_5_, v___x_6_);
return v___x_7_;
}
}
}
LEAN_EXPORT lean_object* l_TmLang_vars___redArg(lean_object* v_x_8_){
_start:
{
if (lean_obj_tag(v_x_8_) == 0)
{
lean_object* v_a_9_; lean_object* v___x_10_; lean_object* v___x_11_; 
v_a_9_ = lean_ctor_get(v_x_8_, 0);
v___x_10_ = lean_box(0);
lean_inc(v_a_9_);
v___x_11_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_11_, 0, v_a_9_);
lean_ctor_set(v___x_11_, 1, v___x_10_);
return v___x_11_;
}
else
{
lean_object* v_a_12_; lean_object* v___x_13_; 
v_a_12_ = lean_ctor_get(v_x_8_, 1);
v___x_13_ = l_TmLang_varsL___redArg(v_a_12_);
return v___x_13_;
}
}
}
LEAN_EXPORT lean_object* l_TmLang_vars___redArg___boxed(lean_object* v_x_14_){
_start:
{
lean_object* v_res_15_; 
v_res_15_ = l_TmLang_vars___redArg(v_x_14_);
lean_dec_ref(v_x_14_);
return v_res_15_;
}
}
LEAN_EXPORT lean_object* l_TmLang_varsL___redArg___boxed(lean_object* v_x_16_){
_start:
{
lean_object* v_res_17_; 
v_res_17_ = l_TmLang_varsL___redArg(v_x_16_);
lean_dec(v_x_16_);
return v_res_17_;
}
}
LEAN_EXPORT lean_object* l_TmLang_vars(lean_object* v_Op_18_, lean_object* v_x_19_){
_start:
{
lean_object* v___x_20_; 
v___x_20_ = l_TmLang_vars___redArg(v_x_19_);
return v___x_20_;
}
}
LEAN_EXPORT lean_object* l_TmLang_vars___boxed(lean_object* v_Op_21_, lean_object* v_x_22_){
_start:
{
lean_object* v_res_23_; 
v_res_23_ = l_TmLang_vars(v_Op_21_, v_x_22_);
lean_dec_ref(v_x_22_);
return v_res_23_;
}
}
LEAN_EXPORT lean_object* l_TmLang_varsL(lean_object* v_Op_24_, lean_object* v_x_25_){
_start:
{
lean_object* v___x_26_; 
v___x_26_ = l_TmLang_varsL___redArg(v_x_25_);
return v___x_26_;
}
}
LEAN_EXPORT lean_object* l_TmLang_varsL___boxed(lean_object* v_Op_27_, lean_object* v_x_28_){
_start:
{
lean_object* v_res_29_; 
v_res_29_ = l_TmLang_varsL(v_Op_27_, v_x_28_);
lean_dec(v_x_28_);
return v_res_29_;
}
}
LEAN_EXPORT lean_object* l_TmLang_lang___redArg___lam__0(lean_object* v_I_30_, lean_object* v_e_31_, lean_object* v_s_32_){
_start:
{
lean_object* v___x_33_; 
v___x_33_ = l_Kernel_eval___redArg(v_I_30_, v_s_32_, v_e_31_);
return v___x_33_;
}
}
LEAN_EXPORT lean_object* l_TmLang_lang___redArg(lean_object* v_I_35_, lean_object* v_isZero_36_){
_start:
{
lean_object* v___f_37_; lean_object* v___x_38_; lean_object* v___x_39_; 
v___f_37_ = lean_alloc_closure((void*)(l_TmLang_lang___redArg___lam__0), 3, 1);
lean_closure_set(v___f_37_, 0, v_I_35_);
v___x_38_ = ((lean_object*)(l_TmLang_lang___redArg___closed__0));
v___x_39_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_39_, 0, v___f_37_);
lean_ctor_set(v___x_39_, 1, v___x_38_);
lean_ctor_set(v___x_39_, 2, v_isZero_36_);
return v___x_39_;
}
}
LEAN_EXPORT lean_object* l_TmLang_lang(lean_object* v_Op_40_, lean_object* v_V_41_, lean_object* v_I_42_, lean_object* v_isZero_43_){
_start:
{
lean_object* v___x_44_; 
v___x_44_ = l_TmLang_lang___redArg(v_I_42_, v_isZero_43_);
return v___x_44_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Kernel(uint8_t builtin);
lean_object* initialize_World3(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_TmLang(uint8_t builtin) {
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
res = initialize_World3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
