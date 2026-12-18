// Lean compiler output
// Module: InstSec
// Imports: public import Init public meta import Init public import Sec3 public import Cost3 public import Inst8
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
lean_object* l_M8_tlit(lean_object*);
lean_object* l_M8_tadd(lean_object*, lean_object*);
lean_object* l_M8_tmul(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_InstSec_st(lean_object*, uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_InstSec_st___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_InstSec_safe___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstSec_safe___closed__0 = (const lean_object*)&l_InstSec_safe___closed__0_value;
static lean_once_cell_t l_InstSec_safe___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_safe___closed__1;
static lean_once_cell_t l_InstSec_safe___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_safe___closed__2;
static lean_once_cell_t l_InstSec_safe___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_safe___closed__3;
LEAN_EXPORT lean_object* l_InstSec_safe;
static const lean_ctor_object l_InstSec_direct___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(7) << 1) | 1))}};
static const lean_object* l_InstSec_direct___closed__0 = (const lean_object*)&l_InstSec_direct___closed__0_value;
static const lean_ctor_object l_InstSec_direct___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)&l_InstSec_direct___closed__0_value)}};
static const lean_object* l_InstSec_direct___closed__1 = (const lean_object*)&l_InstSec_direct___closed__1_value;
LEAN_EXPORT const lean_object* l_InstSec_direct = (const lean_object*)&l_InstSec_direct___closed__1_value;
static lean_once_cell_t l_InstSec_implicit___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_implicit___closed__0;
static lean_once_cell_t l_InstSec_implicit___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_implicit___closed__1;
static lean_once_cell_t l_InstSec_implicit___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_implicit___closed__2;
static lean_once_cell_t l_InstSec_implicit___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_implicit___closed__3;
LEAN_EXPORT lean_object* l_InstSec_implicit;
static lean_once_cell_t l_InstSec_masked___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_masked___closed__0;
static lean_once_cell_t l_InstSec_masked___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_masked___closed__1;
LEAN_EXPORT lean_object* l_InstSec_masked;
static lean_once_cell_t l_InstSec_both___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_both___closed__0;
static lean_once_cell_t l_InstSec_both___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_both___closed__1;
static lean_once_cell_t l_InstSec_both___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_both___closed__2;
static lean_once_cell_t l_InstSec_both___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstSec_both___closed__3;
LEAN_EXPORT lean_object* l_InstSec_both;
static const lean_ctor_object l_InstSec_three___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)&l_InstSec_safe___closed__0_value)}};
static const lean_object* l_InstSec_three___closed__0 = (const lean_object*)&l_InstSec_three___closed__0_value;
static const lean_ctor_object l_InstSec_three___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_InstSec_three___closed__1 = (const lean_object*)&l_InstSec_three___closed__1_value;
static const lean_ctor_object l_InstSec_three___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_InstSec_three___closed__1_value)}};
static const lean_object* l_InstSec_three___closed__2 = (const lean_object*)&l_InstSec_three___closed__2_value;
static const lean_ctor_object l_InstSec_three___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_InstSec_three___closed__3 = (const lean_object*)&l_InstSec_three___closed__3_value;
static const lean_ctor_object l_InstSec_three___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1)),((lean_object*)&l_InstSec_three___closed__3_value)}};
static const lean_object* l_InstSec_three___closed__4 = (const lean_object*)&l_InstSec_three___closed__4_value;
static const lean_ctor_object l_InstSec_three___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 3}, .m_objs = {((lean_object*)&l_InstSec_three___closed__2_value),((lean_object*)&l_InstSec_three___closed__4_value)}};
static const lean_object* l_InstSec_three___closed__5 = (const lean_object*)&l_InstSec_three___closed__5_value;
static const lean_ctor_object l_InstSec_three___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 3}, .m_objs = {((lean_object*)&l_InstSec_three___closed__0_value),((lean_object*)&l_InstSec_three___closed__5_value)}};
static const lean_object* l_InstSec_three___closed__6 = (const lean_object*)&l_InstSec_three___closed__6_value;
LEAN_EXPORT const lean_object* l_InstSec_three = (const lean_object*)&l_InstSec_three___closed__6_value;
LEAN_EXPORT lean_object* l_InstSec_st(lean_object* v_r_1_, uint8_t v_fwd_2_, lean_object* v_00_u03c3_3_, lean_object* v_path_4_){
_start:
{
lean_object* v___x_5_; 
v___x_5_ = lean_alloc_ctor(0, 3, 1);
lean_ctor_set(v___x_5_, 0, v_r_1_);
lean_ctor_set(v___x_5_, 1, v_00_u03c3_3_);
lean_ctor_set(v___x_5_, 2, v_path_4_);
lean_ctor_set_uint8(v___x_5_, sizeof(void*)*3, v_fwd_2_);
return v___x_5_;
}
}
LEAN_EXPORT lean_object* l_InstSec_st___boxed(lean_object* v_r_6_, lean_object* v_fwd_7_, lean_object* v_00_u03c3_8_, lean_object* v_path_9_){
_start:
{
uint8_t v_fwd_boxed_10_; lean_object* v_res_11_; 
v_fwd_boxed_10_ = lean_unbox(v_fwd_7_);
v_res_11_ = l_InstSec_st(v_r_6_, v_fwd_boxed_10_, v_00_u03c3_8_, v_path_9_);
return v_res_11_;
}
}
static lean_object* _init_l_InstSec_safe___closed__1(void){
_start:
{
lean_object* v___x_14_; lean_object* v___x_15_; 
v___x_14_ = lean_unsigned_to_nat(1u);
v___x_15_ = l_M8_tlit(v___x_14_);
return v___x_15_;
}
}
static lean_object* _init_l_InstSec_safe___closed__2(void){
_start:
{
lean_object* v___x_16_; lean_object* v___x_17_; lean_object* v___x_18_; 
v___x_16_ = lean_obj_once(&l_InstSec_safe___closed__1, &l_InstSec_safe___closed__1_once, _init_l_InstSec_safe___closed__1);
v___x_17_ = ((lean_object*)(l_InstSec_safe___closed__0));
v___x_18_ = l_M8_tadd(v___x_17_, v___x_16_);
return v___x_18_;
}
}
static lean_object* _init_l_InstSec_safe___closed__3(void){
_start:
{
lean_object* v___x_19_; lean_object* v___x_20_; lean_object* v___x_21_; 
v___x_19_ = lean_obj_once(&l_InstSec_safe___closed__2, &l_InstSec_safe___closed__2_once, _init_l_InstSec_safe___closed__2);
v___x_20_ = lean_unsigned_to_nat(1u);
v___x_21_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_21_, 0, v___x_20_);
lean_ctor_set(v___x_21_, 1, v___x_19_);
return v___x_21_;
}
}
static lean_object* _init_l_InstSec_safe(void){
_start:
{
lean_object* v___x_22_; 
v___x_22_ = lean_obj_once(&l_InstSec_safe___closed__3, &l_InstSec_safe___closed__3_once, _init_l_InstSec_safe___closed__3);
return v___x_22_;
}
}
static lean_object* _init_l_InstSec_implicit___closed__0(void){
_start:
{
lean_object* v___x_29_; lean_object* v___x_30_; lean_object* v___x_31_; 
v___x_29_ = lean_obj_once(&l_InstSec_safe___closed__1, &l_InstSec_safe___closed__1_once, _init_l_InstSec_safe___closed__1);
v___x_30_ = lean_unsigned_to_nat(1u);
v___x_31_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_31_, 0, v___x_30_);
lean_ctor_set(v___x_31_, 1, v___x_29_);
return v___x_31_;
}
}
static lean_object* _init_l_InstSec_implicit___closed__1(void){
_start:
{
lean_object* v___x_32_; lean_object* v___x_33_; 
v___x_32_ = lean_unsigned_to_nat(0u);
v___x_33_ = l_M8_tlit(v___x_32_);
return v___x_33_;
}
}
static lean_object* _init_l_InstSec_implicit___closed__2(void){
_start:
{
lean_object* v___x_34_; lean_object* v___x_35_; lean_object* v___x_36_; 
v___x_34_ = lean_obj_once(&l_InstSec_implicit___closed__1, &l_InstSec_implicit___closed__1_once, _init_l_InstSec_implicit___closed__1);
v___x_35_ = lean_unsigned_to_nat(1u);
v___x_36_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_36_, 0, v___x_35_);
lean_ctor_set(v___x_36_, 1, v___x_34_);
return v___x_36_;
}
}
static lean_object* _init_l_InstSec_implicit___closed__3(void){
_start:
{
lean_object* v___x_37_; lean_object* v___x_38_; lean_object* v___x_39_; lean_object* v___x_40_; 
v___x_37_ = lean_obj_once(&l_InstSec_implicit___closed__2, &l_InstSec_implicit___closed__2_once, _init_l_InstSec_implicit___closed__2);
v___x_38_ = lean_obj_once(&l_InstSec_implicit___closed__0, &l_InstSec_implicit___closed__0_once, _init_l_InstSec_implicit___closed__0);
v___x_39_ = ((lean_object*)(l_InstSec_direct___closed__0));
v___x_40_ = lean_alloc_ctor(5, 3, 0);
lean_ctor_set(v___x_40_, 0, v___x_39_);
lean_ctor_set(v___x_40_, 1, v___x_38_);
lean_ctor_set(v___x_40_, 2, v___x_37_);
return v___x_40_;
}
}
static lean_object* _init_l_InstSec_implicit(void){
_start:
{
lean_object* v___x_41_; 
v___x_41_ = lean_obj_once(&l_InstSec_implicit___closed__3, &l_InstSec_implicit___closed__3_once, _init_l_InstSec_implicit___closed__3);
return v___x_41_;
}
}
static lean_object* _init_l_InstSec_masked___closed__0(void){
_start:
{
lean_object* v___x_42_; lean_object* v___x_43_; lean_object* v___x_44_; 
v___x_42_ = lean_obj_once(&l_InstSec_implicit___closed__1, &l_InstSec_implicit___closed__1_once, _init_l_InstSec_implicit___closed__1);
v___x_43_ = ((lean_object*)(l_InstSec_direct___closed__0));
v___x_44_ = l_M8_tmul(v___x_43_, v___x_42_);
return v___x_44_;
}
}
static lean_object* _init_l_InstSec_masked___closed__1(void){
_start:
{
lean_object* v___x_45_; lean_object* v___x_46_; lean_object* v___x_47_; 
v___x_45_ = lean_obj_once(&l_InstSec_masked___closed__0, &l_InstSec_masked___closed__0_once, _init_l_InstSec_masked___closed__0);
v___x_46_ = lean_unsigned_to_nat(1u);
v___x_47_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_47_, 0, v___x_46_);
lean_ctor_set(v___x_47_, 1, v___x_45_);
return v___x_47_;
}
}
static lean_object* _init_l_InstSec_masked(void){
_start:
{
lean_object* v___x_48_; 
v___x_48_ = lean_obj_once(&l_InstSec_masked___closed__1, &l_InstSec_masked___closed__1_once, _init_l_InstSec_masked___closed__1);
return v___x_48_;
}
}
static lean_object* _init_l_InstSec_both___closed__0(void){
_start:
{
lean_object* v___x_49_; lean_object* v___x_50_; 
v___x_49_ = lean_unsigned_to_nat(2u);
v___x_50_ = l_M8_tlit(v___x_49_);
return v___x_50_;
}
}
static lean_object* _init_l_InstSec_both___closed__1(void){
_start:
{
lean_object* v___x_51_; lean_object* v___x_52_; lean_object* v___x_53_; 
v___x_51_ = lean_obj_once(&l_InstSec_both___closed__0, &l_InstSec_both___closed__0_once, _init_l_InstSec_both___closed__0);
v___x_52_ = ((lean_object*)(l_InstSec_direct___closed__0));
v___x_53_ = l_M8_tmul(v___x_52_, v___x_51_);
return v___x_53_;
}
}
static lean_object* _init_l_InstSec_both___closed__2(void){
_start:
{
lean_object* v___x_54_; lean_object* v___x_55_; lean_object* v___x_56_; 
v___x_54_ = lean_obj_once(&l_InstSec_both___closed__1, &l_InstSec_both___closed__1_once, _init_l_InstSec_both___closed__1);
v___x_55_ = lean_unsigned_to_nat(2u);
v___x_56_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_56_, 0, v___x_55_);
lean_ctor_set(v___x_56_, 1, v___x_54_);
return v___x_56_;
}
}
static lean_object* _init_l_InstSec_both___closed__3(void){
_start:
{
lean_object* v___x_57_; lean_object* v___x_58_; lean_object* v___x_59_; 
v___x_57_ = lean_obj_once(&l_InstSec_both___closed__2, &l_InstSec_both___closed__2_once, _init_l_InstSec_both___closed__2);
v___x_58_ = lean_obj_once(&l_InstSec_safe___closed__3, &l_InstSec_safe___closed__3_once, _init_l_InstSec_safe___closed__3);
v___x_59_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_59_, 0, v___x_58_);
lean_ctor_set(v___x_59_, 1, v___x_57_);
return v___x_59_;
}
}
static lean_object* _init_l_InstSec_both(void){
_start:
{
lean_object* v___x_60_; 
v___x_60_ = lean_obj_once(&l_InstSec_both___closed__3, &l_InstSec_both___closed__3_once, _init_l_InstSec_both___closed__3);
return v___x_60_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Sec3(uint8_t builtin);
lean_object* initialize_Cost3(uint8_t builtin);
lean_object* initialize_Inst8(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_InstSec(uint8_t builtin) {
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
res = initialize_Sec3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Cost3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Inst8(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_InstSec_safe = _init_l_InstSec_safe();
lean_mark_persistent(l_InstSec_safe);
l_InstSec_implicit = _init_l_InstSec_implicit();
lean_mark_persistent(l_InstSec_implicit);
l_InstSec_masked = _init_l_InstSec_masked();
lean_mark_persistent(l_InstSec_masked);
l_InstSec_both = _init_l_InstSec_both();
lean_mark_persistent(l_InstSec_both);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
