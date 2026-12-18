// Lean compiler output
// Module: M8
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
lean_object* lean_array_get_size(lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* l_Kernel_getAt___redArg(lean_object*, lean_object*);
lean_object* l_Kernel_sub___boxed(lean_object*, lean_object*, lean_object*);
lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* l_Kernel_replaceAt___redArg(lean_object*, lean_object*, lean_object*);
lean_object* lean_nat_mod(lean_object*, lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* lean_mk_empty_array_with_capacity(lean_object*);
lean_object* lean_array_push(lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_lit_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_lit_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_raw_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_raw_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_add_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_add_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_mul_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_mul_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_lt_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_lt_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ite_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ite_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_instDecidableEqOp_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_instDecidableEqOp_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_instDecidableEqOp(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_instDecidableEqOp___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_I(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_I___boxed(lean_object*, lean_object*);
static const lean_closure_object l_M8_Th___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_I___boxed, .m_arity = 2, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_M8_Th___closed__0 = (const lean_object*)&l_M8_Th___closed__0_value;
LEAN_EXPORT const lean_object* l_M8_Th = (const lean_object*)&l_M8_Th___closed__0_value;
LEAN_EXPORT lean_object* l_M8_tv(lean_object*);
LEAN_EXPORT lean_object* l_M8_tlit(lean_object*);
LEAN_EXPORT lean_object* l_M8_traw(lean_object*);
LEAN_EXPORT lean_object* l_M8_tadd(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_tmul(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_tlt(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_tite(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_M8_0__M8_I_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_M8_0__M8_I_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_isByte(lean_object*);
LEAN_EXPORT lean_object* l_M8_isByte___boxed(lean_object*);
LEAN_EXPORT lean_object* l___private_M8_0__M8_isByte_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_M8_0__M8_isByte_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_eqRule___redArg___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_M8_eqRule___redArg___lam__0___boxed(lean_object*);
static const lean_closure_object l_M8_eqRule___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_eqRule___redArg___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_M8_eqRule___redArg___closed__0 = (const lean_object*)&l_M8_eqRule___redArg___closed__0_value;
LEAN_EXPORT lean_object* l_M8_eqRule___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_eqRule(lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_M8_addComm___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_M8_addComm___closed__0 = (const lean_object*)&l_M8_addComm___closed__0_value;
static const lean_ctor_object l_M8_addComm___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_M8_addComm___closed__1 = (const lean_object*)&l_M8_addComm___closed__1_value;
static lean_once_cell_t l_M8_addComm___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addComm___closed__2;
static lean_once_cell_t l_M8_addComm___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addComm___closed__3;
static lean_once_cell_t l_M8_addComm___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addComm___closed__4;
LEAN_EXPORT lean_object* l_M8_addComm;
static const lean_ctor_object l_M8_addAssoc___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_M8_addAssoc___closed__0 = (const lean_object*)&l_M8_addAssoc___closed__0_value;
static lean_once_cell_t l_M8_addAssoc___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addAssoc___closed__1;
static lean_once_cell_t l_M8_addAssoc___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addAssoc___closed__2;
static lean_once_cell_t l_M8_addAssoc___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addAssoc___closed__3;
static lean_once_cell_t l_M8_addAssoc___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addAssoc___closed__4;
LEAN_EXPORT lean_object* l_M8_addAssoc;
static lean_once_cell_t l_M8_mulComm___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulComm___closed__0;
static lean_once_cell_t l_M8_mulComm___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulComm___closed__1;
static lean_once_cell_t l_M8_mulComm___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulComm___closed__2;
LEAN_EXPORT lean_object* l_M8_mulComm;
static lean_once_cell_t l_M8_mulAssoc___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulAssoc___closed__0;
static lean_once_cell_t l_M8_mulAssoc___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulAssoc___closed__1;
static lean_once_cell_t l_M8_mulAssoc___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulAssoc___closed__2;
static lean_once_cell_t l_M8_mulAssoc___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulAssoc___closed__3;
LEAN_EXPORT lean_object* l_M8_mulAssoc;
static lean_once_cell_t l_M8_distrib___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_distrib___closed__0;
static lean_once_cell_t l_M8_distrib___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_distrib___closed__1;
static lean_once_cell_t l_M8_distrib___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_distrib___closed__2;
static lean_once_cell_t l_M8_distrib___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_distrib___closed__3;
LEAN_EXPORT lean_object* l_M8_distrib;
static lean_once_cell_t l_M8_mulZero___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulZero___closed__0;
static lean_once_cell_t l_M8_mulZero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulZero___closed__1;
static lean_once_cell_t l_M8_mulZero___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulZero___closed__2;
LEAN_EXPORT lean_object* l_M8_mulZero;
static lean_once_cell_t l_M8_iteSame___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteSame___closed__0;
static lean_once_cell_t l_M8_iteSame___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteSame___closed__1;
LEAN_EXPORT lean_object* l_M8_iteSame;
static lean_once_cell_t l_M8_iteAddL___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddL___closed__0;
static const lean_ctor_object l_M8_iteAddL___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1))}};
static const lean_object* l_M8_iteAddL___closed__1 = (const lean_object*)&l_M8_iteAddL___closed__1_value;
static lean_once_cell_t l_M8_iteAddL___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddL___closed__2;
static lean_once_cell_t l_M8_iteAddL___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddL___closed__3;
static lean_once_cell_t l_M8_iteAddL___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddL___closed__4;
static lean_once_cell_t l_M8_iteAddL___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddL___closed__5;
static lean_once_cell_t l_M8_iteAddL___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddL___closed__6;
LEAN_EXPORT lean_object* l_M8_iteAddL;
static lean_once_cell_t l_M8_iteAddR___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddR___closed__0;
static lean_once_cell_t l_M8_iteAddR___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddR___closed__1;
static lean_once_cell_t l_M8_iteAddR___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddR___closed__2;
static lean_once_cell_t l_M8_iteAddR___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddR___closed__3;
static lean_once_cell_t l_M8_iteAddR___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteAddR___closed__4;
LEAN_EXPORT lean_object* l_M8_iteAddR;
static lean_once_cell_t l_M8_iteMulL___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulL___closed__0;
static lean_once_cell_t l_M8_iteMulL___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulL___closed__1;
static lean_once_cell_t l_M8_iteMulL___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulL___closed__2;
static lean_once_cell_t l_M8_iteMulL___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulL___closed__3;
static lean_once_cell_t l_M8_iteMulL___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulL___closed__4;
LEAN_EXPORT lean_object* l_M8_iteMulL;
static lean_once_cell_t l_M8_iteMulR___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulR___closed__0;
static lean_once_cell_t l_M8_iteMulR___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulR___closed__1;
static lean_once_cell_t l_M8_iteMulR___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulR___closed__2;
static lean_once_cell_t l_M8_iteMulR___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulR___closed__3;
static lean_once_cell_t l_M8_iteMulR___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteMulR___closed__4;
LEAN_EXPORT lean_object* l_M8_iteMulR;
static lean_once_cell_t l_M8_iteIte___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteIte___closed__0;
static lean_once_cell_t l_M8_iteIte___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteIte___closed__1;
static lean_once_cell_t l_M8_iteIte___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteIte___closed__2;
LEAN_EXPORT lean_object* l_M8_iteIte;
static lean_once_cell_t l_M8_iteIteElse___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteIteElse___closed__0;
static lean_once_cell_t l_M8_iteIteElse___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteIteElse___closed__1;
static lean_once_cell_t l_M8_iteIteElse___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteIteElse___closed__2;
LEAN_EXPORT lean_object* l_M8_iteIteElse;
LEAN_EXPORT lean_object* l___private_M8_0__M8_addZero_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_M8_0__M8_addZero_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_addZero___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_M8_addZero___lam__0___boxed(lean_object*);
static const lean_closure_object l_M8_addZero___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_addZero___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_M8_addZero___closed__0 = (const lean_object*)&l_M8_addZero___closed__0_value;
static lean_once_cell_t l_M8_addZero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addZero___closed__1;
static lean_once_cell_t l_M8_addZero___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_addZero___closed__2;
LEAN_EXPORT lean_object* l_M8_addZero;
static lean_once_cell_t l_M8_mulOne___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulOne___closed__0;
static lean_once_cell_t l_M8_mulOne___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulOne___closed__1;
static lean_once_cell_t l_M8_mulOne___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_mulOne___closed__2;
LEAN_EXPORT lean_object* l_M8_mulOne;
LEAN_EXPORT lean_object* l___private_M8_0__M8_iteZero_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_M8_0__M8_iteZero_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_iteZero___lam__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_iteZero___lam__0___boxed(lean_object*, lean_object*);
static const lean_closure_object l_M8_iteZero___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_iteZero___lam__0___boxed, .m_arity = 2, .m_num_fixed = 1, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))} };
static const lean_object* l_M8_iteZero___closed__0 = (const lean_object*)&l_M8_iteZero___closed__0_value;
static lean_once_cell_t l_M8_iteZero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteZero___closed__1;
LEAN_EXPORT lean_object* l_M8_iteZero;
LEAN_EXPORT uint8_t l_M8_iteNonzero___lam__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_iteNonzero___lam__0___boxed(lean_object*, lean_object*);
static const lean_closure_object l_M8_iteNonzero___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_iteNonzero___lam__0___boxed, .m_arity = 2, .m_num_fixed = 1, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))} };
static const lean_object* l_M8_iteNonzero___closed__0 = (const lean_object*)&l_M8_iteNonzero___closed__0_value;
static lean_once_cell_t l_M8_iteNonzero___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_iteNonzero___closed__1;
LEAN_EXPORT lean_object* l_M8_iteNonzero;
LEAN_EXPORT lean_object* l___private_M8_0__M8_foldAdd_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_M8_0__M8_foldAdd_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_foldAdd___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_M8_foldAdd___lam__0___boxed(lean_object*);
static const lean_closure_object l_M8_foldAdd___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_foldAdd___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_M8_foldAdd___closed__0 = (const lean_object*)&l_M8_foldAdd___closed__0_value;
static lean_once_cell_t l_M8_foldAdd___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_foldAdd___closed__1;
LEAN_EXPORT lean_object* l_M8_foldAdd;
LEAN_EXPORT uint8_t l_M8_foldMul___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_M8_foldMul___lam__0___boxed(lean_object*);
static const lean_closure_object l_M8_foldMul___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_foldMul___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_M8_foldMul___closed__0 = (const lean_object*)&l_M8_foldMul___closed__0_value;
static lean_once_cell_t l_M8_foldMul___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_foldMul___closed__1;
LEAN_EXPORT lean_object* l_M8_foldMul;
LEAN_EXPORT uint8_t l_M8_foldLt___lam__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_foldLt___lam__0___boxed(lean_object*, lean_object*, lean_object*);
static const lean_closure_object l_M8_foldLt___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*2, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_M8_foldLt___lam__0___boxed, .m_arity = 3, .m_num_fixed = 2, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)(((size_t)(1) << 1) | 1))} };
static const lean_object* l_M8_foldLt___closed__0 = (const lean_object*)&l_M8_foldLt___closed__0_value;
static lean_once_cell_t l_M8_foldLt___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_foldLt___closed__1;
static lean_once_cell_t l_M8_foldLt___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_foldLt___closed__2;
LEAN_EXPORT lean_object* l_M8_foldLt;
static lean_once_cell_t l_M8_rules___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_M8_rules___closed__0;
LEAN_EXPORT lean_object* l_M8_rules;
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1_spec__3(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1_spec__3___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00M8_check_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00M8_check_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_M8_check(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_check___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00M8_check_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00M8_check_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_M8_Op_ctorIdx___impl(lean_object* v_x_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_obj_tag_nat(v_x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_ctorIdx___impl___boxed(lean_object* v_x_3_){
_start:
{
lean_object* v_res_4_; 
v_res_4_ = l_M8_Op_ctorIdx___impl(v_x_3_);
lean_dec(v_x_3_);
return v_res_4_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_ctorElim___redArg(lean_object* v_t_5_, lean_object* v_k_6_){
_start:
{
switch(lean_obj_tag(v_t_5_))
{
case 0:
{
lean_object* v_a_7_; lean_object* v___x_8_; 
v_a_7_ = lean_ctor_get(v_t_5_, 0);
lean_inc(v_a_7_);
lean_dec_ref_known(v_t_5_, 1);
v___x_8_ = lean_apply_1(v_k_6_, v_a_7_);
return v___x_8_;
}
case 1:
{
lean_object* v_a_9_; lean_object* v___x_10_; 
v_a_9_ = lean_ctor_get(v_t_5_, 0);
lean_inc(v_a_9_);
lean_dec_ref_known(v_t_5_, 1);
v___x_10_ = lean_apply_1(v_k_6_, v_a_9_);
return v___x_10_;
}
default: 
{
lean_dec(v_t_5_);
return v_k_6_;
}
}
}
}
LEAN_EXPORT lean_object* l_M8_Op_ctorElim(lean_object* v_motive_11_, lean_object* v_ctorIdx_12_, lean_object* v_t_13_, lean_object* v_h_14_, lean_object* v_k_15_){
_start:
{
lean_object* v___x_16_; 
v___x_16_ = l_M8_Op_ctorElim___redArg(v_t_13_, v_k_15_);
return v___x_16_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_ctorElim___boxed(lean_object* v_motive_17_, lean_object* v_ctorIdx_18_, lean_object* v_t_19_, lean_object* v_h_20_, lean_object* v_k_21_){
_start:
{
lean_object* v_res_22_; 
v_res_22_ = l_M8_Op_ctorElim(v_motive_17_, v_ctorIdx_18_, v_t_19_, v_h_20_, v_k_21_);
lean_dec(v_ctorIdx_18_);
return v_res_22_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_lit_elim___redArg(lean_object* v_t_23_, lean_object* v_lit_24_){
_start:
{
lean_object* v___x_25_; 
v___x_25_ = l_M8_Op_ctorElim___redArg(v_t_23_, v_lit_24_);
return v___x_25_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_lit_elim(lean_object* v_motive_26_, lean_object* v_t_27_, lean_object* v_h_28_, lean_object* v_lit_29_){
_start:
{
lean_object* v___x_30_; 
v___x_30_ = l_M8_Op_ctorElim___redArg(v_t_27_, v_lit_29_);
return v___x_30_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_raw_elim___redArg(lean_object* v_t_31_, lean_object* v_raw_32_){
_start:
{
lean_object* v___x_33_; 
v___x_33_ = l_M8_Op_ctorElim___redArg(v_t_31_, v_raw_32_);
return v___x_33_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_raw_elim(lean_object* v_motive_34_, lean_object* v_t_35_, lean_object* v_h_36_, lean_object* v_raw_37_){
_start:
{
lean_object* v___x_38_; 
v___x_38_ = l_M8_Op_ctorElim___redArg(v_t_35_, v_raw_37_);
return v___x_38_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_add_elim___redArg(lean_object* v_t_39_, lean_object* v_add_40_){
_start:
{
lean_object* v___x_41_; 
v___x_41_ = l_M8_Op_ctorElim___redArg(v_t_39_, v_add_40_);
return v___x_41_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_add_elim(lean_object* v_motive_42_, lean_object* v_t_43_, lean_object* v_h_44_, lean_object* v_add_45_){
_start:
{
lean_object* v___x_46_; 
v___x_46_ = l_M8_Op_ctorElim___redArg(v_t_43_, v_add_45_);
return v___x_46_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_mul_elim___redArg(lean_object* v_t_47_, lean_object* v_mul_48_){
_start:
{
lean_object* v___x_49_; 
v___x_49_ = l_M8_Op_ctorElim___redArg(v_t_47_, v_mul_48_);
return v___x_49_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_mul_elim(lean_object* v_motive_50_, lean_object* v_t_51_, lean_object* v_h_52_, lean_object* v_mul_53_){
_start:
{
lean_object* v___x_54_; 
v___x_54_ = l_M8_Op_ctorElim___redArg(v_t_51_, v_mul_53_);
return v___x_54_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_lt_elim___redArg(lean_object* v_t_55_, lean_object* v_lt_56_){
_start:
{
lean_object* v___x_57_; 
v___x_57_ = l_M8_Op_ctorElim___redArg(v_t_55_, v_lt_56_);
return v___x_57_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_lt_elim(lean_object* v_motive_58_, lean_object* v_t_59_, lean_object* v_h_60_, lean_object* v_lt_61_){
_start:
{
lean_object* v___x_62_; 
v___x_62_ = l_M8_Op_ctorElim___redArg(v_t_59_, v_lt_61_);
return v___x_62_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_ite_elim___redArg(lean_object* v_t_63_, lean_object* v_ite_64_){
_start:
{
lean_object* v___x_65_; 
v___x_65_ = l_M8_Op_ctorElim___redArg(v_t_63_, v_ite_64_);
return v___x_65_;
}
}
LEAN_EXPORT lean_object* l_M8_Op_ite_elim(lean_object* v_motive_66_, lean_object* v_t_67_, lean_object* v_h_68_, lean_object* v_ite_69_){
_start:
{
lean_object* v___x_70_; 
v___x_70_ = l_M8_Op_ctorElim___redArg(v_t_67_, v_ite_69_);
return v___x_70_;
}
}
LEAN_EXPORT uint8_t l_M8_instDecidableEqOp_decEq(lean_object* v_x_71_, lean_object* v_x_72_){
_start:
{
switch(lean_obj_tag(v_x_71_))
{
case 0:
{
if (lean_obj_tag(v_x_72_) == 0)
{
lean_object* v_a_73_; lean_object* v_a_74_; uint8_t v___x_75_; 
v_a_73_ = lean_ctor_get(v_x_71_, 0);
v_a_74_ = lean_ctor_get(v_x_72_, 0);
v___x_75_ = lean_nat_dec_eq(v_a_73_, v_a_74_);
return v___x_75_;
}
else
{
uint8_t v___x_76_; 
v___x_76_ = 0;
return v___x_76_;
}
}
case 1:
{
if (lean_obj_tag(v_x_72_) == 1)
{
lean_object* v_a_77_; lean_object* v_a_78_; uint8_t v___x_79_; 
v_a_77_ = lean_ctor_get(v_x_71_, 0);
v_a_78_ = lean_ctor_get(v_x_72_, 0);
v___x_79_ = lean_nat_dec_eq(v_a_77_, v_a_78_);
return v___x_79_;
}
else
{
uint8_t v___x_80_; 
v___x_80_ = 0;
return v___x_80_;
}
}
case 2:
{
if (lean_obj_tag(v_x_72_) == 2)
{
uint8_t v___x_81_; 
v___x_81_ = 1;
return v___x_81_;
}
else
{
uint8_t v___x_82_; 
v___x_82_ = 0;
return v___x_82_;
}
}
case 3:
{
if (lean_obj_tag(v_x_72_) == 3)
{
uint8_t v___x_83_; 
v___x_83_ = 1;
return v___x_83_;
}
else
{
uint8_t v___x_84_; 
v___x_84_ = 0;
return v___x_84_;
}
}
case 4:
{
if (lean_obj_tag(v_x_72_) == 4)
{
uint8_t v___x_85_; 
v___x_85_ = 1;
return v___x_85_;
}
else
{
uint8_t v___x_86_; 
v___x_86_ = 0;
return v___x_86_;
}
}
default: 
{
if (lean_obj_tag(v_x_72_) == 5)
{
uint8_t v___x_87_; 
v___x_87_ = 1;
return v___x_87_;
}
else
{
uint8_t v___x_88_; 
v___x_88_ = 0;
return v___x_88_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_M8_instDecidableEqOp_decEq___boxed(lean_object* v_x_89_, lean_object* v_x_90_){
_start:
{
uint8_t v_res_91_; lean_object* v_r_92_; 
v_res_91_ = l_M8_instDecidableEqOp_decEq(v_x_89_, v_x_90_);
lean_dec(v_x_90_);
lean_dec(v_x_89_);
v_r_92_ = lean_box(v_res_91_);
return v_r_92_;
}
}
LEAN_EXPORT uint8_t l_M8_instDecidableEqOp(lean_object* v_x_93_, lean_object* v_x_94_){
_start:
{
uint8_t v___x_95_; 
v___x_95_ = l_M8_instDecidableEqOp_decEq(v_x_93_, v_x_94_);
return v___x_95_;
}
}
LEAN_EXPORT lean_object* l_M8_instDecidableEqOp___boxed(lean_object* v_x_96_, lean_object* v_x_97_){
_start:
{
uint8_t v_res_98_; lean_object* v_r_99_; 
v_res_98_ = l_M8_instDecidableEqOp(v_x_96_, v_x_97_);
lean_dec(v_x_97_);
lean_dec(v_x_96_);
v_r_99_ = lean_box(v_res_98_);
return v_r_99_;
}
}
LEAN_EXPORT lean_object* l_M8_I(lean_object* v_x_100_, lean_object* v_x_101_){
_start:
{
switch(lean_obj_tag(v_x_100_))
{
case 0:
{
lean_object* v_a_102_; lean_object* v___x_103_; lean_object* v___x_104_; 
v_a_102_ = lean_ctor_get(v_x_100_, 0);
v___x_103_ = lean_unsigned_to_nat(256u);
v___x_104_ = lean_nat_mod(v_a_102_, v___x_103_);
return v___x_104_;
}
case 1:
{
lean_object* v_a_105_; 
v_a_105_ = lean_ctor_get(v_x_100_, 0);
lean_inc(v_a_105_);
return v_a_105_;
}
case 2:
{
if (lean_obj_tag(v_x_101_) == 1)
{
lean_object* v_tail_106_; 
v_tail_106_ = lean_ctor_get(v_x_101_, 1);
if (lean_obj_tag(v_tail_106_) == 1)
{
lean_object* v_tail_107_; 
v_tail_107_ = lean_ctor_get(v_tail_106_, 1);
if (lean_obj_tag(v_tail_107_) == 0)
{
lean_object* v_head_108_; lean_object* v_head_109_; lean_object* v___x_110_; lean_object* v___x_111_; lean_object* v___x_112_; 
v_head_108_ = lean_ctor_get(v_x_101_, 0);
v_head_109_ = lean_ctor_get(v_tail_106_, 0);
v___x_110_ = lean_nat_add(v_head_108_, v_head_109_);
v___x_111_ = lean_unsigned_to_nat(256u);
v___x_112_ = lean_nat_mod(v___x_110_, v___x_111_);
lean_dec(v___x_110_);
return v___x_112_;
}
else
{
lean_object* v___x_113_; 
v___x_113_ = lean_unsigned_to_nat(0u);
return v___x_113_;
}
}
else
{
lean_object* v___x_114_; 
v___x_114_ = lean_unsigned_to_nat(0u);
return v___x_114_;
}
}
else
{
lean_object* v___x_115_; 
v___x_115_ = lean_unsigned_to_nat(0u);
return v___x_115_;
}
}
case 3:
{
if (lean_obj_tag(v_x_101_) == 1)
{
lean_object* v_tail_116_; 
v_tail_116_ = lean_ctor_get(v_x_101_, 1);
if (lean_obj_tag(v_tail_116_) == 1)
{
lean_object* v_tail_117_; 
v_tail_117_ = lean_ctor_get(v_tail_116_, 1);
if (lean_obj_tag(v_tail_117_) == 0)
{
lean_object* v_head_118_; lean_object* v_head_119_; lean_object* v___x_120_; lean_object* v___x_121_; lean_object* v___x_122_; 
v_head_118_ = lean_ctor_get(v_x_101_, 0);
v_head_119_ = lean_ctor_get(v_tail_116_, 0);
v___x_120_ = lean_nat_mul(v_head_118_, v_head_119_);
v___x_121_ = lean_unsigned_to_nat(256u);
v___x_122_ = lean_nat_mod(v___x_120_, v___x_121_);
lean_dec(v___x_120_);
return v___x_122_;
}
else
{
lean_object* v___x_123_; 
v___x_123_ = lean_unsigned_to_nat(0u);
return v___x_123_;
}
}
else
{
lean_object* v___x_124_; 
v___x_124_ = lean_unsigned_to_nat(0u);
return v___x_124_;
}
}
else
{
lean_object* v___x_125_; 
v___x_125_ = lean_unsigned_to_nat(0u);
return v___x_125_;
}
}
case 4:
{
if (lean_obj_tag(v_x_101_) == 1)
{
lean_object* v_tail_126_; 
v_tail_126_ = lean_ctor_get(v_x_101_, 1);
if (lean_obj_tag(v_tail_126_) == 1)
{
lean_object* v_tail_127_; 
v_tail_127_ = lean_ctor_get(v_tail_126_, 1);
if (lean_obj_tag(v_tail_127_) == 0)
{
lean_object* v_head_128_; lean_object* v_head_129_; uint8_t v___x_130_; 
v_head_128_ = lean_ctor_get(v_x_101_, 0);
v_head_129_ = lean_ctor_get(v_tail_126_, 0);
v___x_130_ = lean_nat_dec_lt(v_head_128_, v_head_129_);
if (v___x_130_ == 0)
{
lean_object* v___x_131_; 
v___x_131_ = lean_unsigned_to_nat(0u);
return v___x_131_;
}
else
{
lean_object* v___x_132_; 
v___x_132_ = lean_unsigned_to_nat(1u);
return v___x_132_;
}
}
else
{
lean_object* v___x_133_; 
v___x_133_ = lean_unsigned_to_nat(0u);
return v___x_133_;
}
}
else
{
lean_object* v___x_134_; 
v___x_134_ = lean_unsigned_to_nat(0u);
return v___x_134_;
}
}
else
{
lean_object* v___x_135_; 
v___x_135_ = lean_unsigned_to_nat(0u);
return v___x_135_;
}
}
default: 
{
if (lean_obj_tag(v_x_101_) == 1)
{
lean_object* v_tail_136_; 
v_tail_136_ = lean_ctor_get(v_x_101_, 1);
if (lean_obj_tag(v_tail_136_) == 1)
{
lean_object* v_tail_137_; 
v_tail_137_ = lean_ctor_get(v_tail_136_, 1);
if (lean_obj_tag(v_tail_137_) == 1)
{
lean_object* v_tail_138_; 
v_tail_138_ = lean_ctor_get(v_tail_137_, 1);
if (lean_obj_tag(v_tail_138_) == 0)
{
lean_object* v_head_139_; lean_object* v_head_140_; lean_object* v_head_141_; lean_object* v___x_142_; uint8_t v___x_143_; 
v_head_139_ = lean_ctor_get(v_x_101_, 0);
v_head_140_ = lean_ctor_get(v_tail_136_, 0);
v_head_141_ = lean_ctor_get(v_tail_137_, 0);
v___x_142_ = lean_unsigned_to_nat(0u);
v___x_143_ = lean_nat_dec_eq(v_head_139_, v___x_142_);
if (v___x_143_ == 0)
{
lean_inc(v_head_140_);
return v_head_140_;
}
else
{
lean_inc(v_head_141_);
return v_head_141_;
}
}
else
{
lean_object* v___x_144_; 
v___x_144_ = lean_unsigned_to_nat(0u);
return v___x_144_;
}
}
else
{
lean_object* v___x_145_; 
v___x_145_ = lean_unsigned_to_nat(0u);
return v___x_145_;
}
}
else
{
lean_object* v___x_146_; 
v___x_146_ = lean_unsigned_to_nat(0u);
return v___x_146_;
}
}
else
{
lean_object* v___x_147_; 
v___x_147_ = lean_unsigned_to_nat(0u);
return v___x_147_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_M8_I___boxed(lean_object* v_x_148_, lean_object* v_x_149_){
_start:
{
lean_object* v_res_150_; 
v_res_150_ = l_M8_I(v_x_148_, v_x_149_);
lean_dec(v_x_149_);
lean_dec(v_x_148_);
return v_res_150_;
}
}
LEAN_EXPORT lean_object* l_M8_tv(lean_object* v_i_153_){
_start:
{
lean_object* v___x_154_; 
v___x_154_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_154_, 0, v_i_153_);
return v___x_154_;
}
}
LEAN_EXPORT lean_object* l_M8_tlit(lean_object* v_n_155_){
_start:
{
lean_object* v___x_156_; lean_object* v___x_157_; lean_object* v___x_158_; 
v___x_156_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_156_, 0, v_n_155_);
v___x_157_ = lean_box(0);
v___x_158_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_158_, 0, v___x_156_);
lean_ctor_set(v___x_158_, 1, v___x_157_);
return v___x_158_;
}
}
LEAN_EXPORT lean_object* l_M8_traw(lean_object* v_n_159_){
_start:
{
lean_object* v___x_160_; lean_object* v___x_161_; lean_object* v___x_162_; 
v___x_160_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_160_, 0, v_n_159_);
v___x_161_ = lean_box(0);
v___x_162_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_162_, 0, v___x_160_);
lean_ctor_set(v___x_162_, 1, v___x_161_);
return v___x_162_;
}
}
LEAN_EXPORT lean_object* l_M8_tadd(lean_object* v_a_163_, lean_object* v_b_164_){
_start:
{
lean_object* v___x_165_; lean_object* v___x_166_; lean_object* v___x_167_; lean_object* v___x_168_; lean_object* v___x_169_; 
v___x_165_ = lean_box(2);
v___x_166_ = lean_box(0);
v___x_167_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_167_, 0, v_b_164_);
lean_ctor_set(v___x_167_, 1, v___x_166_);
v___x_168_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_168_, 0, v_a_163_);
lean_ctor_set(v___x_168_, 1, v___x_167_);
v___x_169_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_169_, 0, v___x_165_);
lean_ctor_set(v___x_169_, 1, v___x_168_);
return v___x_169_;
}
}
LEAN_EXPORT lean_object* l_M8_tmul(lean_object* v_a_170_, lean_object* v_b_171_){
_start:
{
lean_object* v___x_172_; lean_object* v___x_173_; lean_object* v___x_174_; lean_object* v___x_175_; lean_object* v___x_176_; 
v___x_172_ = lean_box(3);
v___x_173_ = lean_box(0);
v___x_174_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_174_, 0, v_b_171_);
lean_ctor_set(v___x_174_, 1, v___x_173_);
v___x_175_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_175_, 0, v_a_170_);
lean_ctor_set(v___x_175_, 1, v___x_174_);
v___x_176_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_176_, 0, v___x_172_);
lean_ctor_set(v___x_176_, 1, v___x_175_);
return v___x_176_;
}
}
LEAN_EXPORT lean_object* l_M8_tlt(lean_object* v_a_177_, lean_object* v_b_178_){
_start:
{
lean_object* v___x_179_; lean_object* v___x_180_; lean_object* v___x_181_; lean_object* v___x_182_; lean_object* v___x_183_; 
v___x_179_ = lean_box(4);
v___x_180_ = lean_box(0);
v___x_181_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_181_, 0, v_b_178_);
lean_ctor_set(v___x_181_, 1, v___x_180_);
v___x_182_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_182_, 0, v_a_177_);
lean_ctor_set(v___x_182_, 1, v___x_181_);
v___x_183_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_183_, 0, v___x_179_);
lean_ctor_set(v___x_183_, 1, v___x_182_);
return v___x_183_;
}
}
LEAN_EXPORT lean_object* l_M8_tite(lean_object* v_c_184_, lean_object* v_a_185_, lean_object* v_b_186_){
_start:
{
lean_object* v___x_187_; lean_object* v___x_188_; lean_object* v___x_189_; lean_object* v___x_190_; lean_object* v___x_191_; lean_object* v___x_192_; 
v___x_187_ = lean_box(5);
v___x_188_ = lean_box(0);
v___x_189_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_189_, 0, v_b_186_);
lean_ctor_set(v___x_189_, 1, v___x_188_);
v___x_190_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_190_, 0, v_a_185_);
lean_ctor_set(v___x_190_, 1, v___x_189_);
v___x_191_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_191_, 0, v_c_184_);
lean_ctor_set(v___x_191_, 1, v___x_190_);
v___x_192_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_192_, 0, v___x_187_);
lean_ctor_set(v___x_192_, 1, v___x_191_);
return v___x_192_;
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_I_match__1_splitter___redArg(lean_object* v_x_193_, lean_object* v_x_194_, lean_object* v_h__1_195_, lean_object* v_h__2_196_, lean_object* v_h__3_197_, lean_object* v_h__4_198_, lean_object* v_h__5_199_, lean_object* v_h__6_200_, lean_object* v_h__7_201_, lean_object* v_h__8_202_, lean_object* v_h__9_203_, lean_object* v_h__10_204_){
_start:
{
switch(lean_obj_tag(v_x_193_))
{
case 0:
{
lean_object* v_a_205_; lean_object* v___x_206_; 
lean_dec(v_h__10_204_);
lean_dec(v_h__9_203_);
lean_dec(v_h__8_202_);
lean_dec(v_h__7_201_);
lean_dec(v_h__6_200_);
lean_dec(v_h__5_199_);
lean_dec(v_h__4_198_);
lean_dec(v_h__3_197_);
lean_dec(v_h__2_196_);
v_a_205_ = lean_ctor_get(v_x_193_, 0);
lean_inc(v_a_205_);
lean_dec_ref_known(v_x_193_, 1);
v___x_206_ = lean_apply_2(v_h__1_195_, v_a_205_, v_x_194_);
return v___x_206_;
}
case 1:
{
lean_object* v_a_207_; lean_object* v___x_208_; 
lean_dec(v_h__10_204_);
lean_dec(v_h__9_203_);
lean_dec(v_h__8_202_);
lean_dec(v_h__7_201_);
lean_dec(v_h__6_200_);
lean_dec(v_h__5_199_);
lean_dec(v_h__4_198_);
lean_dec(v_h__3_197_);
lean_dec(v_h__1_195_);
v_a_207_ = lean_ctor_get(v_x_193_, 0);
lean_inc(v_a_207_);
lean_dec_ref_known(v_x_193_, 1);
v___x_208_ = lean_apply_2(v_h__2_196_, v_a_207_, v_x_194_);
return v___x_208_;
}
case 2:
{
lean_dec(v_h__10_204_);
lean_dec(v_h__9_203_);
lean_dec(v_h__8_202_);
lean_dec(v_h__7_201_);
lean_dec(v_h__6_200_);
lean_dec(v_h__5_199_);
lean_dec(v_h__2_196_);
lean_dec(v_h__1_195_);
if (lean_obj_tag(v_x_194_) == 1)
{
lean_object* v_tail_209_; 
v_tail_209_ = lean_ctor_get(v_x_194_, 1);
if (lean_obj_tag(v_tail_209_) == 1)
{
lean_object* v_tail_210_; 
v_tail_210_ = lean_ctor_get(v_tail_209_, 1);
if (lean_obj_tag(v_tail_210_) == 0)
{
lean_object* v_head_211_; lean_object* v_head_212_; lean_object* v___x_213_; 
lean_inc_ref(v_tail_209_);
lean_dec(v_h__4_198_);
v_head_211_ = lean_ctor_get(v_x_194_, 0);
lean_inc(v_head_211_);
lean_dec_ref_known(v_x_194_, 2);
v_head_212_ = lean_ctor_get(v_tail_209_, 0);
lean_inc(v_head_212_);
lean_dec_ref_known(v_tail_209_, 2);
v___x_213_ = lean_apply_2(v_h__3_197_, v_head_211_, v_head_212_);
return v___x_213_;
}
else
{
lean_object* v___x_214_; 
lean_dec(v_h__3_197_);
v___x_214_ = lean_apply_2(v_h__4_198_, v_x_194_, lean_box(0));
return v___x_214_;
}
}
else
{
lean_object* v___x_215_; 
lean_dec(v_h__3_197_);
v___x_215_ = lean_apply_2(v_h__4_198_, v_x_194_, lean_box(0));
return v___x_215_;
}
}
else
{
lean_object* v___x_216_; 
lean_dec(v_h__3_197_);
v___x_216_ = lean_apply_2(v_h__4_198_, v_x_194_, lean_box(0));
return v___x_216_;
}
}
case 3:
{
lean_dec(v_h__10_204_);
lean_dec(v_h__9_203_);
lean_dec(v_h__8_202_);
lean_dec(v_h__7_201_);
lean_dec(v_h__4_198_);
lean_dec(v_h__3_197_);
lean_dec(v_h__2_196_);
lean_dec(v_h__1_195_);
if (lean_obj_tag(v_x_194_) == 1)
{
lean_object* v_tail_217_; 
v_tail_217_ = lean_ctor_get(v_x_194_, 1);
if (lean_obj_tag(v_tail_217_) == 1)
{
lean_object* v_tail_218_; 
v_tail_218_ = lean_ctor_get(v_tail_217_, 1);
if (lean_obj_tag(v_tail_218_) == 0)
{
lean_object* v_head_219_; lean_object* v_head_220_; lean_object* v___x_221_; 
lean_inc_ref(v_tail_217_);
lean_dec(v_h__6_200_);
v_head_219_ = lean_ctor_get(v_x_194_, 0);
lean_inc(v_head_219_);
lean_dec_ref_known(v_x_194_, 2);
v_head_220_ = lean_ctor_get(v_tail_217_, 0);
lean_inc(v_head_220_);
lean_dec_ref_known(v_tail_217_, 2);
v___x_221_ = lean_apply_2(v_h__5_199_, v_head_219_, v_head_220_);
return v___x_221_;
}
else
{
lean_object* v___x_222_; 
lean_dec(v_h__5_199_);
v___x_222_ = lean_apply_2(v_h__6_200_, v_x_194_, lean_box(0));
return v___x_222_;
}
}
else
{
lean_object* v___x_223_; 
lean_dec(v_h__5_199_);
v___x_223_ = lean_apply_2(v_h__6_200_, v_x_194_, lean_box(0));
return v___x_223_;
}
}
else
{
lean_object* v___x_224_; 
lean_dec(v_h__5_199_);
v___x_224_ = lean_apply_2(v_h__6_200_, v_x_194_, lean_box(0));
return v___x_224_;
}
}
case 4:
{
lean_dec(v_h__10_204_);
lean_dec(v_h__9_203_);
lean_dec(v_h__6_200_);
lean_dec(v_h__5_199_);
lean_dec(v_h__4_198_);
lean_dec(v_h__3_197_);
lean_dec(v_h__2_196_);
lean_dec(v_h__1_195_);
if (lean_obj_tag(v_x_194_) == 1)
{
lean_object* v_tail_225_; 
v_tail_225_ = lean_ctor_get(v_x_194_, 1);
if (lean_obj_tag(v_tail_225_) == 1)
{
lean_object* v_tail_226_; 
v_tail_226_ = lean_ctor_get(v_tail_225_, 1);
if (lean_obj_tag(v_tail_226_) == 0)
{
lean_object* v_head_227_; lean_object* v_head_228_; lean_object* v___x_229_; 
lean_inc_ref(v_tail_225_);
lean_dec(v_h__8_202_);
v_head_227_ = lean_ctor_get(v_x_194_, 0);
lean_inc(v_head_227_);
lean_dec_ref_known(v_x_194_, 2);
v_head_228_ = lean_ctor_get(v_tail_225_, 0);
lean_inc(v_head_228_);
lean_dec_ref_known(v_tail_225_, 2);
v___x_229_ = lean_apply_2(v_h__7_201_, v_head_227_, v_head_228_);
return v___x_229_;
}
else
{
lean_object* v___x_230_; 
lean_dec(v_h__7_201_);
v___x_230_ = lean_apply_2(v_h__8_202_, v_x_194_, lean_box(0));
return v___x_230_;
}
}
else
{
lean_object* v___x_231_; 
lean_dec(v_h__7_201_);
v___x_231_ = lean_apply_2(v_h__8_202_, v_x_194_, lean_box(0));
return v___x_231_;
}
}
else
{
lean_object* v___x_232_; 
lean_dec(v_h__7_201_);
v___x_232_ = lean_apply_2(v_h__8_202_, v_x_194_, lean_box(0));
return v___x_232_;
}
}
default: 
{
lean_dec(v_h__8_202_);
lean_dec(v_h__7_201_);
lean_dec(v_h__6_200_);
lean_dec(v_h__5_199_);
lean_dec(v_h__4_198_);
lean_dec(v_h__3_197_);
lean_dec(v_h__2_196_);
lean_dec(v_h__1_195_);
if (lean_obj_tag(v_x_194_) == 1)
{
lean_object* v_tail_233_; 
v_tail_233_ = lean_ctor_get(v_x_194_, 1);
if (lean_obj_tag(v_tail_233_) == 1)
{
lean_object* v_tail_234_; 
v_tail_234_ = lean_ctor_get(v_tail_233_, 1);
if (lean_obj_tag(v_tail_234_) == 1)
{
lean_object* v_tail_235_; 
v_tail_235_ = lean_ctor_get(v_tail_234_, 1);
if (lean_obj_tag(v_tail_235_) == 0)
{
lean_object* v_head_236_; lean_object* v_head_237_; lean_object* v_head_238_; lean_object* v___x_239_; 
lean_inc_ref(v_tail_234_);
lean_inc_ref(v_tail_233_);
lean_dec(v_h__10_204_);
v_head_236_ = lean_ctor_get(v_x_194_, 0);
lean_inc(v_head_236_);
lean_dec_ref_known(v_x_194_, 2);
v_head_237_ = lean_ctor_get(v_tail_233_, 0);
lean_inc(v_head_237_);
lean_dec_ref_known(v_tail_233_, 2);
v_head_238_ = lean_ctor_get(v_tail_234_, 0);
lean_inc(v_head_238_);
lean_dec_ref_known(v_tail_234_, 2);
v___x_239_ = lean_apply_3(v_h__9_203_, v_head_236_, v_head_237_, v_head_238_);
return v___x_239_;
}
else
{
lean_object* v___x_240_; 
lean_dec(v_h__9_203_);
v___x_240_ = lean_apply_2(v_h__10_204_, v_x_194_, lean_box(0));
return v___x_240_;
}
}
else
{
lean_object* v___x_241_; 
lean_dec(v_h__9_203_);
v___x_241_ = lean_apply_2(v_h__10_204_, v_x_194_, lean_box(0));
return v___x_241_;
}
}
else
{
lean_object* v___x_242_; 
lean_dec(v_h__9_203_);
v___x_242_ = lean_apply_2(v_h__10_204_, v_x_194_, lean_box(0));
return v___x_242_;
}
}
else
{
lean_object* v___x_243_; 
lean_dec(v_h__9_203_);
v___x_243_ = lean_apply_2(v_h__10_204_, v_x_194_, lean_box(0));
return v___x_243_;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_I_match__1_splitter(lean_object* v_motive_244_, lean_object* v_x_245_, lean_object* v_x_246_, lean_object* v_h__1_247_, lean_object* v_h__2_248_, lean_object* v_h__3_249_, lean_object* v_h__4_250_, lean_object* v_h__5_251_, lean_object* v_h__6_252_, lean_object* v_h__7_253_, lean_object* v_h__8_254_, lean_object* v_h__9_255_, lean_object* v_h__10_256_){
_start:
{
switch(lean_obj_tag(v_x_245_))
{
case 0:
{
lean_object* v_a_257_; lean_object* v___x_258_; 
lean_dec(v_h__10_256_);
lean_dec(v_h__9_255_);
lean_dec(v_h__8_254_);
lean_dec(v_h__7_253_);
lean_dec(v_h__6_252_);
lean_dec(v_h__5_251_);
lean_dec(v_h__4_250_);
lean_dec(v_h__3_249_);
lean_dec(v_h__2_248_);
v_a_257_ = lean_ctor_get(v_x_245_, 0);
lean_inc(v_a_257_);
lean_dec_ref_known(v_x_245_, 1);
v___x_258_ = lean_apply_2(v_h__1_247_, v_a_257_, v_x_246_);
return v___x_258_;
}
case 1:
{
lean_object* v_a_259_; lean_object* v___x_260_; 
lean_dec(v_h__10_256_);
lean_dec(v_h__9_255_);
lean_dec(v_h__8_254_);
lean_dec(v_h__7_253_);
lean_dec(v_h__6_252_);
lean_dec(v_h__5_251_);
lean_dec(v_h__4_250_);
lean_dec(v_h__3_249_);
lean_dec(v_h__1_247_);
v_a_259_ = lean_ctor_get(v_x_245_, 0);
lean_inc(v_a_259_);
lean_dec_ref_known(v_x_245_, 1);
v___x_260_ = lean_apply_2(v_h__2_248_, v_a_259_, v_x_246_);
return v___x_260_;
}
case 2:
{
lean_dec(v_h__10_256_);
lean_dec(v_h__9_255_);
lean_dec(v_h__8_254_);
lean_dec(v_h__7_253_);
lean_dec(v_h__6_252_);
lean_dec(v_h__5_251_);
lean_dec(v_h__2_248_);
lean_dec(v_h__1_247_);
if (lean_obj_tag(v_x_246_) == 1)
{
lean_object* v_tail_261_; 
v_tail_261_ = lean_ctor_get(v_x_246_, 1);
if (lean_obj_tag(v_tail_261_) == 1)
{
lean_object* v_tail_262_; 
v_tail_262_ = lean_ctor_get(v_tail_261_, 1);
if (lean_obj_tag(v_tail_262_) == 0)
{
lean_object* v_head_263_; lean_object* v_head_264_; lean_object* v___x_265_; 
lean_inc_ref(v_tail_261_);
lean_dec(v_h__4_250_);
v_head_263_ = lean_ctor_get(v_x_246_, 0);
lean_inc(v_head_263_);
lean_dec_ref_known(v_x_246_, 2);
v_head_264_ = lean_ctor_get(v_tail_261_, 0);
lean_inc(v_head_264_);
lean_dec_ref_known(v_tail_261_, 2);
v___x_265_ = lean_apply_2(v_h__3_249_, v_head_263_, v_head_264_);
return v___x_265_;
}
else
{
lean_object* v___x_266_; 
lean_dec(v_h__3_249_);
v___x_266_ = lean_apply_2(v_h__4_250_, v_x_246_, lean_box(0));
return v___x_266_;
}
}
else
{
lean_object* v___x_267_; 
lean_dec(v_h__3_249_);
v___x_267_ = lean_apply_2(v_h__4_250_, v_x_246_, lean_box(0));
return v___x_267_;
}
}
else
{
lean_object* v___x_268_; 
lean_dec(v_h__3_249_);
v___x_268_ = lean_apply_2(v_h__4_250_, v_x_246_, lean_box(0));
return v___x_268_;
}
}
case 3:
{
lean_dec(v_h__10_256_);
lean_dec(v_h__9_255_);
lean_dec(v_h__8_254_);
lean_dec(v_h__7_253_);
lean_dec(v_h__4_250_);
lean_dec(v_h__3_249_);
lean_dec(v_h__2_248_);
lean_dec(v_h__1_247_);
if (lean_obj_tag(v_x_246_) == 1)
{
lean_object* v_tail_269_; 
v_tail_269_ = lean_ctor_get(v_x_246_, 1);
if (lean_obj_tag(v_tail_269_) == 1)
{
lean_object* v_tail_270_; 
v_tail_270_ = lean_ctor_get(v_tail_269_, 1);
if (lean_obj_tag(v_tail_270_) == 0)
{
lean_object* v_head_271_; lean_object* v_head_272_; lean_object* v___x_273_; 
lean_inc_ref(v_tail_269_);
lean_dec(v_h__6_252_);
v_head_271_ = lean_ctor_get(v_x_246_, 0);
lean_inc(v_head_271_);
lean_dec_ref_known(v_x_246_, 2);
v_head_272_ = lean_ctor_get(v_tail_269_, 0);
lean_inc(v_head_272_);
lean_dec_ref_known(v_tail_269_, 2);
v___x_273_ = lean_apply_2(v_h__5_251_, v_head_271_, v_head_272_);
return v___x_273_;
}
else
{
lean_object* v___x_274_; 
lean_dec(v_h__5_251_);
v___x_274_ = lean_apply_2(v_h__6_252_, v_x_246_, lean_box(0));
return v___x_274_;
}
}
else
{
lean_object* v___x_275_; 
lean_dec(v_h__5_251_);
v___x_275_ = lean_apply_2(v_h__6_252_, v_x_246_, lean_box(0));
return v___x_275_;
}
}
else
{
lean_object* v___x_276_; 
lean_dec(v_h__5_251_);
v___x_276_ = lean_apply_2(v_h__6_252_, v_x_246_, lean_box(0));
return v___x_276_;
}
}
case 4:
{
lean_dec(v_h__10_256_);
lean_dec(v_h__9_255_);
lean_dec(v_h__6_252_);
lean_dec(v_h__5_251_);
lean_dec(v_h__4_250_);
lean_dec(v_h__3_249_);
lean_dec(v_h__2_248_);
lean_dec(v_h__1_247_);
if (lean_obj_tag(v_x_246_) == 1)
{
lean_object* v_tail_277_; 
v_tail_277_ = lean_ctor_get(v_x_246_, 1);
if (lean_obj_tag(v_tail_277_) == 1)
{
lean_object* v_tail_278_; 
v_tail_278_ = lean_ctor_get(v_tail_277_, 1);
if (lean_obj_tag(v_tail_278_) == 0)
{
lean_object* v_head_279_; lean_object* v_head_280_; lean_object* v___x_281_; 
lean_inc_ref(v_tail_277_);
lean_dec(v_h__8_254_);
v_head_279_ = lean_ctor_get(v_x_246_, 0);
lean_inc(v_head_279_);
lean_dec_ref_known(v_x_246_, 2);
v_head_280_ = lean_ctor_get(v_tail_277_, 0);
lean_inc(v_head_280_);
lean_dec_ref_known(v_tail_277_, 2);
v___x_281_ = lean_apply_2(v_h__7_253_, v_head_279_, v_head_280_);
return v___x_281_;
}
else
{
lean_object* v___x_282_; 
lean_dec(v_h__7_253_);
v___x_282_ = lean_apply_2(v_h__8_254_, v_x_246_, lean_box(0));
return v___x_282_;
}
}
else
{
lean_object* v___x_283_; 
lean_dec(v_h__7_253_);
v___x_283_ = lean_apply_2(v_h__8_254_, v_x_246_, lean_box(0));
return v___x_283_;
}
}
else
{
lean_object* v___x_284_; 
lean_dec(v_h__7_253_);
v___x_284_ = lean_apply_2(v_h__8_254_, v_x_246_, lean_box(0));
return v___x_284_;
}
}
default: 
{
lean_dec(v_h__8_254_);
lean_dec(v_h__7_253_);
lean_dec(v_h__6_252_);
lean_dec(v_h__5_251_);
lean_dec(v_h__4_250_);
lean_dec(v_h__3_249_);
lean_dec(v_h__2_248_);
lean_dec(v_h__1_247_);
if (lean_obj_tag(v_x_246_) == 1)
{
lean_object* v_tail_285_; 
v_tail_285_ = lean_ctor_get(v_x_246_, 1);
if (lean_obj_tag(v_tail_285_) == 1)
{
lean_object* v_tail_286_; 
v_tail_286_ = lean_ctor_get(v_tail_285_, 1);
if (lean_obj_tag(v_tail_286_) == 1)
{
lean_object* v_tail_287_; 
v_tail_287_ = lean_ctor_get(v_tail_286_, 1);
if (lean_obj_tag(v_tail_287_) == 0)
{
lean_object* v_head_288_; lean_object* v_head_289_; lean_object* v_head_290_; lean_object* v___x_291_; 
lean_inc_ref(v_tail_286_);
lean_inc_ref(v_tail_285_);
lean_dec(v_h__10_256_);
v_head_288_ = lean_ctor_get(v_x_246_, 0);
lean_inc(v_head_288_);
lean_dec_ref_known(v_x_246_, 2);
v_head_289_ = lean_ctor_get(v_tail_285_, 0);
lean_inc(v_head_289_);
lean_dec_ref_known(v_tail_285_, 2);
v_head_290_ = lean_ctor_get(v_tail_286_, 0);
lean_inc(v_head_290_);
lean_dec_ref_known(v_tail_286_, 2);
v___x_291_ = lean_apply_3(v_h__9_255_, v_head_288_, v_head_289_, v_head_290_);
return v___x_291_;
}
else
{
lean_object* v___x_292_; 
lean_dec(v_h__9_255_);
v___x_292_ = lean_apply_2(v_h__10_256_, v_x_246_, lean_box(0));
return v___x_292_;
}
}
else
{
lean_object* v___x_293_; 
lean_dec(v_h__9_255_);
v___x_293_ = lean_apply_2(v_h__10_256_, v_x_246_, lean_box(0));
return v___x_293_;
}
}
else
{
lean_object* v___x_294_; 
lean_dec(v_h__9_255_);
v___x_294_ = lean_apply_2(v_h__10_256_, v_x_246_, lean_box(0));
return v___x_294_;
}
}
else
{
lean_object* v___x_295_; 
lean_dec(v_h__9_255_);
v___x_295_ = lean_apply_2(v_h__10_256_, v_x_246_, lean_box(0));
return v___x_295_;
}
}
}
}
}
LEAN_EXPORT uint8_t l_M8_isByte(lean_object* v_x_296_){
_start:
{
if (lean_obj_tag(v_x_296_) == 1)
{
lean_object* v_a_297_; 
v_a_297_ = lean_ctor_get(v_x_296_, 0);
switch(lean_obj_tag(v_a_297_))
{
case 0:
{
uint8_t v___x_298_; 
v___x_298_ = 1;
return v___x_298_;
}
case 1:
{
lean_object* v_a_299_; lean_object* v___x_300_; uint8_t v___x_301_; 
v_a_299_ = lean_ctor_get(v_a_297_, 0);
v___x_300_ = lean_unsigned_to_nat(256u);
v___x_301_ = lean_nat_dec_lt(v_a_299_, v___x_300_);
return v___x_301_;
}
case 2:
{
uint8_t v___x_302_; 
v___x_302_ = 1;
return v___x_302_;
}
case 3:
{
uint8_t v___x_303_; 
v___x_303_ = 1;
return v___x_303_;
}
case 4:
{
uint8_t v___x_304_; 
v___x_304_ = 1;
return v___x_304_;
}
default: 
{
uint8_t v___x_305_; 
v___x_305_ = 0;
return v___x_305_;
}
}
}
else
{
uint8_t v___x_306_; 
v___x_306_ = 0;
return v___x_306_;
}
}
}
LEAN_EXPORT lean_object* l_M8_isByte___boxed(lean_object* v_x_307_){
_start:
{
uint8_t v_res_308_; lean_object* v_r_309_; 
v_res_308_ = l_M8_isByte(v_x_307_);
lean_dec_ref(v_x_307_);
v_r_309_ = lean_box(v_res_308_);
return v_r_309_;
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_isByte_match__1_splitter___redArg(lean_object* v_x_310_, lean_object* v_h__1_311_, lean_object* v_h__2_312_, lean_object* v_h__3_313_, lean_object* v_h__4_314_, lean_object* v_h__5_315_, lean_object* v_h__6_316_){
_start:
{
if (lean_obj_tag(v_x_310_) == 1)
{
lean_object* v_a_317_; 
v_a_317_ = lean_ctor_get(v_x_310_, 0);
switch(lean_obj_tag(v_a_317_))
{
case 0:
{
lean_object* v_a_318_; lean_object* v_a_319_; lean_object* v___x_320_; 
lean_inc_ref(v_a_317_);
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
v_a_318_ = lean_ctor_get(v_x_310_, 1);
lean_inc(v_a_318_);
lean_dec_ref_known(v_x_310_, 2);
v_a_319_ = lean_ctor_get(v_a_317_, 0);
lean_inc(v_a_319_);
lean_dec_ref_known(v_a_317_, 1);
v___x_320_ = lean_apply_2(v_h__1_311_, v_a_319_, v_a_318_);
return v___x_320_;
}
case 1:
{
lean_object* v_a_321_; lean_object* v_a_322_; lean_object* v___x_323_; 
lean_inc_ref(v_a_317_);
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__1_311_);
v_a_321_ = lean_ctor_get(v_x_310_, 1);
lean_inc(v_a_321_);
lean_dec_ref_known(v_x_310_, 2);
v_a_322_ = lean_ctor_get(v_a_317_, 0);
lean_inc(v_a_322_);
lean_dec_ref_known(v_a_317_, 1);
v___x_323_ = lean_apply_2(v_h__2_312_, v_a_322_, v_a_321_);
return v___x_323_;
}
case 2:
{
lean_object* v_a_324_; lean_object* v___x_325_; 
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
v_a_324_ = lean_ctor_get(v_x_310_, 1);
lean_inc(v_a_324_);
lean_dec_ref_known(v_x_310_, 2);
v___x_325_ = lean_apply_1(v_h__3_313_, v_a_324_);
return v___x_325_;
}
case 3:
{
lean_object* v_a_326_; lean_object* v___x_327_; 
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
v_a_326_ = lean_ctor_get(v_x_310_, 1);
lean_inc(v_a_326_);
lean_dec_ref_known(v_x_310_, 2);
v___x_327_ = lean_apply_1(v_h__4_314_, v_a_326_);
return v___x_327_;
}
case 4:
{
lean_object* v_a_328_; lean_object* v___x_329_; 
lean_dec(v_h__6_316_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
v_a_328_ = lean_ctor_get(v_x_310_, 1);
lean_inc(v_a_328_);
lean_dec_ref_known(v_x_310_, 2);
v___x_329_ = lean_apply_1(v_h__5_315_, v_a_328_);
return v___x_329_;
}
default: 
{
lean_object* v___x_330_; 
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
v___x_330_ = lean_apply_6(v_h__6_316_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_330_;
}
}
}
else
{
lean_object* v___x_331_; 
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
v___x_331_ = lean_apply_6(v_h__6_316_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_331_;
}
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_isByte_match__1_splitter(lean_object* v_motive_332_, lean_object* v_x_333_, lean_object* v_h__1_334_, lean_object* v_h__2_335_, lean_object* v_h__3_336_, lean_object* v_h__4_337_, lean_object* v_h__5_338_, lean_object* v_h__6_339_){
_start:
{
if (lean_obj_tag(v_x_333_) == 1)
{
lean_object* v_a_340_; 
v_a_340_ = lean_ctor_get(v_x_333_, 0);
switch(lean_obj_tag(v_a_340_))
{
case 0:
{
lean_object* v_a_341_; lean_object* v_a_342_; lean_object* v___x_343_; 
lean_inc_ref(v_a_340_);
lean_dec(v_h__6_339_);
lean_dec(v_h__5_338_);
lean_dec(v_h__4_337_);
lean_dec(v_h__3_336_);
lean_dec(v_h__2_335_);
v_a_341_ = lean_ctor_get(v_x_333_, 1);
lean_inc(v_a_341_);
lean_dec_ref_known(v_x_333_, 2);
v_a_342_ = lean_ctor_get(v_a_340_, 0);
lean_inc(v_a_342_);
lean_dec_ref_known(v_a_340_, 1);
v___x_343_ = lean_apply_2(v_h__1_334_, v_a_342_, v_a_341_);
return v___x_343_;
}
case 1:
{
lean_object* v_a_344_; lean_object* v_a_345_; lean_object* v___x_346_; 
lean_inc_ref(v_a_340_);
lean_dec(v_h__6_339_);
lean_dec(v_h__5_338_);
lean_dec(v_h__4_337_);
lean_dec(v_h__3_336_);
lean_dec(v_h__1_334_);
v_a_344_ = lean_ctor_get(v_x_333_, 1);
lean_inc(v_a_344_);
lean_dec_ref_known(v_x_333_, 2);
v_a_345_ = lean_ctor_get(v_a_340_, 0);
lean_inc(v_a_345_);
lean_dec_ref_known(v_a_340_, 1);
v___x_346_ = lean_apply_2(v_h__2_335_, v_a_345_, v_a_344_);
return v___x_346_;
}
case 2:
{
lean_object* v_a_347_; lean_object* v___x_348_; 
lean_dec(v_h__6_339_);
lean_dec(v_h__5_338_);
lean_dec(v_h__4_337_);
lean_dec(v_h__2_335_);
lean_dec(v_h__1_334_);
v_a_347_ = lean_ctor_get(v_x_333_, 1);
lean_inc(v_a_347_);
lean_dec_ref_known(v_x_333_, 2);
v___x_348_ = lean_apply_1(v_h__3_336_, v_a_347_);
return v___x_348_;
}
case 3:
{
lean_object* v_a_349_; lean_object* v___x_350_; 
lean_dec(v_h__6_339_);
lean_dec(v_h__5_338_);
lean_dec(v_h__3_336_);
lean_dec(v_h__2_335_);
lean_dec(v_h__1_334_);
v_a_349_ = lean_ctor_get(v_x_333_, 1);
lean_inc(v_a_349_);
lean_dec_ref_known(v_x_333_, 2);
v___x_350_ = lean_apply_1(v_h__4_337_, v_a_349_);
return v___x_350_;
}
case 4:
{
lean_object* v_a_351_; lean_object* v___x_352_; 
lean_dec(v_h__6_339_);
lean_dec(v_h__4_337_);
lean_dec(v_h__3_336_);
lean_dec(v_h__2_335_);
lean_dec(v_h__1_334_);
v_a_351_ = lean_ctor_get(v_x_333_, 1);
lean_inc(v_a_351_);
lean_dec_ref_known(v_x_333_, 2);
v___x_352_ = lean_apply_1(v_h__5_338_, v_a_351_);
return v___x_352_;
}
default: 
{
lean_object* v___x_353_; 
lean_dec(v_h__5_338_);
lean_dec(v_h__4_337_);
lean_dec(v_h__3_336_);
lean_dec(v_h__2_335_);
lean_dec(v_h__1_334_);
v___x_353_ = lean_apply_6(v_h__6_339_, v_x_333_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_353_;
}
}
}
else
{
lean_object* v___x_354_; 
lean_dec(v_h__5_338_);
lean_dec(v_h__4_337_);
lean_dec(v_h__3_336_);
lean_dec(v_h__2_335_);
lean_dec(v_h__1_334_);
v___x_354_ = lean_apply_6(v_h__6_339_, v_x_333_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_354_;
}
}
}
LEAN_EXPORT uint8_t l_M8_eqRule___redArg___lam__0(lean_object* v_x_355_){
_start:
{
uint8_t v___x_356_; 
v___x_356_ = 1;
return v___x_356_;
}
}
LEAN_EXPORT lean_object* l_M8_eqRule___redArg___lam__0___boxed(lean_object* v_x_357_){
_start:
{
uint8_t v_res_358_; lean_object* v_r_359_; 
v_res_358_ = l_M8_eqRule___redArg___lam__0(v_x_357_);
lean_dec(v_x_357_);
v_r_359_ = lean_box(v_res_358_);
return v_r_359_;
}
}
LEAN_EXPORT lean_object* l_M8_eqRule___redArg(lean_object* v_lhs_361_, lean_object* v_rhs_362_){
_start:
{
lean_object* v___f_363_; lean_object* v___x_364_; 
v___f_363_ = ((lean_object*)(l_M8_eqRule___redArg___closed__0));
v___x_364_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_364_, 0, v_lhs_361_);
lean_ctor_set(v___x_364_, 1, v_rhs_362_);
lean_ctor_set(v___x_364_, 2, v___f_363_);
return v___x_364_;
}
}
LEAN_EXPORT lean_object* l_M8_eqRule(lean_object* v_lhs_365_, lean_object* v_rhs_366_, lean_object* v_h_367_){
_start:
{
lean_object* v___x_368_; 
v___x_368_ = l_M8_eqRule___redArg(v_lhs_365_, v_rhs_366_);
return v___x_368_;
}
}
static lean_object* _init_l_M8_addComm___closed__2(void){
_start:
{
lean_object* v___x_373_; lean_object* v___x_374_; lean_object* v___x_375_; 
v___x_373_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_374_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_375_ = l_M8_tadd(v___x_374_, v___x_373_);
return v___x_375_;
}
}
static lean_object* _init_l_M8_addComm___closed__3(void){
_start:
{
lean_object* v___x_376_; lean_object* v___x_377_; lean_object* v___x_378_; 
v___x_376_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_377_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_378_ = l_M8_tadd(v___x_377_, v___x_376_);
return v___x_378_;
}
}
static lean_object* _init_l_M8_addComm___closed__4(void){
_start:
{
lean_object* v___x_379_; lean_object* v___x_380_; lean_object* v___x_381_; 
v___x_379_ = lean_obj_once(&l_M8_addComm___closed__3, &l_M8_addComm___closed__3_once, _init_l_M8_addComm___closed__3);
v___x_380_ = lean_obj_once(&l_M8_addComm___closed__2, &l_M8_addComm___closed__2_once, _init_l_M8_addComm___closed__2);
v___x_381_ = l_M8_eqRule___redArg(v___x_380_, v___x_379_);
return v___x_381_;
}
}
static lean_object* _init_l_M8_addComm(void){
_start:
{
lean_object* v___x_382_; 
v___x_382_ = lean_obj_once(&l_M8_addComm___closed__4, &l_M8_addComm___closed__4_once, _init_l_M8_addComm___closed__4);
return v___x_382_;
}
}
static lean_object* _init_l_M8_addAssoc___closed__1(void){
_start:
{
lean_object* v___x_385_; lean_object* v___x_386_; lean_object* v___x_387_; 
v___x_385_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_386_ = lean_obj_once(&l_M8_addComm___closed__2, &l_M8_addComm___closed__2_once, _init_l_M8_addComm___closed__2);
v___x_387_ = l_M8_tadd(v___x_386_, v___x_385_);
return v___x_387_;
}
}
static lean_object* _init_l_M8_addAssoc___closed__2(void){
_start:
{
lean_object* v___x_388_; lean_object* v___x_389_; lean_object* v___x_390_; 
v___x_388_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_389_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_390_ = l_M8_tadd(v___x_389_, v___x_388_);
return v___x_390_;
}
}
static lean_object* _init_l_M8_addAssoc___closed__3(void){
_start:
{
lean_object* v___x_391_; lean_object* v___x_392_; lean_object* v___x_393_; 
v___x_391_ = lean_obj_once(&l_M8_addAssoc___closed__2, &l_M8_addAssoc___closed__2_once, _init_l_M8_addAssoc___closed__2);
v___x_392_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_393_ = l_M8_tadd(v___x_392_, v___x_391_);
return v___x_393_;
}
}
static lean_object* _init_l_M8_addAssoc___closed__4(void){
_start:
{
lean_object* v___x_394_; lean_object* v___x_395_; lean_object* v___x_396_; 
v___x_394_ = lean_obj_once(&l_M8_addAssoc___closed__3, &l_M8_addAssoc___closed__3_once, _init_l_M8_addAssoc___closed__3);
v___x_395_ = lean_obj_once(&l_M8_addAssoc___closed__1, &l_M8_addAssoc___closed__1_once, _init_l_M8_addAssoc___closed__1);
v___x_396_ = l_M8_eqRule___redArg(v___x_395_, v___x_394_);
return v___x_396_;
}
}
static lean_object* _init_l_M8_addAssoc(void){
_start:
{
lean_object* v___x_397_; 
v___x_397_ = lean_obj_once(&l_M8_addAssoc___closed__4, &l_M8_addAssoc___closed__4_once, _init_l_M8_addAssoc___closed__4);
return v___x_397_;
}
}
static lean_object* _init_l_M8_mulComm___closed__0(void){
_start:
{
lean_object* v___x_398_; lean_object* v___x_399_; lean_object* v___x_400_; 
v___x_398_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_399_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_400_ = l_M8_tmul(v___x_399_, v___x_398_);
return v___x_400_;
}
}
static lean_object* _init_l_M8_mulComm___closed__1(void){
_start:
{
lean_object* v___x_401_; lean_object* v___x_402_; lean_object* v___x_403_; 
v___x_401_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_402_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_403_ = l_M8_tmul(v___x_402_, v___x_401_);
return v___x_403_;
}
}
static lean_object* _init_l_M8_mulComm___closed__2(void){
_start:
{
lean_object* v___x_404_; lean_object* v___x_405_; lean_object* v___x_406_; 
v___x_404_ = lean_obj_once(&l_M8_mulComm___closed__1, &l_M8_mulComm___closed__1_once, _init_l_M8_mulComm___closed__1);
v___x_405_ = lean_obj_once(&l_M8_mulComm___closed__0, &l_M8_mulComm___closed__0_once, _init_l_M8_mulComm___closed__0);
v___x_406_ = l_M8_eqRule___redArg(v___x_405_, v___x_404_);
return v___x_406_;
}
}
static lean_object* _init_l_M8_mulComm(void){
_start:
{
lean_object* v___x_407_; 
v___x_407_ = lean_obj_once(&l_M8_mulComm___closed__2, &l_M8_mulComm___closed__2_once, _init_l_M8_mulComm___closed__2);
return v___x_407_;
}
}
static lean_object* _init_l_M8_mulAssoc___closed__0(void){
_start:
{
lean_object* v___x_408_; lean_object* v___x_409_; lean_object* v___x_410_; 
v___x_408_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_409_ = lean_obj_once(&l_M8_mulComm___closed__0, &l_M8_mulComm___closed__0_once, _init_l_M8_mulComm___closed__0);
v___x_410_ = l_M8_tmul(v___x_409_, v___x_408_);
return v___x_410_;
}
}
static lean_object* _init_l_M8_mulAssoc___closed__1(void){
_start:
{
lean_object* v___x_411_; lean_object* v___x_412_; lean_object* v___x_413_; 
v___x_411_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_412_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_413_ = l_M8_tmul(v___x_412_, v___x_411_);
return v___x_413_;
}
}
static lean_object* _init_l_M8_mulAssoc___closed__2(void){
_start:
{
lean_object* v___x_414_; lean_object* v___x_415_; lean_object* v___x_416_; 
v___x_414_ = lean_obj_once(&l_M8_mulAssoc___closed__1, &l_M8_mulAssoc___closed__1_once, _init_l_M8_mulAssoc___closed__1);
v___x_415_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_416_ = l_M8_tmul(v___x_415_, v___x_414_);
return v___x_416_;
}
}
static lean_object* _init_l_M8_mulAssoc___closed__3(void){
_start:
{
lean_object* v___x_417_; lean_object* v___x_418_; lean_object* v___x_419_; 
v___x_417_ = lean_obj_once(&l_M8_mulAssoc___closed__2, &l_M8_mulAssoc___closed__2_once, _init_l_M8_mulAssoc___closed__2);
v___x_418_ = lean_obj_once(&l_M8_mulAssoc___closed__0, &l_M8_mulAssoc___closed__0_once, _init_l_M8_mulAssoc___closed__0);
v___x_419_ = l_M8_eqRule___redArg(v___x_418_, v___x_417_);
return v___x_419_;
}
}
static lean_object* _init_l_M8_mulAssoc(void){
_start:
{
lean_object* v___x_420_; 
v___x_420_ = lean_obj_once(&l_M8_mulAssoc___closed__3, &l_M8_mulAssoc___closed__3_once, _init_l_M8_mulAssoc___closed__3);
return v___x_420_;
}
}
static lean_object* _init_l_M8_distrib___closed__0(void){
_start:
{
lean_object* v___x_421_; lean_object* v___x_422_; lean_object* v___x_423_; 
v___x_421_ = lean_obj_once(&l_M8_addAssoc___closed__2, &l_M8_addAssoc___closed__2_once, _init_l_M8_addAssoc___closed__2);
v___x_422_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_423_ = l_M8_tmul(v___x_422_, v___x_421_);
return v___x_423_;
}
}
static lean_object* _init_l_M8_distrib___closed__1(void){
_start:
{
lean_object* v___x_424_; lean_object* v___x_425_; lean_object* v___x_426_; 
v___x_424_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_425_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_426_ = l_M8_tmul(v___x_425_, v___x_424_);
return v___x_426_;
}
}
static lean_object* _init_l_M8_distrib___closed__2(void){
_start:
{
lean_object* v___x_427_; lean_object* v___x_428_; lean_object* v___x_429_; 
v___x_427_ = lean_obj_once(&l_M8_distrib___closed__1, &l_M8_distrib___closed__1_once, _init_l_M8_distrib___closed__1);
v___x_428_ = lean_obj_once(&l_M8_mulComm___closed__0, &l_M8_mulComm___closed__0_once, _init_l_M8_mulComm___closed__0);
v___x_429_ = l_M8_tadd(v___x_428_, v___x_427_);
return v___x_429_;
}
}
static lean_object* _init_l_M8_distrib___closed__3(void){
_start:
{
lean_object* v___x_430_; lean_object* v___x_431_; lean_object* v___x_432_; 
v___x_430_ = lean_obj_once(&l_M8_distrib___closed__2, &l_M8_distrib___closed__2_once, _init_l_M8_distrib___closed__2);
v___x_431_ = lean_obj_once(&l_M8_distrib___closed__0, &l_M8_distrib___closed__0_once, _init_l_M8_distrib___closed__0);
v___x_432_ = l_M8_eqRule___redArg(v___x_431_, v___x_430_);
return v___x_432_;
}
}
static lean_object* _init_l_M8_distrib(void){
_start:
{
lean_object* v___x_433_; 
v___x_433_ = lean_obj_once(&l_M8_distrib___closed__3, &l_M8_distrib___closed__3_once, _init_l_M8_distrib___closed__3);
return v___x_433_;
}
}
static lean_object* _init_l_M8_mulZero___closed__0(void){
_start:
{
lean_object* v___x_434_; lean_object* v___x_435_; 
v___x_434_ = lean_unsigned_to_nat(0u);
v___x_435_ = l_M8_tlit(v___x_434_);
return v___x_435_;
}
}
static lean_object* _init_l_M8_mulZero___closed__1(void){
_start:
{
lean_object* v___x_436_; lean_object* v___x_437_; lean_object* v___x_438_; 
v___x_436_ = lean_obj_once(&l_M8_mulZero___closed__0, &l_M8_mulZero___closed__0_once, _init_l_M8_mulZero___closed__0);
v___x_437_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_438_ = l_M8_tmul(v___x_437_, v___x_436_);
return v___x_438_;
}
}
static lean_object* _init_l_M8_mulZero___closed__2(void){
_start:
{
lean_object* v___x_439_; lean_object* v___x_440_; lean_object* v___x_441_; 
v___x_439_ = lean_obj_once(&l_M8_mulZero___closed__0, &l_M8_mulZero___closed__0_once, _init_l_M8_mulZero___closed__0);
v___x_440_ = lean_obj_once(&l_M8_mulZero___closed__1, &l_M8_mulZero___closed__1_once, _init_l_M8_mulZero___closed__1);
v___x_441_ = l_M8_eqRule___redArg(v___x_440_, v___x_439_);
return v___x_441_;
}
}
static lean_object* _init_l_M8_mulZero(void){
_start:
{
lean_object* v___x_442_; 
v___x_442_ = lean_obj_once(&l_M8_mulZero___closed__2, &l_M8_mulZero___closed__2_once, _init_l_M8_mulZero___closed__2);
return v___x_442_;
}
}
static lean_object* _init_l_M8_iteSame___closed__0(void){
_start:
{
lean_object* v___x_443_; lean_object* v___x_444_; lean_object* v___x_445_; 
v___x_443_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_444_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_445_ = l_M8_tite(v___x_444_, v___x_443_, v___x_443_);
return v___x_445_;
}
}
static lean_object* _init_l_M8_iteSame___closed__1(void){
_start:
{
lean_object* v___x_446_; lean_object* v___x_447_; lean_object* v___x_448_; 
v___x_446_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_447_ = lean_obj_once(&l_M8_iteSame___closed__0, &l_M8_iteSame___closed__0_once, _init_l_M8_iteSame___closed__0);
v___x_448_ = l_M8_eqRule___redArg(v___x_447_, v___x_446_);
return v___x_448_;
}
}
static lean_object* _init_l_M8_iteSame(void){
_start:
{
lean_object* v___x_449_; 
v___x_449_ = lean_obj_once(&l_M8_iteSame___closed__1, &l_M8_iteSame___closed__1_once, _init_l_M8_iteSame___closed__1);
return v___x_449_;
}
}
static lean_object* _init_l_M8_iteAddL___closed__0(void){
_start:
{
lean_object* v___x_450_; lean_object* v___x_451_; lean_object* v___x_452_; lean_object* v___x_453_; 
v___x_450_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_451_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_452_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_453_ = l_M8_tite(v___x_452_, v___x_451_, v___x_450_);
return v___x_453_;
}
}
static lean_object* _init_l_M8_iteAddL___closed__2(void){
_start:
{
lean_object* v___x_456_; lean_object* v___x_457_; lean_object* v___x_458_; 
v___x_456_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_457_ = lean_obj_once(&l_M8_iteAddL___closed__0, &l_M8_iteAddL___closed__0_once, _init_l_M8_iteAddL___closed__0);
v___x_458_ = l_M8_tadd(v___x_457_, v___x_456_);
return v___x_458_;
}
}
static lean_object* _init_l_M8_iteAddL___closed__3(void){
_start:
{
lean_object* v___x_459_; lean_object* v___x_460_; lean_object* v___x_461_; 
v___x_459_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_460_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_461_ = l_M8_tadd(v___x_460_, v___x_459_);
return v___x_461_;
}
}
static lean_object* _init_l_M8_iteAddL___closed__4(void){
_start:
{
lean_object* v___x_462_; lean_object* v___x_463_; lean_object* v___x_464_; 
v___x_462_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_463_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_464_ = l_M8_tadd(v___x_463_, v___x_462_);
return v___x_464_;
}
}
static lean_object* _init_l_M8_iteAddL___closed__5(void){
_start:
{
lean_object* v___x_465_; lean_object* v___x_466_; lean_object* v___x_467_; lean_object* v___x_468_; 
v___x_465_ = lean_obj_once(&l_M8_iteAddL___closed__4, &l_M8_iteAddL___closed__4_once, _init_l_M8_iteAddL___closed__4);
v___x_466_ = lean_obj_once(&l_M8_iteAddL___closed__3, &l_M8_iteAddL___closed__3_once, _init_l_M8_iteAddL___closed__3);
v___x_467_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_468_ = l_M8_tite(v___x_467_, v___x_466_, v___x_465_);
return v___x_468_;
}
}
static lean_object* _init_l_M8_iteAddL___closed__6(void){
_start:
{
lean_object* v___x_469_; lean_object* v___x_470_; lean_object* v___x_471_; 
v___x_469_ = lean_obj_once(&l_M8_iteAddL___closed__5, &l_M8_iteAddL___closed__5_once, _init_l_M8_iteAddL___closed__5);
v___x_470_ = lean_obj_once(&l_M8_iteAddL___closed__2, &l_M8_iteAddL___closed__2_once, _init_l_M8_iteAddL___closed__2);
v___x_471_ = l_M8_eqRule___redArg(v___x_470_, v___x_469_);
return v___x_471_;
}
}
static lean_object* _init_l_M8_iteAddL(void){
_start:
{
lean_object* v___x_472_; 
v___x_472_ = lean_obj_once(&l_M8_iteAddL___closed__6, &l_M8_iteAddL___closed__6_once, _init_l_M8_iteAddL___closed__6);
return v___x_472_;
}
}
static lean_object* _init_l_M8_iteAddR___closed__0(void){
_start:
{
lean_object* v___x_473_; lean_object* v___x_474_; lean_object* v___x_475_; 
v___x_473_ = lean_obj_once(&l_M8_iteAddL___closed__0, &l_M8_iteAddL___closed__0_once, _init_l_M8_iteAddL___closed__0);
v___x_474_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_475_ = l_M8_tadd(v___x_474_, v___x_473_);
return v___x_475_;
}
}
static lean_object* _init_l_M8_iteAddR___closed__1(void){
_start:
{
lean_object* v___x_476_; lean_object* v___x_477_; lean_object* v___x_478_; 
v___x_476_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_477_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_478_ = l_M8_tadd(v___x_477_, v___x_476_);
return v___x_478_;
}
}
static lean_object* _init_l_M8_iteAddR___closed__2(void){
_start:
{
lean_object* v___x_479_; lean_object* v___x_480_; lean_object* v___x_481_; 
v___x_479_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_480_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_481_ = l_M8_tadd(v___x_480_, v___x_479_);
return v___x_481_;
}
}
static lean_object* _init_l_M8_iteAddR___closed__3(void){
_start:
{
lean_object* v___x_482_; lean_object* v___x_483_; lean_object* v___x_484_; lean_object* v___x_485_; 
v___x_482_ = lean_obj_once(&l_M8_iteAddR___closed__2, &l_M8_iteAddR___closed__2_once, _init_l_M8_iteAddR___closed__2);
v___x_483_ = lean_obj_once(&l_M8_iteAddR___closed__1, &l_M8_iteAddR___closed__1_once, _init_l_M8_iteAddR___closed__1);
v___x_484_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_485_ = l_M8_tite(v___x_484_, v___x_483_, v___x_482_);
return v___x_485_;
}
}
static lean_object* _init_l_M8_iteAddR___closed__4(void){
_start:
{
lean_object* v___x_486_; lean_object* v___x_487_; lean_object* v___x_488_; 
v___x_486_ = lean_obj_once(&l_M8_iteAddR___closed__3, &l_M8_iteAddR___closed__3_once, _init_l_M8_iteAddR___closed__3);
v___x_487_ = lean_obj_once(&l_M8_iteAddR___closed__0, &l_M8_iteAddR___closed__0_once, _init_l_M8_iteAddR___closed__0);
v___x_488_ = l_M8_eqRule___redArg(v___x_487_, v___x_486_);
return v___x_488_;
}
}
static lean_object* _init_l_M8_iteAddR(void){
_start:
{
lean_object* v___x_489_; 
v___x_489_ = lean_obj_once(&l_M8_iteAddR___closed__4, &l_M8_iteAddR___closed__4_once, _init_l_M8_iteAddR___closed__4);
return v___x_489_;
}
}
static lean_object* _init_l_M8_iteMulL___closed__0(void){
_start:
{
lean_object* v___x_490_; lean_object* v___x_491_; lean_object* v___x_492_; 
v___x_490_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_491_ = lean_obj_once(&l_M8_iteAddL___closed__0, &l_M8_iteAddL___closed__0_once, _init_l_M8_iteAddL___closed__0);
v___x_492_ = l_M8_tmul(v___x_491_, v___x_490_);
return v___x_492_;
}
}
static lean_object* _init_l_M8_iteMulL___closed__1(void){
_start:
{
lean_object* v___x_493_; lean_object* v___x_494_; lean_object* v___x_495_; 
v___x_493_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_494_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_495_ = l_M8_tmul(v___x_494_, v___x_493_);
return v___x_495_;
}
}
static lean_object* _init_l_M8_iteMulL___closed__2(void){
_start:
{
lean_object* v___x_496_; lean_object* v___x_497_; lean_object* v___x_498_; 
v___x_496_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_497_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_498_ = l_M8_tmul(v___x_497_, v___x_496_);
return v___x_498_;
}
}
static lean_object* _init_l_M8_iteMulL___closed__3(void){
_start:
{
lean_object* v___x_499_; lean_object* v___x_500_; lean_object* v___x_501_; lean_object* v___x_502_; 
v___x_499_ = lean_obj_once(&l_M8_iteMulL___closed__2, &l_M8_iteMulL___closed__2_once, _init_l_M8_iteMulL___closed__2);
v___x_500_ = lean_obj_once(&l_M8_iteMulL___closed__1, &l_M8_iteMulL___closed__1_once, _init_l_M8_iteMulL___closed__1);
v___x_501_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_502_ = l_M8_tite(v___x_501_, v___x_500_, v___x_499_);
return v___x_502_;
}
}
static lean_object* _init_l_M8_iteMulL___closed__4(void){
_start:
{
lean_object* v___x_503_; lean_object* v___x_504_; lean_object* v___x_505_; 
v___x_503_ = lean_obj_once(&l_M8_iteMulL___closed__3, &l_M8_iteMulL___closed__3_once, _init_l_M8_iteMulL___closed__3);
v___x_504_ = lean_obj_once(&l_M8_iteMulL___closed__0, &l_M8_iteMulL___closed__0_once, _init_l_M8_iteMulL___closed__0);
v___x_505_ = l_M8_eqRule___redArg(v___x_504_, v___x_503_);
return v___x_505_;
}
}
static lean_object* _init_l_M8_iteMulL(void){
_start:
{
lean_object* v___x_506_; 
v___x_506_ = lean_obj_once(&l_M8_iteMulL___closed__4, &l_M8_iteMulL___closed__4_once, _init_l_M8_iteMulL___closed__4);
return v___x_506_;
}
}
static lean_object* _init_l_M8_iteMulR___closed__0(void){
_start:
{
lean_object* v___x_507_; lean_object* v___x_508_; lean_object* v___x_509_; 
v___x_507_ = lean_obj_once(&l_M8_iteAddL___closed__0, &l_M8_iteAddL___closed__0_once, _init_l_M8_iteAddL___closed__0);
v___x_508_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_509_ = l_M8_tmul(v___x_508_, v___x_507_);
return v___x_509_;
}
}
static lean_object* _init_l_M8_iteMulR___closed__1(void){
_start:
{
lean_object* v___x_510_; lean_object* v___x_511_; lean_object* v___x_512_; 
v___x_510_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_511_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_512_ = l_M8_tmul(v___x_511_, v___x_510_);
return v___x_512_;
}
}
static lean_object* _init_l_M8_iteMulR___closed__2(void){
_start:
{
lean_object* v___x_513_; lean_object* v___x_514_; lean_object* v___x_515_; 
v___x_513_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_514_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_515_ = l_M8_tmul(v___x_514_, v___x_513_);
return v___x_515_;
}
}
static lean_object* _init_l_M8_iteMulR___closed__3(void){
_start:
{
lean_object* v___x_516_; lean_object* v___x_517_; lean_object* v___x_518_; lean_object* v___x_519_; 
v___x_516_ = lean_obj_once(&l_M8_iteMulR___closed__2, &l_M8_iteMulR___closed__2_once, _init_l_M8_iteMulR___closed__2);
v___x_517_ = lean_obj_once(&l_M8_iteMulR___closed__1, &l_M8_iteMulR___closed__1_once, _init_l_M8_iteMulR___closed__1);
v___x_518_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_519_ = l_M8_tite(v___x_518_, v___x_517_, v___x_516_);
return v___x_519_;
}
}
static lean_object* _init_l_M8_iteMulR___closed__4(void){
_start:
{
lean_object* v___x_520_; lean_object* v___x_521_; lean_object* v___x_522_; 
v___x_520_ = lean_obj_once(&l_M8_iteMulR___closed__3, &l_M8_iteMulR___closed__3_once, _init_l_M8_iteMulR___closed__3);
v___x_521_ = lean_obj_once(&l_M8_iteMulR___closed__0, &l_M8_iteMulR___closed__0_once, _init_l_M8_iteMulR___closed__0);
v___x_522_ = l_M8_eqRule___redArg(v___x_521_, v___x_520_);
return v___x_522_;
}
}
static lean_object* _init_l_M8_iteMulR(void){
_start:
{
lean_object* v___x_523_; 
v___x_523_ = lean_obj_once(&l_M8_iteMulR___closed__4, &l_M8_iteMulR___closed__4_once, _init_l_M8_iteMulR___closed__4);
return v___x_523_;
}
}
static lean_object* _init_l_M8_iteIte___closed__0(void){
_start:
{
lean_object* v___x_524_; lean_object* v___x_525_; lean_object* v___x_526_; lean_object* v___x_527_; 
v___x_524_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_525_ = lean_obj_once(&l_M8_iteAddL___closed__0, &l_M8_iteAddL___closed__0_once, _init_l_M8_iteAddL___closed__0);
v___x_526_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_527_ = l_M8_tite(v___x_526_, v___x_525_, v___x_524_);
return v___x_527_;
}
}
static lean_object* _init_l_M8_iteIte___closed__1(void){
_start:
{
lean_object* v___x_528_; lean_object* v___x_529_; lean_object* v___x_530_; lean_object* v___x_531_; 
v___x_528_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_529_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_530_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_531_ = l_M8_tite(v___x_530_, v___x_529_, v___x_528_);
return v___x_531_;
}
}
static lean_object* _init_l_M8_iteIte___closed__2(void){
_start:
{
lean_object* v___x_532_; lean_object* v___x_533_; lean_object* v___x_534_; 
v___x_532_ = lean_obj_once(&l_M8_iteIte___closed__1, &l_M8_iteIte___closed__1_once, _init_l_M8_iteIte___closed__1);
v___x_533_ = lean_obj_once(&l_M8_iteIte___closed__0, &l_M8_iteIte___closed__0_once, _init_l_M8_iteIte___closed__0);
v___x_534_ = l_M8_eqRule___redArg(v___x_533_, v___x_532_);
return v___x_534_;
}
}
static lean_object* _init_l_M8_iteIte(void){
_start:
{
lean_object* v___x_535_; 
v___x_535_ = lean_obj_once(&l_M8_iteIte___closed__2, &l_M8_iteIte___closed__2_once, _init_l_M8_iteIte___closed__2);
return v___x_535_;
}
}
static lean_object* _init_l_M8_iteIteElse___closed__0(void){
_start:
{
lean_object* v___x_536_; lean_object* v___x_537_; lean_object* v___x_538_; lean_object* v___x_539_; 
v___x_536_ = ((lean_object*)(l_M8_iteAddL___closed__1));
v___x_537_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_538_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_539_ = l_M8_tite(v___x_538_, v___x_537_, v___x_536_);
return v___x_539_;
}
}
static lean_object* _init_l_M8_iteIteElse___closed__1(void){
_start:
{
lean_object* v___x_540_; lean_object* v___x_541_; lean_object* v___x_542_; lean_object* v___x_543_; 
v___x_540_ = lean_obj_once(&l_M8_iteIteElse___closed__0, &l_M8_iteIteElse___closed__0_once, _init_l_M8_iteIteElse___closed__0);
v___x_541_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_542_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_543_ = l_M8_tite(v___x_542_, v___x_541_, v___x_540_);
return v___x_543_;
}
}
static lean_object* _init_l_M8_iteIteElse___closed__2(void){
_start:
{
lean_object* v___x_544_; lean_object* v___x_545_; lean_object* v___x_546_; 
v___x_544_ = lean_obj_once(&l_M8_iteIte___closed__1, &l_M8_iteIte___closed__1_once, _init_l_M8_iteIte___closed__1);
v___x_545_ = lean_obj_once(&l_M8_iteIteElse___closed__1, &l_M8_iteIteElse___closed__1_once, _init_l_M8_iteIteElse___closed__1);
v___x_546_ = l_M8_eqRule___redArg(v___x_545_, v___x_544_);
return v___x_546_;
}
}
static lean_object* _init_l_M8_iteIteElse(void){
_start:
{
lean_object* v___x_547_; 
v___x_547_ = lean_obj_once(&l_M8_iteIteElse___closed__2, &l_M8_iteIteElse___closed__2_once, _init_l_M8_iteIteElse___closed__2);
return v___x_547_;
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_addZero_match__1_splitter___redArg(lean_object* v_00_u03c3l_548_, lean_object* v_h__1_549_, lean_object* v_h__2_550_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_548_) == 0)
{
lean_object* v___x_551_; lean_object* v___x_552_; 
lean_dec(v_h__1_549_);
v___x_551_ = lean_box(0);
v___x_552_ = lean_apply_1(v_h__2_550_, v___x_551_);
return v___x_552_;
}
else
{
lean_object* v_head_553_; lean_object* v_tail_554_; lean_object* v___x_555_; 
lean_dec(v_h__2_550_);
v_head_553_ = lean_ctor_get(v_00_u03c3l_548_, 0);
lean_inc(v_head_553_);
v_tail_554_ = lean_ctor_get(v_00_u03c3l_548_, 1);
lean_inc(v_tail_554_);
lean_dec_ref_known(v_00_u03c3l_548_, 2);
v___x_555_ = lean_apply_2(v_h__1_549_, v_head_553_, v_tail_554_);
return v___x_555_;
}
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_addZero_match__1_splitter(lean_object* v_motive_556_, lean_object* v_00_u03c3l_557_, lean_object* v_h__1_558_, lean_object* v_h__2_559_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_557_) == 0)
{
lean_object* v___x_560_; lean_object* v___x_561_; 
lean_dec(v_h__1_558_);
v___x_560_ = lean_box(0);
v___x_561_ = lean_apply_1(v_h__2_559_, v___x_560_);
return v___x_561_;
}
else
{
lean_object* v_head_562_; lean_object* v_tail_563_; lean_object* v___x_564_; 
lean_dec(v_h__2_559_);
v_head_562_ = lean_ctor_get(v_00_u03c3l_557_, 0);
lean_inc(v_head_562_);
v_tail_563_ = lean_ctor_get(v_00_u03c3l_557_, 1);
lean_inc(v_tail_563_);
lean_dec_ref_known(v_00_u03c3l_557_, 2);
v___x_564_ = lean_apply_2(v_h__1_558_, v_head_562_, v_tail_563_);
return v___x_564_;
}
}
}
LEAN_EXPORT uint8_t l_M8_addZero___lam__0(lean_object* v_00_u03c3l_565_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_565_) == 0)
{
uint8_t v___x_566_; 
v___x_566_ = 0;
return v___x_566_;
}
else
{
lean_object* v_head_567_; uint8_t v___x_568_; 
v_head_567_ = lean_ctor_get(v_00_u03c3l_565_, 0);
v___x_568_ = l_M8_isByte(v_head_567_);
return v___x_568_;
}
}
}
LEAN_EXPORT lean_object* l_M8_addZero___lam__0___boxed(lean_object* v_00_u03c3l_569_){
_start:
{
uint8_t v_res_570_; lean_object* v_r_571_; 
v_res_570_ = l_M8_addZero___lam__0(v_00_u03c3l_569_);
lean_dec(v_00_u03c3l_569_);
v_r_571_ = lean_box(v_res_570_);
return v_r_571_;
}
}
static lean_object* _init_l_M8_addZero___closed__1(void){
_start:
{
lean_object* v___x_573_; lean_object* v___x_574_; lean_object* v___x_575_; 
v___x_573_ = lean_obj_once(&l_M8_mulZero___closed__0, &l_M8_mulZero___closed__0_once, _init_l_M8_mulZero___closed__0);
v___x_574_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_575_ = l_M8_tadd(v___x_574_, v___x_573_);
return v___x_575_;
}
}
static lean_object* _init_l_M8_addZero___closed__2(void){
_start:
{
lean_object* v___f_576_; lean_object* v___x_577_; lean_object* v___x_578_; lean_object* v___x_579_; 
v___f_576_ = ((lean_object*)(l_M8_addZero___closed__0));
v___x_577_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_578_ = lean_obj_once(&l_M8_addZero___closed__1, &l_M8_addZero___closed__1_once, _init_l_M8_addZero___closed__1);
v___x_579_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_579_, 0, v___x_578_);
lean_ctor_set(v___x_579_, 1, v___x_577_);
lean_ctor_set(v___x_579_, 2, v___f_576_);
return v___x_579_;
}
}
static lean_object* _init_l_M8_addZero(void){
_start:
{
lean_object* v___x_580_; 
v___x_580_ = lean_obj_once(&l_M8_addZero___closed__2, &l_M8_addZero___closed__2_once, _init_l_M8_addZero___closed__2);
return v___x_580_;
}
}
static lean_object* _init_l_M8_mulOne___closed__0(void){
_start:
{
lean_object* v___x_581_; lean_object* v___x_582_; 
v___x_581_ = lean_unsigned_to_nat(1u);
v___x_582_ = l_M8_tlit(v___x_581_);
return v___x_582_;
}
}
static lean_object* _init_l_M8_mulOne___closed__1(void){
_start:
{
lean_object* v___x_583_; lean_object* v___x_584_; lean_object* v___x_585_; 
v___x_583_ = lean_obj_once(&l_M8_mulOne___closed__0, &l_M8_mulOne___closed__0_once, _init_l_M8_mulOne___closed__0);
v___x_584_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_585_ = l_M8_tmul(v___x_584_, v___x_583_);
return v___x_585_;
}
}
static lean_object* _init_l_M8_mulOne___closed__2(void){
_start:
{
lean_object* v___f_586_; lean_object* v___x_587_; lean_object* v___x_588_; lean_object* v___x_589_; 
v___f_586_ = ((lean_object*)(l_M8_addZero___closed__0));
v___x_587_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_588_ = lean_obj_once(&l_M8_mulOne___closed__1, &l_M8_mulOne___closed__1_once, _init_l_M8_mulOne___closed__1);
v___x_589_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_589_, 0, v___x_588_);
lean_ctor_set(v___x_589_, 1, v___x_587_);
lean_ctor_set(v___x_589_, 2, v___f_586_);
return v___x_589_;
}
}
static lean_object* _init_l_M8_mulOne(void){
_start:
{
lean_object* v___x_590_; 
v___x_590_ = lean_obj_once(&l_M8_mulOne___closed__2, &l_M8_mulOne___closed__2_once, _init_l_M8_mulOne___closed__2);
return v___x_590_;
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_iteZero_match__1_splitter___redArg(lean_object* v_00_u03c3l_591_, lean_object* v_h__1_592_, lean_object* v_h__2_593_, lean_object* v_h__3_594_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_591_) == 1)
{
lean_object* v_head_595_; 
v_head_595_ = lean_ctor_get(v_00_u03c3l_591_, 0);
if (lean_obj_tag(v_head_595_) == 1)
{
lean_object* v_a_596_; 
v_a_596_ = lean_ctor_get(v_head_595_, 0);
switch(lean_obj_tag(v_a_596_))
{
case 0:
{
lean_object* v_a_597_; 
lean_dec(v_h__2_593_);
v_a_597_ = lean_ctor_get(v_head_595_, 1);
if (lean_obj_tag(v_a_597_) == 0)
{
lean_object* v_tail_598_; lean_object* v_a_599_; lean_object* v___x_600_; 
lean_inc_ref(v_a_596_);
lean_dec(v_h__3_594_);
v_tail_598_ = lean_ctor_get(v_00_u03c3l_591_, 1);
lean_inc(v_tail_598_);
lean_dec_ref_known(v_00_u03c3l_591_, 2);
v_a_599_ = lean_ctor_get(v_a_596_, 0);
lean_inc(v_a_599_);
lean_dec_ref_known(v_a_596_, 1);
v___x_600_ = lean_apply_2(v_h__1_592_, v_a_599_, v_tail_598_);
return v___x_600_;
}
else
{
lean_object* v___x_601_; 
lean_dec(v_h__1_592_);
v___x_601_ = lean_apply_3(v_h__3_594_, v_00_u03c3l_591_, lean_box(0), lean_box(0));
return v___x_601_;
}
}
case 1:
{
lean_object* v_a_602_; 
lean_dec(v_h__1_592_);
v_a_602_ = lean_ctor_get(v_head_595_, 1);
if (lean_obj_tag(v_a_602_) == 0)
{
lean_object* v_tail_603_; lean_object* v_a_604_; lean_object* v___x_605_; 
lean_inc_ref(v_a_596_);
lean_dec(v_h__3_594_);
v_tail_603_ = lean_ctor_get(v_00_u03c3l_591_, 1);
lean_inc(v_tail_603_);
lean_dec_ref_known(v_00_u03c3l_591_, 2);
v_a_604_ = lean_ctor_get(v_a_596_, 0);
lean_inc(v_a_604_);
lean_dec_ref_known(v_a_596_, 1);
v___x_605_ = lean_apply_2(v_h__2_593_, v_a_604_, v_tail_603_);
return v___x_605_;
}
else
{
lean_object* v___x_606_; 
lean_dec(v_h__2_593_);
v___x_606_ = lean_apply_3(v_h__3_594_, v_00_u03c3l_591_, lean_box(0), lean_box(0));
return v___x_606_;
}
}
default: 
{
lean_object* v___x_607_; 
lean_dec(v_h__2_593_);
lean_dec(v_h__1_592_);
v___x_607_ = lean_apply_3(v_h__3_594_, v_00_u03c3l_591_, lean_box(0), lean_box(0));
return v___x_607_;
}
}
}
else
{
lean_object* v___x_608_; 
lean_dec(v_h__2_593_);
lean_dec(v_h__1_592_);
v___x_608_ = lean_apply_3(v_h__3_594_, v_00_u03c3l_591_, lean_box(0), lean_box(0));
return v___x_608_;
}
}
else
{
lean_object* v___x_609_; 
lean_dec(v_h__2_593_);
lean_dec(v_h__1_592_);
v___x_609_ = lean_apply_3(v_h__3_594_, v_00_u03c3l_591_, lean_box(0), lean_box(0));
return v___x_609_;
}
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_iteZero_match__1_splitter(lean_object* v_motive_610_, lean_object* v_00_u03c3l_611_, lean_object* v_h__1_612_, lean_object* v_h__2_613_, lean_object* v_h__3_614_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_611_) == 1)
{
lean_object* v_head_615_; 
v_head_615_ = lean_ctor_get(v_00_u03c3l_611_, 0);
if (lean_obj_tag(v_head_615_) == 1)
{
lean_object* v_a_616_; 
v_a_616_ = lean_ctor_get(v_head_615_, 0);
switch(lean_obj_tag(v_a_616_))
{
case 0:
{
lean_object* v_a_617_; 
lean_dec(v_h__2_613_);
v_a_617_ = lean_ctor_get(v_head_615_, 1);
if (lean_obj_tag(v_a_617_) == 0)
{
lean_object* v_tail_618_; lean_object* v_a_619_; lean_object* v___x_620_; 
lean_inc_ref(v_a_616_);
lean_dec(v_h__3_614_);
v_tail_618_ = lean_ctor_get(v_00_u03c3l_611_, 1);
lean_inc(v_tail_618_);
lean_dec_ref_known(v_00_u03c3l_611_, 2);
v_a_619_ = lean_ctor_get(v_a_616_, 0);
lean_inc(v_a_619_);
lean_dec_ref_known(v_a_616_, 1);
v___x_620_ = lean_apply_2(v_h__1_612_, v_a_619_, v_tail_618_);
return v___x_620_;
}
else
{
lean_object* v___x_621_; 
lean_dec(v_h__1_612_);
v___x_621_ = lean_apply_3(v_h__3_614_, v_00_u03c3l_611_, lean_box(0), lean_box(0));
return v___x_621_;
}
}
case 1:
{
lean_object* v_a_622_; 
lean_dec(v_h__1_612_);
v_a_622_ = lean_ctor_get(v_head_615_, 1);
if (lean_obj_tag(v_a_622_) == 0)
{
lean_object* v_tail_623_; lean_object* v_a_624_; lean_object* v___x_625_; 
lean_inc_ref(v_a_616_);
lean_dec(v_h__3_614_);
v_tail_623_ = lean_ctor_get(v_00_u03c3l_611_, 1);
lean_inc(v_tail_623_);
lean_dec_ref_known(v_00_u03c3l_611_, 2);
v_a_624_ = lean_ctor_get(v_a_616_, 0);
lean_inc(v_a_624_);
lean_dec_ref_known(v_a_616_, 1);
v___x_625_ = lean_apply_2(v_h__2_613_, v_a_624_, v_tail_623_);
return v___x_625_;
}
else
{
lean_object* v___x_626_; 
lean_dec(v_h__2_613_);
v___x_626_ = lean_apply_3(v_h__3_614_, v_00_u03c3l_611_, lean_box(0), lean_box(0));
return v___x_626_;
}
}
default: 
{
lean_object* v___x_627_; 
lean_dec(v_h__2_613_);
lean_dec(v_h__1_612_);
v___x_627_ = lean_apply_3(v_h__3_614_, v_00_u03c3l_611_, lean_box(0), lean_box(0));
return v___x_627_;
}
}
}
else
{
lean_object* v___x_628_; 
lean_dec(v_h__2_613_);
lean_dec(v_h__1_612_);
v___x_628_ = lean_apply_3(v_h__3_614_, v_00_u03c3l_611_, lean_box(0), lean_box(0));
return v___x_628_;
}
}
else
{
lean_object* v___x_629_; 
lean_dec(v_h__2_613_);
lean_dec(v_h__1_612_);
v___x_629_ = lean_apply_3(v_h__3_614_, v_00_u03c3l_611_, lean_box(0), lean_box(0));
return v___x_629_;
}
}
}
LEAN_EXPORT uint8_t l_M8_iteZero___lam__0(lean_object* v___x_630_, lean_object* v_00_u03c3l_631_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_631_) == 1)
{
lean_object* v_head_632_; 
v_head_632_ = lean_ctor_get(v_00_u03c3l_631_, 0);
if (lean_obj_tag(v_head_632_) == 1)
{
lean_object* v_a_633_; 
v_a_633_ = lean_ctor_get(v_head_632_, 0);
switch(lean_obj_tag(v_a_633_))
{
case 0:
{
lean_object* v_a_634_; 
v_a_634_ = lean_ctor_get(v_head_632_, 1);
if (lean_obj_tag(v_a_634_) == 0)
{
lean_object* v_a_635_; lean_object* v___x_636_; lean_object* v___x_637_; uint8_t v___x_638_; 
v_a_635_ = lean_ctor_get(v_a_633_, 0);
v___x_636_ = lean_unsigned_to_nat(256u);
v___x_637_ = lean_nat_mod(v_a_635_, v___x_636_);
v___x_638_ = lean_nat_dec_eq(v___x_637_, v___x_630_);
lean_dec(v___x_637_);
return v___x_638_;
}
else
{
uint8_t v___x_639_; 
v___x_639_ = 0;
return v___x_639_;
}
}
case 1:
{
lean_object* v_a_640_; 
v_a_640_ = lean_ctor_get(v_head_632_, 1);
if (lean_obj_tag(v_a_640_) == 0)
{
lean_object* v_a_641_; uint8_t v___x_642_; 
v_a_641_ = lean_ctor_get(v_a_633_, 0);
v___x_642_ = lean_nat_dec_eq(v_a_641_, v___x_630_);
return v___x_642_;
}
else
{
uint8_t v___x_643_; 
v___x_643_ = 0;
return v___x_643_;
}
}
default: 
{
uint8_t v___x_644_; 
v___x_644_ = 0;
return v___x_644_;
}
}
}
else
{
uint8_t v___x_645_; 
v___x_645_ = 0;
return v___x_645_;
}
}
else
{
uint8_t v___x_646_; 
v___x_646_ = 0;
return v___x_646_;
}
}
}
LEAN_EXPORT lean_object* l_M8_iteZero___lam__0___boxed(lean_object* v___x_647_, lean_object* v_00_u03c3l_648_){
_start:
{
uint8_t v_res_649_; lean_object* v_r_650_; 
v_res_649_ = l_M8_iteZero___lam__0(v___x_647_, v_00_u03c3l_648_);
lean_dec(v_00_u03c3l_648_);
lean_dec(v___x_647_);
v_r_650_ = lean_box(v_res_649_);
return v_r_650_;
}
}
static lean_object* _init_l_M8_iteZero___closed__1(void){
_start:
{
lean_object* v___f_653_; lean_object* v___x_654_; lean_object* v___x_655_; lean_object* v___x_656_; 
v___f_653_ = ((lean_object*)(l_M8_iteZero___closed__0));
v___x_654_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_655_ = lean_obj_once(&l_M8_iteAddL___closed__0, &l_M8_iteAddL___closed__0_once, _init_l_M8_iteAddL___closed__0);
v___x_656_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_656_, 0, v___x_655_);
lean_ctor_set(v___x_656_, 1, v___x_654_);
lean_ctor_set(v___x_656_, 2, v___f_653_);
return v___x_656_;
}
}
static lean_object* _init_l_M8_iteZero(void){
_start:
{
lean_object* v___x_657_; 
v___x_657_ = lean_obj_once(&l_M8_iteZero___closed__1, &l_M8_iteZero___closed__1_once, _init_l_M8_iteZero___closed__1);
return v___x_657_;
}
}
LEAN_EXPORT uint8_t l_M8_iteNonzero___lam__0(lean_object* v___x_658_, lean_object* v_00_u03c3l_659_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_659_) == 1)
{
lean_object* v_head_660_; 
v_head_660_ = lean_ctor_get(v_00_u03c3l_659_, 0);
if (lean_obj_tag(v_head_660_) == 1)
{
lean_object* v_a_661_; 
v_a_661_ = lean_ctor_get(v_head_660_, 0);
switch(lean_obj_tag(v_a_661_))
{
case 0:
{
lean_object* v_a_662_; 
v_a_662_ = lean_ctor_get(v_head_660_, 1);
if (lean_obj_tag(v_a_662_) == 0)
{
lean_object* v_a_663_; lean_object* v___x_664_; lean_object* v___x_665_; uint8_t v___x_666_; 
v_a_663_ = lean_ctor_get(v_a_661_, 0);
v___x_664_ = lean_unsigned_to_nat(256u);
v___x_665_ = lean_nat_mod(v_a_663_, v___x_664_);
v___x_666_ = lean_nat_dec_eq(v___x_665_, v___x_658_);
lean_dec(v___x_665_);
if (v___x_666_ == 0)
{
uint8_t v___x_667_; 
v___x_667_ = 1;
return v___x_667_;
}
else
{
uint8_t v___x_668_; 
v___x_668_ = 0;
return v___x_668_;
}
}
else
{
uint8_t v___x_669_; 
v___x_669_ = 0;
return v___x_669_;
}
}
case 1:
{
lean_object* v_a_670_; 
v_a_670_ = lean_ctor_get(v_head_660_, 1);
if (lean_obj_tag(v_a_670_) == 0)
{
lean_object* v_a_671_; uint8_t v___x_672_; 
v_a_671_ = lean_ctor_get(v_a_661_, 0);
v___x_672_ = lean_nat_dec_eq(v_a_671_, v___x_658_);
if (v___x_672_ == 0)
{
uint8_t v___x_673_; 
v___x_673_ = 1;
return v___x_673_;
}
else
{
uint8_t v___x_674_; 
v___x_674_ = 0;
return v___x_674_;
}
}
else
{
uint8_t v___x_675_; 
v___x_675_ = 0;
return v___x_675_;
}
}
default: 
{
uint8_t v___x_676_; 
v___x_676_ = 0;
return v___x_676_;
}
}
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
uint8_t v___x_678_; 
v___x_678_ = 0;
return v___x_678_;
}
}
}
LEAN_EXPORT lean_object* l_M8_iteNonzero___lam__0___boxed(lean_object* v___x_679_, lean_object* v_00_u03c3l_680_){
_start:
{
uint8_t v_res_681_; lean_object* v_r_682_; 
v_res_681_ = l_M8_iteNonzero___lam__0(v___x_679_, v_00_u03c3l_680_);
lean_dec(v_00_u03c3l_680_);
lean_dec(v___x_679_);
v_r_682_ = lean_box(v_res_681_);
return v_r_682_;
}
}
static lean_object* _init_l_M8_iteNonzero___closed__1(void){
_start:
{
lean_object* v___f_685_; lean_object* v___x_686_; lean_object* v___x_687_; lean_object* v___x_688_; 
v___f_685_ = ((lean_object*)(l_M8_iteNonzero___closed__0));
v___x_686_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_687_ = lean_obj_once(&l_M8_iteAddL___closed__0, &l_M8_iteAddL___closed__0_once, _init_l_M8_iteAddL___closed__0);
v___x_688_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_688_, 0, v___x_687_);
lean_ctor_set(v___x_688_, 1, v___x_686_);
lean_ctor_set(v___x_688_, 2, v___f_685_);
return v___x_688_;
}
}
static lean_object* _init_l_M8_iteNonzero(void){
_start:
{
lean_object* v___x_689_; 
v___x_689_ = lean_obj_once(&l_M8_iteNonzero___closed__1, &l_M8_iteNonzero___closed__1_once, _init_l_M8_iteNonzero___closed__1);
return v___x_689_;
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_foldAdd_match__1_splitter___redArg(lean_object* v_00_u03c3l_690_, lean_object* v_h__1_691_, lean_object* v_h__2_692_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_690_) == 1)
{
lean_object* v_head_693_; 
v_head_693_ = lean_ctor_get(v_00_u03c3l_690_, 0);
if (lean_obj_tag(v_head_693_) == 1)
{
lean_object* v_a_694_; 
v_a_694_ = lean_ctor_get(v_head_693_, 0);
if (lean_obj_tag(v_a_694_) == 0)
{
lean_object* v_a_695_; 
v_a_695_ = lean_ctor_get(v_head_693_, 1);
if (lean_obj_tag(v_a_695_) == 0)
{
lean_object* v_tail_696_; 
v_tail_696_ = lean_ctor_get(v_00_u03c3l_690_, 1);
lean_inc(v_tail_696_);
if (lean_obj_tag(v_tail_696_) == 1)
{
lean_object* v_head_697_; 
v_head_697_ = lean_ctor_get(v_tail_696_, 0);
lean_inc(v_head_697_);
if (lean_obj_tag(v_head_697_) == 1)
{
lean_object* v_a_698_; 
v_a_698_ = lean_ctor_get(v_head_697_, 0);
lean_inc(v_a_698_);
if (lean_obj_tag(v_a_698_) == 0)
{
lean_object* v_a_699_; lean_object* v___x_701_; uint8_t v_isShared_702_; uint8_t v_isSharedCheck_795_; 
v_a_699_ = lean_ctor_get(v_head_697_, 1);
v_isSharedCheck_795_ = !lean_is_exclusive(v_head_697_);
if (v_isSharedCheck_795_ == 0)
{
lean_object* v_unused_796_; 
v_unused_796_ = lean_ctor_get(v_head_697_, 0);
lean_dec(v_unused_796_);
v___x_701_ = v_head_697_;
v_isShared_702_ = v_isSharedCheck_795_;
goto v_resetjp_700_;
}
else
{
lean_inc(v_a_699_);
lean_dec(v_head_697_);
v___x_701_ = lean_box(0);
v_isShared_702_ = v_isSharedCheck_795_;
goto v_resetjp_700_;
}
v_resetjp_700_:
{
if (lean_obj_tag(v_a_699_) == 0)
{
lean_object* v___x_704_; uint8_t v_isShared_705_; uint8_t v_isSharedCheck_791_; 
lean_inc_ref(v_a_694_);
v_isSharedCheck_791_ = !lean_is_exclusive(v_00_u03c3l_690_);
if (v_isSharedCheck_791_ == 0)
{
lean_object* v_unused_792_; lean_object* v_unused_793_; 
v_unused_792_ = lean_ctor_get(v_00_u03c3l_690_, 1);
lean_dec(v_unused_792_);
v_unused_793_ = lean_ctor_get(v_00_u03c3l_690_, 0);
lean_dec(v_unused_793_);
v___x_704_ = v_00_u03c3l_690_;
v_isShared_705_ = v_isSharedCheck_791_;
goto v_resetjp_703_;
}
else
{
lean_dec(v_00_u03c3l_690_);
v___x_704_ = lean_box(0);
v_isShared_705_ = v_isSharedCheck_791_;
goto v_resetjp_703_;
}
v_resetjp_703_:
{
lean_object* v_tail_706_; 
v_tail_706_ = lean_ctor_get(v_tail_696_, 1);
lean_inc(v_tail_706_);
if (lean_obj_tag(v_tail_706_) == 1)
{
lean_object* v_head_707_; 
v_head_707_ = lean_ctor_get(v_tail_706_, 0);
lean_inc(v_head_707_);
if (lean_obj_tag(v_head_707_) == 1)
{
lean_object* v_a_708_; 
v_a_708_ = lean_ctor_get(v_head_707_, 0);
if (lean_obj_tag(v_a_708_) == 0)
{
lean_object* v_a_709_; lean_object* v___x_711_; uint8_t v_isShared_712_; uint8_t v_isSharedCheck_750_; 
lean_inc_ref(v_a_708_);
v_a_709_ = lean_ctor_get(v_head_707_, 1);
v_isSharedCheck_750_ = !lean_is_exclusive(v_head_707_);
if (v_isSharedCheck_750_ == 0)
{
lean_object* v_unused_751_; 
v_unused_751_ = lean_ctor_get(v_head_707_, 0);
lean_dec(v_unused_751_);
v___x_711_ = v_head_707_;
v_isShared_712_ = v_isSharedCheck_750_;
goto v_resetjp_710_;
}
else
{
lean_inc(v_a_709_);
lean_dec(v_head_707_);
v___x_711_ = lean_box(0);
v_isShared_712_ = v_isSharedCheck_750_;
goto v_resetjp_710_;
}
v_resetjp_710_:
{
if (lean_obj_tag(v_a_709_) == 0)
{
lean_object* v___x_714_; uint8_t v_isShared_715_; uint8_t v_isSharedCheck_734_; 
v_isSharedCheck_734_ = !lean_is_exclusive(v_tail_696_);
if (v_isSharedCheck_734_ == 0)
{
lean_object* v_unused_735_; lean_object* v_unused_736_; 
v_unused_735_ = lean_ctor_get(v_tail_696_, 1);
lean_dec(v_unused_735_);
v_unused_736_ = lean_ctor_get(v_tail_696_, 0);
lean_dec(v_unused_736_);
v___x_714_ = v_tail_696_;
v_isShared_715_ = v_isSharedCheck_734_;
goto v_resetjp_713_;
}
else
{
lean_dec(v_tail_696_);
v___x_714_ = lean_box(0);
v_isShared_715_ = v_isSharedCheck_734_;
goto v_resetjp_713_;
}
v_resetjp_713_:
{
lean_object* v_tail_716_; 
v_tail_716_ = lean_ctor_get(v_tail_706_, 1);
if (lean_obj_tag(v_tail_716_) == 0)
{
lean_object* v_a_717_; lean_object* v_a_718_; lean_object* v_a_719_; lean_object* v___x_720_; 
lean_del_object(v___x_714_);
lean_del_object(v___x_711_);
lean_dec_ref_known(v_tail_706_, 2);
lean_del_object(v___x_704_);
lean_del_object(v___x_701_);
lean_dec(v_h__2_692_);
v_a_717_ = lean_ctor_get(v_a_694_, 0);
lean_inc(v_a_717_);
lean_dec_ref_known(v_a_694_, 1);
v_a_718_ = lean_ctor_get(v_a_698_, 0);
lean_inc(v_a_718_);
lean_dec_ref_known(v_a_698_, 1);
v_a_719_ = lean_ctor_get(v_a_708_, 0);
lean_inc(v_a_719_);
lean_dec_ref_known(v_a_708_, 1);
v___x_720_ = lean_apply_3(v_h__1_691_, v_a_717_, v_a_718_, v_a_719_);
return v___x_720_;
}
else
{
lean_object* v___x_722_; 
lean_dec_ref_known(v_a_708_, 1);
lean_dec(v_h__1_691_);
if (v_isShared_712_ == 0)
{
lean_ctor_set(v___x_711_, 0, v_a_694_);
v___x_722_ = v___x_711_;
goto v_reusejp_721_;
}
else
{
lean_object* v_reuseFailAlloc_733_; 
v_reuseFailAlloc_733_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_733_, 0, v_a_694_);
lean_ctor_set(v_reuseFailAlloc_733_, 1, v_a_709_);
v___x_722_ = v_reuseFailAlloc_733_;
goto v_reusejp_721_;
}
v_reusejp_721_:
{
lean_object* v___x_724_; 
if (v_isShared_702_ == 0)
{
lean_ctor_set(v___x_701_, 1, v_a_709_);
v___x_724_ = v___x_701_;
goto v_reusejp_723_;
}
else
{
lean_object* v_reuseFailAlloc_732_; 
v_reuseFailAlloc_732_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_732_, 0, v_a_698_);
lean_ctor_set(v_reuseFailAlloc_732_, 1, v_a_709_);
v___x_724_ = v_reuseFailAlloc_732_;
goto v_reusejp_723_;
}
v_reusejp_723_:
{
lean_object* v___x_726_; 
if (v_isShared_715_ == 0)
{
lean_ctor_set(v___x_714_, 0, v___x_724_);
v___x_726_ = v___x_714_;
goto v_reusejp_725_;
}
else
{
lean_object* v_reuseFailAlloc_731_; 
v_reuseFailAlloc_731_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_731_, 0, v___x_724_);
lean_ctor_set(v_reuseFailAlloc_731_, 1, v_tail_706_);
v___x_726_ = v_reuseFailAlloc_731_;
goto v_reusejp_725_;
}
v_reusejp_725_:
{
lean_object* v___x_728_; 
if (v_isShared_705_ == 0)
{
lean_ctor_set(v___x_704_, 1, v___x_726_);
lean_ctor_set(v___x_704_, 0, v___x_722_);
v___x_728_ = v___x_704_;
goto v_reusejp_727_;
}
else
{
lean_object* v_reuseFailAlloc_730_; 
v_reuseFailAlloc_730_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_730_, 0, v___x_722_);
lean_ctor_set(v_reuseFailAlloc_730_, 1, v___x_726_);
v___x_728_ = v_reuseFailAlloc_730_;
goto v_reusejp_727_;
}
v_reusejp_727_:
{
lean_object* v___x_729_; 
v___x_729_ = lean_apply_2(v_h__2_692_, v___x_728_, lean_box(0));
return v___x_729_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_738_; uint8_t v_isShared_739_; uint8_t v_isSharedCheck_747_; 
lean_dec(v_a_709_);
lean_dec_ref_known(v_a_708_, 1);
lean_del_object(v___x_704_);
lean_del_object(v___x_701_);
lean_dec_ref_known(v_a_698_, 1);
lean_dec(v_h__1_691_);
v_isSharedCheck_747_ = !lean_is_exclusive(v_tail_706_);
if (v_isSharedCheck_747_ == 0)
{
lean_object* v_unused_748_; lean_object* v_unused_749_; 
v_unused_748_ = lean_ctor_get(v_tail_706_, 1);
lean_dec(v_unused_748_);
v_unused_749_ = lean_ctor_get(v_tail_706_, 0);
lean_dec(v_unused_749_);
v___x_738_ = v_tail_706_;
v_isShared_739_ = v_isSharedCheck_747_;
goto v_resetjp_737_;
}
else
{
lean_dec(v_tail_706_);
v___x_738_ = lean_box(0);
v_isShared_739_ = v_isSharedCheck_747_;
goto v_resetjp_737_;
}
v_resetjp_737_:
{
lean_object* v___x_741_; 
if (v_isShared_712_ == 0)
{
lean_ctor_set(v___x_711_, 1, v_a_699_);
lean_ctor_set(v___x_711_, 0, v_a_694_);
v___x_741_ = v___x_711_;
goto v_reusejp_740_;
}
else
{
lean_object* v_reuseFailAlloc_746_; 
v_reuseFailAlloc_746_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_746_, 0, v_a_694_);
lean_ctor_set(v_reuseFailAlloc_746_, 1, v_a_699_);
v___x_741_ = v_reuseFailAlloc_746_;
goto v_reusejp_740_;
}
v_reusejp_740_:
{
lean_object* v___x_743_; 
if (v_isShared_739_ == 0)
{
lean_ctor_set(v___x_738_, 1, v_tail_696_);
lean_ctor_set(v___x_738_, 0, v___x_741_);
v___x_743_ = v___x_738_;
goto v_reusejp_742_;
}
else
{
lean_object* v_reuseFailAlloc_745_; 
v_reuseFailAlloc_745_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_745_, 0, v___x_741_);
lean_ctor_set(v_reuseFailAlloc_745_, 1, v_tail_696_);
v___x_743_ = v_reuseFailAlloc_745_;
goto v_reusejp_742_;
}
v_reusejp_742_:
{
lean_object* v___x_744_; 
v___x_744_ = lean_apply_2(v_h__2_692_, v___x_743_, lean_box(0));
return v___x_744_;
}
}
}
}
}
}
else
{
lean_object* v___x_753_; uint8_t v_isShared_754_; uint8_t v_isSharedCheck_768_; 
lean_del_object(v___x_704_);
lean_del_object(v___x_701_);
lean_dec_ref_known(v_a_698_, 1);
lean_dec(v_h__1_691_);
v_isSharedCheck_768_ = !lean_is_exclusive(v_tail_706_);
if (v_isSharedCheck_768_ == 0)
{
lean_object* v_unused_769_; lean_object* v_unused_770_; 
v_unused_769_ = lean_ctor_get(v_tail_706_, 1);
lean_dec(v_unused_769_);
v_unused_770_ = lean_ctor_get(v_tail_706_, 0);
lean_dec(v_unused_770_);
v___x_753_ = v_tail_706_;
v_isShared_754_ = v_isSharedCheck_768_;
goto v_resetjp_752_;
}
else
{
lean_dec(v_tail_706_);
v___x_753_ = lean_box(0);
v_isShared_754_ = v_isSharedCheck_768_;
goto v_resetjp_752_;
}
v_resetjp_752_:
{
lean_object* v___x_756_; uint8_t v_isShared_757_; uint8_t v_isSharedCheck_765_; 
v_isSharedCheck_765_ = !lean_is_exclusive(v_head_707_);
if (v_isSharedCheck_765_ == 0)
{
lean_object* v_unused_766_; lean_object* v_unused_767_; 
v_unused_766_ = lean_ctor_get(v_head_707_, 1);
lean_dec(v_unused_766_);
v_unused_767_ = lean_ctor_get(v_head_707_, 0);
lean_dec(v_unused_767_);
v___x_756_ = v_head_707_;
v_isShared_757_ = v_isSharedCheck_765_;
goto v_resetjp_755_;
}
else
{
lean_dec(v_head_707_);
v___x_756_ = lean_box(0);
v_isShared_757_ = v_isSharedCheck_765_;
goto v_resetjp_755_;
}
v_resetjp_755_:
{
lean_object* v___x_759_; 
if (v_isShared_757_ == 0)
{
lean_ctor_set(v___x_756_, 1, v_a_699_);
lean_ctor_set(v___x_756_, 0, v_a_694_);
v___x_759_ = v___x_756_;
goto v_reusejp_758_;
}
else
{
lean_object* v_reuseFailAlloc_764_; 
v_reuseFailAlloc_764_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_764_, 0, v_a_694_);
lean_ctor_set(v_reuseFailAlloc_764_, 1, v_a_699_);
v___x_759_ = v_reuseFailAlloc_764_;
goto v_reusejp_758_;
}
v_reusejp_758_:
{
lean_object* v___x_761_; 
if (v_isShared_754_ == 0)
{
lean_ctor_set(v___x_753_, 1, v_tail_696_);
lean_ctor_set(v___x_753_, 0, v___x_759_);
v___x_761_ = v___x_753_;
goto v_reusejp_760_;
}
else
{
lean_object* v_reuseFailAlloc_763_; 
v_reuseFailAlloc_763_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_763_, 0, v___x_759_);
lean_ctor_set(v_reuseFailAlloc_763_, 1, v_tail_696_);
v___x_761_ = v_reuseFailAlloc_763_;
goto v_reusejp_760_;
}
v_reusejp_760_:
{
lean_object* v___x_762_; 
v___x_762_ = lean_apply_2(v_h__2_692_, v___x_761_, lean_box(0));
return v___x_762_;
}
}
}
}
}
}
else
{
lean_object* v___x_772_; uint8_t v_isShared_773_; uint8_t v_isSharedCheck_781_; 
lean_dec(v_head_707_);
lean_del_object(v___x_704_);
lean_dec_ref_known(v_a_698_, 1);
lean_dec(v_h__1_691_);
v_isSharedCheck_781_ = !lean_is_exclusive(v_tail_706_);
if (v_isSharedCheck_781_ == 0)
{
lean_object* v_unused_782_; lean_object* v_unused_783_; 
v_unused_782_ = lean_ctor_get(v_tail_706_, 1);
lean_dec(v_unused_782_);
v_unused_783_ = lean_ctor_get(v_tail_706_, 0);
lean_dec(v_unused_783_);
v___x_772_ = v_tail_706_;
v_isShared_773_ = v_isSharedCheck_781_;
goto v_resetjp_771_;
}
else
{
lean_dec(v_tail_706_);
v___x_772_ = lean_box(0);
v_isShared_773_ = v_isSharedCheck_781_;
goto v_resetjp_771_;
}
v_resetjp_771_:
{
lean_object* v___x_775_; 
if (v_isShared_702_ == 0)
{
lean_ctor_set(v___x_701_, 0, v_a_694_);
v___x_775_ = v___x_701_;
goto v_reusejp_774_;
}
else
{
lean_object* v_reuseFailAlloc_780_; 
v_reuseFailAlloc_780_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_780_, 0, v_a_694_);
lean_ctor_set(v_reuseFailAlloc_780_, 1, v_a_699_);
v___x_775_ = v_reuseFailAlloc_780_;
goto v_reusejp_774_;
}
v_reusejp_774_:
{
lean_object* v___x_777_; 
if (v_isShared_773_ == 0)
{
lean_ctor_set(v___x_772_, 1, v_tail_696_);
lean_ctor_set(v___x_772_, 0, v___x_775_);
v___x_777_ = v___x_772_;
goto v_reusejp_776_;
}
else
{
lean_object* v_reuseFailAlloc_779_; 
v_reuseFailAlloc_779_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_779_, 0, v___x_775_);
lean_ctor_set(v_reuseFailAlloc_779_, 1, v_tail_696_);
v___x_777_ = v_reuseFailAlloc_779_;
goto v_reusejp_776_;
}
v_reusejp_776_:
{
lean_object* v___x_778_; 
v___x_778_ = lean_apply_2(v_h__2_692_, v___x_777_, lean_box(0));
return v___x_778_;
}
}
}
}
}
else
{
lean_object* v___x_785_; 
lean_dec(v_tail_706_);
lean_dec_ref_known(v_a_698_, 1);
lean_dec(v_h__1_691_);
if (v_isShared_702_ == 0)
{
lean_ctor_set(v___x_701_, 0, v_a_694_);
v___x_785_ = v___x_701_;
goto v_reusejp_784_;
}
else
{
lean_object* v_reuseFailAlloc_790_; 
v_reuseFailAlloc_790_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_790_, 0, v_a_694_);
lean_ctor_set(v_reuseFailAlloc_790_, 1, v_a_699_);
v___x_785_ = v_reuseFailAlloc_790_;
goto v_reusejp_784_;
}
v_reusejp_784_:
{
lean_object* v___x_787_; 
if (v_isShared_705_ == 0)
{
lean_ctor_set(v___x_704_, 0, v___x_785_);
v___x_787_ = v___x_704_;
goto v_reusejp_786_;
}
else
{
lean_object* v_reuseFailAlloc_789_; 
v_reuseFailAlloc_789_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_789_, 0, v___x_785_);
lean_ctor_set(v_reuseFailAlloc_789_, 1, v_tail_696_);
v___x_787_ = v_reuseFailAlloc_789_;
goto v_reusejp_786_;
}
v_reusejp_786_:
{
lean_object* v___x_788_; 
v___x_788_ = lean_apply_2(v_h__2_692_, v___x_787_, lean_box(0));
return v___x_788_;
}
}
}
}
}
else
{
lean_object* v___x_794_; 
lean_del_object(v___x_701_);
lean_dec_ref_known(v_a_698_, 1);
lean_dec(v_a_699_);
lean_dec_ref_known(v_tail_696_, 2);
lean_dec(v_h__1_691_);
v___x_794_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_794_;
}
}
}
else
{
lean_object* v___x_797_; 
lean_dec(v_a_698_);
lean_dec_ref_known(v_head_697_, 2);
lean_dec_ref_known(v_tail_696_, 2);
lean_dec(v_h__1_691_);
v___x_797_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_797_;
}
}
else
{
lean_object* v___x_798_; 
lean_dec_ref_known(v_tail_696_, 2);
lean_dec(v_head_697_);
lean_dec(v_h__1_691_);
v___x_798_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_798_;
}
}
else
{
lean_object* v___x_799_; 
lean_dec(v_tail_696_);
lean_dec(v_h__1_691_);
v___x_799_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_799_;
}
}
else
{
lean_object* v___x_800_; 
lean_dec(v_h__1_691_);
v___x_800_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_800_;
}
}
else
{
lean_object* v___x_801_; 
lean_dec(v_h__1_691_);
v___x_801_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_801_;
}
}
else
{
lean_object* v___x_802_; 
lean_dec(v_h__1_691_);
v___x_802_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_802_;
}
}
else
{
lean_object* v___x_803_; 
lean_dec(v_h__1_691_);
v___x_803_ = lean_apply_2(v_h__2_692_, v_00_u03c3l_690_, lean_box(0));
return v___x_803_;
}
}
}
LEAN_EXPORT lean_object* l___private_M8_0__M8_foldAdd_match__1_splitter(lean_object* v_motive_804_, lean_object* v_00_u03c3l_805_, lean_object* v_h__1_806_, lean_object* v_h__2_807_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_805_) == 1)
{
lean_object* v_head_808_; 
v_head_808_ = lean_ctor_get(v_00_u03c3l_805_, 0);
if (lean_obj_tag(v_head_808_) == 1)
{
lean_object* v_a_809_; 
v_a_809_ = lean_ctor_get(v_head_808_, 0);
if (lean_obj_tag(v_a_809_) == 0)
{
lean_object* v_a_810_; 
v_a_810_ = lean_ctor_get(v_head_808_, 1);
if (lean_obj_tag(v_a_810_) == 0)
{
lean_object* v_tail_811_; 
v_tail_811_ = lean_ctor_get(v_00_u03c3l_805_, 1);
lean_inc(v_tail_811_);
if (lean_obj_tag(v_tail_811_) == 1)
{
lean_object* v_head_812_; 
v_head_812_ = lean_ctor_get(v_tail_811_, 0);
lean_inc(v_head_812_);
if (lean_obj_tag(v_head_812_) == 1)
{
lean_object* v_a_813_; 
v_a_813_ = lean_ctor_get(v_head_812_, 0);
lean_inc(v_a_813_);
if (lean_obj_tag(v_a_813_) == 0)
{
lean_object* v_a_814_; lean_object* v___x_816_; uint8_t v_isShared_817_; uint8_t v_isSharedCheck_910_; 
v_a_814_ = lean_ctor_get(v_head_812_, 1);
v_isSharedCheck_910_ = !lean_is_exclusive(v_head_812_);
if (v_isSharedCheck_910_ == 0)
{
lean_object* v_unused_911_; 
v_unused_911_ = lean_ctor_get(v_head_812_, 0);
lean_dec(v_unused_911_);
v___x_816_ = v_head_812_;
v_isShared_817_ = v_isSharedCheck_910_;
goto v_resetjp_815_;
}
else
{
lean_inc(v_a_814_);
lean_dec(v_head_812_);
v___x_816_ = lean_box(0);
v_isShared_817_ = v_isSharedCheck_910_;
goto v_resetjp_815_;
}
v_resetjp_815_:
{
if (lean_obj_tag(v_a_814_) == 0)
{
lean_object* v___x_819_; uint8_t v_isShared_820_; uint8_t v_isSharedCheck_906_; 
lean_inc_ref(v_a_809_);
v_isSharedCheck_906_ = !lean_is_exclusive(v_00_u03c3l_805_);
if (v_isSharedCheck_906_ == 0)
{
lean_object* v_unused_907_; lean_object* v_unused_908_; 
v_unused_907_ = lean_ctor_get(v_00_u03c3l_805_, 1);
lean_dec(v_unused_907_);
v_unused_908_ = lean_ctor_get(v_00_u03c3l_805_, 0);
lean_dec(v_unused_908_);
v___x_819_ = v_00_u03c3l_805_;
v_isShared_820_ = v_isSharedCheck_906_;
goto v_resetjp_818_;
}
else
{
lean_dec(v_00_u03c3l_805_);
v___x_819_ = lean_box(0);
v_isShared_820_ = v_isSharedCheck_906_;
goto v_resetjp_818_;
}
v_resetjp_818_:
{
lean_object* v_tail_821_; 
v_tail_821_ = lean_ctor_get(v_tail_811_, 1);
lean_inc(v_tail_821_);
if (lean_obj_tag(v_tail_821_) == 1)
{
lean_object* v_head_822_; 
v_head_822_ = lean_ctor_get(v_tail_821_, 0);
lean_inc(v_head_822_);
if (lean_obj_tag(v_head_822_) == 1)
{
lean_object* v_a_823_; 
v_a_823_ = lean_ctor_get(v_head_822_, 0);
if (lean_obj_tag(v_a_823_) == 0)
{
lean_object* v_a_824_; lean_object* v___x_826_; uint8_t v_isShared_827_; uint8_t v_isSharedCheck_865_; 
lean_inc_ref(v_a_823_);
v_a_824_ = lean_ctor_get(v_head_822_, 1);
v_isSharedCheck_865_ = !lean_is_exclusive(v_head_822_);
if (v_isSharedCheck_865_ == 0)
{
lean_object* v_unused_866_; 
v_unused_866_ = lean_ctor_get(v_head_822_, 0);
lean_dec(v_unused_866_);
v___x_826_ = v_head_822_;
v_isShared_827_ = v_isSharedCheck_865_;
goto v_resetjp_825_;
}
else
{
lean_inc(v_a_824_);
lean_dec(v_head_822_);
v___x_826_ = lean_box(0);
v_isShared_827_ = v_isSharedCheck_865_;
goto v_resetjp_825_;
}
v_resetjp_825_:
{
if (lean_obj_tag(v_a_824_) == 0)
{
lean_object* v___x_829_; uint8_t v_isShared_830_; uint8_t v_isSharedCheck_849_; 
v_isSharedCheck_849_ = !lean_is_exclusive(v_tail_811_);
if (v_isSharedCheck_849_ == 0)
{
lean_object* v_unused_850_; lean_object* v_unused_851_; 
v_unused_850_ = lean_ctor_get(v_tail_811_, 1);
lean_dec(v_unused_850_);
v_unused_851_ = lean_ctor_get(v_tail_811_, 0);
lean_dec(v_unused_851_);
v___x_829_ = v_tail_811_;
v_isShared_830_ = v_isSharedCheck_849_;
goto v_resetjp_828_;
}
else
{
lean_dec(v_tail_811_);
v___x_829_ = lean_box(0);
v_isShared_830_ = v_isSharedCheck_849_;
goto v_resetjp_828_;
}
v_resetjp_828_:
{
lean_object* v_tail_831_; 
v_tail_831_ = lean_ctor_get(v_tail_821_, 1);
if (lean_obj_tag(v_tail_831_) == 0)
{
lean_object* v_a_832_; lean_object* v_a_833_; lean_object* v_a_834_; lean_object* v___x_835_; 
lean_del_object(v___x_829_);
lean_del_object(v___x_826_);
lean_dec_ref_known(v_tail_821_, 2);
lean_del_object(v___x_819_);
lean_del_object(v___x_816_);
lean_dec(v_h__2_807_);
v_a_832_ = lean_ctor_get(v_a_809_, 0);
lean_inc(v_a_832_);
lean_dec_ref_known(v_a_809_, 1);
v_a_833_ = lean_ctor_get(v_a_813_, 0);
lean_inc(v_a_833_);
lean_dec_ref_known(v_a_813_, 1);
v_a_834_ = lean_ctor_get(v_a_823_, 0);
lean_inc(v_a_834_);
lean_dec_ref_known(v_a_823_, 1);
v___x_835_ = lean_apply_3(v_h__1_806_, v_a_832_, v_a_833_, v_a_834_);
return v___x_835_;
}
else
{
lean_object* v___x_837_; 
lean_dec_ref_known(v_a_823_, 1);
lean_dec(v_h__1_806_);
if (v_isShared_827_ == 0)
{
lean_ctor_set(v___x_826_, 0, v_a_809_);
v___x_837_ = v___x_826_;
goto v_reusejp_836_;
}
else
{
lean_object* v_reuseFailAlloc_848_; 
v_reuseFailAlloc_848_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_848_, 0, v_a_809_);
lean_ctor_set(v_reuseFailAlloc_848_, 1, v_a_824_);
v___x_837_ = v_reuseFailAlloc_848_;
goto v_reusejp_836_;
}
v_reusejp_836_:
{
lean_object* v___x_839_; 
if (v_isShared_817_ == 0)
{
lean_ctor_set(v___x_816_, 1, v_a_824_);
v___x_839_ = v___x_816_;
goto v_reusejp_838_;
}
else
{
lean_object* v_reuseFailAlloc_847_; 
v_reuseFailAlloc_847_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_847_, 0, v_a_813_);
lean_ctor_set(v_reuseFailAlloc_847_, 1, v_a_824_);
v___x_839_ = v_reuseFailAlloc_847_;
goto v_reusejp_838_;
}
v_reusejp_838_:
{
lean_object* v___x_841_; 
if (v_isShared_830_ == 0)
{
lean_ctor_set(v___x_829_, 0, v___x_839_);
v___x_841_ = v___x_829_;
goto v_reusejp_840_;
}
else
{
lean_object* v_reuseFailAlloc_846_; 
v_reuseFailAlloc_846_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_846_, 0, v___x_839_);
lean_ctor_set(v_reuseFailAlloc_846_, 1, v_tail_821_);
v___x_841_ = v_reuseFailAlloc_846_;
goto v_reusejp_840_;
}
v_reusejp_840_:
{
lean_object* v___x_843_; 
if (v_isShared_820_ == 0)
{
lean_ctor_set(v___x_819_, 1, v___x_841_);
lean_ctor_set(v___x_819_, 0, v___x_837_);
v___x_843_ = v___x_819_;
goto v_reusejp_842_;
}
else
{
lean_object* v_reuseFailAlloc_845_; 
v_reuseFailAlloc_845_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_845_, 0, v___x_837_);
lean_ctor_set(v_reuseFailAlloc_845_, 1, v___x_841_);
v___x_843_ = v_reuseFailAlloc_845_;
goto v_reusejp_842_;
}
v_reusejp_842_:
{
lean_object* v___x_844_; 
v___x_844_ = lean_apply_2(v_h__2_807_, v___x_843_, lean_box(0));
return v___x_844_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_853_; uint8_t v_isShared_854_; uint8_t v_isSharedCheck_862_; 
lean_dec_ref_known(v_a_823_, 1);
lean_dec(v_a_824_);
lean_del_object(v___x_819_);
lean_del_object(v___x_816_);
lean_dec_ref_known(v_a_813_, 1);
lean_dec(v_h__1_806_);
v_isSharedCheck_862_ = !lean_is_exclusive(v_tail_821_);
if (v_isSharedCheck_862_ == 0)
{
lean_object* v_unused_863_; lean_object* v_unused_864_; 
v_unused_863_ = lean_ctor_get(v_tail_821_, 1);
lean_dec(v_unused_863_);
v_unused_864_ = lean_ctor_get(v_tail_821_, 0);
lean_dec(v_unused_864_);
v___x_853_ = v_tail_821_;
v_isShared_854_ = v_isSharedCheck_862_;
goto v_resetjp_852_;
}
else
{
lean_dec(v_tail_821_);
v___x_853_ = lean_box(0);
v_isShared_854_ = v_isSharedCheck_862_;
goto v_resetjp_852_;
}
v_resetjp_852_:
{
lean_object* v___x_856_; 
if (v_isShared_827_ == 0)
{
lean_ctor_set(v___x_826_, 1, v_a_814_);
lean_ctor_set(v___x_826_, 0, v_a_809_);
v___x_856_ = v___x_826_;
goto v_reusejp_855_;
}
else
{
lean_object* v_reuseFailAlloc_861_; 
v_reuseFailAlloc_861_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_861_, 0, v_a_809_);
lean_ctor_set(v_reuseFailAlloc_861_, 1, v_a_814_);
v___x_856_ = v_reuseFailAlloc_861_;
goto v_reusejp_855_;
}
v_reusejp_855_:
{
lean_object* v___x_858_; 
if (v_isShared_854_ == 0)
{
lean_ctor_set(v___x_853_, 1, v_tail_811_);
lean_ctor_set(v___x_853_, 0, v___x_856_);
v___x_858_ = v___x_853_;
goto v_reusejp_857_;
}
else
{
lean_object* v_reuseFailAlloc_860_; 
v_reuseFailAlloc_860_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_860_, 0, v___x_856_);
lean_ctor_set(v_reuseFailAlloc_860_, 1, v_tail_811_);
v___x_858_ = v_reuseFailAlloc_860_;
goto v_reusejp_857_;
}
v_reusejp_857_:
{
lean_object* v___x_859_; 
v___x_859_ = lean_apply_2(v_h__2_807_, v___x_858_, lean_box(0));
return v___x_859_;
}
}
}
}
}
}
else
{
lean_object* v___x_868_; uint8_t v_isShared_869_; uint8_t v_isSharedCheck_883_; 
lean_del_object(v___x_819_);
lean_del_object(v___x_816_);
lean_dec_ref_known(v_a_813_, 1);
lean_dec(v_h__1_806_);
v_isSharedCheck_883_ = !lean_is_exclusive(v_tail_821_);
if (v_isSharedCheck_883_ == 0)
{
lean_object* v_unused_884_; lean_object* v_unused_885_; 
v_unused_884_ = lean_ctor_get(v_tail_821_, 1);
lean_dec(v_unused_884_);
v_unused_885_ = lean_ctor_get(v_tail_821_, 0);
lean_dec(v_unused_885_);
v___x_868_ = v_tail_821_;
v_isShared_869_ = v_isSharedCheck_883_;
goto v_resetjp_867_;
}
else
{
lean_dec(v_tail_821_);
v___x_868_ = lean_box(0);
v_isShared_869_ = v_isSharedCheck_883_;
goto v_resetjp_867_;
}
v_resetjp_867_:
{
lean_object* v___x_871_; uint8_t v_isShared_872_; uint8_t v_isSharedCheck_880_; 
v_isSharedCheck_880_ = !lean_is_exclusive(v_head_822_);
if (v_isSharedCheck_880_ == 0)
{
lean_object* v_unused_881_; lean_object* v_unused_882_; 
v_unused_881_ = lean_ctor_get(v_head_822_, 1);
lean_dec(v_unused_881_);
v_unused_882_ = lean_ctor_get(v_head_822_, 0);
lean_dec(v_unused_882_);
v___x_871_ = v_head_822_;
v_isShared_872_ = v_isSharedCheck_880_;
goto v_resetjp_870_;
}
else
{
lean_dec(v_head_822_);
v___x_871_ = lean_box(0);
v_isShared_872_ = v_isSharedCheck_880_;
goto v_resetjp_870_;
}
v_resetjp_870_:
{
lean_object* v___x_874_; 
if (v_isShared_872_ == 0)
{
lean_ctor_set(v___x_871_, 1, v_a_814_);
lean_ctor_set(v___x_871_, 0, v_a_809_);
v___x_874_ = v___x_871_;
goto v_reusejp_873_;
}
else
{
lean_object* v_reuseFailAlloc_879_; 
v_reuseFailAlloc_879_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_879_, 0, v_a_809_);
lean_ctor_set(v_reuseFailAlloc_879_, 1, v_a_814_);
v___x_874_ = v_reuseFailAlloc_879_;
goto v_reusejp_873_;
}
v_reusejp_873_:
{
lean_object* v___x_876_; 
if (v_isShared_869_ == 0)
{
lean_ctor_set(v___x_868_, 1, v_tail_811_);
lean_ctor_set(v___x_868_, 0, v___x_874_);
v___x_876_ = v___x_868_;
goto v_reusejp_875_;
}
else
{
lean_object* v_reuseFailAlloc_878_; 
v_reuseFailAlloc_878_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_878_, 0, v___x_874_);
lean_ctor_set(v_reuseFailAlloc_878_, 1, v_tail_811_);
v___x_876_ = v_reuseFailAlloc_878_;
goto v_reusejp_875_;
}
v_reusejp_875_:
{
lean_object* v___x_877_; 
v___x_877_ = lean_apply_2(v_h__2_807_, v___x_876_, lean_box(0));
return v___x_877_;
}
}
}
}
}
}
else
{
lean_object* v___x_887_; uint8_t v_isShared_888_; uint8_t v_isSharedCheck_896_; 
lean_dec(v_head_822_);
lean_del_object(v___x_819_);
lean_dec_ref_known(v_a_813_, 1);
lean_dec(v_h__1_806_);
v_isSharedCheck_896_ = !lean_is_exclusive(v_tail_821_);
if (v_isSharedCheck_896_ == 0)
{
lean_object* v_unused_897_; lean_object* v_unused_898_; 
v_unused_897_ = lean_ctor_get(v_tail_821_, 1);
lean_dec(v_unused_897_);
v_unused_898_ = lean_ctor_get(v_tail_821_, 0);
lean_dec(v_unused_898_);
v___x_887_ = v_tail_821_;
v_isShared_888_ = v_isSharedCheck_896_;
goto v_resetjp_886_;
}
else
{
lean_dec(v_tail_821_);
v___x_887_ = lean_box(0);
v_isShared_888_ = v_isSharedCheck_896_;
goto v_resetjp_886_;
}
v_resetjp_886_:
{
lean_object* v___x_890_; 
if (v_isShared_817_ == 0)
{
lean_ctor_set(v___x_816_, 0, v_a_809_);
v___x_890_ = v___x_816_;
goto v_reusejp_889_;
}
else
{
lean_object* v_reuseFailAlloc_895_; 
v_reuseFailAlloc_895_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_895_, 0, v_a_809_);
lean_ctor_set(v_reuseFailAlloc_895_, 1, v_a_814_);
v___x_890_ = v_reuseFailAlloc_895_;
goto v_reusejp_889_;
}
v_reusejp_889_:
{
lean_object* v___x_892_; 
if (v_isShared_888_ == 0)
{
lean_ctor_set(v___x_887_, 1, v_tail_811_);
lean_ctor_set(v___x_887_, 0, v___x_890_);
v___x_892_ = v___x_887_;
goto v_reusejp_891_;
}
else
{
lean_object* v_reuseFailAlloc_894_; 
v_reuseFailAlloc_894_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_894_, 0, v___x_890_);
lean_ctor_set(v_reuseFailAlloc_894_, 1, v_tail_811_);
v___x_892_ = v_reuseFailAlloc_894_;
goto v_reusejp_891_;
}
v_reusejp_891_:
{
lean_object* v___x_893_; 
v___x_893_ = lean_apply_2(v_h__2_807_, v___x_892_, lean_box(0));
return v___x_893_;
}
}
}
}
}
else
{
lean_object* v___x_900_; 
lean_dec(v_tail_821_);
lean_dec_ref_known(v_a_813_, 1);
lean_dec(v_h__1_806_);
if (v_isShared_817_ == 0)
{
lean_ctor_set(v___x_816_, 0, v_a_809_);
v___x_900_ = v___x_816_;
goto v_reusejp_899_;
}
else
{
lean_object* v_reuseFailAlloc_905_; 
v_reuseFailAlloc_905_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_905_, 0, v_a_809_);
lean_ctor_set(v_reuseFailAlloc_905_, 1, v_a_814_);
v___x_900_ = v_reuseFailAlloc_905_;
goto v_reusejp_899_;
}
v_reusejp_899_:
{
lean_object* v___x_902_; 
if (v_isShared_820_ == 0)
{
lean_ctor_set(v___x_819_, 0, v___x_900_);
v___x_902_ = v___x_819_;
goto v_reusejp_901_;
}
else
{
lean_object* v_reuseFailAlloc_904_; 
v_reuseFailAlloc_904_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_904_, 0, v___x_900_);
lean_ctor_set(v_reuseFailAlloc_904_, 1, v_tail_811_);
v___x_902_ = v_reuseFailAlloc_904_;
goto v_reusejp_901_;
}
v_reusejp_901_:
{
lean_object* v___x_903_; 
v___x_903_ = lean_apply_2(v_h__2_807_, v___x_902_, lean_box(0));
return v___x_903_;
}
}
}
}
}
else
{
lean_object* v___x_909_; 
lean_del_object(v___x_816_);
lean_dec(v_a_814_);
lean_dec_ref_known(v_a_813_, 1);
lean_dec_ref_known(v_tail_811_, 2);
lean_dec(v_h__1_806_);
v___x_909_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_909_;
}
}
}
else
{
lean_object* v___x_912_; 
lean_dec(v_a_813_);
lean_dec_ref_known(v_head_812_, 2);
lean_dec_ref_known(v_tail_811_, 2);
lean_dec(v_h__1_806_);
v___x_912_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_912_;
}
}
else
{
lean_object* v___x_913_; 
lean_dec(v_head_812_);
lean_dec_ref_known(v_tail_811_, 2);
lean_dec(v_h__1_806_);
v___x_913_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_913_;
}
}
else
{
lean_object* v___x_914_; 
lean_dec(v_tail_811_);
lean_dec(v_h__1_806_);
v___x_914_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_914_;
}
}
else
{
lean_object* v___x_915_; 
lean_dec(v_h__1_806_);
v___x_915_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_915_;
}
}
else
{
lean_object* v___x_916_; 
lean_dec(v_h__1_806_);
v___x_916_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_916_;
}
}
else
{
lean_object* v___x_917_; 
lean_dec(v_h__1_806_);
v___x_917_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_917_;
}
}
else
{
lean_object* v___x_918_; 
lean_dec(v_h__1_806_);
v___x_918_ = lean_apply_2(v_h__2_807_, v_00_u03c3l_805_, lean_box(0));
return v___x_918_;
}
}
}
LEAN_EXPORT uint8_t l_M8_foldAdd___lam__0(lean_object* v_00_u03c3l_919_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_919_) == 1)
{
lean_object* v_head_920_; 
v_head_920_ = lean_ctor_get(v_00_u03c3l_919_, 0);
if (lean_obj_tag(v_head_920_) == 1)
{
lean_object* v_a_921_; 
v_a_921_ = lean_ctor_get(v_head_920_, 0);
if (lean_obj_tag(v_a_921_) == 0)
{
lean_object* v_a_922_; 
v_a_922_ = lean_ctor_get(v_head_920_, 1);
if (lean_obj_tag(v_a_922_) == 0)
{
lean_object* v_tail_923_; 
v_tail_923_ = lean_ctor_get(v_00_u03c3l_919_, 1);
if (lean_obj_tag(v_tail_923_) == 1)
{
lean_object* v_head_924_; 
v_head_924_ = lean_ctor_get(v_tail_923_, 0);
if (lean_obj_tag(v_head_924_) == 1)
{
lean_object* v_a_925_; 
v_a_925_ = lean_ctor_get(v_head_924_, 0);
if (lean_obj_tag(v_a_925_) == 0)
{
lean_object* v_a_926_; 
v_a_926_ = lean_ctor_get(v_head_924_, 1);
if (lean_obj_tag(v_a_926_) == 0)
{
lean_object* v_tail_927_; 
v_tail_927_ = lean_ctor_get(v_tail_923_, 1);
if (lean_obj_tag(v_tail_927_) == 1)
{
lean_object* v_head_928_; 
v_head_928_ = lean_ctor_get(v_tail_927_, 0);
if (lean_obj_tag(v_head_928_) == 1)
{
lean_object* v_a_929_; 
v_a_929_ = lean_ctor_get(v_head_928_, 0);
if (lean_obj_tag(v_a_929_) == 0)
{
lean_object* v_a_930_; 
v_a_930_ = lean_ctor_get(v_head_928_, 1);
if (lean_obj_tag(v_a_930_) == 0)
{
lean_object* v_tail_931_; 
v_tail_931_ = lean_ctor_get(v_tail_927_, 1);
if (lean_obj_tag(v_tail_931_) == 0)
{
lean_object* v_a_932_; lean_object* v_a_933_; lean_object* v_a_934_; lean_object* v___x_935_; lean_object* v___x_936_; lean_object* v___x_937_; lean_object* v___x_938_; lean_object* v___x_939_; lean_object* v___x_940_; uint8_t v___x_941_; 
v_a_932_ = lean_ctor_get(v_a_921_, 0);
v_a_933_ = lean_ctor_get(v_a_925_, 0);
v_a_934_ = lean_ctor_get(v_a_929_, 0);
v___x_935_ = lean_unsigned_to_nat(256u);
v___x_936_ = lean_nat_mod(v_a_934_, v___x_935_);
v___x_937_ = lean_nat_mod(v_a_932_, v___x_935_);
v___x_938_ = lean_nat_mod(v_a_933_, v___x_935_);
v___x_939_ = lean_nat_add(v___x_937_, v___x_938_);
lean_dec(v___x_938_);
lean_dec(v___x_937_);
v___x_940_ = lean_nat_mod(v___x_939_, v___x_935_);
lean_dec(v___x_939_);
v___x_941_ = lean_nat_dec_eq(v___x_936_, v___x_940_);
lean_dec(v___x_940_);
lean_dec(v___x_936_);
return v___x_941_;
}
else
{
uint8_t v___x_942_; 
v___x_942_ = 0;
return v___x_942_;
}
}
else
{
uint8_t v___x_943_; 
v___x_943_ = 0;
return v___x_943_;
}
}
else
{
uint8_t v___x_944_; 
v___x_944_ = 0;
return v___x_944_;
}
}
else
{
uint8_t v___x_945_; 
v___x_945_ = 0;
return v___x_945_;
}
}
else
{
uint8_t v___x_946_; 
v___x_946_ = 0;
return v___x_946_;
}
}
else
{
uint8_t v___x_947_; 
v___x_947_ = 0;
return v___x_947_;
}
}
else
{
uint8_t v___x_948_; 
v___x_948_ = 0;
return v___x_948_;
}
}
else
{
uint8_t v___x_949_; 
v___x_949_ = 0;
return v___x_949_;
}
}
else
{
uint8_t v___x_950_; 
v___x_950_ = 0;
return v___x_950_;
}
}
else
{
uint8_t v___x_951_; 
v___x_951_ = 0;
return v___x_951_;
}
}
else
{
uint8_t v___x_952_; 
v___x_952_ = 0;
return v___x_952_;
}
}
else
{
uint8_t v___x_953_; 
v___x_953_ = 0;
return v___x_953_;
}
}
else
{
uint8_t v___x_954_; 
v___x_954_ = 0;
return v___x_954_;
}
}
}
LEAN_EXPORT lean_object* l_M8_foldAdd___lam__0___boxed(lean_object* v_00_u03c3l_955_){
_start:
{
uint8_t v_res_956_; lean_object* v_r_957_; 
v_res_956_ = l_M8_foldAdd___lam__0(v_00_u03c3l_955_);
lean_dec(v_00_u03c3l_955_);
v_r_957_ = lean_box(v_res_956_);
return v_r_957_;
}
}
static lean_object* _init_l_M8_foldAdd___closed__1(void){
_start:
{
lean_object* v___f_959_; lean_object* v___x_960_; lean_object* v___x_961_; lean_object* v___x_962_; 
v___f_959_ = ((lean_object*)(l_M8_foldAdd___closed__0));
v___x_960_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_961_ = lean_obj_once(&l_M8_addComm___closed__2, &l_M8_addComm___closed__2_once, _init_l_M8_addComm___closed__2);
v___x_962_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_962_, 0, v___x_961_);
lean_ctor_set(v___x_962_, 1, v___x_960_);
lean_ctor_set(v___x_962_, 2, v___f_959_);
return v___x_962_;
}
}
static lean_object* _init_l_M8_foldAdd(void){
_start:
{
lean_object* v___x_963_; 
v___x_963_ = lean_obj_once(&l_M8_foldAdd___closed__1, &l_M8_foldAdd___closed__1_once, _init_l_M8_foldAdd___closed__1);
return v___x_963_;
}
}
LEAN_EXPORT uint8_t l_M8_foldMul___lam__0(lean_object* v_00_u03c3l_964_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_964_) == 1)
{
lean_object* v_head_965_; 
v_head_965_ = lean_ctor_get(v_00_u03c3l_964_, 0);
if (lean_obj_tag(v_head_965_) == 1)
{
lean_object* v_a_966_; 
v_a_966_ = lean_ctor_get(v_head_965_, 0);
if (lean_obj_tag(v_a_966_) == 0)
{
lean_object* v_a_967_; 
v_a_967_ = lean_ctor_get(v_head_965_, 1);
if (lean_obj_tag(v_a_967_) == 0)
{
lean_object* v_tail_968_; 
v_tail_968_ = lean_ctor_get(v_00_u03c3l_964_, 1);
if (lean_obj_tag(v_tail_968_) == 1)
{
lean_object* v_head_969_; 
v_head_969_ = lean_ctor_get(v_tail_968_, 0);
if (lean_obj_tag(v_head_969_) == 1)
{
lean_object* v_a_970_; 
v_a_970_ = lean_ctor_get(v_head_969_, 0);
if (lean_obj_tag(v_a_970_) == 0)
{
lean_object* v_a_971_; 
v_a_971_ = lean_ctor_get(v_head_969_, 1);
if (lean_obj_tag(v_a_971_) == 0)
{
lean_object* v_tail_972_; 
v_tail_972_ = lean_ctor_get(v_tail_968_, 1);
if (lean_obj_tag(v_tail_972_) == 1)
{
lean_object* v_head_973_; 
v_head_973_ = lean_ctor_get(v_tail_972_, 0);
if (lean_obj_tag(v_head_973_) == 1)
{
lean_object* v_a_974_; 
v_a_974_ = lean_ctor_get(v_head_973_, 0);
if (lean_obj_tag(v_a_974_) == 0)
{
lean_object* v_a_975_; 
v_a_975_ = lean_ctor_get(v_head_973_, 1);
if (lean_obj_tag(v_a_975_) == 0)
{
lean_object* v_tail_976_; 
v_tail_976_ = lean_ctor_get(v_tail_972_, 1);
if (lean_obj_tag(v_tail_976_) == 0)
{
lean_object* v_a_977_; lean_object* v_a_978_; lean_object* v_a_979_; lean_object* v___x_980_; lean_object* v___x_981_; lean_object* v___x_982_; lean_object* v___x_983_; lean_object* v___x_984_; lean_object* v___x_985_; uint8_t v___x_986_; 
v_a_977_ = lean_ctor_get(v_a_966_, 0);
v_a_978_ = lean_ctor_get(v_a_970_, 0);
v_a_979_ = lean_ctor_get(v_a_974_, 0);
v___x_980_ = lean_unsigned_to_nat(256u);
v___x_981_ = lean_nat_mod(v_a_979_, v___x_980_);
v___x_982_ = lean_nat_mod(v_a_977_, v___x_980_);
v___x_983_ = lean_nat_mod(v_a_978_, v___x_980_);
v___x_984_ = lean_nat_mul(v___x_982_, v___x_983_);
lean_dec(v___x_983_);
lean_dec(v___x_982_);
v___x_985_ = lean_nat_mod(v___x_984_, v___x_980_);
lean_dec(v___x_984_);
v___x_986_ = lean_nat_dec_eq(v___x_981_, v___x_985_);
lean_dec(v___x_985_);
lean_dec(v___x_981_);
return v___x_986_;
}
else
{
uint8_t v___x_987_; 
v___x_987_ = 0;
return v___x_987_;
}
}
else
{
uint8_t v___x_988_; 
v___x_988_ = 0;
return v___x_988_;
}
}
else
{
uint8_t v___x_989_; 
v___x_989_ = 0;
return v___x_989_;
}
}
else
{
uint8_t v___x_990_; 
v___x_990_ = 0;
return v___x_990_;
}
}
else
{
uint8_t v___x_991_; 
v___x_991_ = 0;
return v___x_991_;
}
}
else
{
uint8_t v___x_992_; 
v___x_992_ = 0;
return v___x_992_;
}
}
else
{
uint8_t v___x_993_; 
v___x_993_ = 0;
return v___x_993_;
}
}
else
{
uint8_t v___x_994_; 
v___x_994_ = 0;
return v___x_994_;
}
}
else
{
uint8_t v___x_995_; 
v___x_995_ = 0;
return v___x_995_;
}
}
else
{
uint8_t v___x_996_; 
v___x_996_ = 0;
return v___x_996_;
}
}
else
{
uint8_t v___x_997_; 
v___x_997_ = 0;
return v___x_997_;
}
}
else
{
uint8_t v___x_998_; 
v___x_998_ = 0;
return v___x_998_;
}
}
else
{
uint8_t v___x_999_; 
v___x_999_ = 0;
return v___x_999_;
}
}
}
LEAN_EXPORT lean_object* l_M8_foldMul___lam__0___boxed(lean_object* v_00_u03c3l_1000_){
_start:
{
uint8_t v_res_1001_; lean_object* v_r_1002_; 
v_res_1001_ = l_M8_foldMul___lam__0(v_00_u03c3l_1000_);
lean_dec(v_00_u03c3l_1000_);
v_r_1002_ = lean_box(v_res_1001_);
return v_r_1002_;
}
}
static lean_object* _init_l_M8_foldMul___closed__1(void){
_start:
{
lean_object* v___f_1004_; lean_object* v___x_1005_; lean_object* v___x_1006_; lean_object* v___x_1007_; 
v___f_1004_ = ((lean_object*)(l_M8_foldMul___closed__0));
v___x_1005_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_1006_ = lean_obj_once(&l_M8_mulComm___closed__0, &l_M8_mulComm___closed__0_once, _init_l_M8_mulComm___closed__0);
v___x_1007_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1007_, 0, v___x_1006_);
lean_ctor_set(v___x_1007_, 1, v___x_1005_);
lean_ctor_set(v___x_1007_, 2, v___f_1004_);
return v___x_1007_;
}
}
static lean_object* _init_l_M8_foldMul(void){
_start:
{
lean_object* v___x_1008_; 
v___x_1008_ = lean_obj_once(&l_M8_foldMul___closed__1, &l_M8_foldMul___closed__1_once, _init_l_M8_foldMul___closed__1);
return v___x_1008_;
}
}
LEAN_EXPORT uint8_t l_M8_foldLt___lam__0(lean_object* v___x_1009_, lean_object* v___x_1010_, lean_object* v_00_u03c3l_1011_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1011_) == 1)
{
lean_object* v_head_1012_; 
v_head_1012_ = lean_ctor_get(v_00_u03c3l_1011_, 0);
if (lean_obj_tag(v_head_1012_) == 1)
{
lean_object* v_a_1013_; 
v_a_1013_ = lean_ctor_get(v_head_1012_, 0);
if (lean_obj_tag(v_a_1013_) == 0)
{
lean_object* v_a_1014_; 
v_a_1014_ = lean_ctor_get(v_head_1012_, 1);
if (lean_obj_tag(v_a_1014_) == 0)
{
lean_object* v_tail_1015_; 
v_tail_1015_ = lean_ctor_get(v_00_u03c3l_1011_, 1);
if (lean_obj_tag(v_tail_1015_) == 1)
{
lean_object* v_head_1016_; 
v_head_1016_ = lean_ctor_get(v_tail_1015_, 0);
if (lean_obj_tag(v_head_1016_) == 1)
{
lean_object* v_a_1017_; 
v_a_1017_ = lean_ctor_get(v_head_1016_, 0);
if (lean_obj_tag(v_a_1017_) == 0)
{
lean_object* v_a_1018_; 
v_a_1018_ = lean_ctor_get(v_head_1016_, 1);
if (lean_obj_tag(v_a_1018_) == 0)
{
lean_object* v_tail_1019_; 
v_tail_1019_ = lean_ctor_get(v_tail_1015_, 1);
if (lean_obj_tag(v_tail_1019_) == 1)
{
lean_object* v_head_1020_; 
v_head_1020_ = lean_ctor_get(v_tail_1019_, 0);
if (lean_obj_tag(v_head_1020_) == 1)
{
lean_object* v_a_1021_; 
v_a_1021_ = lean_ctor_get(v_head_1020_, 0);
if (lean_obj_tag(v_a_1021_) == 0)
{
lean_object* v_a_1022_; 
v_a_1022_ = lean_ctor_get(v_head_1020_, 1);
if (lean_obj_tag(v_a_1022_) == 0)
{
lean_object* v_tail_1023_; 
v_tail_1023_ = lean_ctor_get(v_tail_1019_, 1);
if (lean_obj_tag(v_tail_1023_) == 0)
{
lean_object* v_a_1024_; lean_object* v_a_1025_; lean_object* v_a_1026_; lean_object* v___x_1027_; lean_object* v___x_1028_; lean_object* v___x_1029_; lean_object* v___x_1030_; uint8_t v___x_1031_; 
v_a_1024_ = lean_ctor_get(v_a_1013_, 0);
v_a_1025_ = lean_ctor_get(v_a_1017_, 0);
v_a_1026_ = lean_ctor_get(v_a_1021_, 0);
v___x_1027_ = lean_unsigned_to_nat(256u);
v___x_1028_ = lean_nat_mod(v_a_1026_, v___x_1027_);
v___x_1029_ = lean_nat_mod(v_a_1024_, v___x_1027_);
v___x_1030_ = lean_nat_mod(v_a_1025_, v___x_1027_);
v___x_1031_ = lean_nat_dec_lt(v___x_1029_, v___x_1030_);
lean_dec(v___x_1030_);
lean_dec(v___x_1029_);
if (v___x_1031_ == 0)
{
uint8_t v___x_1032_; 
v___x_1032_ = lean_nat_dec_eq(v___x_1028_, v___x_1009_);
lean_dec(v___x_1028_);
return v___x_1032_;
}
else
{
uint8_t v___x_1033_; 
v___x_1033_ = lean_nat_dec_eq(v___x_1028_, v___x_1010_);
lean_dec(v___x_1028_);
return v___x_1033_;
}
}
else
{
uint8_t v___x_1034_; 
v___x_1034_ = 0;
return v___x_1034_;
}
}
else
{
uint8_t v___x_1035_; 
v___x_1035_ = 0;
return v___x_1035_;
}
}
else
{
uint8_t v___x_1036_; 
v___x_1036_ = 0;
return v___x_1036_;
}
}
else
{
uint8_t v___x_1037_; 
v___x_1037_ = 0;
return v___x_1037_;
}
}
else
{
uint8_t v___x_1038_; 
v___x_1038_ = 0;
return v___x_1038_;
}
}
else
{
uint8_t v___x_1039_; 
v___x_1039_ = 0;
return v___x_1039_;
}
}
else
{
uint8_t v___x_1040_; 
v___x_1040_ = 0;
return v___x_1040_;
}
}
else
{
uint8_t v___x_1041_; 
v___x_1041_ = 0;
return v___x_1041_;
}
}
else
{
uint8_t v___x_1042_; 
v___x_1042_ = 0;
return v___x_1042_;
}
}
else
{
uint8_t v___x_1043_; 
v___x_1043_ = 0;
return v___x_1043_;
}
}
else
{
uint8_t v___x_1044_; 
v___x_1044_ = 0;
return v___x_1044_;
}
}
else
{
uint8_t v___x_1045_; 
v___x_1045_ = 0;
return v___x_1045_;
}
}
else
{
uint8_t v___x_1046_; 
v___x_1046_ = 0;
return v___x_1046_;
}
}
}
LEAN_EXPORT lean_object* l_M8_foldLt___lam__0___boxed(lean_object* v___x_1047_, lean_object* v___x_1048_, lean_object* v_00_u03c3l_1049_){
_start:
{
uint8_t v_res_1050_; lean_object* v_r_1051_; 
v_res_1050_ = l_M8_foldLt___lam__0(v___x_1047_, v___x_1048_, v_00_u03c3l_1049_);
lean_dec(v_00_u03c3l_1049_);
lean_dec(v___x_1048_);
lean_dec(v___x_1047_);
v_r_1051_ = lean_box(v_res_1050_);
return v_r_1051_;
}
}
static lean_object* _init_l_M8_foldLt___closed__1(void){
_start:
{
lean_object* v___x_1055_; lean_object* v___x_1056_; lean_object* v___x_1057_; 
v___x_1055_ = ((lean_object*)(l_M8_addComm___closed__1));
v___x_1056_ = ((lean_object*)(l_M8_addComm___closed__0));
v___x_1057_ = l_M8_tlt(v___x_1056_, v___x_1055_);
return v___x_1057_;
}
}
static lean_object* _init_l_M8_foldLt___closed__2(void){
_start:
{
lean_object* v___f_1058_; lean_object* v___x_1059_; lean_object* v___x_1060_; lean_object* v___x_1061_; 
v___f_1058_ = ((lean_object*)(l_M8_foldLt___closed__0));
v___x_1059_ = ((lean_object*)(l_M8_addAssoc___closed__0));
v___x_1060_ = lean_obj_once(&l_M8_foldLt___closed__1, &l_M8_foldLt___closed__1_once, _init_l_M8_foldLt___closed__1);
v___x_1061_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1061_, 0, v___x_1060_);
lean_ctor_set(v___x_1061_, 1, v___x_1059_);
lean_ctor_set(v___x_1061_, 2, v___f_1058_);
return v___x_1061_;
}
}
static lean_object* _init_l_M8_foldLt(void){
_start:
{
lean_object* v___x_1062_; 
v___x_1062_ = lean_obj_once(&l_M8_foldLt___closed__2, &l_M8_foldLt___closed__2_once, _init_l_M8_foldLt___closed__2);
return v___x_1062_;
}
}
static lean_object* _init_l_M8_rules___closed__0(void){
_start:
{
lean_object* v___x_1063_; lean_object* v___x_1064_; lean_object* v___x_1065_; lean_object* v___x_1066_; lean_object* v___x_1067_; lean_object* v___x_1068_; lean_object* v___x_1069_; lean_object* v___x_1070_; lean_object* v___x_1071_; lean_object* v___x_1072_; lean_object* v___x_1073_; lean_object* v___x_1074_; lean_object* v___x_1075_; lean_object* v___x_1076_; lean_object* v___x_1077_; lean_object* v___x_1078_; lean_object* v___x_1079_; lean_object* v___x_1080_; lean_object* v___x_1081_; lean_object* v___x_1082_; lean_object* v___x_1083_; lean_object* v___x_1084_; lean_object* v___x_1085_; lean_object* v___x_1086_; lean_object* v___x_1087_; lean_object* v___x_1088_; lean_object* v___x_1089_; lean_object* v___x_1090_; lean_object* v___x_1091_; lean_object* v___x_1092_; lean_object* v___x_1093_; lean_object* v___x_1094_; lean_object* v___x_1095_; lean_object* v___x_1096_; lean_object* v___x_1097_; lean_object* v___x_1098_; lean_object* v___x_1099_; lean_object* v___x_1100_; lean_object* v___x_1101_; lean_object* v___x_1102_; lean_object* v___x_1103_; lean_object* v___x_1104_; 
v___x_1063_ = l_M8_iteIteElse;
v___x_1064_ = l_M8_iteIte;
v___x_1065_ = l_M8_iteMulR;
v___x_1066_ = l_M8_iteMulL;
v___x_1067_ = l_M8_iteAddR;
v___x_1068_ = l_M8_iteAddL;
v___x_1069_ = l_M8_foldLt;
v___x_1070_ = l_M8_foldMul;
v___x_1071_ = l_M8_foldAdd;
v___x_1072_ = l_M8_iteNonzero;
v___x_1073_ = l_M8_iteZero;
v___x_1074_ = l_M8_iteSame;
v___x_1075_ = l_M8_mulOne;
v___x_1076_ = l_M8_addZero;
v___x_1077_ = l_M8_mulZero;
v___x_1078_ = l_M8_distrib;
v___x_1079_ = l_M8_mulAssoc;
v___x_1080_ = l_M8_mulComm;
v___x_1081_ = l_M8_addAssoc;
v___x_1082_ = l_M8_addComm;
v___x_1083_ = lean_unsigned_to_nat(20u);
v___x_1084_ = lean_mk_empty_array_with_capacity(v___x_1083_);
v___x_1085_ = lean_array_push(v___x_1084_, v___x_1082_);
v___x_1086_ = lean_array_push(v___x_1085_, v___x_1081_);
v___x_1087_ = lean_array_push(v___x_1086_, v___x_1080_);
v___x_1088_ = lean_array_push(v___x_1087_, v___x_1079_);
v___x_1089_ = lean_array_push(v___x_1088_, v___x_1078_);
v___x_1090_ = lean_array_push(v___x_1089_, v___x_1077_);
v___x_1091_ = lean_array_push(v___x_1090_, v___x_1076_);
v___x_1092_ = lean_array_push(v___x_1091_, v___x_1075_);
v___x_1093_ = lean_array_push(v___x_1092_, v___x_1074_);
v___x_1094_ = lean_array_push(v___x_1093_, v___x_1073_);
v___x_1095_ = lean_array_push(v___x_1094_, v___x_1072_);
v___x_1096_ = lean_array_push(v___x_1095_, v___x_1071_);
v___x_1097_ = lean_array_push(v___x_1096_, v___x_1070_);
v___x_1098_ = lean_array_push(v___x_1097_, v___x_1069_);
v___x_1099_ = lean_array_push(v___x_1098_, v___x_1068_);
v___x_1100_ = lean_array_push(v___x_1099_, v___x_1067_);
v___x_1101_ = lean_array_push(v___x_1100_, v___x_1066_);
v___x_1102_ = lean_array_push(v___x_1101_, v___x_1065_);
v___x_1103_ = lean_array_push(v___x_1102_, v___x_1064_);
v___x_1104_ = lean_array_push(v___x_1103_, v___x_1063_);
return v___x_1104_;
}
}
static lean_object* _init_l_M8_rules(void){
_start:
{
lean_object* v___x_1105_; 
v___x_1105_ = lean_obj_once(&l_M8_rules___closed__0, &l_M8_rules___closed__0_once, _init_l_M8_rules___closed__0);
return v___x_1105_;
}
}
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1_spec__3(lean_object* v_x_1106_, lean_object* v_x_1107_){
_start:
{
if (lean_obj_tag(v_x_1106_) == 0)
{
if (lean_obj_tag(v_x_1107_) == 0)
{
uint8_t v___x_1108_; 
v___x_1108_ = 1;
return v___x_1108_;
}
else
{
uint8_t v___x_1109_; 
v___x_1109_ = 0;
return v___x_1109_;
}
}
else
{
if (lean_obj_tag(v_x_1107_) == 0)
{
uint8_t v___x_1110_; 
v___x_1110_ = 0;
return v___x_1110_;
}
else
{
lean_object* v_head_1111_; lean_object* v_tail_1112_; lean_object* v_head_1113_; lean_object* v_tail_1114_; uint8_t v___x_1115_; 
v_head_1111_ = lean_ctor_get(v_x_1106_, 0);
v_tail_1112_ = lean_ctor_get(v_x_1106_, 1);
v_head_1113_ = lean_ctor_get(v_x_1107_, 0);
v_tail_1114_ = lean_ctor_get(v_x_1107_, 1);
v___x_1115_ = l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(v_head_1111_, v_head_1113_);
if (v___x_1115_ == 0)
{
return v___x_1115_;
}
else
{
v_x_1106_ = v_tail_1112_;
v_x_1107_ = v_tail_1114_;
goto _start;
}
}
}
}
}
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(lean_object* v_x_1117_, lean_object* v_x_1118_){
_start:
{
if (lean_obj_tag(v_x_1117_) == 0)
{
if (lean_obj_tag(v_x_1118_) == 0)
{
lean_object* v_a_1119_; lean_object* v_a_1120_; uint8_t v___x_1121_; 
v_a_1119_ = lean_ctor_get(v_x_1117_, 0);
v_a_1120_ = lean_ctor_get(v_x_1118_, 0);
v___x_1121_ = lean_nat_dec_eq(v_a_1119_, v_a_1120_);
return v___x_1121_;
}
else
{
uint8_t v___x_1122_; 
v___x_1122_ = 0;
return v___x_1122_;
}
}
else
{
if (lean_obj_tag(v_x_1118_) == 0)
{
uint8_t v___x_1123_; 
v___x_1123_ = 0;
return v___x_1123_;
}
else
{
lean_object* v_a_1124_; lean_object* v_a_1125_; lean_object* v_a_1126_; lean_object* v_a_1127_; uint8_t v___x_1128_; 
v_a_1124_ = lean_ctor_get(v_x_1117_, 0);
v_a_1125_ = lean_ctor_get(v_x_1117_, 1);
v_a_1126_ = lean_ctor_get(v_x_1118_, 0);
v_a_1127_ = lean_ctor_get(v_x_1118_, 1);
v___x_1128_ = l_M8_instDecidableEqOp_decEq(v_a_1124_, v_a_1126_);
if (v___x_1128_ == 0)
{
return v___x_1128_;
}
else
{
uint8_t v___x_1129_; 
v___x_1129_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1_spec__3(v_a_1125_, v_a_1127_);
return v___x_1129_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1___boxed(lean_object* v_x_1130_, lean_object* v_x_1131_){
_start:
{
uint8_t v_res_1132_; lean_object* v_r_1133_; 
v_res_1132_ = l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(v_x_1130_, v_x_1131_);
lean_dec_ref(v_x_1131_);
lean_dec_ref(v_x_1130_);
v_r_1133_ = lean_box(v_res_1132_);
return v_r_1133_;
}
}
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1_spec__3___boxed(lean_object* v_x_1134_, lean_object* v_x_1135_){
_start:
{
uint8_t v_res_1136_; lean_object* v_r_1137_; 
v_res_1136_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1_spec__3(v_x_1134_, v_x_1135_);
lean_dec(v_x_1135_);
lean_dec(v_x_1134_);
v_r_1137_ = lean_box(v_res_1136_);
return v_r_1137_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___redArg(lean_object* v_R_1138_, lean_object* v_t_1139_, lean_object* v_st_1140_){
_start:
{
lean_object* v_rule_1141_; uint8_t v_fwd_1142_; lean_object* v_00_u03c3_1143_; lean_object* v_path_1144_; lean_object* v___x_1145_; uint8_t v___x_1146_; 
v_rule_1141_ = lean_ctor_get(v_st_1140_, 0);
lean_inc(v_rule_1141_);
v_fwd_1142_ = lean_ctor_get_uint8(v_st_1140_, sizeof(void*)*3);
v_00_u03c3_1143_ = lean_ctor_get(v_st_1140_, 1);
lean_inc(v_00_u03c3_1143_);
v_path_1144_ = lean_ctor_get(v_st_1140_, 2);
lean_inc(v_path_1144_);
lean_dec_ref(v_st_1140_);
v___x_1145_ = lean_array_get_size(v_R_1138_);
v___x_1146_ = lean_nat_dec_lt(v_rule_1141_, v___x_1145_);
if (v___x_1146_ == 0)
{
lean_object* v___x_1147_; 
lean_dec(v_path_1144_);
lean_dec(v_00_u03c3_1143_);
lean_dec(v_rule_1141_);
lean_dec_ref(v_t_1139_);
v___x_1147_ = lean_box(0);
return v___x_1147_;
}
else
{
lean_object* v___x_1148_; lean_object* v___y_1150_; lean_object* v___y_1151_; lean_object* v___y_1165_; 
v___x_1148_ = lean_array_fget_borrowed(v_R_1138_, v_rule_1141_);
lean_dec(v_rule_1141_);
if (v_fwd_1142_ == 0)
{
lean_object* v_rhs_1168_; 
v_rhs_1168_ = lean_ctor_get(v___x_1148_, 1);
lean_inc_ref(v_rhs_1168_);
v___y_1165_ = v_rhs_1168_;
goto v___jp_1164_;
}
else
{
lean_object* v_lhs_1169_; 
v_lhs_1169_ = lean_ctor_get(v___x_1148_, 0);
lean_inc_ref(v_lhs_1169_);
v___y_1165_ = v_lhs_1169_;
goto v___jp_1164_;
}
v___jp_1149_:
{
lean_object* v_chk_1152_; lean_object* v___x_1153_; uint8_t v___x_1154_; 
v_chk_1152_ = lean_ctor_get(v___x_1148_, 2);
lean_inc_ref(v_chk_1152_);
lean_inc(v_00_u03c3_1143_);
v___x_1153_ = lean_apply_1(v_chk_1152_, v_00_u03c3_1143_);
v___x_1154_ = lean_unbox(v___x_1153_);
if (v___x_1154_ == 0)
{
lean_object* v___x_1155_; 
lean_dec_ref(v___y_1151_);
lean_dec_ref(v___y_1150_);
lean_dec(v_path_1144_);
lean_dec(v_00_u03c3_1143_);
lean_dec_ref(v_t_1139_);
v___x_1155_ = lean_box(0);
return v___x_1155_;
}
else
{
lean_object* v___x_1156_; 
lean_inc(v_path_1144_);
lean_inc_ref(v_t_1139_);
v___x_1156_ = l_Kernel_getAt___redArg(v_t_1139_, v_path_1144_);
if (lean_obj_tag(v___x_1156_) == 0)
{
lean_dec_ref(v___y_1151_);
lean_dec_ref(v___y_1150_);
lean_dec(v_path_1144_);
lean_dec(v_00_u03c3_1143_);
lean_dec_ref(v_t_1139_);
return v___x_1156_;
}
else
{
lean_object* v_val_1157_; lean_object* v___x_1158_; lean_object* v___x_1159_; uint8_t v___x_1160_; 
v_val_1157_ = lean_ctor_get(v___x_1156_, 0);
lean_inc(v_val_1157_);
lean_dec_ref_known(v___x_1156_, 1);
v___x_1158_ = lean_alloc_closure((void*)(l_Kernel_sub___boxed), 3, 2);
lean_closure_set(v___x_1158_, 0, lean_box(0));
lean_closure_set(v___x_1158_, 1, v_00_u03c3_1143_);
lean_inc_ref(v___x_1158_);
v___x_1159_ = l_Kernel_subst___redArg(v___x_1158_, v___y_1150_);
v___x_1160_ = l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(v_val_1157_, v___x_1159_);
lean_dec_ref(v___x_1159_);
lean_dec(v_val_1157_);
if (v___x_1160_ == 0)
{
lean_object* v___x_1161_; 
lean_dec_ref(v___x_1158_);
lean_dec_ref(v___y_1151_);
lean_dec(v_path_1144_);
lean_dec_ref(v_t_1139_);
v___x_1161_ = lean_box(0);
return v___x_1161_;
}
else
{
lean_object* v___x_1162_; lean_object* v___x_1163_; 
v___x_1162_ = l_Kernel_subst___redArg(v___x_1158_, v___y_1151_);
v___x_1163_ = l_Kernel_replaceAt___redArg(v_t_1139_, v_path_1144_, v___x_1162_);
return v___x_1163_;
}
}
}
}
v___jp_1164_:
{
if (v_fwd_1142_ == 0)
{
lean_object* v_lhs_1166_; 
v_lhs_1166_ = lean_ctor_get(v___x_1148_, 0);
lean_inc_ref(v_lhs_1166_);
v___y_1150_ = v___y_1165_;
v___y_1151_ = v_lhs_1166_;
goto v___jp_1149_;
}
else
{
lean_object* v_rhs_1167_; 
v_rhs_1167_ = lean_ctor_get(v___x_1148_, 1);
lean_inc_ref(v_rhs_1167_);
v___y_1150_ = v___y_1165_;
v___y_1151_ = v_rhs_1167_;
goto v___jp_1149_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object* v_R_1170_, lean_object* v_t_1171_, lean_object* v_st_1172_){
_start:
{
lean_object* v_res_1173_; 
v_res_1173_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___redArg(v_R_1170_, v_t_1171_, v_st_1172_);
lean_dec_ref(v_R_1170_);
return v_res_1173_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___redArg(lean_object* v_Th_1174_, lean_object* v_R_1175_, lean_object* v_x_1176_, lean_object* v_x_1177_){
_start:
{
if (lean_obj_tag(v_x_1177_) == 0)
{
lean_object* v___x_1178_; 
v___x_1178_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_1178_, 0, v_x_1176_);
return v___x_1178_;
}
else
{
lean_object* v_head_1179_; lean_object* v_tail_1180_; lean_object* v___x_1181_; 
v_head_1179_ = lean_ctor_get(v_x_1177_, 0);
lean_inc(v_head_1179_);
v_tail_1180_ = lean_ctor_get(v_x_1177_, 1);
lean_inc(v_tail_1180_);
lean_dec_ref_known(v_x_1177_, 2);
v___x_1181_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___redArg(v_R_1175_, v_x_1176_, v_head_1179_);
if (lean_obj_tag(v___x_1181_) == 0)
{
lean_dec(v_tail_1180_);
return v___x_1181_;
}
else
{
lean_object* v_val_1182_; 
v_val_1182_ = lean_ctor_get(v___x_1181_, 0);
lean_inc(v_val_1182_);
lean_dec_ref_known(v___x_1181_, 1);
v_x_1176_ = v_val_1182_;
v_x_1177_ = v_tail_1180_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___redArg___boxed(lean_object* v_Th_1184_, lean_object* v_R_1185_, lean_object* v_x_1186_, lean_object* v_x_1187_){
_start:
{
lean_object* v_res_1188_; 
v_res_1188_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___redArg(v_Th_1184_, v_R_1185_, v_x_1186_, v_x_1187_);
lean_dec_ref(v_R_1185_);
lean_dec(v_Th_1184_);
return v_res_1188_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00M8_check_spec__0___redArg(lean_object* v_Th_1189_, lean_object* v_R_1190_, lean_object* v_t1_1191_, lean_object* v_t2_1192_, lean_object* v_sts_1193_){
_start:
{
lean_object* v___x_1194_; 
v___x_1194_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___redArg(v_Th_1189_, v_R_1190_, v_t1_1191_, v_sts_1193_);
if (lean_obj_tag(v___x_1194_) == 0)
{
uint8_t v___x_1195_; 
v___x_1195_ = 0;
return v___x_1195_;
}
else
{
lean_object* v_val_1196_; uint8_t v___x_1197_; 
v_val_1196_ = lean_ctor_get(v___x_1194_, 0);
lean_inc(v_val_1196_);
lean_dec_ref_known(v___x_1194_, 1);
v___x_1197_ = l_Kernel_beq___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__1(v_val_1196_, v_t2_1192_);
lean_dec(v_val_1196_);
return v___x_1197_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00M8_check_spec__0___redArg___boxed(lean_object* v_Th_1198_, lean_object* v_R_1199_, lean_object* v_t1_1200_, lean_object* v_t2_1201_, lean_object* v_sts_1202_){
_start:
{
uint8_t v_res_1203_; lean_object* v_r_1204_; 
v_res_1203_ = l_Kernel_checkEq___at___00M8_check_spec__0___redArg(v_Th_1198_, v_R_1199_, v_t1_1200_, v_t2_1201_, v_sts_1202_);
lean_dec_ref(v_t2_1201_);
lean_dec_ref(v_R_1199_);
lean_dec(v_Th_1198_);
v_r_1204_ = lean_box(v_res_1203_);
return v_r_1204_;
}
}
LEAN_EXPORT uint8_t l_M8_check(lean_object* v_t1_1205_, lean_object* v_t2_1206_, lean_object* v_sts_1207_){
_start:
{
lean_object* v___x_1208_; lean_object* v___x_1209_; uint8_t v___x_1210_; 
v___x_1208_ = ((lean_object*)(l_M8_Th___closed__0));
v___x_1209_ = l_M8_rules;
v___x_1210_ = l_Kernel_checkEq___at___00M8_check_spec__0___redArg(v___x_1208_, v___x_1209_, v_t1_1205_, v_t2_1206_, v_sts_1207_);
return v___x_1210_;
}
}
LEAN_EXPORT lean_object* l_M8_check___boxed(lean_object* v_t1_1211_, lean_object* v_t2_1212_, lean_object* v_sts_1213_){
_start:
{
uint8_t v_res_1214_; lean_object* v_r_1215_; 
v_res_1214_ = l_M8_check(v_t1_1211_, v_t2_1212_, v_sts_1213_);
lean_dec_ref(v_t2_1212_);
v_r_1215_ = lean_box(v_res_1214_);
return v_r_1215_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00M8_check_spec__0(lean_object* v_V_1216_, lean_object* v_Th_1217_, lean_object* v_R_1218_, lean_object* v_t1_1219_, lean_object* v_t2_1220_, lean_object* v_sts_1221_){
_start:
{
uint8_t v___x_1222_; 
v___x_1222_ = l_Kernel_checkEq___at___00M8_check_spec__0___redArg(v_Th_1217_, v_R_1218_, v_t1_1219_, v_t2_1220_, v_sts_1221_);
return v___x_1222_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00M8_check_spec__0___boxed(lean_object* v_V_1223_, lean_object* v_Th_1224_, lean_object* v_R_1225_, lean_object* v_t1_1226_, lean_object* v_t2_1227_, lean_object* v_sts_1228_){
_start:
{
uint8_t v_res_1229_; lean_object* v_r_1230_; 
v_res_1229_ = l_Kernel_checkEq___at___00M8_check_spec__0(v_V_1223_, v_Th_1224_, v_R_1225_, v_t1_1226_, v_t2_1227_, v_sts_1228_);
lean_dec_ref(v_t2_1227_);
lean_dec_ref(v_R_1225_);
lean_dec(v_Th_1224_);
v_r_1230_ = lean_box(v_res_1229_);
return v_r_1230_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0(lean_object* v_V_1231_, lean_object* v_Th_1232_, lean_object* v_R_1233_, lean_object* v_x_1234_, lean_object* v_x_1235_){
_start:
{
lean_object* v___x_1236_; 
v___x_1236_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___redArg(v_Th_1232_, v_R_1233_, v_x_1234_, v_x_1235_);
return v___x_1236_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0___boxed(lean_object* v_V_1237_, lean_object* v_Th_1238_, lean_object* v_R_1239_, lean_object* v_x_1240_, lean_object* v_x_1241_){
_start:
{
lean_object* v_res_1242_; 
v_res_1242_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0(v_V_1237_, v_Th_1238_, v_R_1239_, v_x_1240_, v_x_1241_);
lean_dec_ref(v_R_1239_);
lean_dec(v_Th_1238_);
return v_res_1242_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1(lean_object* v_V_1243_, lean_object* v_Th_1244_, lean_object* v_R_1245_, lean_object* v_t_1246_, lean_object* v_st_1247_){
_start:
{
lean_object* v___x_1248_; 
v___x_1248_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___redArg(v_R_1245_, v_t_1246_, v_st_1247_);
return v___x_1248_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1___boxed(lean_object* v_V_1249_, lean_object* v_Th_1250_, lean_object* v_R_1251_, lean_object* v_t_1252_, lean_object* v_st_1253_){
_start:
{
lean_object* v_res_1254_; 
v_res_1254_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00M8_check_spec__0_spec__0_spec__1(v_V_1249_, v_Th_1250_, v_R_1251_, v_t_1252_, v_st_1253_);
lean_dec_ref(v_R_1251_);
lean_dec(v_Th_1250_);
return v_res_1254_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Kernel(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_M8(uint8_t builtin) {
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
l_M8_addComm = _init_l_M8_addComm();
lean_mark_persistent(l_M8_addComm);
l_M8_addAssoc = _init_l_M8_addAssoc();
lean_mark_persistent(l_M8_addAssoc);
l_M8_mulComm = _init_l_M8_mulComm();
lean_mark_persistent(l_M8_mulComm);
l_M8_mulAssoc = _init_l_M8_mulAssoc();
lean_mark_persistent(l_M8_mulAssoc);
l_M8_distrib = _init_l_M8_distrib();
lean_mark_persistent(l_M8_distrib);
l_M8_mulZero = _init_l_M8_mulZero();
lean_mark_persistent(l_M8_mulZero);
l_M8_iteSame = _init_l_M8_iteSame();
lean_mark_persistent(l_M8_iteSame);
l_M8_iteAddL = _init_l_M8_iteAddL();
lean_mark_persistent(l_M8_iteAddL);
l_M8_iteAddR = _init_l_M8_iteAddR();
lean_mark_persistent(l_M8_iteAddR);
l_M8_iteMulL = _init_l_M8_iteMulL();
lean_mark_persistent(l_M8_iteMulL);
l_M8_iteMulR = _init_l_M8_iteMulR();
lean_mark_persistent(l_M8_iteMulR);
l_M8_iteIte = _init_l_M8_iteIte();
lean_mark_persistent(l_M8_iteIte);
l_M8_iteIteElse = _init_l_M8_iteIteElse();
lean_mark_persistent(l_M8_iteIteElse);
l_M8_addZero = _init_l_M8_addZero();
lean_mark_persistent(l_M8_addZero);
l_M8_mulOne = _init_l_M8_mulOne();
lean_mark_persistent(l_M8_mulOne);
l_M8_iteZero = _init_l_M8_iteZero();
lean_mark_persistent(l_M8_iteZero);
l_M8_iteNonzero = _init_l_M8_iteNonzero();
lean_mark_persistent(l_M8_iteNonzero);
l_M8_foldAdd = _init_l_M8_foldAdd();
lean_mark_persistent(l_M8_foldAdd);
l_M8_foldMul = _init_l_M8_foldMul();
lean_mark_persistent(l_M8_foldMul);
l_M8_foldLt = _init_l_M8_foldLt();
lean_mark_persistent(l_M8_foldLt);
l_M8_rules = _init_l_M8_rules();
lean_mark_persistent(l_M8_rules);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
