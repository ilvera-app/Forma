// Lean compiler output
// Module: Inst8L
// Imports: public import Init public meta import Init public import Obj3 public import Outside3 public import M8 public import Inst8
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
static const lean_ctor_object l_Inst8L_copy0___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Inst8L_copy0___closed__0 = (const lean_object*)&l_Inst8L_copy0___closed__0_value;
static const lean_ctor_object l_Inst8L_copy0___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_Inst8L_copy0___closed__0_value)}};
static const lean_object* l_Inst8L_copy0___closed__1 = (const lean_object*)&l_Inst8L_copy0___closed__1_value;
LEAN_EXPORT const lean_object* l_Inst8L_copy0 = (const lean_object*)&l_Inst8L_copy0___closed__1_value;
static const lean_ctor_object l_Inst8L_copy1___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_Inst8L_copy1___closed__0 = (const lean_object*)&l_Inst8L_copy1___closed__0_value;
static const lean_ctor_object l_Inst8L_copy1___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_Inst8L_copy1___closed__0_value)}};
static const lean_object* l_Inst8L_copy1___closed__1 = (const lean_object*)&l_Inst8L_copy1___closed__1_value;
LEAN_EXPORT const lean_object* l_Inst8L_copy1 = (const lean_object*)&l_Inst8L_copy1___closed__1_value;
static lean_once_cell_t l_Inst8L_junk___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Inst8L_junk___closed__0;
static lean_once_cell_t l_Inst8L_junk___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Inst8L_junk___closed__1;
LEAN_EXPORT lean_object* l_Inst8L_junk;
static lean_object* _init_l_Inst8L_junk___closed__0(void){
_start:
{
lean_object* v___x_13_; lean_object* v___x_14_; 
v___x_13_ = lean_unsigned_to_nat(7u);
v___x_14_ = l_M8_tlit(v___x_13_);
return v___x_14_;
}
}
static lean_object* _init_l_Inst8L_junk___closed__1(void){
_start:
{
lean_object* v___x_15_; lean_object* v___x_16_; lean_object* v___x_17_; 
v___x_15_ = lean_obj_once(&l_Inst8L_junk___closed__0, &l_Inst8L_junk___closed__0_once, _init_l_Inst8L_junk___closed__0);
v___x_16_ = lean_unsigned_to_nat(2u);
v___x_17_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_17_, 0, v___x_16_);
lean_ctor_set(v___x_17_, 1, v___x_15_);
return v___x_17_;
}
}
static lean_object* _init_l_Inst8L_junk(void){
_start:
{
lean_object* v___x_18_; 
v___x_18_ = lean_obj_once(&l_Inst8L_junk___closed__1, &l_Inst8L_junk___closed__1_once, _init_l_Inst8L_junk___closed__1);
return v___x_18_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Obj3(uint8_t builtin);
lean_object* initialize_Outside3(uint8_t builtin);
lean_object* initialize_M8(uint8_t builtin);
lean_object* initialize_Inst8(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Inst8L(uint8_t builtin) {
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
res = initialize_Outside3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_M8(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Inst8(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_Inst8L_junk = _init_l_Inst8L_junk();
lean_mark_persistent(l_Inst8L_junk);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
