// Lean compiler output
// Module: Outside3
// Imports: public import Init public meta import Init public import Loose3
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
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* l_World3_den(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_last_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_last_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_last_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_next_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_next_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_next_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_runS(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl___redArg(lean_object* v_x_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_obj_tag_nat(v_x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl___redArg___boxed(lean_object* v_x_3_){
_start:
{
lean_object* v_res_4_; 
v_res_4_ = l_Outside_Sess_ctorIdx___impl___redArg(v_x_3_);
lean_dec_ref(v_x_3_);
return v_res_4_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl(lean_object* v_G_5_, lean_object* v_x_6_){
_start:
{
lean_object* v___x_7_; 
v___x_7_ = lean_obj_tag_nat(v_x_6_);
return v___x_7_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_ctorIdx___impl___boxed(lean_object* v_G_8_, lean_object* v_x_9_){
_start:
{
lean_object* v_res_10_; 
v_res_10_ = l_Outside_Sess_ctorIdx___impl(v_G_8_, v_x_9_);
lean_dec_ref(v_x_9_);
lean_dec_ref(v_G_8_);
return v_res_10_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_ctorElim___redArg(lean_object* v_t_11_, lean_object* v_k_12_){
_start:
{
if (lean_obj_tag(v_t_11_) == 0)
{
lean_object* v_a_13_; lean_object* v___x_14_; 
v_a_13_ = lean_ctor_get(v_t_11_, 0);
lean_inc(v_a_13_);
lean_dec_ref_known(v_t_11_, 1);
v___x_14_ = lean_apply_1(v_k_12_, v_a_13_);
return v___x_14_;
}
else
{
lean_object* v_a_15_; lean_object* v_a_16_; lean_object* v___x_17_; 
v_a_15_ = lean_ctor_get(v_t_11_, 0);
lean_inc(v_a_15_);
v_a_16_ = lean_ctor_get(v_t_11_, 1);
lean_inc_ref(v_a_16_);
lean_dec_ref_known(v_t_11_, 2);
v___x_17_ = lean_apply_2(v_k_12_, v_a_15_, v_a_16_);
return v___x_17_;
}
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_ctorElim(lean_object* v_G_18_, lean_object* v_motive_19_, lean_object* v_ctorIdx_20_, lean_object* v_t_21_, lean_object* v_h_22_, lean_object* v_k_23_){
_start:
{
lean_object* v___x_24_; 
v___x_24_ = l_Outside_Sess_ctorElim___redArg(v_t_21_, v_k_23_);
return v___x_24_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_ctorElim___boxed(lean_object* v_G_25_, lean_object* v_motive_26_, lean_object* v_ctorIdx_27_, lean_object* v_t_28_, lean_object* v_h_29_, lean_object* v_k_30_){
_start:
{
lean_object* v_res_31_; 
v_res_31_ = l_Outside_Sess_ctorElim(v_G_25_, v_motive_26_, v_ctorIdx_27_, v_t_28_, v_h_29_, v_k_30_);
lean_dec(v_ctorIdx_27_);
lean_dec_ref(v_G_25_);
return v_res_31_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_last_elim___redArg(lean_object* v_t_32_, lean_object* v_last_33_){
_start:
{
lean_object* v___x_34_; 
v___x_34_ = l_Outside_Sess_ctorElim___redArg(v_t_32_, v_last_33_);
return v___x_34_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_last_elim(lean_object* v_G_35_, lean_object* v_motive_36_, lean_object* v_t_37_, lean_object* v_h_38_, lean_object* v_last_39_){
_start:
{
lean_object* v___x_40_; 
v___x_40_ = l_Outside_Sess_ctorElim___redArg(v_t_37_, v_last_39_);
return v___x_40_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_last_elim___boxed(lean_object* v_G_41_, lean_object* v_motive_42_, lean_object* v_t_43_, lean_object* v_h_44_, lean_object* v_last_45_){
_start:
{
lean_object* v_res_46_; 
v_res_46_ = l_Outside_Sess_last_elim(v_G_41_, v_motive_42_, v_t_43_, v_h_44_, v_last_45_);
lean_dec_ref(v_G_41_);
return v_res_46_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_next_elim___redArg(lean_object* v_t_47_, lean_object* v_next_48_){
_start:
{
lean_object* v___x_49_; 
v___x_49_ = l_Outside_Sess_ctorElim___redArg(v_t_47_, v_next_48_);
return v___x_49_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_next_elim(lean_object* v_G_50_, lean_object* v_motive_51_, lean_object* v_t_52_, lean_object* v_h_53_, lean_object* v_next_54_){
_start:
{
lean_object* v___x_55_; 
v___x_55_ = l_Outside_Sess_ctorElim___redArg(v_t_52_, v_next_54_);
return v___x_55_;
}
}
LEAN_EXPORT lean_object* l_Outside_Sess_next_elim___boxed(lean_object* v_G_56_, lean_object* v_motive_57_, lean_object* v_t_58_, lean_object* v_h_59_, lean_object* v_next_60_){
_start:
{
lean_object* v_res_61_; 
v_res_61_ = l_Outside_Sess_next_elim(v_G_56_, v_motive_57_, v_t_58_, v_h_59_, v_next_60_);
lean_dec_ref(v_G_56_);
return v_res_61_;
}
}
LEAN_EXPORT lean_object* l_Outside_runS(lean_object* v_G_62_, lean_object* v_x_63_, lean_object* v_x_64_, lean_object* v_x_65_, lean_object* v_x_66_, lean_object* v_a_67_){
_start:
{
if (lean_obj_tag(v_x_63_) == 0)
{
lean_object* v_a_68_; lean_object* v___x_69_; 
lean_dec(v_x_65_);
lean_dec(v_x_64_);
v_a_68_ = lean_ctor_get(v_x_63_, 0);
lean_inc(v_a_68_);
lean_dec_ref_known(v_x_63_, 1);
v___x_69_ = l_World3_den(v_G_62_, v_a_68_, v_x_66_, v_a_67_);
return v___x_69_;
}
else
{
lean_object* v_a_70_; lean_object* v_a_71_; lean_object* v___x_72_; lean_object* v___x_73_; lean_object* v___x_74_; lean_object* v___x_75_; 
v_a_70_ = lean_ctor_get(v_x_63_, 0);
lean_inc(v_a_70_);
v_a_71_ = lean_ctor_get(v_x_63_, 1);
lean_inc_ref(v_a_71_);
lean_dec_ref_known(v_x_63_, 2);
v___x_72_ = lean_unsigned_to_nat(1u);
v___x_73_ = lean_nat_add(v_x_65_, v___x_72_);
lean_inc_ref(v_G_62_);
v___x_74_ = lean_alloc_closure((void*)(l_World3_den), 4, 3);
lean_closure_set(v___x_74_, 0, v_G_62_);
lean_closure_set(v___x_74_, 1, v_a_70_);
lean_closure_set(v___x_74_, 2, v_x_66_);
lean_inc(v_x_64_);
v___x_75_ = lean_apply_2(v_x_64_, v_x_65_, v___x_74_);
v_x_63_ = v_a_71_;
v_x_65_ = v___x_73_;
v_x_66_ = v___x_75_;
goto _start;
}
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Loose3(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Outside3(uint8_t builtin) {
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
res = initialize_Loose3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
