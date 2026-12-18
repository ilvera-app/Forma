// Lean compiler output
// Module: Loose
// Imports: public import Init public meta import Init public import WorldModel2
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
static const lean_ctor_object l_Loose_copy0___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Loose_copy0___closed__0 = (const lean_object*)&l_Loose_copy0___closed__0_value;
static const lean_ctor_object l_Loose_copy0___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_Loose_copy0___closed__0_value)}};
static const lean_object* l_Loose_copy0___closed__1 = (const lean_object*)&l_Loose_copy0___closed__1_value;
LEAN_EXPORT const lean_object* l_Loose_copy0 = (const lean_object*)&l_Loose_copy0___closed__1_value;
static const lean_ctor_object l_Loose_copy1___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_Loose_copy1___closed__0 = (const lean_object*)&l_Loose_copy1___closed__0_value;
static const lean_ctor_object l_Loose_copy1___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_Loose_copy1___closed__0_value)}};
static const lean_object* l_Loose_copy1___closed__1 = (const lean_object*)&l_Loose_copy1___closed__1_value;
LEAN_EXPORT const lean_object* l_Loose_copy1 = (const lean_object*)&l_Loose_copy1___closed__1_value;
static const lean_ctor_object l_Loose_junk___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(7) << 1) | 1))}};
static const lean_object* l_Loose_junk___closed__0 = (const lean_object*)&l_Loose_junk___closed__0_value;
static const lean_ctor_object l_Loose_junk___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1)),((lean_object*)&l_Loose_junk___closed__0_value)}};
static const lean_object* l_Loose_junk___closed__1 = (const lean_object*)&l_Loose_junk___closed__1_value;
LEAN_EXPORT const lean_object* l_Loose_junk = (const lean_object*)&l_Loose_junk___closed__1_value;
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_WorldModel2(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Loose(uint8_t builtin) {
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
res = initialize_WorldModel2(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
