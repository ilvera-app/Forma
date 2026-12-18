// Lean compiler output
// Module: Sec3
// Imports: public import Init public meta import Init public import Obj3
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
lean_object* l_Bridge3_sym___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_TmLang_vars___redArg(lean_object*);
uint8_t l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(lean_object*, lean_object*);
lean_object* l_Bridge3_init(lean_object*, lean_object*);
uint8_t l_Bridge3_Calc_check___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_instDecidableEqNat___boxed(lean_object*, lean_object*);
lean_object* l_instBEqOfDecidableEq___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*);
uint8_t l_List_elem___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Sec3_noDep___redArg___lam__0(lean_object*);
static const lean_closure_object l_Sec3_noDep___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Sec3_noDep___redArg___lam__0, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Sec3_noDep___redArg___closed__0 = (const lean_object*)&l_Sec3_noDep___redArg___closed__0_value;
LEAN_EXPORT uint8_t l_Sec3_noDep___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Sec3_noDep___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Sec3_noDep(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Sec3_noDep___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_closure_object l_Sec3_noDepCert___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Bridge3_init, .m_arity = 2, .m_num_fixed = 1, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))} };
static const lean_object* l_Sec3_noDepCert___redArg___closed__0 = (const lean_object*)&l_Sec3_noDepCert___redArg___closed__0_value;
static lean_once_cell_t l_Sec3_noDepCert___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Sec3_noDepCert___redArg___closed__1;
LEAN_EXPORT uint8_t l_Sec3_noDepCert___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Sec3_noDepCert___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Sec3_noDepCert(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Sec3_noDepCert___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Sec3_noDep___redArg___lam__0(lean_object* v___y_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_2_, 0, v___y_1_);
return v___x_2_;
}
}
LEAN_EXPORT uint8_t l_Sec3_noDep___redArg(lean_object* v_K_4_, lean_object* v_p_5_, lean_object* v_out_6_, lean_object* v_secret_7_){
_start:
{
lean_object* v___f_8_; lean_object* v___x_9_; lean_object* v___x_10_; uint8_t v___x_11_; 
v___f_8_ = ((lean_object*)(l_Sec3_noDep___redArg___closed__0));
v___x_9_ = l_Bridge3_sym___redArg(v_K_4_, v_p_5_, v___f_8_, v_out_6_);
v___x_10_ = l_TmLang_vars___redArg(v___x_9_);
lean_dec_ref(v___x_9_);
v___x_11_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_secret_7_, v___x_10_);
lean_dec(v___x_10_);
if (v___x_11_ == 0)
{
uint8_t v___x_12_; 
v___x_12_ = 1;
return v___x_12_;
}
else
{
uint8_t v___x_13_; 
v___x_13_ = 0;
return v___x_13_;
}
}
}
LEAN_EXPORT lean_object* l_Sec3_noDep___redArg___boxed(lean_object* v_K_14_, lean_object* v_p_15_, lean_object* v_out_16_, lean_object* v_secret_17_){
_start:
{
uint8_t v_res_18_; lean_object* v_r_19_; 
v_res_18_ = l_Sec3_noDep___redArg(v_K_14_, v_p_15_, v_out_16_, v_secret_17_);
lean_dec(v_secret_17_);
v_r_19_ = lean_box(v_res_18_);
return v_r_19_;
}
}
LEAN_EXPORT uint8_t l_Sec3_noDep(lean_object* v_Op_20_, lean_object* v_V_21_, lean_object* v_K_22_, lean_object* v_p_23_, lean_object* v_out_24_, lean_object* v_secret_25_){
_start:
{
uint8_t v___x_26_; 
v___x_26_ = l_Sec3_noDep___redArg(v_K_22_, v_p_23_, v_out_24_, v_secret_25_);
return v___x_26_;
}
}
LEAN_EXPORT lean_object* l_Sec3_noDep___boxed(lean_object* v_Op_27_, lean_object* v_V_28_, lean_object* v_K_29_, lean_object* v_p_30_, lean_object* v_out_31_, lean_object* v_secret_32_){
_start:
{
uint8_t v_res_33_; lean_object* v_r_34_; 
v_res_33_ = l_Sec3_noDep(v_Op_27_, v_V_28_, v_K_29_, v_p_30_, v_out_31_, v_secret_32_);
lean_dec(v_secret_32_);
v_r_34_ = lean_box(v_res_33_);
return v_r_34_;
}
}
static lean_object* _init_l_Sec3_noDepCert___redArg___closed__1(void){
_start:
{
lean_object* v___x_36_; lean_object* v___f_37_; 
v___x_36_ = lean_alloc_closure((void*)(l_instDecidableEqNat___boxed), 2, 0);
v___f_37_ = lean_alloc_closure((void*)(l_instBEqOfDecidableEq___redArg___lam__0___boxed), 3, 1);
lean_closure_set(v___f_37_, 0, v___x_36_);
return v___f_37_;
}
}
LEAN_EXPORT uint8_t l_Sec3_noDepCert___redArg(lean_object* v_inst_38_, lean_object* v_K_39_, lean_object* v_p_40_, lean_object* v_out_41_, lean_object* v_secret_42_, lean_object* v_t_x27_43_, lean_object* v_cert_44_){
_start:
{
lean_object* v___x_45_; lean_object* v___x_46_; uint8_t v___x_47_; 
v___x_45_ = ((lean_object*)(l_Sec3_noDepCert___redArg___closed__0));
lean_inc_ref(v_K_39_);
v___x_46_ = l_Bridge3_sym___redArg(v_K_39_, v_p_40_, v___x_45_, v_out_41_);
lean_inc_ref(v_t_x27_43_);
v___x_47_ = l_Bridge3_Calc_check___redArg(v_inst_38_, v_K_39_, v___x_46_, v_t_x27_43_, v_cert_44_);
lean_dec_ref(v_K_39_);
if (v___x_47_ == 0)
{
lean_dec_ref(v_t_x27_43_);
lean_dec(v_secret_42_);
return v___x_47_;
}
else
{
lean_object* v___f_48_; lean_object* v___x_49_; uint8_t v___x_50_; 
v___f_48_ = lean_obj_once(&l_Sec3_noDepCert___redArg___closed__1, &l_Sec3_noDepCert___redArg___closed__1_once, _init_l_Sec3_noDepCert___redArg___closed__1);
v___x_49_ = l_TmLang_vars___redArg(v_t_x27_43_);
lean_dec_ref(v_t_x27_43_);
v___x_50_ = l_List_elem___redArg(v___f_48_, v_secret_42_, v___x_49_);
if (v___x_50_ == 0)
{
return v___x_47_;
}
else
{
uint8_t v___x_51_; 
v___x_51_ = 0;
return v___x_51_;
}
}
}
}
LEAN_EXPORT lean_object* l_Sec3_noDepCert___redArg___boxed(lean_object* v_inst_52_, lean_object* v_K_53_, lean_object* v_p_54_, lean_object* v_out_55_, lean_object* v_secret_56_, lean_object* v_t_x27_57_, lean_object* v_cert_58_){
_start:
{
uint8_t v_res_59_; lean_object* v_r_60_; 
v_res_59_ = l_Sec3_noDepCert___redArg(v_inst_52_, v_K_53_, v_p_54_, v_out_55_, v_secret_56_, v_t_x27_57_, v_cert_58_);
v_r_60_ = lean_box(v_res_59_);
return v_r_60_;
}
}
LEAN_EXPORT uint8_t l_Sec3_noDepCert(lean_object* v_Op_61_, lean_object* v_V_62_, lean_object* v_inst_63_, lean_object* v_K_64_, lean_object* v_p_65_, lean_object* v_out_66_, lean_object* v_secret_67_, lean_object* v_t_x27_68_, lean_object* v_cert_69_){
_start:
{
uint8_t v___x_70_; 
v___x_70_ = l_Sec3_noDepCert___redArg(v_inst_63_, v_K_64_, v_p_65_, v_out_66_, v_secret_67_, v_t_x27_68_, v_cert_69_);
return v___x_70_;
}
}
LEAN_EXPORT lean_object* l_Sec3_noDepCert___boxed(lean_object* v_Op_71_, lean_object* v_V_72_, lean_object* v_inst_73_, lean_object* v_K_74_, lean_object* v_p_75_, lean_object* v_out_76_, lean_object* v_secret_77_, lean_object* v_t_x27_78_, lean_object* v_cert_79_){
_start:
{
uint8_t v_res_80_; lean_object* v_r_81_; 
v_res_80_ = l_Sec3_noDepCert(v_Op_71_, v_V_72_, v_inst_73_, v_K_74_, v_p_75_, v_out_76_, v_secret_77_, v_t_x27_78_, v_cert_79_);
v_r_81_ = lean_box(v_res_80_);
return v_r_81_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Obj3(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Sec3(uint8_t builtin) {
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
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
