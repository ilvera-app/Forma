// Lean compiler output
// Module: Bridge3
// Imports: public import Init public meta import Init public import Kernel public import TmLang public import Loose3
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
lean_object* l_Kernel_subst___redArg(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
uint8_t l_Kernel_checkEq___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_World3_wr___redArg(lean_object*);
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
uint8_t l_List_all___redArg(lean_object*, lean_object*);
lean_object* l_TmLang_lang___redArg(lean_object*, lean_object*);
lean_object* l_World3_rd(lean_object*, lean_object*);
uint8_t l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(lean_object*, lean_object*);
uint8_t l_Kernel_beq___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_G___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_G(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_th___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_th___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_th(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_th___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_Calc_check___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_Calc_check(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_updT___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_updT___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_updT(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_updT___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_sym___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_sym(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_init___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_init(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_certFor___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_certFor___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_certFor(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_certFor___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0___boxed(lean_object*, lean_object*, lean_object*);
static const lean_closure_object l_Bridge3_checkMove___redArg___lam__0___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Bridge3_init, .m_arity = 2, .m_num_fixed = 1, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))} };
static const lean_object* l_Bridge3_checkMove___redArg___lam__0___closed__0 = (const lean_object*)&l_Bridge3_checkMove___redArg___lam__0___closed__0_value;
LEAN_EXPORT uint8_t l_Bridge3_checkMove___redArg___lam__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_checkMove___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_checkMove___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_checkMove___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_checkMove(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_checkMove___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Bridge3_indepB_spec__1(lean_object*, lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Bridge3_indepB_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Bridge3_indepB_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Bridge3_indepB_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_indepB___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_indepB___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_indepB(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_indepB___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_raceFreeB___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_raceFreeB___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_raceFreeB(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_raceFreeB___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_moveOK___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_moveOK___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_moveOK(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_moveOK___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_moveRec___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_moveRec(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__3_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__3_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__3_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_moveOK2___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_moveOK2___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge3_moveOK2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_moveOK2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge3_Calc_G___redArg(lean_object* v_K_1_){
_start:
{
lean_object* v_I_2_; lean_object* v_isZero_3_; lean_object* v___x_4_; 
v_I_2_ = lean_ctor_get(v_K_1_, 0);
lean_inc(v_I_2_);
v_isZero_3_ = lean_ctor_get(v_K_1_, 1);
lean_inc_ref(v_isZero_3_);
lean_dec_ref(v_K_1_);
v___x_4_ = l_TmLang_lang___redArg(v_I_2_, v_isZero_3_);
return v___x_4_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_G(lean_object* v_Op_5_, lean_object* v_V_6_, lean_object* v_K_7_){
_start:
{
lean_object* v___x_8_; 
v___x_8_ = l_Bridge3_Calc_G___redArg(v_K_7_);
return v___x_8_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_th___redArg(lean_object* v_K_9_){
_start:
{
lean_object* v_I_10_; 
v_I_10_ = lean_ctor_get(v_K_9_, 0);
lean_inc(v_I_10_);
return v_I_10_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_th___redArg___boxed(lean_object* v_K_11_){
_start:
{
lean_object* v_res_12_; 
v_res_12_ = l_Bridge3_Calc_th___redArg(v_K_11_);
lean_dec_ref(v_K_11_);
return v_res_12_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_th(lean_object* v_Op_13_, lean_object* v_V_14_, lean_object* v_K_15_){
_start:
{
lean_object* v_I_16_; 
v_I_16_ = lean_ctor_get(v_K_15_, 0);
lean_inc(v_I_16_);
return v_I_16_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_th___boxed(lean_object* v_Op_17_, lean_object* v_V_18_, lean_object* v_K_19_){
_start:
{
lean_object* v_res_20_; 
v_res_20_ = l_Bridge3_Calc_th(v_Op_17_, v_V_18_, v_K_19_);
lean_dec_ref(v_K_19_);
return v_res_20_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_Calc_check___redArg(lean_object* v_inst_21_, lean_object* v_K_22_, lean_object* v_t1_23_, lean_object* v_t2_24_, lean_object* v_sts_25_){
_start:
{
lean_object* v_R_26_; uint8_t v___x_27_; 
v_R_26_ = lean_ctor_get(v_K_22_, 2);
v___x_27_ = l_Kernel_checkEq___redArg(v_inst_21_, v_R_26_, v_t1_23_, v_t2_24_, v_sts_25_);
return v___x_27_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___redArg___boxed(lean_object* v_inst_28_, lean_object* v_K_29_, lean_object* v_t1_30_, lean_object* v_t2_31_, lean_object* v_sts_32_){
_start:
{
uint8_t v_res_33_; lean_object* v_r_34_; 
v_res_33_ = l_Bridge3_Calc_check___redArg(v_inst_28_, v_K_29_, v_t1_30_, v_t2_31_, v_sts_32_);
lean_dec_ref(v_K_29_);
v_r_34_ = lean_box(v_res_33_);
return v_r_34_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_Calc_check(lean_object* v_Op_35_, lean_object* v_V_36_, lean_object* v_inst_37_, lean_object* v_K_38_, lean_object* v_t1_39_, lean_object* v_t2_40_, lean_object* v_sts_41_){
_start:
{
uint8_t v___x_42_; 
v___x_42_ = l_Bridge3_Calc_check___redArg(v_inst_37_, v_K_38_, v_t1_39_, v_t2_40_, v_sts_41_);
return v___x_42_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_Calc_check___boxed(lean_object* v_Op_43_, lean_object* v_V_44_, lean_object* v_inst_45_, lean_object* v_K_46_, lean_object* v_t1_47_, lean_object* v_t2_48_, lean_object* v_sts_49_){
_start:
{
uint8_t v_res_50_; lean_object* v_r_51_; 
v_res_50_ = l_Bridge3_Calc_check(v_Op_43_, v_V_44_, v_inst_45_, v_K_46_, v_t1_47_, v_t2_48_, v_sts_49_);
lean_dec_ref(v_K_46_);
v_r_51_ = lean_box(v_res_50_);
return v_r_51_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_updT___redArg(lean_object* v_00_u03c3_52_, lean_object* v_c_53_, lean_object* v_t_54_, lean_object* v_k_55_){
_start:
{
uint8_t v___x_56_; 
v___x_56_ = lean_nat_dec_eq(v_k_55_, v_c_53_);
if (v___x_56_ == 0)
{
lean_object* v___x_57_; 
v___x_57_ = lean_apply_1(v_00_u03c3_52_, v_k_55_);
return v___x_57_;
}
else
{
lean_dec(v_k_55_);
lean_dec_ref(v_00_u03c3_52_);
lean_inc_ref(v_t_54_);
return v_t_54_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_updT___redArg___boxed(lean_object* v_00_u03c3_58_, lean_object* v_c_59_, lean_object* v_t_60_, lean_object* v_k_61_){
_start:
{
lean_object* v_res_62_; 
v_res_62_ = l_Bridge3_updT___redArg(v_00_u03c3_58_, v_c_59_, v_t_60_, v_k_61_);
lean_dec_ref(v_t_60_);
lean_dec(v_c_59_);
return v_res_62_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_updT(lean_object* v_Op_63_, lean_object* v_00_u03c3_64_, lean_object* v_c_65_, lean_object* v_t_66_, lean_object* v_k_67_){
_start:
{
lean_object* v___x_68_; 
v___x_68_ = l_Bridge3_updT___redArg(v_00_u03c3_64_, v_c_65_, v_t_66_, v_k_67_);
return v___x_68_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_updT___boxed(lean_object* v_Op_69_, lean_object* v_00_u03c3_70_, lean_object* v_c_71_, lean_object* v_t_72_, lean_object* v_k_73_){
_start:
{
lean_object* v_res_74_; 
v_res_74_ = l_Bridge3_updT(v_Op_69_, v_00_u03c3_70_, v_c_71_, v_t_72_, v_k_73_);
lean_dec_ref(v_t_72_);
lean_dec(v_c_71_);
return v_res_74_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_sym___redArg(lean_object* v_K_75_, lean_object* v_x_76_, lean_object* v_x_77_, lean_object* v_a_78_){
_start:
{
lean_object* v_p_80_; lean_object* v_q_81_; lean_object* v_00_u03c3_82_; lean_object* v___y_83_; 
switch(lean_obj_tag(v_x_76_))
{
case 0:
{
lean_object* v___x_86_; 
lean_dec_ref(v_K_75_);
v___x_86_ = lean_apply_1(v_x_77_, v_a_78_);
return v___x_86_;
}
case 1:
{
lean_object* v_a_87_; lean_object* v_a_88_; lean_object* v___x_89_; lean_object* v___x_90_; 
lean_dec_ref(v_K_75_);
v_a_87_ = lean_ctor_get(v_x_76_, 0);
lean_inc(v_a_87_);
v_a_88_ = lean_ctor_get(v_x_76_, 1);
lean_inc(v_a_88_);
lean_dec_ref_known(v_x_76_, 2);
lean_inc_ref(v_x_77_);
v___x_89_ = l_Kernel_subst___redArg(v_x_77_, v_a_88_);
v___x_90_ = l_Bridge3_updT___redArg(v_x_77_, v_a_87_, v___x_89_, v_a_78_);
lean_dec_ref(v___x_89_);
lean_dec(v_a_87_);
return v___x_90_;
}
case 2:
{
lean_object* v_a_91_; lean_object* v_a_92_; lean_object* v_const_93_; lean_object* v___x_94_; lean_object* v___x_95_; 
v_a_91_ = lean_ctor_get(v_x_76_, 0);
lean_inc(v_a_91_);
v_a_92_ = lean_ctor_get(v_x_76_, 1);
lean_inc(v_a_92_);
lean_dec_ref_known(v_x_76_, 2);
v_const_93_ = lean_ctor_get(v_K_75_, 4);
lean_inc_ref(v_const_93_);
lean_dec_ref(v_K_75_);
v___x_94_ = lean_apply_1(v_const_93_, v_a_92_);
v___x_95_ = l_Bridge3_updT___redArg(v_x_77_, v_a_91_, v___x_94_, v_a_78_);
lean_dec_ref(v___x_94_);
lean_dec(v_a_91_);
return v___x_95_;
}
case 5:
{
lean_object* v_a_96_; lean_object* v_a_97_; lean_object* v_a_98_; lean_object* v_mkIte_99_; lean_object* v___x_100_; lean_object* v___x_101_; lean_object* v___x_102_; lean_object* v___x_103_; 
v_a_96_ = lean_ctor_get(v_x_76_, 0);
lean_inc(v_a_96_);
v_a_97_ = lean_ctor_get(v_x_76_, 1);
lean_inc(v_a_97_);
v_a_98_ = lean_ctor_get(v_x_76_, 2);
lean_inc(v_a_98_);
lean_dec_ref_known(v_x_76_, 3);
v_mkIte_99_ = lean_ctor_get(v_K_75_, 3);
lean_inc_ref(v_mkIte_99_);
lean_inc_ref_n(v_x_77_, 2);
v___x_100_ = l_Kernel_subst___redArg(v_x_77_, v_a_96_);
lean_inc(v_a_78_);
lean_inc_ref(v_K_75_);
v___x_101_ = l_Bridge3_sym___redArg(v_K_75_, v_a_97_, v_x_77_, v_a_78_);
v___x_102_ = l_Bridge3_sym___redArg(v_K_75_, v_a_98_, v_x_77_, v_a_78_);
v___x_103_ = lean_apply_3(v_mkIte_99_, v___x_100_, v___x_101_, v___x_102_);
return v___x_103_;
}
default: 
{
lean_object* v_a_104_; lean_object* v_a_105_; 
v_a_104_ = lean_ctor_get(v_x_76_, 0);
lean_inc(v_a_104_);
v_a_105_ = lean_ctor_get(v_x_76_, 1);
lean_inc(v_a_105_);
lean_dec(v_x_76_);
v_p_80_ = v_a_104_;
v_q_81_ = v_a_105_;
v_00_u03c3_82_ = v_x_77_;
v___y_83_ = v_a_78_;
goto v___jp_79_;
}
}
v___jp_79_:
{
lean_object* v___x_84_; 
lean_inc_ref(v_K_75_);
v___x_84_ = lean_alloc_closure((void*)(l_Bridge3_sym___redArg), 4, 3);
lean_closure_set(v___x_84_, 0, v_K_75_);
lean_closure_set(v___x_84_, 1, v_p_80_);
lean_closure_set(v___x_84_, 2, v_00_u03c3_82_);
v_x_76_ = v_q_81_;
v_x_77_ = v___x_84_;
v_a_78_ = v___y_83_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_sym(lean_object* v_Op_106_, lean_object* v_V_107_, lean_object* v_K_108_, lean_object* v_x_109_, lean_object* v_x_110_, lean_object* v_a_111_){
_start:
{
lean_object* v___x_112_; 
v___x_112_ = l_Bridge3_sym___redArg(v_K_108_, v_x_109_, v_x_110_, v_a_111_);
return v___x_112_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_init___redArg(lean_object* v_i_113_){
_start:
{
lean_object* v___x_114_; 
v___x_114_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_114_, 0, v_i_113_);
return v___x_114_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_init(lean_object* v_Op_115_, lean_object* v_i_116_){
_start:
{
lean_object* v___x_117_; 
v___x_117_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_117_, 0, v_i_116_);
return v___x_117_;
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0___redArg(lean_object* v_x_118_, lean_object* v_x_119_){
_start:
{
if (lean_obj_tag(v_x_119_) == 0)
{
lean_object* v___x_120_; 
v___x_120_ = lean_box(0);
return v___x_120_;
}
else
{
lean_object* v_head_121_; lean_object* v_tail_122_; lean_object* v_fst_123_; lean_object* v_snd_124_; uint8_t v___x_125_; 
v_head_121_ = lean_ctor_get(v_x_119_, 0);
v_tail_122_ = lean_ctor_get(v_x_119_, 1);
v_fst_123_ = lean_ctor_get(v_head_121_, 0);
v_snd_124_ = lean_ctor_get(v_head_121_, 1);
v___x_125_ = lean_nat_dec_eq(v_x_118_, v_fst_123_);
if (v___x_125_ == 0)
{
v_x_119_ = v_tail_122_;
goto _start;
}
else
{
lean_object* v___x_127_; 
lean_inc(v_snd_124_);
v___x_127_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_127_, 0, v_snd_124_);
return v___x_127_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0___redArg___boxed(lean_object* v_x_128_, lean_object* v_x_129_){
_start:
{
lean_object* v_res_130_; 
v_res_130_ = l_List_lookup___at___00Bridge3_certFor_spec__0___redArg(v_x_128_, v_x_129_);
lean_dec(v_x_129_);
lean_dec(v_x_128_);
return v_res_130_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_certFor___redArg(lean_object* v_certs_131_, lean_object* v_k_132_){
_start:
{
lean_object* v___x_133_; 
v___x_133_ = l_List_lookup___at___00Bridge3_certFor_spec__0___redArg(v_k_132_, v_certs_131_);
if (lean_obj_tag(v___x_133_) == 0)
{
lean_object* v___x_134_; 
v___x_134_ = lean_box(0);
return v___x_134_;
}
else
{
lean_object* v_val_135_; 
v_val_135_ = lean_ctor_get(v___x_133_, 0);
lean_inc(v_val_135_);
lean_dec_ref_known(v___x_133_, 1);
return v_val_135_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_certFor___redArg___boxed(lean_object* v_certs_136_, lean_object* v_k_137_){
_start:
{
lean_object* v_res_138_; 
v_res_138_ = l_Bridge3_certFor___redArg(v_certs_136_, v_k_137_);
lean_dec(v_k_137_);
lean_dec(v_certs_136_);
return v_res_138_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_certFor(lean_object* v_Op_139_, lean_object* v_certs_140_, lean_object* v_k_141_){
_start:
{
lean_object* v___x_142_; 
v___x_142_ = l_Bridge3_certFor___redArg(v_certs_140_, v_k_141_);
return v___x_142_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_certFor___boxed(lean_object* v_Op_143_, lean_object* v_certs_144_, lean_object* v_k_145_){
_start:
{
lean_object* v_res_146_; 
v_res_146_ = l_Bridge3_certFor(v_Op_143_, v_certs_144_, v_k_145_);
lean_dec(v_k_145_);
lean_dec(v_certs_144_);
return v_res_146_;
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0(lean_object* v_00_u03b2_147_, lean_object* v_x_148_, lean_object* v_x_149_){
_start:
{
lean_object* v___x_150_; 
v___x_150_ = l_List_lookup___at___00Bridge3_certFor_spec__0___redArg(v_x_148_, v_x_149_);
return v___x_150_;
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge3_certFor_spec__0___boxed(lean_object* v_00_u03b2_151_, lean_object* v_x_152_, lean_object* v_x_153_){
_start:
{
lean_object* v_res_154_; 
v_res_154_ = l_List_lookup___at___00Bridge3_certFor_spec__0(v_00_u03b2_151_, v_x_152_, v_x_153_);
lean_dec(v_x_153_);
lean_dec(v_x_152_);
return v_res_154_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_checkMove___redArg___lam__0(lean_object* v_K_156_, lean_object* v_p_157_, lean_object* v_q_158_, lean_object* v_certs_159_, lean_object* v_inst_160_, lean_object* v_k_161_){
_start:
{
lean_object* v___x_162_; lean_object* v___x_163_; lean_object* v___x_164_; lean_object* v___x_165_; uint8_t v___x_166_; 
v___x_162_ = ((lean_object*)(l_Bridge3_checkMove___redArg___lam__0___closed__0));
lean_inc_n(v_k_161_, 2);
lean_inc_ref_n(v_K_156_, 2);
v___x_163_ = l_Bridge3_sym___redArg(v_K_156_, v_p_157_, v___x_162_, v_k_161_);
v___x_164_ = l_Bridge3_sym___redArg(v_K_156_, v_q_158_, v___x_162_, v_k_161_);
v___x_165_ = l_Bridge3_certFor___redArg(v_certs_159_, v_k_161_);
lean_dec(v_k_161_);
v___x_166_ = l_Bridge3_Calc_check___redArg(v_inst_160_, v_K_156_, v___x_163_, v___x_164_, v___x_165_);
lean_dec_ref(v_K_156_);
return v___x_166_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_checkMove___redArg___lam__0___boxed(lean_object* v_K_167_, lean_object* v_p_168_, lean_object* v_q_169_, lean_object* v_certs_170_, lean_object* v_inst_171_, lean_object* v_k_172_){
_start:
{
uint8_t v_res_173_; lean_object* v_r_174_; 
v_res_173_ = l_Bridge3_checkMove___redArg___lam__0(v_K_167_, v_p_168_, v_q_169_, v_certs_170_, v_inst_171_, v_k_172_);
lean_dec(v_certs_170_);
v_r_174_ = lean_box(v_res_173_);
return v_r_174_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_checkMove___redArg(lean_object* v_inst_175_, lean_object* v_K_176_, lean_object* v_p_177_, lean_object* v_q_178_, lean_object* v_certs_179_){
_start:
{
lean_object* v___f_180_; lean_object* v___x_181_; lean_object* v___x_182_; lean_object* v___x_183_; uint8_t v___x_184_; 
lean_inc(v_q_178_);
lean_inc(v_p_177_);
v___f_180_ = lean_alloc_closure((void*)(l_Bridge3_checkMove___redArg___lam__0___boxed), 6, 5);
lean_closure_set(v___f_180_, 0, v_K_176_);
lean_closure_set(v___f_180_, 1, v_p_177_);
lean_closure_set(v___f_180_, 2, v_q_178_);
lean_closure_set(v___f_180_, 3, v_certs_179_);
lean_closure_set(v___f_180_, 4, v_inst_175_);
v___x_181_ = l_World3_wr___redArg(v_p_177_);
v___x_182_ = l_World3_wr___redArg(v_q_178_);
v___x_183_ = l_List_appendTR___redArg(v___x_181_, v___x_182_);
v___x_184_ = l_List_all___redArg(v___x_183_, v___f_180_);
return v___x_184_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_checkMove___redArg___boxed(lean_object* v_inst_185_, lean_object* v_K_186_, lean_object* v_p_187_, lean_object* v_q_188_, lean_object* v_certs_189_){
_start:
{
uint8_t v_res_190_; lean_object* v_r_191_; 
v_res_190_ = l_Bridge3_checkMove___redArg(v_inst_185_, v_K_186_, v_p_187_, v_q_188_, v_certs_189_);
v_r_191_ = lean_box(v_res_190_);
return v_r_191_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_checkMove(lean_object* v_Op_192_, lean_object* v_V_193_, lean_object* v_inst_194_, lean_object* v_K_195_, lean_object* v_p_196_, lean_object* v_q_197_, lean_object* v_certs_198_){
_start:
{
uint8_t v___x_199_; 
v___x_199_ = l_Bridge3_checkMove___redArg(v_inst_194_, v_K_195_, v_p_196_, v_q_197_, v_certs_198_);
return v___x_199_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_checkMove___boxed(lean_object* v_Op_200_, lean_object* v_V_201_, lean_object* v_inst_202_, lean_object* v_K_203_, lean_object* v_p_204_, lean_object* v_q_205_, lean_object* v_certs_206_){
_start:
{
uint8_t v_res_207_; lean_object* v_r_208_; 
v_res_207_ = l_Bridge3_checkMove(v_Op_200_, v_V_201_, v_inst_202_, v_K_203_, v_p_204_, v_q_205_, v_certs_206_);
v_r_208_ = lean_box(v_res_207_);
return v_r_208_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Bridge3_indepB_spec__1(lean_object* v___x_209_, lean_object* v_p_210_, uint8_t v___x_211_, lean_object* v_x_212_){
_start:
{
if (lean_obj_tag(v_x_212_) == 0)
{
uint8_t v___x_213_; 
lean_dec(v_p_210_);
lean_dec_ref(v___x_209_);
v___x_213_ = 1;
return v___x_213_;
}
else
{
lean_object* v_head_214_; lean_object* v_tail_215_; lean_object* v___x_216_; uint8_t v___x_217_; 
v_head_214_ = lean_ctor_get(v_x_212_, 0);
v_tail_215_ = lean_ctor_get(v_x_212_, 1);
lean_inc(v_p_210_);
lean_inc_ref(v___x_209_);
v___x_216_ = l_World3_rd(v___x_209_, v_p_210_);
v___x_217_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_214_, v___x_216_);
lean_dec(v___x_216_);
if (v___x_217_ == 0)
{
if (v___x_211_ == 0)
{
lean_dec(v_p_210_);
lean_dec_ref(v___x_209_);
return v___x_211_;
}
else
{
v_x_212_ = v_tail_215_;
goto _start;
}
}
else
{
uint8_t v___x_219_; 
lean_dec(v_p_210_);
lean_dec_ref(v___x_209_);
v___x_219_ = 0;
return v___x_219_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Bridge3_indepB_spec__1___boxed(lean_object* v___x_220_, lean_object* v_p_221_, lean_object* v___x_222_, lean_object* v_x_223_){
_start:
{
uint8_t v___x_162__boxed_224_; uint8_t v_res_225_; lean_object* v_r_226_; 
v___x_162__boxed_224_ = lean_unbox(v___x_222_);
v_res_225_ = l_List_all___at___00Bridge3_indepB_spec__1(v___x_220_, v_p_221_, v___x_162__boxed_224_, v_x_223_);
lean_dec(v_x_223_);
v_r_226_ = lean_box(v_res_225_);
return v_r_226_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Bridge3_indepB_spec__0(lean_object* v___x_227_, lean_object* v_q_228_, lean_object* v_x_229_){
_start:
{
if (lean_obj_tag(v_x_229_) == 0)
{
uint8_t v___x_230_; 
lean_dec(v_q_228_);
lean_dec_ref(v___x_227_);
v___x_230_ = 1;
return v___x_230_;
}
else
{
lean_object* v_head_231_; lean_object* v_tail_232_; lean_object* v___x_233_; uint8_t v___x_234_; 
v_head_231_ = lean_ctor_get(v_x_229_, 0);
v_tail_232_ = lean_ctor_get(v_x_229_, 1);
lean_inc(v_q_228_);
lean_inc_ref(v___x_227_);
v___x_233_ = l_World3_rd(v___x_227_, v_q_228_);
v___x_234_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_231_, v___x_233_);
lean_dec(v___x_233_);
if (v___x_234_ == 0)
{
lean_object* v___x_235_; uint8_t v___x_236_; 
lean_inc(v_q_228_);
v___x_235_ = l_World3_wr___redArg(v_q_228_);
v___x_236_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_231_, v___x_235_);
lean_dec(v___x_235_);
if (v___x_236_ == 0)
{
v_x_229_ = v_tail_232_;
goto _start;
}
else
{
lean_dec(v_q_228_);
lean_dec_ref(v___x_227_);
return v___x_234_;
}
}
else
{
uint8_t v___x_238_; 
lean_dec(v_q_228_);
lean_dec_ref(v___x_227_);
v___x_238_ = 0;
return v___x_238_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Bridge3_indepB_spec__0___boxed(lean_object* v___x_239_, lean_object* v_q_240_, lean_object* v_x_241_){
_start:
{
uint8_t v_res_242_; lean_object* v_r_243_; 
v_res_242_ = l_List_all___at___00Bridge3_indepB_spec__0(v___x_239_, v_q_240_, v_x_241_);
lean_dec(v_x_241_);
v_r_243_ = lean_box(v_res_242_);
return v_r_243_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_indepB___redArg(lean_object* v_K_244_, lean_object* v_p_245_, lean_object* v_q_246_){
_start:
{
lean_object* v___x_247_; lean_object* v___x_248_; uint8_t v___x_249_; 
v___x_247_ = l_Bridge3_Calc_G___redArg(v_K_244_);
lean_inc(v_p_245_);
v___x_248_ = l_World3_wr___redArg(v_p_245_);
lean_inc(v_q_246_);
lean_inc_ref(v___x_247_);
v___x_249_ = l_List_all___at___00Bridge3_indepB_spec__0(v___x_247_, v_q_246_, v___x_248_);
lean_dec(v___x_248_);
if (v___x_249_ == 0)
{
lean_dec_ref(v___x_247_);
lean_dec(v_q_246_);
lean_dec(v_p_245_);
return v___x_249_;
}
else
{
lean_object* v___x_250_; uint8_t v___x_251_; 
v___x_250_ = l_World3_wr___redArg(v_q_246_);
v___x_251_ = l_List_all___at___00Bridge3_indepB_spec__1(v___x_247_, v_p_245_, v___x_249_, v___x_250_);
lean_dec(v___x_250_);
return v___x_251_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_indepB___redArg___boxed(lean_object* v_K_252_, lean_object* v_p_253_, lean_object* v_q_254_){
_start:
{
uint8_t v_res_255_; lean_object* v_r_256_; 
v_res_255_ = l_Bridge3_indepB___redArg(v_K_252_, v_p_253_, v_q_254_);
v_r_256_ = lean_box(v_res_255_);
return v_r_256_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_indepB(lean_object* v_Op_257_, lean_object* v_V_258_, lean_object* v_K_259_, lean_object* v_p_260_, lean_object* v_q_261_){
_start:
{
uint8_t v___x_262_; 
v___x_262_ = l_Bridge3_indepB___redArg(v_K_259_, v_p_260_, v_q_261_);
return v___x_262_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_indepB___boxed(lean_object* v_Op_263_, lean_object* v_V_264_, lean_object* v_K_265_, lean_object* v_p_266_, lean_object* v_q_267_){
_start:
{
uint8_t v_res_268_; lean_object* v_r_269_; 
v_res_268_ = l_Bridge3_indepB(v_Op_263_, v_V_264_, v_K_265_, v_p_266_, v_q_267_);
v_r_269_ = lean_box(v_res_268_);
return v_r_269_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_raceFreeB___redArg(lean_object* v_K_270_, lean_object* v_x_271_){
_start:
{
switch(lean_obj_tag(v_x_271_))
{
case 3:
{
lean_object* v_a_272_; lean_object* v_a_273_; uint8_t v___x_274_; 
v_a_272_ = lean_ctor_get(v_x_271_, 0);
lean_inc(v_a_272_);
v_a_273_ = lean_ctor_get(v_x_271_, 1);
lean_inc(v_a_273_);
lean_dec_ref_known(v_x_271_, 2);
lean_inc_ref(v_K_270_);
v___x_274_ = l_Bridge3_raceFreeB___redArg(v_K_270_, v_a_272_);
if (v___x_274_ == 0)
{
lean_dec(v_a_273_);
lean_dec_ref(v_K_270_);
return v___x_274_;
}
else
{
v_x_271_ = v_a_273_;
goto _start;
}
}
case 4:
{
lean_object* v_a_276_; lean_object* v_a_277_; uint8_t v___x_278_; 
v_a_276_ = lean_ctor_get(v_x_271_, 0);
lean_inc_n(v_a_276_, 2);
v_a_277_ = lean_ctor_get(v_x_271_, 1);
lean_inc(v_a_277_);
lean_dec_ref_known(v_x_271_, 2);
lean_inc_ref(v_K_270_);
v___x_278_ = l_Bridge3_raceFreeB___redArg(v_K_270_, v_a_276_);
if (v___x_278_ == 0)
{
lean_dec(v_a_277_);
lean_dec(v_a_276_);
lean_dec_ref(v_K_270_);
return v___x_278_;
}
else
{
uint8_t v___x_279_; 
lean_inc(v_a_277_);
lean_inc_ref(v_K_270_);
v___x_279_ = l_Bridge3_raceFreeB___redArg(v_K_270_, v_a_277_);
if (v___x_279_ == 0)
{
lean_dec(v_a_277_);
lean_dec(v_a_276_);
lean_dec_ref(v_K_270_);
return v___x_279_;
}
else
{
uint8_t v___x_280_; 
v___x_280_ = l_Bridge3_indepB___redArg(v_K_270_, v_a_276_, v_a_277_);
return v___x_280_;
}
}
}
case 5:
{
lean_object* v_a_281_; lean_object* v_a_282_; uint8_t v___x_283_; 
v_a_281_ = lean_ctor_get(v_x_271_, 1);
lean_inc(v_a_281_);
v_a_282_ = lean_ctor_get(v_x_271_, 2);
lean_inc(v_a_282_);
lean_dec_ref_known(v_x_271_, 3);
lean_inc_ref(v_K_270_);
v___x_283_ = l_Bridge3_raceFreeB___redArg(v_K_270_, v_a_281_);
if (v___x_283_ == 0)
{
lean_dec(v_a_282_);
lean_dec_ref(v_K_270_);
return v___x_283_;
}
else
{
v_x_271_ = v_a_282_;
goto _start;
}
}
default: 
{
uint8_t v___x_285_; 
lean_dec(v_x_271_);
lean_dec_ref(v_K_270_);
v___x_285_ = 1;
return v___x_285_;
}
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_raceFreeB___redArg___boxed(lean_object* v_K_286_, lean_object* v_x_287_){
_start:
{
uint8_t v_res_288_; lean_object* v_r_289_; 
v_res_288_ = l_Bridge3_raceFreeB___redArg(v_K_286_, v_x_287_);
v_r_289_ = lean_box(v_res_288_);
return v_r_289_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_raceFreeB(lean_object* v_Op_290_, lean_object* v_V_291_, lean_object* v_K_292_, lean_object* v_x_293_){
_start:
{
uint8_t v___x_294_; 
v___x_294_ = l_Bridge3_raceFreeB___redArg(v_K_292_, v_x_293_);
return v___x_294_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_raceFreeB___boxed(lean_object* v_Op_295_, lean_object* v_V_296_, lean_object* v_K_297_, lean_object* v_x_298_){
_start:
{
uint8_t v_res_299_; lean_object* v_r_300_; 
v_res_299_ = l_Bridge3_raceFreeB(v_Op_295_, v_V_296_, v_K_297_, v_x_298_);
v_r_300_ = lean_box(v_res_299_);
return v_r_300_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_moveOK___redArg(lean_object* v_inst_301_, lean_object* v_K_302_, lean_object* v_p_303_, lean_object* v_q_304_, lean_object* v_certs_305_){
_start:
{
uint8_t v___x_306_; 
lean_inc(v_q_304_);
lean_inc_ref(v_K_302_);
v___x_306_ = l_Bridge3_raceFreeB___redArg(v_K_302_, v_q_304_);
if (v___x_306_ == 0)
{
lean_dec(v_certs_305_);
lean_dec(v_q_304_);
lean_dec(v_p_303_);
lean_dec_ref(v_K_302_);
lean_dec_ref(v_inst_301_);
return v___x_306_;
}
else
{
uint8_t v___x_307_; 
v___x_307_ = l_Bridge3_checkMove___redArg(v_inst_301_, v_K_302_, v_p_303_, v_q_304_, v_certs_305_);
return v___x_307_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_moveOK___redArg___boxed(lean_object* v_inst_308_, lean_object* v_K_309_, lean_object* v_p_310_, lean_object* v_q_311_, lean_object* v_certs_312_){
_start:
{
uint8_t v_res_313_; lean_object* v_r_314_; 
v_res_313_ = l_Bridge3_moveOK___redArg(v_inst_308_, v_K_309_, v_p_310_, v_q_311_, v_certs_312_);
v_r_314_ = lean_box(v_res_313_);
return v_r_314_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_moveOK(lean_object* v_Op_315_, lean_object* v_V_316_, lean_object* v_inst_317_, lean_object* v_K_318_, lean_object* v_p_319_, lean_object* v_q_320_, lean_object* v_certs_321_){
_start:
{
uint8_t v___x_322_; 
v___x_322_ = l_Bridge3_moveOK___redArg(v_inst_317_, v_K_318_, v_p_319_, v_q_320_, v_certs_321_);
return v___x_322_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_moveOK___boxed(lean_object* v_Op_323_, lean_object* v_V_324_, lean_object* v_inst_325_, lean_object* v_K_326_, lean_object* v_p_327_, lean_object* v_q_328_, lean_object* v_certs_329_){
_start:
{
uint8_t v_res_330_; lean_object* v_r_331_; 
v_res_330_ = l_Bridge3_moveOK(v_Op_323_, v_V_324_, v_inst_325_, v_K_326_, v_p_327_, v_q_328_, v_certs_329_);
v_r_331_ = lean_box(v_res_330_);
return v_r_331_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_moveRec___redArg(lean_object* v_inst_332_, lean_object* v_K_333_, lean_object* v_x_334_, lean_object* v_x_335_, lean_object* v_x_336_){
_start:
{
lean_object* v_p1_338_; lean_object* v_p2_339_; lean_object* v_q1_340_; lean_object* v_q2_341_; lean_object* v_cs_342_; 
switch(lean_obj_tag(v_x_334_))
{
case 0:
{
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
if (lean_obj_tag(v_x_335_) == 0)
{
lean_object* v___x_346_; 
v___x_346_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_346_, 0, v_x_336_);
return v___x_346_;
}
else
{
lean_object* v___x_347_; 
lean_dec(v_x_336_);
lean_dec(v_x_335_);
v___x_347_ = lean_box(0);
return v___x_347_;
}
}
case 1:
{
if (lean_obj_tag(v_x_335_) == 1)
{
if (lean_obj_tag(v_x_336_) == 0)
{
lean_object* v___x_348_; 
lean_dec_ref_known(v_x_335_, 2);
lean_dec_ref_known(v_x_334_, 2);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_348_ = lean_box(0);
return v___x_348_;
}
else
{
lean_object* v_a_349_; lean_object* v_a_350_; lean_object* v_a_351_; lean_object* v_a_352_; lean_object* v_head_353_; lean_object* v_tail_354_; uint8_t v___x_355_; 
v_a_349_ = lean_ctor_get(v_x_334_, 0);
lean_inc(v_a_349_);
v_a_350_ = lean_ctor_get(v_x_334_, 1);
lean_inc(v_a_350_);
lean_dec_ref_known(v_x_334_, 2);
v_a_351_ = lean_ctor_get(v_x_335_, 0);
lean_inc(v_a_351_);
v_a_352_ = lean_ctor_get(v_x_335_, 1);
lean_inc(v_a_352_);
lean_dec_ref_known(v_x_335_, 2);
v_head_353_ = lean_ctor_get(v_x_336_, 0);
lean_inc(v_head_353_);
v_tail_354_ = lean_ctor_get(v_x_336_, 1);
lean_inc(v_tail_354_);
lean_dec_ref_known(v_x_336_, 2);
v___x_355_ = lean_nat_dec_eq(v_a_349_, v_a_351_);
lean_dec(v_a_351_);
lean_dec(v_a_349_);
if (v___x_355_ == 0)
{
lean_object* v___x_356_; 
lean_dec(v_tail_354_);
lean_dec(v_head_353_);
lean_dec(v_a_352_);
lean_dec(v_a_350_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_356_ = lean_box(0);
return v___x_356_;
}
else
{
uint8_t v___x_357_; 
v___x_357_ = l_Bridge3_Calc_check___redArg(v_inst_332_, v_K_333_, v_a_350_, v_a_352_, v_head_353_);
lean_dec_ref(v_K_333_);
if (v___x_357_ == 0)
{
lean_object* v___x_358_; 
lean_dec(v_tail_354_);
v___x_358_ = lean_box(0);
return v___x_358_;
}
else
{
lean_object* v___x_359_; 
v___x_359_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_359_, 0, v_tail_354_);
return v___x_359_;
}
}
}
}
else
{
lean_object* v___x_360_; 
lean_dec_ref_known(v_x_334_, 2);
lean_dec(v_x_336_);
lean_dec(v_x_335_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_360_ = lean_box(0);
return v___x_360_;
}
}
case 2:
{
if (lean_obj_tag(v_x_335_) == 2)
{
lean_object* v_a_361_; lean_object* v_a_362_; lean_object* v_a_363_; lean_object* v_a_364_; uint8_t v___x_365_; 
v_a_361_ = lean_ctor_get(v_x_334_, 0);
lean_inc(v_a_361_);
v_a_362_ = lean_ctor_get(v_x_334_, 1);
lean_inc(v_a_362_);
lean_dec_ref_known(v_x_334_, 2);
v_a_363_ = lean_ctor_get(v_x_335_, 0);
lean_inc(v_a_363_);
v_a_364_ = lean_ctor_get(v_x_335_, 1);
lean_inc(v_a_364_);
lean_dec_ref_known(v_x_335_, 2);
v___x_365_ = lean_nat_dec_eq(v_a_361_, v_a_363_);
lean_dec(v_a_363_);
lean_dec(v_a_361_);
if (v___x_365_ == 0)
{
lean_object* v___x_366_; 
lean_dec(v_a_364_);
lean_dec(v_a_362_);
lean_dec(v_x_336_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_366_ = lean_box(0);
return v___x_366_;
}
else
{
lean_object* v_const_367_; lean_object* v___x_368_; lean_object* v___x_369_; uint8_t v___x_370_; 
v_const_367_ = lean_ctor_get(v_K_333_, 4);
lean_inc_ref_n(v_const_367_, 2);
lean_dec_ref(v_K_333_);
v___x_368_ = lean_apply_1(v_const_367_, v_a_362_);
v___x_369_ = lean_apply_1(v_const_367_, v_a_364_);
v___x_370_ = l_Kernel_beq___redArg(v_inst_332_, v___x_368_, v___x_369_);
if (v___x_370_ == 0)
{
lean_object* v___x_371_; 
lean_dec(v_x_336_);
v___x_371_ = lean_box(0);
return v___x_371_;
}
else
{
lean_object* v___x_372_; 
v___x_372_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_372_, 0, v_x_336_);
return v___x_372_;
}
}
}
else
{
lean_object* v___x_373_; 
lean_dec_ref_known(v_x_334_, 2);
lean_dec(v_x_336_);
lean_dec(v_x_335_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_373_ = lean_box(0);
return v___x_373_;
}
}
case 3:
{
if (lean_obj_tag(v_x_335_) == 3)
{
lean_object* v_a_374_; lean_object* v_a_375_; lean_object* v_a_376_; lean_object* v_a_377_; 
v_a_374_ = lean_ctor_get(v_x_334_, 0);
lean_inc(v_a_374_);
v_a_375_ = lean_ctor_get(v_x_334_, 1);
lean_inc(v_a_375_);
lean_dec_ref_known(v_x_334_, 2);
v_a_376_ = lean_ctor_get(v_x_335_, 0);
lean_inc(v_a_376_);
v_a_377_ = lean_ctor_get(v_x_335_, 1);
lean_inc(v_a_377_);
lean_dec_ref_known(v_x_335_, 2);
v_p1_338_ = v_a_374_;
v_p2_339_ = v_a_375_;
v_q1_340_ = v_a_376_;
v_q2_341_ = v_a_377_;
v_cs_342_ = v_x_336_;
goto v___jp_337_;
}
else
{
lean_object* v___x_378_; 
lean_dec_ref_known(v_x_334_, 2);
lean_dec(v_x_336_);
lean_dec(v_x_335_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_378_ = lean_box(0);
return v___x_378_;
}
}
case 4:
{
if (lean_obj_tag(v_x_335_) == 4)
{
lean_object* v_a_379_; lean_object* v_a_380_; lean_object* v_a_381_; lean_object* v_a_382_; 
v_a_379_ = lean_ctor_get(v_x_334_, 0);
lean_inc(v_a_379_);
v_a_380_ = lean_ctor_get(v_x_334_, 1);
lean_inc(v_a_380_);
lean_dec_ref_known(v_x_334_, 2);
v_a_381_ = lean_ctor_get(v_x_335_, 0);
lean_inc(v_a_381_);
v_a_382_ = lean_ctor_get(v_x_335_, 1);
lean_inc(v_a_382_);
lean_dec_ref_known(v_x_335_, 2);
v_p1_338_ = v_a_379_;
v_p2_339_ = v_a_380_;
v_q1_340_ = v_a_381_;
v_q2_341_ = v_a_382_;
v_cs_342_ = v_x_336_;
goto v___jp_337_;
}
else
{
lean_object* v___x_383_; 
lean_dec_ref_known(v_x_334_, 2);
lean_dec(v_x_336_);
lean_dec(v_x_335_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_383_ = lean_box(0);
return v___x_383_;
}
}
default: 
{
if (lean_obj_tag(v_x_335_) == 5)
{
if (lean_obj_tag(v_x_336_) == 0)
{
lean_object* v___x_384_; 
lean_dec_ref_known(v_x_335_, 3);
lean_dec_ref_known(v_x_334_, 3);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_384_ = lean_box(0);
return v___x_384_;
}
else
{
lean_object* v_a_385_; lean_object* v_a_386_; lean_object* v_a_387_; lean_object* v_a_388_; lean_object* v_a_389_; lean_object* v_a_390_; lean_object* v_head_391_; lean_object* v_tail_392_; uint8_t v___x_393_; 
v_a_385_ = lean_ctor_get(v_x_334_, 0);
lean_inc(v_a_385_);
v_a_386_ = lean_ctor_get(v_x_334_, 1);
lean_inc(v_a_386_);
v_a_387_ = lean_ctor_get(v_x_334_, 2);
lean_inc(v_a_387_);
lean_dec_ref_known(v_x_334_, 3);
v_a_388_ = lean_ctor_get(v_x_335_, 0);
lean_inc(v_a_388_);
v_a_389_ = lean_ctor_get(v_x_335_, 1);
lean_inc(v_a_389_);
v_a_390_ = lean_ctor_get(v_x_335_, 2);
lean_inc(v_a_390_);
lean_dec_ref_known(v_x_335_, 3);
v_head_391_ = lean_ctor_get(v_x_336_, 0);
lean_inc(v_head_391_);
v_tail_392_ = lean_ctor_get(v_x_336_, 1);
lean_inc(v_tail_392_);
lean_dec_ref_known(v_x_336_, 2);
lean_inc_ref(v_inst_332_);
v___x_393_ = l_Bridge3_Calc_check___redArg(v_inst_332_, v_K_333_, v_a_385_, v_a_388_, v_head_391_);
if (v___x_393_ == 0)
{
lean_object* v___x_394_; 
lean_dec(v_tail_392_);
lean_dec(v_a_390_);
lean_dec(v_a_389_);
lean_dec(v_a_387_);
lean_dec(v_a_386_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_394_ = lean_box(0);
return v___x_394_;
}
else
{
lean_object* v___x_395_; 
lean_inc_ref(v_K_333_);
lean_inc_ref(v_inst_332_);
v___x_395_ = l_Bridge3_moveRec___redArg(v_inst_332_, v_K_333_, v_a_386_, v_a_389_, v_tail_392_);
if (lean_obj_tag(v___x_395_) == 0)
{
lean_dec(v_a_390_);
lean_dec(v_a_387_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
return v___x_395_;
}
else
{
lean_object* v_val_396_; 
v_val_396_ = lean_ctor_get(v___x_395_, 0);
lean_inc(v_val_396_);
lean_dec_ref_known(v___x_395_, 1);
v_x_334_ = v_a_387_;
v_x_335_ = v_a_390_;
v_x_336_ = v_val_396_;
goto _start;
}
}
}
}
else
{
lean_object* v___x_398_; 
lean_dec_ref_known(v_x_334_, 3);
lean_dec(v_x_336_);
lean_dec(v_x_335_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
v___x_398_ = lean_box(0);
return v___x_398_;
}
}
}
v___jp_337_:
{
lean_object* v___x_343_; 
lean_inc_ref(v_K_333_);
lean_inc_ref(v_inst_332_);
v___x_343_ = l_Bridge3_moveRec___redArg(v_inst_332_, v_K_333_, v_p1_338_, v_q1_340_, v_cs_342_);
if (lean_obj_tag(v___x_343_) == 0)
{
lean_dec(v_q2_341_);
lean_dec(v_p2_339_);
lean_dec_ref(v_K_333_);
lean_dec_ref(v_inst_332_);
return v___x_343_;
}
else
{
lean_object* v_val_344_; 
v_val_344_ = lean_ctor_get(v___x_343_, 0);
lean_inc(v_val_344_);
lean_dec_ref_known(v___x_343_, 1);
v_x_334_ = v_p2_339_;
v_x_335_ = v_q2_341_;
v_x_336_ = v_val_344_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_moveRec(lean_object* v_Op_399_, lean_object* v_V_400_, lean_object* v_inst_401_, lean_object* v_K_402_, lean_object* v_x_403_, lean_object* v_x_404_, lean_object* v_x_405_){
_start:
{
lean_object* v___x_406_; 
v___x_406_ = l_Bridge3_moveRec___redArg(v_inst_401_, v_K_402_, v_x_403_, v_x_404_, v_x_405_);
return v___x_406_;
}
}
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__3_splitter___redArg(lean_object* v_x_407_, lean_object* v_x_408_, lean_object* v_x_409_, lean_object* v_h__1_410_, lean_object* v_h__2_411_, lean_object* v_h__3_412_, lean_object* v_h__4_413_, lean_object* v_h__5_414_, lean_object* v_h__6_415_, lean_object* v_h__7_416_){
_start:
{
switch(lean_obj_tag(v_x_407_))
{
case 0:
{
lean_dec(v_h__6_415_);
lean_dec(v_h__5_414_);
lean_dec(v_h__4_413_);
lean_dec(v_h__3_412_);
lean_dec(v_h__2_411_);
if (lean_obj_tag(v_x_408_) == 0)
{
lean_object* v___x_417_; 
lean_dec(v_h__7_416_);
v___x_417_ = lean_apply_1(v_h__1_410_, v_x_409_);
return v___x_417_;
}
else
{
lean_object* v___x_418_; lean_object* v___x_419_; 
lean_dec(v_h__1_410_);
v___x_418_ = lean_box(0);
v___x_419_ = lean_apply_9(v_h__7_416_, v___x_418_, v_x_408_, v_x_409_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_419_;
}
}
case 1:
{
lean_dec(v_h__6_415_);
lean_dec(v_h__5_414_);
lean_dec(v_h__4_413_);
lean_dec(v_h__3_412_);
lean_dec(v_h__1_410_);
if (lean_obj_tag(v_x_408_) == 1)
{
lean_object* v_a_420_; lean_object* v_a_421_; lean_object* v_a_422_; lean_object* v_a_423_; lean_object* v___x_424_; 
lean_dec(v_h__7_416_);
v_a_420_ = lean_ctor_get(v_x_407_, 0);
lean_inc(v_a_420_);
v_a_421_ = lean_ctor_get(v_x_407_, 1);
lean_inc(v_a_421_);
lean_dec_ref_known(v_x_407_, 2);
v_a_422_ = lean_ctor_get(v_x_408_, 0);
lean_inc(v_a_422_);
v_a_423_ = lean_ctor_get(v_x_408_, 1);
lean_inc(v_a_423_);
lean_dec_ref_known(v_x_408_, 2);
v___x_424_ = lean_apply_5(v_h__2_411_, v_a_420_, v_a_421_, v_a_422_, v_a_423_, v_x_409_);
return v___x_424_;
}
else
{
lean_object* v_a_425_; lean_object* v_a_426_; lean_object* v___x_428_; uint8_t v_isShared_429_; uint8_t v_isSharedCheck_434_; 
lean_dec(v_h__2_411_);
v_a_425_ = lean_ctor_get(v_x_407_, 0);
v_a_426_ = lean_ctor_get(v_x_407_, 1);
v_isSharedCheck_434_ = !lean_is_exclusive(v_x_407_);
if (v_isSharedCheck_434_ == 0)
{
v___x_428_ = v_x_407_;
v_isShared_429_ = v_isSharedCheck_434_;
goto v_resetjp_427_;
}
else
{
lean_inc(v_a_426_);
lean_inc(v_a_425_);
lean_dec(v_x_407_);
v___x_428_ = lean_box(0);
v_isShared_429_ = v_isSharedCheck_434_;
goto v_resetjp_427_;
}
v_resetjp_427_:
{
lean_object* v___x_431_; 
if (v_isShared_429_ == 0)
{
v___x_431_ = v___x_428_;
goto v_reusejp_430_;
}
else
{
lean_object* v_reuseFailAlloc_433_; 
v_reuseFailAlloc_433_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_433_, 0, v_a_425_);
lean_ctor_set(v_reuseFailAlloc_433_, 1, v_a_426_);
v___x_431_ = v_reuseFailAlloc_433_;
goto v_reusejp_430_;
}
v_reusejp_430_:
{
lean_object* v___x_432_; 
v___x_432_ = lean_apply_9(v_h__7_416_, v___x_431_, v_x_408_, v_x_409_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_432_;
}
}
}
}
case 2:
{
lean_dec(v_h__6_415_);
lean_dec(v_h__5_414_);
lean_dec(v_h__4_413_);
lean_dec(v_h__2_411_);
lean_dec(v_h__1_410_);
if (lean_obj_tag(v_x_408_) == 2)
{
lean_object* v_a_435_; lean_object* v_a_436_; lean_object* v_a_437_; lean_object* v_a_438_; lean_object* v___x_439_; 
lean_dec(v_h__7_416_);
v_a_435_ = lean_ctor_get(v_x_407_, 0);
lean_inc(v_a_435_);
v_a_436_ = lean_ctor_get(v_x_407_, 1);
lean_inc(v_a_436_);
lean_dec_ref_known(v_x_407_, 2);
v_a_437_ = lean_ctor_get(v_x_408_, 0);
lean_inc(v_a_437_);
v_a_438_ = lean_ctor_get(v_x_408_, 1);
lean_inc(v_a_438_);
lean_dec_ref_known(v_x_408_, 2);
v___x_439_ = lean_apply_5(v_h__3_412_, v_a_435_, v_a_436_, v_a_437_, v_a_438_, v_x_409_);
return v___x_439_;
}
else
{
lean_object* v_a_440_; lean_object* v_a_441_; lean_object* v___x_443_; uint8_t v_isShared_444_; uint8_t v_isSharedCheck_449_; 
lean_dec(v_h__3_412_);
v_a_440_ = lean_ctor_get(v_x_407_, 0);
v_a_441_ = lean_ctor_get(v_x_407_, 1);
v_isSharedCheck_449_ = !lean_is_exclusive(v_x_407_);
if (v_isSharedCheck_449_ == 0)
{
v___x_443_ = v_x_407_;
v_isShared_444_ = v_isSharedCheck_449_;
goto v_resetjp_442_;
}
else
{
lean_inc(v_a_441_);
lean_inc(v_a_440_);
lean_dec(v_x_407_);
v___x_443_ = lean_box(0);
v_isShared_444_ = v_isSharedCheck_449_;
goto v_resetjp_442_;
}
v_resetjp_442_:
{
lean_object* v___x_446_; 
if (v_isShared_444_ == 0)
{
v___x_446_ = v___x_443_;
goto v_reusejp_445_;
}
else
{
lean_object* v_reuseFailAlloc_448_; 
v_reuseFailAlloc_448_ = lean_alloc_ctor(2, 2, 0);
lean_ctor_set(v_reuseFailAlloc_448_, 0, v_a_440_);
lean_ctor_set(v_reuseFailAlloc_448_, 1, v_a_441_);
v___x_446_ = v_reuseFailAlloc_448_;
goto v_reusejp_445_;
}
v_reusejp_445_:
{
lean_object* v___x_447_; 
v___x_447_ = lean_apply_9(v_h__7_416_, v___x_446_, v_x_408_, v_x_409_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_447_;
}
}
}
}
case 3:
{
lean_dec(v_h__6_415_);
lean_dec(v_h__5_414_);
lean_dec(v_h__3_412_);
lean_dec(v_h__2_411_);
lean_dec(v_h__1_410_);
if (lean_obj_tag(v_x_408_) == 3)
{
lean_object* v_a_450_; lean_object* v_a_451_; lean_object* v_a_452_; lean_object* v_a_453_; lean_object* v___x_454_; 
lean_dec(v_h__7_416_);
v_a_450_ = lean_ctor_get(v_x_407_, 0);
lean_inc(v_a_450_);
v_a_451_ = lean_ctor_get(v_x_407_, 1);
lean_inc(v_a_451_);
lean_dec_ref_known(v_x_407_, 2);
v_a_452_ = lean_ctor_get(v_x_408_, 0);
lean_inc(v_a_452_);
v_a_453_ = lean_ctor_get(v_x_408_, 1);
lean_inc(v_a_453_);
lean_dec_ref_known(v_x_408_, 2);
v___x_454_ = lean_apply_5(v_h__4_413_, v_a_450_, v_a_451_, v_a_452_, v_a_453_, v_x_409_);
return v___x_454_;
}
else
{
lean_object* v_a_455_; lean_object* v_a_456_; lean_object* v___x_458_; uint8_t v_isShared_459_; uint8_t v_isSharedCheck_464_; 
lean_dec(v_h__4_413_);
v_a_455_ = lean_ctor_get(v_x_407_, 0);
v_a_456_ = lean_ctor_get(v_x_407_, 1);
v_isSharedCheck_464_ = !lean_is_exclusive(v_x_407_);
if (v_isSharedCheck_464_ == 0)
{
v___x_458_ = v_x_407_;
v_isShared_459_ = v_isSharedCheck_464_;
goto v_resetjp_457_;
}
else
{
lean_inc(v_a_456_);
lean_inc(v_a_455_);
lean_dec(v_x_407_);
v___x_458_ = lean_box(0);
v_isShared_459_ = v_isSharedCheck_464_;
goto v_resetjp_457_;
}
v_resetjp_457_:
{
lean_object* v___x_461_; 
if (v_isShared_459_ == 0)
{
v___x_461_ = v___x_458_;
goto v_reusejp_460_;
}
else
{
lean_object* v_reuseFailAlloc_463_; 
v_reuseFailAlloc_463_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v_reuseFailAlloc_463_, 0, v_a_455_);
lean_ctor_set(v_reuseFailAlloc_463_, 1, v_a_456_);
v___x_461_ = v_reuseFailAlloc_463_;
goto v_reusejp_460_;
}
v_reusejp_460_:
{
lean_object* v___x_462_; 
v___x_462_ = lean_apply_9(v_h__7_416_, v___x_461_, v_x_408_, v_x_409_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_462_;
}
}
}
}
case 4:
{
lean_dec(v_h__6_415_);
lean_dec(v_h__4_413_);
lean_dec(v_h__3_412_);
lean_dec(v_h__2_411_);
lean_dec(v_h__1_410_);
if (lean_obj_tag(v_x_408_) == 4)
{
lean_object* v_a_465_; lean_object* v_a_466_; lean_object* v_a_467_; lean_object* v_a_468_; lean_object* v___x_469_; 
lean_dec(v_h__7_416_);
v_a_465_ = lean_ctor_get(v_x_407_, 0);
lean_inc(v_a_465_);
v_a_466_ = lean_ctor_get(v_x_407_, 1);
lean_inc(v_a_466_);
lean_dec_ref_known(v_x_407_, 2);
v_a_467_ = lean_ctor_get(v_x_408_, 0);
lean_inc(v_a_467_);
v_a_468_ = lean_ctor_get(v_x_408_, 1);
lean_inc(v_a_468_);
lean_dec_ref_known(v_x_408_, 2);
v___x_469_ = lean_apply_5(v_h__5_414_, v_a_465_, v_a_466_, v_a_467_, v_a_468_, v_x_409_);
return v___x_469_;
}
else
{
lean_object* v_a_470_; lean_object* v_a_471_; lean_object* v___x_473_; uint8_t v_isShared_474_; uint8_t v_isSharedCheck_479_; 
lean_dec(v_h__5_414_);
v_a_470_ = lean_ctor_get(v_x_407_, 0);
v_a_471_ = lean_ctor_get(v_x_407_, 1);
v_isSharedCheck_479_ = !lean_is_exclusive(v_x_407_);
if (v_isSharedCheck_479_ == 0)
{
v___x_473_ = v_x_407_;
v_isShared_474_ = v_isSharedCheck_479_;
goto v_resetjp_472_;
}
else
{
lean_inc(v_a_471_);
lean_inc(v_a_470_);
lean_dec(v_x_407_);
v___x_473_ = lean_box(0);
v_isShared_474_ = v_isSharedCheck_479_;
goto v_resetjp_472_;
}
v_resetjp_472_:
{
lean_object* v___x_476_; 
if (v_isShared_474_ == 0)
{
v___x_476_ = v___x_473_;
goto v_reusejp_475_;
}
else
{
lean_object* v_reuseFailAlloc_478_; 
v_reuseFailAlloc_478_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v_reuseFailAlloc_478_, 0, v_a_470_);
lean_ctor_set(v_reuseFailAlloc_478_, 1, v_a_471_);
v___x_476_ = v_reuseFailAlloc_478_;
goto v_reusejp_475_;
}
v_reusejp_475_:
{
lean_object* v___x_477_; 
v___x_477_ = lean_apply_9(v_h__7_416_, v___x_476_, v_x_408_, v_x_409_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_477_;
}
}
}
}
default: 
{
lean_dec(v_h__5_414_);
lean_dec(v_h__4_413_);
lean_dec(v_h__3_412_);
lean_dec(v_h__2_411_);
lean_dec(v_h__1_410_);
if (lean_obj_tag(v_x_408_) == 5)
{
lean_object* v_a_480_; lean_object* v_a_481_; lean_object* v_a_482_; lean_object* v_a_483_; lean_object* v_a_484_; lean_object* v_a_485_; lean_object* v___x_486_; 
lean_dec(v_h__7_416_);
v_a_480_ = lean_ctor_get(v_x_407_, 0);
lean_inc(v_a_480_);
v_a_481_ = lean_ctor_get(v_x_407_, 1);
lean_inc(v_a_481_);
v_a_482_ = lean_ctor_get(v_x_407_, 2);
lean_inc(v_a_482_);
lean_dec_ref_known(v_x_407_, 3);
v_a_483_ = lean_ctor_get(v_x_408_, 0);
lean_inc(v_a_483_);
v_a_484_ = lean_ctor_get(v_x_408_, 1);
lean_inc(v_a_484_);
v_a_485_ = lean_ctor_get(v_x_408_, 2);
lean_inc(v_a_485_);
lean_dec_ref_known(v_x_408_, 3);
v___x_486_ = lean_apply_7(v_h__6_415_, v_a_480_, v_a_481_, v_a_482_, v_a_483_, v_a_484_, v_a_485_, v_x_409_);
return v___x_486_;
}
else
{
lean_object* v_a_487_; lean_object* v_a_488_; lean_object* v_a_489_; lean_object* v___x_491_; uint8_t v_isShared_492_; uint8_t v_isSharedCheck_497_; 
lean_dec(v_h__6_415_);
v_a_487_ = lean_ctor_get(v_x_407_, 0);
v_a_488_ = lean_ctor_get(v_x_407_, 1);
v_a_489_ = lean_ctor_get(v_x_407_, 2);
v_isSharedCheck_497_ = !lean_is_exclusive(v_x_407_);
if (v_isSharedCheck_497_ == 0)
{
v___x_491_ = v_x_407_;
v_isShared_492_ = v_isSharedCheck_497_;
goto v_resetjp_490_;
}
else
{
lean_inc(v_a_489_);
lean_inc(v_a_488_);
lean_inc(v_a_487_);
lean_dec(v_x_407_);
v___x_491_ = lean_box(0);
v_isShared_492_ = v_isSharedCheck_497_;
goto v_resetjp_490_;
}
v_resetjp_490_:
{
lean_object* v___x_494_; 
if (v_isShared_492_ == 0)
{
v___x_494_ = v___x_491_;
goto v_reusejp_493_;
}
else
{
lean_object* v_reuseFailAlloc_496_; 
v_reuseFailAlloc_496_ = lean_alloc_ctor(5, 3, 0);
lean_ctor_set(v_reuseFailAlloc_496_, 0, v_a_487_);
lean_ctor_set(v_reuseFailAlloc_496_, 1, v_a_488_);
lean_ctor_set(v_reuseFailAlloc_496_, 2, v_a_489_);
v___x_494_ = v_reuseFailAlloc_496_;
goto v_reusejp_493_;
}
v_reusejp_493_:
{
lean_object* v___x_495_; 
v___x_495_ = lean_apply_9(v_h__7_416_, v___x_494_, v_x_408_, v_x_409_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_495_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__3_splitter(lean_object* v_Op_498_, lean_object* v_V_499_, lean_object* v_K_500_, lean_object* v_motive_501_, lean_object* v_x_502_, lean_object* v_x_503_, lean_object* v_x_504_, lean_object* v_h__1_505_, lean_object* v_h__2_506_, lean_object* v_h__3_507_, lean_object* v_h__4_508_, lean_object* v_h__5_509_, lean_object* v_h__6_510_, lean_object* v_h__7_511_){
_start:
{
switch(lean_obj_tag(v_x_502_))
{
case 0:
{
lean_dec(v_h__6_510_);
lean_dec(v_h__5_509_);
lean_dec(v_h__4_508_);
lean_dec(v_h__3_507_);
lean_dec(v_h__2_506_);
if (lean_obj_tag(v_x_503_) == 0)
{
lean_object* v___x_512_; 
lean_dec(v_h__7_511_);
v___x_512_ = lean_apply_1(v_h__1_505_, v_x_504_);
return v___x_512_;
}
else
{
lean_object* v___x_513_; lean_object* v___x_514_; 
lean_dec(v_h__1_505_);
v___x_513_ = lean_box(0);
v___x_514_ = lean_apply_9(v_h__7_511_, v___x_513_, v_x_503_, v_x_504_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_514_;
}
}
case 1:
{
lean_dec(v_h__6_510_);
lean_dec(v_h__5_509_);
lean_dec(v_h__4_508_);
lean_dec(v_h__3_507_);
lean_dec(v_h__1_505_);
if (lean_obj_tag(v_x_503_) == 1)
{
lean_object* v_a_515_; lean_object* v_a_516_; lean_object* v_a_517_; lean_object* v_a_518_; lean_object* v___x_519_; 
lean_dec(v_h__7_511_);
v_a_515_ = lean_ctor_get(v_x_502_, 0);
lean_inc(v_a_515_);
v_a_516_ = lean_ctor_get(v_x_502_, 1);
lean_inc(v_a_516_);
lean_dec_ref_known(v_x_502_, 2);
v_a_517_ = lean_ctor_get(v_x_503_, 0);
lean_inc(v_a_517_);
v_a_518_ = lean_ctor_get(v_x_503_, 1);
lean_inc(v_a_518_);
lean_dec_ref_known(v_x_503_, 2);
v___x_519_ = lean_apply_5(v_h__2_506_, v_a_515_, v_a_516_, v_a_517_, v_a_518_, v_x_504_);
return v___x_519_;
}
else
{
lean_object* v_a_520_; lean_object* v_a_521_; lean_object* v___x_523_; uint8_t v_isShared_524_; uint8_t v_isSharedCheck_529_; 
lean_dec(v_h__2_506_);
v_a_520_ = lean_ctor_get(v_x_502_, 0);
v_a_521_ = lean_ctor_get(v_x_502_, 1);
v_isSharedCheck_529_ = !lean_is_exclusive(v_x_502_);
if (v_isSharedCheck_529_ == 0)
{
v___x_523_ = v_x_502_;
v_isShared_524_ = v_isSharedCheck_529_;
goto v_resetjp_522_;
}
else
{
lean_inc(v_a_521_);
lean_inc(v_a_520_);
lean_dec(v_x_502_);
v___x_523_ = lean_box(0);
v_isShared_524_ = v_isSharedCheck_529_;
goto v_resetjp_522_;
}
v_resetjp_522_:
{
lean_object* v___x_526_; 
if (v_isShared_524_ == 0)
{
v___x_526_ = v___x_523_;
goto v_reusejp_525_;
}
else
{
lean_object* v_reuseFailAlloc_528_; 
v_reuseFailAlloc_528_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_528_, 0, v_a_520_);
lean_ctor_set(v_reuseFailAlloc_528_, 1, v_a_521_);
v___x_526_ = v_reuseFailAlloc_528_;
goto v_reusejp_525_;
}
v_reusejp_525_:
{
lean_object* v___x_527_; 
v___x_527_ = lean_apply_9(v_h__7_511_, v___x_526_, v_x_503_, v_x_504_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_527_;
}
}
}
}
case 2:
{
lean_dec(v_h__6_510_);
lean_dec(v_h__5_509_);
lean_dec(v_h__4_508_);
lean_dec(v_h__2_506_);
lean_dec(v_h__1_505_);
if (lean_obj_tag(v_x_503_) == 2)
{
lean_object* v_a_530_; lean_object* v_a_531_; lean_object* v_a_532_; lean_object* v_a_533_; lean_object* v___x_534_; 
lean_dec(v_h__7_511_);
v_a_530_ = lean_ctor_get(v_x_502_, 0);
lean_inc(v_a_530_);
v_a_531_ = lean_ctor_get(v_x_502_, 1);
lean_inc(v_a_531_);
lean_dec_ref_known(v_x_502_, 2);
v_a_532_ = lean_ctor_get(v_x_503_, 0);
lean_inc(v_a_532_);
v_a_533_ = lean_ctor_get(v_x_503_, 1);
lean_inc(v_a_533_);
lean_dec_ref_known(v_x_503_, 2);
v___x_534_ = lean_apply_5(v_h__3_507_, v_a_530_, v_a_531_, v_a_532_, v_a_533_, v_x_504_);
return v___x_534_;
}
else
{
lean_object* v_a_535_; lean_object* v_a_536_; lean_object* v___x_538_; uint8_t v_isShared_539_; uint8_t v_isSharedCheck_544_; 
lean_dec(v_h__3_507_);
v_a_535_ = lean_ctor_get(v_x_502_, 0);
v_a_536_ = lean_ctor_get(v_x_502_, 1);
v_isSharedCheck_544_ = !lean_is_exclusive(v_x_502_);
if (v_isSharedCheck_544_ == 0)
{
v___x_538_ = v_x_502_;
v_isShared_539_ = v_isSharedCheck_544_;
goto v_resetjp_537_;
}
else
{
lean_inc(v_a_536_);
lean_inc(v_a_535_);
lean_dec(v_x_502_);
v___x_538_ = lean_box(0);
v_isShared_539_ = v_isSharedCheck_544_;
goto v_resetjp_537_;
}
v_resetjp_537_:
{
lean_object* v___x_541_; 
if (v_isShared_539_ == 0)
{
v___x_541_ = v___x_538_;
goto v_reusejp_540_;
}
else
{
lean_object* v_reuseFailAlloc_543_; 
v_reuseFailAlloc_543_ = lean_alloc_ctor(2, 2, 0);
lean_ctor_set(v_reuseFailAlloc_543_, 0, v_a_535_);
lean_ctor_set(v_reuseFailAlloc_543_, 1, v_a_536_);
v___x_541_ = v_reuseFailAlloc_543_;
goto v_reusejp_540_;
}
v_reusejp_540_:
{
lean_object* v___x_542_; 
v___x_542_ = lean_apply_9(v_h__7_511_, v___x_541_, v_x_503_, v_x_504_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_542_;
}
}
}
}
case 3:
{
lean_dec(v_h__6_510_);
lean_dec(v_h__5_509_);
lean_dec(v_h__3_507_);
lean_dec(v_h__2_506_);
lean_dec(v_h__1_505_);
if (lean_obj_tag(v_x_503_) == 3)
{
lean_object* v_a_545_; lean_object* v_a_546_; lean_object* v_a_547_; lean_object* v_a_548_; lean_object* v___x_549_; 
lean_dec(v_h__7_511_);
v_a_545_ = lean_ctor_get(v_x_502_, 0);
lean_inc(v_a_545_);
v_a_546_ = lean_ctor_get(v_x_502_, 1);
lean_inc(v_a_546_);
lean_dec_ref_known(v_x_502_, 2);
v_a_547_ = lean_ctor_get(v_x_503_, 0);
lean_inc(v_a_547_);
v_a_548_ = lean_ctor_get(v_x_503_, 1);
lean_inc(v_a_548_);
lean_dec_ref_known(v_x_503_, 2);
v___x_549_ = lean_apply_5(v_h__4_508_, v_a_545_, v_a_546_, v_a_547_, v_a_548_, v_x_504_);
return v___x_549_;
}
else
{
lean_object* v_a_550_; lean_object* v_a_551_; lean_object* v___x_553_; uint8_t v_isShared_554_; uint8_t v_isSharedCheck_559_; 
lean_dec(v_h__4_508_);
v_a_550_ = lean_ctor_get(v_x_502_, 0);
v_a_551_ = lean_ctor_get(v_x_502_, 1);
v_isSharedCheck_559_ = !lean_is_exclusive(v_x_502_);
if (v_isSharedCheck_559_ == 0)
{
v___x_553_ = v_x_502_;
v_isShared_554_ = v_isSharedCheck_559_;
goto v_resetjp_552_;
}
else
{
lean_inc(v_a_551_);
lean_inc(v_a_550_);
lean_dec(v_x_502_);
v___x_553_ = lean_box(0);
v_isShared_554_ = v_isSharedCheck_559_;
goto v_resetjp_552_;
}
v_resetjp_552_:
{
lean_object* v___x_556_; 
if (v_isShared_554_ == 0)
{
v___x_556_ = v___x_553_;
goto v_reusejp_555_;
}
else
{
lean_object* v_reuseFailAlloc_558_; 
v_reuseFailAlloc_558_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v_reuseFailAlloc_558_, 0, v_a_550_);
lean_ctor_set(v_reuseFailAlloc_558_, 1, v_a_551_);
v___x_556_ = v_reuseFailAlloc_558_;
goto v_reusejp_555_;
}
v_reusejp_555_:
{
lean_object* v___x_557_; 
v___x_557_ = lean_apply_9(v_h__7_511_, v___x_556_, v_x_503_, v_x_504_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_557_;
}
}
}
}
case 4:
{
lean_dec(v_h__6_510_);
lean_dec(v_h__4_508_);
lean_dec(v_h__3_507_);
lean_dec(v_h__2_506_);
lean_dec(v_h__1_505_);
if (lean_obj_tag(v_x_503_) == 4)
{
lean_object* v_a_560_; lean_object* v_a_561_; lean_object* v_a_562_; lean_object* v_a_563_; lean_object* v___x_564_; 
lean_dec(v_h__7_511_);
v_a_560_ = lean_ctor_get(v_x_502_, 0);
lean_inc(v_a_560_);
v_a_561_ = lean_ctor_get(v_x_502_, 1);
lean_inc(v_a_561_);
lean_dec_ref_known(v_x_502_, 2);
v_a_562_ = lean_ctor_get(v_x_503_, 0);
lean_inc(v_a_562_);
v_a_563_ = lean_ctor_get(v_x_503_, 1);
lean_inc(v_a_563_);
lean_dec_ref_known(v_x_503_, 2);
v___x_564_ = lean_apply_5(v_h__5_509_, v_a_560_, v_a_561_, v_a_562_, v_a_563_, v_x_504_);
return v___x_564_;
}
else
{
lean_object* v_a_565_; lean_object* v_a_566_; lean_object* v___x_568_; uint8_t v_isShared_569_; uint8_t v_isSharedCheck_574_; 
lean_dec(v_h__5_509_);
v_a_565_ = lean_ctor_get(v_x_502_, 0);
v_a_566_ = lean_ctor_get(v_x_502_, 1);
v_isSharedCheck_574_ = !lean_is_exclusive(v_x_502_);
if (v_isSharedCheck_574_ == 0)
{
v___x_568_ = v_x_502_;
v_isShared_569_ = v_isSharedCheck_574_;
goto v_resetjp_567_;
}
else
{
lean_inc(v_a_566_);
lean_inc(v_a_565_);
lean_dec(v_x_502_);
v___x_568_ = lean_box(0);
v_isShared_569_ = v_isSharedCheck_574_;
goto v_resetjp_567_;
}
v_resetjp_567_:
{
lean_object* v___x_571_; 
if (v_isShared_569_ == 0)
{
v___x_571_ = v___x_568_;
goto v_reusejp_570_;
}
else
{
lean_object* v_reuseFailAlloc_573_; 
v_reuseFailAlloc_573_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v_reuseFailAlloc_573_, 0, v_a_565_);
lean_ctor_set(v_reuseFailAlloc_573_, 1, v_a_566_);
v___x_571_ = v_reuseFailAlloc_573_;
goto v_reusejp_570_;
}
v_reusejp_570_:
{
lean_object* v___x_572_; 
v___x_572_ = lean_apply_9(v_h__7_511_, v___x_571_, v_x_503_, v_x_504_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_572_;
}
}
}
}
default: 
{
lean_dec(v_h__5_509_);
lean_dec(v_h__4_508_);
lean_dec(v_h__3_507_);
lean_dec(v_h__2_506_);
lean_dec(v_h__1_505_);
if (lean_obj_tag(v_x_503_) == 5)
{
lean_object* v_a_575_; lean_object* v_a_576_; lean_object* v_a_577_; lean_object* v_a_578_; lean_object* v_a_579_; lean_object* v_a_580_; lean_object* v___x_581_; 
lean_dec(v_h__7_511_);
v_a_575_ = lean_ctor_get(v_x_502_, 0);
lean_inc(v_a_575_);
v_a_576_ = lean_ctor_get(v_x_502_, 1);
lean_inc(v_a_576_);
v_a_577_ = lean_ctor_get(v_x_502_, 2);
lean_inc(v_a_577_);
lean_dec_ref_known(v_x_502_, 3);
v_a_578_ = lean_ctor_get(v_x_503_, 0);
lean_inc(v_a_578_);
v_a_579_ = lean_ctor_get(v_x_503_, 1);
lean_inc(v_a_579_);
v_a_580_ = lean_ctor_get(v_x_503_, 2);
lean_inc(v_a_580_);
lean_dec_ref_known(v_x_503_, 3);
v___x_581_ = lean_apply_7(v_h__6_510_, v_a_575_, v_a_576_, v_a_577_, v_a_578_, v_a_579_, v_a_580_, v_x_504_);
return v___x_581_;
}
else
{
lean_object* v_a_582_; lean_object* v_a_583_; lean_object* v_a_584_; lean_object* v___x_586_; uint8_t v_isShared_587_; uint8_t v_isSharedCheck_592_; 
lean_dec(v_h__6_510_);
v_a_582_ = lean_ctor_get(v_x_502_, 0);
v_a_583_ = lean_ctor_get(v_x_502_, 1);
v_a_584_ = lean_ctor_get(v_x_502_, 2);
v_isSharedCheck_592_ = !lean_is_exclusive(v_x_502_);
if (v_isSharedCheck_592_ == 0)
{
v___x_586_ = v_x_502_;
v_isShared_587_ = v_isSharedCheck_592_;
goto v_resetjp_585_;
}
else
{
lean_inc(v_a_584_);
lean_inc(v_a_583_);
lean_inc(v_a_582_);
lean_dec(v_x_502_);
v___x_586_ = lean_box(0);
v_isShared_587_ = v_isSharedCheck_592_;
goto v_resetjp_585_;
}
v_resetjp_585_:
{
lean_object* v___x_589_; 
if (v_isShared_587_ == 0)
{
v___x_589_ = v___x_586_;
goto v_reusejp_588_;
}
else
{
lean_object* v_reuseFailAlloc_591_; 
v_reuseFailAlloc_591_ = lean_alloc_ctor(5, 3, 0);
lean_ctor_set(v_reuseFailAlloc_591_, 0, v_a_582_);
lean_ctor_set(v_reuseFailAlloc_591_, 1, v_a_583_);
lean_ctor_set(v_reuseFailAlloc_591_, 2, v_a_584_);
v___x_589_ = v_reuseFailAlloc_591_;
goto v_reusejp_588_;
}
v_reusejp_588_:
{
lean_object* v___x_590_; 
v___x_590_ = lean_apply_9(v_h__7_511_, v___x_589_, v_x_503_, v_x_504_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_590_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__3_splitter___boxed(lean_object* v_Op_593_, lean_object* v_V_594_, lean_object* v_K_595_, lean_object* v_motive_596_, lean_object* v_x_597_, lean_object* v_x_598_, lean_object* v_x_599_, lean_object* v_h__1_600_, lean_object* v_h__2_601_, lean_object* v_h__3_602_, lean_object* v_h__4_603_, lean_object* v_h__5_604_, lean_object* v_h__6_605_, lean_object* v_h__7_606_){
_start:
{
lean_object* v_res_607_; 
v_res_607_ = l___private_Bridge3_0__Bridge3_moveRec_match__3_splitter(v_Op_593_, v_V_594_, v_K_595_, v_motive_596_, v_x_597_, v_x_598_, v_x_599_, v_h__1_600_, v_h__2_601_, v_h__3_602_, v_h__4_603_, v_h__5_604_, v_h__6_605_, v_h__7_606_);
lean_dec_ref(v_K_595_);
return v_res_607_;
}
}
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__1_splitter___redArg(lean_object* v_cs_608_, lean_object* v_h__1_609_, lean_object* v_h__2_610_){
_start:
{
if (lean_obj_tag(v_cs_608_) == 0)
{
lean_object* v___x_611_; lean_object* v___x_612_; 
lean_dec(v_h__2_610_);
v___x_611_ = lean_box(0);
v___x_612_ = lean_apply_1(v_h__1_609_, v___x_611_);
return v___x_612_;
}
else
{
lean_object* v_head_613_; lean_object* v_tail_614_; lean_object* v___x_615_; 
lean_dec(v_h__1_609_);
v_head_613_ = lean_ctor_get(v_cs_608_, 0);
lean_inc(v_head_613_);
v_tail_614_ = lean_ctor_get(v_cs_608_, 1);
lean_inc(v_tail_614_);
lean_dec_ref_known(v_cs_608_, 2);
v___x_615_ = lean_apply_2(v_h__2_610_, v_head_613_, v_tail_614_);
return v___x_615_;
}
}
}
LEAN_EXPORT lean_object* l___private_Bridge3_0__Bridge3_moveRec_match__1_splitter(lean_object* v_Op_616_, lean_object* v_motive_617_, lean_object* v_cs_618_, lean_object* v_h__1_619_, lean_object* v_h__2_620_){
_start:
{
if (lean_obj_tag(v_cs_618_) == 0)
{
lean_object* v___x_621_; lean_object* v___x_622_; 
lean_dec(v_h__2_620_);
v___x_621_ = lean_box(0);
v___x_622_ = lean_apply_1(v_h__1_619_, v___x_621_);
return v___x_622_;
}
else
{
lean_object* v_head_623_; lean_object* v_tail_624_; lean_object* v___x_625_; 
lean_dec(v_h__1_619_);
v_head_623_ = lean_ctor_get(v_cs_618_, 0);
lean_inc(v_head_623_);
v_tail_624_ = lean_ctor_get(v_cs_618_, 1);
lean_inc(v_tail_624_);
lean_dec_ref_known(v_cs_618_, 2);
v___x_625_ = lean_apply_2(v_h__2_620_, v_head_623_, v_tail_624_);
return v___x_625_;
}
}
}
LEAN_EXPORT uint8_t l_Bridge3_moveOK2___redArg(lean_object* v_inst_626_, lean_object* v_K_627_, lean_object* v_p_628_, lean_object* v_q_629_, lean_object* v_cs_630_){
_start:
{
uint8_t v___x_631_; 
lean_inc(v_q_629_);
lean_inc_ref(v_K_627_);
v___x_631_ = l_Bridge3_raceFreeB___redArg(v_K_627_, v_q_629_);
if (v___x_631_ == 0)
{
lean_dec(v_cs_630_);
lean_dec(v_q_629_);
lean_dec(v_p_628_);
lean_dec_ref(v_K_627_);
lean_dec_ref(v_inst_626_);
return v___x_631_;
}
else
{
lean_object* v___x_632_; 
v___x_632_ = l_Bridge3_moveRec___redArg(v_inst_626_, v_K_627_, v_p_628_, v_q_629_, v_cs_630_);
if (lean_obj_tag(v___x_632_) == 0)
{
uint8_t v___x_633_; 
v___x_633_ = 0;
return v___x_633_;
}
else
{
lean_dec_ref_known(v___x_632_, 1);
return v___x_631_;
}
}
}
}
LEAN_EXPORT lean_object* l_Bridge3_moveOK2___redArg___boxed(lean_object* v_inst_634_, lean_object* v_K_635_, lean_object* v_p_636_, lean_object* v_q_637_, lean_object* v_cs_638_){
_start:
{
uint8_t v_res_639_; lean_object* v_r_640_; 
v_res_639_ = l_Bridge3_moveOK2___redArg(v_inst_634_, v_K_635_, v_p_636_, v_q_637_, v_cs_638_);
v_r_640_ = lean_box(v_res_639_);
return v_r_640_;
}
}
LEAN_EXPORT uint8_t l_Bridge3_moveOK2(lean_object* v_Op_641_, lean_object* v_V_642_, lean_object* v_inst_643_, lean_object* v_K_644_, lean_object* v_p_645_, lean_object* v_q_646_, lean_object* v_cs_647_){
_start:
{
uint8_t v___x_648_; 
v___x_648_ = l_Bridge3_moveOK2___redArg(v_inst_643_, v_K_644_, v_p_645_, v_q_646_, v_cs_647_);
return v___x_648_;
}
}
LEAN_EXPORT lean_object* l_Bridge3_moveOK2___boxed(lean_object* v_Op_649_, lean_object* v_V_650_, lean_object* v_inst_651_, lean_object* v_K_652_, lean_object* v_p_653_, lean_object* v_q_654_, lean_object* v_cs_655_){
_start:
{
uint8_t v_res_656_; lean_object* v_r_657_; 
v_res_656_ = l_Bridge3_moveOK2(v_Op_649_, v_V_650_, v_inst_651_, v_K_652_, v_p_653_, v_q_654_, v_cs_655_);
v_r_657_ = lean_box(v_res_656_);
return v_r_657_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Kernel(uint8_t builtin);
lean_object* initialize_TmLang(uint8_t builtin);
lean_object* initialize_Loose3(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Bridge3(uint8_t builtin) {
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
res = initialize_TmLang(builtin);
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
