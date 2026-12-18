// Lean compiler output
// Module: Lst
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
lean_object* lean_nat_to_int(lean_object*);
uint8_t lean_int_dec_le(lean_object*, lean_object*);
lean_object* l_Int_toNat(lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_array_get_size(lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* l_Kernel_getAt___redArg(lean_object*, lean_object*);
lean_object* l_Kernel_sub___boxed(lean_object*, lean_object*, lean_object*);
lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* l_Int_instDecidableEq___boxed(lean_object*, lean_object*);
uint8_t l_instDecidableEqList___redArg(lean_object*, lean_object*, lean_object*);
lean_object* l_Kernel_replaceAt___redArg(lean_object*, lean_object*, lean_object*);
lean_object* lean_mk_empty_array_with_capacity(lean_object*);
lean_object* l___private_Init_Data_List_Impl_0__List_setTR_go___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_array_push(lean_object*, lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* l_List_reverse___redArg(lean_object*);
lean_object* lean_array_mk(lean_object*);
size_t lean_usize_of_nat(lean_object*);
uint8_t lean_usize_dec_eq(size_t, size_t);
size_t lean_usize_sub(size_t, size_t);
lean_object* lean_array_uget_borrowed(lean_object*, size_t);
lean_object* l_List_lengthTR___redArg(lean_object*);
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
lean_object* l_List_getD___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ref_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ref_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_comp_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_comp_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_zero_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_zero_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_instDecidableEqFn_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_instDecidableEqFn_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_instDecidableEqFn(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_instDecidableEqFn___boxed(lean_object*, lean_object*);
static lean_once_cell_t l_Lst_Fn_ap___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_Fn_ap___closed__0;
LEAN_EXPORT lean_object* l_Lst_Fn_ap(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_n_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_n_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_l_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_l_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_f_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_V_f_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_instDecidableEqV_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_instDecidableEqV_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_instDecidableEqV(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_instDecidableEqV___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_asN(lean_object*);
LEAN_EXPORT lean_object* l_Lst_asN___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Lst_asL(lean_object*);
LEAN_EXPORT lean_object* l_Lst_asL___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Lst_asF(lean_object*);
LEAN_EXPORT lean_object* l_Lst_asF___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_ctorIdx___impl(lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_num_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_num_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_const_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_const_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_ite_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_ite_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_fn_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_fn_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_add_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_add_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_mul_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_mul_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_comp_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_comp_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_app_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_app_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_nil_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_nil_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_cons_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_cons_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_map_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_map_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_sum_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_sum_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_len_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_len_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_append_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_append_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_get_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_get_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_set_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Op_set_elim(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_instDecidableEqOp_decEq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_instDecidableEqOp_decEq___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_instDecidableEqOp(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_instDecidableEqOp___boxed(lean_object*, lean_object*);
static const lean_array_object l_Lst_setAt___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_array_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 246}, .m_size = 0, .m_capacity = 0, .m_data = {}};
static const lean_object* l_Lst_setAt___closed__0 = (const lean_object*)&l_Lst_setAt___closed__0_value;
LEAN_EXPORT lean_object* l_Lst_setAt(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_setAt___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_mapTR_loop___at___00Lst_I_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00Lst_I_spec__1_spec__1(lean_object*, size_t, size_t, lean_object*);
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00Lst_I_spec__1_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_foldrTR___at___00Lst_I_spec__1(lean_object*, lean_object*);
static lean_once_cell_t l_Lst_I___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_I___closed__0;
static const lean_ctor_object l_Lst_I___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Lst_I___closed__1 = (const lean_object*)&l_Lst_I___closed__1_value;
static const lean_ctor_object l_Lst_I___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 2}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_Lst_I___closed__2 = (const lean_object*)&l_Lst_I___closed__2_value;
LEAN_EXPORT lean_object* l_Lst_I(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Th(lean_object*);
LEAN_EXPORT lean_object* l_Lst_tv(lean_object*);
LEAN_EXPORT lean_object* l_Lst_tnum(lean_object*);
LEAN_EXPORT lean_object* l_Lst_tconst(lean_object*);
LEAN_EXPORT lean_object* l_Lst_tite(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tfn(lean_object*);
LEAN_EXPORT lean_object* l_Lst_tadd(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tmul(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tcomp(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tapp(lean_object*, lean_object*);
static const lean_ctor_object l_Lst_tnil___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(8) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Lst_tnil___closed__0 = (const lean_object*)&l_Lst_tnil___closed__0_value;
LEAN_EXPORT const lean_object* l_Lst_tnil = (const lean_object*)&l_Lst_tnil___closed__0_value;
LEAN_EXPORT lean_object* l_Lst_tcons(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tmap(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tsum(lean_object*);
LEAN_EXPORT lean_object* l_Lst_tlen(lean_object*);
LEAN_EXPORT lean_object* l_Lst_tappend(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tget(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_tset(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter___redArg___boxed(lean_object**);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter___boxed(lean_object**);
LEAN_EXPORT uint8_t l_Lst_eqRule___redArg___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_Lst_eqRule___redArg___lam__0___boxed(lean_object*);
static const lean_closure_object l_Lst_eqRule___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Lst_eqRule___redArg___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Lst_eqRule___redArg___closed__0 = (const lean_object*)&l_Lst_eqRule___redArg___closed__0_value;
LEAN_EXPORT lean_object* l_Lst_eqRule___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_eqRule(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_eqRule___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_Lst_addComm___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_Lst_addComm___redArg___closed__0 = (const lean_object*)&l_Lst_addComm___redArg___closed__0_value;
static const lean_ctor_object l_Lst_addComm___redArg___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_Lst_addComm___redArg___closed__1 = (const lean_object*)&l_Lst_addComm___redArg___closed__1_value;
static lean_once_cell_t l_Lst_addComm___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addComm___redArg___closed__2;
static lean_once_cell_t l_Lst_addComm___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addComm___redArg___closed__3;
static lean_once_cell_t l_Lst_addComm___redArg___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addComm___redArg___closed__4;
LEAN_EXPORT lean_object* l_Lst_addComm___redArg();
LEAN_EXPORT lean_object* l_Lst_addComm___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_addComm___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addComm___closed__0;
LEAN_EXPORT lean_object* l_Lst_addComm(lean_object*);
LEAN_EXPORT lean_object* l_Lst_addComm___boxed(lean_object*);
static const lean_ctor_object l_Lst_addAssoc___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_Lst_addAssoc___redArg___closed__0 = (const lean_object*)&l_Lst_addAssoc___redArg___closed__0_value;
static lean_once_cell_t l_Lst_addAssoc___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addAssoc___redArg___closed__1;
static lean_once_cell_t l_Lst_addAssoc___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addAssoc___redArg___closed__2;
static lean_once_cell_t l_Lst_addAssoc___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addAssoc___redArg___closed__3;
static lean_once_cell_t l_Lst_addAssoc___redArg___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addAssoc___redArg___closed__4;
LEAN_EXPORT lean_object* l_Lst_addAssoc___redArg();
LEAN_EXPORT lean_object* l_Lst_addAssoc___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_addAssoc___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_addAssoc___closed__0;
LEAN_EXPORT lean_object* l_Lst_addAssoc(lean_object*);
LEAN_EXPORT lean_object* l_Lst_addAssoc___boxed(lean_object*);
static lean_once_cell_t l_Lst_mulComm___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mulComm___redArg___closed__0;
static lean_once_cell_t l_Lst_mulComm___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mulComm___redArg___closed__1;
static lean_once_cell_t l_Lst_mulComm___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mulComm___redArg___closed__2;
LEAN_EXPORT lean_object* l_Lst_mulComm___redArg();
LEAN_EXPORT lean_object* l_Lst_mulComm___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_mulComm___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mulComm___closed__0;
LEAN_EXPORT lean_object* l_Lst_mulComm(lean_object*);
LEAN_EXPORT lean_object* l_Lst_mulComm___boxed(lean_object*);
static lean_once_cell_t l_Lst_appComp___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appComp___redArg___closed__0;
static lean_once_cell_t l_Lst_appComp___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appComp___redArg___closed__1;
static lean_once_cell_t l_Lst_appComp___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appComp___redArg___closed__2;
static lean_once_cell_t l_Lst_appComp___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appComp___redArg___closed__3;
static lean_once_cell_t l_Lst_appComp___redArg___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appComp___redArg___closed__4;
LEAN_EXPORT lean_object* l_Lst_appComp___redArg();
LEAN_EXPORT lean_object* l_Lst_appComp___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_appComp___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appComp___closed__0;
LEAN_EXPORT lean_object* l_Lst_appComp(lean_object*);
LEAN_EXPORT lean_object* l_Lst_appComp___boxed(lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asL_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asL_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_Lst_mapNil___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapNil___redArg___closed__0;
static lean_once_cell_t l_Lst_mapNil___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapNil___redArg___closed__1;
LEAN_EXPORT lean_object* l_Lst_mapNil___redArg();
LEAN_EXPORT lean_object* l_Lst_mapNil___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_mapNil___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapNil___closed__0;
LEAN_EXPORT lean_object* l_Lst_mapNil(lean_object*);
LEAN_EXPORT lean_object* l_Lst_mapNil___boxed(lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asN_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asN_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_Lst_mapCons___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapCons___redArg___closed__0;
static lean_once_cell_t l_Lst_mapCons___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapCons___redArg___closed__1;
static lean_once_cell_t l_Lst_mapCons___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapCons___redArg___closed__2;
static lean_once_cell_t l_Lst_mapCons___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapCons___redArg___closed__3;
static lean_once_cell_t l_Lst_mapCons___redArg___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapCons___redArg___closed__4;
static lean_once_cell_t l_Lst_mapCons___redArg___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapCons___redArg___closed__5;
LEAN_EXPORT lean_object* l_Lst_mapCons___redArg();
LEAN_EXPORT lean_object* l_Lst_mapCons___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_mapCons___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapCons___closed__0;
LEAN_EXPORT lean_object* l_Lst_mapCons(lean_object*);
LEAN_EXPORT lean_object* l_Lst_mapCons___boxed(lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asF_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asF_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_Lst_mapMap___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapMap___redArg___closed__0;
static lean_once_cell_t l_Lst_mapMap___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapMap___redArg___closed__1;
static lean_once_cell_t l_Lst_mapMap___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapMap___redArg___closed__2;
static lean_once_cell_t l_Lst_mapMap___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapMap___redArg___closed__3;
LEAN_EXPORT lean_object* l_Lst_mapMap___redArg();
LEAN_EXPORT lean_object* l_Lst_mapMap___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_mapMap___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_mapMap___closed__0;
LEAN_EXPORT lean_object* l_Lst_mapMap(lean_object*);
LEAN_EXPORT lean_object* l_Lst_mapMap___boxed(lean_object*);
static lean_once_cell_t l_Lst_sumNil___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumNil___redArg___closed__0;
static lean_once_cell_t l_Lst_sumNil___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumNil___redArg___closed__1;
static lean_once_cell_t l_Lst_sumNil___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumNil___redArg___closed__2;
LEAN_EXPORT lean_object* l_Lst_sumNil___redArg();
LEAN_EXPORT lean_object* l_Lst_sumNil___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_sumNil___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumNil___closed__0;
LEAN_EXPORT lean_object* l_Lst_sumNil(lean_object*);
LEAN_EXPORT lean_object* l_Lst_sumNil___boxed(lean_object*);
static lean_once_cell_t l_Lst_sumCons___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumCons___redArg___closed__0;
static lean_once_cell_t l_Lst_sumCons___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumCons___redArg___closed__1;
static lean_once_cell_t l_Lst_sumCons___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumCons___redArg___closed__2;
static lean_once_cell_t l_Lst_sumCons___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumCons___redArg___closed__3;
static lean_once_cell_t l_Lst_sumCons___redArg___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumCons___redArg___closed__4;
LEAN_EXPORT lean_object* l_Lst_sumCons___redArg();
LEAN_EXPORT lean_object* l_Lst_sumCons___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_sumCons___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumCons___closed__0;
LEAN_EXPORT lean_object* l_Lst_sumCons(lean_object*);
LEAN_EXPORT lean_object* l_Lst_sumCons___boxed(lean_object*);
static lean_once_cell_t l_Lst_sumAppend___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumAppend___redArg___closed__0;
static lean_once_cell_t l_Lst_sumAppend___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumAppend___redArg___closed__1;
static lean_once_cell_t l_Lst_sumAppend___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumAppend___redArg___closed__2;
static lean_once_cell_t l_Lst_sumAppend___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumAppend___redArg___closed__3;
static lean_once_cell_t l_Lst_sumAppend___redArg___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumAppend___redArg___closed__4;
LEAN_EXPORT lean_object* l_Lst_sumAppend___redArg();
LEAN_EXPORT lean_object* l_Lst_sumAppend___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_sumAppend___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_sumAppend___closed__0;
LEAN_EXPORT lean_object* l_Lst_sumAppend(lean_object*);
LEAN_EXPORT lean_object* l_Lst_sumAppend___boxed(lean_object*);
static lean_once_cell_t l_Lst_lenMap___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenMap___redArg___closed__0;
static lean_once_cell_t l_Lst_lenMap___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenMap___redArg___closed__1;
static lean_once_cell_t l_Lst_lenMap___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenMap___redArg___closed__2;
static lean_once_cell_t l_Lst_lenMap___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenMap___redArg___closed__3;
LEAN_EXPORT lean_object* l_Lst_lenMap___redArg();
LEAN_EXPORT lean_object* l_Lst_lenMap___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_lenMap___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenMap___closed__0;
LEAN_EXPORT lean_object* l_Lst_lenMap(lean_object*);
LEAN_EXPORT lean_object* l_Lst_lenMap___boxed(lean_object*);
static lean_once_cell_t l_Lst_lenAppend___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenAppend___redArg___closed__0;
static lean_once_cell_t l_Lst_lenAppend___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenAppend___redArg___closed__1;
static lean_once_cell_t l_Lst_lenAppend___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenAppend___redArg___closed__2;
static lean_once_cell_t l_Lst_lenAppend___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenAppend___redArg___closed__3;
LEAN_EXPORT lean_object* l_Lst_lenAppend___redArg();
LEAN_EXPORT lean_object* l_Lst_lenAppend___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_lenAppend___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenAppend___closed__0;
LEAN_EXPORT lean_object* l_Lst_lenAppend(lean_object*);
LEAN_EXPORT lean_object* l_Lst_lenAppend___boxed(lean_object*);
static lean_once_cell_t l_Lst_appendAssoc___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendAssoc___redArg___closed__0;
static lean_once_cell_t l_Lst_appendAssoc___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendAssoc___redArg___closed__1;
static lean_once_cell_t l_Lst_appendAssoc___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendAssoc___redArg___closed__2;
static lean_once_cell_t l_Lst_appendAssoc___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendAssoc___redArg___closed__3;
LEAN_EXPORT lean_object* l_Lst_appendAssoc___redArg();
LEAN_EXPORT lean_object* l_Lst_appendAssoc___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_appendAssoc___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendAssoc___closed__0;
LEAN_EXPORT lean_object* l_Lst_appendAssoc(lean_object*);
LEAN_EXPORT lean_object* l_Lst_appendAssoc___boxed(lean_object*);
static lean_once_cell_t l_Lst_lenSet___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenSet___redArg___closed__0;
static lean_once_cell_t l_Lst_lenSet___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenSet___redArg___closed__1;
static lean_once_cell_t l_Lst_lenSet___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenSet___redArg___closed__2;
LEAN_EXPORT lean_object* l_Lst_lenSet___redArg();
LEAN_EXPORT lean_object* l_Lst_lenSet___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_lenSet___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_lenSet___closed__0;
LEAN_EXPORT lean_object* l_Lst_lenSet(lean_object*);
LEAN_EXPORT lean_object* l_Lst_lenSet___boxed(lean_object*);
LEAN_EXPORT uint8_t l_Lst_isList(lean_object*);
LEAN_EXPORT lean_object* l_Lst_isList___boxed(lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_appendNil_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_appendNil_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_appendNil___redArg___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_Lst_appendNil___redArg___lam__0___boxed(lean_object*);
static const lean_closure_object l_Lst_appendNil___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Lst_appendNil___redArg___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Lst_appendNil___redArg___closed__0 = (const lean_object*)&l_Lst_appendNil___redArg___closed__0_value;
static lean_once_cell_t l_Lst_appendNil___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendNil___redArg___closed__1;
static lean_once_cell_t l_Lst_appendNil___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendNil___redArg___closed__2;
LEAN_EXPORT lean_object* l_Lst_appendNil___redArg();
LEAN_EXPORT lean_object* l_Lst_appendNil___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_appendNil___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_appendNil___closed__0;
LEAN_EXPORT lean_object* l_Lst_appendNil(lean_object*);
LEAN_EXPORT lean_object* l_Lst_appendNil___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Lst_lenLB(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_lenLB___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_isNum(lean_object*);
LEAN_EXPORT lean_object* l_Lst_isNum___boxed(lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetSame_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetSame_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_getSetSame___redArg___lam__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_getSetSame___redArg___lam__0___boxed(lean_object*, lean_object*);
static const lean_closure_object l_Lst_getSetSame___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Lst_getSetSame___redArg___lam__0___boxed, .m_arity = 2, .m_num_fixed = 1, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))} };
static const lean_object* l_Lst_getSetSame___redArg___closed__0 = (const lean_object*)&l_Lst_getSetSame___redArg___closed__0_value;
static lean_once_cell_t l_Lst_getSetSame___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_getSetSame___redArg___closed__1;
static lean_once_cell_t l_Lst_getSetSame___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_getSetSame___redArg___closed__2;
LEAN_EXPORT lean_object* l_Lst_getSetSame___redArg();
LEAN_EXPORT lean_object* l_Lst_getSetSame___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_getSetSame___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_getSetSame___closed__0;
LEAN_EXPORT lean_object* l_Lst_getSetSame(lean_object*);
LEAN_EXPORT lean_object* l_Lst_getSetSame___boxed(lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetOther_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetOther_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_getSetOther___redArg___lam__0(lean_object*);
LEAN_EXPORT lean_object* l_Lst_getSetOther___redArg___lam__0___boxed(lean_object*);
static const lean_closure_object l_Lst_getSetOther___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Lst_getSetOther___redArg___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_Lst_getSetOther___redArg___closed__0 = (const lean_object*)&l_Lst_getSetOther___redArg___closed__0_value;
static const lean_ctor_object l_Lst_getSetOther___redArg___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1))}};
static const lean_object* l_Lst_getSetOther___redArg___closed__1 = (const lean_object*)&l_Lst_getSetOther___redArg___closed__1_value;
static lean_once_cell_t l_Lst_getSetOther___redArg___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_getSetOther___redArg___closed__2;
static lean_once_cell_t l_Lst_getSetOther___redArg___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_getSetOther___redArg___closed__3;
static lean_once_cell_t l_Lst_getSetOther___redArg___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_getSetOther___redArg___closed__4;
LEAN_EXPORT lean_object* l_Lst_getSetOther___redArg();
LEAN_EXPORT lean_object* l_Lst_getSetOther___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_getSetOther___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_getSetOther___closed__0;
LEAN_EXPORT lean_object* l_Lst_getSetOther(lean_object*);
LEAN_EXPORT lean_object* l_Lst_getSetOther___boxed(lean_object*);
static lean_once_cell_t l_Lst_iteSame___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_iteSame___redArg___closed__0;
static lean_once_cell_t l_Lst_iteSame___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_iteSame___redArg___closed__1;
LEAN_EXPORT lean_object* l_Lst_iteSame___redArg();
LEAN_EXPORT lean_object* l_Lst_iteSame___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_iteSame___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_iteSame___closed__0;
LEAN_EXPORT lean_object* l_Lst_iteSame(lean_object*);
LEAN_EXPORT lean_object* l_Lst_iteSame___boxed(lean_object*);
static lean_once_cell_t l_Lst_rules___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_rules___redArg___closed__0;
LEAN_EXPORT lean_object* l_Lst_rules___redArg();
LEAN_EXPORT lean_object* l_Lst_rules___redArg___boxed(lean_object*);
static lean_once_cell_t l_Lst_rules___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Lst_rules___closed__0;
LEAN_EXPORT lean_object* l_Lst_rules(lean_object*);
LEAN_EXPORT lean_object* l_Lst_rules___boxed(lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1_spec__3(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1_spec__3___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Lst_check_spec__0___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Lst_check_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Lst_check(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_check___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Lst_check_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Lst_check_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Lst_Fn_ctorIdx___impl(lean_object* v_x_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_obj_tag_nat(v_x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_ctorIdx___impl___boxed(lean_object* v_x_3_){
_start:
{
lean_object* v_res_4_; 
v_res_4_ = l_Lst_Fn_ctorIdx___impl(v_x_3_);
lean_dec(v_x_3_);
return v_res_4_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_ctorElim___redArg(lean_object* v_t_5_, lean_object* v_k_6_){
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
lean_object* v_a_9_; lean_object* v_a_10_; lean_object* v___x_11_; 
v_a_9_ = lean_ctor_get(v_t_5_, 0);
lean_inc(v_a_9_);
v_a_10_ = lean_ctor_get(v_t_5_, 1);
lean_inc(v_a_10_);
lean_dec_ref_known(v_t_5_, 2);
v___x_11_ = lean_apply_2(v_k_6_, v_a_9_, v_a_10_);
return v___x_11_;
}
default: 
{
return v_k_6_;
}
}
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_ctorElim(lean_object* v_motive_12_, lean_object* v_ctorIdx_13_, lean_object* v_t_14_, lean_object* v_h_15_, lean_object* v_k_16_){
_start:
{
lean_object* v___x_17_; 
v___x_17_ = l_Lst_Fn_ctorElim___redArg(v_t_14_, v_k_16_);
return v___x_17_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_ctorElim___boxed(lean_object* v_motive_18_, lean_object* v_ctorIdx_19_, lean_object* v_t_20_, lean_object* v_h_21_, lean_object* v_k_22_){
_start:
{
lean_object* v_res_23_; 
v_res_23_ = l_Lst_Fn_ctorElim(v_motive_18_, v_ctorIdx_19_, v_t_20_, v_h_21_, v_k_22_);
lean_dec(v_ctorIdx_19_);
return v_res_23_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_ref_elim___redArg(lean_object* v_t_24_, lean_object* v_ref_25_){
_start:
{
lean_object* v___x_26_; 
v___x_26_ = l_Lst_Fn_ctorElim___redArg(v_t_24_, v_ref_25_);
return v___x_26_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_ref_elim(lean_object* v_motive_27_, lean_object* v_t_28_, lean_object* v_h_29_, lean_object* v_ref_30_){
_start:
{
lean_object* v___x_31_; 
v___x_31_ = l_Lst_Fn_ctorElim___redArg(v_t_28_, v_ref_30_);
return v___x_31_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_comp_elim___redArg(lean_object* v_t_32_, lean_object* v_comp_33_){
_start:
{
lean_object* v___x_34_; 
v___x_34_ = l_Lst_Fn_ctorElim___redArg(v_t_32_, v_comp_33_);
return v___x_34_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_comp_elim(lean_object* v_motive_35_, lean_object* v_t_36_, lean_object* v_h_37_, lean_object* v_comp_38_){
_start:
{
lean_object* v___x_39_; 
v___x_39_ = l_Lst_Fn_ctorElim___redArg(v_t_36_, v_comp_38_);
return v___x_39_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_zero_elim___redArg(lean_object* v_t_40_, lean_object* v_zero_41_){
_start:
{
lean_object* v___x_42_; 
v___x_42_ = l_Lst_Fn_ctorElim___redArg(v_t_40_, v_zero_41_);
return v___x_42_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_zero_elim(lean_object* v_motive_43_, lean_object* v_t_44_, lean_object* v_h_45_, lean_object* v_zero_46_){
_start:
{
lean_object* v___x_47_; 
v___x_47_ = l_Lst_Fn_ctorElim___redArg(v_t_44_, v_zero_46_);
return v___x_47_;
}
}
LEAN_EXPORT uint8_t l_Lst_instDecidableEqFn_decEq(lean_object* v_x_48_, lean_object* v_x_49_){
_start:
{
switch(lean_obj_tag(v_x_48_))
{
case 0:
{
if (lean_obj_tag(v_x_49_) == 0)
{
lean_object* v_a_50_; lean_object* v_a_51_; uint8_t v___x_52_; 
v_a_50_ = lean_ctor_get(v_x_48_, 0);
v_a_51_ = lean_ctor_get(v_x_49_, 0);
v___x_52_ = lean_nat_dec_eq(v_a_50_, v_a_51_);
return v___x_52_;
}
else
{
uint8_t v___x_53_; 
v___x_53_ = 0;
return v___x_53_;
}
}
case 1:
{
if (lean_obj_tag(v_x_49_) == 1)
{
lean_object* v_a_54_; lean_object* v_a_55_; lean_object* v_a_56_; lean_object* v_a_57_; uint8_t v_inst_58_; 
v_a_54_ = lean_ctor_get(v_x_48_, 0);
v_a_55_ = lean_ctor_get(v_x_48_, 1);
v_a_56_ = lean_ctor_get(v_x_49_, 0);
v_a_57_ = lean_ctor_get(v_x_49_, 1);
v_inst_58_ = l_Lst_instDecidableEqFn_decEq(v_a_54_, v_a_56_);
if (v_inst_58_ == 0)
{
return v_inst_58_;
}
else
{
v_x_48_ = v_a_55_;
v_x_49_ = v_a_57_;
goto _start;
}
}
else
{
uint8_t v___x_60_; 
v___x_60_ = 0;
return v___x_60_;
}
}
default: 
{
if (lean_obj_tag(v_x_49_) == 2)
{
uint8_t v___x_61_; 
v___x_61_ = 1;
return v___x_61_;
}
else
{
uint8_t v___x_62_; 
v___x_62_ = 0;
return v___x_62_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Lst_instDecidableEqFn_decEq___boxed(lean_object* v_x_63_, lean_object* v_x_64_){
_start:
{
uint8_t v_res_65_; lean_object* v_r_66_; 
v_res_65_ = l_Lst_instDecidableEqFn_decEq(v_x_63_, v_x_64_);
lean_dec(v_x_64_);
lean_dec(v_x_63_);
v_r_66_ = lean_box(v_res_65_);
return v_r_66_;
}
}
LEAN_EXPORT uint8_t l_Lst_instDecidableEqFn(lean_object* v_x_67_, lean_object* v_x_68_){
_start:
{
uint8_t v___x_69_; 
v___x_69_ = l_Lst_instDecidableEqFn_decEq(v_x_67_, v_x_68_);
return v___x_69_;
}
}
LEAN_EXPORT lean_object* l_Lst_instDecidableEqFn___boxed(lean_object* v_x_70_, lean_object* v_x_71_){
_start:
{
uint8_t v_res_72_; lean_object* v_r_73_; 
v_res_72_ = l_Lst_instDecidableEqFn(v_x_70_, v_x_71_);
lean_dec(v_x_71_);
lean_dec(v_x_70_);
v_r_73_ = lean_box(v_res_72_);
return v_r_73_;
}
}
static lean_object* _init_l_Lst_Fn_ap___closed__0(void){
_start:
{
lean_object* v___x_74_; lean_object* v___x_75_; 
v___x_74_ = lean_unsigned_to_nat(0u);
v___x_75_ = lean_nat_to_int(v___x_74_);
return v___x_75_;
}
}
LEAN_EXPORT lean_object* l_Lst_Fn_ap(lean_object* v_tbl_76_, lean_object* v_x_77_, lean_object* v_x_78_){
_start:
{
switch(lean_obj_tag(v_x_77_))
{
case 0:
{
lean_object* v_a_79_; lean_object* v___x_80_; 
v_a_79_ = lean_ctor_get(v_x_77_, 0);
lean_inc(v_a_79_);
lean_dec_ref_known(v_x_77_, 1);
v___x_80_ = lean_apply_2(v_tbl_76_, v_a_79_, v_x_78_);
return v___x_80_;
}
case 1:
{
lean_object* v_a_81_; lean_object* v_a_82_; lean_object* v___x_83_; 
v_a_81_ = lean_ctor_get(v_x_77_, 0);
lean_inc(v_a_81_);
v_a_82_ = lean_ctor_get(v_x_77_, 1);
lean_inc(v_a_82_);
lean_dec_ref_known(v_x_77_, 2);
lean_inc_ref(v_tbl_76_);
v___x_83_ = l_Lst_Fn_ap(v_tbl_76_, v_a_82_, v_x_78_);
v_x_77_ = v_a_81_;
v_x_78_ = v___x_83_;
goto _start;
}
default: 
{
lean_object* v___x_85_; 
lean_dec(v_x_78_);
lean_dec_ref(v_tbl_76_);
v___x_85_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
return v___x_85_;
}
}
}
}
LEAN_EXPORT lean_object* l_Lst_V_ctorIdx___impl(lean_object* v_x_86_){
_start:
{
lean_object* v___x_87_; 
v___x_87_ = lean_obj_tag_nat(v_x_86_);
return v___x_87_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_ctorIdx___impl___boxed(lean_object* v_x_88_){
_start:
{
lean_object* v_res_89_; 
v_res_89_ = l_Lst_V_ctorIdx___impl(v_x_88_);
lean_dec_ref(v_x_88_);
return v_res_89_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_ctorElim___redArg(lean_object* v_t_90_, lean_object* v_k_91_){
_start:
{
lean_object* v_a_92_; lean_object* v___x_93_; 
v_a_92_ = lean_ctor_get(v_t_90_, 0);
lean_inc(v_a_92_);
lean_dec_ref(v_t_90_);
v___x_93_ = lean_apply_1(v_k_91_, v_a_92_);
return v___x_93_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_ctorElim(lean_object* v_motive_94_, lean_object* v_ctorIdx_95_, lean_object* v_t_96_, lean_object* v_h_97_, lean_object* v_k_98_){
_start:
{
lean_object* v___x_99_; 
v___x_99_ = l_Lst_V_ctorElim___redArg(v_t_96_, v_k_98_);
return v___x_99_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_ctorElim___boxed(lean_object* v_motive_100_, lean_object* v_ctorIdx_101_, lean_object* v_t_102_, lean_object* v_h_103_, lean_object* v_k_104_){
_start:
{
lean_object* v_res_105_; 
v_res_105_ = l_Lst_V_ctorElim(v_motive_100_, v_ctorIdx_101_, v_t_102_, v_h_103_, v_k_104_);
lean_dec(v_ctorIdx_101_);
return v_res_105_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_n_elim___redArg(lean_object* v_t_106_, lean_object* v_n_107_){
_start:
{
lean_object* v___x_108_; 
v___x_108_ = l_Lst_V_ctorElim___redArg(v_t_106_, v_n_107_);
return v___x_108_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_n_elim(lean_object* v_motive_109_, lean_object* v_t_110_, lean_object* v_h_111_, lean_object* v_n_112_){
_start:
{
lean_object* v___x_113_; 
v___x_113_ = l_Lst_V_ctorElim___redArg(v_t_110_, v_n_112_);
return v___x_113_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_l_elim___redArg(lean_object* v_t_114_, lean_object* v_l_115_){
_start:
{
lean_object* v___x_116_; 
v___x_116_ = l_Lst_V_ctorElim___redArg(v_t_114_, v_l_115_);
return v___x_116_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_l_elim(lean_object* v_motive_117_, lean_object* v_t_118_, lean_object* v_h_119_, lean_object* v_l_120_){
_start:
{
lean_object* v___x_121_; 
v___x_121_ = l_Lst_V_ctorElim___redArg(v_t_118_, v_l_120_);
return v___x_121_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_f_elim___redArg(lean_object* v_t_122_, lean_object* v_f_123_){
_start:
{
lean_object* v___x_124_; 
v___x_124_ = l_Lst_V_ctorElim___redArg(v_t_122_, v_f_123_);
return v___x_124_;
}
}
LEAN_EXPORT lean_object* l_Lst_V_f_elim(lean_object* v_motive_125_, lean_object* v_t_126_, lean_object* v_h_127_, lean_object* v_f_128_){
_start:
{
lean_object* v___x_129_; 
v___x_129_ = l_Lst_V_ctorElim___redArg(v_t_126_, v_f_128_);
return v___x_129_;
}
}
LEAN_EXPORT uint8_t l_Lst_instDecidableEqV_decEq(lean_object* v_x_130_, lean_object* v_x_131_){
_start:
{
switch(lean_obj_tag(v_x_130_))
{
case 0:
{
if (lean_obj_tag(v_x_131_) == 0)
{
lean_object* v_a_132_; lean_object* v_a_133_; uint8_t v___x_134_; 
v_a_132_ = lean_ctor_get(v_x_130_, 0);
lean_inc(v_a_132_);
lean_dec_ref_known(v_x_130_, 1);
v_a_133_ = lean_ctor_get(v_x_131_, 0);
lean_inc(v_a_133_);
lean_dec_ref_known(v_x_131_, 1);
v___x_134_ = lean_int_dec_eq(v_a_132_, v_a_133_);
lean_dec(v_a_133_);
lean_dec(v_a_132_);
return v___x_134_;
}
else
{
uint8_t v___x_135_; 
lean_dec_ref_known(v_x_130_, 1);
lean_dec_ref(v_x_131_);
v___x_135_ = 0;
return v___x_135_;
}
}
case 1:
{
if (lean_obj_tag(v_x_131_) == 1)
{
lean_object* v_a_136_; lean_object* v_a_137_; lean_object* v___x_138_; uint8_t v___x_139_; 
v_a_136_ = lean_ctor_get(v_x_130_, 0);
lean_inc(v_a_136_);
lean_dec_ref_known(v_x_130_, 1);
v_a_137_ = lean_ctor_get(v_x_131_, 0);
lean_inc(v_a_137_);
lean_dec_ref_known(v_x_131_, 1);
v___x_138_ = lean_alloc_closure((void*)(l_Int_instDecidableEq___boxed), 2, 0);
v___x_139_ = l_instDecidableEqList___redArg(v___x_138_, v_a_136_, v_a_137_);
return v___x_139_;
}
else
{
uint8_t v___x_140_; 
lean_dec_ref_known(v_x_130_, 1);
lean_dec_ref(v_x_131_);
v___x_140_ = 0;
return v___x_140_;
}
}
default: 
{
if (lean_obj_tag(v_x_131_) == 2)
{
lean_object* v_a_141_; lean_object* v_a_142_; uint8_t v___x_143_; 
v_a_141_ = lean_ctor_get(v_x_130_, 0);
lean_inc(v_a_141_);
lean_dec_ref_known(v_x_130_, 1);
v_a_142_ = lean_ctor_get(v_x_131_, 0);
lean_inc(v_a_142_);
lean_dec_ref_known(v_x_131_, 1);
v___x_143_ = l_Lst_instDecidableEqFn_decEq(v_a_141_, v_a_142_);
lean_dec(v_a_142_);
lean_dec(v_a_141_);
return v___x_143_;
}
else
{
uint8_t v___x_144_; 
lean_dec_ref_known(v_x_130_, 1);
lean_dec_ref(v_x_131_);
v___x_144_ = 0;
return v___x_144_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Lst_instDecidableEqV_decEq___boxed(lean_object* v_x_145_, lean_object* v_x_146_){
_start:
{
uint8_t v_res_147_; lean_object* v_r_148_; 
v_res_147_ = l_Lst_instDecidableEqV_decEq(v_x_145_, v_x_146_);
v_r_148_ = lean_box(v_res_147_);
return v_r_148_;
}
}
LEAN_EXPORT uint8_t l_Lst_instDecidableEqV(lean_object* v_x_149_, lean_object* v_x_150_){
_start:
{
uint8_t v___x_151_; 
v___x_151_ = l_Lst_instDecidableEqV_decEq(v_x_149_, v_x_150_);
return v___x_151_;
}
}
LEAN_EXPORT lean_object* l_Lst_instDecidableEqV___boxed(lean_object* v_x_152_, lean_object* v_x_153_){
_start:
{
uint8_t v_res_154_; lean_object* v_r_155_; 
v_res_154_ = l_Lst_instDecidableEqV(v_x_152_, v_x_153_);
v_r_155_ = lean_box(v_res_154_);
return v_r_155_;
}
}
LEAN_EXPORT lean_object* l_Lst_asN(lean_object* v_x_156_){
_start:
{
if (lean_obj_tag(v_x_156_) == 0)
{
lean_object* v_a_157_; 
v_a_157_ = lean_ctor_get(v_x_156_, 0);
lean_inc(v_a_157_);
return v_a_157_;
}
else
{
lean_object* v___x_158_; 
v___x_158_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
return v___x_158_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_asN___boxed(lean_object* v_x_159_){
_start:
{
lean_object* v_res_160_; 
v_res_160_ = l_Lst_asN(v_x_159_);
lean_dec_ref(v_x_159_);
return v_res_160_;
}
}
LEAN_EXPORT lean_object* l_Lst_asL(lean_object* v_x_161_){
_start:
{
if (lean_obj_tag(v_x_161_) == 1)
{
lean_object* v_a_162_; 
v_a_162_ = lean_ctor_get(v_x_161_, 0);
lean_inc(v_a_162_);
return v_a_162_;
}
else
{
lean_object* v___x_163_; 
v___x_163_ = lean_box(0);
return v___x_163_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_asL___boxed(lean_object* v_x_164_){
_start:
{
lean_object* v_res_165_; 
v_res_165_ = l_Lst_asL(v_x_164_);
lean_dec_ref(v_x_164_);
return v_res_165_;
}
}
LEAN_EXPORT lean_object* l_Lst_asF(lean_object* v_x_166_){
_start:
{
if (lean_obj_tag(v_x_166_) == 2)
{
lean_object* v_a_167_; 
v_a_167_ = lean_ctor_get(v_x_166_, 0);
lean_inc(v_a_167_);
return v_a_167_;
}
else
{
lean_object* v___x_168_; 
v___x_168_ = lean_box(2);
return v___x_168_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_asF___boxed(lean_object* v_x_169_){
_start:
{
lean_object* v_res_170_; 
v_res_170_ = l_Lst_asF(v_x_169_);
lean_dec_ref(v_x_169_);
return v_res_170_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_ctorIdx___impl(lean_object* v_x_171_){
_start:
{
lean_object* v___x_172_; 
v___x_172_ = lean_obj_tag_nat(v_x_171_);
return v___x_172_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_ctorIdx___impl___boxed(lean_object* v_x_173_){
_start:
{
lean_object* v_res_174_; 
v_res_174_ = l_Lst_Op_ctorIdx___impl(v_x_173_);
lean_dec(v_x_173_);
return v_res_174_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_ctorElim___redArg(lean_object* v_t_175_, lean_object* v_k_176_){
_start:
{
switch(lean_obj_tag(v_t_175_))
{
case 0:
{
lean_object* v_a_177_; lean_object* v___x_178_; 
v_a_177_ = lean_ctor_get(v_t_175_, 0);
lean_inc(v_a_177_);
lean_dec_ref_known(v_t_175_, 1);
v___x_178_ = lean_apply_1(v_k_176_, v_a_177_);
return v___x_178_;
}
case 1:
{
lean_object* v_a_179_; lean_object* v___x_180_; 
v_a_179_ = lean_ctor_get(v_t_175_, 0);
lean_inc_ref(v_a_179_);
lean_dec_ref_known(v_t_175_, 1);
v___x_180_ = lean_apply_1(v_k_176_, v_a_179_);
return v___x_180_;
}
case 3:
{
lean_object* v_a_181_; lean_object* v___x_182_; 
v_a_181_ = lean_ctor_get(v_t_175_, 0);
lean_inc(v_a_181_);
lean_dec_ref_known(v_t_175_, 1);
v___x_182_ = lean_apply_1(v_k_176_, v_a_181_);
return v___x_182_;
}
default: 
{
lean_dec(v_t_175_);
return v_k_176_;
}
}
}
}
LEAN_EXPORT lean_object* l_Lst_Op_ctorElim(lean_object* v_motive_183_, lean_object* v_ctorIdx_184_, lean_object* v_t_185_, lean_object* v_h_186_, lean_object* v_k_187_){
_start:
{
lean_object* v___x_188_; 
v___x_188_ = l_Lst_Op_ctorElim___redArg(v_t_185_, v_k_187_);
return v___x_188_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_ctorElim___boxed(lean_object* v_motive_189_, lean_object* v_ctorIdx_190_, lean_object* v_t_191_, lean_object* v_h_192_, lean_object* v_k_193_){
_start:
{
lean_object* v_res_194_; 
v_res_194_ = l_Lst_Op_ctorElim(v_motive_189_, v_ctorIdx_190_, v_t_191_, v_h_192_, v_k_193_);
lean_dec(v_ctorIdx_190_);
return v_res_194_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_num_elim___redArg(lean_object* v_t_195_, lean_object* v_num_196_){
_start:
{
lean_object* v___x_197_; 
v___x_197_ = l_Lst_Op_ctorElim___redArg(v_t_195_, v_num_196_);
return v___x_197_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_num_elim(lean_object* v_motive_198_, lean_object* v_t_199_, lean_object* v_h_200_, lean_object* v_num_201_){
_start:
{
lean_object* v___x_202_; 
v___x_202_ = l_Lst_Op_ctorElim___redArg(v_t_199_, v_num_201_);
return v___x_202_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_const_elim___redArg(lean_object* v_t_203_, lean_object* v_const_204_){
_start:
{
lean_object* v___x_205_; 
v___x_205_ = l_Lst_Op_ctorElim___redArg(v_t_203_, v_const_204_);
return v___x_205_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_const_elim(lean_object* v_motive_206_, lean_object* v_t_207_, lean_object* v_h_208_, lean_object* v_const_209_){
_start:
{
lean_object* v___x_210_; 
v___x_210_ = l_Lst_Op_ctorElim___redArg(v_t_207_, v_const_209_);
return v___x_210_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_ite_elim___redArg(lean_object* v_t_211_, lean_object* v_ite_212_){
_start:
{
lean_object* v___x_213_; 
v___x_213_ = l_Lst_Op_ctorElim___redArg(v_t_211_, v_ite_212_);
return v___x_213_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_ite_elim(lean_object* v_motive_214_, lean_object* v_t_215_, lean_object* v_h_216_, lean_object* v_ite_217_){
_start:
{
lean_object* v___x_218_; 
v___x_218_ = l_Lst_Op_ctorElim___redArg(v_t_215_, v_ite_217_);
return v___x_218_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_fn_elim___redArg(lean_object* v_t_219_, lean_object* v_fn_220_){
_start:
{
lean_object* v___x_221_; 
v___x_221_ = l_Lst_Op_ctorElim___redArg(v_t_219_, v_fn_220_);
return v___x_221_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_fn_elim(lean_object* v_motive_222_, lean_object* v_t_223_, lean_object* v_h_224_, lean_object* v_fn_225_){
_start:
{
lean_object* v___x_226_; 
v___x_226_ = l_Lst_Op_ctorElim___redArg(v_t_223_, v_fn_225_);
return v___x_226_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_add_elim___redArg(lean_object* v_t_227_, lean_object* v_add_228_){
_start:
{
lean_object* v___x_229_; 
v___x_229_ = l_Lst_Op_ctorElim___redArg(v_t_227_, v_add_228_);
return v___x_229_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_add_elim(lean_object* v_motive_230_, lean_object* v_t_231_, lean_object* v_h_232_, lean_object* v_add_233_){
_start:
{
lean_object* v___x_234_; 
v___x_234_ = l_Lst_Op_ctorElim___redArg(v_t_231_, v_add_233_);
return v___x_234_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_mul_elim___redArg(lean_object* v_t_235_, lean_object* v_mul_236_){
_start:
{
lean_object* v___x_237_; 
v___x_237_ = l_Lst_Op_ctorElim___redArg(v_t_235_, v_mul_236_);
return v___x_237_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_mul_elim(lean_object* v_motive_238_, lean_object* v_t_239_, lean_object* v_h_240_, lean_object* v_mul_241_){
_start:
{
lean_object* v___x_242_; 
v___x_242_ = l_Lst_Op_ctorElim___redArg(v_t_239_, v_mul_241_);
return v___x_242_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_comp_elim___redArg(lean_object* v_t_243_, lean_object* v_comp_244_){
_start:
{
lean_object* v___x_245_; 
v___x_245_ = l_Lst_Op_ctorElim___redArg(v_t_243_, v_comp_244_);
return v___x_245_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_comp_elim(lean_object* v_motive_246_, lean_object* v_t_247_, lean_object* v_h_248_, lean_object* v_comp_249_){
_start:
{
lean_object* v___x_250_; 
v___x_250_ = l_Lst_Op_ctorElim___redArg(v_t_247_, v_comp_249_);
return v___x_250_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_app_elim___redArg(lean_object* v_t_251_, lean_object* v_app_252_){
_start:
{
lean_object* v___x_253_; 
v___x_253_ = l_Lst_Op_ctorElim___redArg(v_t_251_, v_app_252_);
return v___x_253_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_app_elim(lean_object* v_motive_254_, lean_object* v_t_255_, lean_object* v_h_256_, lean_object* v_app_257_){
_start:
{
lean_object* v___x_258_; 
v___x_258_ = l_Lst_Op_ctorElim___redArg(v_t_255_, v_app_257_);
return v___x_258_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_nil_elim___redArg(lean_object* v_t_259_, lean_object* v_nil_260_){
_start:
{
lean_object* v___x_261_; 
v___x_261_ = l_Lst_Op_ctorElim___redArg(v_t_259_, v_nil_260_);
return v___x_261_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_nil_elim(lean_object* v_motive_262_, lean_object* v_t_263_, lean_object* v_h_264_, lean_object* v_nil_265_){
_start:
{
lean_object* v___x_266_; 
v___x_266_ = l_Lst_Op_ctorElim___redArg(v_t_263_, v_nil_265_);
return v___x_266_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_cons_elim___redArg(lean_object* v_t_267_, lean_object* v_cons_268_){
_start:
{
lean_object* v___x_269_; 
v___x_269_ = l_Lst_Op_ctorElim___redArg(v_t_267_, v_cons_268_);
return v___x_269_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_cons_elim(lean_object* v_motive_270_, lean_object* v_t_271_, lean_object* v_h_272_, lean_object* v_cons_273_){
_start:
{
lean_object* v___x_274_; 
v___x_274_ = l_Lst_Op_ctorElim___redArg(v_t_271_, v_cons_273_);
return v___x_274_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_map_elim___redArg(lean_object* v_t_275_, lean_object* v_map_276_){
_start:
{
lean_object* v___x_277_; 
v___x_277_ = l_Lst_Op_ctorElim___redArg(v_t_275_, v_map_276_);
return v___x_277_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_map_elim(lean_object* v_motive_278_, lean_object* v_t_279_, lean_object* v_h_280_, lean_object* v_map_281_){
_start:
{
lean_object* v___x_282_; 
v___x_282_ = l_Lst_Op_ctorElim___redArg(v_t_279_, v_map_281_);
return v___x_282_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_sum_elim___redArg(lean_object* v_t_283_, lean_object* v_sum_284_){
_start:
{
lean_object* v___x_285_; 
v___x_285_ = l_Lst_Op_ctorElim___redArg(v_t_283_, v_sum_284_);
return v___x_285_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_sum_elim(lean_object* v_motive_286_, lean_object* v_t_287_, lean_object* v_h_288_, lean_object* v_sum_289_){
_start:
{
lean_object* v___x_290_; 
v___x_290_ = l_Lst_Op_ctorElim___redArg(v_t_287_, v_sum_289_);
return v___x_290_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_len_elim___redArg(lean_object* v_t_291_, lean_object* v_len_292_){
_start:
{
lean_object* v___x_293_; 
v___x_293_ = l_Lst_Op_ctorElim___redArg(v_t_291_, v_len_292_);
return v___x_293_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_len_elim(lean_object* v_motive_294_, lean_object* v_t_295_, lean_object* v_h_296_, lean_object* v_len_297_){
_start:
{
lean_object* v___x_298_; 
v___x_298_ = l_Lst_Op_ctorElim___redArg(v_t_295_, v_len_297_);
return v___x_298_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_append_elim___redArg(lean_object* v_t_299_, lean_object* v_append_300_){
_start:
{
lean_object* v___x_301_; 
v___x_301_ = l_Lst_Op_ctorElim___redArg(v_t_299_, v_append_300_);
return v___x_301_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_append_elim(lean_object* v_motive_302_, lean_object* v_t_303_, lean_object* v_h_304_, lean_object* v_append_305_){
_start:
{
lean_object* v___x_306_; 
v___x_306_ = l_Lst_Op_ctorElim___redArg(v_t_303_, v_append_305_);
return v___x_306_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_get_elim___redArg(lean_object* v_t_307_, lean_object* v_get_308_){
_start:
{
lean_object* v___x_309_; 
v___x_309_ = l_Lst_Op_ctorElim___redArg(v_t_307_, v_get_308_);
return v___x_309_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_get_elim(lean_object* v_motive_310_, lean_object* v_t_311_, lean_object* v_h_312_, lean_object* v_get_313_){
_start:
{
lean_object* v___x_314_; 
v___x_314_ = l_Lst_Op_ctorElim___redArg(v_t_311_, v_get_313_);
return v___x_314_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_set_elim___redArg(lean_object* v_t_315_, lean_object* v_set_316_){
_start:
{
lean_object* v___x_317_; 
v___x_317_ = l_Lst_Op_ctorElim___redArg(v_t_315_, v_set_316_);
return v___x_317_;
}
}
LEAN_EXPORT lean_object* l_Lst_Op_set_elim(lean_object* v_motive_318_, lean_object* v_t_319_, lean_object* v_h_320_, lean_object* v_set_321_){
_start:
{
lean_object* v___x_322_; 
v___x_322_ = l_Lst_Op_ctorElim___redArg(v_t_319_, v_set_321_);
return v___x_322_;
}
}
LEAN_EXPORT uint8_t l_Lst_instDecidableEqOp_decEq(lean_object* v_x_323_, lean_object* v_x_324_){
_start:
{
lean_object* v___x_325_; lean_object* v___x_326_; uint8_t v_decide_327_; 
v___x_325_ = lean_obj_tag_nat(v_x_323_);
v___x_326_ = lean_obj_tag_nat(v_x_324_);
v_decide_327_ = lean_nat_dec_eq(v___x_325_, v___x_326_);
if (v_decide_327_ == 0)
{
lean_dec(v_x_324_);
lean_dec(v_x_323_);
return v_decide_327_;
}
else
{
switch(lean_obj_tag(v_x_323_))
{
case 0:
{
lean_object* v_a_328_; lean_object* v_a_329_; uint8_t v___x_330_; 
v_a_328_ = lean_ctor_get(v_x_323_, 0);
lean_inc(v_a_328_);
lean_dec_ref_known(v_x_323_, 1);
v_a_329_ = lean_ctor_get(v_x_324_, 0);
lean_inc(v_a_329_);
lean_dec(v_x_324_);
v___x_330_ = lean_int_dec_eq(v_a_328_, v_a_329_);
lean_dec(v_a_329_);
lean_dec(v_a_328_);
return v___x_330_;
}
case 1:
{
lean_object* v_a_331_; lean_object* v_a_332_; uint8_t v___x_333_; 
v_a_331_ = lean_ctor_get(v_x_323_, 0);
lean_inc_ref(v_a_331_);
lean_dec_ref_known(v_x_323_, 1);
v_a_332_ = lean_ctor_get(v_x_324_, 0);
lean_inc_ref(v_a_332_);
lean_dec(v_x_324_);
v___x_333_ = l_Lst_instDecidableEqV_decEq(v_a_331_, v_a_332_);
return v___x_333_;
}
case 3:
{
lean_object* v_a_334_; lean_object* v_a_335_; uint8_t v___x_336_; 
v_a_334_ = lean_ctor_get(v_x_323_, 0);
lean_inc(v_a_334_);
lean_dec_ref_known(v_x_323_, 1);
v_a_335_ = lean_ctor_get(v_x_324_, 0);
lean_inc(v_a_335_);
lean_dec(v_x_324_);
v___x_336_ = lean_nat_dec_eq(v_a_334_, v_a_335_);
lean_dec(v_a_335_);
lean_dec(v_a_334_);
return v___x_336_;
}
default: 
{
lean_dec(v_x_324_);
lean_dec(v_x_323_);
return v_decide_327_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Lst_instDecidableEqOp_decEq___boxed(lean_object* v_x_337_, lean_object* v_x_338_){
_start:
{
uint8_t v_res_339_; lean_object* v_r_340_; 
v_res_339_ = l_Lst_instDecidableEqOp_decEq(v_x_337_, v_x_338_);
v_r_340_ = lean_box(v_res_339_);
return v_r_340_;
}
}
LEAN_EXPORT uint8_t l_Lst_instDecidableEqOp(lean_object* v_x_341_, lean_object* v_x_342_){
_start:
{
uint8_t v___x_343_; 
v___x_343_ = l_Lst_instDecidableEqOp_decEq(v_x_341_, v_x_342_);
return v___x_343_;
}
}
LEAN_EXPORT lean_object* l_Lst_instDecidableEqOp___boxed(lean_object* v_x_344_, lean_object* v_x_345_){
_start:
{
uint8_t v_res_346_; lean_object* v_r_347_; 
v_res_346_ = l_Lst_instDecidableEqOp(v_x_344_, v_x_345_);
v_r_347_ = lean_box(v_res_346_);
return v_r_347_;
}
}
LEAN_EXPORT lean_object* l_Lst_setAt(lean_object* v_xs_350_, lean_object* v_i_351_, lean_object* v_v_352_){
_start:
{
lean_object* v___x_353_; uint8_t v___x_354_; 
v___x_353_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
v___x_354_ = lean_int_dec_le(v___x_353_, v_i_351_);
if (v___x_354_ == 0)
{
lean_dec(v_v_352_);
return v_xs_350_;
}
else
{
lean_object* v___x_355_; lean_object* v___x_356_; lean_object* v___x_357_; 
v___x_355_ = l_Int_toNat(v_i_351_);
v___x_356_ = ((lean_object*)(l_Lst_setAt___closed__0));
lean_inc(v_xs_350_);
v___x_357_ = l___private_Init_Data_List_Impl_0__List_setTR_go___redArg(v_xs_350_, v_v_352_, v_xs_350_, v___x_355_, v___x_356_);
lean_dec(v_xs_350_);
return v___x_357_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_setAt___boxed(lean_object* v_xs_358_, lean_object* v_i_359_, lean_object* v_v_360_){
_start:
{
lean_object* v_res_361_; 
v_res_361_ = l_Lst_setAt(v_xs_358_, v_i_359_, v_v_360_);
lean_dec(v_i_359_);
return v_res_361_;
}
}
LEAN_EXPORT lean_object* l_List_mapTR_loop___at___00Lst_I_spec__0(lean_object* v_tbl_362_, lean_object* v___x_363_, lean_object* v_a_364_, lean_object* v_a_365_){
_start:
{
if (lean_obj_tag(v_a_364_) == 0)
{
lean_object* v___x_366_; 
lean_dec(v___x_363_);
lean_dec_ref(v_tbl_362_);
v___x_366_ = l_List_reverse___redArg(v_a_365_);
return v___x_366_;
}
else
{
lean_object* v_head_367_; lean_object* v_tail_368_; lean_object* v___x_370_; uint8_t v_isShared_371_; uint8_t v_isSharedCheck_377_; 
v_head_367_ = lean_ctor_get(v_a_364_, 0);
v_tail_368_ = lean_ctor_get(v_a_364_, 1);
v_isSharedCheck_377_ = !lean_is_exclusive(v_a_364_);
if (v_isSharedCheck_377_ == 0)
{
v___x_370_ = v_a_364_;
v_isShared_371_ = v_isSharedCheck_377_;
goto v_resetjp_369_;
}
else
{
lean_inc(v_tail_368_);
lean_inc(v_head_367_);
lean_dec(v_a_364_);
v___x_370_ = lean_box(0);
v_isShared_371_ = v_isSharedCheck_377_;
goto v_resetjp_369_;
}
v_resetjp_369_:
{
lean_object* v___x_372_; lean_object* v___x_374_; 
lean_inc(v___x_363_);
lean_inc_ref(v_tbl_362_);
v___x_372_ = l_Lst_Fn_ap(v_tbl_362_, v___x_363_, v_head_367_);
if (v_isShared_371_ == 0)
{
lean_ctor_set(v___x_370_, 1, v_a_365_);
lean_ctor_set(v___x_370_, 0, v___x_372_);
v___x_374_ = v___x_370_;
goto v_reusejp_373_;
}
else
{
lean_object* v_reuseFailAlloc_376_; 
v_reuseFailAlloc_376_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_376_, 0, v___x_372_);
lean_ctor_set(v_reuseFailAlloc_376_, 1, v_a_365_);
v___x_374_ = v_reuseFailAlloc_376_;
goto v_reusejp_373_;
}
v_reusejp_373_:
{
v_a_364_ = v_tail_368_;
v_a_365_ = v___x_374_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00Lst_I_spec__1_spec__1(lean_object* v_as_378_, size_t v_i_379_, size_t v_stop_380_, lean_object* v_b_381_){
_start:
{
uint8_t v___x_382_; 
v___x_382_ = lean_usize_dec_eq(v_i_379_, v_stop_380_);
if (v___x_382_ == 0)
{
size_t v___x_383_; size_t v___x_384_; lean_object* v___x_385_; lean_object* v___x_386_; 
v___x_383_ = ((size_t)1ULL);
v___x_384_ = lean_usize_sub(v_i_379_, v___x_383_);
v___x_385_ = lean_array_uget_borrowed(v_as_378_, v___x_384_);
v___x_386_ = lean_int_add(v___x_385_, v_b_381_);
lean_dec(v_b_381_);
v_i_379_ = v___x_384_;
v_b_381_ = v___x_386_;
goto _start;
}
else
{
return v_b_381_;
}
}
}
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00Lst_I_spec__1_spec__1___boxed(lean_object* v_as_388_, lean_object* v_i_389_, lean_object* v_stop_390_, lean_object* v_b_391_){
_start:
{
size_t v_i_boxed_392_; size_t v_stop_boxed_393_; lean_object* v_res_394_; 
v_i_boxed_392_ = lean_unbox_usize(v_i_389_);
lean_dec(v_i_389_);
v_stop_boxed_393_ = lean_unbox_usize(v_stop_390_);
lean_dec(v_stop_390_);
v_res_394_ = l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00Lst_I_spec__1_spec__1(v_as_388_, v_i_boxed_392_, v_stop_boxed_393_, v_b_391_);
lean_dec_ref(v_as_388_);
return v_res_394_;
}
}
LEAN_EXPORT lean_object* l_List_foldrTR___at___00Lst_I_spec__1(lean_object* v_init_395_, lean_object* v_l_396_){
_start:
{
lean_object* v___x_397_; lean_object* v___x_398_; lean_object* v___x_399_; uint8_t v___x_400_; 
v___x_397_ = lean_array_mk(v_l_396_);
v___x_398_ = lean_array_get_size(v___x_397_);
v___x_399_ = lean_unsigned_to_nat(0u);
v___x_400_ = lean_nat_dec_lt(v___x_399_, v___x_398_);
if (v___x_400_ == 0)
{
lean_dec_ref(v___x_397_);
return v_init_395_;
}
else
{
size_t v___x_401_; size_t v___x_402_; lean_object* v___x_403_; 
v___x_401_ = lean_usize_of_nat(v___x_398_);
v___x_402_ = ((size_t)0ULL);
v___x_403_ = l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00Lst_I_spec__1_spec__1(v___x_397_, v___x_401_, v___x_402_, v_init_395_);
lean_dec_ref(v___x_397_);
return v___x_403_;
}
}
}
static lean_object* _init_l_Lst_I___closed__0(void){
_start:
{
lean_object* v___x_404_; lean_object* v___x_405_; 
v___x_404_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
v___x_405_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_405_, 0, v___x_404_);
return v___x_405_;
}
}
LEAN_EXPORT lean_object* l_Lst_I(lean_object* v_tbl_410_, lean_object* v_x_411_, lean_object* v_x_412_){
_start:
{
switch(lean_obj_tag(v_x_411_))
{
case 0:
{
lean_object* v_a_419_; lean_object* v___x_421_; uint8_t v_isShared_422_; uint8_t v_isSharedCheck_426_; 
lean_dec(v_x_412_);
lean_dec_ref(v_tbl_410_);
v_a_419_ = lean_ctor_get(v_x_411_, 0);
v_isSharedCheck_426_ = !lean_is_exclusive(v_x_411_);
if (v_isSharedCheck_426_ == 0)
{
v___x_421_ = v_x_411_;
v_isShared_422_ = v_isSharedCheck_426_;
goto v_resetjp_420_;
}
else
{
lean_inc(v_a_419_);
lean_dec(v_x_411_);
v___x_421_ = lean_box(0);
v_isShared_422_ = v_isSharedCheck_426_;
goto v_resetjp_420_;
}
v_resetjp_420_:
{
lean_object* v___x_424_; 
if (v_isShared_422_ == 0)
{
v___x_424_ = v___x_421_;
goto v_reusejp_423_;
}
else
{
lean_object* v_reuseFailAlloc_425_; 
v_reuseFailAlloc_425_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v_reuseFailAlloc_425_, 0, v_a_419_);
v___x_424_ = v_reuseFailAlloc_425_;
goto v_reusejp_423_;
}
v_reusejp_423_:
{
return v___x_424_;
}
}
}
case 1:
{
lean_object* v_a_427_; 
lean_dec(v_x_412_);
lean_dec_ref(v_tbl_410_);
v_a_427_ = lean_ctor_get(v_x_411_, 0);
lean_inc_ref(v_a_427_);
lean_dec_ref_known(v_x_411_, 1);
return v_a_427_;
}
case 2:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_428_; 
v_tail_428_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_428_);
if (lean_obj_tag(v_tail_428_) == 1)
{
lean_object* v_tail_429_; 
v_tail_429_ = lean_ctor_get(v_tail_428_, 1);
lean_inc(v_tail_429_);
if (lean_obj_tag(v_tail_429_) == 1)
{
lean_object* v_tail_430_; 
v_tail_430_ = lean_ctor_get(v_tail_429_, 1);
if (lean_obj_tag(v_tail_430_) == 0)
{
lean_object* v_head_431_; lean_object* v_head_432_; lean_object* v_head_433_; lean_object* v___x_434_; lean_object* v___x_435_; uint8_t v___x_436_; 
v_head_431_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_431_);
lean_dec_ref_known(v_x_412_, 2);
v_head_432_ = lean_ctor_get(v_tail_428_, 0);
lean_inc(v_head_432_);
lean_dec_ref_known(v_tail_428_, 2);
v_head_433_ = lean_ctor_get(v_tail_429_, 0);
lean_inc(v_head_433_);
lean_dec_ref_known(v_tail_429_, 2);
v___x_434_ = l_Lst_asN(v_head_431_);
lean_dec(v_head_431_);
v___x_435_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
v___x_436_ = lean_int_dec_eq(v___x_434_, v___x_435_);
lean_dec(v___x_434_);
if (v___x_436_ == 0)
{
lean_dec(v_head_433_);
return v_head_432_;
}
else
{
lean_dec(v_head_432_);
return v_head_433_;
}
}
else
{
lean_dec_ref_known(v_tail_429_, 2);
lean_dec_ref_known(v_tail_428_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec_ref_known(v_tail_428_, 2);
lean_dec(v_tail_429_);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec_ref_known(v_x_412_, 2);
lean_dec(v_tail_428_);
goto v___jp_413_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_413_;
}
}
case 3:
{
lean_object* v_a_437_; lean_object* v___x_439_; uint8_t v_isShared_440_; uint8_t v_isSharedCheck_445_; 
lean_dec(v_x_412_);
lean_dec_ref(v_tbl_410_);
v_a_437_ = lean_ctor_get(v_x_411_, 0);
v_isSharedCheck_445_ = !lean_is_exclusive(v_x_411_);
if (v_isSharedCheck_445_ == 0)
{
v___x_439_ = v_x_411_;
v_isShared_440_ = v_isSharedCheck_445_;
goto v_resetjp_438_;
}
else
{
lean_inc(v_a_437_);
lean_dec(v_x_411_);
v___x_439_ = lean_box(0);
v_isShared_440_ = v_isSharedCheck_445_;
goto v_resetjp_438_;
}
v_resetjp_438_:
{
lean_object* v___x_442_; 
if (v_isShared_440_ == 0)
{
lean_ctor_set_tag(v___x_439_, 0);
v___x_442_ = v___x_439_;
goto v_reusejp_441_;
}
else
{
lean_object* v_reuseFailAlloc_444_; 
v_reuseFailAlloc_444_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v_reuseFailAlloc_444_, 0, v_a_437_);
v___x_442_ = v_reuseFailAlloc_444_;
goto v_reusejp_441_;
}
v_reusejp_441_:
{
lean_object* v___x_443_; 
v___x_443_ = lean_alloc_ctor(2, 1, 0);
lean_ctor_set(v___x_443_, 0, v___x_442_);
return v___x_443_;
}
}
}
case 4:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_446_; 
v_tail_446_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_446_);
if (lean_obj_tag(v_tail_446_) == 1)
{
lean_object* v_tail_447_; 
v_tail_447_ = lean_ctor_get(v_tail_446_, 1);
if (lean_obj_tag(v_tail_447_) == 0)
{
lean_object* v_head_448_; lean_object* v_head_449_; lean_object* v___x_450_; lean_object* v___x_451_; lean_object* v___x_452_; lean_object* v___x_453_; 
v_head_448_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_448_);
lean_dec_ref_known(v_x_412_, 2);
v_head_449_ = lean_ctor_get(v_tail_446_, 0);
lean_inc(v_head_449_);
lean_dec_ref_known(v_tail_446_, 2);
v___x_450_ = l_Lst_asN(v_head_448_);
lean_dec(v_head_448_);
v___x_451_ = l_Lst_asN(v_head_449_);
lean_dec(v_head_449_);
v___x_452_ = lean_int_add(v___x_450_, v___x_451_);
lean_dec(v___x_451_);
lean_dec(v___x_450_);
v___x_453_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_453_, 0, v___x_452_);
return v___x_453_;
}
else
{
lean_dec_ref_known(v_tail_446_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec(v_tail_446_);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_413_;
}
}
case 5:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_454_; 
v_tail_454_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_454_);
if (lean_obj_tag(v_tail_454_) == 1)
{
lean_object* v_tail_455_; 
v_tail_455_ = lean_ctor_get(v_tail_454_, 1);
if (lean_obj_tag(v_tail_455_) == 0)
{
lean_object* v_head_456_; lean_object* v_head_457_; lean_object* v___x_458_; lean_object* v___x_459_; lean_object* v___x_460_; lean_object* v___x_461_; 
v_head_456_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_456_);
lean_dec_ref_known(v_x_412_, 2);
v_head_457_ = lean_ctor_get(v_tail_454_, 0);
lean_inc(v_head_457_);
lean_dec_ref_known(v_tail_454_, 2);
v___x_458_ = l_Lst_asN(v_head_456_);
lean_dec(v_head_456_);
v___x_459_ = l_Lst_asN(v_head_457_);
lean_dec(v_head_457_);
v___x_460_ = lean_int_mul(v___x_458_, v___x_459_);
lean_dec(v___x_459_);
lean_dec(v___x_458_);
v___x_461_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_461_, 0, v___x_460_);
return v___x_461_;
}
else
{
lean_dec_ref_known(v_tail_454_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec_ref_known(v_x_412_, 2);
lean_dec(v_tail_454_);
goto v___jp_413_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_413_;
}
}
case 6:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_462_; 
v_tail_462_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_462_);
if (lean_obj_tag(v_tail_462_) == 1)
{
lean_object* v_tail_463_; 
v_tail_463_ = lean_ctor_get(v_tail_462_, 1);
if (lean_obj_tag(v_tail_463_) == 0)
{
lean_object* v_head_464_; lean_object* v_head_465_; lean_object* v___x_467_; uint8_t v_isShared_468_; uint8_t v_isSharedCheck_475_; 
v_head_464_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_464_);
lean_dec_ref_known(v_x_412_, 2);
v_head_465_ = lean_ctor_get(v_tail_462_, 0);
v_isSharedCheck_475_ = !lean_is_exclusive(v_tail_462_);
if (v_isSharedCheck_475_ == 0)
{
lean_object* v_unused_476_; 
v_unused_476_ = lean_ctor_get(v_tail_462_, 1);
lean_dec(v_unused_476_);
v___x_467_ = v_tail_462_;
v_isShared_468_ = v_isSharedCheck_475_;
goto v_resetjp_466_;
}
else
{
lean_inc(v_head_465_);
lean_dec(v_tail_462_);
v___x_467_ = lean_box(0);
v_isShared_468_ = v_isSharedCheck_475_;
goto v_resetjp_466_;
}
v_resetjp_466_:
{
lean_object* v___x_469_; lean_object* v___x_470_; lean_object* v___x_472_; 
v___x_469_ = l_Lst_asF(v_head_464_);
lean_dec(v_head_464_);
v___x_470_ = l_Lst_asF(v_head_465_);
lean_dec(v_head_465_);
if (v_isShared_468_ == 0)
{
lean_ctor_set(v___x_467_, 1, v___x_470_);
lean_ctor_set(v___x_467_, 0, v___x_469_);
v___x_472_ = v___x_467_;
goto v_reusejp_471_;
}
else
{
lean_object* v_reuseFailAlloc_474_; 
v_reuseFailAlloc_474_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_474_, 0, v___x_469_);
lean_ctor_set(v_reuseFailAlloc_474_, 1, v___x_470_);
v___x_472_ = v_reuseFailAlloc_474_;
goto v_reusejp_471_;
}
v_reusejp_471_:
{
lean_object* v___x_473_; 
v___x_473_ = lean_alloc_ctor(2, 1, 0);
lean_ctor_set(v___x_473_, 0, v___x_472_);
return v___x_473_;
}
}
}
else
{
lean_dec_ref_known(v_tail_462_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_417_;
}
}
else
{
lean_dec(v_tail_462_);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_417_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_417_;
}
}
case 7:
{
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_477_; 
v_tail_477_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_477_);
if (lean_obj_tag(v_tail_477_) == 1)
{
lean_object* v_tail_478_; 
v_tail_478_ = lean_ctor_get(v_tail_477_, 1);
if (lean_obj_tag(v_tail_478_) == 0)
{
lean_object* v_head_479_; lean_object* v_head_480_; lean_object* v___x_481_; lean_object* v___x_482_; lean_object* v___x_483_; lean_object* v___x_484_; 
v_head_479_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_479_);
lean_dec_ref_known(v_x_412_, 2);
v_head_480_ = lean_ctor_get(v_tail_477_, 0);
lean_inc(v_head_480_);
lean_dec_ref_known(v_tail_477_, 2);
v___x_481_ = l_Lst_asF(v_head_479_);
lean_dec(v_head_479_);
v___x_482_ = l_Lst_asN(v_head_480_);
lean_dec(v_head_480_);
v___x_483_ = l_Lst_Fn_ap(v_tbl_410_, v___x_481_, v___x_482_);
v___x_484_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_484_, 0, v___x_483_);
return v___x_484_;
}
else
{
lean_dec_ref_known(v_tail_477_, 2);
lean_dec_ref_known(v_x_412_, 2);
lean_dec_ref(v_tbl_410_);
goto v___jp_413_;
}
}
else
{
lean_dec_ref_known(v_x_412_, 2);
lean_dec(v_tail_477_);
lean_dec_ref(v_tbl_410_);
goto v___jp_413_;
}
}
else
{
lean_dec(v_x_412_);
lean_dec_ref(v_tbl_410_);
goto v___jp_413_;
}
}
case 8:
{
lean_dec(v_x_412_);
lean_dec_ref(v_tbl_410_);
goto v___jp_415_;
}
case 9:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_485_; 
v_tail_485_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_485_);
if (lean_obj_tag(v_tail_485_) == 1)
{
lean_object* v_tail_486_; 
v_tail_486_ = lean_ctor_get(v_tail_485_, 1);
if (lean_obj_tag(v_tail_486_) == 0)
{
lean_object* v_head_487_; lean_object* v_head_488_; lean_object* v___x_490_; uint8_t v_isShared_491_; uint8_t v_isSharedCheck_498_; 
v_head_487_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_487_);
lean_dec_ref_known(v_x_412_, 2);
v_head_488_ = lean_ctor_get(v_tail_485_, 0);
v_isSharedCheck_498_ = !lean_is_exclusive(v_tail_485_);
if (v_isSharedCheck_498_ == 0)
{
lean_object* v_unused_499_; 
v_unused_499_ = lean_ctor_get(v_tail_485_, 1);
lean_dec(v_unused_499_);
v___x_490_ = v_tail_485_;
v_isShared_491_ = v_isSharedCheck_498_;
goto v_resetjp_489_;
}
else
{
lean_inc(v_head_488_);
lean_dec(v_tail_485_);
v___x_490_ = lean_box(0);
v_isShared_491_ = v_isSharedCheck_498_;
goto v_resetjp_489_;
}
v_resetjp_489_:
{
lean_object* v___x_492_; lean_object* v___x_493_; lean_object* v___x_495_; 
v___x_492_ = l_Lst_asN(v_head_487_);
lean_dec(v_head_487_);
v___x_493_ = l_Lst_asL(v_head_488_);
lean_dec(v_head_488_);
if (v_isShared_491_ == 0)
{
lean_ctor_set(v___x_490_, 1, v___x_493_);
lean_ctor_set(v___x_490_, 0, v___x_492_);
v___x_495_ = v___x_490_;
goto v_reusejp_494_;
}
else
{
lean_object* v_reuseFailAlloc_497_; 
v_reuseFailAlloc_497_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_497_, 0, v___x_492_);
lean_ctor_set(v_reuseFailAlloc_497_, 1, v___x_493_);
v___x_495_ = v_reuseFailAlloc_497_;
goto v_reusejp_494_;
}
v_reusejp_494_:
{
lean_object* v___x_496_; 
v___x_496_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_496_, 0, v___x_495_);
return v___x_496_;
}
}
}
else
{
lean_dec_ref_known(v_tail_485_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_415_;
}
}
else
{
lean_dec_ref_known(v_x_412_, 2);
lean_dec(v_tail_485_);
goto v___jp_415_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_415_;
}
}
case 10:
{
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_500_; 
v_tail_500_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_500_);
if (lean_obj_tag(v_tail_500_) == 1)
{
lean_object* v_tail_501_; 
v_tail_501_ = lean_ctor_get(v_tail_500_, 1);
if (lean_obj_tag(v_tail_501_) == 0)
{
lean_object* v_head_502_; lean_object* v_head_503_; lean_object* v___x_504_; lean_object* v___x_505_; lean_object* v___x_506_; lean_object* v___x_507_; lean_object* v___x_508_; 
v_head_502_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_502_);
lean_dec_ref_known(v_x_412_, 2);
v_head_503_ = lean_ctor_get(v_tail_500_, 0);
lean_inc(v_head_503_);
lean_dec_ref_known(v_tail_500_, 2);
v___x_504_ = l_Lst_asF(v_head_502_);
lean_dec(v_head_502_);
v___x_505_ = l_Lst_asL(v_head_503_);
lean_dec(v_head_503_);
v___x_506_ = lean_box(0);
v___x_507_ = l_List_mapTR_loop___at___00Lst_I_spec__0(v_tbl_410_, v___x_504_, v___x_505_, v___x_506_);
v___x_508_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_508_, 0, v___x_507_);
return v___x_508_;
}
else
{
lean_dec_ref_known(v_tail_500_, 2);
lean_dec_ref_known(v_x_412_, 2);
lean_dec_ref(v_tbl_410_);
goto v___jp_415_;
}
}
else
{
lean_dec_ref_known(v_x_412_, 2);
lean_dec(v_tail_500_);
lean_dec_ref(v_tbl_410_);
goto v___jp_415_;
}
}
else
{
lean_dec(v_x_412_);
lean_dec_ref(v_tbl_410_);
goto v___jp_415_;
}
}
case 11:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_509_; 
v_tail_509_ = lean_ctor_get(v_x_412_, 1);
if (lean_obj_tag(v_tail_509_) == 0)
{
lean_object* v_head_510_; lean_object* v___x_511_; lean_object* v___x_512_; lean_object* v___x_513_; lean_object* v___x_514_; 
v_head_510_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_510_);
lean_dec_ref_known(v_x_412_, 2);
v___x_511_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
v___x_512_ = l_Lst_asL(v_head_510_);
lean_dec(v_head_510_);
v___x_513_ = l_List_foldrTR___at___00Lst_I_spec__1(v___x_511_, v___x_512_);
v___x_514_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_514_, 0, v___x_513_);
return v___x_514_;
}
else
{
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_413_;
}
}
case 12:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_515_; 
v_tail_515_ = lean_ctor_get(v_x_412_, 1);
if (lean_obj_tag(v_tail_515_) == 0)
{
lean_object* v_head_516_; lean_object* v___x_517_; lean_object* v___x_518_; lean_object* v___x_519_; lean_object* v___x_520_; 
v_head_516_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_516_);
lean_dec_ref_known(v_x_412_, 2);
v___x_517_ = l_Lst_asL(v_head_516_);
lean_dec(v_head_516_);
v___x_518_ = l_List_lengthTR___redArg(v___x_517_);
lean_dec(v___x_517_);
v___x_519_ = lean_nat_to_int(v___x_518_);
v___x_520_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_520_, 0, v___x_519_);
return v___x_520_;
}
else
{
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_413_;
}
}
case 13:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_521_; 
v_tail_521_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_521_);
if (lean_obj_tag(v_tail_521_) == 1)
{
lean_object* v_tail_522_; 
v_tail_522_ = lean_ctor_get(v_tail_521_, 1);
if (lean_obj_tag(v_tail_522_) == 0)
{
lean_object* v_head_523_; lean_object* v_head_524_; lean_object* v___x_525_; lean_object* v___x_526_; lean_object* v___x_527_; lean_object* v___x_528_; 
v_head_523_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_523_);
lean_dec_ref_known(v_x_412_, 2);
v_head_524_ = lean_ctor_get(v_tail_521_, 0);
lean_inc(v_head_524_);
lean_dec_ref_known(v_tail_521_, 2);
v___x_525_ = l_Lst_asL(v_head_523_);
lean_dec(v_head_523_);
v___x_526_ = l_Lst_asL(v_head_524_);
lean_dec(v_head_524_);
v___x_527_ = l_List_appendTR___redArg(v___x_525_, v___x_526_);
v___x_528_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_528_, 0, v___x_527_);
return v___x_528_;
}
else
{
lean_dec_ref_known(v_tail_521_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_415_;
}
}
else
{
lean_dec(v_tail_521_);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_415_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_415_;
}
}
case 14:
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_529_; 
v_tail_529_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_529_);
if (lean_obj_tag(v_tail_529_) == 1)
{
lean_object* v_tail_530_; 
v_tail_530_ = lean_ctor_get(v_tail_529_, 1);
if (lean_obj_tag(v_tail_530_) == 0)
{
lean_object* v_head_531_; lean_object* v_head_532_; lean_object* v___x_533_; lean_object* v___x_534_; lean_object* v___x_535_; lean_object* v___x_536_; lean_object* v___x_537_; lean_object* v___x_538_; 
v_head_531_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_531_);
lean_dec_ref_known(v_x_412_, 2);
v_head_532_ = lean_ctor_get(v_tail_529_, 0);
lean_inc(v_head_532_);
lean_dec_ref_known(v_tail_529_, 2);
v___x_533_ = l_Lst_asL(v_head_531_);
lean_dec(v_head_531_);
v___x_534_ = l_Lst_asN(v_head_532_);
lean_dec(v_head_532_);
v___x_535_ = l_Int_toNat(v___x_534_);
lean_dec(v___x_534_);
v___x_536_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
v___x_537_ = l_List_getD___redArg(v___x_533_, v___x_535_, v___x_536_);
lean_dec(v___x_533_);
v___x_538_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_538_, 0, v___x_537_);
return v___x_538_;
}
else
{
lean_dec_ref_known(v_tail_529_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec(v_tail_529_);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_413_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_413_;
}
}
default: 
{
lean_dec_ref(v_tbl_410_);
if (lean_obj_tag(v_x_412_) == 1)
{
lean_object* v_tail_539_; 
v_tail_539_ = lean_ctor_get(v_x_412_, 1);
lean_inc(v_tail_539_);
if (lean_obj_tag(v_tail_539_) == 1)
{
lean_object* v_tail_540_; 
v_tail_540_ = lean_ctor_get(v_tail_539_, 1);
lean_inc(v_tail_540_);
if (lean_obj_tag(v_tail_540_) == 1)
{
lean_object* v_tail_541_; 
v_tail_541_ = lean_ctor_get(v_tail_540_, 1);
if (lean_obj_tag(v_tail_541_) == 0)
{
lean_object* v_head_542_; lean_object* v_head_543_; lean_object* v_head_544_; lean_object* v___x_545_; lean_object* v___x_546_; lean_object* v___x_547_; lean_object* v___x_548_; lean_object* v___x_549_; 
v_head_542_ = lean_ctor_get(v_x_412_, 0);
lean_inc(v_head_542_);
lean_dec_ref_known(v_x_412_, 2);
v_head_543_ = lean_ctor_get(v_tail_539_, 0);
lean_inc(v_head_543_);
lean_dec_ref_known(v_tail_539_, 2);
v_head_544_ = lean_ctor_get(v_tail_540_, 0);
lean_inc(v_head_544_);
lean_dec_ref_known(v_tail_540_, 2);
v___x_545_ = l_Lst_asL(v_head_542_);
lean_dec(v_head_542_);
v___x_546_ = l_Lst_asN(v_head_543_);
lean_dec(v_head_543_);
v___x_547_ = l_Lst_asN(v_head_544_);
lean_dec(v_head_544_);
v___x_548_ = l_Lst_setAt(v___x_545_, v___x_546_, v___x_547_);
lean_dec(v___x_546_);
v___x_549_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_549_, 0, v___x_548_);
return v___x_549_;
}
else
{
lean_dec_ref_known(v_tail_540_, 2);
lean_dec_ref_known(v_tail_539_, 2);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_415_;
}
}
else
{
lean_dec_ref_known(v_tail_539_, 2);
lean_dec(v_tail_540_);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_415_;
}
}
else
{
lean_dec(v_tail_539_);
lean_dec_ref_known(v_x_412_, 2);
goto v___jp_415_;
}
}
else
{
lean_dec(v_x_412_);
goto v___jp_415_;
}
}
}
v___jp_413_:
{
lean_object* v___x_414_; 
v___x_414_ = lean_obj_once(&l_Lst_I___closed__0, &l_Lst_I___closed__0_once, _init_l_Lst_I___closed__0);
return v___x_414_;
}
v___jp_415_:
{
lean_object* v___x_416_; 
v___x_416_ = ((lean_object*)(l_Lst_I___closed__1));
return v___x_416_;
}
v___jp_417_:
{
lean_object* v___x_418_; 
v___x_418_ = ((lean_object*)(l_Lst_I___closed__2));
return v___x_418_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_Th(lean_object* v_tbl_550_){
_start:
{
lean_object* v___x_551_; 
v___x_551_ = lean_alloc_closure((void*)(l_Lst_I), 3, 1);
lean_closure_set(v___x_551_, 0, v_tbl_550_);
return v___x_551_;
}
}
LEAN_EXPORT lean_object* l_Lst_tv(lean_object* v_i_552_){
_start:
{
lean_object* v___x_553_; 
v___x_553_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_553_, 0, v_i_552_);
return v___x_553_;
}
}
LEAN_EXPORT lean_object* l_Lst_tnum(lean_object* v_a_554_){
_start:
{
lean_object* v___x_555_; lean_object* v___x_556_; lean_object* v___x_557_; 
v___x_555_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_555_, 0, v_a_554_);
v___x_556_ = lean_box(0);
v___x_557_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_557_, 0, v___x_555_);
lean_ctor_set(v___x_557_, 1, v___x_556_);
return v___x_557_;
}
}
LEAN_EXPORT lean_object* l_Lst_tconst(lean_object* v_v_558_){
_start:
{
lean_object* v___x_559_; lean_object* v___x_560_; lean_object* v___x_561_; 
v___x_559_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_559_, 0, v_v_558_);
v___x_560_ = lean_box(0);
v___x_561_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_561_, 0, v___x_559_);
lean_ctor_set(v___x_561_, 1, v___x_560_);
return v___x_561_;
}
}
LEAN_EXPORT lean_object* l_Lst_tite(lean_object* v_c_562_, lean_object* v_a_563_, lean_object* v_b_564_){
_start:
{
lean_object* v___x_565_; lean_object* v___x_566_; lean_object* v___x_567_; lean_object* v___x_568_; lean_object* v___x_569_; lean_object* v___x_570_; 
v___x_565_ = lean_box(2);
v___x_566_ = lean_box(0);
v___x_567_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_567_, 0, v_b_564_);
lean_ctor_set(v___x_567_, 1, v___x_566_);
v___x_568_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_568_, 0, v_a_563_);
lean_ctor_set(v___x_568_, 1, v___x_567_);
v___x_569_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_569_, 0, v_c_562_);
lean_ctor_set(v___x_569_, 1, v___x_568_);
v___x_570_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_570_, 0, v___x_565_);
lean_ctor_set(v___x_570_, 1, v___x_569_);
return v___x_570_;
}
}
LEAN_EXPORT lean_object* l_Lst_tfn(lean_object* v_k_571_){
_start:
{
lean_object* v___x_572_; lean_object* v___x_573_; lean_object* v___x_574_; 
v___x_572_ = lean_alloc_ctor(3, 1, 0);
lean_ctor_set(v___x_572_, 0, v_k_571_);
v___x_573_ = lean_box(0);
v___x_574_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_574_, 0, v___x_572_);
lean_ctor_set(v___x_574_, 1, v___x_573_);
return v___x_574_;
}
}
LEAN_EXPORT lean_object* l_Lst_tadd(lean_object* v_a_575_, lean_object* v_b_576_){
_start:
{
lean_object* v___x_577_; lean_object* v___x_578_; lean_object* v___x_579_; lean_object* v___x_580_; lean_object* v___x_581_; 
v___x_577_ = lean_box(4);
v___x_578_ = lean_box(0);
v___x_579_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_579_, 0, v_b_576_);
lean_ctor_set(v___x_579_, 1, v___x_578_);
v___x_580_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_580_, 0, v_a_575_);
lean_ctor_set(v___x_580_, 1, v___x_579_);
v___x_581_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_581_, 0, v___x_577_);
lean_ctor_set(v___x_581_, 1, v___x_580_);
return v___x_581_;
}
}
LEAN_EXPORT lean_object* l_Lst_tmul(lean_object* v_a_582_, lean_object* v_b_583_){
_start:
{
lean_object* v___x_584_; lean_object* v___x_585_; lean_object* v___x_586_; lean_object* v___x_587_; lean_object* v___x_588_; 
v___x_584_ = lean_box(5);
v___x_585_ = lean_box(0);
v___x_586_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_586_, 0, v_b_583_);
lean_ctor_set(v___x_586_, 1, v___x_585_);
v___x_587_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_587_, 0, v_a_582_);
lean_ctor_set(v___x_587_, 1, v___x_586_);
v___x_588_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_588_, 0, v___x_584_);
lean_ctor_set(v___x_588_, 1, v___x_587_);
return v___x_588_;
}
}
LEAN_EXPORT lean_object* l_Lst_tcomp(lean_object* v_a_589_, lean_object* v_b_590_){
_start:
{
lean_object* v___x_591_; lean_object* v___x_592_; lean_object* v___x_593_; lean_object* v___x_594_; lean_object* v___x_595_; 
v___x_591_ = lean_box(6);
v___x_592_ = lean_box(0);
v___x_593_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_593_, 0, v_b_590_);
lean_ctor_set(v___x_593_, 1, v___x_592_);
v___x_594_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_594_, 0, v_a_589_);
lean_ctor_set(v___x_594_, 1, v___x_593_);
v___x_595_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_595_, 0, v___x_591_);
lean_ctor_set(v___x_595_, 1, v___x_594_);
return v___x_595_;
}
}
LEAN_EXPORT lean_object* l_Lst_tapp(lean_object* v_a_596_, lean_object* v_b_597_){
_start:
{
lean_object* v___x_598_; lean_object* v___x_599_; lean_object* v___x_600_; lean_object* v___x_601_; lean_object* v___x_602_; 
v___x_598_ = lean_box(7);
v___x_599_ = lean_box(0);
v___x_600_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_600_, 0, v_b_597_);
lean_ctor_set(v___x_600_, 1, v___x_599_);
v___x_601_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_601_, 0, v_a_596_);
lean_ctor_set(v___x_601_, 1, v___x_600_);
v___x_602_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_602_, 0, v___x_598_);
lean_ctor_set(v___x_602_, 1, v___x_601_);
return v___x_602_;
}
}
LEAN_EXPORT lean_object* l_Lst_tcons(lean_object* v_a_607_, lean_object* v_b_608_){
_start:
{
lean_object* v___x_609_; lean_object* v___x_610_; lean_object* v___x_611_; lean_object* v___x_612_; lean_object* v___x_613_; 
v___x_609_ = lean_box(9);
v___x_610_ = lean_box(0);
v___x_611_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_611_, 0, v_b_608_);
lean_ctor_set(v___x_611_, 1, v___x_610_);
v___x_612_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_612_, 0, v_a_607_);
lean_ctor_set(v___x_612_, 1, v___x_611_);
v___x_613_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_613_, 0, v___x_609_);
lean_ctor_set(v___x_613_, 1, v___x_612_);
return v___x_613_;
}
}
LEAN_EXPORT lean_object* l_Lst_tmap(lean_object* v_a_614_, lean_object* v_b_615_){
_start:
{
lean_object* v___x_616_; lean_object* v___x_617_; lean_object* v___x_618_; lean_object* v___x_619_; lean_object* v___x_620_; 
v___x_616_ = lean_box(10);
v___x_617_ = lean_box(0);
v___x_618_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_618_, 0, v_b_615_);
lean_ctor_set(v___x_618_, 1, v___x_617_);
v___x_619_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_619_, 0, v_a_614_);
lean_ctor_set(v___x_619_, 1, v___x_618_);
v___x_620_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_620_, 0, v___x_616_);
lean_ctor_set(v___x_620_, 1, v___x_619_);
return v___x_620_;
}
}
LEAN_EXPORT lean_object* l_Lst_tsum(lean_object* v_a_621_){
_start:
{
lean_object* v___x_622_; lean_object* v___x_623_; lean_object* v___x_624_; lean_object* v___x_625_; 
v___x_622_ = lean_box(11);
v___x_623_ = lean_box(0);
v___x_624_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_624_, 0, v_a_621_);
lean_ctor_set(v___x_624_, 1, v___x_623_);
v___x_625_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_625_, 0, v___x_622_);
lean_ctor_set(v___x_625_, 1, v___x_624_);
return v___x_625_;
}
}
LEAN_EXPORT lean_object* l_Lst_tlen(lean_object* v_a_626_){
_start:
{
lean_object* v___x_627_; lean_object* v___x_628_; lean_object* v___x_629_; lean_object* v___x_630_; 
v___x_627_ = lean_box(12);
v___x_628_ = lean_box(0);
v___x_629_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_629_, 0, v_a_626_);
lean_ctor_set(v___x_629_, 1, v___x_628_);
v___x_630_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_630_, 0, v___x_627_);
lean_ctor_set(v___x_630_, 1, v___x_629_);
return v___x_630_;
}
}
LEAN_EXPORT lean_object* l_Lst_tappend(lean_object* v_a_631_, lean_object* v_b_632_){
_start:
{
lean_object* v___x_633_; lean_object* v___x_634_; lean_object* v___x_635_; lean_object* v___x_636_; lean_object* v___x_637_; 
v___x_633_ = lean_box(13);
v___x_634_ = lean_box(0);
v___x_635_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_635_, 0, v_b_632_);
lean_ctor_set(v___x_635_, 1, v___x_634_);
v___x_636_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_636_, 0, v_a_631_);
lean_ctor_set(v___x_636_, 1, v___x_635_);
v___x_637_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_637_, 0, v___x_633_);
lean_ctor_set(v___x_637_, 1, v___x_636_);
return v___x_637_;
}
}
LEAN_EXPORT lean_object* l_Lst_tget(lean_object* v_a_638_, lean_object* v_b_639_){
_start:
{
lean_object* v___x_640_; lean_object* v___x_641_; lean_object* v___x_642_; lean_object* v___x_643_; lean_object* v___x_644_; 
v___x_640_ = lean_box(14);
v___x_641_ = lean_box(0);
v___x_642_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_642_, 0, v_b_639_);
lean_ctor_set(v___x_642_, 1, v___x_641_);
v___x_643_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_643_, 0, v_a_638_);
lean_ctor_set(v___x_643_, 1, v___x_642_);
v___x_644_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_644_, 0, v___x_640_);
lean_ctor_set(v___x_644_, 1, v___x_643_);
return v___x_644_;
}
}
LEAN_EXPORT lean_object* l_Lst_tset(lean_object* v_a_645_, lean_object* v_b_646_, lean_object* v_c_647_){
_start:
{
lean_object* v___x_648_; lean_object* v___x_649_; lean_object* v___x_650_; lean_object* v___x_651_; lean_object* v___x_652_; lean_object* v___x_653_; 
v___x_648_ = lean_box(15);
v___x_649_ = lean_box(0);
v___x_650_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_650_, 0, v_c_647_);
lean_ctor_set(v___x_650_, 1, v___x_649_);
v___x_651_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_651_, 0, v_b_646_);
lean_ctor_set(v___x_651_, 1, v___x_650_);
v___x_652_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_652_, 0, v_a_645_);
lean_ctor_set(v___x_652_, 1, v___x_651_);
v___x_653_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_653_, 0, v___x_648_);
lean_ctor_set(v___x_653_, 1, v___x_652_);
return v___x_653_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter___redArg(lean_object* v_x_654_, lean_object* v_x_655_, lean_object* v_h__1_656_, lean_object* v_h__2_657_, lean_object* v_h__3_658_, lean_object* v_h__4_659_, lean_object* v_h__5_660_, lean_object* v_h__6_661_, lean_object* v_h__7_662_, lean_object* v_h__8_663_, lean_object* v_h__9_664_, lean_object* v_h__10_665_, lean_object* v_h__11_666_, lean_object* v_h__12_667_, lean_object* v_h__13_668_, lean_object* v_h__14_669_, lean_object* v_h__15_670_, lean_object* v_h__16_671_, lean_object* v_h__17_672_, lean_object* v_h__18_673_, lean_object* v_h__19_674_, lean_object* v_h__20_675_, lean_object* v_h__21_676_, lean_object* v_h__22_677_, lean_object* v_h__23_678_, lean_object* v_h__24_679_, lean_object* v_h__25_680_, lean_object* v_h__26_681_, lean_object* v_h__27_682_, lean_object* v_h__28_683_){
_start:
{
switch(lean_obj_tag(v_x_654_))
{
case 0:
{
lean_object* v_a_684_; lean_object* v___x_685_; 
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
v_a_684_ = lean_ctor_get(v_x_654_, 0);
lean_inc(v_a_684_);
lean_dec_ref_known(v_x_654_, 1);
v___x_685_ = lean_apply_2(v_h__1_656_, v_a_684_, v_x_655_);
return v___x_685_;
}
case 1:
{
lean_object* v_a_686_; lean_object* v___x_687_; 
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__1_656_);
v_a_686_ = lean_ctor_get(v_x_654_, 0);
lean_inc_ref(v_a_686_);
lean_dec_ref_known(v_x_654_, 1);
v___x_687_ = lean_apply_2(v_h__2_657_, v_a_686_, v_x_655_);
return v___x_687_;
}
case 2:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_688_; 
v_tail_688_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_688_) == 1)
{
lean_object* v_tail_689_; 
v_tail_689_ = lean_ctor_get(v_tail_688_, 1);
if (lean_obj_tag(v_tail_689_) == 1)
{
lean_object* v_tail_690_; 
v_tail_690_ = lean_ctor_get(v_tail_689_, 1);
if (lean_obj_tag(v_tail_690_) == 0)
{
lean_object* v_head_691_; lean_object* v_head_692_; lean_object* v_head_693_; lean_object* v___x_694_; 
lean_inc_ref(v_tail_689_);
lean_inc_ref(v_tail_688_);
lean_dec(v_h__4_659_);
v_head_691_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_691_);
lean_dec_ref_known(v_x_655_, 2);
v_head_692_ = lean_ctor_get(v_tail_688_, 0);
lean_inc(v_head_692_);
lean_dec_ref_known(v_tail_688_, 2);
v_head_693_ = lean_ctor_get(v_tail_689_, 0);
lean_inc(v_head_693_);
lean_dec_ref_known(v_tail_689_, 2);
v___x_694_ = lean_apply_3(v_h__3_658_, v_head_691_, v_head_692_, v_head_693_);
return v___x_694_;
}
else
{
lean_object* v___x_695_; 
lean_dec(v_h__3_658_);
v___x_695_ = lean_apply_2(v_h__4_659_, v_x_655_, lean_box(0));
return v___x_695_;
}
}
else
{
lean_object* v___x_696_; 
lean_dec(v_h__3_658_);
v___x_696_ = lean_apply_2(v_h__4_659_, v_x_655_, lean_box(0));
return v___x_696_;
}
}
else
{
lean_object* v___x_697_; 
lean_dec(v_h__3_658_);
v___x_697_ = lean_apply_2(v_h__4_659_, v_x_655_, lean_box(0));
return v___x_697_;
}
}
else
{
lean_object* v___x_698_; 
lean_dec(v_h__3_658_);
v___x_698_ = lean_apply_2(v_h__4_659_, v_x_655_, lean_box(0));
return v___x_698_;
}
}
case 3:
{
lean_object* v_a_699_; lean_object* v___x_700_; 
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
v_a_699_ = lean_ctor_get(v_x_654_, 0);
lean_inc(v_a_699_);
lean_dec_ref_known(v_x_654_, 1);
v___x_700_ = lean_apply_2(v_h__5_660_, v_a_699_, v_x_655_);
return v___x_700_;
}
case 4:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_701_; 
v_tail_701_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_701_) == 1)
{
lean_object* v_tail_702_; 
v_tail_702_ = lean_ctor_get(v_tail_701_, 1);
if (lean_obj_tag(v_tail_702_) == 0)
{
lean_object* v_head_703_; lean_object* v_head_704_; lean_object* v___x_705_; 
lean_inc_ref(v_tail_701_);
lean_dec(v_h__7_662_);
v_head_703_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_703_);
lean_dec_ref_known(v_x_655_, 2);
v_head_704_ = lean_ctor_get(v_tail_701_, 0);
lean_inc(v_head_704_);
lean_dec_ref_known(v_tail_701_, 2);
v___x_705_ = lean_apply_2(v_h__6_661_, v_head_703_, v_head_704_);
return v___x_705_;
}
else
{
lean_object* v___x_706_; 
lean_dec(v_h__6_661_);
v___x_706_ = lean_apply_2(v_h__7_662_, v_x_655_, lean_box(0));
return v___x_706_;
}
}
else
{
lean_object* v___x_707_; 
lean_dec(v_h__6_661_);
v___x_707_ = lean_apply_2(v_h__7_662_, v_x_655_, lean_box(0));
return v___x_707_;
}
}
else
{
lean_object* v___x_708_; 
lean_dec(v_h__6_661_);
v___x_708_ = lean_apply_2(v_h__7_662_, v_x_655_, lean_box(0));
return v___x_708_;
}
}
case 5:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_709_; 
v_tail_709_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_709_) == 1)
{
lean_object* v_tail_710_; 
v_tail_710_ = lean_ctor_get(v_tail_709_, 1);
if (lean_obj_tag(v_tail_710_) == 0)
{
lean_object* v_head_711_; lean_object* v_head_712_; lean_object* v___x_713_; 
lean_inc_ref(v_tail_709_);
lean_dec(v_h__9_664_);
v_head_711_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_711_);
lean_dec_ref_known(v_x_655_, 2);
v_head_712_ = lean_ctor_get(v_tail_709_, 0);
lean_inc(v_head_712_);
lean_dec_ref_known(v_tail_709_, 2);
v___x_713_ = lean_apply_2(v_h__8_663_, v_head_711_, v_head_712_);
return v___x_713_;
}
else
{
lean_object* v___x_714_; 
lean_dec(v_h__8_663_);
v___x_714_ = lean_apply_2(v_h__9_664_, v_x_655_, lean_box(0));
return v___x_714_;
}
}
else
{
lean_object* v___x_715_; 
lean_dec(v_h__8_663_);
v___x_715_ = lean_apply_2(v_h__9_664_, v_x_655_, lean_box(0));
return v___x_715_;
}
}
else
{
lean_object* v___x_716_; 
lean_dec(v_h__8_663_);
v___x_716_ = lean_apply_2(v_h__9_664_, v_x_655_, lean_box(0));
return v___x_716_;
}
}
case 6:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_717_; 
v_tail_717_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_717_) == 1)
{
lean_object* v_tail_718_; 
v_tail_718_ = lean_ctor_get(v_tail_717_, 1);
if (lean_obj_tag(v_tail_718_) == 0)
{
lean_object* v_head_719_; lean_object* v_head_720_; lean_object* v___x_721_; 
lean_inc_ref(v_tail_717_);
lean_dec(v_h__11_666_);
v_head_719_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_719_);
lean_dec_ref_known(v_x_655_, 2);
v_head_720_ = lean_ctor_get(v_tail_717_, 0);
lean_inc(v_head_720_);
lean_dec_ref_known(v_tail_717_, 2);
v___x_721_ = lean_apply_2(v_h__10_665_, v_head_719_, v_head_720_);
return v___x_721_;
}
else
{
lean_object* v___x_722_; 
lean_dec(v_h__10_665_);
v___x_722_ = lean_apply_2(v_h__11_666_, v_x_655_, lean_box(0));
return v___x_722_;
}
}
else
{
lean_object* v___x_723_; 
lean_dec(v_h__10_665_);
v___x_723_ = lean_apply_2(v_h__11_666_, v_x_655_, lean_box(0));
return v___x_723_;
}
}
else
{
lean_object* v___x_724_; 
lean_dec(v_h__10_665_);
v___x_724_ = lean_apply_2(v_h__11_666_, v_x_655_, lean_box(0));
return v___x_724_;
}
}
case 7:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_725_; 
v_tail_725_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_725_) == 1)
{
lean_object* v_tail_726_; 
v_tail_726_ = lean_ctor_get(v_tail_725_, 1);
if (lean_obj_tag(v_tail_726_) == 0)
{
lean_object* v_head_727_; lean_object* v_head_728_; lean_object* v___x_729_; 
lean_inc_ref(v_tail_725_);
lean_dec(v_h__13_668_);
v_head_727_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_727_);
lean_dec_ref_known(v_x_655_, 2);
v_head_728_ = lean_ctor_get(v_tail_725_, 0);
lean_inc(v_head_728_);
lean_dec_ref_known(v_tail_725_, 2);
v___x_729_ = lean_apply_2(v_h__12_667_, v_head_727_, v_head_728_);
return v___x_729_;
}
else
{
lean_object* v___x_730_; 
lean_dec(v_h__12_667_);
v___x_730_ = lean_apply_2(v_h__13_668_, v_x_655_, lean_box(0));
return v___x_730_;
}
}
else
{
lean_object* v___x_731_; 
lean_dec(v_h__12_667_);
v___x_731_ = lean_apply_2(v_h__13_668_, v_x_655_, lean_box(0));
return v___x_731_;
}
}
else
{
lean_object* v___x_732_; 
lean_dec(v_h__12_667_);
v___x_732_ = lean_apply_2(v_h__13_668_, v_x_655_, lean_box(0));
return v___x_732_;
}
}
case 8:
{
lean_object* v___x_733_; 
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
v___x_733_ = lean_apply_1(v_h__14_669_, v_x_655_);
return v___x_733_;
}
case 9:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_734_; 
v_tail_734_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_734_) == 1)
{
lean_object* v_tail_735_; 
v_tail_735_ = lean_ctor_get(v_tail_734_, 1);
if (lean_obj_tag(v_tail_735_) == 0)
{
lean_object* v_head_736_; lean_object* v_head_737_; lean_object* v___x_738_; 
lean_inc_ref(v_tail_734_);
lean_dec(v_h__16_671_);
v_head_736_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_736_);
lean_dec_ref_known(v_x_655_, 2);
v_head_737_ = lean_ctor_get(v_tail_734_, 0);
lean_inc(v_head_737_);
lean_dec_ref_known(v_tail_734_, 2);
v___x_738_ = lean_apply_2(v_h__15_670_, v_head_736_, v_head_737_);
return v___x_738_;
}
else
{
lean_object* v___x_739_; 
lean_dec(v_h__15_670_);
v___x_739_ = lean_apply_2(v_h__16_671_, v_x_655_, lean_box(0));
return v___x_739_;
}
}
else
{
lean_object* v___x_740_; 
lean_dec(v_h__15_670_);
v___x_740_ = lean_apply_2(v_h__16_671_, v_x_655_, lean_box(0));
return v___x_740_;
}
}
else
{
lean_object* v___x_741_; 
lean_dec(v_h__15_670_);
v___x_741_ = lean_apply_2(v_h__16_671_, v_x_655_, lean_box(0));
return v___x_741_;
}
}
case 10:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_742_; 
v_tail_742_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_742_) == 1)
{
lean_object* v_tail_743_; 
v_tail_743_ = lean_ctor_get(v_tail_742_, 1);
if (lean_obj_tag(v_tail_743_) == 0)
{
lean_object* v_head_744_; lean_object* v_head_745_; lean_object* v___x_746_; 
lean_inc_ref(v_tail_742_);
lean_dec(v_h__18_673_);
v_head_744_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_744_);
lean_dec_ref_known(v_x_655_, 2);
v_head_745_ = lean_ctor_get(v_tail_742_, 0);
lean_inc(v_head_745_);
lean_dec_ref_known(v_tail_742_, 2);
v___x_746_ = lean_apply_2(v_h__17_672_, v_head_744_, v_head_745_);
return v___x_746_;
}
else
{
lean_object* v___x_747_; 
lean_dec(v_h__17_672_);
v___x_747_ = lean_apply_2(v_h__18_673_, v_x_655_, lean_box(0));
return v___x_747_;
}
}
else
{
lean_object* v___x_748_; 
lean_dec(v_h__17_672_);
v___x_748_ = lean_apply_2(v_h__18_673_, v_x_655_, lean_box(0));
return v___x_748_;
}
}
else
{
lean_object* v___x_749_; 
lean_dec(v_h__17_672_);
v___x_749_ = lean_apply_2(v_h__18_673_, v_x_655_, lean_box(0));
return v___x_749_;
}
}
case 11:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_750_; 
v_tail_750_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_750_) == 0)
{
lean_object* v_head_751_; lean_object* v___x_752_; 
lean_dec(v_h__20_675_);
v_head_751_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_751_);
lean_dec_ref_known(v_x_655_, 2);
v___x_752_ = lean_apply_1(v_h__19_674_, v_head_751_);
return v___x_752_;
}
else
{
lean_object* v___x_753_; 
lean_dec(v_h__19_674_);
v___x_753_ = lean_apply_2(v_h__20_675_, v_x_655_, lean_box(0));
return v___x_753_;
}
}
else
{
lean_object* v___x_754_; 
lean_dec(v_h__19_674_);
v___x_754_ = lean_apply_2(v_h__20_675_, v_x_655_, lean_box(0));
return v___x_754_;
}
}
case 12:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_755_; 
v_tail_755_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_755_) == 0)
{
lean_object* v_head_756_; lean_object* v___x_757_; 
lean_dec(v_h__22_677_);
v_head_756_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_756_);
lean_dec_ref_known(v_x_655_, 2);
v___x_757_ = lean_apply_1(v_h__21_676_, v_head_756_);
return v___x_757_;
}
else
{
lean_object* v___x_758_; 
lean_dec(v_h__21_676_);
v___x_758_ = lean_apply_2(v_h__22_677_, v_x_655_, lean_box(0));
return v___x_758_;
}
}
else
{
lean_object* v___x_759_; 
lean_dec(v_h__21_676_);
v___x_759_ = lean_apply_2(v_h__22_677_, v_x_655_, lean_box(0));
return v___x_759_;
}
}
case 13:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_760_; 
v_tail_760_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_760_) == 1)
{
lean_object* v_tail_761_; 
v_tail_761_ = lean_ctor_get(v_tail_760_, 1);
if (lean_obj_tag(v_tail_761_) == 0)
{
lean_object* v_head_762_; lean_object* v_head_763_; lean_object* v___x_764_; 
lean_inc_ref(v_tail_760_);
lean_dec(v_h__24_679_);
v_head_762_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_762_);
lean_dec_ref_known(v_x_655_, 2);
v_head_763_ = lean_ctor_get(v_tail_760_, 0);
lean_inc(v_head_763_);
lean_dec_ref_known(v_tail_760_, 2);
v___x_764_ = lean_apply_2(v_h__23_678_, v_head_762_, v_head_763_);
return v___x_764_;
}
else
{
lean_object* v___x_765_; 
lean_dec(v_h__23_678_);
v___x_765_ = lean_apply_2(v_h__24_679_, v_x_655_, lean_box(0));
return v___x_765_;
}
}
else
{
lean_object* v___x_766_; 
lean_dec(v_h__23_678_);
v___x_766_ = lean_apply_2(v_h__24_679_, v_x_655_, lean_box(0));
return v___x_766_;
}
}
else
{
lean_object* v___x_767_; 
lean_dec(v_h__23_678_);
v___x_767_ = lean_apply_2(v_h__24_679_, v_x_655_, lean_box(0));
return v___x_767_;
}
}
case 14:
{
lean_dec(v_h__28_683_);
lean_dec(v_h__27_682_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_768_; 
v_tail_768_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_768_) == 1)
{
lean_object* v_tail_769_; 
v_tail_769_ = lean_ctor_get(v_tail_768_, 1);
if (lean_obj_tag(v_tail_769_) == 0)
{
lean_object* v_head_770_; lean_object* v_head_771_; lean_object* v___x_772_; 
lean_inc_ref(v_tail_768_);
lean_dec(v_h__26_681_);
v_head_770_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_770_);
lean_dec_ref_known(v_x_655_, 2);
v_head_771_ = lean_ctor_get(v_tail_768_, 0);
lean_inc(v_head_771_);
lean_dec_ref_known(v_tail_768_, 2);
v___x_772_ = lean_apply_2(v_h__25_680_, v_head_770_, v_head_771_);
return v___x_772_;
}
else
{
lean_object* v___x_773_; 
lean_dec(v_h__25_680_);
v___x_773_ = lean_apply_2(v_h__26_681_, v_x_655_, lean_box(0));
return v___x_773_;
}
}
else
{
lean_object* v___x_774_; 
lean_dec(v_h__25_680_);
v___x_774_ = lean_apply_2(v_h__26_681_, v_x_655_, lean_box(0));
return v___x_774_;
}
}
else
{
lean_object* v___x_775_; 
lean_dec(v_h__25_680_);
v___x_775_ = lean_apply_2(v_h__26_681_, v_x_655_, lean_box(0));
return v___x_775_;
}
}
default: 
{
lean_dec(v_h__26_681_);
lean_dec(v_h__25_680_);
lean_dec(v_h__24_679_);
lean_dec(v_h__23_678_);
lean_dec(v_h__22_677_);
lean_dec(v_h__21_676_);
lean_dec(v_h__20_675_);
lean_dec(v_h__19_674_);
lean_dec(v_h__18_673_);
lean_dec(v_h__17_672_);
lean_dec(v_h__16_671_);
lean_dec(v_h__15_670_);
lean_dec(v_h__14_669_);
lean_dec(v_h__13_668_);
lean_dec(v_h__12_667_);
lean_dec(v_h__11_666_);
lean_dec(v_h__10_665_);
lean_dec(v_h__9_664_);
lean_dec(v_h__8_663_);
lean_dec(v_h__7_662_);
lean_dec(v_h__6_661_);
lean_dec(v_h__5_660_);
lean_dec(v_h__4_659_);
lean_dec(v_h__3_658_);
lean_dec(v_h__2_657_);
lean_dec(v_h__1_656_);
if (lean_obj_tag(v_x_655_) == 1)
{
lean_object* v_tail_776_; 
v_tail_776_ = lean_ctor_get(v_x_655_, 1);
if (lean_obj_tag(v_tail_776_) == 1)
{
lean_object* v_tail_777_; 
v_tail_777_ = lean_ctor_get(v_tail_776_, 1);
if (lean_obj_tag(v_tail_777_) == 1)
{
lean_object* v_tail_778_; 
v_tail_778_ = lean_ctor_get(v_tail_777_, 1);
if (lean_obj_tag(v_tail_778_) == 0)
{
lean_object* v_head_779_; lean_object* v_head_780_; lean_object* v_head_781_; lean_object* v___x_782_; 
lean_inc_ref(v_tail_777_);
lean_inc_ref(v_tail_776_);
lean_dec(v_h__28_683_);
v_head_779_ = lean_ctor_get(v_x_655_, 0);
lean_inc(v_head_779_);
lean_dec_ref_known(v_x_655_, 2);
v_head_780_ = lean_ctor_get(v_tail_776_, 0);
lean_inc(v_head_780_);
lean_dec_ref_known(v_tail_776_, 2);
v_head_781_ = lean_ctor_get(v_tail_777_, 0);
lean_inc(v_head_781_);
lean_dec_ref_known(v_tail_777_, 2);
v___x_782_ = lean_apply_3(v_h__27_682_, v_head_779_, v_head_780_, v_head_781_);
return v___x_782_;
}
else
{
lean_object* v___x_783_; 
lean_dec(v_h__27_682_);
v___x_783_ = lean_apply_2(v_h__28_683_, v_x_655_, lean_box(0));
return v___x_783_;
}
}
else
{
lean_object* v___x_784_; 
lean_dec(v_h__27_682_);
v___x_784_ = lean_apply_2(v_h__28_683_, v_x_655_, lean_box(0));
return v___x_784_;
}
}
else
{
lean_object* v___x_785_; 
lean_dec(v_h__27_682_);
v___x_785_ = lean_apply_2(v_h__28_683_, v_x_655_, lean_box(0));
return v___x_785_;
}
}
else
{
lean_object* v___x_786_; 
lean_dec(v_h__27_682_);
v___x_786_ = lean_apply_2(v_h__28_683_, v_x_655_, lean_box(0));
return v___x_786_;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter___redArg___boxed(lean_object** _args){
lean_object* v_x_787_ = _args[0];
lean_object* v_x_788_ = _args[1];
lean_object* v_h__1_789_ = _args[2];
lean_object* v_h__2_790_ = _args[3];
lean_object* v_h__3_791_ = _args[4];
lean_object* v_h__4_792_ = _args[5];
lean_object* v_h__5_793_ = _args[6];
lean_object* v_h__6_794_ = _args[7];
lean_object* v_h__7_795_ = _args[8];
lean_object* v_h__8_796_ = _args[9];
lean_object* v_h__9_797_ = _args[10];
lean_object* v_h__10_798_ = _args[11];
lean_object* v_h__11_799_ = _args[12];
lean_object* v_h__12_800_ = _args[13];
lean_object* v_h__13_801_ = _args[14];
lean_object* v_h__14_802_ = _args[15];
lean_object* v_h__15_803_ = _args[16];
lean_object* v_h__16_804_ = _args[17];
lean_object* v_h__17_805_ = _args[18];
lean_object* v_h__18_806_ = _args[19];
lean_object* v_h__19_807_ = _args[20];
lean_object* v_h__20_808_ = _args[21];
lean_object* v_h__21_809_ = _args[22];
lean_object* v_h__22_810_ = _args[23];
lean_object* v_h__23_811_ = _args[24];
lean_object* v_h__24_812_ = _args[25];
lean_object* v_h__25_813_ = _args[26];
lean_object* v_h__26_814_ = _args[27];
lean_object* v_h__27_815_ = _args[28];
lean_object* v_h__28_816_ = _args[29];
_start:
{
lean_object* v_res_817_; 
v_res_817_ = l___private_Lst_0__Lst_I_match__1_splitter___redArg(v_x_787_, v_x_788_, v_h__1_789_, v_h__2_790_, v_h__3_791_, v_h__4_792_, v_h__5_793_, v_h__6_794_, v_h__7_795_, v_h__8_796_, v_h__9_797_, v_h__10_798_, v_h__11_799_, v_h__12_800_, v_h__13_801_, v_h__14_802_, v_h__15_803_, v_h__16_804_, v_h__17_805_, v_h__18_806_, v_h__19_807_, v_h__20_808_, v_h__21_809_, v_h__22_810_, v_h__23_811_, v_h__24_812_, v_h__25_813_, v_h__26_814_, v_h__27_815_, v_h__28_816_);
return v_res_817_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter(lean_object* v_motive_818_, lean_object* v_x_819_, lean_object* v_x_820_, lean_object* v_h__1_821_, lean_object* v_h__2_822_, lean_object* v_h__3_823_, lean_object* v_h__4_824_, lean_object* v_h__5_825_, lean_object* v_h__6_826_, lean_object* v_h__7_827_, lean_object* v_h__8_828_, lean_object* v_h__9_829_, lean_object* v_h__10_830_, lean_object* v_h__11_831_, lean_object* v_h__12_832_, lean_object* v_h__13_833_, lean_object* v_h__14_834_, lean_object* v_h__15_835_, lean_object* v_h__16_836_, lean_object* v_h__17_837_, lean_object* v_h__18_838_, lean_object* v_h__19_839_, lean_object* v_h__20_840_, lean_object* v_h__21_841_, lean_object* v_h__22_842_, lean_object* v_h__23_843_, lean_object* v_h__24_844_, lean_object* v_h__25_845_, lean_object* v_h__26_846_, lean_object* v_h__27_847_, lean_object* v_h__28_848_){
_start:
{
switch(lean_obj_tag(v_x_819_))
{
case 0:
{
lean_object* v_a_849_; lean_object* v___x_850_; 
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
v_a_849_ = lean_ctor_get(v_x_819_, 0);
lean_inc(v_a_849_);
lean_dec_ref_known(v_x_819_, 1);
v___x_850_ = lean_apply_2(v_h__1_821_, v_a_849_, v_x_820_);
return v___x_850_;
}
case 1:
{
lean_object* v_a_851_; lean_object* v___x_852_; 
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__1_821_);
v_a_851_ = lean_ctor_get(v_x_819_, 0);
lean_inc_ref(v_a_851_);
lean_dec_ref_known(v_x_819_, 1);
v___x_852_ = lean_apply_2(v_h__2_822_, v_a_851_, v_x_820_);
return v___x_852_;
}
case 2:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_853_; 
v_tail_853_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_853_) == 1)
{
lean_object* v_tail_854_; 
v_tail_854_ = lean_ctor_get(v_tail_853_, 1);
if (lean_obj_tag(v_tail_854_) == 1)
{
lean_object* v_tail_855_; 
v_tail_855_ = lean_ctor_get(v_tail_854_, 1);
if (lean_obj_tag(v_tail_855_) == 0)
{
lean_object* v_head_856_; lean_object* v_head_857_; lean_object* v_head_858_; lean_object* v___x_859_; 
lean_inc_ref(v_tail_854_);
lean_inc_ref(v_tail_853_);
lean_dec(v_h__4_824_);
v_head_856_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_856_);
lean_dec_ref_known(v_x_820_, 2);
v_head_857_ = lean_ctor_get(v_tail_853_, 0);
lean_inc(v_head_857_);
lean_dec_ref_known(v_tail_853_, 2);
v_head_858_ = lean_ctor_get(v_tail_854_, 0);
lean_inc(v_head_858_);
lean_dec_ref_known(v_tail_854_, 2);
v___x_859_ = lean_apply_3(v_h__3_823_, v_head_856_, v_head_857_, v_head_858_);
return v___x_859_;
}
else
{
lean_object* v___x_860_; 
lean_dec(v_h__3_823_);
v___x_860_ = lean_apply_2(v_h__4_824_, v_x_820_, lean_box(0));
return v___x_860_;
}
}
else
{
lean_object* v___x_861_; 
lean_dec(v_h__3_823_);
v___x_861_ = lean_apply_2(v_h__4_824_, v_x_820_, lean_box(0));
return v___x_861_;
}
}
else
{
lean_object* v___x_862_; 
lean_dec(v_h__3_823_);
v___x_862_ = lean_apply_2(v_h__4_824_, v_x_820_, lean_box(0));
return v___x_862_;
}
}
else
{
lean_object* v___x_863_; 
lean_dec(v_h__3_823_);
v___x_863_ = lean_apply_2(v_h__4_824_, v_x_820_, lean_box(0));
return v___x_863_;
}
}
case 3:
{
lean_object* v_a_864_; lean_object* v___x_865_; 
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
v_a_864_ = lean_ctor_get(v_x_819_, 0);
lean_inc(v_a_864_);
lean_dec_ref_known(v_x_819_, 1);
v___x_865_ = lean_apply_2(v_h__5_825_, v_a_864_, v_x_820_);
return v___x_865_;
}
case 4:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_866_; 
v_tail_866_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_866_) == 1)
{
lean_object* v_tail_867_; 
v_tail_867_ = lean_ctor_get(v_tail_866_, 1);
if (lean_obj_tag(v_tail_867_) == 0)
{
lean_object* v_head_868_; lean_object* v_head_869_; lean_object* v___x_870_; 
lean_inc_ref(v_tail_866_);
lean_dec(v_h__7_827_);
v_head_868_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_868_);
lean_dec_ref_known(v_x_820_, 2);
v_head_869_ = lean_ctor_get(v_tail_866_, 0);
lean_inc(v_head_869_);
lean_dec_ref_known(v_tail_866_, 2);
v___x_870_ = lean_apply_2(v_h__6_826_, v_head_868_, v_head_869_);
return v___x_870_;
}
else
{
lean_object* v___x_871_; 
lean_dec(v_h__6_826_);
v___x_871_ = lean_apply_2(v_h__7_827_, v_x_820_, lean_box(0));
return v___x_871_;
}
}
else
{
lean_object* v___x_872_; 
lean_dec(v_h__6_826_);
v___x_872_ = lean_apply_2(v_h__7_827_, v_x_820_, lean_box(0));
return v___x_872_;
}
}
else
{
lean_object* v___x_873_; 
lean_dec(v_h__6_826_);
v___x_873_ = lean_apply_2(v_h__7_827_, v_x_820_, lean_box(0));
return v___x_873_;
}
}
case 5:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_874_; 
v_tail_874_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_874_) == 1)
{
lean_object* v_tail_875_; 
v_tail_875_ = lean_ctor_get(v_tail_874_, 1);
if (lean_obj_tag(v_tail_875_) == 0)
{
lean_object* v_head_876_; lean_object* v_head_877_; lean_object* v___x_878_; 
lean_inc_ref(v_tail_874_);
lean_dec(v_h__9_829_);
v_head_876_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_876_);
lean_dec_ref_known(v_x_820_, 2);
v_head_877_ = lean_ctor_get(v_tail_874_, 0);
lean_inc(v_head_877_);
lean_dec_ref_known(v_tail_874_, 2);
v___x_878_ = lean_apply_2(v_h__8_828_, v_head_876_, v_head_877_);
return v___x_878_;
}
else
{
lean_object* v___x_879_; 
lean_dec(v_h__8_828_);
v___x_879_ = lean_apply_2(v_h__9_829_, v_x_820_, lean_box(0));
return v___x_879_;
}
}
else
{
lean_object* v___x_880_; 
lean_dec(v_h__8_828_);
v___x_880_ = lean_apply_2(v_h__9_829_, v_x_820_, lean_box(0));
return v___x_880_;
}
}
else
{
lean_object* v___x_881_; 
lean_dec(v_h__8_828_);
v___x_881_ = lean_apply_2(v_h__9_829_, v_x_820_, lean_box(0));
return v___x_881_;
}
}
case 6:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_882_; 
v_tail_882_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_882_) == 1)
{
lean_object* v_tail_883_; 
v_tail_883_ = lean_ctor_get(v_tail_882_, 1);
if (lean_obj_tag(v_tail_883_) == 0)
{
lean_object* v_head_884_; lean_object* v_head_885_; lean_object* v___x_886_; 
lean_inc_ref(v_tail_882_);
lean_dec(v_h__11_831_);
v_head_884_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_884_);
lean_dec_ref_known(v_x_820_, 2);
v_head_885_ = lean_ctor_get(v_tail_882_, 0);
lean_inc(v_head_885_);
lean_dec_ref_known(v_tail_882_, 2);
v___x_886_ = lean_apply_2(v_h__10_830_, v_head_884_, v_head_885_);
return v___x_886_;
}
else
{
lean_object* v___x_887_; 
lean_dec(v_h__10_830_);
v___x_887_ = lean_apply_2(v_h__11_831_, v_x_820_, lean_box(0));
return v___x_887_;
}
}
else
{
lean_object* v___x_888_; 
lean_dec(v_h__10_830_);
v___x_888_ = lean_apply_2(v_h__11_831_, v_x_820_, lean_box(0));
return v___x_888_;
}
}
else
{
lean_object* v___x_889_; 
lean_dec(v_h__10_830_);
v___x_889_ = lean_apply_2(v_h__11_831_, v_x_820_, lean_box(0));
return v___x_889_;
}
}
case 7:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_890_; 
v_tail_890_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_890_) == 1)
{
lean_object* v_tail_891_; 
v_tail_891_ = lean_ctor_get(v_tail_890_, 1);
if (lean_obj_tag(v_tail_891_) == 0)
{
lean_object* v_head_892_; lean_object* v_head_893_; lean_object* v___x_894_; 
lean_inc_ref(v_tail_890_);
lean_dec(v_h__13_833_);
v_head_892_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_892_);
lean_dec_ref_known(v_x_820_, 2);
v_head_893_ = lean_ctor_get(v_tail_890_, 0);
lean_inc(v_head_893_);
lean_dec_ref_known(v_tail_890_, 2);
v___x_894_ = lean_apply_2(v_h__12_832_, v_head_892_, v_head_893_);
return v___x_894_;
}
else
{
lean_object* v___x_895_; 
lean_dec(v_h__12_832_);
v___x_895_ = lean_apply_2(v_h__13_833_, v_x_820_, lean_box(0));
return v___x_895_;
}
}
else
{
lean_object* v___x_896_; 
lean_dec(v_h__12_832_);
v___x_896_ = lean_apply_2(v_h__13_833_, v_x_820_, lean_box(0));
return v___x_896_;
}
}
else
{
lean_object* v___x_897_; 
lean_dec(v_h__12_832_);
v___x_897_ = lean_apply_2(v_h__13_833_, v_x_820_, lean_box(0));
return v___x_897_;
}
}
case 8:
{
lean_object* v___x_898_; 
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
v___x_898_ = lean_apply_1(v_h__14_834_, v_x_820_);
return v___x_898_;
}
case 9:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_899_; 
v_tail_899_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_899_) == 1)
{
lean_object* v_tail_900_; 
v_tail_900_ = lean_ctor_get(v_tail_899_, 1);
if (lean_obj_tag(v_tail_900_) == 0)
{
lean_object* v_head_901_; lean_object* v_head_902_; lean_object* v___x_903_; 
lean_inc_ref(v_tail_899_);
lean_dec(v_h__16_836_);
v_head_901_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_901_);
lean_dec_ref_known(v_x_820_, 2);
v_head_902_ = lean_ctor_get(v_tail_899_, 0);
lean_inc(v_head_902_);
lean_dec_ref_known(v_tail_899_, 2);
v___x_903_ = lean_apply_2(v_h__15_835_, v_head_901_, v_head_902_);
return v___x_903_;
}
else
{
lean_object* v___x_904_; 
lean_dec(v_h__15_835_);
v___x_904_ = lean_apply_2(v_h__16_836_, v_x_820_, lean_box(0));
return v___x_904_;
}
}
else
{
lean_object* v___x_905_; 
lean_dec(v_h__15_835_);
v___x_905_ = lean_apply_2(v_h__16_836_, v_x_820_, lean_box(0));
return v___x_905_;
}
}
else
{
lean_object* v___x_906_; 
lean_dec(v_h__15_835_);
v___x_906_ = lean_apply_2(v_h__16_836_, v_x_820_, lean_box(0));
return v___x_906_;
}
}
case 10:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_907_; 
v_tail_907_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_907_) == 1)
{
lean_object* v_tail_908_; 
v_tail_908_ = lean_ctor_get(v_tail_907_, 1);
if (lean_obj_tag(v_tail_908_) == 0)
{
lean_object* v_head_909_; lean_object* v_head_910_; lean_object* v___x_911_; 
lean_inc_ref(v_tail_907_);
lean_dec(v_h__18_838_);
v_head_909_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_909_);
lean_dec_ref_known(v_x_820_, 2);
v_head_910_ = lean_ctor_get(v_tail_907_, 0);
lean_inc(v_head_910_);
lean_dec_ref_known(v_tail_907_, 2);
v___x_911_ = lean_apply_2(v_h__17_837_, v_head_909_, v_head_910_);
return v___x_911_;
}
else
{
lean_object* v___x_912_; 
lean_dec(v_h__17_837_);
v___x_912_ = lean_apply_2(v_h__18_838_, v_x_820_, lean_box(0));
return v___x_912_;
}
}
else
{
lean_object* v___x_913_; 
lean_dec(v_h__17_837_);
v___x_913_ = lean_apply_2(v_h__18_838_, v_x_820_, lean_box(0));
return v___x_913_;
}
}
else
{
lean_object* v___x_914_; 
lean_dec(v_h__17_837_);
v___x_914_ = lean_apply_2(v_h__18_838_, v_x_820_, lean_box(0));
return v___x_914_;
}
}
case 11:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_915_; 
v_tail_915_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_915_) == 0)
{
lean_object* v_head_916_; lean_object* v___x_917_; 
lean_dec(v_h__20_840_);
v_head_916_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_916_);
lean_dec_ref_known(v_x_820_, 2);
v___x_917_ = lean_apply_1(v_h__19_839_, v_head_916_);
return v___x_917_;
}
else
{
lean_object* v___x_918_; 
lean_dec(v_h__19_839_);
v___x_918_ = lean_apply_2(v_h__20_840_, v_x_820_, lean_box(0));
return v___x_918_;
}
}
else
{
lean_object* v___x_919_; 
lean_dec(v_h__19_839_);
v___x_919_ = lean_apply_2(v_h__20_840_, v_x_820_, lean_box(0));
return v___x_919_;
}
}
case 12:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_920_; 
v_tail_920_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_920_) == 0)
{
lean_object* v_head_921_; lean_object* v___x_922_; 
lean_dec(v_h__22_842_);
v_head_921_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_921_);
lean_dec_ref_known(v_x_820_, 2);
v___x_922_ = lean_apply_1(v_h__21_841_, v_head_921_);
return v___x_922_;
}
else
{
lean_object* v___x_923_; 
lean_dec(v_h__21_841_);
v___x_923_ = lean_apply_2(v_h__22_842_, v_x_820_, lean_box(0));
return v___x_923_;
}
}
else
{
lean_object* v___x_924_; 
lean_dec(v_h__21_841_);
v___x_924_ = lean_apply_2(v_h__22_842_, v_x_820_, lean_box(0));
return v___x_924_;
}
}
case 13:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_925_; 
v_tail_925_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_925_) == 1)
{
lean_object* v_tail_926_; 
v_tail_926_ = lean_ctor_get(v_tail_925_, 1);
if (lean_obj_tag(v_tail_926_) == 0)
{
lean_object* v_head_927_; lean_object* v_head_928_; lean_object* v___x_929_; 
lean_inc_ref(v_tail_925_);
lean_dec(v_h__24_844_);
v_head_927_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_927_);
lean_dec_ref_known(v_x_820_, 2);
v_head_928_ = lean_ctor_get(v_tail_925_, 0);
lean_inc(v_head_928_);
lean_dec_ref_known(v_tail_925_, 2);
v___x_929_ = lean_apply_2(v_h__23_843_, v_head_927_, v_head_928_);
return v___x_929_;
}
else
{
lean_object* v___x_930_; 
lean_dec(v_h__23_843_);
v___x_930_ = lean_apply_2(v_h__24_844_, v_x_820_, lean_box(0));
return v___x_930_;
}
}
else
{
lean_object* v___x_931_; 
lean_dec(v_h__23_843_);
v___x_931_ = lean_apply_2(v_h__24_844_, v_x_820_, lean_box(0));
return v___x_931_;
}
}
else
{
lean_object* v___x_932_; 
lean_dec(v_h__23_843_);
v___x_932_ = lean_apply_2(v_h__24_844_, v_x_820_, lean_box(0));
return v___x_932_;
}
}
case 14:
{
lean_dec(v_h__28_848_);
lean_dec(v_h__27_847_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_933_; 
v_tail_933_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_933_) == 1)
{
lean_object* v_tail_934_; 
v_tail_934_ = lean_ctor_get(v_tail_933_, 1);
if (lean_obj_tag(v_tail_934_) == 0)
{
lean_object* v_head_935_; lean_object* v_head_936_; lean_object* v___x_937_; 
lean_inc_ref(v_tail_933_);
lean_dec(v_h__26_846_);
v_head_935_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_935_);
lean_dec_ref_known(v_x_820_, 2);
v_head_936_ = lean_ctor_get(v_tail_933_, 0);
lean_inc(v_head_936_);
lean_dec_ref_known(v_tail_933_, 2);
v___x_937_ = lean_apply_2(v_h__25_845_, v_head_935_, v_head_936_);
return v___x_937_;
}
else
{
lean_object* v___x_938_; 
lean_dec(v_h__25_845_);
v___x_938_ = lean_apply_2(v_h__26_846_, v_x_820_, lean_box(0));
return v___x_938_;
}
}
else
{
lean_object* v___x_939_; 
lean_dec(v_h__25_845_);
v___x_939_ = lean_apply_2(v_h__26_846_, v_x_820_, lean_box(0));
return v___x_939_;
}
}
else
{
lean_object* v___x_940_; 
lean_dec(v_h__25_845_);
v___x_940_ = lean_apply_2(v_h__26_846_, v_x_820_, lean_box(0));
return v___x_940_;
}
}
default: 
{
lean_dec(v_h__26_846_);
lean_dec(v_h__25_845_);
lean_dec(v_h__24_844_);
lean_dec(v_h__23_843_);
lean_dec(v_h__22_842_);
lean_dec(v_h__21_841_);
lean_dec(v_h__20_840_);
lean_dec(v_h__19_839_);
lean_dec(v_h__18_838_);
lean_dec(v_h__17_837_);
lean_dec(v_h__16_836_);
lean_dec(v_h__15_835_);
lean_dec(v_h__14_834_);
lean_dec(v_h__13_833_);
lean_dec(v_h__12_832_);
lean_dec(v_h__11_831_);
lean_dec(v_h__10_830_);
lean_dec(v_h__9_829_);
lean_dec(v_h__8_828_);
lean_dec(v_h__7_827_);
lean_dec(v_h__6_826_);
lean_dec(v_h__5_825_);
lean_dec(v_h__4_824_);
lean_dec(v_h__3_823_);
lean_dec(v_h__2_822_);
lean_dec(v_h__1_821_);
if (lean_obj_tag(v_x_820_) == 1)
{
lean_object* v_tail_941_; 
v_tail_941_ = lean_ctor_get(v_x_820_, 1);
if (lean_obj_tag(v_tail_941_) == 1)
{
lean_object* v_tail_942_; 
v_tail_942_ = lean_ctor_get(v_tail_941_, 1);
if (lean_obj_tag(v_tail_942_) == 1)
{
lean_object* v_tail_943_; 
v_tail_943_ = lean_ctor_get(v_tail_942_, 1);
if (lean_obj_tag(v_tail_943_) == 0)
{
lean_object* v_head_944_; lean_object* v_head_945_; lean_object* v_head_946_; lean_object* v___x_947_; 
lean_inc_ref(v_tail_942_);
lean_inc_ref(v_tail_941_);
lean_dec(v_h__28_848_);
v_head_944_ = lean_ctor_get(v_x_820_, 0);
lean_inc(v_head_944_);
lean_dec_ref_known(v_x_820_, 2);
v_head_945_ = lean_ctor_get(v_tail_941_, 0);
lean_inc(v_head_945_);
lean_dec_ref_known(v_tail_941_, 2);
v_head_946_ = lean_ctor_get(v_tail_942_, 0);
lean_inc(v_head_946_);
lean_dec_ref_known(v_tail_942_, 2);
v___x_947_ = lean_apply_3(v_h__27_847_, v_head_944_, v_head_945_, v_head_946_);
return v___x_947_;
}
else
{
lean_object* v___x_948_; 
lean_dec(v_h__27_847_);
v___x_948_ = lean_apply_2(v_h__28_848_, v_x_820_, lean_box(0));
return v___x_948_;
}
}
else
{
lean_object* v___x_949_; 
lean_dec(v_h__27_847_);
v___x_949_ = lean_apply_2(v_h__28_848_, v_x_820_, lean_box(0));
return v___x_949_;
}
}
else
{
lean_object* v___x_950_; 
lean_dec(v_h__27_847_);
v___x_950_ = lean_apply_2(v_h__28_848_, v_x_820_, lean_box(0));
return v___x_950_;
}
}
else
{
lean_object* v___x_951_; 
lean_dec(v_h__27_847_);
v___x_951_ = lean_apply_2(v_h__28_848_, v_x_820_, lean_box(0));
return v___x_951_;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_I_match__1_splitter___boxed(lean_object** _args){
lean_object* v_motive_952_ = _args[0];
lean_object* v_x_953_ = _args[1];
lean_object* v_x_954_ = _args[2];
lean_object* v_h__1_955_ = _args[3];
lean_object* v_h__2_956_ = _args[4];
lean_object* v_h__3_957_ = _args[5];
lean_object* v_h__4_958_ = _args[6];
lean_object* v_h__5_959_ = _args[7];
lean_object* v_h__6_960_ = _args[8];
lean_object* v_h__7_961_ = _args[9];
lean_object* v_h__8_962_ = _args[10];
lean_object* v_h__9_963_ = _args[11];
lean_object* v_h__10_964_ = _args[12];
lean_object* v_h__11_965_ = _args[13];
lean_object* v_h__12_966_ = _args[14];
lean_object* v_h__13_967_ = _args[15];
lean_object* v_h__14_968_ = _args[16];
lean_object* v_h__15_969_ = _args[17];
lean_object* v_h__16_970_ = _args[18];
lean_object* v_h__17_971_ = _args[19];
lean_object* v_h__18_972_ = _args[20];
lean_object* v_h__19_973_ = _args[21];
lean_object* v_h__20_974_ = _args[22];
lean_object* v_h__21_975_ = _args[23];
lean_object* v_h__22_976_ = _args[24];
lean_object* v_h__23_977_ = _args[25];
lean_object* v_h__24_978_ = _args[26];
lean_object* v_h__25_979_ = _args[27];
lean_object* v_h__26_980_ = _args[28];
lean_object* v_h__27_981_ = _args[29];
lean_object* v_h__28_982_ = _args[30];
_start:
{
lean_object* v_res_983_; 
v_res_983_ = l___private_Lst_0__Lst_I_match__1_splitter(v_motive_952_, v_x_953_, v_x_954_, v_h__1_955_, v_h__2_956_, v_h__3_957_, v_h__4_958_, v_h__5_959_, v_h__6_960_, v_h__7_961_, v_h__8_962_, v_h__9_963_, v_h__10_964_, v_h__11_965_, v_h__12_966_, v_h__13_967_, v_h__14_968_, v_h__15_969_, v_h__16_970_, v_h__17_971_, v_h__18_972_, v_h__19_973_, v_h__20_974_, v_h__21_975_, v_h__22_976_, v_h__23_977_, v_h__24_978_, v_h__25_979_, v_h__26_980_, v_h__27_981_, v_h__28_982_);
return v_res_983_;
}
}
LEAN_EXPORT uint8_t l_Lst_eqRule___redArg___lam__0(lean_object* v_x_984_){
_start:
{
uint8_t v___x_985_; 
v___x_985_ = 1;
return v___x_985_;
}
}
LEAN_EXPORT lean_object* l_Lst_eqRule___redArg___lam__0___boxed(lean_object* v_x_986_){
_start:
{
uint8_t v_res_987_; lean_object* v_r_988_; 
v_res_987_ = l_Lst_eqRule___redArg___lam__0(v_x_986_);
lean_dec(v_x_986_);
v_r_988_ = lean_box(v_res_987_);
return v_r_988_;
}
}
LEAN_EXPORT lean_object* l_Lst_eqRule___redArg(lean_object* v_lhs_990_, lean_object* v_rhs_991_){
_start:
{
lean_object* v___f_992_; lean_object* v___x_993_; 
v___f_992_ = ((lean_object*)(l_Lst_eqRule___redArg___closed__0));
v___x_993_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_993_, 0, v_lhs_990_);
lean_ctor_set(v___x_993_, 1, v_rhs_991_);
lean_ctor_set(v___x_993_, 2, v___f_992_);
return v___x_993_;
}
}
LEAN_EXPORT lean_object* l_Lst_eqRule(lean_object* v_tbl_994_, lean_object* v_lhs_995_, lean_object* v_rhs_996_, lean_object* v_h_997_){
_start:
{
lean_object* v___x_998_; 
v___x_998_ = l_Lst_eqRule___redArg(v_lhs_995_, v_rhs_996_);
return v___x_998_;
}
}
LEAN_EXPORT lean_object* l_Lst_eqRule___boxed(lean_object* v_tbl_999_, lean_object* v_lhs_1000_, lean_object* v_rhs_1001_, lean_object* v_h_1002_){
_start:
{
lean_object* v_res_1003_; 
v_res_1003_ = l_Lst_eqRule(v_tbl_999_, v_lhs_1000_, v_rhs_1001_, v_h_1002_);
lean_dec_ref(v_tbl_999_);
return v_res_1003_;
}
}
static lean_object* _init_l_Lst_addComm___redArg___closed__2(void){
_start:
{
lean_object* v___x_1008_; lean_object* v___x_1009_; lean_object* v___x_1010_; 
v___x_1008_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1009_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1010_ = l_Lst_tadd(v___x_1009_, v___x_1008_);
return v___x_1010_;
}
}
static lean_object* _init_l_Lst_addComm___redArg___closed__3(void){
_start:
{
lean_object* v___x_1011_; lean_object* v___x_1012_; lean_object* v___x_1013_; 
v___x_1011_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1012_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1013_ = l_Lst_tadd(v___x_1012_, v___x_1011_);
return v___x_1013_;
}
}
static lean_object* _init_l_Lst_addComm___redArg___closed__4(void){
_start:
{
lean_object* v___x_1014_; lean_object* v___x_1015_; lean_object* v___x_1016_; 
v___x_1014_ = lean_obj_once(&l_Lst_addComm___redArg___closed__3, &l_Lst_addComm___redArg___closed__3_once, _init_l_Lst_addComm___redArg___closed__3);
v___x_1015_ = lean_obj_once(&l_Lst_addComm___redArg___closed__2, &l_Lst_addComm___redArg___closed__2_once, _init_l_Lst_addComm___redArg___closed__2);
v___x_1016_ = l_Lst_eqRule___redArg(v___x_1015_, v___x_1014_);
return v___x_1016_;
}
}
LEAN_EXPORT lean_object* l_Lst_addComm___redArg(){
_start:
{
lean_object* v___x_1018_; 
v___x_1018_ = lean_obj_once(&l_Lst_addComm___redArg___closed__4, &l_Lst_addComm___redArg___closed__4_once, _init_l_Lst_addComm___redArg___closed__4);
return v___x_1018_;
}
}
LEAN_EXPORT lean_object* l_Lst_addComm___redArg___boxed(lean_object* v___dummy_1019_){
_start:
{
lean_object* v_res_1020_; 
v_res_1020_ = l_Lst_addComm___redArg();
return v_res_1020_;
}
}
static lean_object* _init_l_Lst_addComm___closed__0(void){
_start:
{
lean_object* v___x_1021_; 
v___x_1021_ = l_Lst_addComm___redArg();
return v___x_1021_;
}
}
LEAN_EXPORT lean_object* l_Lst_addComm(lean_object* v_tbl_1022_){
_start:
{
lean_object* v___x_1023_; 
v___x_1023_ = lean_obj_once(&l_Lst_addComm___closed__0, &l_Lst_addComm___closed__0_once, _init_l_Lst_addComm___closed__0);
return v___x_1023_;
}
}
LEAN_EXPORT lean_object* l_Lst_addComm___boxed(lean_object* v_tbl_1024_){
_start:
{
lean_object* v_res_1025_; 
v_res_1025_ = l_Lst_addComm(v_tbl_1024_);
lean_dec_ref(v_tbl_1024_);
return v_res_1025_;
}
}
static lean_object* _init_l_Lst_addAssoc___redArg___closed__1(void){
_start:
{
lean_object* v___x_1028_; lean_object* v___x_1029_; lean_object* v___x_1030_; 
v___x_1028_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1029_ = lean_obj_once(&l_Lst_addComm___redArg___closed__2, &l_Lst_addComm___redArg___closed__2_once, _init_l_Lst_addComm___redArg___closed__2);
v___x_1030_ = l_Lst_tadd(v___x_1029_, v___x_1028_);
return v___x_1030_;
}
}
static lean_object* _init_l_Lst_addAssoc___redArg___closed__2(void){
_start:
{
lean_object* v___x_1031_; lean_object* v___x_1032_; lean_object* v___x_1033_; 
v___x_1031_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1032_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1033_ = l_Lst_tadd(v___x_1032_, v___x_1031_);
return v___x_1033_;
}
}
static lean_object* _init_l_Lst_addAssoc___redArg___closed__3(void){
_start:
{
lean_object* v___x_1034_; lean_object* v___x_1035_; lean_object* v___x_1036_; 
v___x_1034_ = lean_obj_once(&l_Lst_addAssoc___redArg___closed__2, &l_Lst_addAssoc___redArg___closed__2_once, _init_l_Lst_addAssoc___redArg___closed__2);
v___x_1035_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1036_ = l_Lst_tadd(v___x_1035_, v___x_1034_);
return v___x_1036_;
}
}
static lean_object* _init_l_Lst_addAssoc___redArg___closed__4(void){
_start:
{
lean_object* v___x_1037_; lean_object* v___x_1038_; lean_object* v___x_1039_; 
v___x_1037_ = lean_obj_once(&l_Lst_addAssoc___redArg___closed__3, &l_Lst_addAssoc___redArg___closed__3_once, _init_l_Lst_addAssoc___redArg___closed__3);
v___x_1038_ = lean_obj_once(&l_Lst_addAssoc___redArg___closed__1, &l_Lst_addAssoc___redArg___closed__1_once, _init_l_Lst_addAssoc___redArg___closed__1);
v___x_1039_ = l_Lst_eqRule___redArg(v___x_1038_, v___x_1037_);
return v___x_1039_;
}
}
LEAN_EXPORT lean_object* l_Lst_addAssoc___redArg(){
_start:
{
lean_object* v___x_1041_; 
v___x_1041_ = lean_obj_once(&l_Lst_addAssoc___redArg___closed__4, &l_Lst_addAssoc___redArg___closed__4_once, _init_l_Lst_addAssoc___redArg___closed__4);
return v___x_1041_;
}
}
LEAN_EXPORT lean_object* l_Lst_addAssoc___redArg___boxed(lean_object* v___dummy_1042_){
_start:
{
lean_object* v_res_1043_; 
v_res_1043_ = l_Lst_addAssoc___redArg();
return v_res_1043_;
}
}
static lean_object* _init_l_Lst_addAssoc___closed__0(void){
_start:
{
lean_object* v___x_1044_; 
v___x_1044_ = l_Lst_addAssoc___redArg();
return v___x_1044_;
}
}
LEAN_EXPORT lean_object* l_Lst_addAssoc(lean_object* v_tbl_1045_){
_start:
{
lean_object* v___x_1046_; 
v___x_1046_ = lean_obj_once(&l_Lst_addAssoc___closed__0, &l_Lst_addAssoc___closed__0_once, _init_l_Lst_addAssoc___closed__0);
return v___x_1046_;
}
}
LEAN_EXPORT lean_object* l_Lst_addAssoc___boxed(lean_object* v_tbl_1047_){
_start:
{
lean_object* v_res_1048_; 
v_res_1048_ = l_Lst_addAssoc(v_tbl_1047_);
lean_dec_ref(v_tbl_1047_);
return v_res_1048_;
}
}
static lean_object* _init_l_Lst_mulComm___redArg___closed__0(void){
_start:
{
lean_object* v___x_1049_; lean_object* v___x_1050_; lean_object* v___x_1051_; 
v___x_1049_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1050_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1051_ = l_Lst_tmul(v___x_1050_, v___x_1049_);
return v___x_1051_;
}
}
static lean_object* _init_l_Lst_mulComm___redArg___closed__1(void){
_start:
{
lean_object* v___x_1052_; lean_object* v___x_1053_; lean_object* v___x_1054_; 
v___x_1052_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1053_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1054_ = l_Lst_tmul(v___x_1053_, v___x_1052_);
return v___x_1054_;
}
}
static lean_object* _init_l_Lst_mulComm___redArg___closed__2(void){
_start:
{
lean_object* v___x_1055_; lean_object* v___x_1056_; lean_object* v___x_1057_; 
v___x_1055_ = lean_obj_once(&l_Lst_mulComm___redArg___closed__1, &l_Lst_mulComm___redArg___closed__1_once, _init_l_Lst_mulComm___redArg___closed__1);
v___x_1056_ = lean_obj_once(&l_Lst_mulComm___redArg___closed__0, &l_Lst_mulComm___redArg___closed__0_once, _init_l_Lst_mulComm___redArg___closed__0);
v___x_1057_ = l_Lst_eqRule___redArg(v___x_1056_, v___x_1055_);
return v___x_1057_;
}
}
LEAN_EXPORT lean_object* l_Lst_mulComm___redArg(){
_start:
{
lean_object* v___x_1059_; 
v___x_1059_ = lean_obj_once(&l_Lst_mulComm___redArg___closed__2, &l_Lst_mulComm___redArg___closed__2_once, _init_l_Lst_mulComm___redArg___closed__2);
return v___x_1059_;
}
}
LEAN_EXPORT lean_object* l_Lst_mulComm___redArg___boxed(lean_object* v___dummy_1060_){
_start:
{
lean_object* v_res_1061_; 
v_res_1061_ = l_Lst_mulComm___redArg();
return v_res_1061_;
}
}
static lean_object* _init_l_Lst_mulComm___closed__0(void){
_start:
{
lean_object* v___x_1062_; 
v___x_1062_ = l_Lst_mulComm___redArg();
return v___x_1062_;
}
}
LEAN_EXPORT lean_object* l_Lst_mulComm(lean_object* v_tbl_1063_){
_start:
{
lean_object* v___x_1064_; 
v___x_1064_ = lean_obj_once(&l_Lst_mulComm___closed__0, &l_Lst_mulComm___closed__0_once, _init_l_Lst_mulComm___closed__0);
return v___x_1064_;
}
}
LEAN_EXPORT lean_object* l_Lst_mulComm___boxed(lean_object* v_tbl_1065_){
_start:
{
lean_object* v_res_1066_; 
v_res_1066_ = l_Lst_mulComm(v_tbl_1065_);
lean_dec_ref(v_tbl_1065_);
return v_res_1066_;
}
}
static lean_object* _init_l_Lst_appComp___redArg___closed__0(void){
_start:
{
lean_object* v___x_1067_; lean_object* v___x_1068_; lean_object* v___x_1069_; 
v___x_1067_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1068_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1069_ = l_Lst_tcomp(v___x_1068_, v___x_1067_);
return v___x_1069_;
}
}
static lean_object* _init_l_Lst_appComp___redArg___closed__1(void){
_start:
{
lean_object* v___x_1070_; lean_object* v___x_1071_; lean_object* v___x_1072_; 
v___x_1070_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1071_ = lean_obj_once(&l_Lst_appComp___redArg___closed__0, &l_Lst_appComp___redArg___closed__0_once, _init_l_Lst_appComp___redArg___closed__0);
v___x_1072_ = l_Lst_tapp(v___x_1071_, v___x_1070_);
return v___x_1072_;
}
}
static lean_object* _init_l_Lst_appComp___redArg___closed__2(void){
_start:
{
lean_object* v___x_1073_; lean_object* v___x_1074_; lean_object* v___x_1075_; 
v___x_1073_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1074_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1075_ = l_Lst_tapp(v___x_1074_, v___x_1073_);
return v___x_1075_;
}
}
static lean_object* _init_l_Lst_appComp___redArg___closed__3(void){
_start:
{
lean_object* v___x_1076_; lean_object* v___x_1077_; lean_object* v___x_1078_; 
v___x_1076_ = lean_obj_once(&l_Lst_appComp___redArg___closed__2, &l_Lst_appComp___redArg___closed__2_once, _init_l_Lst_appComp___redArg___closed__2);
v___x_1077_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1078_ = l_Lst_tapp(v___x_1077_, v___x_1076_);
return v___x_1078_;
}
}
static lean_object* _init_l_Lst_appComp___redArg___closed__4(void){
_start:
{
lean_object* v___x_1079_; lean_object* v___x_1080_; lean_object* v___x_1081_; 
v___x_1079_ = lean_obj_once(&l_Lst_appComp___redArg___closed__3, &l_Lst_appComp___redArg___closed__3_once, _init_l_Lst_appComp___redArg___closed__3);
v___x_1080_ = lean_obj_once(&l_Lst_appComp___redArg___closed__1, &l_Lst_appComp___redArg___closed__1_once, _init_l_Lst_appComp___redArg___closed__1);
v___x_1081_ = l_Lst_eqRule___redArg(v___x_1080_, v___x_1079_);
return v___x_1081_;
}
}
LEAN_EXPORT lean_object* l_Lst_appComp___redArg(){
_start:
{
lean_object* v___x_1083_; 
v___x_1083_ = lean_obj_once(&l_Lst_appComp___redArg___closed__4, &l_Lst_appComp___redArg___closed__4_once, _init_l_Lst_appComp___redArg___closed__4);
return v___x_1083_;
}
}
LEAN_EXPORT lean_object* l_Lst_appComp___redArg___boxed(lean_object* v___dummy_1084_){
_start:
{
lean_object* v_res_1085_; 
v_res_1085_ = l_Lst_appComp___redArg();
return v_res_1085_;
}
}
static lean_object* _init_l_Lst_appComp___closed__0(void){
_start:
{
lean_object* v___x_1086_; 
v___x_1086_ = l_Lst_appComp___redArg();
return v___x_1086_;
}
}
LEAN_EXPORT lean_object* l_Lst_appComp(lean_object* v_tbl_1087_){
_start:
{
lean_object* v___x_1088_; 
v___x_1088_ = lean_obj_once(&l_Lst_appComp___closed__0, &l_Lst_appComp___closed__0_once, _init_l_Lst_appComp___closed__0);
return v___x_1088_;
}
}
LEAN_EXPORT lean_object* l_Lst_appComp___boxed(lean_object* v_tbl_1089_){
_start:
{
lean_object* v_res_1090_; 
v_res_1090_ = l_Lst_appComp(v_tbl_1089_);
lean_dec_ref(v_tbl_1089_);
return v_res_1090_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asL_match__1_splitter___redArg(lean_object* v_x_1091_, lean_object* v_h__1_1092_, lean_object* v_h__2_1093_){
_start:
{
if (lean_obj_tag(v_x_1091_) == 1)
{
lean_object* v_a_1094_; lean_object* v___x_1095_; 
lean_dec(v_h__2_1093_);
v_a_1094_ = lean_ctor_get(v_x_1091_, 0);
lean_inc(v_a_1094_);
lean_dec_ref_known(v_x_1091_, 1);
v___x_1095_ = lean_apply_1(v_h__1_1092_, v_a_1094_);
return v___x_1095_;
}
else
{
lean_object* v___x_1096_; 
lean_dec(v_h__1_1092_);
v___x_1096_ = lean_apply_2(v_h__2_1093_, v_x_1091_, lean_box(0));
return v___x_1096_;
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asL_match__1_splitter(lean_object* v_motive_1097_, lean_object* v_x_1098_, lean_object* v_h__1_1099_, lean_object* v_h__2_1100_){
_start:
{
if (lean_obj_tag(v_x_1098_) == 1)
{
lean_object* v_a_1101_; lean_object* v___x_1102_; 
lean_dec(v_h__2_1100_);
v_a_1101_ = lean_ctor_get(v_x_1098_, 0);
lean_inc(v_a_1101_);
lean_dec_ref_known(v_x_1098_, 1);
v___x_1102_ = lean_apply_1(v_h__1_1099_, v_a_1101_);
return v___x_1102_;
}
else
{
lean_object* v___x_1103_; 
lean_dec(v_h__1_1099_);
v___x_1103_ = lean_apply_2(v_h__2_1100_, v_x_1098_, lean_box(0));
return v___x_1103_;
}
}
}
static lean_object* _init_l_Lst_mapNil___redArg___closed__0(void){
_start:
{
lean_object* v___x_1104_; lean_object* v___x_1105_; lean_object* v___x_1106_; 
v___x_1104_ = ((lean_object*)(l_Lst_tnil));
v___x_1105_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1106_ = l_Lst_tmap(v___x_1105_, v___x_1104_);
return v___x_1106_;
}
}
static lean_object* _init_l_Lst_mapNil___redArg___closed__1(void){
_start:
{
lean_object* v___x_1107_; lean_object* v___x_1108_; lean_object* v___x_1109_; 
v___x_1107_ = ((lean_object*)(l_Lst_tnil));
v___x_1108_ = lean_obj_once(&l_Lst_mapNil___redArg___closed__0, &l_Lst_mapNil___redArg___closed__0_once, _init_l_Lst_mapNil___redArg___closed__0);
v___x_1109_ = l_Lst_eqRule___redArg(v___x_1108_, v___x_1107_);
return v___x_1109_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapNil___redArg(){
_start:
{
lean_object* v___x_1111_; 
v___x_1111_ = lean_obj_once(&l_Lst_mapNil___redArg___closed__1, &l_Lst_mapNil___redArg___closed__1_once, _init_l_Lst_mapNil___redArg___closed__1);
return v___x_1111_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapNil___redArg___boxed(lean_object* v___dummy_1112_){
_start:
{
lean_object* v_res_1113_; 
v_res_1113_ = l_Lst_mapNil___redArg();
return v_res_1113_;
}
}
static lean_object* _init_l_Lst_mapNil___closed__0(void){
_start:
{
lean_object* v___x_1114_; 
v___x_1114_ = l_Lst_mapNil___redArg();
return v___x_1114_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapNil(lean_object* v_tbl_1115_){
_start:
{
lean_object* v___x_1116_; 
v___x_1116_ = lean_obj_once(&l_Lst_mapNil___closed__0, &l_Lst_mapNil___closed__0_once, _init_l_Lst_mapNil___closed__0);
return v___x_1116_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapNil___boxed(lean_object* v_tbl_1117_){
_start:
{
lean_object* v_res_1118_; 
v_res_1118_ = l_Lst_mapNil(v_tbl_1117_);
lean_dec_ref(v_tbl_1117_);
return v_res_1118_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asN_match__1_splitter___redArg(lean_object* v_x_1119_, lean_object* v_h__1_1120_, lean_object* v_h__2_1121_){
_start:
{
if (lean_obj_tag(v_x_1119_) == 0)
{
lean_object* v_a_1122_; lean_object* v___x_1123_; 
lean_dec(v_h__2_1121_);
v_a_1122_ = lean_ctor_get(v_x_1119_, 0);
lean_inc(v_a_1122_);
lean_dec_ref_known(v_x_1119_, 1);
v___x_1123_ = lean_apply_1(v_h__1_1120_, v_a_1122_);
return v___x_1123_;
}
else
{
lean_object* v___x_1124_; 
lean_dec(v_h__1_1120_);
v___x_1124_ = lean_apply_2(v_h__2_1121_, v_x_1119_, lean_box(0));
return v___x_1124_;
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asN_match__1_splitter(lean_object* v_motive_1125_, lean_object* v_x_1126_, lean_object* v_h__1_1127_, lean_object* v_h__2_1128_){
_start:
{
if (lean_obj_tag(v_x_1126_) == 0)
{
lean_object* v_a_1129_; lean_object* v___x_1130_; 
lean_dec(v_h__2_1128_);
v_a_1129_ = lean_ctor_get(v_x_1126_, 0);
lean_inc(v_a_1129_);
lean_dec_ref_known(v_x_1126_, 1);
v___x_1130_ = lean_apply_1(v_h__1_1127_, v_a_1129_);
return v___x_1130_;
}
else
{
lean_object* v___x_1131_; 
lean_dec(v_h__1_1127_);
v___x_1131_ = lean_apply_2(v_h__2_1128_, v_x_1126_, lean_box(0));
return v___x_1131_;
}
}
}
static lean_object* _init_l_Lst_mapCons___redArg___closed__0(void){
_start:
{
lean_object* v___x_1132_; lean_object* v___x_1133_; lean_object* v___x_1134_; 
v___x_1132_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1133_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1134_ = l_Lst_tcons(v___x_1133_, v___x_1132_);
return v___x_1134_;
}
}
static lean_object* _init_l_Lst_mapCons___redArg___closed__1(void){
_start:
{
lean_object* v___x_1135_; lean_object* v___x_1136_; lean_object* v___x_1137_; 
v___x_1135_ = lean_obj_once(&l_Lst_mapCons___redArg___closed__0, &l_Lst_mapCons___redArg___closed__0_once, _init_l_Lst_mapCons___redArg___closed__0);
v___x_1136_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1137_ = l_Lst_tmap(v___x_1136_, v___x_1135_);
return v___x_1137_;
}
}
static lean_object* _init_l_Lst_mapCons___redArg___closed__2(void){
_start:
{
lean_object* v___x_1138_; lean_object* v___x_1139_; lean_object* v___x_1140_; 
v___x_1138_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1139_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1140_ = l_Lst_tapp(v___x_1139_, v___x_1138_);
return v___x_1140_;
}
}
static lean_object* _init_l_Lst_mapCons___redArg___closed__3(void){
_start:
{
lean_object* v___x_1141_; lean_object* v___x_1142_; lean_object* v___x_1143_; 
v___x_1141_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1142_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1143_ = l_Lst_tmap(v___x_1142_, v___x_1141_);
return v___x_1143_;
}
}
static lean_object* _init_l_Lst_mapCons___redArg___closed__4(void){
_start:
{
lean_object* v___x_1144_; lean_object* v___x_1145_; lean_object* v___x_1146_; 
v___x_1144_ = lean_obj_once(&l_Lst_mapCons___redArg___closed__3, &l_Lst_mapCons___redArg___closed__3_once, _init_l_Lst_mapCons___redArg___closed__3);
v___x_1145_ = lean_obj_once(&l_Lst_mapCons___redArg___closed__2, &l_Lst_mapCons___redArg___closed__2_once, _init_l_Lst_mapCons___redArg___closed__2);
v___x_1146_ = l_Lst_tcons(v___x_1145_, v___x_1144_);
return v___x_1146_;
}
}
static lean_object* _init_l_Lst_mapCons___redArg___closed__5(void){
_start:
{
lean_object* v___x_1147_; lean_object* v___x_1148_; lean_object* v___x_1149_; 
v___x_1147_ = lean_obj_once(&l_Lst_mapCons___redArg___closed__4, &l_Lst_mapCons___redArg___closed__4_once, _init_l_Lst_mapCons___redArg___closed__4);
v___x_1148_ = lean_obj_once(&l_Lst_mapCons___redArg___closed__1, &l_Lst_mapCons___redArg___closed__1_once, _init_l_Lst_mapCons___redArg___closed__1);
v___x_1149_ = l_Lst_eqRule___redArg(v___x_1148_, v___x_1147_);
return v___x_1149_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapCons___redArg(){
_start:
{
lean_object* v___x_1151_; 
v___x_1151_ = lean_obj_once(&l_Lst_mapCons___redArg___closed__5, &l_Lst_mapCons___redArg___closed__5_once, _init_l_Lst_mapCons___redArg___closed__5);
return v___x_1151_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapCons___redArg___boxed(lean_object* v___dummy_1152_){
_start:
{
lean_object* v_res_1153_; 
v_res_1153_ = l_Lst_mapCons___redArg();
return v_res_1153_;
}
}
static lean_object* _init_l_Lst_mapCons___closed__0(void){
_start:
{
lean_object* v___x_1154_; 
v___x_1154_ = l_Lst_mapCons___redArg();
return v___x_1154_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapCons(lean_object* v_tbl_1155_){
_start:
{
lean_object* v___x_1156_; 
v___x_1156_ = lean_obj_once(&l_Lst_mapCons___closed__0, &l_Lst_mapCons___closed__0_once, _init_l_Lst_mapCons___closed__0);
return v___x_1156_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapCons___boxed(lean_object* v_tbl_1157_){
_start:
{
lean_object* v_res_1158_; 
v_res_1158_ = l_Lst_mapCons(v_tbl_1157_);
lean_dec_ref(v_tbl_1157_);
return v_res_1158_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asF_match__1_splitter___redArg(lean_object* v_x_1159_, lean_object* v_h__1_1160_, lean_object* v_h__2_1161_){
_start:
{
if (lean_obj_tag(v_x_1159_) == 2)
{
lean_object* v_a_1162_; lean_object* v___x_1163_; 
lean_dec(v_h__2_1161_);
v_a_1162_ = lean_ctor_get(v_x_1159_, 0);
lean_inc(v_a_1162_);
lean_dec_ref_known(v_x_1159_, 1);
v___x_1163_ = lean_apply_1(v_h__1_1160_, v_a_1162_);
return v___x_1163_;
}
else
{
lean_object* v___x_1164_; 
lean_dec(v_h__1_1160_);
v___x_1164_ = lean_apply_2(v_h__2_1161_, v_x_1159_, lean_box(0));
return v___x_1164_;
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_asF_match__1_splitter(lean_object* v_motive_1165_, lean_object* v_x_1166_, lean_object* v_h__1_1167_, lean_object* v_h__2_1168_){
_start:
{
if (lean_obj_tag(v_x_1166_) == 2)
{
lean_object* v_a_1169_; lean_object* v___x_1170_; 
lean_dec(v_h__2_1168_);
v_a_1169_ = lean_ctor_get(v_x_1166_, 0);
lean_inc(v_a_1169_);
lean_dec_ref_known(v_x_1166_, 1);
v___x_1170_ = lean_apply_1(v_h__1_1167_, v_a_1169_);
return v___x_1170_;
}
else
{
lean_object* v___x_1171_; 
lean_dec(v_h__1_1167_);
v___x_1171_ = lean_apply_2(v_h__2_1168_, v_x_1166_, lean_box(0));
return v___x_1171_;
}
}
}
static lean_object* _init_l_Lst_mapMap___redArg___closed__0(void){
_start:
{
lean_object* v___x_1172_; lean_object* v___x_1173_; lean_object* v___x_1174_; 
v___x_1172_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1173_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1174_ = l_Lst_tmap(v___x_1173_, v___x_1172_);
return v___x_1174_;
}
}
static lean_object* _init_l_Lst_mapMap___redArg___closed__1(void){
_start:
{
lean_object* v___x_1175_; lean_object* v___x_1176_; lean_object* v___x_1177_; 
v___x_1175_ = lean_obj_once(&l_Lst_mapMap___redArg___closed__0, &l_Lst_mapMap___redArg___closed__0_once, _init_l_Lst_mapMap___redArg___closed__0);
v___x_1176_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1177_ = l_Lst_tmap(v___x_1176_, v___x_1175_);
return v___x_1177_;
}
}
static lean_object* _init_l_Lst_mapMap___redArg___closed__2(void){
_start:
{
lean_object* v___x_1178_; lean_object* v___x_1179_; lean_object* v___x_1180_; 
v___x_1178_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1179_ = lean_obj_once(&l_Lst_appComp___redArg___closed__0, &l_Lst_appComp___redArg___closed__0_once, _init_l_Lst_appComp___redArg___closed__0);
v___x_1180_ = l_Lst_tmap(v___x_1179_, v___x_1178_);
return v___x_1180_;
}
}
static lean_object* _init_l_Lst_mapMap___redArg___closed__3(void){
_start:
{
lean_object* v___x_1181_; lean_object* v___x_1182_; lean_object* v___x_1183_; 
v___x_1181_ = lean_obj_once(&l_Lst_mapMap___redArg___closed__2, &l_Lst_mapMap___redArg___closed__2_once, _init_l_Lst_mapMap___redArg___closed__2);
v___x_1182_ = lean_obj_once(&l_Lst_mapMap___redArg___closed__1, &l_Lst_mapMap___redArg___closed__1_once, _init_l_Lst_mapMap___redArg___closed__1);
v___x_1183_ = l_Lst_eqRule___redArg(v___x_1182_, v___x_1181_);
return v___x_1183_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapMap___redArg(){
_start:
{
lean_object* v___x_1185_; 
v___x_1185_ = lean_obj_once(&l_Lst_mapMap___redArg___closed__3, &l_Lst_mapMap___redArg___closed__3_once, _init_l_Lst_mapMap___redArg___closed__3);
return v___x_1185_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapMap___redArg___boxed(lean_object* v___dummy_1186_){
_start:
{
lean_object* v_res_1187_; 
v_res_1187_ = l_Lst_mapMap___redArg();
return v_res_1187_;
}
}
static lean_object* _init_l_Lst_mapMap___closed__0(void){
_start:
{
lean_object* v___x_1188_; 
v___x_1188_ = l_Lst_mapMap___redArg();
return v___x_1188_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapMap(lean_object* v_tbl_1189_){
_start:
{
lean_object* v___x_1190_; 
v___x_1190_ = lean_obj_once(&l_Lst_mapMap___closed__0, &l_Lst_mapMap___closed__0_once, _init_l_Lst_mapMap___closed__0);
return v___x_1190_;
}
}
LEAN_EXPORT lean_object* l_Lst_mapMap___boxed(lean_object* v_tbl_1191_){
_start:
{
lean_object* v_res_1192_; 
v_res_1192_ = l_Lst_mapMap(v_tbl_1191_);
lean_dec_ref(v_tbl_1191_);
return v_res_1192_;
}
}
static lean_object* _init_l_Lst_sumNil___redArg___closed__0(void){
_start:
{
lean_object* v___x_1193_; lean_object* v___x_1194_; 
v___x_1193_ = ((lean_object*)(l_Lst_tnil));
v___x_1194_ = l_Lst_tsum(v___x_1193_);
return v___x_1194_;
}
}
static lean_object* _init_l_Lst_sumNil___redArg___closed__1(void){
_start:
{
lean_object* v___x_1195_; lean_object* v___x_1196_; 
v___x_1195_ = lean_obj_once(&l_Lst_Fn_ap___closed__0, &l_Lst_Fn_ap___closed__0_once, _init_l_Lst_Fn_ap___closed__0);
v___x_1196_ = l_Lst_tnum(v___x_1195_);
return v___x_1196_;
}
}
static lean_object* _init_l_Lst_sumNil___redArg___closed__2(void){
_start:
{
lean_object* v___x_1197_; lean_object* v___x_1198_; lean_object* v___x_1199_; 
v___x_1197_ = lean_obj_once(&l_Lst_sumNil___redArg___closed__1, &l_Lst_sumNil___redArg___closed__1_once, _init_l_Lst_sumNil___redArg___closed__1);
v___x_1198_ = lean_obj_once(&l_Lst_sumNil___redArg___closed__0, &l_Lst_sumNil___redArg___closed__0_once, _init_l_Lst_sumNil___redArg___closed__0);
v___x_1199_ = l_Lst_eqRule___redArg(v___x_1198_, v___x_1197_);
return v___x_1199_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumNil___redArg(){
_start:
{
lean_object* v___x_1201_; 
v___x_1201_ = lean_obj_once(&l_Lst_sumNil___redArg___closed__2, &l_Lst_sumNil___redArg___closed__2_once, _init_l_Lst_sumNil___redArg___closed__2);
return v___x_1201_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumNil___redArg___boxed(lean_object* v___dummy_1202_){
_start:
{
lean_object* v_res_1203_; 
v_res_1203_ = l_Lst_sumNil___redArg();
return v_res_1203_;
}
}
static lean_object* _init_l_Lst_sumNil___closed__0(void){
_start:
{
lean_object* v___x_1204_; 
v___x_1204_ = l_Lst_sumNil___redArg();
return v___x_1204_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumNil(lean_object* v_tbl_1205_){
_start:
{
lean_object* v___x_1206_; 
v___x_1206_ = lean_obj_once(&l_Lst_sumNil___closed__0, &l_Lst_sumNil___closed__0_once, _init_l_Lst_sumNil___closed__0);
return v___x_1206_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumNil___boxed(lean_object* v_tbl_1207_){
_start:
{
lean_object* v_res_1208_; 
v_res_1208_ = l_Lst_sumNil(v_tbl_1207_);
lean_dec_ref(v_tbl_1207_);
return v_res_1208_;
}
}
static lean_object* _init_l_Lst_sumCons___redArg___closed__0(void){
_start:
{
lean_object* v___x_1209_; lean_object* v___x_1210_; lean_object* v___x_1211_; 
v___x_1209_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1210_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1211_ = l_Lst_tcons(v___x_1210_, v___x_1209_);
return v___x_1211_;
}
}
static lean_object* _init_l_Lst_sumCons___redArg___closed__1(void){
_start:
{
lean_object* v___x_1212_; lean_object* v___x_1213_; 
v___x_1212_ = lean_obj_once(&l_Lst_sumCons___redArg___closed__0, &l_Lst_sumCons___redArg___closed__0_once, _init_l_Lst_sumCons___redArg___closed__0);
v___x_1213_ = l_Lst_tsum(v___x_1212_);
return v___x_1213_;
}
}
static lean_object* _init_l_Lst_sumCons___redArg___closed__2(void){
_start:
{
lean_object* v___x_1214_; lean_object* v___x_1215_; 
v___x_1214_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1215_ = l_Lst_tsum(v___x_1214_);
return v___x_1215_;
}
}
static lean_object* _init_l_Lst_sumCons___redArg___closed__3(void){
_start:
{
lean_object* v___x_1216_; lean_object* v___x_1217_; lean_object* v___x_1218_; 
v___x_1216_ = lean_obj_once(&l_Lst_sumCons___redArg___closed__2, &l_Lst_sumCons___redArg___closed__2_once, _init_l_Lst_sumCons___redArg___closed__2);
v___x_1217_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1218_ = l_Lst_tadd(v___x_1217_, v___x_1216_);
return v___x_1218_;
}
}
static lean_object* _init_l_Lst_sumCons___redArg___closed__4(void){
_start:
{
lean_object* v___x_1219_; lean_object* v___x_1220_; lean_object* v___x_1221_; 
v___x_1219_ = lean_obj_once(&l_Lst_sumCons___redArg___closed__3, &l_Lst_sumCons___redArg___closed__3_once, _init_l_Lst_sumCons___redArg___closed__3);
v___x_1220_ = lean_obj_once(&l_Lst_sumCons___redArg___closed__1, &l_Lst_sumCons___redArg___closed__1_once, _init_l_Lst_sumCons___redArg___closed__1);
v___x_1221_ = l_Lst_eqRule___redArg(v___x_1220_, v___x_1219_);
return v___x_1221_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumCons___redArg(){
_start:
{
lean_object* v___x_1223_; 
v___x_1223_ = lean_obj_once(&l_Lst_sumCons___redArg___closed__4, &l_Lst_sumCons___redArg___closed__4_once, _init_l_Lst_sumCons___redArg___closed__4);
return v___x_1223_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumCons___redArg___boxed(lean_object* v___dummy_1224_){
_start:
{
lean_object* v_res_1225_; 
v_res_1225_ = l_Lst_sumCons___redArg();
return v_res_1225_;
}
}
static lean_object* _init_l_Lst_sumCons___closed__0(void){
_start:
{
lean_object* v___x_1226_; 
v___x_1226_ = l_Lst_sumCons___redArg();
return v___x_1226_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumCons(lean_object* v_tbl_1227_){
_start:
{
lean_object* v___x_1228_; 
v___x_1228_ = lean_obj_once(&l_Lst_sumCons___closed__0, &l_Lst_sumCons___closed__0_once, _init_l_Lst_sumCons___closed__0);
return v___x_1228_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumCons___boxed(lean_object* v_tbl_1229_){
_start:
{
lean_object* v_res_1230_; 
v_res_1230_ = l_Lst_sumCons(v_tbl_1229_);
lean_dec_ref(v_tbl_1229_);
return v_res_1230_;
}
}
static lean_object* _init_l_Lst_sumAppend___redArg___closed__0(void){
_start:
{
lean_object* v___x_1231_; lean_object* v___x_1232_; lean_object* v___x_1233_; 
v___x_1231_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1232_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1233_ = l_Lst_tappend(v___x_1232_, v___x_1231_);
return v___x_1233_;
}
}
static lean_object* _init_l_Lst_sumAppend___redArg___closed__1(void){
_start:
{
lean_object* v___x_1234_; lean_object* v___x_1235_; 
v___x_1234_ = lean_obj_once(&l_Lst_sumAppend___redArg___closed__0, &l_Lst_sumAppend___redArg___closed__0_once, _init_l_Lst_sumAppend___redArg___closed__0);
v___x_1235_ = l_Lst_tsum(v___x_1234_);
return v___x_1235_;
}
}
static lean_object* _init_l_Lst_sumAppend___redArg___closed__2(void){
_start:
{
lean_object* v___x_1236_; lean_object* v___x_1237_; 
v___x_1236_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1237_ = l_Lst_tsum(v___x_1236_);
return v___x_1237_;
}
}
static lean_object* _init_l_Lst_sumAppend___redArg___closed__3(void){
_start:
{
lean_object* v___x_1238_; lean_object* v___x_1239_; lean_object* v___x_1240_; 
v___x_1238_ = lean_obj_once(&l_Lst_sumCons___redArg___closed__2, &l_Lst_sumCons___redArg___closed__2_once, _init_l_Lst_sumCons___redArg___closed__2);
v___x_1239_ = lean_obj_once(&l_Lst_sumAppend___redArg___closed__2, &l_Lst_sumAppend___redArg___closed__2_once, _init_l_Lst_sumAppend___redArg___closed__2);
v___x_1240_ = l_Lst_tadd(v___x_1239_, v___x_1238_);
return v___x_1240_;
}
}
static lean_object* _init_l_Lst_sumAppend___redArg___closed__4(void){
_start:
{
lean_object* v___x_1241_; lean_object* v___x_1242_; lean_object* v___x_1243_; 
v___x_1241_ = lean_obj_once(&l_Lst_sumAppend___redArg___closed__3, &l_Lst_sumAppend___redArg___closed__3_once, _init_l_Lst_sumAppend___redArg___closed__3);
v___x_1242_ = lean_obj_once(&l_Lst_sumAppend___redArg___closed__1, &l_Lst_sumAppend___redArg___closed__1_once, _init_l_Lst_sumAppend___redArg___closed__1);
v___x_1243_ = l_Lst_eqRule___redArg(v___x_1242_, v___x_1241_);
return v___x_1243_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumAppend___redArg(){
_start:
{
lean_object* v___x_1245_; 
v___x_1245_ = lean_obj_once(&l_Lst_sumAppend___redArg___closed__4, &l_Lst_sumAppend___redArg___closed__4_once, _init_l_Lst_sumAppend___redArg___closed__4);
return v___x_1245_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumAppend___redArg___boxed(lean_object* v___dummy_1246_){
_start:
{
lean_object* v_res_1247_; 
v_res_1247_ = l_Lst_sumAppend___redArg();
return v_res_1247_;
}
}
static lean_object* _init_l_Lst_sumAppend___closed__0(void){
_start:
{
lean_object* v___x_1248_; 
v___x_1248_ = l_Lst_sumAppend___redArg();
return v___x_1248_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumAppend(lean_object* v_tbl_1249_){
_start:
{
lean_object* v___x_1250_; 
v___x_1250_ = lean_obj_once(&l_Lst_sumAppend___closed__0, &l_Lst_sumAppend___closed__0_once, _init_l_Lst_sumAppend___closed__0);
return v___x_1250_;
}
}
LEAN_EXPORT lean_object* l_Lst_sumAppend___boxed(lean_object* v_tbl_1251_){
_start:
{
lean_object* v_res_1252_; 
v_res_1252_ = l_Lst_sumAppend(v_tbl_1251_);
lean_dec_ref(v_tbl_1251_);
return v_res_1252_;
}
}
static lean_object* _init_l_Lst_lenMap___redArg___closed__0(void){
_start:
{
lean_object* v___x_1253_; lean_object* v___x_1254_; lean_object* v___x_1255_; 
v___x_1253_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1254_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1255_ = l_Lst_tmap(v___x_1254_, v___x_1253_);
return v___x_1255_;
}
}
static lean_object* _init_l_Lst_lenMap___redArg___closed__1(void){
_start:
{
lean_object* v___x_1256_; lean_object* v___x_1257_; 
v___x_1256_ = lean_obj_once(&l_Lst_lenMap___redArg___closed__0, &l_Lst_lenMap___redArg___closed__0_once, _init_l_Lst_lenMap___redArg___closed__0);
v___x_1257_ = l_Lst_tlen(v___x_1256_);
return v___x_1257_;
}
}
static lean_object* _init_l_Lst_lenMap___redArg___closed__2(void){
_start:
{
lean_object* v___x_1258_; lean_object* v___x_1259_; 
v___x_1258_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1259_ = l_Lst_tlen(v___x_1258_);
return v___x_1259_;
}
}
static lean_object* _init_l_Lst_lenMap___redArg___closed__3(void){
_start:
{
lean_object* v___x_1260_; lean_object* v___x_1261_; lean_object* v___x_1262_; 
v___x_1260_ = lean_obj_once(&l_Lst_lenMap___redArg___closed__2, &l_Lst_lenMap___redArg___closed__2_once, _init_l_Lst_lenMap___redArg___closed__2);
v___x_1261_ = lean_obj_once(&l_Lst_lenMap___redArg___closed__1, &l_Lst_lenMap___redArg___closed__1_once, _init_l_Lst_lenMap___redArg___closed__1);
v___x_1262_ = l_Lst_eqRule___redArg(v___x_1261_, v___x_1260_);
return v___x_1262_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenMap___redArg(){
_start:
{
lean_object* v___x_1264_; 
v___x_1264_ = lean_obj_once(&l_Lst_lenMap___redArg___closed__3, &l_Lst_lenMap___redArg___closed__3_once, _init_l_Lst_lenMap___redArg___closed__3);
return v___x_1264_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenMap___redArg___boxed(lean_object* v___dummy_1265_){
_start:
{
lean_object* v_res_1266_; 
v_res_1266_ = l_Lst_lenMap___redArg();
return v_res_1266_;
}
}
static lean_object* _init_l_Lst_lenMap___closed__0(void){
_start:
{
lean_object* v___x_1267_; 
v___x_1267_ = l_Lst_lenMap___redArg();
return v___x_1267_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenMap(lean_object* v_tbl_1268_){
_start:
{
lean_object* v___x_1269_; 
v___x_1269_ = lean_obj_once(&l_Lst_lenMap___closed__0, &l_Lst_lenMap___closed__0_once, _init_l_Lst_lenMap___closed__0);
return v___x_1269_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenMap___boxed(lean_object* v_tbl_1270_){
_start:
{
lean_object* v_res_1271_; 
v_res_1271_ = l_Lst_lenMap(v_tbl_1270_);
lean_dec_ref(v_tbl_1270_);
return v_res_1271_;
}
}
static lean_object* _init_l_Lst_lenAppend___redArg___closed__0(void){
_start:
{
lean_object* v___x_1272_; lean_object* v___x_1273_; 
v___x_1272_ = lean_obj_once(&l_Lst_sumAppend___redArg___closed__0, &l_Lst_sumAppend___redArg___closed__0_once, _init_l_Lst_sumAppend___redArg___closed__0);
v___x_1273_ = l_Lst_tlen(v___x_1272_);
return v___x_1273_;
}
}
static lean_object* _init_l_Lst_lenAppend___redArg___closed__1(void){
_start:
{
lean_object* v___x_1274_; lean_object* v___x_1275_; 
v___x_1274_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1275_ = l_Lst_tlen(v___x_1274_);
return v___x_1275_;
}
}
static lean_object* _init_l_Lst_lenAppend___redArg___closed__2(void){
_start:
{
lean_object* v___x_1276_; lean_object* v___x_1277_; lean_object* v___x_1278_; 
v___x_1276_ = lean_obj_once(&l_Lst_lenMap___redArg___closed__2, &l_Lst_lenMap___redArg___closed__2_once, _init_l_Lst_lenMap___redArg___closed__2);
v___x_1277_ = lean_obj_once(&l_Lst_lenAppend___redArg___closed__1, &l_Lst_lenAppend___redArg___closed__1_once, _init_l_Lst_lenAppend___redArg___closed__1);
v___x_1278_ = l_Lst_tadd(v___x_1277_, v___x_1276_);
return v___x_1278_;
}
}
static lean_object* _init_l_Lst_lenAppend___redArg___closed__3(void){
_start:
{
lean_object* v___x_1279_; lean_object* v___x_1280_; lean_object* v___x_1281_; 
v___x_1279_ = lean_obj_once(&l_Lst_lenAppend___redArg___closed__2, &l_Lst_lenAppend___redArg___closed__2_once, _init_l_Lst_lenAppend___redArg___closed__2);
v___x_1280_ = lean_obj_once(&l_Lst_lenAppend___redArg___closed__0, &l_Lst_lenAppend___redArg___closed__0_once, _init_l_Lst_lenAppend___redArg___closed__0);
v___x_1281_ = l_Lst_eqRule___redArg(v___x_1280_, v___x_1279_);
return v___x_1281_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenAppend___redArg(){
_start:
{
lean_object* v___x_1283_; 
v___x_1283_ = lean_obj_once(&l_Lst_lenAppend___redArg___closed__3, &l_Lst_lenAppend___redArg___closed__3_once, _init_l_Lst_lenAppend___redArg___closed__3);
return v___x_1283_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenAppend___redArg___boxed(lean_object* v___dummy_1284_){
_start:
{
lean_object* v_res_1285_; 
v_res_1285_ = l_Lst_lenAppend___redArg();
return v_res_1285_;
}
}
static lean_object* _init_l_Lst_lenAppend___closed__0(void){
_start:
{
lean_object* v___x_1286_; 
v___x_1286_ = l_Lst_lenAppend___redArg();
return v___x_1286_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenAppend(lean_object* v_tbl_1287_){
_start:
{
lean_object* v___x_1288_; 
v___x_1288_ = lean_obj_once(&l_Lst_lenAppend___closed__0, &l_Lst_lenAppend___closed__0_once, _init_l_Lst_lenAppend___closed__0);
return v___x_1288_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenAppend___boxed(lean_object* v_tbl_1289_){
_start:
{
lean_object* v_res_1290_; 
v_res_1290_ = l_Lst_lenAppend(v_tbl_1289_);
lean_dec_ref(v_tbl_1289_);
return v_res_1290_;
}
}
static lean_object* _init_l_Lst_appendAssoc___redArg___closed__0(void){
_start:
{
lean_object* v___x_1291_; lean_object* v___x_1292_; lean_object* v___x_1293_; 
v___x_1291_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1292_ = lean_obj_once(&l_Lst_sumAppend___redArg___closed__0, &l_Lst_sumAppend___redArg___closed__0_once, _init_l_Lst_sumAppend___redArg___closed__0);
v___x_1293_ = l_Lst_tappend(v___x_1292_, v___x_1291_);
return v___x_1293_;
}
}
static lean_object* _init_l_Lst_appendAssoc___redArg___closed__1(void){
_start:
{
lean_object* v___x_1294_; lean_object* v___x_1295_; lean_object* v___x_1296_; 
v___x_1294_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1295_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1296_ = l_Lst_tappend(v___x_1295_, v___x_1294_);
return v___x_1296_;
}
}
static lean_object* _init_l_Lst_appendAssoc___redArg___closed__2(void){
_start:
{
lean_object* v___x_1297_; lean_object* v___x_1298_; lean_object* v___x_1299_; 
v___x_1297_ = lean_obj_once(&l_Lst_appendAssoc___redArg___closed__1, &l_Lst_appendAssoc___redArg___closed__1_once, _init_l_Lst_appendAssoc___redArg___closed__1);
v___x_1298_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1299_ = l_Lst_tappend(v___x_1298_, v___x_1297_);
return v___x_1299_;
}
}
static lean_object* _init_l_Lst_appendAssoc___redArg___closed__3(void){
_start:
{
lean_object* v___x_1300_; lean_object* v___x_1301_; lean_object* v___x_1302_; 
v___x_1300_ = lean_obj_once(&l_Lst_appendAssoc___redArg___closed__2, &l_Lst_appendAssoc___redArg___closed__2_once, _init_l_Lst_appendAssoc___redArg___closed__2);
v___x_1301_ = lean_obj_once(&l_Lst_appendAssoc___redArg___closed__0, &l_Lst_appendAssoc___redArg___closed__0_once, _init_l_Lst_appendAssoc___redArg___closed__0);
v___x_1302_ = l_Lst_eqRule___redArg(v___x_1301_, v___x_1300_);
return v___x_1302_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendAssoc___redArg(){
_start:
{
lean_object* v___x_1304_; 
v___x_1304_ = lean_obj_once(&l_Lst_appendAssoc___redArg___closed__3, &l_Lst_appendAssoc___redArg___closed__3_once, _init_l_Lst_appendAssoc___redArg___closed__3);
return v___x_1304_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendAssoc___redArg___boxed(lean_object* v___dummy_1305_){
_start:
{
lean_object* v_res_1306_; 
v_res_1306_ = l_Lst_appendAssoc___redArg();
return v_res_1306_;
}
}
static lean_object* _init_l_Lst_appendAssoc___closed__0(void){
_start:
{
lean_object* v___x_1307_; 
v___x_1307_ = l_Lst_appendAssoc___redArg();
return v___x_1307_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendAssoc(lean_object* v_tbl_1308_){
_start:
{
lean_object* v___x_1309_; 
v___x_1309_ = lean_obj_once(&l_Lst_appendAssoc___closed__0, &l_Lst_appendAssoc___closed__0_once, _init_l_Lst_appendAssoc___closed__0);
return v___x_1309_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendAssoc___boxed(lean_object* v_tbl_1310_){
_start:
{
lean_object* v_res_1311_; 
v_res_1311_ = l_Lst_appendAssoc(v_tbl_1310_);
lean_dec_ref(v_tbl_1310_);
return v_res_1311_;
}
}
static lean_object* _init_l_Lst_lenSet___redArg___closed__0(void){
_start:
{
lean_object* v___x_1312_; lean_object* v___x_1313_; lean_object* v___x_1314_; lean_object* v___x_1315_; 
v___x_1312_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1313_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1314_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1315_ = l_Lst_tset(v___x_1314_, v___x_1313_, v___x_1312_);
return v___x_1315_;
}
}
static lean_object* _init_l_Lst_lenSet___redArg___closed__1(void){
_start:
{
lean_object* v___x_1316_; lean_object* v___x_1317_; 
v___x_1316_ = lean_obj_once(&l_Lst_lenSet___redArg___closed__0, &l_Lst_lenSet___redArg___closed__0_once, _init_l_Lst_lenSet___redArg___closed__0);
v___x_1317_ = l_Lst_tlen(v___x_1316_);
return v___x_1317_;
}
}
static lean_object* _init_l_Lst_lenSet___redArg___closed__2(void){
_start:
{
lean_object* v___x_1318_; lean_object* v___x_1319_; lean_object* v___x_1320_; 
v___x_1318_ = lean_obj_once(&l_Lst_lenAppend___redArg___closed__1, &l_Lst_lenAppend___redArg___closed__1_once, _init_l_Lst_lenAppend___redArg___closed__1);
v___x_1319_ = lean_obj_once(&l_Lst_lenSet___redArg___closed__1, &l_Lst_lenSet___redArg___closed__1_once, _init_l_Lst_lenSet___redArg___closed__1);
v___x_1320_ = l_Lst_eqRule___redArg(v___x_1319_, v___x_1318_);
return v___x_1320_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenSet___redArg(){
_start:
{
lean_object* v___x_1322_; 
v___x_1322_ = lean_obj_once(&l_Lst_lenSet___redArg___closed__2, &l_Lst_lenSet___redArg___closed__2_once, _init_l_Lst_lenSet___redArg___closed__2);
return v___x_1322_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenSet___redArg___boxed(lean_object* v___dummy_1323_){
_start:
{
lean_object* v_res_1324_; 
v_res_1324_ = l_Lst_lenSet___redArg();
return v_res_1324_;
}
}
static lean_object* _init_l_Lst_lenSet___closed__0(void){
_start:
{
lean_object* v___x_1325_; 
v___x_1325_ = l_Lst_lenSet___redArg();
return v___x_1325_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenSet(lean_object* v_tbl_1326_){
_start:
{
lean_object* v___x_1327_; 
v___x_1327_ = lean_obj_once(&l_Lst_lenSet___closed__0, &l_Lst_lenSet___closed__0_once, _init_l_Lst_lenSet___closed__0);
return v___x_1327_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenSet___boxed(lean_object* v_tbl_1328_){
_start:
{
lean_object* v_res_1329_; 
v_res_1329_ = l_Lst_lenSet(v_tbl_1328_);
lean_dec_ref(v_tbl_1328_);
return v_res_1329_;
}
}
LEAN_EXPORT uint8_t l_Lst_isList(lean_object* v_x_1330_){
_start:
{
if (lean_obj_tag(v_x_1330_) == 1)
{
lean_object* v_a_1331_; 
v_a_1331_ = lean_ctor_get(v_x_1330_, 0);
switch(lean_obj_tag(v_a_1331_))
{
case 8:
{
uint8_t v___x_1332_; 
v___x_1332_ = 1;
return v___x_1332_;
}
case 9:
{
uint8_t v___x_1333_; 
v___x_1333_ = 1;
return v___x_1333_;
}
case 10:
{
uint8_t v___x_1334_; 
v___x_1334_ = 1;
return v___x_1334_;
}
case 13:
{
uint8_t v___x_1335_; 
v___x_1335_ = 1;
return v___x_1335_;
}
case 15:
{
uint8_t v___x_1336_; 
v___x_1336_ = 1;
return v___x_1336_;
}
default: 
{
uint8_t v___x_1337_; 
v___x_1337_ = 0;
return v___x_1337_;
}
}
}
else
{
uint8_t v___x_1338_; 
v___x_1338_ = 0;
return v___x_1338_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_isList___boxed(lean_object* v_x_1339_){
_start:
{
uint8_t v_res_1340_; lean_object* v_r_1341_; 
v_res_1340_ = l_Lst_isList(v_x_1339_);
lean_dec_ref(v_x_1339_);
v_r_1341_ = lean_box(v_res_1340_);
return v_r_1341_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_appendNil_match__1_splitter___redArg(lean_object* v_00_u03c3l_1342_, lean_object* v_h__1_1343_, lean_object* v_h__2_1344_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1342_) == 0)
{
lean_object* v___x_1345_; lean_object* v___x_1346_; 
lean_dec(v_h__1_1343_);
v___x_1345_ = lean_box(0);
v___x_1346_ = lean_apply_1(v_h__2_1344_, v___x_1345_);
return v___x_1346_;
}
else
{
lean_object* v_head_1347_; lean_object* v_tail_1348_; lean_object* v___x_1349_; 
lean_dec(v_h__2_1344_);
v_head_1347_ = lean_ctor_get(v_00_u03c3l_1342_, 0);
lean_inc(v_head_1347_);
v_tail_1348_ = lean_ctor_get(v_00_u03c3l_1342_, 1);
lean_inc(v_tail_1348_);
lean_dec_ref_known(v_00_u03c3l_1342_, 2);
v___x_1349_ = lean_apply_2(v_h__1_1343_, v_head_1347_, v_tail_1348_);
return v___x_1349_;
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_appendNil_match__1_splitter(lean_object* v_motive_1350_, lean_object* v_00_u03c3l_1351_, lean_object* v_h__1_1352_, lean_object* v_h__2_1353_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1351_) == 0)
{
lean_object* v___x_1354_; lean_object* v___x_1355_; 
lean_dec(v_h__1_1352_);
v___x_1354_ = lean_box(0);
v___x_1355_ = lean_apply_1(v_h__2_1353_, v___x_1354_);
return v___x_1355_;
}
else
{
lean_object* v_head_1356_; lean_object* v_tail_1357_; lean_object* v___x_1358_; 
lean_dec(v_h__2_1353_);
v_head_1356_ = lean_ctor_get(v_00_u03c3l_1351_, 0);
lean_inc(v_head_1356_);
v_tail_1357_ = lean_ctor_get(v_00_u03c3l_1351_, 1);
lean_inc(v_tail_1357_);
lean_dec_ref_known(v_00_u03c3l_1351_, 2);
v___x_1358_ = lean_apply_2(v_h__1_1352_, v_head_1356_, v_tail_1357_);
return v___x_1358_;
}
}
}
LEAN_EXPORT uint8_t l_Lst_appendNil___redArg___lam__0(lean_object* v_00_u03c3l_1359_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1359_) == 0)
{
uint8_t v___x_1360_; 
v___x_1360_ = 0;
return v___x_1360_;
}
else
{
lean_object* v_head_1361_; uint8_t v___x_1362_; 
v_head_1361_ = lean_ctor_get(v_00_u03c3l_1359_, 0);
v___x_1362_ = l_Lst_isList(v_head_1361_);
return v___x_1362_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_appendNil___redArg___lam__0___boxed(lean_object* v_00_u03c3l_1363_){
_start:
{
uint8_t v_res_1364_; lean_object* v_r_1365_; 
v_res_1364_ = l_Lst_appendNil___redArg___lam__0(v_00_u03c3l_1363_);
lean_dec(v_00_u03c3l_1363_);
v_r_1365_ = lean_box(v_res_1364_);
return v_r_1365_;
}
}
static lean_object* _init_l_Lst_appendNil___redArg___closed__1(void){
_start:
{
lean_object* v___x_1367_; lean_object* v___x_1368_; lean_object* v___x_1369_; 
v___x_1367_ = ((lean_object*)(l_Lst_tnil));
v___x_1368_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1369_ = l_Lst_tappend(v___x_1368_, v___x_1367_);
return v___x_1369_;
}
}
static lean_object* _init_l_Lst_appendNil___redArg___closed__2(void){
_start:
{
lean_object* v___f_1370_; lean_object* v___x_1371_; lean_object* v___x_1372_; lean_object* v___x_1373_; 
v___f_1370_ = ((lean_object*)(l_Lst_appendNil___redArg___closed__0));
v___x_1371_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1372_ = lean_obj_once(&l_Lst_appendNil___redArg___closed__1, &l_Lst_appendNil___redArg___closed__1_once, _init_l_Lst_appendNil___redArg___closed__1);
v___x_1373_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1373_, 0, v___x_1372_);
lean_ctor_set(v___x_1373_, 1, v___x_1371_);
lean_ctor_set(v___x_1373_, 2, v___f_1370_);
return v___x_1373_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendNil___redArg(){
_start:
{
lean_object* v___x_1375_; 
v___x_1375_ = lean_obj_once(&l_Lst_appendNil___redArg___closed__2, &l_Lst_appendNil___redArg___closed__2_once, _init_l_Lst_appendNil___redArg___closed__2);
return v___x_1375_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendNil___redArg___boxed(lean_object* v___dummy_1376_){
_start:
{
lean_object* v_res_1377_; 
v_res_1377_ = l_Lst_appendNil___redArg();
return v_res_1377_;
}
}
static lean_object* _init_l_Lst_appendNil___closed__0(void){
_start:
{
lean_object* v___x_1378_; 
v___x_1378_ = l_Lst_appendNil___redArg();
return v___x_1378_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendNil(lean_object* v_tbl_1379_){
_start:
{
lean_object* v___x_1380_; 
v___x_1380_ = lean_obj_once(&l_Lst_appendNil___closed__0, &l_Lst_appendNil___closed__0_once, _init_l_Lst_appendNil___closed__0);
return v___x_1380_;
}
}
LEAN_EXPORT lean_object* l_Lst_appendNil___boxed(lean_object* v_tbl_1381_){
_start:
{
lean_object* v_res_1382_; 
v_res_1382_ = l_Lst_appendNil(v_tbl_1381_);
lean_dec_ref(v_tbl_1381_);
return v_res_1382_;
}
}
LEAN_EXPORT lean_object* l_Lst_lenLB(lean_object* v_x_1383_, lean_object* v_x_1384_){
_start:
{
lean_object* v_zero_1385_; uint8_t v_isZero_1386_; 
v_zero_1385_ = lean_unsigned_to_nat(0u);
v_isZero_1386_ = lean_nat_dec_eq(v_x_1383_, v_zero_1385_);
if (v_isZero_1386_ == 1)
{
lean_dec(v_x_1383_);
return v_zero_1385_;
}
else
{
if (lean_obj_tag(v_x_1384_) == 1)
{
lean_object* v_a_1387_; lean_object* v_a_1388_; lean_object* v_one_1389_; lean_object* v_n_1390_; 
v_a_1387_ = lean_ctor_get(v_x_1384_, 0);
v_a_1388_ = lean_ctor_get(v_x_1384_, 1);
v_one_1389_ = lean_unsigned_to_nat(1u);
v_n_1390_ = lean_nat_sub(v_x_1383_, v_one_1389_);
lean_dec(v_x_1383_);
switch(lean_obj_tag(v_a_1387_))
{
case 9:
{
if (lean_obj_tag(v_a_1388_) == 1)
{
lean_object* v_tail_1391_; 
v_tail_1391_ = lean_ctor_get(v_a_1388_, 1);
if (lean_obj_tag(v_tail_1391_) == 1)
{
lean_object* v_tail_1392_; 
v_tail_1392_ = lean_ctor_get(v_tail_1391_, 1);
if (lean_obj_tag(v_tail_1392_) == 0)
{
lean_object* v_head_1393_; lean_object* v___x_1394_; lean_object* v___x_1395_; 
v_head_1393_ = lean_ctor_get(v_tail_1391_, 0);
v___x_1394_ = l_Lst_lenLB(v_n_1390_, v_head_1393_);
v___x_1395_ = lean_nat_add(v_one_1389_, v___x_1394_);
lean_dec(v___x_1394_);
return v___x_1395_;
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
case 15:
{
if (lean_obj_tag(v_a_1388_) == 1)
{
lean_object* v_tail_1396_; 
v_tail_1396_ = lean_ctor_get(v_a_1388_, 1);
if (lean_obj_tag(v_tail_1396_) == 1)
{
lean_object* v_tail_1397_; 
v_tail_1397_ = lean_ctor_get(v_tail_1396_, 1);
if (lean_obj_tag(v_tail_1397_) == 1)
{
lean_object* v_tail_1398_; 
v_tail_1398_ = lean_ctor_get(v_tail_1397_, 1);
if (lean_obj_tag(v_tail_1398_) == 0)
{
lean_object* v_head_1399_; 
v_head_1399_ = lean_ctor_get(v_a_1388_, 0);
v_x_1383_ = v_n_1390_;
v_x_1384_ = v_head_1399_;
goto _start;
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
case 10:
{
if (lean_obj_tag(v_a_1388_) == 1)
{
lean_object* v_tail_1401_; 
v_tail_1401_ = lean_ctor_get(v_a_1388_, 1);
if (lean_obj_tag(v_tail_1401_) == 1)
{
lean_object* v_tail_1402_; 
v_tail_1402_ = lean_ctor_get(v_tail_1401_, 1);
if (lean_obj_tag(v_tail_1402_) == 0)
{
lean_object* v_head_1403_; 
v_head_1403_ = lean_ctor_get(v_tail_1401_, 0);
v_x_1383_ = v_n_1390_;
v_x_1384_ = v_head_1403_;
goto _start;
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
case 13:
{
if (lean_obj_tag(v_a_1388_) == 1)
{
lean_object* v_tail_1405_; 
v_tail_1405_ = lean_ctor_get(v_a_1388_, 1);
if (lean_obj_tag(v_tail_1405_) == 1)
{
lean_object* v_tail_1406_; 
v_tail_1406_ = lean_ctor_get(v_tail_1405_, 1);
if (lean_obj_tag(v_tail_1406_) == 0)
{
lean_object* v_head_1407_; lean_object* v_head_1408_; lean_object* v___x_1409_; lean_object* v___x_1410_; lean_object* v___x_1411_; 
v_head_1407_ = lean_ctor_get(v_a_1388_, 0);
v_head_1408_ = lean_ctor_get(v_tail_1405_, 0);
lean_inc(v_n_1390_);
v___x_1409_ = l_Lst_lenLB(v_n_1390_, v_head_1407_);
v___x_1410_ = l_Lst_lenLB(v_n_1390_, v_head_1408_);
v___x_1411_ = lean_nat_add(v___x_1409_, v___x_1410_);
lean_dec(v___x_1410_);
lean_dec(v___x_1409_);
return v___x_1411_;
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
else
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
default: 
{
lean_dec(v_n_1390_);
return v_zero_1385_;
}
}
}
else
{
lean_dec(v_x_1383_);
return v_zero_1385_;
}
}
}
}
LEAN_EXPORT lean_object* l_Lst_lenLB___boxed(lean_object* v_x_1412_, lean_object* v_x_1413_){
_start:
{
lean_object* v_res_1414_; 
v_res_1414_ = l_Lst_lenLB(v_x_1412_, v_x_1413_);
lean_dec_ref(v_x_1413_);
return v_res_1414_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter___redArg(lean_object* v_x_1415_, lean_object* v_x_1416_, lean_object* v_h__1_1417_, lean_object* v_h__2_1418_, lean_object* v_h__3_1419_, lean_object* v_h__4_1420_, lean_object* v_h__5_1421_, lean_object* v_h__6_1422_, lean_object* v_h__7_1423_){
_start:
{
lean_object* v_zero_1424_; uint8_t v_isZero_1425_; 
v_zero_1424_ = lean_unsigned_to_nat(0u);
v_isZero_1425_ = lean_nat_dec_eq(v_x_1415_, v_zero_1424_);
if (v_isZero_1425_ == 1)
{
lean_object* v___x_1426_; 
lean_dec(v_h__7_1423_);
lean_dec(v_h__6_1422_);
lean_dec(v_h__5_1421_);
lean_dec(v_h__4_1420_);
lean_dec(v_h__3_1419_);
lean_dec(v_h__2_1418_);
v___x_1426_ = lean_apply_1(v_h__1_1417_, v_x_1416_);
return v___x_1426_;
}
else
{
lean_object* v_one_1427_; lean_object* v_n_1428_; 
lean_dec(v_h__1_1417_);
v_one_1427_ = lean_unsigned_to_nat(1u);
v_n_1428_ = lean_nat_sub(v_x_1415_, v_one_1427_);
if (lean_obj_tag(v_x_1416_) == 1)
{
lean_object* v_a_1429_; 
v_a_1429_ = lean_ctor_get(v_x_1416_, 0);
switch(lean_obj_tag(v_a_1429_))
{
case 8:
{
lean_object* v_a_1430_; lean_object* v___x_1431_; 
lean_dec(v_h__7_1423_);
lean_dec(v_h__6_1422_);
lean_dec(v_h__5_1421_);
lean_dec(v_h__4_1420_);
lean_dec(v_h__3_1419_);
v_a_1430_ = lean_ctor_get(v_x_1416_, 1);
lean_inc(v_a_1430_);
lean_dec_ref_known(v_x_1416_, 2);
v___x_1431_ = lean_apply_2(v_h__2_1418_, v_n_1428_, v_a_1430_);
return v___x_1431_;
}
case 9:
{
lean_object* v_a_1432_; 
lean_dec(v_h__6_1422_);
lean_dec(v_h__5_1421_);
lean_dec(v_h__4_1420_);
lean_dec(v_h__2_1418_);
v_a_1432_ = lean_ctor_get(v_x_1416_, 1);
if (lean_obj_tag(v_a_1432_) == 1)
{
lean_object* v_tail_1433_; 
v_tail_1433_ = lean_ctor_get(v_a_1432_, 1);
if (lean_obj_tag(v_tail_1433_) == 1)
{
lean_object* v_tail_1434_; 
v_tail_1434_ = lean_ctor_get(v_tail_1433_, 1);
if (lean_obj_tag(v_tail_1434_) == 0)
{
lean_object* v_head_1435_; lean_object* v_head_1436_; lean_object* v___x_1437_; 
lean_inc_ref(v_tail_1433_);
lean_inc_ref(v_a_1432_);
lean_dec_ref_known(v_x_1416_, 2);
lean_dec(v_h__7_1423_);
v_head_1435_ = lean_ctor_get(v_a_1432_, 0);
lean_inc(v_head_1435_);
lean_dec_ref_known(v_a_1432_, 2);
v_head_1436_ = lean_ctor_get(v_tail_1433_, 0);
lean_inc(v_head_1436_);
lean_dec_ref_known(v_tail_1433_, 2);
v___x_1437_ = lean_apply_3(v_h__3_1419_, v_n_1428_, v_head_1435_, v_head_1436_);
return v___x_1437_;
}
else
{
lean_object* v___x_1438_; 
lean_dec(v_h__3_1419_);
v___x_1438_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1438_;
}
}
else
{
lean_object* v___x_1439_; 
lean_dec(v_h__3_1419_);
v___x_1439_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1439_;
}
}
else
{
lean_object* v___x_1440_; 
lean_dec(v_h__3_1419_);
v___x_1440_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1440_;
}
}
case 15:
{
lean_object* v_a_1441_; 
lean_dec(v_h__6_1422_);
lean_dec(v_h__5_1421_);
lean_dec(v_h__3_1419_);
lean_dec(v_h__2_1418_);
v_a_1441_ = lean_ctor_get(v_x_1416_, 1);
if (lean_obj_tag(v_a_1441_) == 1)
{
lean_object* v_tail_1442_; 
v_tail_1442_ = lean_ctor_get(v_a_1441_, 1);
if (lean_obj_tag(v_tail_1442_) == 1)
{
lean_object* v_tail_1443_; 
v_tail_1443_ = lean_ctor_get(v_tail_1442_, 1);
if (lean_obj_tag(v_tail_1443_) == 1)
{
lean_object* v_tail_1444_; 
v_tail_1444_ = lean_ctor_get(v_tail_1443_, 1);
if (lean_obj_tag(v_tail_1444_) == 0)
{
lean_object* v_head_1445_; lean_object* v_head_1446_; lean_object* v_head_1447_; lean_object* v___x_1448_; 
lean_inc_ref(v_tail_1443_);
lean_inc_ref(v_tail_1442_);
lean_inc_ref(v_a_1441_);
lean_dec_ref_known(v_x_1416_, 2);
lean_dec(v_h__7_1423_);
v_head_1445_ = lean_ctor_get(v_a_1441_, 0);
lean_inc(v_head_1445_);
lean_dec_ref_known(v_a_1441_, 2);
v_head_1446_ = lean_ctor_get(v_tail_1442_, 0);
lean_inc(v_head_1446_);
lean_dec_ref_known(v_tail_1442_, 2);
v_head_1447_ = lean_ctor_get(v_tail_1443_, 0);
lean_inc(v_head_1447_);
lean_dec_ref_known(v_tail_1443_, 2);
v___x_1448_ = lean_apply_4(v_h__4_1420_, v_n_1428_, v_head_1445_, v_head_1446_, v_head_1447_);
return v___x_1448_;
}
else
{
lean_object* v___x_1449_; 
lean_dec(v_h__4_1420_);
v___x_1449_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1449_;
}
}
else
{
lean_object* v___x_1450_; 
lean_dec(v_h__4_1420_);
v___x_1450_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1450_;
}
}
else
{
lean_object* v___x_1451_; 
lean_dec(v_h__4_1420_);
v___x_1451_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1451_;
}
}
else
{
lean_object* v___x_1452_; 
lean_dec(v_h__4_1420_);
v___x_1452_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1452_;
}
}
case 10:
{
lean_object* v_a_1453_; 
lean_dec(v_h__6_1422_);
lean_dec(v_h__4_1420_);
lean_dec(v_h__3_1419_);
lean_dec(v_h__2_1418_);
v_a_1453_ = lean_ctor_get(v_x_1416_, 1);
if (lean_obj_tag(v_a_1453_) == 1)
{
lean_object* v_tail_1454_; 
v_tail_1454_ = lean_ctor_get(v_a_1453_, 1);
if (lean_obj_tag(v_tail_1454_) == 1)
{
lean_object* v_tail_1455_; 
v_tail_1455_ = lean_ctor_get(v_tail_1454_, 1);
if (lean_obj_tag(v_tail_1455_) == 0)
{
lean_object* v_head_1456_; lean_object* v_head_1457_; lean_object* v___x_1458_; 
lean_inc_ref(v_tail_1454_);
lean_inc_ref(v_a_1453_);
lean_dec_ref_known(v_x_1416_, 2);
lean_dec(v_h__7_1423_);
v_head_1456_ = lean_ctor_get(v_a_1453_, 0);
lean_inc(v_head_1456_);
lean_dec_ref_known(v_a_1453_, 2);
v_head_1457_ = lean_ctor_get(v_tail_1454_, 0);
lean_inc(v_head_1457_);
lean_dec_ref_known(v_tail_1454_, 2);
v___x_1458_ = lean_apply_3(v_h__5_1421_, v_n_1428_, v_head_1456_, v_head_1457_);
return v___x_1458_;
}
else
{
lean_object* v___x_1459_; 
lean_dec(v_h__5_1421_);
v___x_1459_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1459_;
}
}
else
{
lean_object* v___x_1460_; 
lean_dec(v_h__5_1421_);
v___x_1460_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1460_;
}
}
else
{
lean_object* v___x_1461_; 
lean_dec(v_h__5_1421_);
v___x_1461_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1461_;
}
}
case 13:
{
lean_object* v_a_1462_; 
lean_dec(v_h__5_1421_);
lean_dec(v_h__4_1420_);
lean_dec(v_h__3_1419_);
lean_dec(v_h__2_1418_);
v_a_1462_ = lean_ctor_get(v_x_1416_, 1);
if (lean_obj_tag(v_a_1462_) == 1)
{
lean_object* v_tail_1463_; 
v_tail_1463_ = lean_ctor_get(v_a_1462_, 1);
if (lean_obj_tag(v_tail_1463_) == 1)
{
lean_object* v_tail_1464_; 
v_tail_1464_ = lean_ctor_get(v_tail_1463_, 1);
if (lean_obj_tag(v_tail_1464_) == 0)
{
lean_object* v_head_1465_; lean_object* v_head_1466_; lean_object* v___x_1467_; 
lean_inc_ref(v_tail_1463_);
lean_inc_ref(v_a_1462_);
lean_dec_ref_known(v_x_1416_, 2);
lean_dec(v_h__7_1423_);
v_head_1465_ = lean_ctor_get(v_a_1462_, 0);
lean_inc(v_head_1465_);
lean_dec_ref_known(v_a_1462_, 2);
v_head_1466_ = lean_ctor_get(v_tail_1463_, 0);
lean_inc(v_head_1466_);
lean_dec_ref_known(v_tail_1463_, 2);
v___x_1467_ = lean_apply_3(v_h__6_1422_, v_n_1428_, v_head_1465_, v_head_1466_);
return v___x_1467_;
}
else
{
lean_object* v___x_1468_; 
lean_dec(v_h__6_1422_);
v___x_1468_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1468_;
}
}
else
{
lean_object* v___x_1469_; 
lean_dec(v_h__6_1422_);
v___x_1469_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1469_;
}
}
else
{
lean_object* v___x_1470_; 
lean_dec(v_h__6_1422_);
v___x_1470_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1470_;
}
}
default: 
{
lean_object* v___x_1471_; 
lean_dec(v_h__6_1422_);
lean_dec(v_h__5_1421_);
lean_dec(v_h__4_1420_);
lean_dec(v_h__3_1419_);
lean_dec(v_h__2_1418_);
v___x_1471_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1471_;
}
}
}
else
{
lean_object* v___x_1472_; 
lean_dec(v_h__6_1422_);
lean_dec(v_h__5_1421_);
lean_dec(v_h__4_1420_);
lean_dec(v_h__3_1419_);
lean_dec(v_h__2_1418_);
v___x_1472_ = lean_apply_7(v_h__7_1423_, v_n_1428_, v_x_1416_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1472_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter___redArg___boxed(lean_object* v_x_1473_, lean_object* v_x_1474_, lean_object* v_h__1_1475_, lean_object* v_h__2_1476_, lean_object* v_h__3_1477_, lean_object* v_h__4_1478_, lean_object* v_h__5_1479_, lean_object* v_h__6_1480_, lean_object* v_h__7_1481_){
_start:
{
lean_object* v_res_1482_; 
v_res_1482_ = l___private_Lst_0__Lst_lenLB_match__1_splitter___redArg(v_x_1473_, v_x_1474_, v_h__1_1475_, v_h__2_1476_, v_h__3_1477_, v_h__4_1478_, v_h__5_1479_, v_h__6_1480_, v_h__7_1481_);
lean_dec(v_x_1473_);
return v_res_1482_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter(lean_object* v_motive_1483_, lean_object* v_x_1484_, lean_object* v_x_1485_, lean_object* v_h__1_1486_, lean_object* v_h__2_1487_, lean_object* v_h__3_1488_, lean_object* v_h__4_1489_, lean_object* v_h__5_1490_, lean_object* v_h__6_1491_, lean_object* v_h__7_1492_){
_start:
{
lean_object* v_zero_1493_; uint8_t v_isZero_1494_; 
v_zero_1493_ = lean_unsigned_to_nat(0u);
v_isZero_1494_ = lean_nat_dec_eq(v_x_1484_, v_zero_1493_);
if (v_isZero_1494_ == 1)
{
lean_object* v___x_1495_; 
lean_dec(v_h__7_1492_);
lean_dec(v_h__6_1491_);
lean_dec(v_h__5_1490_);
lean_dec(v_h__4_1489_);
lean_dec(v_h__3_1488_);
lean_dec(v_h__2_1487_);
v___x_1495_ = lean_apply_1(v_h__1_1486_, v_x_1485_);
return v___x_1495_;
}
else
{
lean_object* v_one_1496_; lean_object* v_n_1497_; 
lean_dec(v_h__1_1486_);
v_one_1496_ = lean_unsigned_to_nat(1u);
v_n_1497_ = lean_nat_sub(v_x_1484_, v_one_1496_);
if (lean_obj_tag(v_x_1485_) == 1)
{
lean_object* v_a_1498_; 
v_a_1498_ = lean_ctor_get(v_x_1485_, 0);
switch(lean_obj_tag(v_a_1498_))
{
case 8:
{
lean_object* v_a_1499_; lean_object* v___x_1500_; 
lean_dec(v_h__7_1492_);
lean_dec(v_h__6_1491_);
lean_dec(v_h__5_1490_);
lean_dec(v_h__4_1489_);
lean_dec(v_h__3_1488_);
v_a_1499_ = lean_ctor_get(v_x_1485_, 1);
lean_inc(v_a_1499_);
lean_dec_ref_known(v_x_1485_, 2);
v___x_1500_ = lean_apply_2(v_h__2_1487_, v_n_1497_, v_a_1499_);
return v___x_1500_;
}
case 9:
{
lean_object* v_a_1501_; 
lean_dec(v_h__6_1491_);
lean_dec(v_h__5_1490_);
lean_dec(v_h__4_1489_);
lean_dec(v_h__2_1487_);
v_a_1501_ = lean_ctor_get(v_x_1485_, 1);
if (lean_obj_tag(v_a_1501_) == 1)
{
lean_object* v_tail_1502_; 
v_tail_1502_ = lean_ctor_get(v_a_1501_, 1);
if (lean_obj_tag(v_tail_1502_) == 1)
{
lean_object* v_tail_1503_; 
v_tail_1503_ = lean_ctor_get(v_tail_1502_, 1);
if (lean_obj_tag(v_tail_1503_) == 0)
{
lean_object* v_head_1504_; lean_object* v_head_1505_; lean_object* v___x_1506_; 
lean_inc_ref(v_tail_1502_);
lean_inc_ref(v_a_1501_);
lean_dec_ref_known(v_x_1485_, 2);
lean_dec(v_h__7_1492_);
v_head_1504_ = lean_ctor_get(v_a_1501_, 0);
lean_inc(v_head_1504_);
lean_dec_ref_known(v_a_1501_, 2);
v_head_1505_ = lean_ctor_get(v_tail_1502_, 0);
lean_inc(v_head_1505_);
lean_dec_ref_known(v_tail_1502_, 2);
v___x_1506_ = lean_apply_3(v_h__3_1488_, v_n_1497_, v_head_1504_, v_head_1505_);
return v___x_1506_;
}
else
{
lean_object* v___x_1507_; 
lean_dec(v_h__3_1488_);
v___x_1507_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1507_;
}
}
else
{
lean_object* v___x_1508_; 
lean_dec(v_h__3_1488_);
v___x_1508_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1508_;
}
}
else
{
lean_object* v___x_1509_; 
lean_dec(v_h__3_1488_);
v___x_1509_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1509_;
}
}
case 15:
{
lean_object* v_a_1510_; 
lean_dec(v_h__6_1491_);
lean_dec(v_h__5_1490_);
lean_dec(v_h__3_1488_);
lean_dec(v_h__2_1487_);
v_a_1510_ = lean_ctor_get(v_x_1485_, 1);
if (lean_obj_tag(v_a_1510_) == 1)
{
lean_object* v_tail_1511_; 
v_tail_1511_ = lean_ctor_get(v_a_1510_, 1);
if (lean_obj_tag(v_tail_1511_) == 1)
{
lean_object* v_tail_1512_; 
v_tail_1512_ = lean_ctor_get(v_tail_1511_, 1);
if (lean_obj_tag(v_tail_1512_) == 1)
{
lean_object* v_tail_1513_; 
v_tail_1513_ = lean_ctor_get(v_tail_1512_, 1);
if (lean_obj_tag(v_tail_1513_) == 0)
{
lean_object* v_head_1514_; lean_object* v_head_1515_; lean_object* v_head_1516_; lean_object* v___x_1517_; 
lean_inc_ref(v_tail_1512_);
lean_inc_ref(v_tail_1511_);
lean_inc_ref(v_a_1510_);
lean_dec_ref_known(v_x_1485_, 2);
lean_dec(v_h__7_1492_);
v_head_1514_ = lean_ctor_get(v_a_1510_, 0);
lean_inc(v_head_1514_);
lean_dec_ref_known(v_a_1510_, 2);
v_head_1515_ = lean_ctor_get(v_tail_1511_, 0);
lean_inc(v_head_1515_);
lean_dec_ref_known(v_tail_1511_, 2);
v_head_1516_ = lean_ctor_get(v_tail_1512_, 0);
lean_inc(v_head_1516_);
lean_dec_ref_known(v_tail_1512_, 2);
v___x_1517_ = lean_apply_4(v_h__4_1489_, v_n_1497_, v_head_1514_, v_head_1515_, v_head_1516_);
return v___x_1517_;
}
else
{
lean_object* v___x_1518_; 
lean_dec(v_h__4_1489_);
v___x_1518_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1518_;
}
}
else
{
lean_object* v___x_1519_; 
lean_dec(v_h__4_1489_);
v___x_1519_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1519_;
}
}
else
{
lean_object* v___x_1520_; 
lean_dec(v_h__4_1489_);
v___x_1520_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1520_;
}
}
else
{
lean_object* v___x_1521_; 
lean_dec(v_h__4_1489_);
v___x_1521_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1521_;
}
}
case 10:
{
lean_object* v_a_1522_; 
lean_dec(v_h__6_1491_);
lean_dec(v_h__4_1489_);
lean_dec(v_h__3_1488_);
lean_dec(v_h__2_1487_);
v_a_1522_ = lean_ctor_get(v_x_1485_, 1);
if (lean_obj_tag(v_a_1522_) == 1)
{
lean_object* v_tail_1523_; 
v_tail_1523_ = lean_ctor_get(v_a_1522_, 1);
if (lean_obj_tag(v_tail_1523_) == 1)
{
lean_object* v_tail_1524_; 
v_tail_1524_ = lean_ctor_get(v_tail_1523_, 1);
if (lean_obj_tag(v_tail_1524_) == 0)
{
lean_object* v_head_1525_; lean_object* v_head_1526_; lean_object* v___x_1527_; 
lean_inc_ref(v_tail_1523_);
lean_inc_ref(v_a_1522_);
lean_dec_ref_known(v_x_1485_, 2);
lean_dec(v_h__7_1492_);
v_head_1525_ = lean_ctor_get(v_a_1522_, 0);
lean_inc(v_head_1525_);
lean_dec_ref_known(v_a_1522_, 2);
v_head_1526_ = lean_ctor_get(v_tail_1523_, 0);
lean_inc(v_head_1526_);
lean_dec_ref_known(v_tail_1523_, 2);
v___x_1527_ = lean_apply_3(v_h__5_1490_, v_n_1497_, v_head_1525_, v_head_1526_);
return v___x_1527_;
}
else
{
lean_object* v___x_1528_; 
lean_dec(v_h__5_1490_);
v___x_1528_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1528_;
}
}
else
{
lean_object* v___x_1529_; 
lean_dec(v_h__5_1490_);
v___x_1529_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1529_;
}
}
else
{
lean_object* v___x_1530_; 
lean_dec(v_h__5_1490_);
v___x_1530_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1530_;
}
}
case 13:
{
lean_object* v_a_1531_; 
lean_dec(v_h__5_1490_);
lean_dec(v_h__4_1489_);
lean_dec(v_h__3_1488_);
lean_dec(v_h__2_1487_);
v_a_1531_ = lean_ctor_get(v_x_1485_, 1);
if (lean_obj_tag(v_a_1531_) == 1)
{
lean_object* v_tail_1532_; 
v_tail_1532_ = lean_ctor_get(v_a_1531_, 1);
if (lean_obj_tag(v_tail_1532_) == 1)
{
lean_object* v_tail_1533_; 
v_tail_1533_ = lean_ctor_get(v_tail_1532_, 1);
if (lean_obj_tag(v_tail_1533_) == 0)
{
lean_object* v_head_1534_; lean_object* v_head_1535_; lean_object* v___x_1536_; 
lean_inc_ref(v_tail_1532_);
lean_inc_ref(v_a_1531_);
lean_dec_ref_known(v_x_1485_, 2);
lean_dec(v_h__7_1492_);
v_head_1534_ = lean_ctor_get(v_a_1531_, 0);
lean_inc(v_head_1534_);
lean_dec_ref_known(v_a_1531_, 2);
v_head_1535_ = lean_ctor_get(v_tail_1532_, 0);
lean_inc(v_head_1535_);
lean_dec_ref_known(v_tail_1532_, 2);
v___x_1536_ = lean_apply_3(v_h__6_1491_, v_n_1497_, v_head_1534_, v_head_1535_);
return v___x_1536_;
}
else
{
lean_object* v___x_1537_; 
lean_dec(v_h__6_1491_);
v___x_1537_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1537_;
}
}
else
{
lean_object* v___x_1538_; 
lean_dec(v_h__6_1491_);
v___x_1538_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1538_;
}
}
else
{
lean_object* v___x_1539_; 
lean_dec(v_h__6_1491_);
v___x_1539_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1539_;
}
}
default: 
{
lean_object* v___x_1540_; 
lean_dec(v_h__6_1491_);
lean_dec(v_h__5_1490_);
lean_dec(v_h__4_1489_);
lean_dec(v_h__3_1488_);
lean_dec(v_h__2_1487_);
v___x_1540_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1540_;
}
}
}
else
{
lean_object* v___x_1541_; 
lean_dec(v_h__6_1491_);
lean_dec(v_h__5_1490_);
lean_dec(v_h__4_1489_);
lean_dec(v_h__3_1488_);
lean_dec(v_h__2_1487_);
v___x_1541_ = lean_apply_7(v_h__7_1492_, v_n_1497_, v_x_1485_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_1541_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_lenLB_match__1_splitter___boxed(lean_object* v_motive_1542_, lean_object* v_x_1543_, lean_object* v_x_1544_, lean_object* v_h__1_1545_, lean_object* v_h__2_1546_, lean_object* v_h__3_1547_, lean_object* v_h__4_1548_, lean_object* v_h__5_1549_, lean_object* v_h__6_1550_, lean_object* v_h__7_1551_){
_start:
{
lean_object* v_res_1552_; 
v_res_1552_ = l___private_Lst_0__Lst_lenLB_match__1_splitter(v_motive_1542_, v_x_1543_, v_x_1544_, v_h__1_1545_, v_h__2_1546_, v_h__3_1547_, v_h__4_1548_, v_h__5_1549_, v_h__6_1550_, v_h__7_1551_);
lean_dec(v_x_1543_);
return v_res_1552_;
}
}
LEAN_EXPORT uint8_t l_Lst_isNum(lean_object* v_x_1553_){
_start:
{
if (lean_obj_tag(v_x_1553_) == 1)
{
lean_object* v_a_1554_; 
v_a_1554_ = lean_ctor_get(v_x_1553_, 0);
switch(lean_obj_tag(v_a_1554_))
{
case 0:
{
uint8_t v___x_1555_; 
v___x_1555_ = 1;
return v___x_1555_;
}
case 4:
{
uint8_t v___x_1556_; 
v___x_1556_ = 1;
return v___x_1556_;
}
case 5:
{
uint8_t v___x_1557_; 
v___x_1557_ = 1;
return v___x_1557_;
}
case 7:
{
uint8_t v___x_1558_; 
v___x_1558_ = 1;
return v___x_1558_;
}
case 11:
{
uint8_t v___x_1559_; 
v___x_1559_ = 1;
return v___x_1559_;
}
case 12:
{
uint8_t v___x_1560_; 
v___x_1560_ = 1;
return v___x_1560_;
}
case 14:
{
uint8_t v___x_1561_; 
v___x_1561_ = 1;
return v___x_1561_;
}
default: 
{
uint8_t v___x_1562_; 
v___x_1562_ = 0;
return v___x_1562_;
}
}
}
else
{
uint8_t v___x_1563_; 
v___x_1563_ = 0;
return v___x_1563_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_isNum___boxed(lean_object* v_x_1564_){
_start:
{
uint8_t v_res_1565_; lean_object* v_r_1566_; 
v_res_1565_ = l_Lst_isNum(v_x_1564_);
lean_dec_ref(v_x_1564_);
v_r_1566_ = lean_box(v_res_1565_);
return v_r_1566_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetSame_match__1_splitter___redArg(lean_object* v_00_u03c3l_1567_, lean_object* v_h__1_1568_, lean_object* v_h__2_1569_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1567_) == 1)
{
lean_object* v_tail_1570_; 
v_tail_1570_ = lean_ctor_get(v_00_u03c3l_1567_, 1);
if (lean_obj_tag(v_tail_1570_) == 1)
{
lean_object* v_head_1571_; 
v_head_1571_ = lean_ctor_get(v_tail_1570_, 0);
if (lean_obj_tag(v_head_1571_) == 1)
{
lean_object* v_a_1572_; 
v_a_1572_ = lean_ctor_get(v_head_1571_, 0);
if (lean_obj_tag(v_a_1572_) == 0)
{
lean_object* v_a_1573_; 
v_a_1573_ = lean_ctor_get(v_head_1571_, 1);
if (lean_obj_tag(v_a_1573_) == 0)
{
lean_object* v_tail_1574_; 
v_tail_1574_ = lean_ctor_get(v_tail_1570_, 1);
if (lean_obj_tag(v_tail_1574_) == 1)
{
lean_object* v_tail_1575_; 
v_tail_1575_ = lean_ctor_get(v_tail_1574_, 1);
if (lean_obj_tag(v_tail_1575_) == 0)
{
lean_object* v_head_1576_; lean_object* v_a_1577_; lean_object* v_head_1578_; lean_object* v___x_1579_; 
lean_inc_ref(v_tail_1574_);
lean_inc_ref(v_a_1572_);
lean_dec(v_h__2_1569_);
v_head_1576_ = lean_ctor_get(v_00_u03c3l_1567_, 0);
lean_inc(v_head_1576_);
lean_dec_ref_known(v_00_u03c3l_1567_, 2);
v_a_1577_ = lean_ctor_get(v_a_1572_, 0);
lean_inc(v_a_1577_);
lean_dec_ref_known(v_a_1572_, 1);
v_head_1578_ = lean_ctor_get(v_tail_1574_, 0);
lean_inc(v_head_1578_);
lean_dec_ref_known(v_tail_1574_, 2);
v___x_1579_ = lean_apply_3(v_h__1_1568_, v_head_1576_, v_a_1577_, v_head_1578_);
return v___x_1579_;
}
else
{
lean_object* v___x_1580_; 
lean_dec(v_h__1_1568_);
v___x_1580_ = lean_apply_2(v_h__2_1569_, v_00_u03c3l_1567_, lean_box(0));
return v___x_1580_;
}
}
else
{
lean_object* v___x_1581_; 
lean_dec(v_h__1_1568_);
v___x_1581_ = lean_apply_2(v_h__2_1569_, v_00_u03c3l_1567_, lean_box(0));
return v___x_1581_;
}
}
else
{
lean_object* v___x_1582_; 
lean_dec(v_h__1_1568_);
v___x_1582_ = lean_apply_2(v_h__2_1569_, v_00_u03c3l_1567_, lean_box(0));
return v___x_1582_;
}
}
else
{
lean_object* v___x_1583_; 
lean_dec(v_h__1_1568_);
v___x_1583_ = lean_apply_2(v_h__2_1569_, v_00_u03c3l_1567_, lean_box(0));
return v___x_1583_;
}
}
else
{
lean_object* v___x_1584_; 
lean_dec(v_h__1_1568_);
v___x_1584_ = lean_apply_2(v_h__2_1569_, v_00_u03c3l_1567_, lean_box(0));
return v___x_1584_;
}
}
else
{
lean_object* v___x_1585_; 
lean_dec(v_h__1_1568_);
v___x_1585_ = lean_apply_2(v_h__2_1569_, v_00_u03c3l_1567_, lean_box(0));
return v___x_1585_;
}
}
else
{
lean_object* v___x_1586_; 
lean_dec(v_h__1_1568_);
v___x_1586_ = lean_apply_2(v_h__2_1569_, v_00_u03c3l_1567_, lean_box(0));
return v___x_1586_;
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetSame_match__1_splitter(lean_object* v_motive_1587_, lean_object* v_00_u03c3l_1588_, lean_object* v_h__1_1589_, lean_object* v_h__2_1590_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1588_) == 1)
{
lean_object* v_tail_1591_; 
v_tail_1591_ = lean_ctor_get(v_00_u03c3l_1588_, 1);
if (lean_obj_tag(v_tail_1591_) == 1)
{
lean_object* v_head_1592_; 
v_head_1592_ = lean_ctor_get(v_tail_1591_, 0);
if (lean_obj_tag(v_head_1592_) == 1)
{
lean_object* v_a_1593_; 
v_a_1593_ = lean_ctor_get(v_head_1592_, 0);
if (lean_obj_tag(v_a_1593_) == 0)
{
lean_object* v_a_1594_; 
v_a_1594_ = lean_ctor_get(v_head_1592_, 1);
if (lean_obj_tag(v_a_1594_) == 0)
{
lean_object* v_tail_1595_; 
v_tail_1595_ = lean_ctor_get(v_tail_1591_, 1);
if (lean_obj_tag(v_tail_1595_) == 1)
{
lean_object* v_tail_1596_; 
v_tail_1596_ = lean_ctor_get(v_tail_1595_, 1);
if (lean_obj_tag(v_tail_1596_) == 0)
{
lean_object* v_head_1597_; lean_object* v_a_1598_; lean_object* v_head_1599_; lean_object* v___x_1600_; 
lean_inc_ref(v_tail_1595_);
lean_inc_ref(v_a_1593_);
lean_dec(v_h__2_1590_);
v_head_1597_ = lean_ctor_get(v_00_u03c3l_1588_, 0);
lean_inc(v_head_1597_);
lean_dec_ref_known(v_00_u03c3l_1588_, 2);
v_a_1598_ = lean_ctor_get(v_a_1593_, 0);
lean_inc(v_a_1598_);
lean_dec_ref_known(v_a_1593_, 1);
v_head_1599_ = lean_ctor_get(v_tail_1595_, 0);
lean_inc(v_head_1599_);
lean_dec_ref_known(v_tail_1595_, 2);
v___x_1600_ = lean_apply_3(v_h__1_1589_, v_head_1597_, v_a_1598_, v_head_1599_);
return v___x_1600_;
}
else
{
lean_object* v___x_1601_; 
lean_dec(v_h__1_1589_);
v___x_1601_ = lean_apply_2(v_h__2_1590_, v_00_u03c3l_1588_, lean_box(0));
return v___x_1601_;
}
}
else
{
lean_object* v___x_1602_; 
lean_dec(v_h__1_1589_);
v___x_1602_ = lean_apply_2(v_h__2_1590_, v_00_u03c3l_1588_, lean_box(0));
return v___x_1602_;
}
}
else
{
lean_object* v___x_1603_; 
lean_dec(v_h__1_1589_);
v___x_1603_ = lean_apply_2(v_h__2_1590_, v_00_u03c3l_1588_, lean_box(0));
return v___x_1603_;
}
}
else
{
lean_object* v___x_1604_; 
lean_dec(v_h__1_1589_);
v___x_1604_ = lean_apply_2(v_h__2_1590_, v_00_u03c3l_1588_, lean_box(0));
return v___x_1604_;
}
}
else
{
lean_object* v___x_1605_; 
lean_dec(v_h__1_1589_);
v___x_1605_ = lean_apply_2(v_h__2_1590_, v_00_u03c3l_1588_, lean_box(0));
return v___x_1605_;
}
}
else
{
lean_object* v___x_1606_; 
lean_dec(v_h__1_1589_);
v___x_1606_ = lean_apply_2(v_h__2_1590_, v_00_u03c3l_1588_, lean_box(0));
return v___x_1606_;
}
}
else
{
lean_object* v___x_1607_; 
lean_dec(v_h__1_1589_);
v___x_1607_ = lean_apply_2(v_h__2_1590_, v_00_u03c3l_1588_, lean_box(0));
return v___x_1607_;
}
}
}
LEAN_EXPORT uint8_t l_Lst_getSetSame___redArg___lam__0(lean_object* v___x_1608_, lean_object* v_00_u03c3l_1609_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1609_) == 1)
{
lean_object* v_tail_1610_; 
v_tail_1610_ = lean_ctor_get(v_00_u03c3l_1609_, 1);
if (lean_obj_tag(v_tail_1610_) == 1)
{
lean_object* v_head_1611_; 
v_head_1611_ = lean_ctor_get(v_tail_1610_, 0);
if (lean_obj_tag(v_head_1611_) == 1)
{
lean_object* v_a_1612_; 
v_a_1612_ = lean_ctor_get(v_head_1611_, 0);
if (lean_obj_tag(v_a_1612_) == 0)
{
lean_object* v_a_1613_; 
v_a_1613_ = lean_ctor_get(v_head_1611_, 1);
if (lean_obj_tag(v_a_1613_) == 0)
{
lean_object* v_tail_1614_; 
v_tail_1614_ = lean_ctor_get(v_tail_1610_, 1);
if (lean_obj_tag(v_tail_1614_) == 1)
{
lean_object* v_tail_1615_; 
v_tail_1615_ = lean_ctor_get(v_tail_1614_, 1);
if (lean_obj_tag(v_tail_1615_) == 0)
{
lean_object* v_head_1616_; lean_object* v_a_1617_; lean_object* v_head_1618_; lean_object* v___x_1619_; uint8_t v___x_1620_; 
v_head_1616_ = lean_ctor_get(v_00_u03c3l_1609_, 0);
v_a_1617_ = lean_ctor_get(v_a_1612_, 0);
v_head_1618_ = lean_ctor_get(v_tail_1614_, 0);
v___x_1619_ = lean_nat_to_int(v___x_1608_);
v___x_1620_ = lean_int_dec_le(v___x_1619_, v_a_1617_);
lean_dec(v___x_1619_);
if (v___x_1620_ == 0)
{
return v___x_1620_;
}
else
{
lean_object* v___x_1621_; lean_object* v___x_1622_; lean_object* v___x_1623_; uint8_t v___x_1624_; 
v___x_1621_ = l_Int_toNat(v_a_1617_);
v___x_1622_ = lean_unsigned_to_nat(64u);
v___x_1623_ = l_Lst_lenLB(v___x_1622_, v_head_1616_);
v___x_1624_ = lean_nat_dec_lt(v___x_1621_, v___x_1623_);
lean_dec(v___x_1623_);
lean_dec(v___x_1621_);
if (v___x_1624_ == 0)
{
return v___x_1624_;
}
else
{
uint8_t v___x_1625_; 
v___x_1625_ = l_Lst_isNum(v_head_1618_);
return v___x_1625_;
}
}
}
else
{
uint8_t v___x_1626_; 
lean_dec(v___x_1608_);
v___x_1626_ = 0;
return v___x_1626_;
}
}
else
{
uint8_t v___x_1627_; 
lean_dec(v___x_1608_);
v___x_1627_ = 0;
return v___x_1627_;
}
}
else
{
uint8_t v___x_1628_; 
lean_dec(v___x_1608_);
v___x_1628_ = 0;
return v___x_1628_;
}
}
else
{
uint8_t v___x_1629_; 
lean_dec(v___x_1608_);
v___x_1629_ = 0;
return v___x_1629_;
}
}
else
{
uint8_t v___x_1630_; 
lean_dec(v___x_1608_);
v___x_1630_ = 0;
return v___x_1630_;
}
}
else
{
uint8_t v___x_1631_; 
lean_dec(v___x_1608_);
v___x_1631_ = 0;
return v___x_1631_;
}
}
else
{
uint8_t v___x_1632_; 
lean_dec(v___x_1608_);
v___x_1632_ = 0;
return v___x_1632_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_getSetSame___redArg___lam__0___boxed(lean_object* v___x_1633_, lean_object* v_00_u03c3l_1634_){
_start:
{
uint8_t v_res_1635_; lean_object* v_r_1636_; 
v_res_1635_ = l_Lst_getSetSame___redArg___lam__0(v___x_1633_, v_00_u03c3l_1634_);
lean_dec(v_00_u03c3l_1634_);
v_r_1636_ = lean_box(v_res_1635_);
return v_r_1636_;
}
}
static lean_object* _init_l_Lst_getSetSame___redArg___closed__1(void){
_start:
{
lean_object* v___x_1639_; lean_object* v___x_1640_; lean_object* v___x_1641_; 
v___x_1639_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1640_ = lean_obj_once(&l_Lst_lenSet___redArg___closed__0, &l_Lst_lenSet___redArg___closed__0_once, _init_l_Lst_lenSet___redArg___closed__0);
v___x_1641_ = l_Lst_tget(v___x_1640_, v___x_1639_);
return v___x_1641_;
}
}
static lean_object* _init_l_Lst_getSetSame___redArg___closed__2(void){
_start:
{
lean_object* v___f_1642_; lean_object* v___x_1643_; lean_object* v___x_1644_; lean_object* v___x_1645_; 
v___f_1642_ = ((lean_object*)(l_Lst_getSetSame___redArg___closed__0));
v___x_1643_ = ((lean_object*)(l_Lst_addAssoc___redArg___closed__0));
v___x_1644_ = lean_obj_once(&l_Lst_getSetSame___redArg___closed__1, &l_Lst_getSetSame___redArg___closed__1_once, _init_l_Lst_getSetSame___redArg___closed__1);
v___x_1645_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1645_, 0, v___x_1644_);
lean_ctor_set(v___x_1645_, 1, v___x_1643_);
lean_ctor_set(v___x_1645_, 2, v___f_1642_);
return v___x_1645_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetSame___redArg(){
_start:
{
lean_object* v___x_1647_; 
v___x_1647_ = lean_obj_once(&l_Lst_getSetSame___redArg___closed__2, &l_Lst_getSetSame___redArg___closed__2_once, _init_l_Lst_getSetSame___redArg___closed__2);
return v___x_1647_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetSame___redArg___boxed(lean_object* v___dummy_1648_){
_start:
{
lean_object* v_res_1649_; 
v_res_1649_ = l_Lst_getSetSame___redArg();
return v_res_1649_;
}
}
static lean_object* _init_l_Lst_getSetSame___closed__0(void){
_start:
{
lean_object* v___x_1650_; 
v___x_1650_ = l_Lst_getSetSame___redArg();
return v___x_1650_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetSame(lean_object* v_tbl_1651_){
_start:
{
lean_object* v___x_1652_; 
v___x_1652_ = lean_obj_once(&l_Lst_getSetSame___closed__0, &l_Lst_getSetSame___closed__0_once, _init_l_Lst_getSetSame___closed__0);
return v___x_1652_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetSame___boxed(lean_object* v_tbl_1653_){
_start:
{
lean_object* v_res_1654_; 
v_res_1654_ = l_Lst_getSetSame(v_tbl_1653_);
lean_dec_ref(v_tbl_1653_);
return v_res_1654_;
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetOther_match__1_splitter___redArg(lean_object* v_00_u03c3l_1655_, lean_object* v_h__1_1656_, lean_object* v_h__2_1657_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1655_) == 1)
{
lean_object* v_tail_1658_; 
v_tail_1658_ = lean_ctor_get(v_00_u03c3l_1655_, 1);
if (lean_obj_tag(v_tail_1658_) == 1)
{
lean_object* v_head_1659_; 
v_head_1659_ = lean_ctor_get(v_tail_1658_, 0);
if (lean_obj_tag(v_head_1659_) == 1)
{
lean_object* v_a_1660_; 
v_a_1660_ = lean_ctor_get(v_head_1659_, 0);
if (lean_obj_tag(v_a_1660_) == 0)
{
lean_object* v_a_1661_; 
v_a_1661_ = lean_ctor_get(v_head_1659_, 1);
if (lean_obj_tag(v_a_1661_) == 0)
{
lean_object* v_tail_1662_; 
v_tail_1662_ = lean_ctor_get(v_tail_1658_, 1);
lean_inc(v_tail_1662_);
if (lean_obj_tag(v_tail_1662_) == 1)
{
lean_object* v_tail_1663_; 
v_tail_1663_ = lean_ctor_get(v_tail_1662_, 1);
lean_inc(v_tail_1663_);
if (lean_obj_tag(v_tail_1663_) == 1)
{
lean_object* v_head_1664_; 
v_head_1664_ = lean_ctor_get(v_tail_1663_, 0);
lean_inc(v_head_1664_);
if (lean_obj_tag(v_head_1664_) == 1)
{
lean_object* v_a_1665_; 
v_a_1665_ = lean_ctor_get(v_head_1664_, 0);
lean_inc(v_a_1665_);
if (lean_obj_tag(v_a_1665_) == 0)
{
lean_object* v_a_1666_; lean_object* v___x_1668_; uint8_t v_isShared_1669_; uint8_t v_isSharedCheck_1699_; 
v_a_1666_ = lean_ctor_get(v_head_1664_, 1);
v_isSharedCheck_1699_ = !lean_is_exclusive(v_head_1664_);
if (v_isSharedCheck_1699_ == 0)
{
lean_object* v_unused_1700_; 
v_unused_1700_ = lean_ctor_get(v_head_1664_, 0);
lean_dec(v_unused_1700_);
v___x_1668_ = v_head_1664_;
v_isShared_1669_ = v_isSharedCheck_1699_;
goto v_resetjp_1667_;
}
else
{
lean_inc(v_a_1666_);
lean_dec(v_head_1664_);
v___x_1668_ = lean_box(0);
v_isShared_1669_ = v_isSharedCheck_1699_;
goto v_resetjp_1667_;
}
v_resetjp_1667_:
{
if (lean_obj_tag(v_a_1666_) == 0)
{
lean_object* v_tail_1670_; lean_object* v___x_1672_; uint8_t v_isShared_1673_; uint8_t v_isSharedCheck_1696_; 
lean_inc_ref(v_a_1660_);
v_tail_1670_ = lean_ctor_get(v_tail_1663_, 1);
v_isSharedCheck_1696_ = !lean_is_exclusive(v_tail_1663_);
if (v_isSharedCheck_1696_ == 0)
{
lean_object* v_unused_1697_; 
v_unused_1697_ = lean_ctor_get(v_tail_1663_, 0);
lean_dec(v_unused_1697_);
v___x_1672_ = v_tail_1663_;
v_isShared_1673_ = v_isSharedCheck_1696_;
goto v_resetjp_1671_;
}
else
{
lean_inc(v_tail_1670_);
lean_dec(v_tail_1663_);
v___x_1672_ = lean_box(0);
v_isShared_1673_ = v_isSharedCheck_1696_;
goto v_resetjp_1671_;
}
v_resetjp_1671_:
{
if (lean_obj_tag(v_tail_1670_) == 0)
{
lean_object* v_head_1674_; lean_object* v_a_1675_; lean_object* v_head_1676_; lean_object* v_a_1677_; lean_object* v___x_1678_; 
lean_del_object(v___x_1672_);
lean_del_object(v___x_1668_);
lean_dec(v_h__2_1657_);
v_head_1674_ = lean_ctor_get(v_00_u03c3l_1655_, 0);
lean_inc(v_head_1674_);
lean_dec_ref_known(v_00_u03c3l_1655_, 2);
v_a_1675_ = lean_ctor_get(v_a_1660_, 0);
lean_inc(v_a_1675_);
lean_dec_ref_known(v_a_1660_, 1);
v_head_1676_ = lean_ctor_get(v_tail_1662_, 0);
lean_inc(v_head_1676_);
lean_dec_ref_known(v_tail_1662_, 2);
v_a_1677_ = lean_ctor_get(v_a_1665_, 0);
lean_inc(v_a_1677_);
lean_dec_ref_known(v_a_1665_, 1);
v___x_1678_ = lean_apply_4(v_h__1_1656_, v_head_1674_, v_a_1675_, v_head_1676_, v_a_1677_);
return v___x_1678_;
}
else
{
lean_object* v_head_1679_; lean_object* v___x_1681_; 
lean_dec(v_tail_1670_);
lean_dec_ref_known(v_a_1665_, 1);
lean_dec(v_h__1_1656_);
v_head_1679_ = lean_ctor_get(v_00_u03c3l_1655_, 0);
lean_inc(v_head_1679_);
lean_dec_ref_known(v_00_u03c3l_1655_, 2);
if (v_isShared_1669_ == 0)
{
lean_ctor_set(v___x_1668_, 0, v_a_1660_);
v___x_1681_ = v___x_1668_;
goto v_reusejp_1680_;
}
else
{
lean_object* v_reuseFailAlloc_1695_; 
v_reuseFailAlloc_1695_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1695_, 0, v_a_1660_);
lean_ctor_set(v_reuseFailAlloc_1695_, 1, v_a_1666_);
v___x_1681_ = v_reuseFailAlloc_1695_;
goto v_reusejp_1680_;
}
v_reusejp_1680_:
{
lean_object* v___x_1683_; 
lean_inc_ref(v_tail_1662_);
if (v_isShared_1673_ == 0)
{
lean_ctor_set(v___x_1672_, 1, v_tail_1662_);
lean_ctor_set(v___x_1672_, 0, v___x_1681_);
v___x_1683_ = v___x_1672_;
goto v_reusejp_1682_;
}
else
{
lean_object* v_reuseFailAlloc_1694_; 
v_reuseFailAlloc_1694_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1694_, 0, v___x_1681_);
lean_ctor_set(v_reuseFailAlloc_1694_, 1, v_tail_1662_);
v___x_1683_ = v_reuseFailAlloc_1694_;
goto v_reusejp_1682_;
}
v_reusejp_1682_:
{
lean_object* v___x_1685_; uint8_t v_isShared_1686_; uint8_t v_isSharedCheck_1691_; 
v_isSharedCheck_1691_ = !lean_is_exclusive(v_tail_1662_);
if (v_isSharedCheck_1691_ == 0)
{
lean_object* v_unused_1692_; lean_object* v_unused_1693_; 
v_unused_1692_ = lean_ctor_get(v_tail_1662_, 1);
lean_dec(v_unused_1692_);
v_unused_1693_ = lean_ctor_get(v_tail_1662_, 0);
lean_dec(v_unused_1693_);
v___x_1685_ = v_tail_1662_;
v_isShared_1686_ = v_isSharedCheck_1691_;
goto v_resetjp_1684_;
}
else
{
lean_dec(v_tail_1662_);
v___x_1685_ = lean_box(0);
v_isShared_1686_ = v_isSharedCheck_1691_;
goto v_resetjp_1684_;
}
v_resetjp_1684_:
{
lean_object* v___x_1688_; 
if (v_isShared_1686_ == 0)
{
lean_ctor_set(v___x_1685_, 1, v___x_1683_);
lean_ctor_set(v___x_1685_, 0, v_head_1679_);
v___x_1688_ = v___x_1685_;
goto v_reusejp_1687_;
}
else
{
lean_object* v_reuseFailAlloc_1690_; 
v_reuseFailAlloc_1690_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1690_, 0, v_head_1679_);
lean_ctor_set(v_reuseFailAlloc_1690_, 1, v___x_1683_);
v___x_1688_ = v_reuseFailAlloc_1690_;
goto v_reusejp_1687_;
}
v_reusejp_1687_:
{
lean_object* v___x_1689_; 
v___x_1689_ = lean_apply_2(v_h__2_1657_, v___x_1688_, lean_box(0));
return v___x_1689_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_1698_; 
lean_del_object(v___x_1668_);
lean_dec_ref_known(v_a_1665_, 1);
lean_dec(v_a_1666_);
lean_dec_ref_known(v_tail_1663_, 2);
lean_dec_ref_known(v_tail_1662_, 2);
lean_dec(v_h__1_1656_);
v___x_1698_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1698_;
}
}
}
else
{
lean_object* v___x_1701_; 
lean_dec_ref_known(v_head_1664_, 2);
lean_dec(v_a_1665_);
lean_dec_ref_known(v_tail_1663_, 2);
lean_dec_ref_known(v_tail_1662_, 2);
lean_dec(v_h__1_1656_);
v___x_1701_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1701_;
}
}
else
{
lean_object* v___x_1702_; 
lean_dec(v_head_1664_);
lean_dec_ref_known(v_tail_1663_, 2);
lean_dec_ref_known(v_tail_1662_, 2);
lean_dec(v_h__1_1656_);
v___x_1702_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1702_;
}
}
else
{
lean_object* v___x_1703_; 
lean_dec_ref_known(v_tail_1662_, 2);
lean_dec(v_tail_1663_);
lean_dec(v_h__1_1656_);
v___x_1703_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1703_;
}
}
else
{
lean_object* v___x_1704_; 
lean_dec(v_tail_1662_);
lean_dec(v_h__1_1656_);
v___x_1704_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1704_;
}
}
else
{
lean_object* v___x_1705_; 
lean_dec(v_h__1_1656_);
v___x_1705_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1705_;
}
}
else
{
lean_object* v___x_1706_; 
lean_dec(v_h__1_1656_);
v___x_1706_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1706_;
}
}
else
{
lean_object* v___x_1707_; 
lean_dec(v_h__1_1656_);
v___x_1707_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1707_;
}
}
else
{
lean_object* v___x_1708_; 
lean_dec(v_h__1_1656_);
v___x_1708_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1708_;
}
}
else
{
lean_object* v___x_1709_; 
lean_dec(v_h__1_1656_);
v___x_1709_ = lean_apply_2(v_h__2_1657_, v_00_u03c3l_1655_, lean_box(0));
return v___x_1709_;
}
}
}
LEAN_EXPORT lean_object* l___private_Lst_0__Lst_getSetOther_match__1_splitter(lean_object* v_motive_1710_, lean_object* v_00_u03c3l_1711_, lean_object* v_h__1_1712_, lean_object* v_h__2_1713_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1711_) == 1)
{
lean_object* v_tail_1714_; 
v_tail_1714_ = lean_ctor_get(v_00_u03c3l_1711_, 1);
if (lean_obj_tag(v_tail_1714_) == 1)
{
lean_object* v_head_1715_; 
v_head_1715_ = lean_ctor_get(v_tail_1714_, 0);
if (lean_obj_tag(v_head_1715_) == 1)
{
lean_object* v_a_1716_; 
v_a_1716_ = lean_ctor_get(v_head_1715_, 0);
if (lean_obj_tag(v_a_1716_) == 0)
{
lean_object* v_a_1717_; 
v_a_1717_ = lean_ctor_get(v_head_1715_, 1);
if (lean_obj_tag(v_a_1717_) == 0)
{
lean_object* v_tail_1718_; 
v_tail_1718_ = lean_ctor_get(v_tail_1714_, 1);
lean_inc(v_tail_1718_);
if (lean_obj_tag(v_tail_1718_) == 1)
{
lean_object* v_tail_1719_; 
v_tail_1719_ = lean_ctor_get(v_tail_1718_, 1);
lean_inc(v_tail_1719_);
if (lean_obj_tag(v_tail_1719_) == 1)
{
lean_object* v_head_1720_; 
v_head_1720_ = lean_ctor_get(v_tail_1719_, 0);
lean_inc(v_head_1720_);
if (lean_obj_tag(v_head_1720_) == 1)
{
lean_object* v_a_1721_; 
v_a_1721_ = lean_ctor_get(v_head_1720_, 0);
lean_inc(v_a_1721_);
if (lean_obj_tag(v_a_1721_) == 0)
{
lean_object* v_a_1722_; lean_object* v___x_1724_; uint8_t v_isShared_1725_; uint8_t v_isSharedCheck_1755_; 
v_a_1722_ = lean_ctor_get(v_head_1720_, 1);
v_isSharedCheck_1755_ = !lean_is_exclusive(v_head_1720_);
if (v_isSharedCheck_1755_ == 0)
{
lean_object* v_unused_1756_; 
v_unused_1756_ = lean_ctor_get(v_head_1720_, 0);
lean_dec(v_unused_1756_);
v___x_1724_ = v_head_1720_;
v_isShared_1725_ = v_isSharedCheck_1755_;
goto v_resetjp_1723_;
}
else
{
lean_inc(v_a_1722_);
lean_dec(v_head_1720_);
v___x_1724_ = lean_box(0);
v_isShared_1725_ = v_isSharedCheck_1755_;
goto v_resetjp_1723_;
}
v_resetjp_1723_:
{
if (lean_obj_tag(v_a_1722_) == 0)
{
lean_object* v_tail_1726_; lean_object* v___x_1728_; uint8_t v_isShared_1729_; uint8_t v_isSharedCheck_1752_; 
lean_inc_ref(v_a_1716_);
v_tail_1726_ = lean_ctor_get(v_tail_1719_, 1);
v_isSharedCheck_1752_ = !lean_is_exclusive(v_tail_1719_);
if (v_isSharedCheck_1752_ == 0)
{
lean_object* v_unused_1753_; 
v_unused_1753_ = lean_ctor_get(v_tail_1719_, 0);
lean_dec(v_unused_1753_);
v___x_1728_ = v_tail_1719_;
v_isShared_1729_ = v_isSharedCheck_1752_;
goto v_resetjp_1727_;
}
else
{
lean_inc(v_tail_1726_);
lean_dec(v_tail_1719_);
v___x_1728_ = lean_box(0);
v_isShared_1729_ = v_isSharedCheck_1752_;
goto v_resetjp_1727_;
}
v_resetjp_1727_:
{
if (lean_obj_tag(v_tail_1726_) == 0)
{
lean_object* v_head_1730_; lean_object* v_a_1731_; lean_object* v_head_1732_; lean_object* v_a_1733_; lean_object* v___x_1734_; 
lean_del_object(v___x_1728_);
lean_del_object(v___x_1724_);
lean_dec(v_h__2_1713_);
v_head_1730_ = lean_ctor_get(v_00_u03c3l_1711_, 0);
lean_inc(v_head_1730_);
lean_dec_ref_known(v_00_u03c3l_1711_, 2);
v_a_1731_ = lean_ctor_get(v_a_1716_, 0);
lean_inc(v_a_1731_);
lean_dec_ref_known(v_a_1716_, 1);
v_head_1732_ = lean_ctor_get(v_tail_1718_, 0);
lean_inc(v_head_1732_);
lean_dec_ref_known(v_tail_1718_, 2);
v_a_1733_ = lean_ctor_get(v_a_1721_, 0);
lean_inc(v_a_1733_);
lean_dec_ref_known(v_a_1721_, 1);
v___x_1734_ = lean_apply_4(v_h__1_1712_, v_head_1730_, v_a_1731_, v_head_1732_, v_a_1733_);
return v___x_1734_;
}
else
{
lean_object* v_head_1735_; lean_object* v___x_1737_; 
lean_dec(v_tail_1726_);
lean_dec_ref_known(v_a_1721_, 1);
lean_dec(v_h__1_1712_);
v_head_1735_ = lean_ctor_get(v_00_u03c3l_1711_, 0);
lean_inc(v_head_1735_);
lean_dec_ref_known(v_00_u03c3l_1711_, 2);
if (v_isShared_1725_ == 0)
{
lean_ctor_set(v___x_1724_, 0, v_a_1716_);
v___x_1737_ = v___x_1724_;
goto v_reusejp_1736_;
}
else
{
lean_object* v_reuseFailAlloc_1751_; 
v_reuseFailAlloc_1751_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1751_, 0, v_a_1716_);
lean_ctor_set(v_reuseFailAlloc_1751_, 1, v_a_1722_);
v___x_1737_ = v_reuseFailAlloc_1751_;
goto v_reusejp_1736_;
}
v_reusejp_1736_:
{
lean_object* v___x_1739_; 
lean_inc_ref(v_tail_1718_);
if (v_isShared_1729_ == 0)
{
lean_ctor_set(v___x_1728_, 1, v_tail_1718_);
lean_ctor_set(v___x_1728_, 0, v___x_1737_);
v___x_1739_ = v___x_1728_;
goto v_reusejp_1738_;
}
else
{
lean_object* v_reuseFailAlloc_1750_; 
v_reuseFailAlloc_1750_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1750_, 0, v___x_1737_);
lean_ctor_set(v_reuseFailAlloc_1750_, 1, v_tail_1718_);
v___x_1739_ = v_reuseFailAlloc_1750_;
goto v_reusejp_1738_;
}
v_reusejp_1738_:
{
lean_object* v___x_1741_; uint8_t v_isShared_1742_; uint8_t v_isSharedCheck_1747_; 
v_isSharedCheck_1747_ = !lean_is_exclusive(v_tail_1718_);
if (v_isSharedCheck_1747_ == 0)
{
lean_object* v_unused_1748_; lean_object* v_unused_1749_; 
v_unused_1748_ = lean_ctor_get(v_tail_1718_, 1);
lean_dec(v_unused_1748_);
v_unused_1749_ = lean_ctor_get(v_tail_1718_, 0);
lean_dec(v_unused_1749_);
v___x_1741_ = v_tail_1718_;
v_isShared_1742_ = v_isSharedCheck_1747_;
goto v_resetjp_1740_;
}
else
{
lean_dec(v_tail_1718_);
v___x_1741_ = lean_box(0);
v_isShared_1742_ = v_isSharedCheck_1747_;
goto v_resetjp_1740_;
}
v_resetjp_1740_:
{
lean_object* v___x_1744_; 
if (v_isShared_1742_ == 0)
{
lean_ctor_set(v___x_1741_, 1, v___x_1739_);
lean_ctor_set(v___x_1741_, 0, v_head_1735_);
v___x_1744_ = v___x_1741_;
goto v_reusejp_1743_;
}
else
{
lean_object* v_reuseFailAlloc_1746_; 
v_reuseFailAlloc_1746_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1746_, 0, v_head_1735_);
lean_ctor_set(v_reuseFailAlloc_1746_, 1, v___x_1739_);
v___x_1744_ = v_reuseFailAlloc_1746_;
goto v_reusejp_1743_;
}
v_reusejp_1743_:
{
lean_object* v___x_1745_; 
v___x_1745_ = lean_apply_2(v_h__2_1713_, v___x_1744_, lean_box(0));
return v___x_1745_;
}
}
}
}
}
}
}
else
{
lean_object* v___x_1754_; 
lean_del_object(v___x_1724_);
lean_dec_ref_known(v_a_1721_, 1);
lean_dec(v_a_1722_);
lean_dec_ref_known(v_tail_1719_, 2);
lean_dec_ref_known(v_tail_1718_, 2);
lean_dec(v_h__1_1712_);
v___x_1754_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1754_;
}
}
}
else
{
lean_object* v___x_1757_; 
lean_dec(v_a_1721_);
lean_dec_ref_known(v_head_1720_, 2);
lean_dec_ref_known(v_tail_1719_, 2);
lean_dec_ref_known(v_tail_1718_, 2);
lean_dec(v_h__1_1712_);
v___x_1757_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1757_;
}
}
else
{
lean_object* v___x_1758_; 
lean_dec_ref_known(v_tail_1719_, 2);
lean_dec(v_head_1720_);
lean_dec_ref_known(v_tail_1718_, 2);
lean_dec(v_h__1_1712_);
v___x_1758_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1758_;
}
}
else
{
lean_object* v___x_1759_; 
lean_dec(v_tail_1719_);
lean_dec_ref_known(v_tail_1718_, 2);
lean_dec(v_h__1_1712_);
v___x_1759_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1759_;
}
}
else
{
lean_object* v___x_1760_; 
lean_dec(v_tail_1718_);
lean_dec(v_h__1_1712_);
v___x_1760_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1760_;
}
}
else
{
lean_object* v___x_1761_; 
lean_dec(v_h__1_1712_);
v___x_1761_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1761_;
}
}
else
{
lean_object* v___x_1762_; 
lean_dec(v_h__1_1712_);
v___x_1762_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1762_;
}
}
else
{
lean_object* v___x_1763_; 
lean_dec(v_h__1_1712_);
v___x_1763_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1763_;
}
}
else
{
lean_object* v___x_1764_; 
lean_dec(v_h__1_1712_);
v___x_1764_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1764_;
}
}
else
{
lean_object* v___x_1765_; 
lean_dec(v_h__1_1712_);
v___x_1765_ = lean_apply_2(v_h__2_1713_, v_00_u03c3l_1711_, lean_box(0));
return v___x_1765_;
}
}
}
LEAN_EXPORT uint8_t l_Lst_getSetOther___redArg___lam__0(lean_object* v_00_u03c3l_1766_){
_start:
{
if (lean_obj_tag(v_00_u03c3l_1766_) == 1)
{
lean_object* v_tail_1767_; 
v_tail_1767_ = lean_ctor_get(v_00_u03c3l_1766_, 1);
if (lean_obj_tag(v_tail_1767_) == 1)
{
lean_object* v_head_1768_; 
v_head_1768_ = lean_ctor_get(v_tail_1767_, 0);
if (lean_obj_tag(v_head_1768_) == 1)
{
lean_object* v_a_1769_; 
v_a_1769_ = lean_ctor_get(v_head_1768_, 0);
if (lean_obj_tag(v_a_1769_) == 0)
{
lean_object* v_a_1770_; 
v_a_1770_ = lean_ctor_get(v_head_1768_, 1);
if (lean_obj_tag(v_a_1770_) == 0)
{
lean_object* v_tail_1771_; 
v_tail_1771_ = lean_ctor_get(v_tail_1767_, 1);
if (lean_obj_tag(v_tail_1771_) == 1)
{
lean_object* v_tail_1772_; 
v_tail_1772_ = lean_ctor_get(v_tail_1771_, 1);
if (lean_obj_tag(v_tail_1772_) == 1)
{
lean_object* v_head_1773_; 
v_head_1773_ = lean_ctor_get(v_tail_1772_, 0);
if (lean_obj_tag(v_head_1773_) == 1)
{
lean_object* v_a_1774_; 
v_a_1774_ = lean_ctor_get(v_head_1773_, 0);
if (lean_obj_tag(v_a_1774_) == 0)
{
lean_object* v_a_1775_; 
v_a_1775_ = lean_ctor_get(v_head_1773_, 1);
if (lean_obj_tag(v_a_1775_) == 0)
{
lean_object* v_tail_1776_; 
v_tail_1776_ = lean_ctor_get(v_tail_1772_, 1);
if (lean_obj_tag(v_tail_1776_) == 0)
{
lean_object* v_a_1777_; lean_object* v_a_1778_; lean_object* v___x_1779_; lean_object* v___x_1780_; uint8_t v___x_1781_; 
v_a_1777_ = lean_ctor_get(v_a_1769_, 0);
v_a_1778_ = lean_ctor_get(v_a_1774_, 0);
v___x_1779_ = l_Int_toNat(v_a_1777_);
v___x_1780_ = l_Int_toNat(v_a_1778_);
v___x_1781_ = lean_nat_dec_eq(v___x_1779_, v___x_1780_);
lean_dec(v___x_1780_);
lean_dec(v___x_1779_);
if (v___x_1781_ == 0)
{
uint8_t v___x_1782_; 
v___x_1782_ = 1;
return v___x_1782_;
}
else
{
uint8_t v___x_1783_; 
v___x_1783_ = 0;
return v___x_1783_;
}
}
else
{
uint8_t v___x_1784_; 
v___x_1784_ = 0;
return v___x_1784_;
}
}
else
{
uint8_t v___x_1785_; 
v___x_1785_ = 0;
return v___x_1785_;
}
}
else
{
uint8_t v___x_1786_; 
v___x_1786_ = 0;
return v___x_1786_;
}
}
else
{
uint8_t v___x_1787_; 
v___x_1787_ = 0;
return v___x_1787_;
}
}
else
{
uint8_t v___x_1788_; 
v___x_1788_ = 0;
return v___x_1788_;
}
}
else
{
uint8_t v___x_1789_; 
v___x_1789_ = 0;
return v___x_1789_;
}
}
else
{
uint8_t v___x_1790_; 
v___x_1790_ = 0;
return v___x_1790_;
}
}
else
{
uint8_t v___x_1791_; 
v___x_1791_ = 0;
return v___x_1791_;
}
}
else
{
uint8_t v___x_1792_; 
v___x_1792_ = 0;
return v___x_1792_;
}
}
else
{
uint8_t v___x_1793_; 
v___x_1793_ = 0;
return v___x_1793_;
}
}
else
{
uint8_t v___x_1794_; 
v___x_1794_ = 0;
return v___x_1794_;
}
}
}
LEAN_EXPORT lean_object* l_Lst_getSetOther___redArg___lam__0___boxed(lean_object* v_00_u03c3l_1795_){
_start:
{
uint8_t v_res_1796_; lean_object* v_r_1797_; 
v_res_1796_ = l_Lst_getSetOther___redArg___lam__0(v_00_u03c3l_1795_);
lean_dec(v_00_u03c3l_1795_);
v_r_1797_ = lean_box(v_res_1796_);
return v_r_1797_;
}
}
static lean_object* _init_l_Lst_getSetOther___redArg___closed__2(void){
_start:
{
lean_object* v___x_1801_; lean_object* v___x_1802_; lean_object* v___x_1803_; 
v___x_1801_ = ((lean_object*)(l_Lst_getSetOther___redArg___closed__1));
v___x_1802_ = lean_obj_once(&l_Lst_lenSet___redArg___closed__0, &l_Lst_lenSet___redArg___closed__0_once, _init_l_Lst_lenSet___redArg___closed__0);
v___x_1803_ = l_Lst_tget(v___x_1802_, v___x_1801_);
return v___x_1803_;
}
}
static lean_object* _init_l_Lst_getSetOther___redArg___closed__3(void){
_start:
{
lean_object* v___x_1804_; lean_object* v___x_1805_; lean_object* v___x_1806_; 
v___x_1804_ = ((lean_object*)(l_Lst_getSetOther___redArg___closed__1));
v___x_1805_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1806_ = l_Lst_tget(v___x_1805_, v___x_1804_);
return v___x_1806_;
}
}
static lean_object* _init_l_Lst_getSetOther___redArg___closed__4(void){
_start:
{
lean_object* v___f_1807_; lean_object* v___x_1808_; lean_object* v___x_1809_; lean_object* v___x_1810_; 
v___f_1807_ = ((lean_object*)(l_Lst_getSetOther___redArg___closed__0));
v___x_1808_ = lean_obj_once(&l_Lst_getSetOther___redArg___closed__3, &l_Lst_getSetOther___redArg___closed__3_once, _init_l_Lst_getSetOther___redArg___closed__3);
v___x_1809_ = lean_obj_once(&l_Lst_getSetOther___redArg___closed__2, &l_Lst_getSetOther___redArg___closed__2_once, _init_l_Lst_getSetOther___redArg___closed__2);
v___x_1810_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_1810_, 0, v___x_1809_);
lean_ctor_set(v___x_1810_, 1, v___x_1808_);
lean_ctor_set(v___x_1810_, 2, v___f_1807_);
return v___x_1810_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetOther___redArg(){
_start:
{
lean_object* v___x_1812_; 
v___x_1812_ = lean_obj_once(&l_Lst_getSetOther___redArg___closed__4, &l_Lst_getSetOther___redArg___closed__4_once, _init_l_Lst_getSetOther___redArg___closed__4);
return v___x_1812_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetOther___redArg___boxed(lean_object* v___dummy_1813_){
_start:
{
lean_object* v_res_1814_; 
v_res_1814_ = l_Lst_getSetOther___redArg();
return v_res_1814_;
}
}
static lean_object* _init_l_Lst_getSetOther___closed__0(void){
_start:
{
lean_object* v___x_1815_; 
v___x_1815_ = l_Lst_getSetOther___redArg();
return v___x_1815_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetOther(lean_object* v_tbl_1816_){
_start:
{
lean_object* v___x_1817_; 
v___x_1817_ = lean_obj_once(&l_Lst_getSetOther___closed__0, &l_Lst_getSetOther___closed__0_once, _init_l_Lst_getSetOther___closed__0);
return v___x_1817_;
}
}
LEAN_EXPORT lean_object* l_Lst_getSetOther___boxed(lean_object* v_tbl_1818_){
_start:
{
lean_object* v_res_1819_; 
v_res_1819_ = l_Lst_getSetOther(v_tbl_1818_);
lean_dec_ref(v_tbl_1818_);
return v_res_1819_;
}
}
static lean_object* _init_l_Lst_iteSame___redArg___closed__0(void){
_start:
{
lean_object* v___x_1820_; lean_object* v___x_1821_; lean_object* v___x_1822_; 
v___x_1820_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1821_ = ((lean_object*)(l_Lst_addComm___redArg___closed__0));
v___x_1822_ = l_Lst_tite(v___x_1821_, v___x_1820_, v___x_1820_);
return v___x_1822_;
}
}
static lean_object* _init_l_Lst_iteSame___redArg___closed__1(void){
_start:
{
lean_object* v___x_1823_; lean_object* v___x_1824_; lean_object* v___x_1825_; 
v___x_1823_ = ((lean_object*)(l_Lst_addComm___redArg___closed__1));
v___x_1824_ = lean_obj_once(&l_Lst_iteSame___redArg___closed__0, &l_Lst_iteSame___redArg___closed__0_once, _init_l_Lst_iteSame___redArg___closed__0);
v___x_1825_ = l_Lst_eqRule___redArg(v___x_1824_, v___x_1823_);
return v___x_1825_;
}
}
LEAN_EXPORT lean_object* l_Lst_iteSame___redArg(){
_start:
{
lean_object* v___x_1827_; 
v___x_1827_ = lean_obj_once(&l_Lst_iteSame___redArg___closed__1, &l_Lst_iteSame___redArg___closed__1_once, _init_l_Lst_iteSame___redArg___closed__1);
return v___x_1827_;
}
}
LEAN_EXPORT lean_object* l_Lst_iteSame___redArg___boxed(lean_object* v___dummy_1828_){
_start:
{
lean_object* v_res_1829_; 
v_res_1829_ = l_Lst_iteSame___redArg();
return v_res_1829_;
}
}
static lean_object* _init_l_Lst_iteSame___closed__0(void){
_start:
{
lean_object* v___x_1830_; 
v___x_1830_ = l_Lst_iteSame___redArg();
return v___x_1830_;
}
}
LEAN_EXPORT lean_object* l_Lst_iteSame(lean_object* v_tbl_1831_){
_start:
{
lean_object* v___x_1832_; 
v___x_1832_ = lean_obj_once(&l_Lst_iteSame___closed__0, &l_Lst_iteSame___closed__0_once, _init_l_Lst_iteSame___closed__0);
return v___x_1832_;
}
}
LEAN_EXPORT lean_object* l_Lst_iteSame___boxed(lean_object* v_tbl_1833_){
_start:
{
lean_object* v_res_1834_; 
v_res_1834_ = l_Lst_iteSame(v_tbl_1833_);
lean_dec_ref(v_tbl_1833_);
return v_res_1834_;
}
}
static lean_object* _init_l_Lst_rules___redArg___closed__0(void){
_start:
{
lean_object* v___x_1835_; lean_object* v___x_1836_; lean_object* v___x_1837_; lean_object* v___x_1838_; lean_object* v___x_1839_; lean_object* v___x_1840_; lean_object* v___x_1841_; lean_object* v___x_1842_; lean_object* v___x_1843_; lean_object* v___x_1844_; lean_object* v___x_1845_; lean_object* v___x_1846_; lean_object* v___x_1847_; lean_object* v___x_1848_; lean_object* v___x_1849_; lean_object* v___x_1850_; lean_object* v___x_1851_; lean_object* v___x_1852_; lean_object* v___x_1853_; lean_object* v___x_1854_; lean_object* v___x_1855_; lean_object* v___x_1856_; lean_object* v___x_1857_; lean_object* v___x_1858_; lean_object* v___x_1859_; lean_object* v___x_1860_; lean_object* v___x_1861_; lean_object* v___x_1862_; lean_object* v___x_1863_; lean_object* v___x_1864_; lean_object* v___x_1865_; lean_object* v___x_1866_; lean_object* v___x_1867_; lean_object* v___x_1868_; lean_object* v___x_1869_; lean_object* v___x_1870_; lean_object* v___x_1871_; lean_object* v___x_1872_; 
v___x_1835_ = lean_obj_once(&l_Lst_iteSame___closed__0, &l_Lst_iteSame___closed__0_once, _init_l_Lst_iteSame___closed__0);
v___x_1836_ = lean_obj_once(&l_Lst_getSetOther___closed__0, &l_Lst_getSetOther___closed__0_once, _init_l_Lst_getSetOther___closed__0);
v___x_1837_ = lean_obj_once(&l_Lst_getSetSame___closed__0, &l_Lst_getSetSame___closed__0_once, _init_l_Lst_getSetSame___closed__0);
v___x_1838_ = lean_obj_once(&l_Lst_appendNil___closed__0, &l_Lst_appendNil___closed__0_once, _init_l_Lst_appendNil___closed__0);
v___x_1839_ = lean_obj_once(&l_Lst_lenSet___closed__0, &l_Lst_lenSet___closed__0_once, _init_l_Lst_lenSet___closed__0);
v___x_1840_ = lean_obj_once(&l_Lst_appendAssoc___closed__0, &l_Lst_appendAssoc___closed__0_once, _init_l_Lst_appendAssoc___closed__0);
v___x_1841_ = lean_obj_once(&l_Lst_lenAppend___closed__0, &l_Lst_lenAppend___closed__0_once, _init_l_Lst_lenAppend___closed__0);
v___x_1842_ = lean_obj_once(&l_Lst_lenMap___closed__0, &l_Lst_lenMap___closed__0_once, _init_l_Lst_lenMap___closed__0);
v___x_1843_ = lean_obj_once(&l_Lst_sumAppend___closed__0, &l_Lst_sumAppend___closed__0_once, _init_l_Lst_sumAppend___closed__0);
v___x_1844_ = lean_obj_once(&l_Lst_sumCons___closed__0, &l_Lst_sumCons___closed__0_once, _init_l_Lst_sumCons___closed__0);
v___x_1845_ = lean_obj_once(&l_Lst_sumNil___closed__0, &l_Lst_sumNil___closed__0_once, _init_l_Lst_sumNil___closed__0);
v___x_1846_ = lean_obj_once(&l_Lst_mapMap___closed__0, &l_Lst_mapMap___closed__0_once, _init_l_Lst_mapMap___closed__0);
v___x_1847_ = lean_obj_once(&l_Lst_mapCons___closed__0, &l_Lst_mapCons___closed__0_once, _init_l_Lst_mapCons___closed__0);
v___x_1848_ = lean_obj_once(&l_Lst_mapNil___closed__0, &l_Lst_mapNil___closed__0_once, _init_l_Lst_mapNil___closed__0);
v___x_1849_ = lean_obj_once(&l_Lst_appComp___closed__0, &l_Lst_appComp___closed__0_once, _init_l_Lst_appComp___closed__0);
v___x_1850_ = lean_obj_once(&l_Lst_mulComm___closed__0, &l_Lst_mulComm___closed__0_once, _init_l_Lst_mulComm___closed__0);
v___x_1851_ = lean_obj_once(&l_Lst_addAssoc___closed__0, &l_Lst_addAssoc___closed__0_once, _init_l_Lst_addAssoc___closed__0);
v___x_1852_ = lean_obj_once(&l_Lst_addComm___closed__0, &l_Lst_addComm___closed__0_once, _init_l_Lst_addComm___closed__0);
v___x_1853_ = lean_unsigned_to_nat(18u);
v___x_1854_ = lean_mk_empty_array_with_capacity(v___x_1853_);
v___x_1855_ = lean_array_push(v___x_1854_, v___x_1852_);
v___x_1856_ = lean_array_push(v___x_1855_, v___x_1851_);
v___x_1857_ = lean_array_push(v___x_1856_, v___x_1850_);
v___x_1858_ = lean_array_push(v___x_1857_, v___x_1849_);
v___x_1859_ = lean_array_push(v___x_1858_, v___x_1848_);
v___x_1860_ = lean_array_push(v___x_1859_, v___x_1847_);
v___x_1861_ = lean_array_push(v___x_1860_, v___x_1846_);
v___x_1862_ = lean_array_push(v___x_1861_, v___x_1845_);
v___x_1863_ = lean_array_push(v___x_1862_, v___x_1844_);
v___x_1864_ = lean_array_push(v___x_1863_, v___x_1843_);
v___x_1865_ = lean_array_push(v___x_1864_, v___x_1842_);
v___x_1866_ = lean_array_push(v___x_1865_, v___x_1841_);
v___x_1867_ = lean_array_push(v___x_1866_, v___x_1840_);
v___x_1868_ = lean_array_push(v___x_1867_, v___x_1839_);
v___x_1869_ = lean_array_push(v___x_1868_, v___x_1838_);
v___x_1870_ = lean_array_push(v___x_1869_, v___x_1837_);
v___x_1871_ = lean_array_push(v___x_1870_, v___x_1836_);
v___x_1872_ = lean_array_push(v___x_1871_, v___x_1835_);
return v___x_1872_;
}
}
LEAN_EXPORT lean_object* l_Lst_rules___redArg(){
_start:
{
lean_object* v___x_1874_; 
v___x_1874_ = lean_obj_once(&l_Lst_rules___redArg___closed__0, &l_Lst_rules___redArg___closed__0_once, _init_l_Lst_rules___redArg___closed__0);
return v___x_1874_;
}
}
LEAN_EXPORT lean_object* l_Lst_rules___redArg___boxed(lean_object* v___dummy_1875_){
_start:
{
lean_object* v_res_1876_; 
v_res_1876_ = l_Lst_rules___redArg();
return v_res_1876_;
}
}
static lean_object* _init_l_Lst_rules___closed__0(void){
_start:
{
lean_object* v___x_1877_; 
v___x_1877_ = l_Lst_rules___redArg();
return v___x_1877_;
}
}
LEAN_EXPORT lean_object* l_Lst_rules(lean_object* v_tbl_1878_){
_start:
{
lean_object* v___x_1879_; 
v___x_1879_ = lean_obj_once(&l_Lst_rules___closed__0, &l_Lst_rules___closed__0_once, _init_l_Lst_rules___closed__0);
return v___x_1879_;
}
}
LEAN_EXPORT lean_object* l_Lst_rules___boxed(lean_object* v_tbl_1880_){
_start:
{
lean_object* v_res_1881_; 
v_res_1881_ = l_Lst_rules(v_tbl_1880_);
lean_dec_ref(v_tbl_1880_);
return v_res_1881_;
}
}
LEAN_EXPORT uint8_t l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1_spec__3(lean_object* v_x_1882_, lean_object* v_x_1883_){
_start:
{
if (lean_obj_tag(v_x_1882_) == 0)
{
if (lean_obj_tag(v_x_1883_) == 0)
{
uint8_t v___x_1884_; 
v___x_1884_ = 1;
return v___x_1884_;
}
else
{
uint8_t v___x_1885_; 
lean_dec_ref_known(v_x_1883_, 2);
v___x_1885_ = 0;
return v___x_1885_;
}
}
else
{
if (lean_obj_tag(v_x_1883_) == 0)
{
uint8_t v___x_1886_; 
lean_dec_ref_known(v_x_1882_, 2);
v___x_1886_ = 0;
return v___x_1886_;
}
else
{
lean_object* v_head_1887_; lean_object* v_tail_1888_; lean_object* v_head_1889_; lean_object* v_tail_1890_; uint8_t v___x_1891_; 
v_head_1887_ = lean_ctor_get(v_x_1882_, 0);
lean_inc(v_head_1887_);
v_tail_1888_ = lean_ctor_get(v_x_1882_, 1);
lean_inc(v_tail_1888_);
lean_dec_ref_known(v_x_1882_, 2);
v_head_1889_ = lean_ctor_get(v_x_1883_, 0);
lean_inc(v_head_1889_);
v_tail_1890_ = lean_ctor_get(v_x_1883_, 1);
lean_inc(v_tail_1890_);
lean_dec_ref_known(v_x_1883_, 2);
v___x_1891_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1(v_head_1887_, v_head_1889_);
if (v___x_1891_ == 0)
{
lean_dec(v_tail_1890_);
lean_dec(v_tail_1888_);
return v___x_1891_;
}
else
{
v_x_1882_ = v_tail_1888_;
v_x_1883_ = v_tail_1890_;
goto _start;
}
}
}
}
}
LEAN_EXPORT uint8_t l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1(lean_object* v_x_1893_, lean_object* v_x_1894_){
_start:
{
if (lean_obj_tag(v_x_1893_) == 0)
{
if (lean_obj_tag(v_x_1894_) == 0)
{
lean_object* v_a_1895_; lean_object* v_a_1896_; uint8_t v___x_1897_; 
v_a_1895_ = lean_ctor_get(v_x_1893_, 0);
lean_inc(v_a_1895_);
lean_dec_ref_known(v_x_1893_, 1);
v_a_1896_ = lean_ctor_get(v_x_1894_, 0);
lean_inc(v_a_1896_);
lean_dec_ref_known(v_x_1894_, 1);
v___x_1897_ = lean_nat_dec_eq(v_a_1895_, v_a_1896_);
lean_dec(v_a_1896_);
lean_dec(v_a_1895_);
return v___x_1897_;
}
else
{
uint8_t v___x_1898_; 
lean_dec_ref_known(v_x_1894_, 2);
lean_dec_ref_known(v_x_1893_, 1);
v___x_1898_ = 0;
return v___x_1898_;
}
}
else
{
if (lean_obj_tag(v_x_1894_) == 0)
{
uint8_t v___x_1899_; 
lean_dec_ref_known(v_x_1894_, 1);
lean_dec_ref_known(v_x_1893_, 2);
v___x_1899_ = 0;
return v___x_1899_;
}
else
{
lean_object* v_a_1900_; lean_object* v_a_1901_; lean_object* v_a_1902_; lean_object* v_a_1903_; uint8_t v___x_1904_; 
v_a_1900_ = lean_ctor_get(v_x_1893_, 0);
lean_inc(v_a_1900_);
v_a_1901_ = lean_ctor_get(v_x_1893_, 1);
lean_inc(v_a_1901_);
lean_dec_ref_known(v_x_1893_, 2);
v_a_1902_ = lean_ctor_get(v_x_1894_, 0);
lean_inc(v_a_1902_);
v_a_1903_ = lean_ctor_get(v_x_1894_, 1);
lean_inc(v_a_1903_);
lean_dec_ref_known(v_x_1894_, 2);
v___x_1904_ = l_Lst_instDecidableEqOp_decEq(v_a_1900_, v_a_1902_);
if (v___x_1904_ == 0)
{
lean_dec(v_a_1903_);
lean_dec(v_a_1901_);
return v___x_1904_;
}
else
{
uint8_t v___x_1905_; 
v___x_1905_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1_spec__3(v_a_1901_, v_a_1903_);
return v___x_1905_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1___boxed(lean_object* v_x_1906_, lean_object* v_x_1907_){
_start:
{
uint8_t v_res_1908_; lean_object* v_r_1909_; 
v_res_1908_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1(v_x_1906_, v_x_1907_);
v_r_1909_ = lean_box(v_res_1908_);
return v_r_1909_;
}
}
LEAN_EXPORT lean_object* l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1_spec__3___boxed(lean_object* v_x_1910_, lean_object* v_x_1911_){
_start:
{
uint8_t v_res_1912_; lean_object* v_r_1913_; 
v_res_1912_ = l_Kernel_beqL___at___00Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1_spec__3(v_x_1910_, v_x_1911_);
v_r_1913_ = lean_box(v_res_1912_);
return v_r_1913_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___redArg(lean_object* v_R_1914_, lean_object* v_t_1915_, lean_object* v_st_1916_){
_start:
{
lean_object* v_rule_1917_; uint8_t v_fwd_1918_; lean_object* v_00_u03c3_1919_; lean_object* v_path_1920_; lean_object* v___x_1921_; uint8_t v___x_1922_; 
v_rule_1917_ = lean_ctor_get(v_st_1916_, 0);
lean_inc(v_rule_1917_);
v_fwd_1918_ = lean_ctor_get_uint8(v_st_1916_, sizeof(void*)*3);
v_00_u03c3_1919_ = lean_ctor_get(v_st_1916_, 1);
lean_inc(v_00_u03c3_1919_);
v_path_1920_ = lean_ctor_get(v_st_1916_, 2);
lean_inc(v_path_1920_);
lean_dec_ref(v_st_1916_);
v___x_1921_ = lean_array_get_size(v_R_1914_);
v___x_1922_ = lean_nat_dec_lt(v_rule_1917_, v___x_1921_);
if (v___x_1922_ == 0)
{
lean_object* v___x_1923_; 
lean_dec(v_path_1920_);
lean_dec(v_00_u03c3_1919_);
lean_dec(v_rule_1917_);
lean_dec_ref(v_t_1915_);
v___x_1923_ = lean_box(0);
return v___x_1923_;
}
else
{
lean_object* v___x_1924_; lean_object* v___y_1926_; lean_object* v___y_1927_; lean_object* v___y_1941_; 
v___x_1924_ = lean_array_fget_borrowed(v_R_1914_, v_rule_1917_);
lean_dec(v_rule_1917_);
if (v_fwd_1918_ == 0)
{
lean_object* v_rhs_1944_; 
v_rhs_1944_ = lean_ctor_get(v___x_1924_, 1);
lean_inc_ref(v_rhs_1944_);
v___y_1941_ = v_rhs_1944_;
goto v___jp_1940_;
}
else
{
lean_object* v_lhs_1945_; 
v_lhs_1945_ = lean_ctor_get(v___x_1924_, 0);
lean_inc_ref(v_lhs_1945_);
v___y_1941_ = v_lhs_1945_;
goto v___jp_1940_;
}
v___jp_1925_:
{
lean_object* v_chk_1928_; lean_object* v___x_1929_; uint8_t v___x_1930_; 
v_chk_1928_ = lean_ctor_get(v___x_1924_, 2);
lean_inc_ref(v_chk_1928_);
lean_inc(v_00_u03c3_1919_);
v___x_1929_ = lean_apply_1(v_chk_1928_, v_00_u03c3_1919_);
v___x_1930_ = lean_unbox(v___x_1929_);
if (v___x_1930_ == 0)
{
lean_object* v___x_1931_; 
lean_dec_ref(v___y_1927_);
lean_dec_ref(v___y_1926_);
lean_dec(v_path_1920_);
lean_dec(v_00_u03c3_1919_);
lean_dec_ref(v_t_1915_);
v___x_1931_ = lean_box(0);
return v___x_1931_;
}
else
{
lean_object* v___x_1932_; 
lean_inc(v_path_1920_);
lean_inc_ref(v_t_1915_);
v___x_1932_ = l_Kernel_getAt___redArg(v_t_1915_, v_path_1920_);
if (lean_obj_tag(v___x_1932_) == 0)
{
lean_dec_ref(v___y_1927_);
lean_dec_ref(v___y_1926_);
lean_dec(v_path_1920_);
lean_dec(v_00_u03c3_1919_);
lean_dec_ref(v_t_1915_);
return v___x_1932_;
}
else
{
lean_object* v_val_1933_; lean_object* v___x_1934_; lean_object* v___x_1935_; uint8_t v___x_1936_; 
v_val_1933_ = lean_ctor_get(v___x_1932_, 0);
lean_inc(v_val_1933_);
lean_dec_ref_known(v___x_1932_, 1);
v___x_1934_ = lean_alloc_closure((void*)(l_Kernel_sub___boxed), 3, 2);
lean_closure_set(v___x_1934_, 0, lean_box(0));
lean_closure_set(v___x_1934_, 1, v_00_u03c3_1919_);
lean_inc_ref(v___x_1934_);
v___x_1935_ = l_Kernel_subst___redArg(v___x_1934_, v___y_1926_);
v___x_1936_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1(v_val_1933_, v___x_1935_);
if (v___x_1936_ == 0)
{
lean_object* v___x_1937_; 
lean_dec_ref(v___x_1934_);
lean_dec_ref(v___y_1927_);
lean_dec(v_path_1920_);
lean_dec_ref(v_t_1915_);
v___x_1937_ = lean_box(0);
return v___x_1937_;
}
else
{
lean_object* v___x_1938_; lean_object* v___x_1939_; 
v___x_1938_ = l_Kernel_subst___redArg(v___x_1934_, v___y_1927_);
v___x_1939_ = l_Kernel_replaceAt___redArg(v_t_1915_, v_path_1920_, v___x_1938_);
return v___x_1939_;
}
}
}
}
v___jp_1940_:
{
if (v_fwd_1918_ == 0)
{
lean_object* v_lhs_1942_; 
v_lhs_1942_ = lean_ctor_get(v___x_1924_, 0);
lean_inc_ref(v_lhs_1942_);
v___y_1926_ = v___y_1941_;
v___y_1927_ = v_lhs_1942_;
goto v___jp_1925_;
}
else
{
lean_object* v_rhs_1943_; 
v_rhs_1943_ = lean_ctor_get(v___x_1924_, 1);
lean_inc_ref(v_rhs_1943_);
v___y_1926_ = v___y_1941_;
v___y_1927_ = v_rhs_1943_;
goto v___jp_1925_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___redArg___boxed(lean_object* v_R_1946_, lean_object* v_t_1947_, lean_object* v_st_1948_){
_start:
{
lean_object* v_res_1949_; 
v_res_1949_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___redArg(v_R_1946_, v_t_1947_, v_st_1948_);
lean_dec_ref(v_R_1946_);
return v_res_1949_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___redArg(lean_object* v_Th_1950_, lean_object* v_R_1951_, lean_object* v_x_1952_, lean_object* v_x_1953_){
_start:
{
if (lean_obj_tag(v_x_1953_) == 0)
{
lean_object* v___x_1954_; 
v___x_1954_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_1954_, 0, v_x_1952_);
return v___x_1954_;
}
else
{
lean_object* v_head_1955_; lean_object* v_tail_1956_; lean_object* v___x_1957_; 
v_head_1955_ = lean_ctor_get(v_x_1953_, 0);
lean_inc(v_head_1955_);
v_tail_1956_ = lean_ctor_get(v_x_1953_, 1);
lean_inc(v_tail_1956_);
lean_dec_ref_known(v_x_1953_, 2);
v___x_1957_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___redArg(v_R_1951_, v_x_1952_, v_head_1955_);
if (lean_obj_tag(v___x_1957_) == 0)
{
lean_dec(v_tail_1956_);
return v___x_1957_;
}
else
{
lean_object* v_val_1958_; 
v_val_1958_ = lean_ctor_get(v___x_1957_, 0);
lean_inc(v_val_1958_);
lean_dec_ref_known(v___x_1957_, 1);
v_x_1952_ = v_val_1958_;
v_x_1953_ = v_tail_1956_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___redArg___boxed(lean_object* v_Th_1960_, lean_object* v_R_1961_, lean_object* v_x_1962_, lean_object* v_x_1963_){
_start:
{
lean_object* v_res_1964_; 
v_res_1964_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___redArg(v_Th_1960_, v_R_1961_, v_x_1962_, v_x_1963_);
lean_dec_ref(v_R_1961_);
lean_dec(v_Th_1960_);
return v_res_1964_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Lst_check_spec__0___redArg(lean_object* v_Th_1965_, lean_object* v_R_1966_, lean_object* v_t1_1967_, lean_object* v_t2_1968_, lean_object* v_sts_1969_){
_start:
{
lean_object* v___x_1970_; 
v___x_1970_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___redArg(v_Th_1965_, v_R_1966_, v_t1_1967_, v_sts_1969_);
if (lean_obj_tag(v___x_1970_) == 0)
{
uint8_t v___x_1971_; 
lean_dec_ref(v_t2_1968_);
v___x_1971_ = 0;
return v___x_1971_;
}
else
{
lean_object* v_val_1972_; uint8_t v___x_1973_; 
v_val_1972_ = lean_ctor_get(v___x_1970_, 0);
lean_inc(v_val_1972_);
lean_dec_ref_known(v___x_1970_, 1);
v___x_1973_ = l_Kernel_beq___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__1(v_val_1972_, v_t2_1968_);
return v___x_1973_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Lst_check_spec__0___redArg___boxed(lean_object* v_Th_1974_, lean_object* v_R_1975_, lean_object* v_t1_1976_, lean_object* v_t2_1977_, lean_object* v_sts_1978_){
_start:
{
uint8_t v_res_1979_; lean_object* v_r_1980_; 
v_res_1979_ = l_Kernel_checkEq___at___00Lst_check_spec__0___redArg(v_Th_1974_, v_R_1975_, v_t1_1976_, v_t2_1977_, v_sts_1978_);
lean_dec_ref(v_R_1975_);
lean_dec(v_Th_1974_);
v_r_1980_ = lean_box(v_res_1979_);
return v_r_1980_;
}
}
LEAN_EXPORT uint8_t l_Lst_check(lean_object* v_tbl_1981_, lean_object* v_t1_1982_, lean_object* v_t2_1983_, lean_object* v_sts_1984_){
_start:
{
lean_object* v___x_1985_; lean_object* v___x_1986_; uint8_t v___x_1987_; 
v___x_1985_ = lean_alloc_closure((void*)(l_Lst_I), 3, 1);
lean_closure_set(v___x_1985_, 0, v_tbl_1981_);
v___x_1986_ = lean_obj_once(&l_Lst_rules___closed__0, &l_Lst_rules___closed__0_once, _init_l_Lst_rules___closed__0);
v___x_1987_ = l_Kernel_checkEq___at___00Lst_check_spec__0___redArg(v___x_1985_, v___x_1986_, v_t1_1982_, v_t2_1983_, v_sts_1984_);
lean_dec_ref(v___x_1985_);
return v___x_1987_;
}
}
LEAN_EXPORT lean_object* l_Lst_check___boxed(lean_object* v_tbl_1988_, lean_object* v_t1_1989_, lean_object* v_t2_1990_, lean_object* v_sts_1991_){
_start:
{
uint8_t v_res_1992_; lean_object* v_r_1993_; 
v_res_1992_ = l_Lst_check(v_tbl_1988_, v_t1_1989_, v_t2_1990_, v_sts_1991_);
v_r_1993_ = lean_box(v_res_1992_);
return v_r_1993_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___at___00Lst_check_spec__0(lean_object* v_V_1994_, lean_object* v_Th_1995_, lean_object* v_R_1996_, lean_object* v_t1_1997_, lean_object* v_t2_1998_, lean_object* v_sts_1999_){
_start:
{
uint8_t v___x_2000_; 
v___x_2000_ = l_Kernel_checkEq___at___00Lst_check_spec__0___redArg(v_Th_1995_, v_R_1996_, v_t1_1997_, v_t2_1998_, v_sts_1999_);
return v___x_2000_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___at___00Lst_check_spec__0___boxed(lean_object* v_V_2001_, lean_object* v_Th_2002_, lean_object* v_R_2003_, lean_object* v_t1_2004_, lean_object* v_t2_2005_, lean_object* v_sts_2006_){
_start:
{
uint8_t v_res_2007_; lean_object* v_r_2008_; 
v_res_2007_ = l_Kernel_checkEq___at___00Lst_check_spec__0(v_V_2001_, v_Th_2002_, v_R_2003_, v_t1_2004_, v_t2_2005_, v_sts_2006_);
lean_dec_ref(v_R_2003_);
lean_dec(v_Th_2002_);
v_r_2008_ = lean_box(v_res_2007_);
return v_r_2008_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0(lean_object* v_V_2009_, lean_object* v_Th_2010_, lean_object* v_R_2011_, lean_object* v_x_2012_, lean_object* v_x_2013_){
_start:
{
lean_object* v___x_2014_; 
v___x_2014_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___redArg(v_Th_2010_, v_R_2011_, v_x_2012_, v_x_2013_);
return v___x_2014_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0___boxed(lean_object* v_V_2015_, lean_object* v_Th_2016_, lean_object* v_R_2017_, lean_object* v_x_2018_, lean_object* v_x_2019_){
_start:
{
lean_object* v_res_2020_; 
v_res_2020_ = l_Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0(v_V_2015_, v_Th_2016_, v_R_2017_, v_x_2018_, v_x_2019_);
lean_dec_ref(v_R_2017_);
lean_dec(v_Th_2016_);
return v_res_2020_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1(lean_object* v_V_2021_, lean_object* v_Th_2022_, lean_object* v_R_2023_, lean_object* v_t_2024_, lean_object* v_st_2025_){
_start:
{
lean_object* v___x_2026_; 
v___x_2026_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___redArg(v_R_2023_, v_t_2024_, v_st_2025_);
return v___x_2026_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1___boxed(lean_object* v_V_2027_, lean_object* v_Th_2028_, lean_object* v_R_2029_, lean_object* v_t_2030_, lean_object* v_st_2031_){
_start:
{
lean_object* v_res_2032_; 
v_res_2032_ = l_Kernel_checkStep___at___00Kernel_checkTrace___at___00Kernel_checkEq___at___00Lst_check_spec__0_spec__0_spec__1(v_V_2027_, v_Th_2028_, v_R_2029_, v_t_2030_, v_st_2031_);
lean_dec_ref(v_R_2029_);
lean_dec(v_Th_2028_);
return v_res_2032_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Kernel(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Lst(uint8_t builtin) {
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
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
