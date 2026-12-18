// Lean compiler output
// Module: Bridge
// Imports: public import Init public meta import Init public import WorldModel2 public import Loose public import M8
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
lean_object* l_World2_rd(lean_object*);
uint8_t l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(lean_object*, lean_object*);
lean_object* l_World2_wr(lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* l_M8_tlit(lean_object*);
lean_object* l_M8_tadd(lean_object*, lean_object*);
lean_object* l_M8_tmul(lean_object*, lean_object*);
lean_object* l_M8_tlt(lean_object*, lean_object*);
uint8_t l_M8_check(lean_object*, lean_object*, lean_object*);
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
lean_object* l_M8_traw(lean_object*);
lean_object* l_M8_tite(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_ex2tm(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_updT(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_updT___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_sym(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_init(lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0___redArg___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_certFor(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_certFor___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_checkMove_spec__0___lam__0(lean_object*);
static const lean_closure_object l_List_all___at___00Bridge_checkMove_spec__0___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_List_all___at___00Bridge_checkMove_spec__0___lam__0, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* l_List_all___at___00Bridge_checkMove_spec__0___closed__0 = (const lean_object*)&l_List_all___at___00Bridge_checkMove_spec__0___closed__0_value;
LEAN_EXPORT uint8_t l_List_all___at___00Bridge_checkMove_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_checkMove_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge_checkMove(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_checkMove___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Bridge_indepB_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_indepB_spec__0___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00Bridge_indepB_spec__1(lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_indepB_spec__1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge_indepB(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_indepB___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge_raceFreeB(lean_object*);
LEAN_EXPORT lean_object* l_Bridge_raceFreeB___boxed(lean_object*);
LEAN_EXPORT uint8_t l_Bridge_moveOK(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_moveOK___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_moveRec(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__3_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__3_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Bridge_moveOK2(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_moveOK2___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Bridge_ex2tm(lean_object* v_00_u03c3_1_, lean_object* v_x_2_){
_start:
{
switch(lean_obj_tag(v_x_2_))
{
case 0:
{
lean_object* v_a_3_; lean_object* v___x_4_; 
v_a_3_ = lean_ctor_get(v_x_2_, 0);
lean_inc(v_a_3_);
lean_dec_ref_known(v_x_2_, 1);
v___x_4_ = lean_apply_1(v_00_u03c3_1_, v_a_3_);
return v___x_4_;
}
case 1:
{
lean_object* v_a_5_; lean_object* v___x_6_; 
lean_dec_ref(v_00_u03c3_1_);
v_a_5_ = lean_ctor_get(v_x_2_, 0);
lean_inc(v_a_5_);
lean_dec_ref_known(v_x_2_, 1);
v___x_6_ = l_M8_tlit(v_a_5_);
return v___x_6_;
}
case 2:
{
lean_object* v_a_7_; lean_object* v_a_8_; lean_object* v___x_9_; lean_object* v___x_10_; lean_object* v___x_11_; 
v_a_7_ = lean_ctor_get(v_x_2_, 0);
lean_inc_ref(v_a_7_);
v_a_8_ = lean_ctor_get(v_x_2_, 1);
lean_inc_ref(v_a_8_);
lean_dec_ref_known(v_x_2_, 2);
lean_inc_ref(v_00_u03c3_1_);
v___x_9_ = l_Bridge_ex2tm(v_00_u03c3_1_, v_a_7_);
v___x_10_ = l_Bridge_ex2tm(v_00_u03c3_1_, v_a_8_);
v___x_11_ = l_M8_tadd(v___x_9_, v___x_10_);
return v___x_11_;
}
case 3:
{
lean_object* v_a_12_; lean_object* v_a_13_; lean_object* v___x_14_; lean_object* v___x_15_; lean_object* v___x_16_; 
v_a_12_ = lean_ctor_get(v_x_2_, 0);
lean_inc_ref(v_a_12_);
v_a_13_ = lean_ctor_get(v_x_2_, 1);
lean_inc_ref(v_a_13_);
lean_dec_ref_known(v_x_2_, 2);
lean_inc_ref(v_00_u03c3_1_);
v___x_14_ = l_Bridge_ex2tm(v_00_u03c3_1_, v_a_12_);
v___x_15_ = l_Bridge_ex2tm(v_00_u03c3_1_, v_a_13_);
v___x_16_ = l_M8_tmul(v___x_14_, v___x_15_);
return v___x_16_;
}
default: 
{
lean_object* v_a_17_; lean_object* v_a_18_; lean_object* v___x_19_; lean_object* v___x_20_; lean_object* v___x_21_; 
v_a_17_ = lean_ctor_get(v_x_2_, 0);
lean_inc_ref(v_a_17_);
v_a_18_ = lean_ctor_get(v_x_2_, 1);
lean_inc_ref(v_a_18_);
lean_dec_ref_known(v_x_2_, 2);
lean_inc_ref(v_00_u03c3_1_);
v___x_19_ = l_Bridge_ex2tm(v_00_u03c3_1_, v_a_17_);
v___x_20_ = l_Bridge_ex2tm(v_00_u03c3_1_, v_a_18_);
v___x_21_ = l_M8_tlt(v___x_19_, v___x_20_);
return v___x_21_;
}
}
}
}
LEAN_EXPORT lean_object* l_Bridge_updT(lean_object* v_00_u03c3_22_, lean_object* v_c_23_, lean_object* v_t_24_, lean_object* v_k_25_){
_start:
{
uint8_t v___x_26_; 
v___x_26_ = lean_nat_dec_eq(v_k_25_, v_c_23_);
if (v___x_26_ == 0)
{
lean_object* v___x_27_; 
v___x_27_ = lean_apply_1(v_00_u03c3_22_, v_k_25_);
return v___x_27_;
}
else
{
lean_dec(v_k_25_);
lean_dec_ref(v_00_u03c3_22_);
lean_inc_ref(v_t_24_);
return v_t_24_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge_updT___boxed(lean_object* v_00_u03c3_28_, lean_object* v_c_29_, lean_object* v_t_30_, lean_object* v_k_31_){
_start:
{
lean_object* v_res_32_; 
v_res_32_ = l_Bridge_updT(v_00_u03c3_28_, v_c_29_, v_t_30_, v_k_31_);
lean_dec_ref(v_t_30_);
lean_dec(v_c_29_);
return v_res_32_;
}
}
LEAN_EXPORT lean_object* l_Bridge_sym(lean_object* v_x_33_, lean_object* v_x_34_, lean_object* v_a_35_){
_start:
{
lean_object* v_p_37_; lean_object* v_q_38_; lean_object* v_00_u03c3_39_; lean_object* v___y_40_; 
switch(lean_obj_tag(v_x_33_))
{
case 0:
{
lean_object* v___x_43_; 
v___x_43_ = lean_apply_1(v_x_34_, v_a_35_);
return v___x_43_;
}
case 1:
{
lean_object* v_a_44_; lean_object* v_a_45_; lean_object* v___x_46_; lean_object* v___x_47_; 
v_a_44_ = lean_ctor_get(v_x_33_, 0);
lean_inc(v_a_44_);
v_a_45_ = lean_ctor_get(v_x_33_, 1);
lean_inc_ref(v_a_45_);
lean_dec_ref_known(v_x_33_, 2);
lean_inc_ref(v_x_34_);
v___x_46_ = l_Bridge_ex2tm(v_x_34_, v_a_45_);
v___x_47_ = l_Bridge_updT(v_x_34_, v_a_44_, v___x_46_, v_a_35_);
lean_dec_ref(v___x_46_);
lean_dec(v_a_44_);
return v___x_47_;
}
case 2:
{
lean_object* v_a_48_; lean_object* v_a_49_; lean_object* v___x_50_; lean_object* v___x_51_; 
v_a_48_ = lean_ctor_get(v_x_33_, 0);
lean_inc(v_a_48_);
v_a_49_ = lean_ctor_get(v_x_33_, 1);
lean_inc(v_a_49_);
lean_dec_ref_known(v_x_33_, 2);
v___x_50_ = l_M8_traw(v_a_49_);
v___x_51_ = l_Bridge_updT(v_x_34_, v_a_48_, v___x_50_, v_a_35_);
lean_dec_ref(v___x_50_);
lean_dec(v_a_48_);
return v___x_51_;
}
case 5:
{
lean_object* v_a_52_; lean_object* v_a_53_; lean_object* v_a_54_; lean_object* v___x_55_; lean_object* v___x_56_; lean_object* v___x_57_; lean_object* v___x_58_; 
v_a_52_ = lean_ctor_get(v_x_33_, 0);
lean_inc_ref(v_a_52_);
v_a_53_ = lean_ctor_get(v_x_33_, 1);
lean_inc(v_a_53_);
v_a_54_ = lean_ctor_get(v_x_33_, 2);
lean_inc(v_a_54_);
lean_dec_ref_known(v_x_33_, 3);
lean_inc_ref_n(v_x_34_, 2);
v___x_55_ = l_Bridge_ex2tm(v_x_34_, v_a_52_);
lean_inc(v_a_35_);
v___x_56_ = l_Bridge_sym(v_a_53_, v_x_34_, v_a_35_);
v___x_57_ = l_Bridge_sym(v_a_54_, v_x_34_, v_a_35_);
v___x_58_ = l_M8_tite(v___x_55_, v___x_56_, v___x_57_);
return v___x_58_;
}
default: 
{
lean_object* v_a_59_; lean_object* v_a_60_; 
v_a_59_ = lean_ctor_get(v_x_33_, 0);
lean_inc(v_a_59_);
v_a_60_ = lean_ctor_get(v_x_33_, 1);
lean_inc(v_a_60_);
lean_dec(v_x_33_);
v_p_37_ = v_a_59_;
v_q_38_ = v_a_60_;
v_00_u03c3_39_ = v_x_34_;
v___y_40_ = v_a_35_;
goto v___jp_36_;
}
}
v___jp_36_:
{
lean_object* v___x_41_; 
v___x_41_ = lean_alloc_closure((void*)(l_Bridge_sym), 3, 2);
lean_closure_set(v___x_41_, 0, v_p_37_);
lean_closure_set(v___x_41_, 1, v_00_u03c3_39_);
v_x_33_ = v_q_38_;
v_x_34_ = v___x_41_;
v_a_35_ = v___y_40_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* l_Bridge_init(lean_object* v_i_61_){
_start:
{
lean_object* v___x_62_; 
v___x_62_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_62_, 0, v_i_61_);
return v___x_62_;
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0___redArg(lean_object* v_x_63_, lean_object* v_x_64_){
_start:
{
if (lean_obj_tag(v_x_64_) == 0)
{
lean_object* v___x_65_; 
v___x_65_ = lean_box(0);
return v___x_65_;
}
else
{
lean_object* v_head_66_; lean_object* v_tail_67_; lean_object* v_fst_68_; lean_object* v_snd_69_; uint8_t v___x_70_; 
v_head_66_ = lean_ctor_get(v_x_64_, 0);
v_tail_67_ = lean_ctor_get(v_x_64_, 1);
v_fst_68_ = lean_ctor_get(v_head_66_, 0);
v_snd_69_ = lean_ctor_get(v_head_66_, 1);
v___x_70_ = lean_nat_dec_eq(v_x_63_, v_fst_68_);
if (v___x_70_ == 0)
{
v_x_64_ = v_tail_67_;
goto _start;
}
else
{
lean_object* v___x_72_; 
lean_inc(v_snd_69_);
v___x_72_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_72_, 0, v_snd_69_);
return v___x_72_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0___redArg___boxed(lean_object* v_x_73_, lean_object* v_x_74_){
_start:
{
lean_object* v_res_75_; 
v_res_75_ = l_List_lookup___at___00Bridge_certFor_spec__0___redArg(v_x_73_, v_x_74_);
lean_dec(v_x_74_);
lean_dec(v_x_73_);
return v_res_75_;
}
}
LEAN_EXPORT lean_object* l_Bridge_certFor(lean_object* v_certs_76_, lean_object* v_k_77_){
_start:
{
lean_object* v___x_78_; 
v___x_78_ = l_List_lookup___at___00Bridge_certFor_spec__0___redArg(v_k_77_, v_certs_76_);
if (lean_obj_tag(v___x_78_) == 0)
{
lean_object* v___x_79_; 
v___x_79_ = lean_box(0);
return v___x_79_;
}
else
{
lean_object* v_val_80_; 
v_val_80_ = lean_ctor_get(v___x_78_, 0);
lean_inc(v_val_80_);
lean_dec_ref_known(v___x_78_, 1);
return v_val_80_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge_certFor___boxed(lean_object* v_certs_81_, lean_object* v_k_82_){
_start:
{
lean_object* v_res_83_; 
v_res_83_ = l_Bridge_certFor(v_certs_81_, v_k_82_);
lean_dec(v_k_82_);
lean_dec(v_certs_81_);
return v_res_83_;
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0(lean_object* v_00_u03b2_84_, lean_object* v_x_85_, lean_object* v_x_86_){
_start:
{
lean_object* v___x_87_; 
v___x_87_ = l_List_lookup___at___00Bridge_certFor_spec__0___redArg(v_x_85_, v_x_86_);
return v___x_87_;
}
}
LEAN_EXPORT lean_object* l_List_lookup___at___00Bridge_certFor_spec__0___boxed(lean_object* v_00_u03b2_88_, lean_object* v_x_89_, lean_object* v_x_90_){
_start:
{
lean_object* v_res_91_; 
v_res_91_ = l_List_lookup___at___00Bridge_certFor_spec__0(v_00_u03b2_88_, v_x_89_, v_x_90_);
lean_dec(v_x_90_);
lean_dec(v_x_89_);
return v_res_91_;
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_checkMove_spec__0___lam__0(lean_object* v___y_92_){
_start:
{
lean_object* v___x_93_; 
v___x_93_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_93_, 0, v___y_92_);
return v___x_93_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Bridge_checkMove_spec__0(lean_object* v_p_95_, lean_object* v_q_96_, lean_object* v_certs_97_, lean_object* v_x_98_){
_start:
{
if (lean_obj_tag(v_x_98_) == 0)
{
uint8_t v___x_99_; 
lean_dec(v_q_96_);
lean_dec(v_p_95_);
v___x_99_ = 1;
return v___x_99_;
}
else
{
lean_object* v_head_100_; lean_object* v_tail_101_; lean_object* v___f_102_; lean_object* v___x_103_; lean_object* v___x_104_; lean_object* v___x_105_; uint8_t v___x_106_; 
v_head_100_ = lean_ctor_get(v_x_98_, 0);
lean_inc_n(v_head_100_, 3);
v_tail_101_ = lean_ctor_get(v_x_98_, 1);
lean_inc(v_tail_101_);
lean_dec_ref_known(v_x_98_, 2);
v___f_102_ = ((lean_object*)(l_List_all___at___00Bridge_checkMove_spec__0___closed__0));
lean_inc(v_p_95_);
v___x_103_ = l_Bridge_sym(v_p_95_, v___f_102_, v_head_100_);
lean_inc(v_q_96_);
v___x_104_ = l_Bridge_sym(v_q_96_, v___f_102_, v_head_100_);
v___x_105_ = l_Bridge_certFor(v_certs_97_, v_head_100_);
lean_dec(v_head_100_);
v___x_106_ = l_M8_check(v___x_103_, v___x_104_, v___x_105_);
lean_dec_ref(v___x_104_);
if (v___x_106_ == 0)
{
lean_dec(v_tail_101_);
lean_dec(v_q_96_);
lean_dec(v_p_95_);
return v___x_106_;
}
else
{
v_x_98_ = v_tail_101_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_checkMove_spec__0___boxed(lean_object* v_p_108_, lean_object* v_q_109_, lean_object* v_certs_110_, lean_object* v_x_111_){
_start:
{
uint8_t v_res_112_; lean_object* v_r_113_; 
v_res_112_ = l_List_all___at___00Bridge_checkMove_spec__0(v_p_108_, v_q_109_, v_certs_110_, v_x_111_);
lean_dec(v_certs_110_);
v_r_113_ = lean_box(v_res_112_);
return v_r_113_;
}
}
LEAN_EXPORT uint8_t l_Bridge_checkMove(lean_object* v_p_114_, lean_object* v_q_115_, lean_object* v_certs_116_){
_start:
{
lean_object* v___x_117_; lean_object* v___x_118_; lean_object* v___x_119_; uint8_t v___x_120_; 
lean_inc(v_p_114_);
v___x_117_ = l_World2_wr(v_p_114_);
lean_inc(v_q_115_);
v___x_118_ = l_World2_wr(v_q_115_);
v___x_119_ = l_List_appendTR___redArg(v___x_117_, v___x_118_);
v___x_120_ = l_List_all___at___00Bridge_checkMove_spec__0(v_p_114_, v_q_115_, v_certs_116_, v___x_119_);
return v___x_120_;
}
}
LEAN_EXPORT lean_object* l_Bridge_checkMove___boxed(lean_object* v_p_121_, lean_object* v_q_122_, lean_object* v_certs_123_){
_start:
{
uint8_t v_res_124_; lean_object* v_r_125_; 
v_res_124_ = l_Bridge_checkMove(v_p_121_, v_q_122_, v_certs_123_);
lean_dec(v_certs_123_);
v_r_125_ = lean_box(v_res_124_);
return v_r_125_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Bridge_indepB_spec__0(lean_object* v_q_126_, lean_object* v_x_127_){
_start:
{
if (lean_obj_tag(v_x_127_) == 0)
{
uint8_t v___x_128_; 
lean_dec(v_q_126_);
v___x_128_ = 1;
return v___x_128_;
}
else
{
lean_object* v_head_129_; lean_object* v_tail_130_; lean_object* v___x_131_; uint8_t v___x_132_; 
v_head_129_ = lean_ctor_get(v_x_127_, 0);
v_tail_130_ = lean_ctor_get(v_x_127_, 1);
v___x_131_ = l_World2_rd(v_q_126_);
v___x_132_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_129_, v___x_131_);
lean_dec(v___x_131_);
if (v___x_132_ == 0)
{
lean_object* v___x_133_; uint8_t v___x_134_; 
lean_inc(v_q_126_);
v___x_133_ = l_World2_wr(v_q_126_);
v___x_134_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_129_, v___x_133_);
lean_dec(v___x_133_);
if (v___x_134_ == 0)
{
v_x_127_ = v_tail_130_;
goto _start;
}
else
{
lean_dec(v_q_126_);
return v___x_132_;
}
}
else
{
uint8_t v___x_136_; 
lean_dec(v_q_126_);
v___x_136_ = 0;
return v___x_136_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_indepB_spec__0___boxed(lean_object* v_q_137_, lean_object* v_x_138_){
_start:
{
uint8_t v_res_139_; lean_object* v_r_140_; 
v_res_139_ = l_List_all___at___00Bridge_indepB_spec__0(v_q_137_, v_x_138_);
lean_dec(v_x_138_);
v_r_140_ = lean_box(v_res_139_);
return v_r_140_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00Bridge_indepB_spec__1(lean_object* v_p_141_, uint8_t v___x_142_, lean_object* v_x_143_){
_start:
{
if (lean_obj_tag(v_x_143_) == 0)
{
uint8_t v___x_144_; 
v___x_144_ = 1;
return v___x_144_;
}
else
{
lean_object* v_head_145_; lean_object* v_tail_146_; lean_object* v___x_147_; uint8_t v___x_148_; 
v_head_145_ = lean_ctor_get(v_x_143_, 0);
v_tail_146_ = lean_ctor_get(v_x_143_, 1);
v___x_147_ = l_World2_rd(v_p_141_);
v___x_148_ = l_List_elem___at___00Lean_Meta_Occurrences_contains_spec__0(v_head_145_, v___x_147_);
lean_dec(v___x_147_);
if (v___x_148_ == 0)
{
if (v___x_142_ == 0)
{
return v___x_142_;
}
else
{
v_x_143_ = v_tail_146_;
goto _start;
}
}
else
{
uint8_t v___x_150_; 
v___x_150_ = 0;
return v___x_150_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00Bridge_indepB_spec__1___boxed(lean_object* v_p_151_, lean_object* v___x_152_, lean_object* v_x_153_){
_start:
{
uint8_t v___x_172__boxed_154_; uint8_t v_res_155_; lean_object* v_r_156_; 
v___x_172__boxed_154_ = lean_unbox(v___x_152_);
v_res_155_ = l_List_all___at___00Bridge_indepB_spec__1(v_p_151_, v___x_172__boxed_154_, v_x_153_);
lean_dec(v_x_153_);
lean_dec(v_p_151_);
v_r_156_ = lean_box(v_res_155_);
return v_r_156_;
}
}
LEAN_EXPORT uint8_t l_Bridge_indepB(lean_object* v_p_157_, lean_object* v_q_158_){
_start:
{
lean_object* v___x_159_; uint8_t v___x_160_; 
lean_inc(v_p_157_);
v___x_159_ = l_World2_wr(v_p_157_);
lean_inc(v_q_158_);
v___x_160_ = l_List_all___at___00Bridge_indepB_spec__0(v_q_158_, v___x_159_);
lean_dec(v___x_159_);
if (v___x_160_ == 0)
{
lean_dec(v_q_158_);
lean_dec(v_p_157_);
return v___x_160_;
}
else
{
lean_object* v___x_161_; uint8_t v___x_162_; 
v___x_161_ = l_World2_wr(v_q_158_);
v___x_162_ = l_List_all___at___00Bridge_indepB_spec__1(v_p_157_, v___x_160_, v___x_161_);
lean_dec(v___x_161_);
lean_dec(v_p_157_);
return v___x_162_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge_indepB___boxed(lean_object* v_p_163_, lean_object* v_q_164_){
_start:
{
uint8_t v_res_165_; lean_object* v_r_166_; 
v_res_165_ = l_Bridge_indepB(v_p_163_, v_q_164_);
v_r_166_ = lean_box(v_res_165_);
return v_r_166_;
}
}
LEAN_EXPORT uint8_t l_Bridge_raceFreeB(lean_object* v_x_167_){
_start:
{
switch(lean_obj_tag(v_x_167_))
{
case 3:
{
lean_object* v_a_168_; lean_object* v_a_169_; uint8_t v___x_170_; 
v_a_168_ = lean_ctor_get(v_x_167_, 0);
lean_inc(v_a_168_);
v_a_169_ = lean_ctor_get(v_x_167_, 1);
lean_inc(v_a_169_);
lean_dec_ref_known(v_x_167_, 2);
v___x_170_ = l_Bridge_raceFreeB(v_a_168_);
if (v___x_170_ == 0)
{
lean_dec(v_a_169_);
return v___x_170_;
}
else
{
v_x_167_ = v_a_169_;
goto _start;
}
}
case 4:
{
lean_object* v_a_172_; lean_object* v_a_173_; uint8_t v___x_174_; 
v_a_172_ = lean_ctor_get(v_x_167_, 0);
lean_inc_n(v_a_172_, 2);
v_a_173_ = lean_ctor_get(v_x_167_, 1);
lean_inc(v_a_173_);
lean_dec_ref_known(v_x_167_, 2);
v___x_174_ = l_Bridge_raceFreeB(v_a_172_);
if (v___x_174_ == 0)
{
lean_dec(v_a_173_);
lean_dec(v_a_172_);
return v___x_174_;
}
else
{
uint8_t v___x_175_; 
lean_inc(v_a_173_);
v___x_175_ = l_Bridge_raceFreeB(v_a_173_);
if (v___x_175_ == 0)
{
lean_dec(v_a_173_);
lean_dec(v_a_172_);
return v___x_175_;
}
else
{
uint8_t v___x_176_; 
v___x_176_ = l_Bridge_indepB(v_a_172_, v_a_173_);
return v___x_176_;
}
}
}
case 5:
{
lean_object* v_a_177_; lean_object* v_a_178_; uint8_t v___x_179_; 
v_a_177_ = lean_ctor_get(v_x_167_, 1);
lean_inc(v_a_177_);
v_a_178_ = lean_ctor_get(v_x_167_, 2);
lean_inc(v_a_178_);
lean_dec_ref_known(v_x_167_, 3);
v___x_179_ = l_Bridge_raceFreeB(v_a_177_);
if (v___x_179_ == 0)
{
lean_dec(v_a_178_);
return v___x_179_;
}
else
{
v_x_167_ = v_a_178_;
goto _start;
}
}
default: 
{
uint8_t v___x_181_; 
lean_dec(v_x_167_);
v___x_181_ = 1;
return v___x_181_;
}
}
}
}
LEAN_EXPORT lean_object* l_Bridge_raceFreeB___boxed(lean_object* v_x_182_){
_start:
{
uint8_t v_res_183_; lean_object* v_r_184_; 
v_res_183_ = l_Bridge_raceFreeB(v_x_182_);
v_r_184_ = lean_box(v_res_183_);
return v_r_184_;
}
}
LEAN_EXPORT uint8_t l_Bridge_moveOK(lean_object* v_p_185_, lean_object* v_q_186_, lean_object* v_certs_187_){
_start:
{
uint8_t v___x_188_; 
lean_inc(v_q_186_);
v___x_188_ = l_Bridge_raceFreeB(v_q_186_);
if (v___x_188_ == 0)
{
lean_dec(v_q_186_);
lean_dec(v_p_185_);
return v___x_188_;
}
else
{
uint8_t v___x_189_; 
v___x_189_ = l_Bridge_checkMove(v_p_185_, v_q_186_, v_certs_187_);
return v___x_189_;
}
}
}
LEAN_EXPORT lean_object* l_Bridge_moveOK___boxed(lean_object* v_p_190_, lean_object* v_q_191_, lean_object* v_certs_192_){
_start:
{
uint8_t v_res_193_; lean_object* v_r_194_; 
v_res_193_ = l_Bridge_moveOK(v_p_190_, v_q_191_, v_certs_192_);
lean_dec(v_certs_192_);
v_r_194_ = lean_box(v_res_193_);
return v_r_194_;
}
}
LEAN_EXPORT lean_object* l_Bridge_moveRec(lean_object* v_x_195_, lean_object* v_x_196_, lean_object* v_x_197_){
_start:
{
lean_object* v_p1_199_; lean_object* v_p2_200_; lean_object* v_q1_201_; lean_object* v_q2_202_; lean_object* v_cs_203_; 
switch(lean_obj_tag(v_x_195_))
{
case 0:
{
if (lean_obj_tag(v_x_196_) == 0)
{
lean_object* v___x_207_; 
v___x_207_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_207_, 0, v_x_197_);
return v___x_207_;
}
else
{
lean_object* v___x_208_; 
lean_dec(v_x_197_);
lean_dec(v_x_196_);
v___x_208_ = lean_box(0);
return v___x_208_;
}
}
case 1:
{
if (lean_obj_tag(v_x_196_) == 1)
{
if (lean_obj_tag(v_x_197_) == 0)
{
lean_object* v___x_209_; 
lean_dec_ref_known(v_x_196_, 2);
lean_dec_ref_known(v_x_195_, 2);
v___x_209_ = lean_box(0);
return v___x_209_;
}
else
{
lean_object* v_a_210_; lean_object* v_a_211_; lean_object* v_a_212_; lean_object* v_a_213_; lean_object* v_head_214_; lean_object* v_tail_215_; uint8_t v___x_216_; 
v_a_210_ = lean_ctor_get(v_x_195_, 0);
lean_inc(v_a_210_);
v_a_211_ = lean_ctor_get(v_x_195_, 1);
lean_inc_ref(v_a_211_);
lean_dec_ref_known(v_x_195_, 2);
v_a_212_ = lean_ctor_get(v_x_196_, 0);
lean_inc(v_a_212_);
v_a_213_ = lean_ctor_get(v_x_196_, 1);
lean_inc_ref(v_a_213_);
lean_dec_ref_known(v_x_196_, 2);
v_head_214_ = lean_ctor_get(v_x_197_, 0);
lean_inc(v_head_214_);
v_tail_215_ = lean_ctor_get(v_x_197_, 1);
lean_inc(v_tail_215_);
lean_dec_ref_known(v_x_197_, 2);
v___x_216_ = lean_nat_dec_eq(v_a_210_, v_a_212_);
lean_dec(v_a_212_);
lean_dec(v_a_210_);
if (v___x_216_ == 0)
{
lean_object* v___x_217_; 
lean_dec(v_tail_215_);
lean_dec(v_head_214_);
lean_dec_ref(v_a_213_);
lean_dec_ref(v_a_211_);
v___x_217_ = lean_box(0);
return v___x_217_;
}
else
{
lean_object* v___f_218_; lean_object* v___x_219_; lean_object* v___x_220_; uint8_t v___x_221_; 
v___f_218_ = ((lean_object*)(l_List_all___at___00Bridge_checkMove_spec__0___closed__0));
v___x_219_ = l_Bridge_ex2tm(v___f_218_, v_a_211_);
v___x_220_ = l_Bridge_ex2tm(v___f_218_, v_a_213_);
v___x_221_ = l_M8_check(v___x_219_, v___x_220_, v_head_214_);
lean_dec_ref(v___x_220_);
if (v___x_221_ == 0)
{
lean_object* v___x_222_; 
lean_dec(v_tail_215_);
v___x_222_ = lean_box(0);
return v___x_222_;
}
else
{
lean_object* v___x_223_; 
v___x_223_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_223_, 0, v_tail_215_);
return v___x_223_;
}
}
}
}
else
{
lean_object* v___x_224_; 
lean_dec_ref_known(v_x_195_, 2);
lean_dec(v_x_197_);
lean_dec(v_x_196_);
v___x_224_ = lean_box(0);
return v___x_224_;
}
}
case 2:
{
if (lean_obj_tag(v_x_196_) == 2)
{
lean_object* v_a_225_; lean_object* v_a_226_; lean_object* v_a_227_; lean_object* v_a_228_; uint8_t v___x_229_; 
v_a_225_ = lean_ctor_get(v_x_195_, 0);
lean_inc(v_a_225_);
v_a_226_ = lean_ctor_get(v_x_195_, 1);
lean_inc(v_a_226_);
lean_dec_ref_known(v_x_195_, 2);
v_a_227_ = lean_ctor_get(v_x_196_, 0);
lean_inc(v_a_227_);
v_a_228_ = lean_ctor_get(v_x_196_, 1);
lean_inc(v_a_228_);
lean_dec_ref_known(v_x_196_, 2);
v___x_229_ = lean_nat_dec_eq(v_a_225_, v_a_227_);
lean_dec(v_a_227_);
lean_dec(v_a_225_);
if (v___x_229_ == 0)
{
lean_object* v___x_230_; 
lean_dec(v_a_228_);
lean_dec(v_a_226_);
lean_dec(v_x_197_);
v___x_230_ = lean_box(0);
return v___x_230_;
}
else
{
uint8_t v___x_231_; 
v___x_231_ = lean_nat_dec_eq(v_a_226_, v_a_228_);
lean_dec(v_a_228_);
lean_dec(v_a_226_);
if (v___x_231_ == 0)
{
lean_object* v___x_232_; 
lean_dec(v_x_197_);
v___x_232_ = lean_box(0);
return v___x_232_;
}
else
{
lean_object* v___x_233_; 
v___x_233_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_233_, 0, v_x_197_);
return v___x_233_;
}
}
}
else
{
lean_object* v___x_234_; 
lean_dec_ref_known(v_x_195_, 2);
lean_dec(v_x_197_);
lean_dec(v_x_196_);
v___x_234_ = lean_box(0);
return v___x_234_;
}
}
case 3:
{
if (lean_obj_tag(v_x_196_) == 3)
{
lean_object* v_a_235_; lean_object* v_a_236_; lean_object* v_a_237_; lean_object* v_a_238_; 
v_a_235_ = lean_ctor_get(v_x_195_, 0);
lean_inc(v_a_235_);
v_a_236_ = lean_ctor_get(v_x_195_, 1);
lean_inc(v_a_236_);
lean_dec_ref_known(v_x_195_, 2);
v_a_237_ = lean_ctor_get(v_x_196_, 0);
lean_inc(v_a_237_);
v_a_238_ = lean_ctor_get(v_x_196_, 1);
lean_inc(v_a_238_);
lean_dec_ref_known(v_x_196_, 2);
v_p1_199_ = v_a_235_;
v_p2_200_ = v_a_236_;
v_q1_201_ = v_a_237_;
v_q2_202_ = v_a_238_;
v_cs_203_ = v_x_197_;
goto v___jp_198_;
}
else
{
lean_object* v___x_239_; 
lean_dec_ref_known(v_x_195_, 2);
lean_dec(v_x_197_);
lean_dec(v_x_196_);
v___x_239_ = lean_box(0);
return v___x_239_;
}
}
case 4:
{
if (lean_obj_tag(v_x_196_) == 4)
{
lean_object* v_a_240_; lean_object* v_a_241_; lean_object* v_a_242_; lean_object* v_a_243_; 
v_a_240_ = lean_ctor_get(v_x_195_, 0);
lean_inc(v_a_240_);
v_a_241_ = lean_ctor_get(v_x_195_, 1);
lean_inc(v_a_241_);
lean_dec_ref_known(v_x_195_, 2);
v_a_242_ = lean_ctor_get(v_x_196_, 0);
lean_inc(v_a_242_);
v_a_243_ = lean_ctor_get(v_x_196_, 1);
lean_inc(v_a_243_);
lean_dec_ref_known(v_x_196_, 2);
v_p1_199_ = v_a_240_;
v_p2_200_ = v_a_241_;
v_q1_201_ = v_a_242_;
v_q2_202_ = v_a_243_;
v_cs_203_ = v_x_197_;
goto v___jp_198_;
}
else
{
lean_object* v___x_244_; 
lean_dec_ref_known(v_x_195_, 2);
lean_dec(v_x_197_);
lean_dec(v_x_196_);
v___x_244_ = lean_box(0);
return v___x_244_;
}
}
default: 
{
if (lean_obj_tag(v_x_196_) == 5)
{
if (lean_obj_tag(v_x_197_) == 0)
{
lean_object* v___x_245_; 
lean_dec_ref_known(v_x_196_, 3);
lean_dec_ref_known(v_x_195_, 3);
v___x_245_ = lean_box(0);
return v___x_245_;
}
else
{
lean_object* v_a_246_; lean_object* v_a_247_; lean_object* v_a_248_; lean_object* v_a_249_; lean_object* v_a_250_; lean_object* v_a_251_; lean_object* v_head_252_; lean_object* v_tail_253_; lean_object* v___f_254_; lean_object* v___x_255_; lean_object* v___x_256_; uint8_t v___x_257_; 
v_a_246_ = lean_ctor_get(v_x_195_, 0);
lean_inc_ref(v_a_246_);
v_a_247_ = lean_ctor_get(v_x_195_, 1);
lean_inc(v_a_247_);
v_a_248_ = lean_ctor_get(v_x_195_, 2);
lean_inc(v_a_248_);
lean_dec_ref_known(v_x_195_, 3);
v_a_249_ = lean_ctor_get(v_x_196_, 0);
lean_inc_ref(v_a_249_);
v_a_250_ = lean_ctor_get(v_x_196_, 1);
lean_inc(v_a_250_);
v_a_251_ = lean_ctor_get(v_x_196_, 2);
lean_inc(v_a_251_);
lean_dec_ref_known(v_x_196_, 3);
v_head_252_ = lean_ctor_get(v_x_197_, 0);
lean_inc(v_head_252_);
v_tail_253_ = lean_ctor_get(v_x_197_, 1);
lean_inc(v_tail_253_);
lean_dec_ref_known(v_x_197_, 2);
v___f_254_ = ((lean_object*)(l_List_all___at___00Bridge_checkMove_spec__0___closed__0));
v___x_255_ = l_Bridge_ex2tm(v___f_254_, v_a_246_);
v___x_256_ = l_Bridge_ex2tm(v___f_254_, v_a_249_);
v___x_257_ = l_M8_check(v___x_255_, v___x_256_, v_head_252_);
lean_dec_ref(v___x_256_);
if (v___x_257_ == 0)
{
lean_object* v___x_258_; 
lean_dec(v_tail_253_);
lean_dec(v_a_251_);
lean_dec(v_a_250_);
lean_dec(v_a_248_);
lean_dec(v_a_247_);
v___x_258_ = lean_box(0);
return v___x_258_;
}
else
{
lean_object* v___x_259_; 
v___x_259_ = l_Bridge_moveRec(v_a_247_, v_a_250_, v_tail_253_);
if (lean_obj_tag(v___x_259_) == 0)
{
lean_dec(v_a_251_);
lean_dec(v_a_248_);
return v___x_259_;
}
else
{
lean_object* v_val_260_; 
v_val_260_ = lean_ctor_get(v___x_259_, 0);
lean_inc(v_val_260_);
lean_dec_ref_known(v___x_259_, 1);
v_x_195_ = v_a_248_;
v_x_196_ = v_a_251_;
v_x_197_ = v_val_260_;
goto _start;
}
}
}
}
else
{
lean_object* v___x_262_; 
lean_dec_ref_known(v_x_195_, 3);
lean_dec(v_x_197_);
lean_dec(v_x_196_);
v___x_262_ = lean_box(0);
return v___x_262_;
}
}
}
v___jp_198_:
{
lean_object* v___x_204_; 
v___x_204_ = l_Bridge_moveRec(v_p1_199_, v_q1_201_, v_cs_203_);
if (lean_obj_tag(v___x_204_) == 0)
{
lean_dec(v_q2_202_);
lean_dec(v_p2_200_);
return v___x_204_;
}
else
{
lean_object* v_val_205_; 
v_val_205_ = lean_ctor_get(v___x_204_, 0);
lean_inc(v_val_205_);
lean_dec_ref_known(v___x_204_, 1);
v_x_195_ = v_p2_200_;
v_x_196_ = v_q2_202_;
v_x_197_ = v_val_205_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__3_splitter___redArg(lean_object* v_x_263_, lean_object* v_x_264_, lean_object* v_x_265_, lean_object* v_h__1_266_, lean_object* v_h__2_267_, lean_object* v_h__3_268_, lean_object* v_h__4_269_, lean_object* v_h__5_270_, lean_object* v_h__6_271_, lean_object* v_h__7_272_){
_start:
{
switch(lean_obj_tag(v_x_263_))
{
case 0:
{
lean_dec(v_h__6_271_);
lean_dec(v_h__5_270_);
lean_dec(v_h__4_269_);
lean_dec(v_h__3_268_);
lean_dec(v_h__2_267_);
if (lean_obj_tag(v_x_264_) == 0)
{
lean_object* v___x_273_; 
lean_dec(v_h__7_272_);
v___x_273_ = lean_apply_1(v_h__1_266_, v_x_265_);
return v___x_273_;
}
else
{
lean_object* v___x_274_; 
lean_dec(v_h__1_266_);
v___x_274_ = lean_apply_9(v_h__7_272_, v_x_263_, v_x_264_, v_x_265_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_274_;
}
}
case 1:
{
lean_dec(v_h__6_271_);
lean_dec(v_h__5_270_);
lean_dec(v_h__4_269_);
lean_dec(v_h__3_268_);
lean_dec(v_h__1_266_);
if (lean_obj_tag(v_x_264_) == 1)
{
lean_object* v_a_275_; lean_object* v_a_276_; lean_object* v_a_277_; lean_object* v_a_278_; lean_object* v___x_279_; 
lean_dec(v_h__7_272_);
v_a_275_ = lean_ctor_get(v_x_263_, 0);
lean_inc(v_a_275_);
v_a_276_ = lean_ctor_get(v_x_263_, 1);
lean_inc_ref(v_a_276_);
lean_dec_ref_known(v_x_263_, 2);
v_a_277_ = lean_ctor_get(v_x_264_, 0);
lean_inc(v_a_277_);
v_a_278_ = lean_ctor_get(v_x_264_, 1);
lean_inc_ref(v_a_278_);
lean_dec_ref_known(v_x_264_, 2);
v___x_279_ = lean_apply_5(v_h__2_267_, v_a_275_, v_a_276_, v_a_277_, v_a_278_, v_x_265_);
return v___x_279_;
}
else
{
lean_object* v___x_280_; 
lean_dec(v_h__2_267_);
v___x_280_ = lean_apply_9(v_h__7_272_, v_x_263_, v_x_264_, v_x_265_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_280_;
}
}
case 2:
{
lean_dec(v_h__6_271_);
lean_dec(v_h__5_270_);
lean_dec(v_h__4_269_);
lean_dec(v_h__2_267_);
lean_dec(v_h__1_266_);
if (lean_obj_tag(v_x_264_) == 2)
{
lean_object* v_a_281_; lean_object* v_a_282_; lean_object* v_a_283_; lean_object* v_a_284_; lean_object* v___x_285_; 
lean_dec(v_h__7_272_);
v_a_281_ = lean_ctor_get(v_x_263_, 0);
lean_inc(v_a_281_);
v_a_282_ = lean_ctor_get(v_x_263_, 1);
lean_inc(v_a_282_);
lean_dec_ref_known(v_x_263_, 2);
v_a_283_ = lean_ctor_get(v_x_264_, 0);
lean_inc(v_a_283_);
v_a_284_ = lean_ctor_get(v_x_264_, 1);
lean_inc(v_a_284_);
lean_dec_ref_known(v_x_264_, 2);
v___x_285_ = lean_apply_5(v_h__3_268_, v_a_281_, v_a_282_, v_a_283_, v_a_284_, v_x_265_);
return v___x_285_;
}
else
{
lean_object* v___x_286_; 
lean_dec(v_h__3_268_);
v___x_286_ = lean_apply_9(v_h__7_272_, v_x_263_, v_x_264_, v_x_265_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_286_;
}
}
case 3:
{
lean_dec(v_h__6_271_);
lean_dec(v_h__5_270_);
lean_dec(v_h__3_268_);
lean_dec(v_h__2_267_);
lean_dec(v_h__1_266_);
if (lean_obj_tag(v_x_264_) == 3)
{
lean_object* v_a_287_; lean_object* v_a_288_; lean_object* v_a_289_; lean_object* v_a_290_; lean_object* v___x_291_; 
lean_dec(v_h__7_272_);
v_a_287_ = lean_ctor_get(v_x_263_, 0);
lean_inc(v_a_287_);
v_a_288_ = lean_ctor_get(v_x_263_, 1);
lean_inc(v_a_288_);
lean_dec_ref_known(v_x_263_, 2);
v_a_289_ = lean_ctor_get(v_x_264_, 0);
lean_inc(v_a_289_);
v_a_290_ = lean_ctor_get(v_x_264_, 1);
lean_inc(v_a_290_);
lean_dec_ref_known(v_x_264_, 2);
v___x_291_ = lean_apply_5(v_h__4_269_, v_a_287_, v_a_288_, v_a_289_, v_a_290_, v_x_265_);
return v___x_291_;
}
else
{
lean_object* v___x_292_; 
lean_dec(v_h__4_269_);
v___x_292_ = lean_apply_9(v_h__7_272_, v_x_263_, v_x_264_, v_x_265_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_292_;
}
}
case 4:
{
lean_dec(v_h__6_271_);
lean_dec(v_h__4_269_);
lean_dec(v_h__3_268_);
lean_dec(v_h__2_267_);
lean_dec(v_h__1_266_);
if (lean_obj_tag(v_x_264_) == 4)
{
lean_object* v_a_293_; lean_object* v_a_294_; lean_object* v_a_295_; lean_object* v_a_296_; lean_object* v___x_297_; 
lean_dec(v_h__7_272_);
v_a_293_ = lean_ctor_get(v_x_263_, 0);
lean_inc(v_a_293_);
v_a_294_ = lean_ctor_get(v_x_263_, 1);
lean_inc(v_a_294_);
lean_dec_ref_known(v_x_263_, 2);
v_a_295_ = lean_ctor_get(v_x_264_, 0);
lean_inc(v_a_295_);
v_a_296_ = lean_ctor_get(v_x_264_, 1);
lean_inc(v_a_296_);
lean_dec_ref_known(v_x_264_, 2);
v___x_297_ = lean_apply_5(v_h__5_270_, v_a_293_, v_a_294_, v_a_295_, v_a_296_, v_x_265_);
return v___x_297_;
}
else
{
lean_object* v___x_298_; 
lean_dec(v_h__5_270_);
v___x_298_ = lean_apply_9(v_h__7_272_, v_x_263_, v_x_264_, v_x_265_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_298_;
}
}
default: 
{
lean_dec(v_h__5_270_);
lean_dec(v_h__4_269_);
lean_dec(v_h__3_268_);
lean_dec(v_h__2_267_);
lean_dec(v_h__1_266_);
if (lean_obj_tag(v_x_264_) == 5)
{
lean_object* v_a_299_; lean_object* v_a_300_; lean_object* v_a_301_; lean_object* v_a_302_; lean_object* v_a_303_; lean_object* v_a_304_; lean_object* v___x_305_; 
lean_dec(v_h__7_272_);
v_a_299_ = lean_ctor_get(v_x_263_, 0);
lean_inc_ref(v_a_299_);
v_a_300_ = lean_ctor_get(v_x_263_, 1);
lean_inc(v_a_300_);
v_a_301_ = lean_ctor_get(v_x_263_, 2);
lean_inc(v_a_301_);
lean_dec_ref_known(v_x_263_, 3);
v_a_302_ = lean_ctor_get(v_x_264_, 0);
lean_inc_ref(v_a_302_);
v_a_303_ = lean_ctor_get(v_x_264_, 1);
lean_inc(v_a_303_);
v_a_304_ = lean_ctor_get(v_x_264_, 2);
lean_inc(v_a_304_);
lean_dec_ref_known(v_x_264_, 3);
v___x_305_ = lean_apply_7(v_h__6_271_, v_a_299_, v_a_300_, v_a_301_, v_a_302_, v_a_303_, v_a_304_, v_x_265_);
return v___x_305_;
}
else
{
lean_object* v___x_306_; 
lean_dec(v_h__6_271_);
v___x_306_ = lean_apply_9(v_h__7_272_, v_x_263_, v_x_264_, v_x_265_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_306_;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__3_splitter(lean_object* v_motive_307_, lean_object* v_x_308_, lean_object* v_x_309_, lean_object* v_x_310_, lean_object* v_h__1_311_, lean_object* v_h__2_312_, lean_object* v_h__3_313_, lean_object* v_h__4_314_, lean_object* v_h__5_315_, lean_object* v_h__6_316_, lean_object* v_h__7_317_){
_start:
{
switch(lean_obj_tag(v_x_308_))
{
case 0:
{
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
if (lean_obj_tag(v_x_309_) == 0)
{
lean_object* v___x_318_; 
lean_dec(v_h__7_317_);
v___x_318_ = lean_apply_1(v_h__1_311_, v_x_310_);
return v___x_318_;
}
else
{
lean_object* v___x_319_; 
lean_dec(v_h__1_311_);
v___x_319_ = lean_apply_9(v_h__7_317_, v_x_308_, v_x_309_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_319_;
}
}
case 1:
{
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__1_311_);
if (lean_obj_tag(v_x_309_) == 1)
{
lean_object* v_a_320_; lean_object* v_a_321_; lean_object* v_a_322_; lean_object* v_a_323_; lean_object* v___x_324_; 
lean_dec(v_h__7_317_);
v_a_320_ = lean_ctor_get(v_x_308_, 0);
lean_inc(v_a_320_);
v_a_321_ = lean_ctor_get(v_x_308_, 1);
lean_inc_ref(v_a_321_);
lean_dec_ref_known(v_x_308_, 2);
v_a_322_ = lean_ctor_get(v_x_309_, 0);
lean_inc(v_a_322_);
v_a_323_ = lean_ctor_get(v_x_309_, 1);
lean_inc_ref(v_a_323_);
lean_dec_ref_known(v_x_309_, 2);
v___x_324_ = lean_apply_5(v_h__2_312_, v_a_320_, v_a_321_, v_a_322_, v_a_323_, v_x_310_);
return v___x_324_;
}
else
{
lean_object* v___x_325_; 
lean_dec(v_h__2_312_);
v___x_325_ = lean_apply_9(v_h__7_317_, v_x_308_, v_x_309_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_325_;
}
}
case 2:
{
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
if (lean_obj_tag(v_x_309_) == 2)
{
lean_object* v_a_326_; lean_object* v_a_327_; lean_object* v_a_328_; lean_object* v_a_329_; lean_object* v___x_330_; 
lean_dec(v_h__7_317_);
v_a_326_ = lean_ctor_get(v_x_308_, 0);
lean_inc(v_a_326_);
v_a_327_ = lean_ctor_get(v_x_308_, 1);
lean_inc(v_a_327_);
lean_dec_ref_known(v_x_308_, 2);
v_a_328_ = lean_ctor_get(v_x_309_, 0);
lean_inc(v_a_328_);
v_a_329_ = lean_ctor_get(v_x_309_, 1);
lean_inc(v_a_329_);
lean_dec_ref_known(v_x_309_, 2);
v___x_330_ = lean_apply_5(v_h__3_313_, v_a_326_, v_a_327_, v_a_328_, v_a_329_, v_x_310_);
return v___x_330_;
}
else
{
lean_object* v___x_331_; 
lean_dec(v_h__3_313_);
v___x_331_ = lean_apply_9(v_h__7_317_, v_x_308_, v_x_309_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_331_;
}
}
case 3:
{
lean_dec(v_h__6_316_);
lean_dec(v_h__5_315_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
if (lean_obj_tag(v_x_309_) == 3)
{
lean_object* v_a_332_; lean_object* v_a_333_; lean_object* v_a_334_; lean_object* v_a_335_; lean_object* v___x_336_; 
lean_dec(v_h__7_317_);
v_a_332_ = lean_ctor_get(v_x_308_, 0);
lean_inc(v_a_332_);
v_a_333_ = lean_ctor_get(v_x_308_, 1);
lean_inc(v_a_333_);
lean_dec_ref_known(v_x_308_, 2);
v_a_334_ = lean_ctor_get(v_x_309_, 0);
lean_inc(v_a_334_);
v_a_335_ = lean_ctor_get(v_x_309_, 1);
lean_inc(v_a_335_);
lean_dec_ref_known(v_x_309_, 2);
v___x_336_ = lean_apply_5(v_h__4_314_, v_a_332_, v_a_333_, v_a_334_, v_a_335_, v_x_310_);
return v___x_336_;
}
else
{
lean_object* v___x_337_; 
lean_dec(v_h__4_314_);
v___x_337_ = lean_apply_9(v_h__7_317_, v_x_308_, v_x_309_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_337_;
}
}
case 4:
{
lean_dec(v_h__6_316_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
if (lean_obj_tag(v_x_309_) == 4)
{
lean_object* v_a_338_; lean_object* v_a_339_; lean_object* v_a_340_; lean_object* v_a_341_; lean_object* v___x_342_; 
lean_dec(v_h__7_317_);
v_a_338_ = lean_ctor_get(v_x_308_, 0);
lean_inc(v_a_338_);
v_a_339_ = lean_ctor_get(v_x_308_, 1);
lean_inc(v_a_339_);
lean_dec_ref_known(v_x_308_, 2);
v_a_340_ = lean_ctor_get(v_x_309_, 0);
lean_inc(v_a_340_);
v_a_341_ = lean_ctor_get(v_x_309_, 1);
lean_inc(v_a_341_);
lean_dec_ref_known(v_x_309_, 2);
v___x_342_ = lean_apply_5(v_h__5_315_, v_a_338_, v_a_339_, v_a_340_, v_a_341_, v_x_310_);
return v___x_342_;
}
else
{
lean_object* v___x_343_; 
lean_dec(v_h__5_315_);
v___x_343_ = lean_apply_9(v_h__7_317_, v_x_308_, v_x_309_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_343_;
}
}
default: 
{
lean_dec(v_h__5_315_);
lean_dec(v_h__4_314_);
lean_dec(v_h__3_313_);
lean_dec(v_h__2_312_);
lean_dec(v_h__1_311_);
if (lean_obj_tag(v_x_309_) == 5)
{
lean_object* v_a_344_; lean_object* v_a_345_; lean_object* v_a_346_; lean_object* v_a_347_; lean_object* v_a_348_; lean_object* v_a_349_; lean_object* v___x_350_; 
lean_dec(v_h__7_317_);
v_a_344_ = lean_ctor_get(v_x_308_, 0);
lean_inc_ref(v_a_344_);
v_a_345_ = lean_ctor_get(v_x_308_, 1);
lean_inc(v_a_345_);
v_a_346_ = lean_ctor_get(v_x_308_, 2);
lean_inc(v_a_346_);
lean_dec_ref_known(v_x_308_, 3);
v_a_347_ = lean_ctor_get(v_x_309_, 0);
lean_inc_ref(v_a_347_);
v_a_348_ = lean_ctor_get(v_x_309_, 1);
lean_inc(v_a_348_);
v_a_349_ = lean_ctor_get(v_x_309_, 2);
lean_inc(v_a_349_);
lean_dec_ref_known(v_x_309_, 3);
v___x_350_ = lean_apply_7(v_h__6_316_, v_a_344_, v_a_345_, v_a_346_, v_a_347_, v_a_348_, v_a_349_, v_x_310_);
return v___x_350_;
}
else
{
lean_object* v___x_351_; 
lean_dec(v_h__6_316_);
v___x_351_ = lean_apply_9(v_h__7_317_, v_x_308_, v_x_309_, v_x_310_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_351_;
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__1_splitter___redArg(lean_object* v_cs_352_, lean_object* v_h__1_353_, lean_object* v_h__2_354_){
_start:
{
if (lean_obj_tag(v_cs_352_) == 0)
{
lean_object* v___x_355_; lean_object* v___x_356_; 
lean_dec(v_h__2_354_);
v___x_355_ = lean_box(0);
v___x_356_ = lean_apply_1(v_h__1_353_, v___x_355_);
return v___x_356_;
}
else
{
lean_object* v_head_357_; lean_object* v_tail_358_; lean_object* v___x_359_; 
lean_dec(v_h__1_353_);
v_head_357_ = lean_ctor_get(v_cs_352_, 0);
lean_inc(v_head_357_);
v_tail_358_ = lean_ctor_get(v_cs_352_, 1);
lean_inc(v_tail_358_);
lean_dec_ref_known(v_cs_352_, 2);
v___x_359_ = lean_apply_2(v_h__2_354_, v_head_357_, v_tail_358_);
return v___x_359_;
}
}
}
LEAN_EXPORT lean_object* l___private_Bridge_0__Bridge_moveRec_match__1_splitter(lean_object* v_motive_360_, lean_object* v_cs_361_, lean_object* v_h__1_362_, lean_object* v_h__2_363_){
_start:
{
if (lean_obj_tag(v_cs_361_) == 0)
{
lean_object* v___x_364_; lean_object* v___x_365_; 
lean_dec(v_h__2_363_);
v___x_364_ = lean_box(0);
v___x_365_ = lean_apply_1(v_h__1_362_, v___x_364_);
return v___x_365_;
}
else
{
lean_object* v_head_366_; lean_object* v_tail_367_; lean_object* v___x_368_; 
lean_dec(v_h__1_362_);
v_head_366_ = lean_ctor_get(v_cs_361_, 0);
lean_inc(v_head_366_);
v_tail_367_ = lean_ctor_get(v_cs_361_, 1);
lean_inc(v_tail_367_);
lean_dec_ref_known(v_cs_361_, 2);
v___x_368_ = lean_apply_2(v_h__2_363_, v_head_366_, v_tail_367_);
return v___x_368_;
}
}
}
LEAN_EXPORT uint8_t l_Bridge_moveOK2(lean_object* v_p_369_, lean_object* v_q_370_, lean_object* v_cs_371_){
_start:
{
uint8_t v___x_372_; 
lean_inc(v_q_370_);
v___x_372_ = l_Bridge_raceFreeB(v_q_370_);
if (v___x_372_ == 0)
{
lean_dec(v_cs_371_);
lean_dec(v_q_370_);
lean_dec(v_p_369_);
return v___x_372_;
}
else
{
lean_object* v___x_373_; 
v___x_373_ = l_Bridge_moveRec(v_p_369_, v_q_370_, v_cs_371_);
if (lean_obj_tag(v___x_373_) == 0)
{
uint8_t v___x_374_; 
v___x_374_ = 0;
return v___x_374_;
}
else
{
lean_dec_ref_known(v___x_373_, 1);
return v___x_372_;
}
}
}
}
LEAN_EXPORT lean_object* l_Bridge_moveOK2___boxed(lean_object* v_p_375_, lean_object* v_q_376_, lean_object* v_cs_377_){
_start:
{
uint8_t v_res_378_; lean_object* v_r_379_; 
v_res_378_ = l_Bridge_moveOK2(v_p_375_, v_q_376_, v_cs_377_);
v_r_379_ = lean_box(v_res_378_);
return v_r_379_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_WorldModel2(uint8_t builtin);
lean_object* initialize_Loose(uint8_t builtin);
lean_object* initialize_M8(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Bridge(uint8_t builtin) {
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
res = initialize_Loose(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_M8(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
