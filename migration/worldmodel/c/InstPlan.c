// Lean compiler output
// Module: InstPlan
// Imports: public import Init public meta import Init public import Plan3 public import Inst8L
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
lean_object* l_Plan3_Plan_fillAt___redArg(lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_InstPlan_top___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlan_top___closed__0 = (const lean_object*)&l_InstPlan_top___closed__0_value;
static const lean_ctor_object l_InstPlan_top___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlan_top___closed__1 = (const lean_object*)&l_InstPlan_top___closed__1_value;
static const lean_ctor_object l_InstPlan_top___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)&l_InstPlan_top___closed__0_value),((lean_object*)&l_InstPlan_top___closed__1_value)}};
static const lean_object* l_InstPlan_top___closed__2 = (const lean_object*)&l_InstPlan_top___closed__2_value;
static const lean_ctor_object l_InstPlan_top___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlan_top___closed__3 = (const lean_object*)&l_InstPlan_top___closed__3_value;
static const lean_ctor_object l_InstPlan_top___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlan_top___closed__4 = (const lean_object*)&l_InstPlan_top___closed__4_value;
static const lean_ctor_object l_InstPlan_top___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)&l_InstPlan_top___closed__3_value),((lean_object*)&l_InstPlan_top___closed__4_value)}};
static const lean_object* l_InstPlan_top___closed__5 = (const lean_object*)&l_InstPlan_top___closed__5_value;
static const lean_ctor_object l_InstPlan_top___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 3}, .m_objs = {((lean_object*)&l_InstPlan_top___closed__2_value),((lean_object*)&l_InstPlan_top___closed__5_value)}};
static const lean_object* l_InstPlan_top___closed__6 = (const lean_object*)&l_InstPlan_top___closed__6_value;
LEAN_EXPORT const lean_object* l_InstPlan_top = (const lean_object*)&l_InstPlan_top___closed__6_value;
static const lean_ctor_object l_InstPlan_left__in___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlan_left__in___closed__0 = (const lean_object*)&l_InstPlan_left__in___closed__0_value;
static const lean_ctor_object l_InstPlan_left__in___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlan_left__in___closed__1 = (const lean_object*)&l_InstPlan_left__in___closed__1_value;
static const lean_ctor_object l_InstPlan_left__in___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_InstPlan_left__in___closed__1_value)}};
static const lean_object* l_InstPlan_left__in___closed__2 = (const lean_object*)&l_InstPlan_left__in___closed__2_value;
static const lean_ctor_object l_InstPlan_left__in___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlan_left__in___closed__2_value)}};
static const lean_object* l_InstPlan_left__in___closed__3 = (const lean_object*)&l_InstPlan_left__in___closed__3_value;
static lean_once_cell_t l_InstPlan_left__in___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlan_left__in___closed__4;
LEAN_EXPORT lean_object* l_InstPlan_left__in;
static const lean_ctor_object l_InstPlan_both__in___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPlan_both__in___closed__0 = (const lean_object*)&l_InstPlan_both__in___closed__0_value;
static const lean_ctor_object l_InstPlan_both__in___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_InstPlan_both__in___closed__1 = (const lean_object*)&l_InstPlan_both__in___closed__1_value;
static const lean_ctor_object l_InstPlan_both__in___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1)),((lean_object*)&l_InstPlan_both__in___closed__1_value)}};
static const lean_object* l_InstPlan_both__in___closed__2 = (const lean_object*)&l_InstPlan_both__in___closed__2_value;
static const lean_ctor_object l_InstPlan_both__in___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPlan_both__in___closed__2_value)}};
static const lean_object* l_InstPlan_both__in___closed__3 = (const lean_object*)&l_InstPlan_both__in___closed__3_value;
static lean_once_cell_t l_InstPlan_both__in___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPlan_both__in___closed__4;
LEAN_EXPORT lean_object* l_InstPlan_both__in;
static lean_object* _init_l_InstPlan_left__in___closed__4(void){
_start:
{
lean_object* v___x_34_; lean_object* v___x_35_; lean_object* v___x_36_; lean_object* v___x_37_; 
v___x_34_ = ((lean_object*)(l_InstPlan_left__in___closed__3));
v___x_35_ = ((lean_object*)(l_InstPlan_left__in___closed__0));
v___x_36_ = ((lean_object*)(l_InstPlan_top));
v___x_37_ = l_Plan3_Plan_fillAt___redArg(v___x_36_, v___x_35_, v___x_34_);
return v___x_37_;
}
}
static lean_object* _init_l_InstPlan_left__in(void){
_start:
{
lean_object* v___x_38_; 
v___x_38_ = lean_obj_once(&l_InstPlan_left__in___closed__4, &l_InstPlan_left__in___closed__4_once, _init_l_InstPlan_left__in___closed__4);
return v___x_38_;
}
}
static lean_object* _init_l_InstPlan_both__in___closed__4(void){
_start:
{
lean_object* v___x_50_; lean_object* v___x_51_; lean_object* v___x_52_; lean_object* v___x_53_; 
v___x_50_ = ((lean_object*)(l_InstPlan_both__in___closed__3));
v___x_51_ = ((lean_object*)(l_InstPlan_both__in___closed__0));
v___x_52_ = l_InstPlan_left__in;
v___x_53_ = l_Plan3_Plan_fillAt___redArg(v___x_52_, v___x_51_, v___x_50_);
return v___x_53_;
}
}
static lean_object* _init_l_InstPlan_both__in(void){
_start:
{
lean_object* v___x_54_; 
v___x_54_ = lean_obj_once(&l_InstPlan_both__in___closed__4, &l_InstPlan_both__in___closed__4_once, _init_l_InstPlan_both__in___closed__4);
return v___x_54_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Plan3(uint8_t builtin);
lean_object* initialize_Inst8L(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_InstPlan(uint8_t builtin) {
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
res = initialize_Plan3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Inst8L(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_InstPlan_left__in = _init_l_InstPlan_left__in();
lean_mark_persistent(l_InstPlan_left__in);
l_InstPlan_both__in = _init_l_InstPlan_both__in();
lean_mark_persistent(l_InstPlan_both__in);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
