// Lean compiler output
// Module: DPlanIdx
// Imports: public import Init public meta import Init public import DPlan3 public import Std.Data.HashSet public import Std.Data.HashMap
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
lean_object* lean_mk_array(lean_object*, lean_object*);
lean_object* lean_array_mk(lean_object*);
lean_object* lean_array_get_size(lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
size_t lean_usize_of_nat(lean_object*);
uint8_t lean_usize_dec_eq(size_t, size_t);
size_t lean_usize_sub(size_t, size_t);
lean_object* lean_array_uget_borrowed(lean_object*, size_t);
uint64_t lean_uint64_of_nat(lean_object*);
uint64_t lean_uint64_shift_right(uint64_t, uint64_t);
uint64_t lean_uint64_xor(uint64_t, uint64_t);
size_t lean_uint64_to_usize(uint64_t);
size_t lean_usize_land(size_t, size_t);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* lean_array_uset(lean_object*, size_t, lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
lean_object* lean_nat_div(lean_object*, lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
lean_object* lean_array_propagate_mark(lean_object*, lean_object*);
lean_object* lean_array_fget(lean_object*, lean_object*);
lean_object* lean_array_fset(lean_object*, lean_object*, lean_object*);
lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
lean_object* lean_mk_empty_array_with_capacity(lean_object*);
lean_object* lean_array_to_list(lean_object*);
lean_object* lean_array_push(lean_object*, lean_object*);
lean_object* l_TmLang_vars___redArg(lean_object*);
uint8_t l_List_any___at___00DPlan3_sumW_spec__0(lean_object*, lean_object*);
lean_object* l_DPlan3_id0___redArg();
lean_object* l_UInt64_ofNat___boxed(lean_object*);
lean_object* l_Bridge3_certFor___redArg(lean_object*, lean_object*);
uint8_t l_Bridge3_Calc_check___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_instDecidableEqNat___boxed(lean_object*, lean_object*);
lean_object* l_instBEqOfDecidableEq___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*);
lean_object* l_Id_instMonad___lam__6(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Id_instMonad___lam__5___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Id_instMonad___lam__4___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Id_instMonad___lam__3(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Id_instMonad___lam__2___boxed(lean_object*, lean_object*);
lean_object* l_Id_instMonad___lam__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Id_instMonad___lam__0(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_List_instForIn_x27InferInstanceMembershipOfMonad___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_instForInOfForIn_x27___redArg___lam__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t l_List_all___redArg(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_foldlM___at___00__private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2_spec__4___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_replace___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__2___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___redArg(lean_object*, size_t, size_t, lean_object*);
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_foldrTR___at___00DPlan3_mkDefs_spec__1___redArg(lean_object*, lean_object*);
static lean_once_cell_t l_DPlan3_mkDefs___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_mkDefs___redArg___closed__0;
static lean_once_cell_t l_DPlan3_mkDefs___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_mkDefs___redArg___closed__1;
LEAN_EXPORT lean_object* l_DPlan3_mkDefs___redArg(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_mkDefs(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_foldrTR___at___00DPlan3_mkDefs_spec__1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_replace___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__2(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4(lean_object*, lean_object*, size_t, size_t, lean_object*);
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_foldlM___at___00__private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2_spec__4(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkDefs_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkDefs_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_defOf_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_defOf_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insertIfNew___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__0___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___redArg___boxed(lean_object*, lean_object*);
static const lean_array_object l_DPlan3_mkFrames___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_array_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 246}, .m_size = 0, .m_capacity = 0, .m_data = {}};
static const lean_object* l_DPlan3_mkFrames___redArg___closed__0 = (const lean_object*)&l_DPlan3_mkFrames___redArg___closed__0_value;
LEAN_EXPORT lean_object* l_DPlan3_mkFrames___redArg(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_mkFrames___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_mkFrames(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_mkFrames___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insertIfNew___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_stableFast_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_stableFast_spec__1___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_stableFast(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_stableFast___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkFrames_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkFrames_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_stableIn_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_stableIn_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__List_foldl__filterMap_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__List_foldl__filterMap_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg___lam__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_sumWF___redArg___lam__1(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg___lam__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumWF(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumWF_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumWF_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumW_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumW_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_DPlan3_sumSeqF___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_sumSeqF___redArg___closed__0;
LEAN_EXPORT lean_object* l_DPlan3_sumSeqF___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_sumSeqF(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_frameWithinF_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_frameWithinF_spec__0___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_frameWithinF___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_frameWithinF___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_frameWithinF(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_frameWithinF___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithinF_spec__1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithinF_spec__1___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Id_instMonad___lam__0, .m_arity = 4, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__1 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__1_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Id_instMonad___lam__1___boxed, .m_arity = 4, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__2 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__2_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Id_instMonad___lam__2___boxed, .m_arity = 2, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__3 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__3_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Id_instMonad___lam__3, .m_arity = 4, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__4 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__4_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Id_instMonad___lam__4___boxed, .m_arity = 4, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__5 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__5_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Id_instMonad___lam__5___boxed, .m_arity = 4, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__6 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__6_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__7_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Id_instMonad___lam__6, .m_arity = 4, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__7 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__7_value;
static const lean_ctor_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__8_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__1_value),((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__2_value)}};
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__8 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__8_value;
static const lean_ctor_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__9_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*5 + 0, .m_other = 5, .m_tag = 0}, .m_objs = {((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__8_value),((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__3_value),((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__4_value),((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__5_value),((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__6_value)}};
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__9 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__9_value;
static const lean_ctor_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__10_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__9_value),((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__7_value)}};
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__10 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__10_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__11_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_List_instForIn_x27InferInstanceMembershipOfMonad___redArg___lam__0___boxed, .m_arity = 5, .m_num_fixed = 1, .m_objs = {((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__10_value)} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__11 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__11_value;
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___lam__0___closed__12_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_instForInOfForIn_x27___redArg___lam__1, .m_arity = 5, .m_num_fixed = 1, .m_objs = {((lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__11_value)} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___closed__12 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__12_value;
LEAN_EXPORT uint8_t l_DPlan3_splitSeqFastD___redArg___lam__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_closure_object l_DPlan3_splitSeqFastD___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_UInt64_ofNat___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_DPlan3_splitSeqFastD___redArg___closed__0 = (const lean_object*)&l_DPlan3_splitSeqFastD___redArg___closed__0_value;
LEAN_EXPORT uint8_t l_DPlan3_splitSeqFastD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqFastD___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitSeqFastD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitSeqFastD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqFastD_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqFastD_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqD_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqD_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitIteFastD___redArg___lam__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteFastD___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitIteFastD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteFastD___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_splitIteFastD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_splitIteFastD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg(lean_object* v_a_1_, lean_object* v_x_2_){
_start:
{
if (lean_obj_tag(v_x_2_) == 0)
{
uint8_t v___x_3_; 
v___x_3_ = 0;
return v___x_3_;
}
else
{
lean_object* v_key_4_; lean_object* v_tail_5_; uint8_t v___x_6_; 
v_key_4_ = lean_ctor_get(v_x_2_, 0);
v_tail_5_ = lean_ctor_get(v_x_2_, 2);
v___x_6_ = lean_nat_dec_eq(v_key_4_, v_a_1_);
if (v___x_6_ == 0)
{
v_x_2_ = v_tail_5_;
goto _start;
}
else
{
return v___x_6_;
}
}
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg___boxed(lean_object* v_a_8_, lean_object* v_x_9_){
_start:
{
uint8_t v_res_10_; lean_object* v_r_11_; 
v_res_10_ = l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg(v_a_8_, v_x_9_);
lean_dec(v_x_9_);
lean_dec(v_a_8_);
v_r_11_ = lean_box(v_res_10_);
return v_r_11_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_foldlM___at___00__private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2_spec__4___redArg(lean_object* v_x_12_, lean_object* v_x_13_){
_start:
{
if (lean_obj_tag(v_x_13_) == 0)
{
return v_x_12_;
}
else
{
lean_object* v_key_14_; lean_object* v_value_15_; lean_object* v_tail_16_; lean_object* v___x_18_; uint8_t v_isShared_19_; uint8_t v_isSharedCheck_39_; 
v_key_14_ = lean_ctor_get(v_x_13_, 0);
v_value_15_ = lean_ctor_get(v_x_13_, 1);
v_tail_16_ = lean_ctor_get(v_x_13_, 2);
v_isSharedCheck_39_ = !lean_is_exclusive(v_x_13_);
if (v_isSharedCheck_39_ == 0)
{
v___x_18_ = v_x_13_;
v_isShared_19_ = v_isSharedCheck_39_;
goto v_resetjp_17_;
}
else
{
lean_inc(v_tail_16_);
lean_inc(v_value_15_);
lean_inc(v_key_14_);
lean_dec(v_x_13_);
v___x_18_ = lean_box(0);
v_isShared_19_ = v_isSharedCheck_39_;
goto v_resetjp_17_;
}
v_resetjp_17_:
{
lean_object* v___x_20_; uint64_t v___x_21_; uint64_t v___x_22_; uint64_t v___x_23_; uint64_t v_fold_24_; uint64_t v___x_25_; uint64_t v___x_26_; uint64_t v___x_27_; size_t v___x_28_; size_t v___x_29_; size_t v___x_30_; size_t v___x_31_; size_t v___x_32_; lean_object* v___x_33_; lean_object* v___x_35_; 
v___x_20_ = lean_array_get_size(v_x_12_);
v___x_21_ = lean_uint64_of_nat(v_key_14_);
v___x_22_ = 32ULL;
v___x_23_ = lean_uint64_shift_right(v___x_21_, v___x_22_);
v_fold_24_ = lean_uint64_xor(v___x_21_, v___x_23_);
v___x_25_ = 16ULL;
v___x_26_ = lean_uint64_shift_right(v_fold_24_, v___x_25_);
v___x_27_ = lean_uint64_xor(v_fold_24_, v___x_26_);
v___x_28_ = lean_uint64_to_usize(v___x_27_);
v___x_29_ = lean_usize_of_nat(v___x_20_);
v___x_30_ = ((size_t)1ULL);
v___x_31_ = lean_usize_sub(v___x_29_, v___x_30_);
v___x_32_ = lean_usize_land(v___x_28_, v___x_31_);
v___x_33_ = lean_array_uget_borrowed(v_x_12_, v___x_32_);
lean_inc(v___x_33_);
if (v_isShared_19_ == 0)
{
lean_ctor_set(v___x_18_, 2, v___x_33_);
v___x_35_ = v___x_18_;
goto v_reusejp_34_;
}
else
{
lean_object* v_reuseFailAlloc_38_; 
v_reuseFailAlloc_38_ = lean_alloc_ctor(1, 3, 0);
lean_ctor_set(v_reuseFailAlloc_38_, 0, v_key_14_);
lean_ctor_set(v_reuseFailAlloc_38_, 1, v_value_15_);
lean_ctor_set(v_reuseFailAlloc_38_, 2, v___x_33_);
v___x_35_ = v_reuseFailAlloc_38_;
goto v_reusejp_34_;
}
v_reusejp_34_:
{
lean_object* v___x_36_; 
v___x_36_ = lean_array_uset(v_x_12_, v___x_32_, v___x_35_);
v_x_12_ = v___x_36_;
v_x_13_ = v_tail_16_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2___redArg(lean_object* v_i_40_, lean_object* v_source_41_, lean_object* v_target_42_){
_start:
{
lean_object* v___x_43_; uint8_t v___x_44_; 
v___x_43_ = lean_array_get_size(v_source_41_);
v___x_44_ = lean_nat_dec_lt(v_i_40_, v___x_43_);
if (v___x_44_ == 0)
{
lean_dec_ref(v_source_41_);
lean_dec(v_i_40_);
return v_target_42_;
}
else
{
lean_object* v_es_45_; lean_object* v___x_46_; lean_object* v_source_47_; lean_object* v_target_48_; lean_object* v___x_49_; lean_object* v___x_50_; 
v_es_45_ = lean_array_fget(v_source_41_, v_i_40_);
v___x_46_ = lean_box(0);
v_source_47_ = lean_array_fset(v_source_41_, v_i_40_, v___x_46_);
v_target_48_ = l_Std_DHashMap_Internal_AssocList_foldlM___at___00__private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2_spec__4___redArg(v_target_42_, v_es_45_);
v___x_49_ = lean_unsigned_to_nat(1u);
v___x_50_ = lean_nat_add(v_i_40_, v___x_49_);
lean_dec(v_i_40_);
v_i_40_ = v___x_50_;
v_source_41_ = v_source_47_;
v_target_42_ = v_target_48_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1___redArg(lean_object* v_data_52_){
_start:
{
lean_object* v___x_53_; lean_object* v___x_54_; lean_object* v_nbuckets_55_; lean_object* v___x_56_; lean_object* v___x_57_; lean_object* v___x_58_; lean_object* v___x_59_; lean_object* v___x_60_; 
v___x_53_ = lean_array_get_size(v_data_52_);
v___x_54_ = lean_unsigned_to_nat(2u);
v_nbuckets_55_ = lean_nat_mul(v___x_53_, v___x_54_);
v___x_56_ = lean_unsigned_to_nat(0u);
v___x_57_ = lean_box(0);
v___x_58_ = lean_mk_array(v_nbuckets_55_, v___x_57_);
v___x_59_ = lean_array_propagate_mark(v_data_52_, v___x_58_);
v___x_60_ = l___private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2___redArg(v___x_56_, v_data_52_, v___x_59_);
return v___x_60_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_replace___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__2___redArg(lean_object* v_a_61_, lean_object* v_b_62_, lean_object* v_x_63_){
_start:
{
if (lean_obj_tag(v_x_63_) == 0)
{
lean_dec(v_b_62_);
lean_dec(v_a_61_);
return v_x_63_;
}
else
{
lean_object* v_key_64_; lean_object* v_value_65_; lean_object* v_tail_66_; lean_object* v___x_68_; uint8_t v_isShared_69_; uint8_t v_isSharedCheck_78_; 
v_key_64_ = lean_ctor_get(v_x_63_, 0);
v_value_65_ = lean_ctor_get(v_x_63_, 1);
v_tail_66_ = lean_ctor_get(v_x_63_, 2);
v_isSharedCheck_78_ = !lean_is_exclusive(v_x_63_);
if (v_isSharedCheck_78_ == 0)
{
v___x_68_ = v_x_63_;
v_isShared_69_ = v_isSharedCheck_78_;
goto v_resetjp_67_;
}
else
{
lean_inc(v_tail_66_);
lean_inc(v_value_65_);
lean_inc(v_key_64_);
lean_dec(v_x_63_);
v___x_68_ = lean_box(0);
v_isShared_69_ = v_isSharedCheck_78_;
goto v_resetjp_67_;
}
v_resetjp_67_:
{
uint8_t v___x_70_; 
v___x_70_ = lean_nat_dec_eq(v_key_64_, v_a_61_);
if (v___x_70_ == 0)
{
lean_object* v___x_71_; lean_object* v___x_73_; 
v___x_71_ = l_Std_DHashMap_Internal_AssocList_replace___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__2___redArg(v_a_61_, v_b_62_, v_tail_66_);
if (v_isShared_69_ == 0)
{
lean_ctor_set(v___x_68_, 2, v___x_71_);
v___x_73_ = v___x_68_;
goto v_reusejp_72_;
}
else
{
lean_object* v_reuseFailAlloc_74_; 
v_reuseFailAlloc_74_ = lean_alloc_ctor(1, 3, 0);
lean_ctor_set(v_reuseFailAlloc_74_, 0, v_key_64_);
lean_ctor_set(v_reuseFailAlloc_74_, 1, v_value_65_);
lean_ctor_set(v_reuseFailAlloc_74_, 2, v___x_71_);
v___x_73_ = v_reuseFailAlloc_74_;
goto v_reusejp_72_;
}
v_reusejp_72_:
{
return v___x_73_;
}
}
else
{
lean_object* v___x_76_; 
lean_dec(v_value_65_);
lean_dec(v_key_64_);
if (v_isShared_69_ == 0)
{
lean_ctor_set(v___x_68_, 1, v_b_62_);
lean_ctor_set(v___x_68_, 0, v_a_61_);
v___x_76_ = v___x_68_;
goto v_reusejp_75_;
}
else
{
lean_object* v_reuseFailAlloc_77_; 
v_reuseFailAlloc_77_ = lean_alloc_ctor(1, 3, 0);
lean_ctor_set(v_reuseFailAlloc_77_, 0, v_a_61_);
lean_ctor_set(v_reuseFailAlloc_77_, 1, v_b_62_);
lean_ctor_set(v_reuseFailAlloc_77_, 2, v_tail_66_);
v___x_76_ = v_reuseFailAlloc_77_;
goto v_reusejp_75_;
}
v_reusejp_75_:
{
return v___x_76_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0___redArg(lean_object* v_m_79_, lean_object* v_a_80_, lean_object* v_b_81_){
_start:
{
lean_object* v_size_82_; lean_object* v_buckets_83_; lean_object* v___x_85_; uint8_t v_isShared_86_; uint8_t v_isSharedCheck_126_; 
v_size_82_ = lean_ctor_get(v_m_79_, 0);
v_buckets_83_ = lean_ctor_get(v_m_79_, 1);
v_isSharedCheck_126_ = !lean_is_exclusive(v_m_79_);
if (v_isSharedCheck_126_ == 0)
{
v___x_85_ = v_m_79_;
v_isShared_86_ = v_isSharedCheck_126_;
goto v_resetjp_84_;
}
else
{
lean_inc(v_buckets_83_);
lean_inc(v_size_82_);
lean_dec(v_m_79_);
v___x_85_ = lean_box(0);
v_isShared_86_ = v_isSharedCheck_126_;
goto v_resetjp_84_;
}
v_resetjp_84_:
{
lean_object* v___x_87_; uint64_t v___x_88_; uint64_t v___x_89_; uint64_t v___x_90_; uint64_t v_fold_91_; uint64_t v___x_92_; uint64_t v___x_93_; uint64_t v___x_94_; size_t v___x_95_; size_t v___x_96_; size_t v___x_97_; size_t v___x_98_; size_t v___x_99_; lean_object* v_bkt_100_; uint8_t v___x_101_; 
v___x_87_ = lean_array_get_size(v_buckets_83_);
v___x_88_ = lean_uint64_of_nat(v_a_80_);
v___x_89_ = 32ULL;
v___x_90_ = lean_uint64_shift_right(v___x_88_, v___x_89_);
v_fold_91_ = lean_uint64_xor(v___x_88_, v___x_90_);
v___x_92_ = 16ULL;
v___x_93_ = lean_uint64_shift_right(v_fold_91_, v___x_92_);
v___x_94_ = lean_uint64_xor(v_fold_91_, v___x_93_);
v___x_95_ = lean_uint64_to_usize(v___x_94_);
v___x_96_ = lean_usize_of_nat(v___x_87_);
v___x_97_ = ((size_t)1ULL);
v___x_98_ = lean_usize_sub(v___x_96_, v___x_97_);
v___x_99_ = lean_usize_land(v___x_95_, v___x_98_);
v_bkt_100_ = lean_array_uget_borrowed(v_buckets_83_, v___x_99_);
v___x_101_ = l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg(v_a_80_, v_bkt_100_);
if (v___x_101_ == 0)
{
lean_object* v___x_102_; lean_object* v_size_x27_103_; lean_object* v___x_104_; lean_object* v_buckets_x27_105_; lean_object* v___x_106_; lean_object* v___x_107_; lean_object* v___x_108_; lean_object* v___x_109_; lean_object* v___x_110_; uint8_t v___x_111_; 
v___x_102_ = lean_unsigned_to_nat(1u);
v_size_x27_103_ = lean_nat_add(v_size_82_, v___x_102_);
lean_dec(v_size_82_);
lean_inc(v_bkt_100_);
v___x_104_ = lean_alloc_ctor(1, 3, 0);
lean_ctor_set(v___x_104_, 0, v_a_80_);
lean_ctor_set(v___x_104_, 1, v_b_81_);
lean_ctor_set(v___x_104_, 2, v_bkt_100_);
v_buckets_x27_105_ = lean_array_uset(v_buckets_83_, v___x_99_, v___x_104_);
v___x_106_ = lean_unsigned_to_nat(4u);
v___x_107_ = lean_nat_mul(v_size_x27_103_, v___x_106_);
v___x_108_ = lean_unsigned_to_nat(3u);
v___x_109_ = lean_nat_div(v___x_107_, v___x_108_);
lean_dec(v___x_107_);
v___x_110_ = lean_array_get_size(v_buckets_x27_105_);
v___x_111_ = lean_nat_dec_le(v___x_109_, v___x_110_);
lean_dec(v___x_109_);
if (v___x_111_ == 0)
{
lean_object* v_val_112_; lean_object* v___x_114_; 
v_val_112_ = l_Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1___redArg(v_buckets_x27_105_);
if (v_isShared_86_ == 0)
{
lean_ctor_set(v___x_85_, 1, v_val_112_);
lean_ctor_set(v___x_85_, 0, v_size_x27_103_);
v___x_114_ = v___x_85_;
goto v_reusejp_113_;
}
else
{
lean_object* v_reuseFailAlloc_115_; 
v_reuseFailAlloc_115_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_115_, 0, v_size_x27_103_);
lean_ctor_set(v_reuseFailAlloc_115_, 1, v_val_112_);
v___x_114_ = v_reuseFailAlloc_115_;
goto v_reusejp_113_;
}
v_reusejp_113_:
{
return v___x_114_;
}
}
else
{
lean_object* v___x_117_; 
if (v_isShared_86_ == 0)
{
lean_ctor_set(v___x_85_, 1, v_buckets_x27_105_);
lean_ctor_set(v___x_85_, 0, v_size_x27_103_);
v___x_117_ = v___x_85_;
goto v_reusejp_116_;
}
else
{
lean_object* v_reuseFailAlloc_118_; 
v_reuseFailAlloc_118_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_118_, 0, v_size_x27_103_);
lean_ctor_set(v_reuseFailAlloc_118_, 1, v_buckets_x27_105_);
v___x_117_ = v_reuseFailAlloc_118_;
goto v_reusejp_116_;
}
v_reusejp_116_:
{
return v___x_117_;
}
}
}
else
{
lean_object* v___x_119_; lean_object* v_buckets_x27_120_; lean_object* v___x_121_; lean_object* v___x_122_; lean_object* v___x_124_; 
lean_inc(v_bkt_100_);
v___x_119_ = lean_box(0);
v_buckets_x27_120_ = lean_array_uset(v_buckets_83_, v___x_99_, v___x_119_);
v___x_121_ = l_Std_DHashMap_Internal_AssocList_replace___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__2___redArg(v_a_80_, v_b_81_, v_bkt_100_);
v___x_122_ = lean_array_uset(v_buckets_x27_120_, v___x_99_, v___x_121_);
if (v_isShared_86_ == 0)
{
lean_ctor_set(v___x_85_, 1, v___x_122_);
v___x_124_ = v___x_85_;
goto v_reusejp_123_;
}
else
{
lean_object* v_reuseFailAlloc_125_; 
v_reuseFailAlloc_125_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_125_, 0, v_size_82_);
lean_ctor_set(v_reuseFailAlloc_125_, 1, v___x_122_);
v___x_124_ = v_reuseFailAlloc_125_;
goto v_reusejp_123_;
}
v_reusejp_123_:
{
return v___x_124_;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___redArg(lean_object* v_as_127_, size_t v_i_128_, size_t v_stop_129_, lean_object* v_b_130_){
_start:
{
uint8_t v___x_131_; 
v___x_131_ = lean_usize_dec_eq(v_i_128_, v_stop_129_);
if (v___x_131_ == 0)
{
size_t v___x_132_; size_t v___x_133_; lean_object* v___x_134_; 
v___x_132_ = ((size_t)1ULL);
v___x_133_ = lean_usize_sub(v_i_128_, v___x_132_);
v___x_134_ = lean_array_uget_borrowed(v_as_127_, v___x_133_);
if (lean_obj_tag(v___x_134_) == 0)
{
lean_object* v_a_135_; lean_object* v_a_136_; lean_object* v___x_137_; 
v_a_135_ = lean_ctor_get(v___x_134_, 0);
v_a_136_ = lean_ctor_get(v___x_134_, 1);
lean_inc_ref(v_a_136_);
lean_inc(v_a_135_);
v___x_137_ = l_Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0___redArg(v_b_130_, v_a_135_, v_a_136_);
v_i_128_ = v___x_133_;
v_b_130_ = v___x_137_;
goto _start;
}
else
{
v_i_128_ = v___x_133_;
goto _start;
}
}
else
{
return v_b_130_;
}
}
}
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___redArg___boxed(lean_object* v_as_140_, lean_object* v_i_141_, lean_object* v_stop_142_, lean_object* v_b_143_){
_start:
{
size_t v_i_boxed_144_; size_t v_stop_boxed_145_; lean_object* v_res_146_; 
v_i_boxed_144_ = lean_unbox_usize(v_i_141_);
lean_dec(v_i_141_);
v_stop_boxed_145_ = lean_unbox_usize(v_stop_142_);
lean_dec(v_stop_142_);
v_res_146_ = l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___redArg(v_as_140_, v_i_boxed_144_, v_stop_boxed_145_, v_b_143_);
lean_dec_ref(v_as_140_);
return v_res_146_;
}
}
LEAN_EXPORT lean_object* l_List_foldrTR___at___00DPlan3_mkDefs_spec__1___redArg(lean_object* v_init_147_, lean_object* v_l_148_){
_start:
{
lean_object* v___x_149_; lean_object* v___x_150_; lean_object* v___x_151_; uint8_t v___x_152_; 
v___x_149_ = lean_array_mk(v_l_148_);
v___x_150_ = lean_array_get_size(v___x_149_);
v___x_151_ = lean_unsigned_to_nat(0u);
v___x_152_ = lean_nat_dec_lt(v___x_151_, v___x_150_);
if (v___x_152_ == 0)
{
lean_dec_ref(v___x_149_);
return v_init_147_;
}
else
{
size_t v___x_153_; size_t v___x_154_; lean_object* v___x_155_; 
v___x_153_ = lean_usize_of_nat(v___x_150_);
v___x_154_ = ((size_t)0ULL);
v___x_155_ = l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___redArg(v___x_149_, v___x_153_, v___x_154_, v_init_147_);
lean_dec_ref(v___x_149_);
return v___x_155_;
}
}
}
static lean_object* _init_l_DPlan3_mkDefs___redArg___closed__0(void){
_start:
{
lean_object* v___x_156_; lean_object* v___x_157_; lean_object* v___x_158_; 
v___x_156_ = lean_box(0);
v___x_157_ = lean_unsigned_to_nat(16u);
v___x_158_ = lean_mk_array(v___x_157_, v___x_156_);
return v___x_158_;
}
}
static lean_object* _init_l_DPlan3_mkDefs___redArg___closed__1(void){
_start:
{
lean_object* v___x_159_; lean_object* v___x_160_; lean_object* v___x_161_; 
v___x_159_ = lean_obj_once(&l_DPlan3_mkDefs___redArg___closed__0, &l_DPlan3_mkDefs___redArg___closed__0_once, _init_l_DPlan3_mkDefs___redArg___closed__0);
v___x_160_ = lean_unsigned_to_nat(0u);
v___x_161_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_161_, 0, v___x_160_);
lean_ctor_set(v___x_161_, 1, v___x_159_);
return v___x_161_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_mkDefs___redArg(lean_object* v_w_162_){
_start:
{
lean_object* v___x_163_; lean_object* v___x_164_; 
v___x_163_ = lean_obj_once(&l_DPlan3_mkDefs___redArg___closed__1, &l_DPlan3_mkDefs___redArg___closed__1_once, _init_l_DPlan3_mkDefs___redArg___closed__1);
v___x_164_ = l_List_foldrTR___at___00DPlan3_mkDefs_spec__1___redArg(v___x_163_, v_w_162_);
return v___x_164_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_mkDefs(lean_object* v_Op_165_, lean_object* v_w_166_){
_start:
{
lean_object* v___x_167_; 
v___x_167_ = l_DPlan3_mkDefs___redArg(v_w_166_);
return v___x_167_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0(lean_object* v_00_u03b2_168_, lean_object* v_m_169_, lean_object* v_a_170_, lean_object* v_b_171_){
_start:
{
lean_object* v___x_172_; 
v___x_172_ = l_Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0___redArg(v_m_169_, v_a_170_, v_b_171_);
return v___x_172_;
}
}
LEAN_EXPORT lean_object* l_List_foldrTR___at___00DPlan3_mkDefs_spec__1(lean_object* v_Op_173_, lean_object* v_init_174_, lean_object* v_l_175_){
_start:
{
lean_object* v___x_176_; 
v___x_176_ = l_List_foldrTR___at___00DPlan3_mkDefs_spec__1___redArg(v_init_174_, v_l_175_);
return v___x_176_;
}
}
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0(lean_object* v_00_u03b2_177_, lean_object* v_a_178_, lean_object* v_x_179_){
_start:
{
uint8_t v___x_180_; 
v___x_180_ = l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg(v_a_178_, v_x_179_);
return v___x_180_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___boxed(lean_object* v_00_u03b2_181_, lean_object* v_a_182_, lean_object* v_x_183_){
_start:
{
uint8_t v_res_184_; lean_object* v_r_185_; 
v_res_184_ = l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0(v_00_u03b2_181_, v_a_182_, v_x_183_);
lean_dec(v_x_183_);
lean_dec(v_a_182_);
v_r_185_ = lean_box(v_res_184_);
return v_r_185_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1(lean_object* v_00_u03b2_186_, lean_object* v_data_187_){
_start:
{
lean_object* v___x_188_; 
v___x_188_ = l_Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1___redArg(v_data_187_);
return v___x_188_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_replace___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__2(lean_object* v_00_u03b2_189_, lean_object* v_a_190_, lean_object* v_b_191_, lean_object* v_x_192_){
_start:
{
lean_object* v___x_193_; 
v___x_193_ = l_Std_DHashMap_Internal_AssocList_replace___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__2___redArg(v_a_190_, v_b_191_, v_x_192_);
return v___x_193_;
}
}
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4(lean_object* v_Op_194_, lean_object* v_as_195_, size_t v_i_196_, size_t v_stop_197_, lean_object* v_b_198_){
_start:
{
lean_object* v___x_199_; 
v___x_199_ = l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___redArg(v_as_195_, v_i_196_, v_stop_197_, v_b_198_);
return v___x_199_;
}
}
LEAN_EXPORT lean_object* l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4___boxed(lean_object* v_Op_200_, lean_object* v_as_201_, lean_object* v_i_202_, lean_object* v_stop_203_, lean_object* v_b_204_){
_start:
{
size_t v_i_boxed_205_; size_t v_stop_boxed_206_; lean_object* v_res_207_; 
v_i_boxed_205_ = lean_unbox_usize(v_i_202_);
lean_dec(v_i_202_);
v_stop_boxed_206_ = lean_unbox_usize(v_stop_203_);
lean_dec(v_stop_203_);
v_res_207_ = l___private_Init_Data_Array_Basic_0__Array_foldrMUnsafe_fold___at___00List_foldrTR___at___00DPlan3_mkDefs_spec__1_spec__4(v_Op_200_, v_as_201_, v_i_boxed_205_, v_stop_boxed_206_, v_b_204_);
lean_dec_ref(v_as_201_);
return v_res_207_;
}
}
LEAN_EXPORT lean_object* l___private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2(lean_object* v_00_u03b2_208_, lean_object* v_i_209_, lean_object* v_source_210_, lean_object* v_target_211_){
_start:
{
lean_object* v___x_212_; 
v___x_212_ = l___private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2___redArg(v_i_209_, v_source_210_, v_target_211_);
return v___x_212_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_foldlM___at___00__private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2_spec__4(lean_object* v_00_u03b2_213_, lean_object* v_x_214_, lean_object* v_x_215_){
_start:
{
lean_object* v___x_216_; 
v___x_216_ = l_Std_DHashMap_Internal_AssocList_foldlM___at___00__private_Std_Data_DHashMap_Internal_Defs_0__Std_DHashMap_Internal_Raw_u2080_expand_go___at___00Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1_spec__2_spec__4___redArg(v_x_214_, v_x_215_);
return v___x_216_;
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkDefs_match__1_splitter___redArg(lean_object* v_a_217_, lean_object* v_h__1_218_, lean_object* v_h__2_219_){
_start:
{
if (lean_obj_tag(v_a_217_) == 0)
{
lean_object* v_a_220_; lean_object* v_a_221_; lean_object* v___x_222_; 
lean_dec(v_h__2_219_);
v_a_220_ = lean_ctor_get(v_a_217_, 0);
lean_inc(v_a_220_);
v_a_221_ = lean_ctor_get(v_a_217_, 1);
lean_inc_ref(v_a_221_);
lean_dec_ref_known(v_a_217_, 2);
v___x_222_ = lean_apply_2(v_h__1_218_, v_a_220_, v_a_221_);
return v___x_222_;
}
else
{
lean_object* v___x_223_; 
lean_dec(v_h__1_218_);
v___x_223_ = lean_apply_2(v_h__2_219_, v_a_217_, lean_box(0));
return v___x_223_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkDefs_match__1_splitter(lean_object* v_Op_224_, lean_object* v_motive_225_, lean_object* v_a_226_, lean_object* v_h__1_227_, lean_object* v_h__2_228_){
_start:
{
if (lean_obj_tag(v_a_226_) == 0)
{
lean_object* v_a_229_; lean_object* v_a_230_; lean_object* v___x_231_; 
lean_dec(v_h__2_228_);
v_a_229_ = lean_ctor_get(v_a_226_, 0);
lean_inc(v_a_229_);
v_a_230_ = lean_ctor_get(v_a_226_, 1);
lean_inc_ref(v_a_230_);
lean_dec_ref_known(v_a_226_, 2);
v___x_231_ = lean_apply_2(v_h__1_227_, v_a_229_, v_a_230_);
return v___x_231_;
}
else
{
lean_object* v___x_232_; 
lean_dec(v_h__1_227_);
v___x_232_ = lean_apply_2(v_h__2_228_, v_a_226_, lean_box(0));
return v___x_232_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_defOf_match__1_splitter___redArg(lean_object* v_a_233_, lean_object* v_h__1_234_, lean_object* v_h__2_235_){
_start:
{
if (lean_obj_tag(v_a_233_) == 0)
{
lean_object* v_a_236_; lean_object* v_a_237_; lean_object* v___x_238_; 
lean_dec(v_h__2_235_);
v_a_236_ = lean_ctor_get(v_a_233_, 0);
lean_inc(v_a_236_);
v_a_237_ = lean_ctor_get(v_a_233_, 1);
lean_inc_ref(v_a_237_);
lean_dec_ref_known(v_a_233_, 2);
v___x_238_ = lean_apply_2(v_h__1_234_, v_a_236_, v_a_237_);
return v___x_238_;
}
else
{
lean_object* v___x_239_; 
lean_dec(v_h__1_234_);
v___x_239_ = lean_apply_2(v_h__2_235_, v_a_233_, lean_box(0));
return v___x_239_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_defOf_match__1_splitter(lean_object* v_Op_240_, lean_object* v_motive_241_, lean_object* v_a_242_, lean_object* v_h__1_243_, lean_object* v_h__2_244_){
_start:
{
if (lean_obj_tag(v_a_242_) == 0)
{
lean_object* v_a_245_; lean_object* v_a_246_; lean_object* v___x_247_; 
lean_dec(v_h__2_244_);
v_a_245_ = lean_ctor_get(v_a_242_, 0);
lean_inc(v_a_245_);
v_a_246_ = lean_ctor_get(v_a_242_, 1);
lean_inc_ref(v_a_246_);
lean_dec_ref_known(v_a_242_, 2);
v___x_247_ = lean_apply_2(v_h__1_243_, v_a_245_, v_a_246_);
return v___x_247_;
}
else
{
lean_object* v___x_248_; 
lean_dec(v_h__1_243_);
v___x_248_ = lean_apply_2(v_h__2_244_, v_a_242_, lean_box(0));
return v___x_248_;
}
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insertIfNew___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__0___redArg(lean_object* v_m_249_, lean_object* v_a_250_, lean_object* v_b_251_){
_start:
{
lean_object* v_size_252_; lean_object* v_buckets_253_; lean_object* v___x_254_; uint64_t v___x_255_; uint64_t v___x_256_; uint64_t v___x_257_; uint64_t v_fold_258_; uint64_t v___x_259_; uint64_t v___x_260_; uint64_t v___x_261_; size_t v___x_262_; size_t v___x_263_; size_t v___x_264_; size_t v___x_265_; size_t v___x_266_; lean_object* v_bkt_267_; uint8_t v___x_268_; 
v_size_252_ = lean_ctor_get(v_m_249_, 0);
v_buckets_253_ = lean_ctor_get(v_m_249_, 1);
v___x_254_ = lean_array_get_size(v_buckets_253_);
v___x_255_ = lean_uint64_of_nat(v_a_250_);
v___x_256_ = 32ULL;
v___x_257_ = lean_uint64_shift_right(v___x_255_, v___x_256_);
v_fold_258_ = lean_uint64_xor(v___x_255_, v___x_257_);
v___x_259_ = 16ULL;
v___x_260_ = lean_uint64_shift_right(v_fold_258_, v___x_259_);
v___x_261_ = lean_uint64_xor(v_fold_258_, v___x_260_);
v___x_262_ = lean_uint64_to_usize(v___x_261_);
v___x_263_ = lean_usize_of_nat(v___x_254_);
v___x_264_ = ((size_t)1ULL);
v___x_265_ = lean_usize_sub(v___x_263_, v___x_264_);
v___x_266_ = lean_usize_land(v___x_262_, v___x_265_);
v_bkt_267_ = lean_array_uget_borrowed(v_buckets_253_, v___x_266_);
v___x_268_ = l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg(v_a_250_, v_bkt_267_);
if (v___x_268_ == 0)
{
lean_object* v___x_270_; uint8_t v_isShared_271_; uint8_t v_isSharedCheck_289_; 
lean_inc_ref(v_buckets_253_);
lean_inc(v_size_252_);
v_isSharedCheck_289_ = !lean_is_exclusive(v_m_249_);
if (v_isSharedCheck_289_ == 0)
{
lean_object* v_unused_290_; lean_object* v_unused_291_; 
v_unused_290_ = lean_ctor_get(v_m_249_, 1);
lean_dec(v_unused_290_);
v_unused_291_ = lean_ctor_get(v_m_249_, 0);
lean_dec(v_unused_291_);
v___x_270_ = v_m_249_;
v_isShared_271_ = v_isSharedCheck_289_;
goto v_resetjp_269_;
}
else
{
lean_dec(v_m_249_);
v___x_270_ = lean_box(0);
v_isShared_271_ = v_isSharedCheck_289_;
goto v_resetjp_269_;
}
v_resetjp_269_:
{
lean_object* v___x_272_; lean_object* v_size_x27_273_; lean_object* v___x_274_; lean_object* v_buckets_x27_275_; lean_object* v___x_276_; lean_object* v___x_277_; lean_object* v___x_278_; lean_object* v___x_279_; lean_object* v___x_280_; uint8_t v___x_281_; 
v___x_272_ = lean_unsigned_to_nat(1u);
v_size_x27_273_ = lean_nat_add(v_size_252_, v___x_272_);
lean_dec(v_size_252_);
lean_inc(v_bkt_267_);
v___x_274_ = lean_alloc_ctor(1, 3, 0);
lean_ctor_set(v___x_274_, 0, v_a_250_);
lean_ctor_set(v___x_274_, 1, v_b_251_);
lean_ctor_set(v___x_274_, 2, v_bkt_267_);
v_buckets_x27_275_ = lean_array_uset(v_buckets_253_, v___x_266_, v___x_274_);
v___x_276_ = lean_unsigned_to_nat(4u);
v___x_277_ = lean_nat_mul(v_size_x27_273_, v___x_276_);
v___x_278_ = lean_unsigned_to_nat(3u);
v___x_279_ = lean_nat_div(v___x_277_, v___x_278_);
lean_dec(v___x_277_);
v___x_280_ = lean_array_get_size(v_buckets_x27_275_);
v___x_281_ = lean_nat_dec_le(v___x_279_, v___x_280_);
lean_dec(v___x_279_);
if (v___x_281_ == 0)
{
lean_object* v_val_282_; lean_object* v___x_284_; 
v_val_282_ = l_Std_DHashMap_Internal_Raw_u2080_expand___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__1___redArg(v_buckets_x27_275_);
if (v_isShared_271_ == 0)
{
lean_ctor_set(v___x_270_, 1, v_val_282_);
lean_ctor_set(v___x_270_, 0, v_size_x27_273_);
v___x_284_ = v___x_270_;
goto v_reusejp_283_;
}
else
{
lean_object* v_reuseFailAlloc_285_; 
v_reuseFailAlloc_285_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_285_, 0, v_size_x27_273_);
lean_ctor_set(v_reuseFailAlloc_285_, 1, v_val_282_);
v___x_284_ = v_reuseFailAlloc_285_;
goto v_reusejp_283_;
}
v_reusejp_283_:
{
return v___x_284_;
}
}
else
{
lean_object* v___x_287_; 
if (v_isShared_271_ == 0)
{
lean_ctor_set(v___x_270_, 1, v_buckets_x27_275_);
lean_ctor_set(v___x_270_, 0, v_size_x27_273_);
v___x_287_ = v___x_270_;
goto v_reusejp_286_;
}
else
{
lean_object* v_reuseFailAlloc_288_; 
v_reuseFailAlloc_288_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_288_, 0, v_size_x27_273_);
lean_ctor_set(v_reuseFailAlloc_288_, 1, v_buckets_x27_275_);
v___x_287_ = v_reuseFailAlloc_288_;
goto v_reusejp_286_;
}
v_reusejp_286_:
{
return v___x_287_;
}
}
}
}
else
{
lean_dec(v_b_251_);
lean_dec(v_a_250_);
return v_m_249_;
}
}
}
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(lean_object* v_as_x27_292_, lean_object* v_b_293_){
_start:
{
if (lean_obj_tag(v_as_x27_292_) == 0)
{
return v_b_293_;
}
else
{
lean_object* v_head_294_; lean_object* v_tail_295_; lean_object* v___x_296_; lean_object* v_r_297_; 
v_head_294_ = lean_ctor_get(v_as_x27_292_, 0);
v_tail_295_ = lean_ctor_get(v_as_x27_292_, 1);
v___x_296_ = lean_box(0);
lean_inc(v_head_294_);
v_r_297_ = l_Std_DHashMap_Internal_Raw_u2080_insertIfNew___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__0___redArg(v_b_293_, v_head_294_, v___x_296_);
v_as_x27_292_ = v_tail_295_;
v_b_293_ = v_r_297_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg___boxed(lean_object* v_as_x27_299_, lean_object* v_b_300_){
_start:
{
lean_object* v_res_301_; 
v_res_301_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(v_as_x27_299_, v_b_300_);
lean_dec(v_as_x27_299_);
return v_res_301_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0(lean_object* v_m_302_, lean_object* v_l_303_){
_start:
{
lean_object* v___x_304_; 
v___x_304_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(v_l_303_, v_m_302_);
return v___x_304_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0___boxed(lean_object* v_m_305_, lean_object* v_l_306_){
_start:
{
lean_object* v_res_307_; 
v_res_307_ = l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0(v_m_305_, v_l_306_);
lean_dec(v_l_306_);
return v_res_307_;
}
}
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___redArg(lean_object* v_a_308_, lean_object* v_a_309_){
_start:
{
if (lean_obj_tag(v_a_308_) == 0)
{
lean_object* v___x_310_; 
v___x_310_ = lean_array_to_list(v_a_309_);
return v___x_310_;
}
else
{
lean_object* v_head_311_; 
v_head_311_ = lean_ctor_get(v_a_308_, 0);
if (lean_obj_tag(v_head_311_) == 1)
{
lean_object* v_tail_312_; lean_object* v_a_313_; lean_object* v___x_314_; lean_object* v___x_315_; lean_object* v___x_316_; 
v_tail_312_ = lean_ctor_get(v_a_308_, 1);
v_a_313_ = lean_ctor_get(v_head_311_, 0);
v___x_314_ = lean_obj_once(&l_DPlan3_mkDefs___redArg___closed__1, &l_DPlan3_mkDefs___redArg___closed__1_once, _init_l_DPlan3_mkDefs___redArg___closed__1);
v___x_315_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(v_a_313_, v___x_314_);
v___x_316_ = lean_array_push(v_a_309_, v___x_315_);
v_a_308_ = v_tail_312_;
v_a_309_ = v___x_316_;
goto _start;
}
else
{
lean_object* v_tail_318_; 
v_tail_318_ = lean_ctor_get(v_a_308_, 1);
v_a_308_ = v_tail_318_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___redArg___boxed(lean_object* v_a_320_, lean_object* v_a_321_){
_start:
{
lean_object* v_res_322_; 
v_res_322_ = l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___redArg(v_a_320_, v_a_321_);
lean_dec(v_a_320_);
return v_res_322_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_mkFrames___redArg(lean_object* v_w_325_){
_start:
{
lean_object* v___x_326_; lean_object* v___x_327_; 
v___x_326_ = ((lean_object*)(l_DPlan3_mkFrames___redArg___closed__0));
v___x_327_ = l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___redArg(v_w_325_, v___x_326_);
return v___x_327_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_mkFrames___redArg___boxed(lean_object* v_w_328_){
_start:
{
lean_object* v_res_329_; 
v_res_329_ = l_DPlan3_mkFrames___redArg(v_w_328_);
lean_dec(v_w_328_);
return v_res_329_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_mkFrames(lean_object* v_Op_330_, lean_object* v_w_331_){
_start:
{
lean_object* v___x_332_; 
v___x_332_ = l_DPlan3_mkFrames___redArg(v_w_331_);
return v___x_332_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_mkFrames___boxed(lean_object* v_Op_333_, lean_object* v_w_334_){
_start:
{
lean_object* v_res_335_; 
v_res_335_ = l_DPlan3_mkFrames(v_Op_333_, v_w_334_);
lean_dec(v_w_334_);
return v_res_335_;
}
}
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1(lean_object* v_Op_336_, lean_object* v_a_337_, lean_object* v_a_338_){
_start:
{
lean_object* v___x_339_; 
v___x_339_ = l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___redArg(v_a_337_, v_a_338_);
return v___x_339_;
}
}
LEAN_EXPORT lean_object* l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1___boxed(lean_object* v_Op_340_, lean_object* v_a_341_, lean_object* v_a_342_){
_start:
{
lean_object* v_res_343_; 
v_res_343_ = l_List_filterMapTR_go___at___00DPlan3_mkFrames_spec__1(v_Op_340_, v_a_341_, v_a_342_);
lean_dec(v_a_341_);
return v_res_343_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_insertIfNew___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__0(lean_object* v_00_u03b2_344_, lean_object* v_m_345_, lean_object* v_a_346_, lean_object* v_b_347_){
_start:
{
lean_object* v___x_348_; 
v___x_348_ = l_Std_DHashMap_Internal_Raw_u2080_insertIfNew___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__0___redArg(v_m_345_, v_a_346_, v_b_347_);
return v___x_348_;
}
}
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1(lean_object* v_as_349_, lean_object* v_as_x27_350_, lean_object* v_b_351_, lean_object* v_a_352_){
_start:
{
lean_object* v___x_353_; 
v___x_353_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(v_as_x27_350_, v_b_351_);
return v___x_353_;
}
}
LEAN_EXPORT lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___boxed(lean_object* v_as_354_, lean_object* v_as_x27_355_, lean_object* v_b_356_, lean_object* v_a_357_){
_start:
{
lean_object* v_res_358_; 
v_res_358_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1(v_as_354_, v_as_x27_355_, v_b_356_, v_a_357_);
lean_dec(v_as_x27_355_);
lean_dec(v_as_354_);
return v_res_358_;
}
}
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(lean_object* v_m_359_, lean_object* v_a_360_){
_start:
{
lean_object* v_buckets_361_; lean_object* v___x_362_; uint64_t v___x_363_; uint64_t v___x_364_; uint64_t v___x_365_; uint64_t v_fold_366_; uint64_t v___x_367_; uint64_t v___x_368_; uint64_t v___x_369_; size_t v___x_370_; size_t v___x_371_; size_t v___x_372_; size_t v___x_373_; size_t v___x_374_; lean_object* v___x_375_; uint8_t v___x_376_; 
v_buckets_361_ = lean_ctor_get(v_m_359_, 1);
v___x_362_ = lean_array_get_size(v_buckets_361_);
v___x_363_ = lean_uint64_of_nat(v_a_360_);
v___x_364_ = 32ULL;
v___x_365_ = lean_uint64_shift_right(v___x_363_, v___x_364_);
v_fold_366_ = lean_uint64_xor(v___x_363_, v___x_365_);
v___x_367_ = 16ULL;
v___x_368_ = lean_uint64_shift_right(v_fold_366_, v___x_367_);
v___x_369_ = lean_uint64_xor(v_fold_366_, v___x_368_);
v___x_370_ = lean_uint64_to_usize(v___x_369_);
v___x_371_ = lean_usize_of_nat(v___x_362_);
v___x_372_ = ((size_t)1ULL);
v___x_373_ = lean_usize_sub(v___x_371_, v___x_372_);
v___x_374_ = lean_usize_land(v___x_370_, v___x_373_);
v___x_375_ = lean_array_uget_borrowed(v_buckets_361_, v___x_374_);
v___x_376_ = l_Std_DHashMap_Internal_AssocList_contains___at___00Std_DHashMap_Internal_Raw_u2080_insert___at___00DPlan3_mkDefs_spec__0_spec__0___redArg(v_a_360_, v___x_375_);
return v___x_376_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg___boxed(lean_object* v_m_377_, lean_object* v_a_378_){
_start:
{
uint8_t v_res_379_; lean_object* v_r_380_; 
v_res_379_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(v_m_377_, v_a_378_);
lean_dec(v_a_378_);
lean_dec_ref(v_m_377_);
v_r_380_ = lean_box(v_res_379_);
return v_r_380_;
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_stableFast_spec__1(lean_object* v_k_381_, lean_object* v_x_382_){
_start:
{
if (lean_obj_tag(v_x_382_) == 0)
{
uint8_t v___x_383_; 
v___x_383_ = 0;
return v___x_383_;
}
else
{
lean_object* v_head_384_; lean_object* v_tail_385_; uint8_t v___x_386_; 
v_head_384_ = lean_ctor_get(v_x_382_, 0);
v_tail_385_ = lean_ctor_get(v_x_382_, 1);
v___x_386_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(v_head_384_, v_k_381_);
if (v___x_386_ == 0)
{
uint8_t v___x_387_; 
v___x_387_ = 1;
return v___x_387_;
}
else
{
v_x_382_ = v_tail_385_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_stableFast_spec__1___boxed(lean_object* v_k_389_, lean_object* v_x_390_){
_start:
{
uint8_t v_res_391_; lean_object* v_r_392_; 
v_res_391_ = l_List_any___at___00DPlan3_stableFast_spec__1(v_k_389_, v_x_390_);
lean_dec(v_x_390_);
lean_dec(v_k_389_);
v_r_392_ = lean_box(v_res_391_);
return v_r_392_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_stableFast(lean_object* v_fs_393_, lean_object* v_k_394_){
_start:
{
uint8_t v___x_395_; 
v___x_395_ = l_List_any___at___00DPlan3_stableFast_spec__1(v_k_394_, v_fs_393_);
return v___x_395_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_stableFast___boxed(lean_object* v_fs_396_, lean_object* v_k_397_){
_start:
{
uint8_t v_res_398_; lean_object* v_r_399_; 
v_res_398_ = l_DPlan3_stableFast(v_fs_396_, v_k_397_);
lean_dec(v_k_397_);
lean_dec(v_fs_396_);
v_r_399_ = lean_box(v_res_398_);
return v_r_399_;
}
}
LEAN_EXPORT uint8_t l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0(lean_object* v_00_u03b2_400_, lean_object* v_m_401_, lean_object* v_a_402_){
_start:
{
uint8_t v___x_403_; 
v___x_403_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(v_m_401_, v_a_402_);
return v___x_403_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___boxed(lean_object* v_00_u03b2_404_, lean_object* v_m_405_, lean_object* v_a_406_){
_start:
{
uint8_t v_res_407_; lean_object* v_r_408_; 
v_res_407_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0(v_00_u03b2_404_, v_m_405_, v_a_406_);
lean_dec(v_a_406_);
lean_dec_ref(v_m_405_);
v_r_408_ = lean_box(v_res_407_);
return v_r_408_;
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkFrames_match__1_splitter___redArg(lean_object* v_a_409_, lean_object* v_h__1_410_, lean_object* v_h__2_411_){
_start:
{
if (lean_obj_tag(v_a_409_) == 1)
{
lean_object* v_a_412_; lean_object* v___x_413_; 
lean_dec(v_h__2_411_);
v_a_412_ = lean_ctor_get(v_a_409_, 0);
lean_inc(v_a_412_);
lean_dec_ref_known(v_a_409_, 1);
v___x_413_ = lean_apply_1(v_h__1_410_, v_a_412_);
return v___x_413_;
}
else
{
lean_object* v___x_414_; 
lean_dec(v_h__1_410_);
v___x_414_ = lean_apply_2(v_h__2_411_, v_a_409_, lean_box(0));
return v___x_414_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_mkFrames_match__1_splitter(lean_object* v_Op_415_, lean_object* v_motive_416_, lean_object* v_a_417_, lean_object* v_h__1_418_, lean_object* v_h__2_419_){
_start:
{
if (lean_obj_tag(v_a_417_) == 1)
{
lean_object* v_a_420_; lean_object* v___x_421_; 
lean_dec(v_h__2_419_);
v_a_420_ = lean_ctor_get(v_a_417_, 0);
lean_inc(v_a_420_);
lean_dec_ref_known(v_a_417_, 1);
v___x_421_ = lean_apply_1(v_h__1_418_, v_a_420_);
return v___x_421_;
}
else
{
lean_object* v___x_422_; 
lean_dec(v_h__1_418_);
v___x_422_ = lean_apply_2(v_h__2_419_, v_a_417_, lean_box(0));
return v___x_422_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_stableIn_match__1_splitter___redArg(lean_object* v_a_423_, lean_object* v_h__1_424_, lean_object* v_h__2_425_){
_start:
{
if (lean_obj_tag(v_a_423_) == 1)
{
lean_object* v_a_426_; lean_object* v___x_427_; 
lean_dec(v_h__2_425_);
v_a_426_ = lean_ctor_get(v_a_423_, 0);
lean_inc(v_a_426_);
lean_dec_ref_known(v_a_423_, 1);
v___x_427_ = lean_apply_1(v_h__1_424_, v_a_426_);
return v___x_427_;
}
else
{
lean_object* v___x_428_; 
lean_dec(v_h__1_424_);
v___x_428_ = lean_apply_2(v_h__2_425_, v_a_423_, lean_box(0));
return v___x_428_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_stableIn_match__1_splitter(lean_object* v_Op_429_, lean_object* v_motive_430_, lean_object* v_a_431_, lean_object* v_h__1_432_, lean_object* v_h__2_433_){
_start:
{
if (lean_obj_tag(v_a_431_) == 1)
{
lean_object* v_a_434_; lean_object* v___x_435_; 
lean_dec(v_h__2_433_);
v_a_434_ = lean_ctor_get(v_a_431_, 0);
lean_inc(v_a_434_);
lean_dec_ref_known(v_a_431_, 1);
v___x_435_ = lean_apply_1(v_h__1_432_, v_a_434_);
return v___x_435_;
}
else
{
lean_object* v___x_436_; 
lean_dec(v_h__1_432_);
v___x_436_ = lean_apply_2(v_h__2_433_, v_a_431_, lean_box(0));
return v___x_436_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__List_foldl__filterMap_match__1_splitter___redArg(lean_object* v_x_437_, lean_object* v_h__1_438_, lean_object* v_h__2_439_){
_start:
{
if (lean_obj_tag(v_x_437_) == 0)
{
lean_object* v___x_440_; lean_object* v___x_441_; 
lean_dec(v_h__1_438_);
v___x_440_ = lean_box(0);
v___x_441_ = lean_apply_1(v_h__2_439_, v___x_440_);
return v___x_441_;
}
else
{
lean_object* v_val_442_; lean_object* v___x_443_; 
lean_dec(v_h__2_439_);
v_val_442_ = lean_ctor_get(v_x_437_, 0);
lean_inc(v_val_442_);
lean_dec_ref_known(v_x_437_, 1);
v___x_443_ = lean_apply_1(v_h__1_438_, v_val_442_);
return v___x_443_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__List_foldl__filterMap_match__1_splitter(lean_object* v_00_u03b2_444_, lean_object* v_motive_445_, lean_object* v_x_446_, lean_object* v_h__1_447_, lean_object* v_h__2_448_){
_start:
{
if (lean_obj_tag(v_x_446_) == 0)
{
lean_object* v___x_449_; lean_object* v___x_450_; 
lean_dec(v_h__1_447_);
v___x_449_ = lean_box(0);
v___x_450_ = lean_apply_1(v_h__2_448_, v___x_449_);
return v___x_450_;
}
else
{
lean_object* v_val_451_; lean_object* v___x_452_; 
lean_dec(v_h__2_448_);
v_val_451_ = lean_ctor_get(v_x_446_, 0);
lean_inc(v_val_451_);
lean_dec_ref_known(v_x_446_, 1);
v___x_452_ = lean_apply_1(v_h__1_447_, v_val_451_);
return v___x_452_;
}
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___redArg(lean_object* v_a_453_, lean_object* v_x_454_){
_start:
{
if (lean_obj_tag(v_x_454_) == 0)
{
lean_object* v___x_455_; 
v___x_455_ = lean_box(0);
return v___x_455_;
}
else
{
lean_object* v_key_456_; lean_object* v_value_457_; lean_object* v_tail_458_; uint8_t v___x_459_; 
v_key_456_ = lean_ctor_get(v_x_454_, 0);
v_value_457_ = lean_ctor_get(v_x_454_, 1);
v_tail_458_ = lean_ctor_get(v_x_454_, 2);
v___x_459_ = lean_nat_dec_eq(v_key_456_, v_a_453_);
if (v___x_459_ == 0)
{
v_x_454_ = v_tail_458_;
goto _start;
}
else
{
lean_object* v___x_461_; 
lean_inc(v_value_457_);
v___x_461_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_461_, 0, v_value_457_);
return v___x_461_;
}
}
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___redArg___boxed(lean_object* v_a_462_, lean_object* v_x_463_){
_start:
{
lean_object* v_res_464_; 
v_res_464_ = l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___redArg(v_a_462_, v_x_463_);
lean_dec(v_x_463_);
lean_dec(v_a_462_);
return v_res_464_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg(lean_object* v_m_465_, lean_object* v_a_466_){
_start:
{
lean_object* v_buckets_467_; lean_object* v___x_468_; uint64_t v___x_469_; uint64_t v___x_470_; uint64_t v___x_471_; uint64_t v_fold_472_; uint64_t v___x_473_; uint64_t v___x_474_; uint64_t v___x_475_; size_t v___x_476_; size_t v___x_477_; size_t v___x_478_; size_t v___x_479_; size_t v___x_480_; lean_object* v___x_481_; lean_object* v___x_482_; 
v_buckets_467_ = lean_ctor_get(v_m_465_, 1);
v___x_468_ = lean_array_get_size(v_buckets_467_);
v___x_469_ = lean_uint64_of_nat(v_a_466_);
v___x_470_ = 32ULL;
v___x_471_ = lean_uint64_shift_right(v___x_469_, v___x_470_);
v_fold_472_ = lean_uint64_xor(v___x_469_, v___x_471_);
v___x_473_ = 16ULL;
v___x_474_ = lean_uint64_shift_right(v_fold_472_, v___x_473_);
v___x_475_ = lean_uint64_xor(v_fold_472_, v___x_474_);
v___x_476_ = lean_uint64_to_usize(v___x_475_);
v___x_477_ = lean_usize_of_nat(v___x_468_);
v___x_478_ = ((size_t)1ULL);
v___x_479_ = lean_usize_sub(v___x_477_, v___x_478_);
v___x_480_ = lean_usize_land(v___x_476_, v___x_479_);
v___x_481_ = lean_array_uget_borrowed(v_buckets_467_, v___x_480_);
v___x_482_ = l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___redArg(v_a_466_, v___x_481_);
return v___x_482_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg___boxed(lean_object* v_m_483_, lean_object* v_a_484_){
_start:
{
lean_object* v_res_485_; 
v_res_485_ = l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg(v_m_483_, v_a_484_);
lean_dec(v_a_484_);
lean_dec_ref(v_m_483_);
return v_res_485_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg___lam__0(lean_object* v_m_486_, lean_object* v_S_487_, lean_object* v_k_488_){
_start:
{
lean_object* v___x_489_; 
v___x_489_ = l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg(v_m_486_, v_k_488_);
if (lean_obj_tag(v___x_489_) == 0)
{
lean_object* v___x_490_; 
v___x_490_ = lean_apply_1(v_S_487_, v_k_488_);
return v___x_490_;
}
else
{
lean_object* v_val_491_; lean_object* v___x_492_; 
lean_dec(v_k_488_);
v_val_491_ = lean_ctor_get(v___x_489_, 0);
lean_inc(v_val_491_);
lean_dec_ref_known(v___x_489_, 1);
v___x_492_ = l_Kernel_subst___redArg(v_S_487_, v_val_491_);
return v___x_492_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg___lam__0___boxed(lean_object* v_m_493_, lean_object* v_S_494_, lean_object* v_k_495_){
_start:
{
lean_object* v_res_496_; 
v_res_496_ = l_DPlan3_sumWF___redArg___lam__0(v_m_493_, v_S_494_, v_k_495_);
lean_dec_ref(v_m_493_);
return v_res_496_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_sumWF___redArg___lam__1(lean_object* v_m_497_, lean_object* v_fs_498_, lean_object* v_bad_499_, lean_object* v_k_500_){
_start:
{
lean_object* v___x_501_; 
v___x_501_ = l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg(v_m_497_, v_k_500_);
if (lean_obj_tag(v___x_501_) == 0)
{
uint8_t v___x_502_; 
v___x_502_ = l_List_any___at___00DPlan3_stableFast_spec__1(v_k_500_, v_fs_498_);
if (v___x_502_ == 0)
{
uint8_t v___x_503_; 
lean_dec(v_k_500_);
lean_dec_ref(v_bad_499_);
v___x_503_ = 1;
return v___x_503_;
}
else
{
lean_object* v___x_504_; uint8_t v___x_505_; 
v___x_504_ = lean_apply_1(v_bad_499_, v_k_500_);
v___x_505_ = lean_unbox(v___x_504_);
return v___x_505_;
}
}
else
{
lean_object* v_val_506_; lean_object* v___x_507_; uint8_t v___x_508_; 
lean_dec(v_k_500_);
v_val_506_ = lean_ctor_get(v___x_501_, 0);
lean_inc(v_val_506_);
lean_dec_ref_known(v___x_501_, 1);
v___x_507_ = l_TmLang_vars___redArg(v_val_506_);
lean_dec(v_val_506_);
v___x_508_ = l_List_any___at___00DPlan3_sumW_spec__0(v_bad_499_, v___x_507_);
return v___x_508_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg___lam__1___boxed(lean_object* v_m_509_, lean_object* v_fs_510_, lean_object* v_bad_511_, lean_object* v_k_512_){
_start:
{
uint8_t v_res_513_; lean_object* v_r_514_; 
v_res_513_ = l_DPlan3_sumWF___redArg___lam__1(v_m_509_, v_fs_510_, v_bad_511_, v_k_512_);
lean_dec(v_fs_510_);
lean_dec_ref(v_m_509_);
v_r_514_ = lean_box(v_res_513_);
return v_r_514_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumWF___redArg(lean_object* v_w_515_, lean_object* v_S_516_, lean_object* v_bad_517_){
_start:
{
lean_object* v_m_518_; lean_object* v___f_519_; lean_object* v_fs_520_; lean_object* v___f_521_; lean_object* v___x_522_; 
lean_inc(v_w_515_);
v_m_518_ = l_DPlan3_mkDefs___redArg(v_w_515_);
lean_inc_ref(v_m_518_);
v___f_519_ = lean_alloc_closure((void*)(l_DPlan3_sumWF___redArg___lam__0___boxed), 3, 2);
lean_closure_set(v___f_519_, 0, v_m_518_);
lean_closure_set(v___f_519_, 1, v_S_516_);
v_fs_520_ = l_DPlan3_mkFrames___redArg(v_w_515_);
lean_dec(v_w_515_);
v___f_521_ = lean_alloc_closure((void*)(l_DPlan3_sumWF___redArg___lam__1___boxed), 4, 3);
lean_closure_set(v___f_521_, 0, v_m_518_);
lean_closure_set(v___f_521_, 1, v_fs_520_);
lean_closure_set(v___f_521_, 2, v_bad_517_);
v___x_522_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_522_, 0, v___f_519_);
lean_ctor_set(v___x_522_, 1, v___f_521_);
return v___x_522_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumWF(lean_object* v_Op_523_, lean_object* v_w_524_, lean_object* v_S_525_, lean_object* v_bad_526_){
_start:
{
lean_object* v___x_527_; 
v___x_527_ = l_DPlan3_sumWF___redArg(v_w_524_, v_S_525_, v_bad_526_);
return v___x_527_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0(lean_object* v_00_u03b2_528_, lean_object* v_m_529_, lean_object* v_a_530_){
_start:
{
lean_object* v___x_531_; 
v___x_531_ = l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___redArg(v_m_529_, v_a_530_);
return v___x_531_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0___boxed(lean_object* v_00_u03b2_532_, lean_object* v_m_533_, lean_object* v_a_534_){
_start:
{
lean_object* v_res_535_; 
v_res_535_ = l_Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0(v_00_u03b2_532_, v_m_533_, v_a_534_);
lean_dec(v_a_534_);
lean_dec_ref(v_m_533_);
return v_res_535_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0(lean_object* v_00_u03b2_536_, lean_object* v_a_537_, lean_object* v_x_538_){
_start:
{
lean_object* v___x_539_; 
v___x_539_ = l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___redArg(v_a_537_, v_x_538_);
return v___x_539_;
}
}
LEAN_EXPORT lean_object* l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0___boxed(lean_object* v_00_u03b2_540_, lean_object* v_a_541_, lean_object* v_x_542_){
_start:
{
lean_object* v_res_543_; 
v_res_543_ = l_Std_DHashMap_Internal_AssocList_get_x3f___at___00Std_DHashMap_Internal_Raw_u2080_Const_get_x3f___at___00DPlan3_sumWF_spec__0_spec__0(v_00_u03b2_540_, v_a_541_, v_x_542_);
lean_dec(v_x_542_);
lean_dec(v_a_541_);
return v_res_543_;
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumWF_match__1_splitter___redArg(lean_object* v_x_544_, lean_object* v_h__1_545_, lean_object* v_h__2_546_){
_start:
{
if (lean_obj_tag(v_x_544_) == 0)
{
lean_object* v___x_547_; lean_object* v___x_548_; 
lean_dec(v_h__1_545_);
v___x_547_ = lean_box(0);
v___x_548_ = lean_apply_1(v_h__2_546_, v___x_547_);
return v___x_548_;
}
else
{
lean_object* v_val_549_; lean_object* v___x_550_; 
lean_dec(v_h__2_546_);
v_val_549_ = lean_ctor_get(v_x_544_, 0);
lean_inc(v_val_549_);
lean_dec_ref_known(v_x_544_, 1);
v___x_550_ = lean_apply_1(v_h__1_545_, v_val_549_);
return v___x_550_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumWF_match__1_splitter(lean_object* v_Op_551_, lean_object* v_motive_552_, lean_object* v_x_553_, lean_object* v_h__1_554_, lean_object* v_h__2_555_){
_start:
{
if (lean_obj_tag(v_x_553_) == 0)
{
lean_object* v___x_556_; lean_object* v___x_557_; 
lean_dec(v_h__1_554_);
v___x_556_ = lean_box(0);
v___x_557_ = lean_apply_1(v_h__2_555_, v___x_556_);
return v___x_557_;
}
else
{
lean_object* v_val_558_; lean_object* v___x_559_; 
lean_dec(v_h__2_555_);
v_val_558_ = lean_ctor_get(v_x_553_, 0);
lean_inc(v_val_558_);
lean_dec_ref_known(v_x_553_, 1);
v___x_559_ = lean_apply_1(v_h__1_554_, v_val_558_);
return v___x_559_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumW_match__1_splitter___redArg(lean_object* v_x_560_, lean_object* v_h__1_561_, lean_object* v_h__2_562_){
_start:
{
if (lean_obj_tag(v_x_560_) == 0)
{
lean_object* v___x_563_; lean_object* v___x_564_; 
lean_dec(v_h__1_561_);
v___x_563_ = lean_box(0);
v___x_564_ = lean_apply_1(v_h__2_562_, v___x_563_);
return v___x_564_;
}
else
{
lean_object* v_val_565_; lean_object* v___x_566_; 
lean_dec(v_h__2_562_);
v_val_565_ = lean_ctor_get(v_x_560_, 0);
lean_inc(v_val_565_);
lean_dec_ref_known(v_x_560_, 1);
v___x_566_ = lean_apply_1(v_h__1_561_, v_val_565_);
return v___x_566_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_sumW_match__1_splitter(lean_object* v_Op_567_, lean_object* v_motive_568_, lean_object* v_x_569_, lean_object* v_h__1_570_, lean_object* v_h__2_571_){
_start:
{
if (lean_obj_tag(v_x_569_) == 0)
{
lean_object* v___x_572_; lean_object* v___x_573_; 
lean_dec(v_h__1_570_);
v___x_572_ = lean_box(0);
v___x_573_ = lean_apply_1(v_h__2_571_, v___x_572_);
return v___x_573_;
}
else
{
lean_object* v_val_574_; lean_object* v___x_575_; 
lean_dec(v_h__2_571_);
v_val_574_ = lean_ctor_get(v_x_569_, 0);
lean_inc(v_val_574_);
lean_dec_ref_known(v_x_569_, 1);
v___x_575_ = lean_apply_1(v_h__1_570_, v_val_574_);
return v___x_575_;
}
}
}
static lean_object* _init_l_DPlan3_sumSeqF___redArg___closed__0(void){
_start:
{
lean_object* v___x_576_; 
v___x_576_ = l_DPlan3_id0___redArg();
return v___x_576_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumSeqF___redArg(lean_object* v_A_577_, lean_object* v_B_578_){
_start:
{
lean_object* v___x_579_; lean_object* v_fst_580_; lean_object* v_snd_581_; lean_object* v_r1_582_; lean_object* v_fst_583_; lean_object* v_snd_584_; lean_object* v___x_585_; 
v___x_579_ = lean_obj_once(&l_DPlan3_sumSeqF___redArg___closed__0, &l_DPlan3_sumSeqF___redArg___closed__0_once, _init_l_DPlan3_sumSeqF___redArg___closed__0);
v_fst_580_ = lean_ctor_get(v___x_579_, 0);
v_snd_581_ = lean_ctor_get(v___x_579_, 1);
lean_inc(v_snd_581_);
lean_inc(v_fst_580_);
v_r1_582_ = l_DPlan3_sumWF___redArg(v_A_577_, v_fst_580_, v_snd_581_);
v_fst_583_ = lean_ctor_get(v_r1_582_, 0);
lean_inc(v_fst_583_);
v_snd_584_ = lean_ctor_get(v_r1_582_, 1);
lean_inc(v_snd_584_);
lean_dec_ref(v_r1_582_);
v___x_585_ = l_DPlan3_sumWF___redArg(v_B_578_, v_fst_583_, v_snd_584_);
return v___x_585_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_sumSeqF(lean_object* v_Op_586_, lean_object* v_A_587_, lean_object* v_B_588_){
_start:
{
lean_object* v___x_589_; 
v___x_589_ = l_DPlan3_sumSeqF___redArg(v_A_587_, v_B_588_);
return v___x_589_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_frameWithinF_spec__0(lean_object* v_s_590_, lean_object* v_x_591_){
_start:
{
if (lean_obj_tag(v_x_591_) == 0)
{
uint8_t v___x_592_; 
v___x_592_ = 1;
return v___x_592_;
}
else
{
lean_object* v_head_593_; lean_object* v_tail_594_; uint8_t v___x_595_; 
v_head_593_ = lean_ctor_get(v_x_591_, 0);
v_tail_594_ = lean_ctor_get(v_x_591_, 1);
v___x_595_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(v_s_590_, v_head_593_);
if (v___x_595_ == 0)
{
return v___x_595_;
}
else
{
v_x_591_ = v_tail_594_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_frameWithinF_spec__0___boxed(lean_object* v_s_597_, lean_object* v_x_598_){
_start:
{
uint8_t v_res_599_; lean_object* v_r_600_; 
v_res_599_ = l_List_all___at___00DPlan3_frameWithinF_spec__0(v_s_597_, v_x_598_);
lean_dec(v_x_598_);
lean_dec_ref(v_s_597_);
v_r_600_ = lean_box(v_res_599_);
return v_r_600_;
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(lean_object* v_s_601_, lean_object* v_x_602_){
_start:
{
if (lean_obj_tag(v_x_602_) == 0)
{
uint8_t v___x_603_; 
v___x_603_ = 0;
return v___x_603_;
}
else
{
lean_object* v_head_604_; 
v_head_604_ = lean_ctor_get(v_x_602_, 0);
if (lean_obj_tag(v_head_604_) == 1)
{
lean_object* v_tail_605_; lean_object* v_a_606_; uint8_t v___x_607_; 
v_tail_605_ = lean_ctor_get(v_x_602_, 1);
v_a_606_ = lean_ctor_get(v_head_604_, 0);
v___x_607_ = l_List_all___at___00DPlan3_frameWithinF_spec__0(v_s_601_, v_a_606_);
if (v___x_607_ == 0)
{
v_x_602_ = v_tail_605_;
goto _start;
}
else
{
return v___x_607_;
}
}
else
{
lean_object* v_tail_609_; 
v_tail_609_ = lean_ctor_get(v_x_602_, 1);
v_x_602_ = v_tail_609_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg___boxed(lean_object* v_s_611_, lean_object* v_x_612_){
_start:
{
uint8_t v_res_613_; lean_object* v_r_614_; 
v_res_613_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_611_, v_x_612_);
lean_dec(v_x_612_);
lean_dec_ref(v_s_611_);
v_r_614_ = lean_box(v_res_613_);
return v_r_614_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_frameWithinF___redArg(lean_object* v_A_615_, lean_object* v_s_616_){
_start:
{
uint8_t v___x_617_; 
v___x_617_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_616_, v_A_615_);
return v___x_617_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_frameWithinF___redArg___boxed(lean_object* v_A_618_, lean_object* v_s_619_){
_start:
{
uint8_t v_res_620_; lean_object* v_r_621_; 
v_res_620_ = l_DPlan3_frameWithinF___redArg(v_A_618_, v_s_619_);
lean_dec_ref(v_s_619_);
lean_dec(v_A_618_);
v_r_621_ = lean_box(v_res_620_);
return v_r_621_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_frameWithinF(lean_object* v_Op_622_, lean_object* v_A_623_, lean_object* v_s_624_){
_start:
{
uint8_t v___x_625_; 
v___x_625_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_624_, v_A_623_);
return v___x_625_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_frameWithinF___boxed(lean_object* v_Op_626_, lean_object* v_A_627_, lean_object* v_s_628_){
_start:
{
uint8_t v_res_629_; lean_object* v_r_630_; 
v_res_629_ = l_DPlan3_frameWithinF(v_Op_626_, v_A_627_, v_s_628_);
lean_dec_ref(v_s_628_);
lean_dec(v_A_627_);
v_r_630_ = lean_box(v_res_629_);
return v_r_630_;
}
}
LEAN_EXPORT uint8_t l_List_any___at___00DPlan3_frameWithinF_spec__1(lean_object* v_Op_631_, lean_object* v_s_632_, lean_object* v_x_633_){
_start:
{
uint8_t v___x_634_; 
v___x_634_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_632_, v_x_633_);
return v___x_634_;
}
}
LEAN_EXPORT lean_object* l_List_any___at___00DPlan3_frameWithinF_spec__1___boxed(lean_object* v_Op_635_, lean_object* v_s_636_, lean_object* v_x_637_){
_start:
{
uint8_t v_res_638_; lean_object* v_r_639_; 
v_res_638_ = l_List_any___at___00DPlan3_frameWithinF_spec__1(v_Op_635_, v_s_636_, v_x_637_);
lean_dec(v_x_637_);
lean_dec_ref(v_s_636_);
v_r_639_ = lean_box(v_res_638_);
return v_r_639_;
}
}
static lean_object* _init_l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0(void){
_start:
{
lean_object* v___x_640_; lean_object* v___f_641_; 
v___x_640_ = lean_alloc_closure((void*)(l_instDecidableEqNat___boxed), 2, 0);
v___f_641_ = lean_alloc_closure((void*)(l_instBEqOfDecidableEq___redArg___lam__0___boxed), 3, 1);
lean_closure_set(v___f_641_, 0, v___x_640_);
return v___f_641_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqFastD___redArg___lam__0(lean_object* v_r_665_, lean_object* v_certs_666_, lean_object* v_inst_667_, lean_object* v_K_668_, lean_object* v___f_669_, lean_object* v_A_670_, lean_object* v_B_671_, lean_object* v_a_672_){
_start:
{
if (lean_obj_tag(v_a_672_) == 0)
{
lean_object* v_a_673_; lean_object* v_a_674_; lean_object* v_fst_675_; lean_object* v_snd_676_; lean_object* v___x_677_; uint8_t v___x_678_; 
lean_dec_ref(v___f_669_);
v_a_673_ = lean_ctor_get(v_a_672_, 0);
lean_inc_n(v_a_673_, 2);
v_a_674_ = lean_ctor_get(v_a_672_, 1);
lean_inc_ref(v_a_674_);
lean_dec_ref_known(v_a_672_, 2);
v_fst_675_ = lean_ctor_get(v_r_665_, 0);
lean_inc(v_fst_675_);
v_snd_676_ = lean_ctor_get(v_r_665_, 1);
lean_inc(v_snd_676_);
lean_dec_ref(v_r_665_);
v___x_677_ = lean_apply_1(v_snd_676_, v_a_673_);
v___x_678_ = lean_unbox(v___x_677_);
if (v___x_678_ == 0)
{
lean_object* v___x_679_; lean_object* v___x_680_; uint8_t v___x_681_; 
lean_inc(v_a_673_);
v___x_679_ = lean_apply_1(v_fst_675_, v_a_673_);
v___x_680_ = l_Bridge3_certFor___redArg(v_certs_666_, v_a_673_);
lean_dec(v_a_673_);
v___x_681_ = l_Bridge3_Calc_check___redArg(v_inst_667_, v_K_668_, v___x_679_, v_a_674_, v___x_680_);
return v___x_681_;
}
else
{
uint8_t v___x_682_; 
lean_dec(v_fst_675_);
lean_dec_ref(v_a_674_);
lean_dec(v_a_673_);
lean_dec_ref(v_inst_667_);
v___x_682_ = 0;
return v___x_682_;
}
}
else
{
lean_object* v_a_683_; lean_object* v___f_684_; lean_object* v___f_685_; lean_object* v___x_686_; lean_object* v_s_687_; uint8_t v___x_688_; 
lean_dec_ref(v_inst_667_);
lean_dec_ref(v_r_665_);
v_a_683_ = lean_ctor_get(v_a_672_, 0);
lean_inc(v_a_683_);
lean_dec_ref_known(v_a_672_, 1);
v___f_684_ = lean_obj_once(&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0, &l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0_once, _init_l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0);
v___f_685_ = ((lean_object*)(l_DPlan3_splitSeqFastD___redArg___lam__0___closed__12));
v___x_686_ = lean_obj_once(&l_DPlan3_mkDefs___redArg___closed__1, &l_DPlan3_mkDefs___redArg___closed__1_once, _init_l_DPlan3_mkDefs___redArg___closed__1);
v_s_687_ = l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___redArg(v___f_685_, v___f_684_, v___f_669_, v___x_686_, v_a_683_);
v___x_688_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_687_, v_A_670_);
if (v___x_688_ == 0)
{
lean_dec_ref(v_s_687_);
return v___x_688_;
}
else
{
uint8_t v___x_689_; 
v___x_689_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_687_, v_B_671_);
lean_dec_ref(v_s_687_);
return v___x_689_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqFastD___redArg___lam__0___boxed(lean_object* v_r_690_, lean_object* v_certs_691_, lean_object* v_inst_692_, lean_object* v_K_693_, lean_object* v___f_694_, lean_object* v_A_695_, lean_object* v_B_696_, lean_object* v_a_697_){
_start:
{
uint8_t v_res_698_; lean_object* v_r_699_; 
v_res_698_ = l_DPlan3_splitSeqFastD___redArg___lam__0(v_r_690_, v_certs_691_, v_inst_692_, v_K_693_, v___f_694_, v_A_695_, v_B_696_, v_a_697_);
lean_dec(v_B_696_);
lean_dec(v_A_695_);
lean_dec_ref(v_K_693_);
lean_dec(v_certs_691_);
v_r_699_ = lean_box(v_res_698_);
return v_r_699_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqFastD___redArg(lean_object* v_inst_701_, lean_object* v_K_702_, lean_object* v_L_703_, lean_object* v_A_704_, lean_object* v_B_705_, lean_object* v_certs_706_){
_start:
{
lean_object* v___f_707_; lean_object* v_r_708_; lean_object* v___f_709_; uint8_t v___x_710_; 
v___f_707_ = ((lean_object*)(l_DPlan3_splitSeqFastD___redArg___closed__0));
lean_inc(v_B_705_);
lean_inc(v_A_704_);
v_r_708_ = l_DPlan3_sumSeqF___redArg(v_A_704_, v_B_705_);
v___f_709_ = lean_alloc_closure((void*)(l_DPlan3_splitSeqFastD___redArg___lam__0___boxed), 8, 7);
lean_closure_set(v___f_709_, 0, v_r_708_);
lean_closure_set(v___f_709_, 1, v_certs_706_);
lean_closure_set(v___f_709_, 2, v_inst_701_);
lean_closure_set(v___f_709_, 3, v_K_702_);
lean_closure_set(v___f_709_, 4, v___f_707_);
lean_closure_set(v___f_709_, 5, v_A_704_);
lean_closure_set(v___f_709_, 6, v_B_705_);
v___x_710_ = l_List_all___redArg(v_L_703_, v___f_709_);
return v___x_710_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqFastD___redArg___boxed(lean_object* v_inst_711_, lean_object* v_K_712_, lean_object* v_L_713_, lean_object* v_A_714_, lean_object* v_B_715_, lean_object* v_certs_716_){
_start:
{
uint8_t v_res_717_; lean_object* v_r_718_; 
v_res_717_ = l_DPlan3_splitSeqFastD___redArg(v_inst_711_, v_K_712_, v_L_713_, v_A_714_, v_B_715_, v_certs_716_);
v_r_718_ = lean_box(v_res_717_);
return v_r_718_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitSeqFastD(lean_object* v_Op_719_, lean_object* v_V_720_, lean_object* v_inst_721_, lean_object* v_K_722_, lean_object* v_L_723_, lean_object* v_A_724_, lean_object* v_B_725_, lean_object* v_certs_726_){
_start:
{
uint8_t v___x_727_; 
v___x_727_ = l_DPlan3_splitSeqFastD___redArg(v_inst_721_, v_K_722_, v_L_723_, v_A_724_, v_B_725_, v_certs_726_);
return v___x_727_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitSeqFastD___boxed(lean_object* v_Op_728_, lean_object* v_V_729_, lean_object* v_inst_730_, lean_object* v_K_731_, lean_object* v_L_732_, lean_object* v_A_733_, lean_object* v_B_734_, lean_object* v_certs_735_){
_start:
{
uint8_t v_res_736_; lean_object* v_r_737_; 
v_res_736_ = l_DPlan3_splitSeqFastD(v_Op_728_, v_V_729_, v_inst_730_, v_K_731_, v_L_732_, v_A_733_, v_B_734_, v_certs_735_);
v_r_737_ = lean_box(v_res_736_);
return v_r_737_;
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqFastD_match__1_splitter___redArg(lean_object* v_a_738_, lean_object* v_h__1_739_, lean_object* v_h__2_740_){
_start:
{
if (lean_obj_tag(v_a_738_) == 0)
{
lean_object* v_a_741_; lean_object* v_a_742_; lean_object* v___x_743_; 
lean_dec(v_h__2_740_);
v_a_741_ = lean_ctor_get(v_a_738_, 0);
lean_inc(v_a_741_);
v_a_742_ = lean_ctor_get(v_a_738_, 1);
lean_inc_ref(v_a_742_);
lean_dec_ref_known(v_a_738_, 2);
v___x_743_ = lean_apply_2(v_h__1_739_, v_a_741_, v_a_742_);
return v___x_743_;
}
else
{
lean_object* v_a_744_; lean_object* v___x_745_; 
lean_dec(v_h__1_739_);
v_a_744_ = lean_ctor_get(v_a_738_, 0);
lean_inc(v_a_744_);
lean_dec_ref_known(v_a_738_, 1);
v___x_745_ = lean_apply_1(v_h__2_740_, v_a_744_);
return v___x_745_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqFastD_match__1_splitter(lean_object* v_Op_746_, lean_object* v_motive_747_, lean_object* v_a_748_, lean_object* v_h__1_749_, lean_object* v_h__2_750_){
_start:
{
if (lean_obj_tag(v_a_748_) == 0)
{
lean_object* v_a_751_; lean_object* v_a_752_; lean_object* v___x_753_; 
lean_dec(v_h__2_750_);
v_a_751_ = lean_ctor_get(v_a_748_, 0);
lean_inc(v_a_751_);
v_a_752_ = lean_ctor_get(v_a_748_, 1);
lean_inc_ref(v_a_752_);
lean_dec_ref_known(v_a_748_, 2);
v___x_753_ = lean_apply_2(v_h__1_749_, v_a_751_, v_a_752_);
return v___x_753_;
}
else
{
lean_object* v_a_754_; lean_object* v___x_755_; 
lean_dec(v_h__1_749_);
v_a_754_ = lean_ctor_get(v_a_748_, 0);
lean_inc(v_a_754_);
lean_dec_ref_known(v_a_748_, 1);
v___x_755_ = lean_apply_1(v_h__2_750_, v_a_754_);
return v___x_755_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqD_match__1_splitter___redArg(lean_object* v_a_756_, lean_object* v_h__1_757_, lean_object* v_h__2_758_){
_start:
{
if (lean_obj_tag(v_a_756_) == 0)
{
lean_object* v_a_759_; lean_object* v_a_760_; lean_object* v___x_761_; 
lean_dec(v_h__2_758_);
v_a_759_ = lean_ctor_get(v_a_756_, 0);
lean_inc(v_a_759_);
v_a_760_ = lean_ctor_get(v_a_756_, 1);
lean_inc_ref(v_a_760_);
lean_dec_ref_known(v_a_756_, 2);
v___x_761_ = lean_apply_2(v_h__1_757_, v_a_759_, v_a_760_);
return v___x_761_;
}
else
{
lean_object* v_a_762_; lean_object* v___x_763_; 
lean_dec(v_h__1_757_);
v_a_762_ = lean_ctor_get(v_a_756_, 0);
lean_inc(v_a_762_);
lean_dec_ref_known(v_a_756_, 1);
v___x_763_ = lean_apply_1(v_h__2_758_, v_a_762_);
return v___x_763_;
}
}
}
LEAN_EXPORT lean_object* l___private_DPlanIdx_0__DPlan3_splitSeqD_match__1_splitter(lean_object* v_Op_764_, lean_object* v_motive_765_, lean_object* v_a_766_, lean_object* v_h__1_767_, lean_object* v_h__2_768_){
_start:
{
if (lean_obj_tag(v_a_766_) == 0)
{
lean_object* v_a_769_; lean_object* v_a_770_; lean_object* v___x_771_; 
lean_dec(v_h__2_768_);
v_a_769_ = lean_ctor_get(v_a_766_, 0);
lean_inc(v_a_769_);
v_a_770_ = lean_ctor_get(v_a_766_, 1);
lean_inc_ref(v_a_770_);
lean_dec_ref_known(v_a_766_, 2);
v___x_771_ = lean_apply_2(v_h__1_767_, v_a_769_, v_a_770_);
return v___x_771_;
}
else
{
lean_object* v_a_772_; lean_object* v___x_773_; 
lean_dec(v_h__1_767_);
v_a_772_ = lean_ctor_get(v_a_766_, 0);
lean_inc(v_a_772_);
lean_dec_ref_known(v_a_766_, 1);
v___x_773_ = lean_apply_1(v_h__2_768_, v_a_772_);
return v___x_773_;
}
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteFastD___redArg___lam__0(lean_object* v_ra_774_, lean_object* v_rb_775_, lean_object* v_K_776_, lean_object* v_e_777_, lean_object* v_certs_778_, lean_object* v_inst_779_, lean_object* v___f_780_, lean_object* v_A_781_, lean_object* v_B_782_, lean_object* v_a_783_){
_start:
{
if (lean_obj_tag(v_a_783_) == 0)
{
lean_object* v_a_784_; lean_object* v_a_785_; lean_object* v_fst_786_; lean_object* v_snd_787_; lean_object* v___x_788_; uint8_t v___x_789_; 
lean_dec_ref(v___f_780_);
v_a_784_ = lean_ctor_get(v_a_783_, 0);
lean_inc_n(v_a_784_, 2);
v_a_785_ = lean_ctor_get(v_a_783_, 1);
lean_inc_ref(v_a_785_);
lean_dec_ref_known(v_a_783_, 2);
v_fst_786_ = lean_ctor_get(v_ra_774_, 0);
lean_inc(v_fst_786_);
v_snd_787_ = lean_ctor_get(v_ra_774_, 1);
lean_inc(v_snd_787_);
lean_dec_ref(v_ra_774_);
v___x_788_ = lean_apply_1(v_snd_787_, v_a_784_);
v___x_789_ = lean_unbox(v___x_788_);
if (v___x_789_ == 0)
{
lean_object* v_fst_790_; lean_object* v_snd_791_; lean_object* v___x_792_; uint8_t v___x_793_; 
v_fst_790_ = lean_ctor_get(v_rb_775_, 0);
lean_inc(v_fst_790_);
v_snd_791_ = lean_ctor_get(v_rb_775_, 1);
lean_inc(v_snd_791_);
lean_dec_ref(v_rb_775_);
lean_inc(v_a_784_);
v___x_792_ = lean_apply_1(v_snd_791_, v_a_784_);
v___x_793_ = lean_unbox(v___x_792_);
if (v___x_793_ == 0)
{
lean_object* v_mkIte_794_; lean_object* v___x_795_; lean_object* v___x_796_; lean_object* v___x_797_; lean_object* v___x_798_; uint8_t v___x_799_; 
v_mkIte_794_ = lean_ctor_get(v_K_776_, 3);
lean_inc_n(v_a_784_, 2);
v___x_795_ = lean_apply_1(v_fst_786_, v_a_784_);
v___x_796_ = lean_apply_1(v_fst_790_, v_a_784_);
lean_inc_ref(v_mkIte_794_);
v___x_797_ = lean_apply_3(v_mkIte_794_, v_e_777_, v___x_795_, v___x_796_);
v___x_798_ = l_Bridge3_certFor___redArg(v_certs_778_, v_a_784_);
lean_dec(v_a_784_);
v___x_799_ = l_Bridge3_Calc_check___redArg(v_inst_779_, v_K_776_, v___x_797_, v_a_785_, v___x_798_);
lean_dec_ref(v_K_776_);
return v___x_799_;
}
else
{
uint8_t v___x_800_; 
lean_dec(v_fst_790_);
lean_dec(v_fst_786_);
lean_dec_ref(v_a_785_);
lean_dec(v_a_784_);
lean_dec_ref(v_inst_779_);
lean_dec_ref(v_e_777_);
lean_dec_ref(v_K_776_);
v___x_800_ = lean_unbox(v___x_788_);
return v___x_800_;
}
}
else
{
uint8_t v___x_801_; 
lean_dec(v_fst_786_);
lean_dec_ref(v_a_785_);
lean_dec(v_a_784_);
lean_dec_ref(v_inst_779_);
lean_dec_ref(v_e_777_);
lean_dec_ref(v_K_776_);
lean_dec_ref(v_rb_775_);
v___x_801_ = 0;
return v___x_801_;
}
}
else
{
lean_object* v_a_802_; lean_object* v___f_803_; lean_object* v___f_804_; lean_object* v___x_805_; lean_object* v_s_806_; uint8_t v___x_807_; 
lean_dec_ref(v_inst_779_);
lean_dec_ref(v_e_777_);
lean_dec_ref(v_K_776_);
lean_dec_ref(v_rb_775_);
lean_dec_ref(v_ra_774_);
v_a_802_ = lean_ctor_get(v_a_783_, 0);
lean_inc(v_a_802_);
lean_dec_ref_known(v_a_783_, 1);
v___f_803_ = lean_obj_once(&l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0, &l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0_once, _init_l_DPlan3_splitSeqFastD___redArg___lam__0___closed__0);
v___f_804_ = ((lean_object*)(l_DPlan3_splitSeqFastD___redArg___lam__0___closed__12));
v___x_805_ = lean_obj_once(&l_DPlan3_mkDefs___redArg___closed__1, &l_DPlan3_mkDefs___redArg___closed__1_once, _init_l_DPlan3_mkDefs___redArg___closed__1);
v_s_806_ = l_Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___redArg(v___f_804_, v___f_803_, v___f_780_, v___x_805_, v_a_802_);
v___x_807_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_806_, v_A_781_);
if (v___x_807_ == 0)
{
lean_dec_ref(v_s_806_);
return v___x_807_;
}
else
{
uint8_t v___x_808_; 
v___x_808_ = l_List_any___at___00DPlan3_frameWithinF_spec__1___redArg(v_s_806_, v_B_782_);
lean_dec_ref(v_s_806_);
return v___x_808_;
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteFastD___redArg___lam__0___boxed(lean_object* v_ra_809_, lean_object* v_rb_810_, lean_object* v_K_811_, lean_object* v_e_812_, lean_object* v_certs_813_, lean_object* v_inst_814_, lean_object* v___f_815_, lean_object* v_A_816_, lean_object* v_B_817_, lean_object* v_a_818_){
_start:
{
uint8_t v_res_819_; lean_object* v_r_820_; 
v_res_819_ = l_DPlan3_splitIteFastD___redArg___lam__0(v_ra_809_, v_rb_810_, v_K_811_, v_e_812_, v_certs_813_, v_inst_814_, v___f_815_, v_A_816_, v_B_817_, v_a_818_);
lean_dec(v_B_817_);
lean_dec(v_A_816_);
lean_dec(v_certs_813_);
v_r_820_ = lean_box(v_res_819_);
return v_r_820_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteFastD___redArg(lean_object* v_inst_821_, lean_object* v_K_822_, lean_object* v_L_823_, lean_object* v_A_824_, lean_object* v_B_825_, lean_object* v_e_826_, lean_object* v_certs_827_){
_start:
{
lean_object* v___x_828_; lean_object* v_fst_829_; lean_object* v_snd_830_; lean_object* v___f_831_; lean_object* v_ra_832_; lean_object* v_rb_833_; lean_object* v___f_834_; uint8_t v___x_835_; 
v___x_828_ = lean_obj_once(&l_DPlan3_sumSeqF___redArg___closed__0, &l_DPlan3_sumSeqF___redArg___closed__0_once, _init_l_DPlan3_sumSeqF___redArg___closed__0);
v_fst_829_ = lean_ctor_get(v___x_828_, 0);
v_snd_830_ = lean_ctor_get(v___x_828_, 1);
v___f_831_ = ((lean_object*)(l_DPlan3_splitSeqFastD___redArg___closed__0));
lean_inc_n(v_snd_830_, 2);
lean_inc_n(v_fst_829_, 2);
lean_inc(v_A_824_);
v_ra_832_ = l_DPlan3_sumWF___redArg(v_A_824_, v_fst_829_, v_snd_830_);
lean_inc(v_B_825_);
v_rb_833_ = l_DPlan3_sumWF___redArg(v_B_825_, v_fst_829_, v_snd_830_);
v___f_834_ = lean_alloc_closure((void*)(l_DPlan3_splitIteFastD___redArg___lam__0___boxed), 10, 9);
lean_closure_set(v___f_834_, 0, v_ra_832_);
lean_closure_set(v___f_834_, 1, v_rb_833_);
lean_closure_set(v___f_834_, 2, v_K_822_);
lean_closure_set(v___f_834_, 3, v_e_826_);
lean_closure_set(v___f_834_, 4, v_certs_827_);
lean_closure_set(v___f_834_, 5, v_inst_821_);
lean_closure_set(v___f_834_, 6, v___f_831_);
lean_closure_set(v___f_834_, 7, v_A_824_);
lean_closure_set(v___f_834_, 8, v_B_825_);
v___x_835_ = l_List_all___redArg(v_L_823_, v___f_834_);
return v___x_835_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteFastD___redArg___boxed(lean_object* v_inst_836_, lean_object* v_K_837_, lean_object* v_L_838_, lean_object* v_A_839_, lean_object* v_B_840_, lean_object* v_e_841_, lean_object* v_certs_842_){
_start:
{
uint8_t v_res_843_; lean_object* v_r_844_; 
v_res_843_ = l_DPlan3_splitIteFastD___redArg(v_inst_836_, v_K_837_, v_L_838_, v_A_839_, v_B_840_, v_e_841_, v_certs_842_);
v_r_844_ = lean_box(v_res_843_);
return v_r_844_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_splitIteFastD(lean_object* v_Op_845_, lean_object* v_V_846_, lean_object* v_inst_847_, lean_object* v_K_848_, lean_object* v_L_849_, lean_object* v_A_850_, lean_object* v_B_851_, lean_object* v_e_852_, lean_object* v_certs_853_){
_start:
{
uint8_t v___x_854_; 
v___x_854_ = l_DPlan3_splitIteFastD___redArg(v_inst_847_, v_K_848_, v_L_849_, v_A_850_, v_B_851_, v_e_852_, v_certs_853_);
return v___x_854_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_splitIteFastD___boxed(lean_object* v_Op_855_, lean_object* v_V_856_, lean_object* v_inst_857_, lean_object* v_K_858_, lean_object* v_L_859_, lean_object* v_A_860_, lean_object* v_B_861_, lean_object* v_e_862_, lean_object* v_certs_863_){
_start:
{
uint8_t v_res_864_; lean_object* v_r_865_; 
v_res_864_ = l_DPlan3_splitIteFastD(v_Op_855_, v_V_856_, v_inst_857_, v_K_858_, v_L_859_, v_A_860_, v_B_861_, v_e_862_, v_certs_863_);
v_r_865_ = lean_box(v_res_864_);
return v_r_865_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_DPlan3(uint8_t builtin);
lean_object* initialize_Std_Data_HashSet(uint8_t builtin);
lean_object* initialize_Std_Data_HashMap(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_DPlanIdx(uint8_t builtin) {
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
res = initialize_DPlan3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Std_Data_HashSet(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Std_Data_HashMap(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
