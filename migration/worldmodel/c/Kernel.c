// Lean compiler output
// Module: Kernel
// Imports: public import Init public meta import Init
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
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* lean_array_get_size(lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* l_List_get_x3fInternal___redArg(lean_object*, lean_object*);
lean_object* l_List_getD___redArg(lean_object*, lean_object*, lean_object*);
lean_object* lean_mk_empty_array_with_capacity(lean_object*);
lean_object* l___private_Init_Data_List_Impl_0__List_setTR_go___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_var_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_var_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_app_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_app_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_evalL___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_eval___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_eval(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_evalL(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_substL___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_subst(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_substL(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_sub___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_sub___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_sub(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_sub___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beqL___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beq___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beq___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beqL___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beq(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beq___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_beqL(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_beqL___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_getAt___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_getAt(lean_object*, lean_object*, lean_object*);
static const lean_array_object l_Kernel_replaceAt___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_array_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 246}, .m_size = 0, .m_capacity = 0, .m_data = {}};
static const lean_object* l_Kernel_replaceAt___redArg___closed__0 = (const lean_object*)&l_Kernel_replaceAt___redArg___closed__0_value;
LEAN_EXPORT lean_object* l_Kernel_replaceAt___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_replaceAt(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Kernel_0__Kernel_getAt_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Kernel_0__Kernel_getAt_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkStep___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkTrace___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Kernel_checkEq(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_checkEq___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl___redArg(lean_object* v_x_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_obj_tag_nat(v_x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl___redArg___boxed(lean_object* v_x_3_){
_start:
{
lean_object* v_res_4_; 
v_res_4_ = l_Kernel_Tm_ctorIdx___impl___redArg(v_x_3_);
lean_dec_ref(v_x_3_);
return v_res_4_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl(lean_object* v_Op_5_, lean_object* v_x_6_){
_start:
{
lean_object* v___x_7_; 
v___x_7_ = lean_obj_tag_nat(v_x_6_);
return v___x_7_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorIdx___impl___boxed(lean_object* v_Op_8_, lean_object* v_x_9_){
_start:
{
lean_object* v_res_10_; 
v_res_10_ = l_Kernel_Tm_ctorIdx___impl(v_Op_8_, v_x_9_);
lean_dec_ref(v_x_9_);
return v_res_10_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorElim___redArg(lean_object* v_t_11_, lean_object* v_k_12_){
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
lean_inc(v_a_16_);
lean_dec_ref_known(v_t_11_, 2);
v___x_17_ = lean_apply_2(v_k_12_, v_a_15_, v_a_16_);
return v___x_17_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorElim(lean_object* v_Op_18_, lean_object* v_motive__1_19_, lean_object* v_ctorIdx_20_, lean_object* v_t_21_, lean_object* v_h_22_, lean_object* v_k_23_){
_start:
{
lean_object* v___x_24_; 
v___x_24_ = l_Kernel_Tm_ctorElim___redArg(v_t_21_, v_k_23_);
return v___x_24_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_ctorElim___boxed(lean_object* v_Op_25_, lean_object* v_motive__1_26_, lean_object* v_ctorIdx_27_, lean_object* v_t_28_, lean_object* v_h_29_, lean_object* v_k_30_){
_start:
{
lean_object* v_res_31_; 
v_res_31_ = l_Kernel_Tm_ctorElim(v_Op_25_, v_motive__1_26_, v_ctorIdx_27_, v_t_28_, v_h_29_, v_k_30_);
lean_dec(v_ctorIdx_27_);
return v_res_31_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_var_elim___redArg(lean_object* v_t_32_, lean_object* v_var_33_){
_start:
{
lean_object* v___x_34_; 
v___x_34_ = l_Kernel_Tm_ctorElim___redArg(v_t_32_, v_var_33_);
return v___x_34_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_var_elim(lean_object* v_Op_35_, lean_object* v_motive__1_36_, lean_object* v_t_37_, lean_object* v_h_38_, lean_object* v_var_39_){
_start:
{
lean_object* v___x_40_; 
v___x_40_ = l_Kernel_Tm_ctorElim___redArg(v_t_37_, v_var_39_);
return v___x_40_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_app_elim___redArg(lean_object* v_t_41_, lean_object* v_app_42_){
_start:
{
lean_object* v___x_43_; 
v___x_43_ = l_Kernel_Tm_ctorElim___redArg(v_t_41_, v_app_42_);
return v___x_43_;
}
}
LEAN_EXPORT lean_object* l_Kernel_Tm_app_elim(lean_object* v_Op_44_, lean_object* v_motive__1_45_, lean_object* v_t_46_, lean_object* v_h_47_, lean_object* v_app_48_){
_start:
{
lean_object* v___x_49_; 
v___x_49_ = l_Kernel_Tm_ctorElim___redArg(v_t_46_, v_app_48_);
return v___x_49_;
}
}
LEAN_EXPORT lean_object* l_Kernel_evalL___redArg(lean_object* v_I_50_, lean_object* v_00_u03c1_51_, lean_object* v_x_52_){
_start:
{
if (lean_obj_tag(v_x_52_) == 0)
{
lean_object* v___x_53_; 
lean_dec(v_00_u03c1_51_);
lean_dec(v_I_50_);
v___x_53_ = lean_box(0);
return v___x_53_;
}
else
{
lean_object* v_head_54_; lean_object* v_tail_55_; lean_object* v___x_57_; uint8_t v_isShared_58_; uint8_t v_isSharedCheck_64_; 
v_head_54_ = lean_ctor_get(v_x_52_, 0);
v_tail_55_ = lean_ctor_get(v_x_52_, 1);
v_isSharedCheck_64_ = !lean_is_exclusive(v_x_52_);
if (v_isSharedCheck_64_ == 0)
{
v___x_57_ = v_x_52_;
v_isShared_58_ = v_isSharedCheck_64_;
goto v_resetjp_56_;
}
else
{
lean_inc(v_tail_55_);
lean_inc(v_head_54_);
lean_dec(v_x_52_);
v___x_57_ = lean_box(0);
v_isShared_58_ = v_isSharedCheck_64_;
goto v_resetjp_56_;
}
v_resetjp_56_:
{
lean_object* v___x_59_; lean_object* v___x_60_; lean_object* v___x_62_; 
lean_inc(v_00_u03c1_51_);
lean_inc(v_I_50_);
v___x_59_ = l_Kernel_eval___redArg(v_I_50_, v_00_u03c1_51_, v_head_54_);
v___x_60_ = l_Kernel_evalL___redArg(v_I_50_, v_00_u03c1_51_, v_tail_55_);
if (v_isShared_58_ == 0)
{
lean_ctor_set(v___x_57_, 1, v___x_60_);
lean_ctor_set(v___x_57_, 0, v___x_59_);
v___x_62_ = v___x_57_;
goto v_reusejp_61_;
}
else
{
lean_object* v_reuseFailAlloc_63_; 
v_reuseFailAlloc_63_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_63_, 0, v___x_59_);
lean_ctor_set(v_reuseFailAlloc_63_, 1, v___x_60_);
v___x_62_ = v_reuseFailAlloc_63_;
goto v_reusejp_61_;
}
v_reusejp_61_:
{
return v___x_62_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_eval___redArg(lean_object* v_I_65_, lean_object* v_00_u03c1_66_, lean_object* v_x_67_){
_start:
{
if (lean_obj_tag(v_x_67_) == 0)
{
lean_object* v_a_68_; lean_object* v___x_69_; 
lean_dec(v_I_65_);
v_a_68_ = lean_ctor_get(v_x_67_, 0);
lean_inc(v_a_68_);
lean_dec_ref_known(v_x_67_, 1);
v___x_69_ = lean_apply_1(v_00_u03c1_66_, v_a_68_);
return v___x_69_;
}
else
{
lean_object* v_a_70_; lean_object* v_a_71_; lean_object* v___x_72_; lean_object* v___x_73_; 
v_a_70_ = lean_ctor_get(v_x_67_, 0);
lean_inc(v_a_70_);
v_a_71_ = lean_ctor_get(v_x_67_, 1);
lean_inc(v_a_71_);
lean_dec_ref_known(v_x_67_, 2);
lean_inc(v_I_65_);
v___x_72_ = l_Kernel_evalL___redArg(v_I_65_, v_00_u03c1_66_, v_a_71_);
v___x_73_ = lean_apply_2(v_I_65_, v_a_70_, v___x_72_);
return v___x_73_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_eval(lean_object* v_Op_74_, lean_object* v_V_75_, lean_object* v_I_76_, lean_object* v_00_u03c1_77_, lean_object* v_x_78_){
_start:
{
lean_object* v___x_79_; 
v___x_79_ = l_Kernel_eval___redArg(v_I_76_, v_00_u03c1_77_, v_x_78_);
return v___x_79_;
}
}
LEAN_EXPORT lean_object* l_Kernel_evalL(lean_object* v_Op_80_, lean_object* v_V_81_, lean_object* v_I_82_, lean_object* v_00_u03c1_83_, lean_object* v_x_84_){
_start:
{
lean_object* v___x_85_; 
v___x_85_ = l_Kernel_evalL___redArg(v_I_82_, v_00_u03c1_83_, v_x_84_);
return v___x_85_;
}
}
LEAN_EXPORT lean_object* l_Kernel_substL___redArg(lean_object* v_00_u03c3_86_, lean_object* v_x_87_){
_start:
{
if (lean_obj_tag(v_x_87_) == 0)
{
lean_dec_ref(v_00_u03c3_86_);
return v_x_87_;
}
else
{
lean_object* v_head_88_; lean_object* v_tail_89_; lean_object* v___x_91_; uint8_t v_isShared_92_; uint8_t v_isSharedCheck_98_; 
v_head_88_ = lean_ctor_get(v_x_87_, 0);
v_tail_89_ = lean_ctor_get(v_x_87_, 1);
v_isSharedCheck_98_ = !lean_is_exclusive(v_x_87_);
if (v_isSharedCheck_98_ == 0)
{
v___x_91_ = v_x_87_;
v_isShared_92_ = v_isSharedCheck_98_;
goto v_resetjp_90_;
}
else
{
lean_inc(v_tail_89_);
lean_inc(v_head_88_);
lean_dec(v_x_87_);
v___x_91_ = lean_box(0);
v_isShared_92_ = v_isSharedCheck_98_;
goto v_resetjp_90_;
}
v_resetjp_90_:
{
lean_object* v___x_93_; lean_object* v___x_94_; lean_object* v___x_96_; 
lean_inc_ref(v_00_u03c3_86_);
v___x_93_ = l_Kernel_subst___redArg(v_00_u03c3_86_, v_head_88_);
v___x_94_ = l_Kernel_substL___redArg(v_00_u03c3_86_, v_tail_89_);
if (v_isShared_92_ == 0)
{
lean_ctor_set(v___x_91_, 1, v___x_94_);
lean_ctor_set(v___x_91_, 0, v___x_93_);
v___x_96_ = v___x_91_;
goto v_reusejp_95_;
}
else
{
lean_object* v_reuseFailAlloc_97_; 
v_reuseFailAlloc_97_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_97_, 0, v___x_93_);
lean_ctor_set(v_reuseFailAlloc_97_, 1, v___x_94_);
v___x_96_ = v_reuseFailAlloc_97_;
goto v_reusejp_95_;
}
v_reusejp_95_:
{
return v___x_96_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_subst___redArg(lean_object* v_00_u03c3_99_, lean_object* v_x_100_){
_start:
{
if (lean_obj_tag(v_x_100_) == 0)
{
lean_object* v_a_101_; lean_object* v___x_102_; 
v_a_101_ = lean_ctor_get(v_x_100_, 0);
lean_inc(v_a_101_);
lean_dec_ref_known(v_x_100_, 1);
v___x_102_ = lean_apply_1(v_00_u03c3_99_, v_a_101_);
return v___x_102_;
}
else
{
lean_object* v_a_103_; lean_object* v_a_104_; lean_object* v___x_106_; uint8_t v_isShared_107_; uint8_t v_isSharedCheck_112_; 
v_a_103_ = lean_ctor_get(v_x_100_, 0);
v_a_104_ = lean_ctor_get(v_x_100_, 1);
v_isSharedCheck_112_ = !lean_is_exclusive(v_x_100_);
if (v_isSharedCheck_112_ == 0)
{
v___x_106_ = v_x_100_;
v_isShared_107_ = v_isSharedCheck_112_;
goto v_resetjp_105_;
}
else
{
lean_inc(v_a_104_);
lean_inc(v_a_103_);
lean_dec(v_x_100_);
v___x_106_ = lean_box(0);
v_isShared_107_ = v_isSharedCheck_112_;
goto v_resetjp_105_;
}
v_resetjp_105_:
{
lean_object* v___x_108_; lean_object* v___x_110_; 
v___x_108_ = l_Kernel_substL___redArg(v_00_u03c3_99_, v_a_104_);
if (v_isShared_107_ == 0)
{
lean_ctor_set(v___x_106_, 1, v___x_108_);
v___x_110_ = v___x_106_;
goto v_reusejp_109_;
}
else
{
lean_object* v_reuseFailAlloc_111_; 
v_reuseFailAlloc_111_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_111_, 0, v_a_103_);
lean_ctor_set(v_reuseFailAlloc_111_, 1, v___x_108_);
v___x_110_ = v_reuseFailAlloc_111_;
goto v_reusejp_109_;
}
v_reusejp_109_:
{
return v___x_110_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_subst(lean_object* v_Op_113_, lean_object* v_00_u03c3_114_, lean_object* v_x_115_){
_start:
{
lean_object* v___x_116_; 
v___x_116_ = l_Kernel_subst___redArg(v_00_u03c3_114_, v_x_115_);
return v___x_116_;
}
}
LEAN_EXPORT lean_object* l_Kernel_substL(lean_object* v_Op_117_, lean_object* v_00_u03c3_118_, lean_object* v_x_119_){
_start:
{
lean_object* v___x_120_; 
v___x_120_ = l_Kernel_substL___redArg(v_00_u03c3_118_, v_x_119_);
return v___x_120_;
}
}
LEAN_EXPORT lean_object* l_Kernel_sub___redArg(lean_object* v_l_121_, lean_object* v_i_122_){
_start:
{
lean_object* v___x_123_; lean_object* v___x_124_; 
lean_inc(v_i_122_);
v___x_123_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_123_, 0, v_i_122_);
v___x_124_ = l_List_getD___redArg(v_l_121_, v_i_122_, v___x_123_);
lean_dec_ref_known(v___x_123_, 1);
return v___x_124_;
}
}
LEAN_EXPORT lean_object* l_Kernel_sub___redArg___boxed(lean_object* v_l_125_, lean_object* v_i_126_){
_start:
{
lean_object* v_res_127_; 
v_res_127_ = l_Kernel_sub___redArg(v_l_125_, v_i_126_);
lean_dec(v_l_125_);
return v_res_127_;
}
}
LEAN_EXPORT lean_object* l_Kernel_sub(lean_object* v_Op_128_, lean_object* v_l_129_, lean_object* v_i_130_){
_start:
{
lean_object* v___x_131_; 
v___x_131_ = l_Kernel_sub___redArg(v_l_129_, v_i_130_);
return v___x_131_;
}
}
LEAN_EXPORT lean_object* l_Kernel_sub___boxed(lean_object* v_Op_132_, lean_object* v_l_133_, lean_object* v_i_134_){
_start:
{
lean_object* v_res_135_; 
v_res_135_ = l_Kernel_sub(v_Op_132_, v_l_133_, v_i_134_);
lean_dec(v_l_133_);
return v_res_135_;
}
}
LEAN_EXPORT uint8_t l_Kernel_beqL___redArg(lean_object* v_inst_136_, lean_object* v_x_137_, lean_object* v_x_138_){
_start:
{
if (lean_obj_tag(v_x_137_) == 0)
{
lean_dec_ref(v_inst_136_);
if (lean_obj_tag(v_x_138_) == 0)
{
uint8_t v___x_139_; 
v___x_139_ = 1;
return v___x_139_;
}
else
{
uint8_t v___x_140_; 
lean_dec_ref_known(v_x_138_, 2);
v___x_140_ = 0;
return v___x_140_;
}
}
else
{
if (lean_obj_tag(v_x_138_) == 0)
{
uint8_t v___x_141_; 
lean_dec_ref_known(v_x_137_, 2);
lean_dec_ref(v_inst_136_);
v___x_141_ = 0;
return v___x_141_;
}
else
{
lean_object* v_head_142_; lean_object* v_tail_143_; lean_object* v_head_144_; lean_object* v_tail_145_; uint8_t v___x_146_; 
v_head_142_ = lean_ctor_get(v_x_137_, 0);
lean_inc(v_head_142_);
v_tail_143_ = lean_ctor_get(v_x_137_, 1);
lean_inc(v_tail_143_);
lean_dec_ref_known(v_x_137_, 2);
v_head_144_ = lean_ctor_get(v_x_138_, 0);
lean_inc(v_head_144_);
v_tail_145_ = lean_ctor_get(v_x_138_, 1);
lean_inc(v_tail_145_);
lean_dec_ref_known(v_x_138_, 2);
lean_inc_ref(v_inst_136_);
v___x_146_ = l_Kernel_beq___redArg(v_inst_136_, v_head_142_, v_head_144_);
if (v___x_146_ == 0)
{
lean_dec(v_tail_145_);
lean_dec(v_tail_143_);
lean_dec_ref(v_inst_136_);
return v___x_146_;
}
else
{
v_x_137_ = v_tail_143_;
v_x_138_ = v_tail_145_;
goto _start;
}
}
}
}
}
LEAN_EXPORT uint8_t l_Kernel_beq___redArg(lean_object* v_inst_148_, lean_object* v_x_149_, lean_object* v_x_150_){
_start:
{
if (lean_obj_tag(v_x_149_) == 0)
{
lean_dec_ref(v_inst_148_);
if (lean_obj_tag(v_x_150_) == 0)
{
lean_object* v_a_151_; lean_object* v_a_152_; uint8_t v___x_153_; 
v_a_151_ = lean_ctor_get(v_x_149_, 0);
lean_inc(v_a_151_);
lean_dec_ref_known(v_x_149_, 1);
v_a_152_ = lean_ctor_get(v_x_150_, 0);
lean_inc(v_a_152_);
lean_dec_ref_known(v_x_150_, 1);
v___x_153_ = lean_nat_dec_eq(v_a_151_, v_a_152_);
lean_dec(v_a_152_);
lean_dec(v_a_151_);
return v___x_153_;
}
else
{
uint8_t v___x_154_; 
lean_dec_ref_known(v_x_150_, 2);
lean_dec_ref_known(v_x_149_, 1);
v___x_154_ = 0;
return v___x_154_;
}
}
else
{
if (lean_obj_tag(v_x_150_) == 0)
{
uint8_t v___x_155_; 
lean_dec_ref_known(v_x_150_, 1);
lean_dec_ref_known(v_x_149_, 2);
lean_dec_ref(v_inst_148_);
v___x_155_ = 0;
return v___x_155_;
}
else
{
lean_object* v_a_156_; lean_object* v_a_157_; lean_object* v_a_158_; lean_object* v_a_159_; lean_object* v___x_160_; uint8_t v___x_161_; 
v_a_156_ = lean_ctor_get(v_x_149_, 0);
lean_inc(v_a_156_);
v_a_157_ = lean_ctor_get(v_x_149_, 1);
lean_inc(v_a_157_);
lean_dec_ref_known(v_x_149_, 2);
v_a_158_ = lean_ctor_get(v_x_150_, 0);
lean_inc(v_a_158_);
v_a_159_ = lean_ctor_get(v_x_150_, 1);
lean_inc(v_a_159_);
lean_dec_ref_known(v_x_150_, 2);
lean_inc_ref(v_inst_148_);
v___x_160_ = lean_apply_2(v_inst_148_, v_a_156_, v_a_158_);
v___x_161_ = lean_unbox(v___x_160_);
if (v___x_161_ == 0)
{
uint8_t v___x_162_; 
lean_dec(v_a_159_);
lean_dec(v_a_157_);
lean_dec_ref(v_inst_148_);
v___x_162_ = lean_unbox(v___x_160_);
return v___x_162_;
}
else
{
uint8_t v___x_163_; 
v___x_163_ = l_Kernel_beqL___redArg(v_inst_148_, v_a_157_, v_a_159_);
return v___x_163_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_beq___redArg___boxed(lean_object* v_inst_164_, lean_object* v_x_165_, lean_object* v_x_166_){
_start:
{
uint8_t v_res_167_; lean_object* v_r_168_; 
v_res_167_ = l_Kernel_beq___redArg(v_inst_164_, v_x_165_, v_x_166_);
v_r_168_ = lean_box(v_res_167_);
return v_r_168_;
}
}
LEAN_EXPORT lean_object* l_Kernel_beqL___redArg___boxed(lean_object* v_inst_169_, lean_object* v_x_170_, lean_object* v_x_171_){
_start:
{
uint8_t v_res_172_; lean_object* v_r_173_; 
v_res_172_ = l_Kernel_beqL___redArg(v_inst_169_, v_x_170_, v_x_171_);
v_r_173_ = lean_box(v_res_172_);
return v_r_173_;
}
}
LEAN_EXPORT uint8_t l_Kernel_beq(lean_object* v_Op_174_, lean_object* v_inst_175_, lean_object* v_x_176_, lean_object* v_x_177_){
_start:
{
uint8_t v___x_178_; 
v___x_178_ = l_Kernel_beq___redArg(v_inst_175_, v_x_176_, v_x_177_);
return v___x_178_;
}
}
LEAN_EXPORT lean_object* l_Kernel_beq___boxed(lean_object* v_Op_179_, lean_object* v_inst_180_, lean_object* v_x_181_, lean_object* v_x_182_){
_start:
{
uint8_t v_res_183_; lean_object* v_r_184_; 
v_res_183_ = l_Kernel_beq(v_Op_179_, v_inst_180_, v_x_181_, v_x_182_);
v_r_184_ = lean_box(v_res_183_);
return v_r_184_;
}
}
LEAN_EXPORT uint8_t l_Kernel_beqL(lean_object* v_Op_185_, lean_object* v_inst_186_, lean_object* v_x_187_, lean_object* v_x_188_){
_start:
{
uint8_t v___x_189_; 
v___x_189_ = l_Kernel_beqL___redArg(v_inst_186_, v_x_187_, v_x_188_);
return v___x_189_;
}
}
LEAN_EXPORT lean_object* l_Kernel_beqL___boxed(lean_object* v_Op_190_, lean_object* v_inst_191_, lean_object* v_x_192_, lean_object* v_x_193_){
_start:
{
uint8_t v_res_194_; lean_object* v_r_195_; 
v_res_194_ = l_Kernel_beqL(v_Op_190_, v_inst_191_, v_x_192_, v_x_193_);
v_r_195_ = lean_box(v_res_194_);
return v_r_195_;
}
}
LEAN_EXPORT lean_object* l_Kernel_getAt___redArg(lean_object* v_x_196_, lean_object* v_x_197_){
_start:
{
if (lean_obj_tag(v_x_197_) == 0)
{
lean_object* v___x_198_; 
v___x_198_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_198_, 0, v_x_196_);
return v___x_198_;
}
else
{
if (lean_obj_tag(v_x_196_) == 0)
{
lean_object* v___x_199_; 
lean_dec_ref_known(v_x_196_, 1);
lean_dec_ref_known(v_x_197_, 2);
v___x_199_ = lean_box(0);
return v___x_199_;
}
else
{
lean_object* v_head_200_; lean_object* v_tail_201_; lean_object* v_a_202_; lean_object* v___x_203_; 
v_head_200_ = lean_ctor_get(v_x_197_, 0);
lean_inc(v_head_200_);
v_tail_201_ = lean_ctor_get(v_x_197_, 1);
lean_inc(v_tail_201_);
lean_dec_ref_known(v_x_197_, 2);
v_a_202_ = lean_ctor_get(v_x_196_, 1);
lean_inc(v_a_202_);
lean_dec_ref_known(v_x_196_, 2);
v___x_203_ = l_List_get_x3fInternal___redArg(v_a_202_, v_head_200_);
lean_dec(v_a_202_);
if (lean_obj_tag(v___x_203_) == 0)
{
lean_dec(v_tail_201_);
return v___x_203_;
}
else
{
lean_object* v_val_204_; 
v_val_204_ = lean_ctor_get(v___x_203_, 0);
lean_inc(v_val_204_);
lean_dec_ref_known(v___x_203_, 1);
v_x_196_ = v_val_204_;
v_x_197_ = v_tail_201_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_getAt(lean_object* v_Op_206_, lean_object* v_x_207_, lean_object* v_x_208_){
_start:
{
lean_object* v___x_209_; 
v___x_209_ = l_Kernel_getAt___redArg(v_x_207_, v_x_208_);
return v___x_209_;
}
}
LEAN_EXPORT lean_object* l_Kernel_replaceAt___redArg(lean_object* v_x_212_, lean_object* v_x_213_, lean_object* v_x_214_){
_start:
{
if (lean_obj_tag(v_x_213_) == 0)
{
lean_object* v___x_215_; 
lean_dec_ref(v_x_212_);
v___x_215_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_215_, 0, v_x_214_);
return v___x_215_;
}
else
{
if (lean_obj_tag(v_x_212_) == 0)
{
lean_object* v___x_216_; 
lean_dec_ref_known(v_x_212_, 1);
lean_dec_ref_known(v_x_213_, 2);
lean_dec_ref(v_x_214_);
v___x_216_ = lean_box(0);
return v___x_216_;
}
else
{
lean_object* v_head_217_; lean_object* v_tail_218_; lean_object* v_a_219_; lean_object* v_a_220_; lean_object* v___x_222_; uint8_t v_isShared_223_; uint8_t v_isSharedCheck_240_; 
v_head_217_ = lean_ctor_get(v_x_213_, 0);
lean_inc(v_head_217_);
v_tail_218_ = lean_ctor_get(v_x_213_, 1);
lean_inc(v_tail_218_);
lean_dec_ref_known(v_x_213_, 2);
v_a_219_ = lean_ctor_get(v_x_212_, 0);
v_a_220_ = lean_ctor_get(v_x_212_, 1);
v_isSharedCheck_240_ = !lean_is_exclusive(v_x_212_);
if (v_isSharedCheck_240_ == 0)
{
v___x_222_ = v_x_212_;
v_isShared_223_ = v_isSharedCheck_240_;
goto v_resetjp_221_;
}
else
{
lean_inc(v_a_220_);
lean_inc(v_a_219_);
lean_dec(v_x_212_);
v___x_222_ = lean_box(0);
v_isShared_223_ = v_isSharedCheck_240_;
goto v_resetjp_221_;
}
v_resetjp_221_:
{
lean_object* v___x_224_; 
lean_inc(v_head_217_);
v___x_224_ = l_List_get_x3fInternal___redArg(v_a_220_, v_head_217_);
if (lean_obj_tag(v___x_224_) == 0)
{
lean_del_object(v___x_222_);
lean_dec(v_a_220_);
lean_dec(v_a_219_);
lean_dec(v_tail_218_);
lean_dec(v_head_217_);
lean_dec_ref(v_x_214_);
return v___x_224_;
}
else
{
lean_object* v_val_225_; lean_object* v___x_226_; 
v_val_225_ = lean_ctor_get(v___x_224_, 0);
lean_inc(v_val_225_);
lean_dec_ref_known(v___x_224_, 1);
v___x_226_ = l_Kernel_replaceAt___redArg(v_val_225_, v_tail_218_, v_x_214_);
if (lean_obj_tag(v___x_226_) == 0)
{
lean_del_object(v___x_222_);
lean_dec(v_a_220_);
lean_dec(v_a_219_);
lean_dec(v_head_217_);
return v___x_226_;
}
else
{
lean_object* v_val_227_; lean_object* v___x_229_; uint8_t v_isShared_230_; uint8_t v_isSharedCheck_239_; 
v_val_227_ = lean_ctor_get(v___x_226_, 0);
v_isSharedCheck_239_ = !lean_is_exclusive(v___x_226_);
if (v_isSharedCheck_239_ == 0)
{
v___x_229_ = v___x_226_;
v_isShared_230_ = v_isSharedCheck_239_;
goto v_resetjp_228_;
}
else
{
lean_inc(v_val_227_);
lean_dec(v___x_226_);
v___x_229_ = lean_box(0);
v_isShared_230_ = v_isSharedCheck_239_;
goto v_resetjp_228_;
}
v_resetjp_228_:
{
lean_object* v___x_231_; lean_object* v___x_232_; lean_object* v___x_234_; 
v___x_231_ = ((lean_object*)(l_Kernel_replaceAt___redArg___closed__0));
lean_inc(v_a_220_);
v___x_232_ = l___private_Init_Data_List_Impl_0__List_setTR_go___redArg(v_a_220_, v_val_227_, v_a_220_, v_head_217_, v___x_231_);
lean_dec(v_a_220_);
if (v_isShared_223_ == 0)
{
lean_ctor_set(v___x_222_, 1, v___x_232_);
v___x_234_ = v___x_222_;
goto v_reusejp_233_;
}
else
{
lean_object* v_reuseFailAlloc_238_; 
v_reuseFailAlloc_238_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_238_, 0, v_a_219_);
lean_ctor_set(v_reuseFailAlloc_238_, 1, v___x_232_);
v___x_234_ = v_reuseFailAlloc_238_;
goto v_reusejp_233_;
}
v_reusejp_233_:
{
lean_object* v___x_236_; 
if (v_isShared_230_ == 0)
{
lean_ctor_set(v___x_229_, 0, v___x_234_);
v___x_236_ = v___x_229_;
goto v_reusejp_235_;
}
else
{
lean_object* v_reuseFailAlloc_237_; 
v_reuseFailAlloc_237_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_237_, 0, v___x_234_);
v___x_236_ = v_reuseFailAlloc_237_;
goto v_reusejp_235_;
}
v_reusejp_235_:
{
return v___x_236_;
}
}
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_replaceAt(lean_object* v_Op_241_, lean_object* v_x_242_, lean_object* v_x_243_, lean_object* v_x_244_){
_start:
{
lean_object* v___x_245_; 
v___x_245_ = l_Kernel_replaceAt___redArg(v_x_242_, v_x_243_, v_x_244_);
return v___x_245_;
}
}
LEAN_EXPORT lean_object* l___private_Kernel_0__Kernel_getAt_match__1_splitter___redArg(lean_object* v_x_246_, lean_object* v_h__1_247_, lean_object* v_h__2_248_){
_start:
{
if (lean_obj_tag(v_x_246_) == 0)
{
lean_object* v___x_249_; lean_object* v___x_250_; 
lean_dec(v_h__2_248_);
v___x_249_ = lean_box(0);
v___x_250_ = lean_apply_1(v_h__1_247_, v___x_249_);
return v___x_250_;
}
else
{
lean_object* v_val_251_; lean_object* v___x_252_; 
lean_dec(v_h__1_247_);
v_val_251_ = lean_ctor_get(v_x_246_, 0);
lean_inc(v_val_251_);
lean_dec_ref_known(v_x_246_, 1);
v___x_252_ = lean_apply_1(v_h__2_248_, v_val_251_);
return v___x_252_;
}
}
}
LEAN_EXPORT lean_object* l___private_Kernel_0__Kernel_getAt_match__1_splitter(lean_object* v_Op_253_, lean_object* v_motive_254_, lean_object* v_x_255_, lean_object* v_h__1_256_, lean_object* v_h__2_257_){
_start:
{
if (lean_obj_tag(v_x_255_) == 0)
{
lean_object* v___x_258_; lean_object* v___x_259_; 
lean_dec(v_h__2_257_);
v___x_258_ = lean_box(0);
v___x_259_ = lean_apply_1(v_h__1_256_, v___x_258_);
return v___x_259_;
}
else
{
lean_object* v_val_260_; lean_object* v___x_261_; 
lean_dec(v_h__1_256_);
v_val_260_ = lean_ctor_get(v_x_255_, 0);
lean_inc(v_val_260_);
lean_dec_ref_known(v_x_255_, 1);
v___x_261_ = lean_apply_1(v_h__2_257_, v_val_260_);
return v___x_261_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___redArg(lean_object* v_inst_262_, lean_object* v_R_263_, lean_object* v_t_264_, lean_object* v_st_265_){
_start:
{
lean_object* v_rule_266_; uint8_t v_fwd_267_; lean_object* v_00_u03c3_268_; lean_object* v_path_269_; lean_object* v___x_270_; uint8_t v___x_271_; 
v_rule_266_ = lean_ctor_get(v_st_265_, 0);
lean_inc(v_rule_266_);
v_fwd_267_ = lean_ctor_get_uint8(v_st_265_, sizeof(void*)*3);
v_00_u03c3_268_ = lean_ctor_get(v_st_265_, 1);
lean_inc(v_00_u03c3_268_);
v_path_269_ = lean_ctor_get(v_st_265_, 2);
lean_inc(v_path_269_);
lean_dec_ref(v_st_265_);
v___x_270_ = lean_array_get_size(v_R_263_);
v___x_271_ = lean_nat_dec_lt(v_rule_266_, v___x_270_);
if (v___x_271_ == 0)
{
lean_object* v___x_272_; 
lean_dec(v_path_269_);
lean_dec(v_00_u03c3_268_);
lean_dec(v_rule_266_);
lean_dec_ref(v_t_264_);
lean_dec_ref(v_inst_262_);
v___x_272_ = lean_box(0);
return v___x_272_;
}
else
{
lean_object* v___x_273_; lean_object* v___y_275_; lean_object* v___y_276_; lean_object* v___y_290_; 
v___x_273_ = lean_array_fget_borrowed(v_R_263_, v_rule_266_);
lean_dec(v_rule_266_);
if (v_fwd_267_ == 0)
{
lean_object* v_rhs_293_; 
v_rhs_293_ = lean_ctor_get(v___x_273_, 1);
lean_inc_ref(v_rhs_293_);
v___y_290_ = v_rhs_293_;
goto v___jp_289_;
}
else
{
lean_object* v_lhs_294_; 
v_lhs_294_ = lean_ctor_get(v___x_273_, 0);
lean_inc_ref(v_lhs_294_);
v___y_290_ = v_lhs_294_;
goto v___jp_289_;
}
v___jp_274_:
{
lean_object* v_chk_277_; lean_object* v___x_278_; uint8_t v___x_279_; 
v_chk_277_ = lean_ctor_get(v___x_273_, 2);
lean_inc_ref(v_chk_277_);
lean_inc(v_00_u03c3_268_);
v___x_278_ = lean_apply_1(v_chk_277_, v_00_u03c3_268_);
v___x_279_ = lean_unbox(v___x_278_);
if (v___x_279_ == 0)
{
lean_object* v___x_280_; 
lean_dec_ref(v___y_276_);
lean_dec_ref(v___y_275_);
lean_dec(v_path_269_);
lean_dec(v_00_u03c3_268_);
lean_dec_ref(v_t_264_);
lean_dec_ref(v_inst_262_);
v___x_280_ = lean_box(0);
return v___x_280_;
}
else
{
lean_object* v___x_281_; 
lean_inc(v_path_269_);
lean_inc_ref(v_t_264_);
v___x_281_ = l_Kernel_getAt___redArg(v_t_264_, v_path_269_);
if (lean_obj_tag(v___x_281_) == 0)
{
lean_dec_ref(v___y_276_);
lean_dec_ref(v___y_275_);
lean_dec(v_path_269_);
lean_dec(v_00_u03c3_268_);
lean_dec_ref(v_t_264_);
lean_dec_ref(v_inst_262_);
return v___x_281_;
}
else
{
lean_object* v_val_282_; lean_object* v___x_283_; lean_object* v___x_284_; uint8_t v___x_285_; 
v_val_282_ = lean_ctor_get(v___x_281_, 0);
lean_inc(v_val_282_);
lean_dec_ref_known(v___x_281_, 1);
v___x_283_ = lean_alloc_closure((void*)(l_Kernel_sub___boxed), 3, 2);
lean_closure_set(v___x_283_, 0, lean_box(0));
lean_closure_set(v___x_283_, 1, v_00_u03c3_268_);
lean_inc_ref(v___x_283_);
v___x_284_ = l_Kernel_subst___redArg(v___x_283_, v___y_275_);
v___x_285_ = l_Kernel_beq___redArg(v_inst_262_, v_val_282_, v___x_284_);
if (v___x_285_ == 0)
{
lean_object* v___x_286_; 
lean_dec_ref(v___x_283_);
lean_dec_ref(v___y_276_);
lean_dec(v_path_269_);
lean_dec_ref(v_t_264_);
v___x_286_ = lean_box(0);
return v___x_286_;
}
else
{
lean_object* v___x_287_; lean_object* v___x_288_; 
v___x_287_ = l_Kernel_subst___redArg(v___x_283_, v___y_276_);
v___x_288_ = l_Kernel_replaceAt___redArg(v_t_264_, v_path_269_, v___x_287_);
return v___x_288_;
}
}
}
}
v___jp_289_:
{
if (v_fwd_267_ == 0)
{
lean_object* v_lhs_291_; 
v_lhs_291_ = lean_ctor_get(v___x_273_, 0);
lean_inc_ref(v_lhs_291_);
v___y_275_ = v___y_290_;
v___y_276_ = v_lhs_291_;
goto v___jp_274_;
}
else
{
lean_object* v_rhs_292_; 
v_rhs_292_ = lean_ctor_get(v___x_273_, 1);
lean_inc_ref(v_rhs_292_);
v___y_275_ = v___y_290_;
v___y_276_ = v_rhs_292_;
goto v___jp_274_;
}
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___redArg___boxed(lean_object* v_inst_295_, lean_object* v_R_296_, lean_object* v_t_297_, lean_object* v_st_298_){
_start:
{
lean_object* v_res_299_; 
v_res_299_ = l_Kernel_checkStep___redArg(v_inst_295_, v_R_296_, v_t_297_, v_st_298_);
lean_dec_ref(v_R_296_);
return v_res_299_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep(lean_object* v_Op_300_, lean_object* v_V_301_, lean_object* v_inst_302_, lean_object* v_Th_303_, lean_object* v_R_304_, lean_object* v_t_305_, lean_object* v_st_306_){
_start:
{
lean_object* v___x_307_; 
v___x_307_ = l_Kernel_checkStep___redArg(v_inst_302_, v_R_304_, v_t_305_, v_st_306_);
return v___x_307_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkStep___boxed(lean_object* v_Op_308_, lean_object* v_V_309_, lean_object* v_inst_310_, lean_object* v_Th_311_, lean_object* v_R_312_, lean_object* v_t_313_, lean_object* v_st_314_){
_start:
{
lean_object* v_res_315_; 
v_res_315_ = l_Kernel_checkStep(v_Op_308_, v_V_309_, v_inst_310_, v_Th_311_, v_R_312_, v_t_313_, v_st_314_);
lean_dec_ref(v_R_312_);
lean_dec(v_Th_311_);
return v_res_315_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___redArg(lean_object* v_inst_316_, lean_object* v_R_317_, lean_object* v_x_318_, lean_object* v_x_319_){
_start:
{
if (lean_obj_tag(v_x_319_) == 0)
{
lean_object* v___x_320_; 
lean_dec_ref(v_inst_316_);
v___x_320_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_320_, 0, v_x_318_);
return v___x_320_;
}
else
{
lean_object* v_head_321_; lean_object* v_tail_322_; lean_object* v___x_323_; 
v_head_321_ = lean_ctor_get(v_x_319_, 0);
lean_inc(v_head_321_);
v_tail_322_ = lean_ctor_get(v_x_319_, 1);
lean_inc(v_tail_322_);
lean_dec_ref_known(v_x_319_, 2);
lean_inc_ref(v_inst_316_);
v___x_323_ = l_Kernel_checkStep___redArg(v_inst_316_, v_R_317_, v_x_318_, v_head_321_);
if (lean_obj_tag(v___x_323_) == 0)
{
lean_dec(v_tail_322_);
lean_dec_ref(v_inst_316_);
return v___x_323_;
}
else
{
lean_object* v_val_324_; 
v_val_324_ = lean_ctor_get(v___x_323_, 0);
lean_inc(v_val_324_);
lean_dec_ref_known(v___x_323_, 1);
v_x_318_ = v_val_324_;
v_x_319_ = v_tail_322_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___redArg___boxed(lean_object* v_inst_326_, lean_object* v_R_327_, lean_object* v_x_328_, lean_object* v_x_329_){
_start:
{
lean_object* v_res_330_; 
v_res_330_ = l_Kernel_checkTrace___redArg(v_inst_326_, v_R_327_, v_x_328_, v_x_329_);
lean_dec_ref(v_R_327_);
return v_res_330_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace(lean_object* v_Op_331_, lean_object* v_V_332_, lean_object* v_inst_333_, lean_object* v_Th_334_, lean_object* v_R_335_, lean_object* v_x_336_, lean_object* v_x_337_){
_start:
{
lean_object* v___x_338_; 
v___x_338_ = l_Kernel_checkTrace___redArg(v_inst_333_, v_R_335_, v_x_336_, v_x_337_);
return v___x_338_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkTrace___boxed(lean_object* v_Op_339_, lean_object* v_V_340_, lean_object* v_inst_341_, lean_object* v_Th_342_, lean_object* v_R_343_, lean_object* v_x_344_, lean_object* v_x_345_){
_start:
{
lean_object* v_res_346_; 
v_res_346_ = l_Kernel_checkTrace(v_Op_339_, v_V_340_, v_inst_341_, v_Th_342_, v_R_343_, v_x_344_, v_x_345_);
lean_dec_ref(v_R_343_);
lean_dec(v_Th_342_);
return v_res_346_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq___redArg(lean_object* v_inst_347_, lean_object* v_R_348_, lean_object* v_t1_349_, lean_object* v_t2_350_, lean_object* v_sts_351_){
_start:
{
lean_object* v___x_352_; 
lean_inc_ref(v_inst_347_);
v___x_352_ = l_Kernel_checkTrace___redArg(v_inst_347_, v_R_348_, v_t1_349_, v_sts_351_);
if (lean_obj_tag(v___x_352_) == 0)
{
uint8_t v___x_353_; 
lean_dec_ref(v_t2_350_);
lean_dec_ref(v_inst_347_);
v___x_353_ = 0;
return v___x_353_;
}
else
{
lean_object* v_val_354_; uint8_t v___x_355_; 
v_val_354_ = lean_ctor_get(v___x_352_, 0);
lean_inc(v_val_354_);
lean_dec_ref_known(v___x_352_, 1);
v___x_355_ = l_Kernel_beq___redArg(v_inst_347_, v_val_354_, v_t2_350_);
return v___x_355_;
}
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___redArg___boxed(lean_object* v_inst_356_, lean_object* v_R_357_, lean_object* v_t1_358_, lean_object* v_t2_359_, lean_object* v_sts_360_){
_start:
{
uint8_t v_res_361_; lean_object* v_r_362_; 
v_res_361_ = l_Kernel_checkEq___redArg(v_inst_356_, v_R_357_, v_t1_358_, v_t2_359_, v_sts_360_);
lean_dec_ref(v_R_357_);
v_r_362_ = lean_box(v_res_361_);
return v_r_362_;
}
}
LEAN_EXPORT uint8_t l_Kernel_checkEq(lean_object* v_Op_363_, lean_object* v_V_364_, lean_object* v_inst_365_, lean_object* v_Th_366_, lean_object* v_R_367_, lean_object* v_t1_368_, lean_object* v_t2_369_, lean_object* v_sts_370_){
_start:
{
uint8_t v___x_371_; 
v___x_371_ = l_Kernel_checkEq___redArg(v_inst_365_, v_R_367_, v_t1_368_, v_t2_369_, v_sts_370_);
return v___x_371_;
}
}
LEAN_EXPORT lean_object* l_Kernel_checkEq___boxed(lean_object* v_Op_372_, lean_object* v_V_373_, lean_object* v_inst_374_, lean_object* v_Th_375_, lean_object* v_R_376_, lean_object* v_t1_377_, lean_object* v_t2_378_, lean_object* v_sts_379_){
_start:
{
uint8_t v_res_380_; lean_object* v_r_381_; 
v_res_380_ = l_Kernel_checkEq(v_Op_372_, v_V_373_, v_inst_374_, v_Th_375_, v_R_376_, v_t1_377_, v_t2_378_, v_sts_379_);
lean_dec_ref(v_R_376_);
lean_dec(v_Th_375_);
v_r_381_ = lean_box(v_res_380_);
return v_r_381_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Kernel(uint8_t builtin) {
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
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
