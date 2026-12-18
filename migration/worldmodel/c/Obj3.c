// Lean compiler output
// Module: Obj3
// Imports: public import Init public meta import Init public import Bridge3 public import Outside3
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
lean_object* l_Bridge3_init(lean_object*, lean_object*);
lean_object* l_Bridge3_sym___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Bridge3_certFor___redArg(lean_object*, lean_object*);
uint8_t l_Bridge3_Calc_check___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_instDecidableEqNat___boxed(lean_object*, lean_object*);
lean_object* l_instBEqOfDecidableEq___redArg___lam__0___boxed(lean_object*, lean_object*, lean_object*);
uint8_t l_List_elem___redArg(lean_object*, lean_object*, lean_object*);
lean_object* l_World3_wr___redArg(lean_object*);
uint8_t l_List_all___redArg(lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
uint8_t l_Bridge3_raceFreeB___redArg(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
uint8_t l_Kernel_beq___redArg(lean_object*, lean_object*, lean_object*);
lean_object* l_Bridge3_moveRec___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_eqT_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_eqT_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_frame_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_frame_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_Obj3_atomOK___redArg___lam__0___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Obj3_atomOK___redArg___lam__0___closed__0;
LEAN_EXPORT uint8_t l_Obj3_atomOK___redArg___lam__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_atomOK___redArg___lam__0___boxed(lean_object*, lean_object*);
static const lean_closure_object l_Obj3_atomOK___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*1, .m_other = 0, .m_tag = 245}, .m_fun = (void*)l_Bridge3_init, .m_arity = 2, .m_num_fixed = 1, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))} };
static const lean_object* l_Obj3_atomOK___redArg___closed__0 = (const lean_object*)&l_Obj3_atomOK___redArg___closed__0_value;
LEAN_EXPORT uint8_t l_Obj3_atomOK___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_atomOK___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_atomOK(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_atomOK___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_wishOK___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_wishOK___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_wishOK(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_wishOK___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_validD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_validD___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_validD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_validD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_cmdBeq___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_cmdBeq___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_cmdBeq(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_cmdBeq___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_cmdBeq_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_cmdBeq_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_cmdBeq_match__1_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_moveRecS___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_moveRecS(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_moveRecS_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_moveRecS_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_moveRecS_match__1_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_moveOKS___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_moveOKS___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_Obj3_moveOKS(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_moveOKS___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Object_move___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Object_move(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_step___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_step(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_undo___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_undo(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_undo___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_redo___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_redo(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Hist_redo___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl___redArg(lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_built_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_built_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_built_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_noProposal_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_noProposal_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_noProposal_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_outOfFuel_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_outOfFuel_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_Verdict_outOfFuel_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_search___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_search(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_search_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_search_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_search_match__1_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_Hist_step_match__1_splitter___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_Hist_step_match__1_splitter(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_Hist_step_match__1_splitter___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl___redArg(lean_object* v_x_1_){
_start:
{
lean_object* v___x_2_; 
v___x_2_ = lean_obj_tag_nat(v_x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl___redArg___boxed(lean_object* v_x_3_){
_start:
{
lean_object* v_res_4_; 
v_res_4_ = l_Obj3_WAtom_ctorIdx___impl___redArg(v_x_3_);
lean_dec_ref(v_x_3_);
return v_res_4_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl(lean_object* v_Op_5_, lean_object* v_x_6_){
_start:
{
lean_object* v___x_7_; 
v___x_7_ = lean_obj_tag_nat(v_x_6_);
return v___x_7_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorIdx___impl___boxed(lean_object* v_Op_8_, lean_object* v_x_9_){
_start:
{
lean_object* v_res_10_; 
v_res_10_ = l_Obj3_WAtom_ctorIdx___impl(v_Op_8_, v_x_9_);
lean_dec_ref(v_x_9_);
return v_res_10_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorElim___redArg(lean_object* v_t_11_, lean_object* v_k_12_){
_start:
{
if (lean_obj_tag(v_t_11_) == 0)
{
lean_object* v_a_13_; lean_object* v_a_14_; lean_object* v___x_15_; 
v_a_13_ = lean_ctor_get(v_t_11_, 0);
lean_inc(v_a_13_);
v_a_14_ = lean_ctor_get(v_t_11_, 1);
lean_inc_ref(v_a_14_);
lean_dec_ref_known(v_t_11_, 2);
v___x_15_ = lean_apply_2(v_k_12_, v_a_13_, v_a_14_);
return v___x_15_;
}
else
{
lean_object* v_a_16_; lean_object* v___x_17_; 
v_a_16_ = lean_ctor_get(v_t_11_, 0);
lean_inc(v_a_16_);
lean_dec_ref_known(v_t_11_, 1);
v___x_17_ = lean_apply_1(v_k_12_, v_a_16_);
return v___x_17_;
}
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorElim(lean_object* v_Op_18_, lean_object* v_motive_19_, lean_object* v_ctorIdx_20_, lean_object* v_t_21_, lean_object* v_h_22_, lean_object* v_k_23_){
_start:
{
lean_object* v___x_24_; 
v___x_24_ = l_Obj3_WAtom_ctorElim___redArg(v_t_21_, v_k_23_);
return v___x_24_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_ctorElim___boxed(lean_object* v_Op_25_, lean_object* v_motive_26_, lean_object* v_ctorIdx_27_, lean_object* v_t_28_, lean_object* v_h_29_, lean_object* v_k_30_){
_start:
{
lean_object* v_res_31_; 
v_res_31_ = l_Obj3_WAtom_ctorElim(v_Op_25_, v_motive_26_, v_ctorIdx_27_, v_t_28_, v_h_29_, v_k_30_);
lean_dec(v_ctorIdx_27_);
return v_res_31_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_eqT_elim___redArg(lean_object* v_t_32_, lean_object* v_eqT_33_){
_start:
{
lean_object* v___x_34_; 
v___x_34_ = l_Obj3_WAtom_ctorElim___redArg(v_t_32_, v_eqT_33_);
return v___x_34_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_eqT_elim(lean_object* v_Op_35_, lean_object* v_motive_36_, lean_object* v_t_37_, lean_object* v_h_38_, lean_object* v_eqT_39_){
_start:
{
lean_object* v___x_40_; 
v___x_40_ = l_Obj3_WAtom_ctorElim___redArg(v_t_37_, v_eqT_39_);
return v___x_40_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_frame_elim___redArg(lean_object* v_t_41_, lean_object* v_frame_42_){
_start:
{
lean_object* v___x_43_; 
v___x_43_ = l_Obj3_WAtom_ctorElim___redArg(v_t_41_, v_frame_42_);
return v___x_43_;
}
}
LEAN_EXPORT lean_object* l_Obj3_WAtom_frame_elim(lean_object* v_Op_44_, lean_object* v_motive_45_, lean_object* v_t_46_, lean_object* v_h_47_, lean_object* v_frame_48_){
_start:
{
lean_object* v___x_49_; 
v___x_49_ = l_Obj3_WAtom_ctorElim___redArg(v_t_46_, v_frame_48_);
return v___x_49_;
}
}
static lean_object* _init_l_Obj3_atomOK___redArg___lam__0___closed__0(void){
_start:
{
lean_object* v___x_50_; lean_object* v___f_51_; 
v___x_50_ = lean_alloc_closure((void*)(l_instDecidableEqNat___boxed), 2, 0);
v___f_51_ = lean_alloc_closure((void*)(l_instBEqOfDecidableEq___redArg___lam__0___boxed), 3, 1);
lean_closure_set(v___f_51_, 0, v___x_50_);
return v___f_51_;
}
}
LEAN_EXPORT uint8_t l_Obj3_atomOK___redArg___lam__0(lean_object* v_a_52_, lean_object* v_k_53_){
_start:
{
lean_object* v___f_54_; uint8_t v___x_55_; 
v___f_54_ = lean_obj_once(&l_Obj3_atomOK___redArg___lam__0___closed__0, &l_Obj3_atomOK___redArg___lam__0___closed__0_once, _init_l_Obj3_atomOK___redArg___lam__0___closed__0);
v___x_55_ = l_List_elem___redArg(v___f_54_, v_k_53_, v_a_52_);
return v___x_55_;
}
}
LEAN_EXPORT lean_object* l_Obj3_atomOK___redArg___lam__0___boxed(lean_object* v_a_56_, lean_object* v_k_57_){
_start:
{
uint8_t v_res_58_; lean_object* v_r_59_; 
v_res_58_ = l_Obj3_atomOK___redArg___lam__0(v_a_56_, v_k_57_);
v_r_59_ = lean_box(v_res_58_);
return v_r_59_;
}
}
LEAN_EXPORT uint8_t l_Obj3_atomOK___redArg(lean_object* v_inst_61_, lean_object* v_K_62_, lean_object* v_p_63_, lean_object* v_certs_64_, lean_object* v_x_65_){
_start:
{
if (lean_obj_tag(v_x_65_) == 0)
{
lean_object* v_a_66_; lean_object* v_a_67_; lean_object* v___x_68_; lean_object* v___x_69_; lean_object* v___x_70_; uint8_t v___x_71_; 
v_a_66_ = lean_ctor_get(v_x_65_, 0);
lean_inc_n(v_a_66_, 2);
v_a_67_ = lean_ctor_get(v_x_65_, 1);
lean_inc_ref(v_a_67_);
lean_dec_ref_known(v_x_65_, 2);
v___x_68_ = ((lean_object*)(l_Obj3_atomOK___redArg___closed__0));
lean_inc_ref(v_K_62_);
v___x_69_ = l_Bridge3_sym___redArg(v_K_62_, v_p_63_, v___x_68_, v_a_66_);
v___x_70_ = l_Bridge3_certFor___redArg(v_certs_64_, v_a_66_);
lean_dec(v_a_66_);
v___x_71_ = l_Bridge3_Calc_check___redArg(v_inst_61_, v_K_62_, v___x_69_, v_a_67_, v___x_70_);
lean_dec_ref(v_K_62_);
return v___x_71_;
}
else
{
lean_object* v_a_72_; lean_object* v___f_73_; lean_object* v___x_74_; uint8_t v___x_75_; 
lean_dec_ref(v_K_62_);
lean_dec_ref(v_inst_61_);
v_a_72_ = lean_ctor_get(v_x_65_, 0);
lean_inc(v_a_72_);
lean_dec_ref_known(v_x_65_, 1);
v___f_73_ = lean_alloc_closure((void*)(l_Obj3_atomOK___redArg___lam__0___boxed), 2, 1);
lean_closure_set(v___f_73_, 0, v_a_72_);
v___x_74_ = l_World3_wr___redArg(v_p_63_);
v___x_75_ = l_List_all___redArg(v___x_74_, v___f_73_);
return v___x_75_;
}
}
}
LEAN_EXPORT lean_object* l_Obj3_atomOK___redArg___boxed(lean_object* v_inst_76_, lean_object* v_K_77_, lean_object* v_p_78_, lean_object* v_certs_79_, lean_object* v_x_80_){
_start:
{
uint8_t v_res_81_; lean_object* v_r_82_; 
v_res_81_ = l_Obj3_atomOK___redArg(v_inst_76_, v_K_77_, v_p_78_, v_certs_79_, v_x_80_);
lean_dec(v_certs_79_);
v_r_82_ = lean_box(v_res_81_);
return v_r_82_;
}
}
LEAN_EXPORT uint8_t l_Obj3_atomOK(lean_object* v_Op_83_, lean_object* v_V_84_, lean_object* v_inst_85_, lean_object* v_K_86_, lean_object* v_p_87_, lean_object* v_certs_88_, lean_object* v_x_89_){
_start:
{
uint8_t v___x_90_; 
v___x_90_ = l_Obj3_atomOK___redArg(v_inst_85_, v_K_86_, v_p_87_, v_certs_88_, v_x_89_);
return v___x_90_;
}
}
LEAN_EXPORT lean_object* l_Obj3_atomOK___boxed(lean_object* v_Op_91_, lean_object* v_V_92_, lean_object* v_inst_93_, lean_object* v_K_94_, lean_object* v_p_95_, lean_object* v_certs_96_, lean_object* v_x_97_){
_start:
{
uint8_t v_res_98_; lean_object* v_r_99_; 
v_res_98_ = l_Obj3_atomOK(v_Op_91_, v_V_92_, v_inst_93_, v_K_94_, v_p_95_, v_certs_96_, v_x_97_);
lean_dec(v_certs_96_);
v_r_99_ = lean_box(v_res_98_);
return v_r_99_;
}
}
LEAN_EXPORT uint8_t l_Obj3_wishOK___redArg(lean_object* v_inst_100_, lean_object* v_K_101_, lean_object* v_w_102_, lean_object* v_p_103_, lean_object* v_certs_104_){
_start:
{
lean_object* v___x_105_; uint8_t v___x_106_; 
v___x_105_ = lean_alloc_closure((void*)(l_Obj3_atomOK___boxed), 7, 6);
lean_closure_set(v___x_105_, 0, lean_box(0));
lean_closure_set(v___x_105_, 1, lean_box(0));
lean_closure_set(v___x_105_, 2, v_inst_100_);
lean_closure_set(v___x_105_, 3, v_K_101_);
lean_closure_set(v___x_105_, 4, v_p_103_);
lean_closure_set(v___x_105_, 5, v_certs_104_);
v___x_106_ = l_List_all___redArg(v_w_102_, v___x_105_);
return v___x_106_;
}
}
LEAN_EXPORT lean_object* l_Obj3_wishOK___redArg___boxed(lean_object* v_inst_107_, lean_object* v_K_108_, lean_object* v_w_109_, lean_object* v_p_110_, lean_object* v_certs_111_){
_start:
{
uint8_t v_res_112_; lean_object* v_r_113_; 
v_res_112_ = l_Obj3_wishOK___redArg(v_inst_107_, v_K_108_, v_w_109_, v_p_110_, v_certs_111_);
v_r_113_ = lean_box(v_res_112_);
return v_r_113_;
}
}
LEAN_EXPORT uint8_t l_Obj3_wishOK(lean_object* v_Op_114_, lean_object* v_V_115_, lean_object* v_inst_116_, lean_object* v_K_117_, lean_object* v_w_118_, lean_object* v_p_119_, lean_object* v_certs_120_){
_start:
{
uint8_t v___x_121_; 
v___x_121_ = l_Obj3_wishOK___redArg(v_inst_116_, v_K_117_, v_w_118_, v_p_119_, v_certs_120_);
return v___x_121_;
}
}
LEAN_EXPORT lean_object* l_Obj3_wishOK___boxed(lean_object* v_Op_122_, lean_object* v_V_123_, lean_object* v_inst_124_, lean_object* v_K_125_, lean_object* v_w_126_, lean_object* v_p_127_, lean_object* v_certs_128_){
_start:
{
uint8_t v_res_129_; lean_object* v_r_130_; 
v_res_129_ = l_Obj3_wishOK(v_Op_122_, v_V_123_, v_inst_124_, v_K_125_, v_w_126_, v_p_127_, v_certs_128_);
v_r_130_ = lean_box(v_res_129_);
return v_r_130_;
}
}
LEAN_EXPORT uint8_t l_Obj3_validD___redArg(lean_object* v_inst_131_, lean_object* v_K_132_, lean_object* v_w_133_, lean_object* v_p_134_, lean_object* v_certs_135_){
_start:
{
uint8_t v___x_136_; 
lean_inc(v_p_134_);
lean_inc_ref(v_K_132_);
v___x_136_ = l_Bridge3_raceFreeB___redArg(v_K_132_, v_p_134_);
if (v___x_136_ == 0)
{
lean_dec(v_certs_135_);
lean_dec(v_p_134_);
lean_dec(v_w_133_);
lean_dec_ref(v_K_132_);
lean_dec_ref(v_inst_131_);
return v___x_136_;
}
else
{
uint8_t v___x_137_; 
v___x_137_ = l_Obj3_wishOK___redArg(v_inst_131_, v_K_132_, v_w_133_, v_p_134_, v_certs_135_);
return v___x_137_;
}
}
}
LEAN_EXPORT lean_object* l_Obj3_validD___redArg___boxed(lean_object* v_inst_138_, lean_object* v_K_139_, lean_object* v_w_140_, lean_object* v_p_141_, lean_object* v_certs_142_){
_start:
{
uint8_t v_res_143_; lean_object* v_r_144_; 
v_res_143_ = l_Obj3_validD___redArg(v_inst_138_, v_K_139_, v_w_140_, v_p_141_, v_certs_142_);
v_r_144_ = lean_box(v_res_143_);
return v_r_144_;
}
}
LEAN_EXPORT uint8_t l_Obj3_validD(lean_object* v_Op_145_, lean_object* v_V_146_, lean_object* v_inst_147_, lean_object* v_K_148_, lean_object* v_w_149_, lean_object* v_p_150_, lean_object* v_certs_151_){
_start:
{
uint8_t v___x_152_; 
v___x_152_ = l_Obj3_validD___redArg(v_inst_147_, v_K_148_, v_w_149_, v_p_150_, v_certs_151_);
return v___x_152_;
}
}
LEAN_EXPORT lean_object* l_Obj3_validD___boxed(lean_object* v_Op_153_, lean_object* v_V_154_, lean_object* v_inst_155_, lean_object* v_K_156_, lean_object* v_w_157_, lean_object* v_p_158_, lean_object* v_certs_159_){
_start:
{
uint8_t v_res_160_; lean_object* v_r_161_; 
v_res_160_ = l_Obj3_validD(v_Op_153_, v_V_154_, v_inst_155_, v_K_156_, v_w_157_, v_p_158_, v_certs_159_);
v_r_161_ = lean_box(v_res_160_);
return v_r_161_;
}
}
LEAN_EXPORT uint8_t l_Obj3_cmdBeq___redArg(lean_object* v_inst_162_, lean_object* v_K_163_, lean_object* v_x_164_, lean_object* v_x_165_){
_start:
{
lean_object* v_a_167_; lean_object* v_b_168_; lean_object* v_a_x27_169_; lean_object* v_b_x27_170_; 
switch(lean_obj_tag(v_x_164_))
{
case 0:
{
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
if (lean_obj_tag(v_x_165_) == 0)
{
uint8_t v___x_173_; 
v___x_173_ = 1;
return v___x_173_;
}
else
{
uint8_t v___x_174_; 
lean_dec(v_x_165_);
v___x_174_ = 0;
return v___x_174_;
}
}
case 1:
{
lean_dec_ref(v_K_163_);
if (lean_obj_tag(v_x_165_) == 1)
{
lean_object* v_a_175_; lean_object* v_a_176_; lean_object* v_a_177_; lean_object* v_a_178_; uint8_t v___x_179_; 
v_a_175_ = lean_ctor_get(v_x_164_, 0);
lean_inc(v_a_175_);
v_a_176_ = lean_ctor_get(v_x_164_, 1);
lean_inc(v_a_176_);
lean_dec_ref_known(v_x_164_, 2);
v_a_177_ = lean_ctor_get(v_x_165_, 0);
lean_inc(v_a_177_);
v_a_178_ = lean_ctor_get(v_x_165_, 1);
lean_inc(v_a_178_);
lean_dec_ref_known(v_x_165_, 2);
v___x_179_ = lean_nat_dec_eq(v_a_175_, v_a_177_);
lean_dec(v_a_177_);
lean_dec(v_a_175_);
if (v___x_179_ == 0)
{
lean_dec(v_a_178_);
lean_dec(v_a_176_);
lean_dec_ref(v_inst_162_);
return v___x_179_;
}
else
{
uint8_t v___x_180_; 
v___x_180_ = l_Kernel_beq___redArg(v_inst_162_, v_a_176_, v_a_178_);
return v___x_180_;
}
}
else
{
uint8_t v___x_181_; 
lean_dec_ref_known(v_x_164_, 2);
lean_dec(v_x_165_);
lean_dec_ref(v_inst_162_);
v___x_181_ = 0;
return v___x_181_;
}
}
case 2:
{
if (lean_obj_tag(v_x_165_) == 2)
{
lean_object* v_a_182_; lean_object* v_a_183_; lean_object* v_a_184_; lean_object* v_a_185_; uint8_t v___x_186_; 
v_a_182_ = lean_ctor_get(v_x_164_, 0);
lean_inc(v_a_182_);
v_a_183_ = lean_ctor_get(v_x_164_, 1);
lean_inc(v_a_183_);
lean_dec_ref_known(v_x_164_, 2);
v_a_184_ = lean_ctor_get(v_x_165_, 0);
lean_inc(v_a_184_);
v_a_185_ = lean_ctor_get(v_x_165_, 1);
lean_inc(v_a_185_);
lean_dec_ref_known(v_x_165_, 2);
v___x_186_ = lean_nat_dec_eq(v_a_182_, v_a_184_);
lean_dec(v_a_184_);
lean_dec(v_a_182_);
if (v___x_186_ == 0)
{
lean_dec(v_a_185_);
lean_dec(v_a_183_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
return v___x_186_;
}
else
{
lean_object* v_const_187_; lean_object* v___x_188_; lean_object* v___x_189_; uint8_t v___x_190_; 
v_const_187_ = lean_ctor_get(v_K_163_, 4);
lean_inc_ref_n(v_const_187_, 2);
lean_dec_ref(v_K_163_);
v___x_188_ = lean_apply_1(v_const_187_, v_a_183_);
v___x_189_ = lean_apply_1(v_const_187_, v_a_185_);
v___x_190_ = l_Kernel_beq___redArg(v_inst_162_, v___x_188_, v___x_189_);
return v___x_190_;
}
}
else
{
uint8_t v___x_191_; 
lean_dec_ref_known(v_x_164_, 2);
lean_dec(v_x_165_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
v___x_191_ = 0;
return v___x_191_;
}
}
case 3:
{
if (lean_obj_tag(v_x_165_) == 3)
{
lean_object* v_a_192_; lean_object* v_a_193_; lean_object* v_a_194_; lean_object* v_a_195_; 
v_a_192_ = lean_ctor_get(v_x_164_, 0);
lean_inc(v_a_192_);
v_a_193_ = lean_ctor_get(v_x_164_, 1);
lean_inc(v_a_193_);
lean_dec_ref_known(v_x_164_, 2);
v_a_194_ = lean_ctor_get(v_x_165_, 0);
lean_inc(v_a_194_);
v_a_195_ = lean_ctor_get(v_x_165_, 1);
lean_inc(v_a_195_);
lean_dec_ref_known(v_x_165_, 2);
v_a_167_ = v_a_192_;
v_b_168_ = v_a_193_;
v_a_x27_169_ = v_a_194_;
v_b_x27_170_ = v_a_195_;
goto v___jp_166_;
}
else
{
uint8_t v___x_196_; 
lean_dec_ref_known(v_x_164_, 2);
lean_dec(v_x_165_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
v___x_196_ = 0;
return v___x_196_;
}
}
case 4:
{
if (lean_obj_tag(v_x_165_) == 4)
{
lean_object* v_a_197_; lean_object* v_a_198_; lean_object* v_a_199_; lean_object* v_a_200_; 
v_a_197_ = lean_ctor_get(v_x_164_, 0);
lean_inc(v_a_197_);
v_a_198_ = lean_ctor_get(v_x_164_, 1);
lean_inc(v_a_198_);
lean_dec_ref_known(v_x_164_, 2);
v_a_199_ = lean_ctor_get(v_x_165_, 0);
lean_inc(v_a_199_);
v_a_200_ = lean_ctor_get(v_x_165_, 1);
lean_inc(v_a_200_);
lean_dec_ref_known(v_x_165_, 2);
v_a_167_ = v_a_197_;
v_b_168_ = v_a_198_;
v_a_x27_169_ = v_a_199_;
v_b_x27_170_ = v_a_200_;
goto v___jp_166_;
}
else
{
uint8_t v___x_201_; 
lean_dec_ref_known(v_x_164_, 2);
lean_dec(v_x_165_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
v___x_201_ = 0;
return v___x_201_;
}
}
default: 
{
if (lean_obj_tag(v_x_165_) == 5)
{
lean_object* v_a_202_; lean_object* v_a_203_; lean_object* v_a_204_; lean_object* v_a_205_; lean_object* v_a_206_; lean_object* v_a_207_; uint8_t v___x_208_; 
v_a_202_ = lean_ctor_get(v_x_164_, 0);
lean_inc(v_a_202_);
v_a_203_ = lean_ctor_get(v_x_164_, 1);
lean_inc(v_a_203_);
v_a_204_ = lean_ctor_get(v_x_164_, 2);
lean_inc(v_a_204_);
lean_dec_ref_known(v_x_164_, 3);
v_a_205_ = lean_ctor_get(v_x_165_, 0);
lean_inc(v_a_205_);
v_a_206_ = lean_ctor_get(v_x_165_, 1);
lean_inc(v_a_206_);
v_a_207_ = lean_ctor_get(v_x_165_, 2);
lean_inc(v_a_207_);
lean_dec_ref_known(v_x_165_, 3);
lean_inc_ref(v_inst_162_);
v___x_208_ = l_Kernel_beq___redArg(v_inst_162_, v_a_202_, v_a_205_);
if (v___x_208_ == 0)
{
lean_dec(v_a_207_);
lean_dec(v_a_206_);
lean_dec(v_a_204_);
lean_dec(v_a_203_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
return v___x_208_;
}
else
{
uint8_t v___x_209_; 
lean_inc_ref(v_K_163_);
lean_inc_ref(v_inst_162_);
v___x_209_ = l_Obj3_cmdBeq___redArg(v_inst_162_, v_K_163_, v_a_203_, v_a_206_);
if (v___x_209_ == 0)
{
lean_dec(v_a_207_);
lean_dec(v_a_204_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
return v___x_209_;
}
else
{
v_x_164_ = v_a_204_;
v_x_165_ = v_a_207_;
goto _start;
}
}
}
else
{
uint8_t v___x_211_; 
lean_dec_ref_known(v_x_164_, 3);
lean_dec(v_x_165_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
v___x_211_ = 0;
return v___x_211_;
}
}
}
v___jp_166_:
{
uint8_t v___x_171_; 
lean_inc_ref(v_K_163_);
lean_inc_ref(v_inst_162_);
v___x_171_ = l_Obj3_cmdBeq___redArg(v_inst_162_, v_K_163_, v_a_167_, v_a_x27_169_);
if (v___x_171_ == 0)
{
lean_dec(v_b_x27_170_);
lean_dec(v_b_168_);
lean_dec_ref(v_K_163_);
lean_dec_ref(v_inst_162_);
return v___x_171_;
}
else
{
v_x_164_ = v_b_168_;
v_x_165_ = v_b_x27_170_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* l_Obj3_cmdBeq___redArg___boxed(lean_object* v_inst_212_, lean_object* v_K_213_, lean_object* v_x_214_, lean_object* v_x_215_){
_start:
{
uint8_t v_res_216_; lean_object* v_r_217_; 
v_res_216_ = l_Obj3_cmdBeq___redArg(v_inst_212_, v_K_213_, v_x_214_, v_x_215_);
v_r_217_ = lean_box(v_res_216_);
return v_r_217_;
}
}
LEAN_EXPORT uint8_t l_Obj3_cmdBeq(lean_object* v_Op_218_, lean_object* v_V_219_, lean_object* v_inst_220_, lean_object* v_K_221_, lean_object* v_x_222_, lean_object* v_x_223_){
_start:
{
uint8_t v___x_224_; 
v___x_224_ = l_Obj3_cmdBeq___redArg(v_inst_220_, v_K_221_, v_x_222_, v_x_223_);
return v___x_224_;
}
}
LEAN_EXPORT lean_object* l_Obj3_cmdBeq___boxed(lean_object* v_Op_225_, lean_object* v_V_226_, lean_object* v_inst_227_, lean_object* v_K_228_, lean_object* v_x_229_, lean_object* v_x_230_){
_start:
{
uint8_t v_res_231_; lean_object* v_r_232_; 
v_res_231_ = l_Obj3_cmdBeq(v_Op_225_, v_V_226_, v_inst_227_, v_K_228_, v_x_229_, v_x_230_);
v_r_232_ = lean_box(v_res_231_);
return v_r_232_;
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_cmdBeq_match__1_splitter___redArg(lean_object* v_x_233_, lean_object* v_x_234_, lean_object* v_h__1_235_, lean_object* v_h__2_236_, lean_object* v_h__3_237_, lean_object* v_h__4_238_, lean_object* v_h__5_239_, lean_object* v_h__6_240_, lean_object* v_h__7_241_){
_start:
{
switch(lean_obj_tag(v_x_233_))
{
case 0:
{
lean_dec(v_h__6_240_);
lean_dec(v_h__5_239_);
lean_dec(v_h__4_238_);
lean_dec(v_h__3_237_);
lean_dec(v_h__2_236_);
if (lean_obj_tag(v_x_234_) == 0)
{
lean_object* v___x_242_; lean_object* v___x_243_; 
lean_dec(v_h__7_241_);
v___x_242_ = lean_box(0);
v___x_243_ = lean_apply_1(v_h__1_235_, v___x_242_);
return v___x_243_;
}
else
{
lean_object* v___x_244_; lean_object* v___x_245_; 
lean_dec(v_h__1_235_);
v___x_244_ = lean_box(0);
v___x_245_ = lean_apply_8(v_h__7_241_, v___x_244_, v_x_234_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_245_;
}
}
case 1:
{
lean_dec(v_h__6_240_);
lean_dec(v_h__5_239_);
lean_dec(v_h__4_238_);
lean_dec(v_h__3_237_);
lean_dec(v_h__1_235_);
if (lean_obj_tag(v_x_234_) == 1)
{
lean_object* v_a_246_; lean_object* v_a_247_; lean_object* v_a_248_; lean_object* v_a_249_; lean_object* v___x_250_; 
lean_dec(v_h__7_241_);
v_a_246_ = lean_ctor_get(v_x_233_, 0);
lean_inc(v_a_246_);
v_a_247_ = lean_ctor_get(v_x_233_, 1);
lean_inc(v_a_247_);
lean_dec_ref_known(v_x_233_, 2);
v_a_248_ = lean_ctor_get(v_x_234_, 0);
lean_inc(v_a_248_);
v_a_249_ = lean_ctor_get(v_x_234_, 1);
lean_inc(v_a_249_);
lean_dec_ref_known(v_x_234_, 2);
v___x_250_ = lean_apply_4(v_h__2_236_, v_a_246_, v_a_247_, v_a_248_, v_a_249_);
return v___x_250_;
}
else
{
lean_object* v_a_251_; lean_object* v_a_252_; lean_object* v___x_254_; uint8_t v_isShared_255_; uint8_t v_isSharedCheck_260_; 
lean_dec(v_h__2_236_);
v_a_251_ = lean_ctor_get(v_x_233_, 0);
v_a_252_ = lean_ctor_get(v_x_233_, 1);
v_isSharedCheck_260_ = !lean_is_exclusive(v_x_233_);
if (v_isSharedCheck_260_ == 0)
{
v___x_254_ = v_x_233_;
v_isShared_255_ = v_isSharedCheck_260_;
goto v_resetjp_253_;
}
else
{
lean_inc(v_a_252_);
lean_inc(v_a_251_);
lean_dec(v_x_233_);
v___x_254_ = lean_box(0);
v_isShared_255_ = v_isSharedCheck_260_;
goto v_resetjp_253_;
}
v_resetjp_253_:
{
lean_object* v___x_257_; 
if (v_isShared_255_ == 0)
{
v___x_257_ = v___x_254_;
goto v_reusejp_256_;
}
else
{
lean_object* v_reuseFailAlloc_259_; 
v_reuseFailAlloc_259_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_259_, 0, v_a_251_);
lean_ctor_set(v_reuseFailAlloc_259_, 1, v_a_252_);
v___x_257_ = v_reuseFailAlloc_259_;
goto v_reusejp_256_;
}
v_reusejp_256_:
{
lean_object* v___x_258_; 
v___x_258_ = lean_apply_8(v_h__7_241_, v___x_257_, v_x_234_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_258_;
}
}
}
}
case 2:
{
lean_dec(v_h__6_240_);
lean_dec(v_h__5_239_);
lean_dec(v_h__4_238_);
lean_dec(v_h__2_236_);
lean_dec(v_h__1_235_);
if (lean_obj_tag(v_x_234_) == 2)
{
lean_object* v_a_261_; lean_object* v_a_262_; lean_object* v_a_263_; lean_object* v_a_264_; lean_object* v___x_265_; 
lean_dec(v_h__7_241_);
v_a_261_ = lean_ctor_get(v_x_233_, 0);
lean_inc(v_a_261_);
v_a_262_ = lean_ctor_get(v_x_233_, 1);
lean_inc(v_a_262_);
lean_dec_ref_known(v_x_233_, 2);
v_a_263_ = lean_ctor_get(v_x_234_, 0);
lean_inc(v_a_263_);
v_a_264_ = lean_ctor_get(v_x_234_, 1);
lean_inc(v_a_264_);
lean_dec_ref_known(v_x_234_, 2);
v___x_265_ = lean_apply_4(v_h__3_237_, v_a_261_, v_a_262_, v_a_263_, v_a_264_);
return v___x_265_;
}
else
{
lean_object* v_a_266_; lean_object* v_a_267_; lean_object* v___x_269_; uint8_t v_isShared_270_; uint8_t v_isSharedCheck_275_; 
lean_dec(v_h__3_237_);
v_a_266_ = lean_ctor_get(v_x_233_, 0);
v_a_267_ = lean_ctor_get(v_x_233_, 1);
v_isSharedCheck_275_ = !lean_is_exclusive(v_x_233_);
if (v_isSharedCheck_275_ == 0)
{
v___x_269_ = v_x_233_;
v_isShared_270_ = v_isSharedCheck_275_;
goto v_resetjp_268_;
}
else
{
lean_inc(v_a_267_);
lean_inc(v_a_266_);
lean_dec(v_x_233_);
v___x_269_ = lean_box(0);
v_isShared_270_ = v_isSharedCheck_275_;
goto v_resetjp_268_;
}
v_resetjp_268_:
{
lean_object* v___x_272_; 
if (v_isShared_270_ == 0)
{
v___x_272_ = v___x_269_;
goto v_reusejp_271_;
}
else
{
lean_object* v_reuseFailAlloc_274_; 
v_reuseFailAlloc_274_ = lean_alloc_ctor(2, 2, 0);
lean_ctor_set(v_reuseFailAlloc_274_, 0, v_a_266_);
lean_ctor_set(v_reuseFailAlloc_274_, 1, v_a_267_);
v___x_272_ = v_reuseFailAlloc_274_;
goto v_reusejp_271_;
}
v_reusejp_271_:
{
lean_object* v___x_273_; 
v___x_273_ = lean_apply_8(v_h__7_241_, v___x_272_, v_x_234_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_273_;
}
}
}
}
case 3:
{
lean_dec(v_h__6_240_);
lean_dec(v_h__5_239_);
lean_dec(v_h__3_237_);
lean_dec(v_h__2_236_);
lean_dec(v_h__1_235_);
if (lean_obj_tag(v_x_234_) == 3)
{
lean_object* v_a_276_; lean_object* v_a_277_; lean_object* v_a_278_; lean_object* v_a_279_; lean_object* v___x_280_; 
lean_dec(v_h__7_241_);
v_a_276_ = lean_ctor_get(v_x_233_, 0);
lean_inc(v_a_276_);
v_a_277_ = lean_ctor_get(v_x_233_, 1);
lean_inc(v_a_277_);
lean_dec_ref_known(v_x_233_, 2);
v_a_278_ = lean_ctor_get(v_x_234_, 0);
lean_inc(v_a_278_);
v_a_279_ = lean_ctor_get(v_x_234_, 1);
lean_inc(v_a_279_);
lean_dec_ref_known(v_x_234_, 2);
v___x_280_ = lean_apply_4(v_h__4_238_, v_a_276_, v_a_277_, v_a_278_, v_a_279_);
return v___x_280_;
}
else
{
lean_object* v_a_281_; lean_object* v_a_282_; lean_object* v___x_284_; uint8_t v_isShared_285_; uint8_t v_isSharedCheck_290_; 
lean_dec(v_h__4_238_);
v_a_281_ = lean_ctor_get(v_x_233_, 0);
v_a_282_ = lean_ctor_get(v_x_233_, 1);
v_isSharedCheck_290_ = !lean_is_exclusive(v_x_233_);
if (v_isSharedCheck_290_ == 0)
{
v___x_284_ = v_x_233_;
v_isShared_285_ = v_isSharedCheck_290_;
goto v_resetjp_283_;
}
else
{
lean_inc(v_a_282_);
lean_inc(v_a_281_);
lean_dec(v_x_233_);
v___x_284_ = lean_box(0);
v_isShared_285_ = v_isSharedCheck_290_;
goto v_resetjp_283_;
}
v_resetjp_283_:
{
lean_object* v___x_287_; 
if (v_isShared_285_ == 0)
{
v___x_287_ = v___x_284_;
goto v_reusejp_286_;
}
else
{
lean_object* v_reuseFailAlloc_289_; 
v_reuseFailAlloc_289_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v_reuseFailAlloc_289_, 0, v_a_281_);
lean_ctor_set(v_reuseFailAlloc_289_, 1, v_a_282_);
v___x_287_ = v_reuseFailAlloc_289_;
goto v_reusejp_286_;
}
v_reusejp_286_:
{
lean_object* v___x_288_; 
v___x_288_ = lean_apply_8(v_h__7_241_, v___x_287_, v_x_234_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_288_;
}
}
}
}
case 4:
{
lean_dec(v_h__6_240_);
lean_dec(v_h__4_238_);
lean_dec(v_h__3_237_);
lean_dec(v_h__2_236_);
lean_dec(v_h__1_235_);
if (lean_obj_tag(v_x_234_) == 4)
{
lean_object* v_a_291_; lean_object* v_a_292_; lean_object* v_a_293_; lean_object* v_a_294_; lean_object* v___x_295_; 
lean_dec(v_h__7_241_);
v_a_291_ = lean_ctor_get(v_x_233_, 0);
lean_inc(v_a_291_);
v_a_292_ = lean_ctor_get(v_x_233_, 1);
lean_inc(v_a_292_);
lean_dec_ref_known(v_x_233_, 2);
v_a_293_ = lean_ctor_get(v_x_234_, 0);
lean_inc(v_a_293_);
v_a_294_ = lean_ctor_get(v_x_234_, 1);
lean_inc(v_a_294_);
lean_dec_ref_known(v_x_234_, 2);
v___x_295_ = lean_apply_4(v_h__5_239_, v_a_291_, v_a_292_, v_a_293_, v_a_294_);
return v___x_295_;
}
else
{
lean_object* v_a_296_; lean_object* v_a_297_; lean_object* v___x_299_; uint8_t v_isShared_300_; uint8_t v_isSharedCheck_305_; 
lean_dec(v_h__5_239_);
v_a_296_ = lean_ctor_get(v_x_233_, 0);
v_a_297_ = lean_ctor_get(v_x_233_, 1);
v_isSharedCheck_305_ = !lean_is_exclusive(v_x_233_);
if (v_isSharedCheck_305_ == 0)
{
v___x_299_ = v_x_233_;
v_isShared_300_ = v_isSharedCheck_305_;
goto v_resetjp_298_;
}
else
{
lean_inc(v_a_297_);
lean_inc(v_a_296_);
lean_dec(v_x_233_);
v___x_299_ = lean_box(0);
v_isShared_300_ = v_isSharedCheck_305_;
goto v_resetjp_298_;
}
v_resetjp_298_:
{
lean_object* v___x_302_; 
if (v_isShared_300_ == 0)
{
v___x_302_ = v___x_299_;
goto v_reusejp_301_;
}
else
{
lean_object* v_reuseFailAlloc_304_; 
v_reuseFailAlloc_304_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v_reuseFailAlloc_304_, 0, v_a_296_);
lean_ctor_set(v_reuseFailAlloc_304_, 1, v_a_297_);
v___x_302_ = v_reuseFailAlloc_304_;
goto v_reusejp_301_;
}
v_reusejp_301_:
{
lean_object* v___x_303_; 
v___x_303_ = lean_apply_8(v_h__7_241_, v___x_302_, v_x_234_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_303_;
}
}
}
}
default: 
{
lean_dec(v_h__5_239_);
lean_dec(v_h__4_238_);
lean_dec(v_h__3_237_);
lean_dec(v_h__2_236_);
lean_dec(v_h__1_235_);
if (lean_obj_tag(v_x_234_) == 5)
{
lean_object* v_a_306_; lean_object* v_a_307_; lean_object* v_a_308_; lean_object* v_a_309_; lean_object* v_a_310_; lean_object* v_a_311_; lean_object* v___x_312_; 
lean_dec(v_h__7_241_);
v_a_306_ = lean_ctor_get(v_x_233_, 0);
lean_inc(v_a_306_);
v_a_307_ = lean_ctor_get(v_x_233_, 1);
lean_inc(v_a_307_);
v_a_308_ = lean_ctor_get(v_x_233_, 2);
lean_inc(v_a_308_);
lean_dec_ref_known(v_x_233_, 3);
v_a_309_ = lean_ctor_get(v_x_234_, 0);
lean_inc(v_a_309_);
v_a_310_ = lean_ctor_get(v_x_234_, 1);
lean_inc(v_a_310_);
v_a_311_ = lean_ctor_get(v_x_234_, 2);
lean_inc(v_a_311_);
lean_dec_ref_known(v_x_234_, 3);
v___x_312_ = lean_apply_6(v_h__6_240_, v_a_306_, v_a_307_, v_a_308_, v_a_309_, v_a_310_, v_a_311_);
return v___x_312_;
}
else
{
lean_object* v_a_313_; lean_object* v_a_314_; lean_object* v_a_315_; lean_object* v___x_317_; uint8_t v_isShared_318_; uint8_t v_isSharedCheck_323_; 
lean_dec(v_h__6_240_);
v_a_313_ = lean_ctor_get(v_x_233_, 0);
v_a_314_ = lean_ctor_get(v_x_233_, 1);
v_a_315_ = lean_ctor_get(v_x_233_, 2);
v_isSharedCheck_323_ = !lean_is_exclusive(v_x_233_);
if (v_isSharedCheck_323_ == 0)
{
v___x_317_ = v_x_233_;
v_isShared_318_ = v_isSharedCheck_323_;
goto v_resetjp_316_;
}
else
{
lean_inc(v_a_315_);
lean_inc(v_a_314_);
lean_inc(v_a_313_);
lean_dec(v_x_233_);
v___x_317_ = lean_box(0);
v_isShared_318_ = v_isSharedCheck_323_;
goto v_resetjp_316_;
}
v_resetjp_316_:
{
lean_object* v___x_320_; 
if (v_isShared_318_ == 0)
{
v___x_320_ = v___x_317_;
goto v_reusejp_319_;
}
else
{
lean_object* v_reuseFailAlloc_322_; 
v_reuseFailAlloc_322_ = lean_alloc_ctor(5, 3, 0);
lean_ctor_set(v_reuseFailAlloc_322_, 0, v_a_313_);
lean_ctor_set(v_reuseFailAlloc_322_, 1, v_a_314_);
lean_ctor_set(v_reuseFailAlloc_322_, 2, v_a_315_);
v___x_320_ = v_reuseFailAlloc_322_;
goto v_reusejp_319_;
}
v_reusejp_319_:
{
lean_object* v___x_321_; 
v___x_321_ = lean_apply_8(v_h__7_241_, v___x_320_, v_x_234_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_321_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_cmdBeq_match__1_splitter(lean_object* v_Op_324_, lean_object* v_V_325_, lean_object* v_K_326_, lean_object* v_motive_327_, lean_object* v_x_328_, lean_object* v_x_329_, lean_object* v_h__1_330_, lean_object* v_h__2_331_, lean_object* v_h__3_332_, lean_object* v_h__4_333_, lean_object* v_h__5_334_, lean_object* v_h__6_335_, lean_object* v_h__7_336_){
_start:
{
switch(lean_obj_tag(v_x_328_))
{
case 0:
{
lean_dec(v_h__6_335_);
lean_dec(v_h__5_334_);
lean_dec(v_h__4_333_);
lean_dec(v_h__3_332_);
lean_dec(v_h__2_331_);
if (lean_obj_tag(v_x_329_) == 0)
{
lean_object* v___x_337_; lean_object* v___x_338_; 
lean_dec(v_h__7_336_);
v___x_337_ = lean_box(0);
v___x_338_ = lean_apply_1(v_h__1_330_, v___x_337_);
return v___x_338_;
}
else
{
lean_object* v___x_339_; lean_object* v___x_340_; 
lean_dec(v_h__1_330_);
v___x_339_ = lean_box(0);
v___x_340_ = lean_apply_8(v_h__7_336_, v___x_339_, v_x_329_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_340_;
}
}
case 1:
{
lean_dec(v_h__6_335_);
lean_dec(v_h__5_334_);
lean_dec(v_h__4_333_);
lean_dec(v_h__3_332_);
lean_dec(v_h__1_330_);
if (lean_obj_tag(v_x_329_) == 1)
{
lean_object* v_a_341_; lean_object* v_a_342_; lean_object* v_a_343_; lean_object* v_a_344_; lean_object* v___x_345_; 
lean_dec(v_h__7_336_);
v_a_341_ = lean_ctor_get(v_x_328_, 0);
lean_inc(v_a_341_);
v_a_342_ = lean_ctor_get(v_x_328_, 1);
lean_inc(v_a_342_);
lean_dec_ref_known(v_x_328_, 2);
v_a_343_ = lean_ctor_get(v_x_329_, 0);
lean_inc(v_a_343_);
v_a_344_ = lean_ctor_get(v_x_329_, 1);
lean_inc(v_a_344_);
lean_dec_ref_known(v_x_329_, 2);
v___x_345_ = lean_apply_4(v_h__2_331_, v_a_341_, v_a_342_, v_a_343_, v_a_344_);
return v___x_345_;
}
else
{
lean_object* v_a_346_; lean_object* v_a_347_; lean_object* v___x_349_; uint8_t v_isShared_350_; uint8_t v_isSharedCheck_355_; 
lean_dec(v_h__2_331_);
v_a_346_ = lean_ctor_get(v_x_328_, 0);
v_a_347_ = lean_ctor_get(v_x_328_, 1);
v_isSharedCheck_355_ = !lean_is_exclusive(v_x_328_);
if (v_isSharedCheck_355_ == 0)
{
v___x_349_ = v_x_328_;
v_isShared_350_ = v_isSharedCheck_355_;
goto v_resetjp_348_;
}
else
{
lean_inc(v_a_347_);
lean_inc(v_a_346_);
lean_dec(v_x_328_);
v___x_349_ = lean_box(0);
v_isShared_350_ = v_isSharedCheck_355_;
goto v_resetjp_348_;
}
v_resetjp_348_:
{
lean_object* v___x_352_; 
if (v_isShared_350_ == 0)
{
v___x_352_ = v___x_349_;
goto v_reusejp_351_;
}
else
{
lean_object* v_reuseFailAlloc_354_; 
v_reuseFailAlloc_354_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_354_, 0, v_a_346_);
lean_ctor_set(v_reuseFailAlloc_354_, 1, v_a_347_);
v___x_352_ = v_reuseFailAlloc_354_;
goto v_reusejp_351_;
}
v_reusejp_351_:
{
lean_object* v___x_353_; 
v___x_353_ = lean_apply_8(v_h__7_336_, v___x_352_, v_x_329_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_353_;
}
}
}
}
case 2:
{
lean_dec(v_h__6_335_);
lean_dec(v_h__5_334_);
lean_dec(v_h__4_333_);
lean_dec(v_h__2_331_);
lean_dec(v_h__1_330_);
if (lean_obj_tag(v_x_329_) == 2)
{
lean_object* v_a_356_; lean_object* v_a_357_; lean_object* v_a_358_; lean_object* v_a_359_; lean_object* v___x_360_; 
lean_dec(v_h__7_336_);
v_a_356_ = lean_ctor_get(v_x_328_, 0);
lean_inc(v_a_356_);
v_a_357_ = lean_ctor_get(v_x_328_, 1);
lean_inc(v_a_357_);
lean_dec_ref_known(v_x_328_, 2);
v_a_358_ = lean_ctor_get(v_x_329_, 0);
lean_inc(v_a_358_);
v_a_359_ = lean_ctor_get(v_x_329_, 1);
lean_inc(v_a_359_);
lean_dec_ref_known(v_x_329_, 2);
v___x_360_ = lean_apply_4(v_h__3_332_, v_a_356_, v_a_357_, v_a_358_, v_a_359_);
return v___x_360_;
}
else
{
lean_object* v_a_361_; lean_object* v_a_362_; lean_object* v___x_364_; uint8_t v_isShared_365_; uint8_t v_isSharedCheck_370_; 
lean_dec(v_h__3_332_);
v_a_361_ = lean_ctor_get(v_x_328_, 0);
v_a_362_ = lean_ctor_get(v_x_328_, 1);
v_isSharedCheck_370_ = !lean_is_exclusive(v_x_328_);
if (v_isSharedCheck_370_ == 0)
{
v___x_364_ = v_x_328_;
v_isShared_365_ = v_isSharedCheck_370_;
goto v_resetjp_363_;
}
else
{
lean_inc(v_a_362_);
lean_inc(v_a_361_);
lean_dec(v_x_328_);
v___x_364_ = lean_box(0);
v_isShared_365_ = v_isSharedCheck_370_;
goto v_resetjp_363_;
}
v_resetjp_363_:
{
lean_object* v___x_367_; 
if (v_isShared_365_ == 0)
{
v___x_367_ = v___x_364_;
goto v_reusejp_366_;
}
else
{
lean_object* v_reuseFailAlloc_369_; 
v_reuseFailAlloc_369_ = lean_alloc_ctor(2, 2, 0);
lean_ctor_set(v_reuseFailAlloc_369_, 0, v_a_361_);
lean_ctor_set(v_reuseFailAlloc_369_, 1, v_a_362_);
v___x_367_ = v_reuseFailAlloc_369_;
goto v_reusejp_366_;
}
v_reusejp_366_:
{
lean_object* v___x_368_; 
v___x_368_ = lean_apply_8(v_h__7_336_, v___x_367_, v_x_329_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_368_;
}
}
}
}
case 3:
{
lean_dec(v_h__6_335_);
lean_dec(v_h__5_334_);
lean_dec(v_h__3_332_);
lean_dec(v_h__2_331_);
lean_dec(v_h__1_330_);
if (lean_obj_tag(v_x_329_) == 3)
{
lean_object* v_a_371_; lean_object* v_a_372_; lean_object* v_a_373_; lean_object* v_a_374_; lean_object* v___x_375_; 
lean_dec(v_h__7_336_);
v_a_371_ = lean_ctor_get(v_x_328_, 0);
lean_inc(v_a_371_);
v_a_372_ = lean_ctor_get(v_x_328_, 1);
lean_inc(v_a_372_);
lean_dec_ref_known(v_x_328_, 2);
v_a_373_ = lean_ctor_get(v_x_329_, 0);
lean_inc(v_a_373_);
v_a_374_ = lean_ctor_get(v_x_329_, 1);
lean_inc(v_a_374_);
lean_dec_ref_known(v_x_329_, 2);
v___x_375_ = lean_apply_4(v_h__4_333_, v_a_371_, v_a_372_, v_a_373_, v_a_374_);
return v___x_375_;
}
else
{
lean_object* v_a_376_; lean_object* v_a_377_; lean_object* v___x_379_; uint8_t v_isShared_380_; uint8_t v_isSharedCheck_385_; 
lean_dec(v_h__4_333_);
v_a_376_ = lean_ctor_get(v_x_328_, 0);
v_a_377_ = lean_ctor_get(v_x_328_, 1);
v_isSharedCheck_385_ = !lean_is_exclusive(v_x_328_);
if (v_isSharedCheck_385_ == 0)
{
v___x_379_ = v_x_328_;
v_isShared_380_ = v_isSharedCheck_385_;
goto v_resetjp_378_;
}
else
{
lean_inc(v_a_377_);
lean_inc(v_a_376_);
lean_dec(v_x_328_);
v___x_379_ = lean_box(0);
v_isShared_380_ = v_isSharedCheck_385_;
goto v_resetjp_378_;
}
v_resetjp_378_:
{
lean_object* v___x_382_; 
if (v_isShared_380_ == 0)
{
v___x_382_ = v___x_379_;
goto v_reusejp_381_;
}
else
{
lean_object* v_reuseFailAlloc_384_; 
v_reuseFailAlloc_384_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v_reuseFailAlloc_384_, 0, v_a_376_);
lean_ctor_set(v_reuseFailAlloc_384_, 1, v_a_377_);
v___x_382_ = v_reuseFailAlloc_384_;
goto v_reusejp_381_;
}
v_reusejp_381_:
{
lean_object* v___x_383_; 
v___x_383_ = lean_apply_8(v_h__7_336_, v___x_382_, v_x_329_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_383_;
}
}
}
}
case 4:
{
lean_dec(v_h__6_335_);
lean_dec(v_h__4_333_);
lean_dec(v_h__3_332_);
lean_dec(v_h__2_331_);
lean_dec(v_h__1_330_);
if (lean_obj_tag(v_x_329_) == 4)
{
lean_object* v_a_386_; lean_object* v_a_387_; lean_object* v_a_388_; lean_object* v_a_389_; lean_object* v___x_390_; 
lean_dec(v_h__7_336_);
v_a_386_ = lean_ctor_get(v_x_328_, 0);
lean_inc(v_a_386_);
v_a_387_ = lean_ctor_get(v_x_328_, 1);
lean_inc(v_a_387_);
lean_dec_ref_known(v_x_328_, 2);
v_a_388_ = lean_ctor_get(v_x_329_, 0);
lean_inc(v_a_388_);
v_a_389_ = lean_ctor_get(v_x_329_, 1);
lean_inc(v_a_389_);
lean_dec_ref_known(v_x_329_, 2);
v___x_390_ = lean_apply_4(v_h__5_334_, v_a_386_, v_a_387_, v_a_388_, v_a_389_);
return v___x_390_;
}
else
{
lean_object* v_a_391_; lean_object* v_a_392_; lean_object* v___x_394_; uint8_t v_isShared_395_; uint8_t v_isSharedCheck_400_; 
lean_dec(v_h__5_334_);
v_a_391_ = lean_ctor_get(v_x_328_, 0);
v_a_392_ = lean_ctor_get(v_x_328_, 1);
v_isSharedCheck_400_ = !lean_is_exclusive(v_x_328_);
if (v_isSharedCheck_400_ == 0)
{
v___x_394_ = v_x_328_;
v_isShared_395_ = v_isSharedCheck_400_;
goto v_resetjp_393_;
}
else
{
lean_inc(v_a_392_);
lean_inc(v_a_391_);
lean_dec(v_x_328_);
v___x_394_ = lean_box(0);
v_isShared_395_ = v_isSharedCheck_400_;
goto v_resetjp_393_;
}
v_resetjp_393_:
{
lean_object* v___x_397_; 
if (v_isShared_395_ == 0)
{
v___x_397_ = v___x_394_;
goto v_reusejp_396_;
}
else
{
lean_object* v_reuseFailAlloc_399_; 
v_reuseFailAlloc_399_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v_reuseFailAlloc_399_, 0, v_a_391_);
lean_ctor_set(v_reuseFailAlloc_399_, 1, v_a_392_);
v___x_397_ = v_reuseFailAlloc_399_;
goto v_reusejp_396_;
}
v_reusejp_396_:
{
lean_object* v___x_398_; 
v___x_398_ = lean_apply_8(v_h__7_336_, v___x_397_, v_x_329_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_398_;
}
}
}
}
default: 
{
lean_dec(v_h__5_334_);
lean_dec(v_h__4_333_);
lean_dec(v_h__3_332_);
lean_dec(v_h__2_331_);
lean_dec(v_h__1_330_);
if (lean_obj_tag(v_x_329_) == 5)
{
lean_object* v_a_401_; lean_object* v_a_402_; lean_object* v_a_403_; lean_object* v_a_404_; lean_object* v_a_405_; lean_object* v_a_406_; lean_object* v___x_407_; 
lean_dec(v_h__7_336_);
v_a_401_ = lean_ctor_get(v_x_328_, 0);
lean_inc(v_a_401_);
v_a_402_ = lean_ctor_get(v_x_328_, 1);
lean_inc(v_a_402_);
v_a_403_ = lean_ctor_get(v_x_328_, 2);
lean_inc(v_a_403_);
lean_dec_ref_known(v_x_328_, 3);
v_a_404_ = lean_ctor_get(v_x_329_, 0);
lean_inc(v_a_404_);
v_a_405_ = lean_ctor_get(v_x_329_, 1);
lean_inc(v_a_405_);
v_a_406_ = lean_ctor_get(v_x_329_, 2);
lean_inc(v_a_406_);
lean_dec_ref_known(v_x_329_, 3);
v___x_407_ = lean_apply_6(v_h__6_335_, v_a_401_, v_a_402_, v_a_403_, v_a_404_, v_a_405_, v_a_406_);
return v___x_407_;
}
else
{
lean_object* v_a_408_; lean_object* v_a_409_; lean_object* v_a_410_; lean_object* v___x_412_; uint8_t v_isShared_413_; uint8_t v_isSharedCheck_418_; 
lean_dec(v_h__6_335_);
v_a_408_ = lean_ctor_get(v_x_328_, 0);
v_a_409_ = lean_ctor_get(v_x_328_, 1);
v_a_410_ = lean_ctor_get(v_x_328_, 2);
v_isSharedCheck_418_ = !lean_is_exclusive(v_x_328_);
if (v_isSharedCheck_418_ == 0)
{
v___x_412_ = v_x_328_;
v_isShared_413_ = v_isSharedCheck_418_;
goto v_resetjp_411_;
}
else
{
lean_inc(v_a_410_);
lean_inc(v_a_409_);
lean_inc(v_a_408_);
lean_dec(v_x_328_);
v___x_412_ = lean_box(0);
v_isShared_413_ = v_isSharedCheck_418_;
goto v_resetjp_411_;
}
v_resetjp_411_:
{
lean_object* v___x_415_; 
if (v_isShared_413_ == 0)
{
v___x_415_ = v___x_412_;
goto v_reusejp_414_;
}
else
{
lean_object* v_reuseFailAlloc_417_; 
v_reuseFailAlloc_417_ = lean_alloc_ctor(5, 3, 0);
lean_ctor_set(v_reuseFailAlloc_417_, 0, v_a_408_);
lean_ctor_set(v_reuseFailAlloc_417_, 1, v_a_409_);
lean_ctor_set(v_reuseFailAlloc_417_, 2, v_a_410_);
v___x_415_ = v_reuseFailAlloc_417_;
goto v_reusejp_414_;
}
v_reusejp_414_:
{
lean_object* v___x_416_; 
v___x_416_ = lean_apply_8(v_h__7_336_, v___x_415_, v_x_329_, lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0), lean_box(0));
return v___x_416_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_cmdBeq_match__1_splitter___boxed(lean_object* v_Op_419_, lean_object* v_V_420_, lean_object* v_K_421_, lean_object* v_motive_422_, lean_object* v_x_423_, lean_object* v_x_424_, lean_object* v_h__1_425_, lean_object* v_h__2_426_, lean_object* v_h__3_427_, lean_object* v_h__4_428_, lean_object* v_h__5_429_, lean_object* v_h__6_430_, lean_object* v_h__7_431_){
_start:
{
lean_object* v_res_432_; 
v_res_432_ = l___private_Obj3_0__Obj3_cmdBeq_match__1_splitter(v_Op_419_, v_V_420_, v_K_421_, v_motive_422_, v_x_423_, v_x_424_, v_h__1_425_, v_h__2_426_, v_h__3_427_, v_h__4_428_, v_h__5_429_, v_h__6_430_, v_h__7_431_);
lean_dec_ref(v_K_421_);
return v_res_432_;
}
}
LEAN_EXPORT lean_object* l_Obj3_moveRecS___redArg(lean_object* v_inst_433_, lean_object* v_K_434_, lean_object* v_x_435_, lean_object* v_x_436_, lean_object* v_x_437_){
_start:
{
lean_object* v_a_439_; lean_object* v_b_440_; lean_object* v_a_x27_441_; lean_object* v_b_x27_442_; lean_object* v_cs_443_; lean_object* v_p_450_; lean_object* v_q_451_; lean_object* v_cs_452_; 
switch(lean_obj_tag(v_x_435_))
{
case 3:
{
if (lean_obj_tag(v_x_436_) == 3)
{
lean_object* v_a_456_; lean_object* v_a_457_; lean_object* v_a_458_; lean_object* v_a_459_; 
v_a_456_ = lean_ctor_get(v_x_435_, 0);
lean_inc(v_a_456_);
v_a_457_ = lean_ctor_get(v_x_435_, 1);
lean_inc(v_a_457_);
lean_dec_ref_known(v_x_435_, 2);
v_a_458_ = lean_ctor_get(v_x_436_, 0);
lean_inc(v_a_458_);
v_a_459_ = lean_ctor_get(v_x_436_, 1);
lean_inc(v_a_459_);
lean_dec_ref_known(v_x_436_, 2);
v_a_439_ = v_a_456_;
v_b_440_ = v_a_457_;
v_a_x27_441_ = v_a_458_;
v_b_x27_442_ = v_a_459_;
v_cs_443_ = v_x_437_;
goto v___jp_438_;
}
else
{
lean_object* v_a_460_; lean_object* v_a_461_; lean_object* v___x_463_; uint8_t v_isShared_464_; uint8_t v_isSharedCheck_468_; 
v_a_460_ = lean_ctor_get(v_x_435_, 0);
v_a_461_ = lean_ctor_get(v_x_435_, 1);
v_isSharedCheck_468_ = !lean_is_exclusive(v_x_435_);
if (v_isSharedCheck_468_ == 0)
{
v___x_463_ = v_x_435_;
v_isShared_464_ = v_isSharedCheck_468_;
goto v_resetjp_462_;
}
else
{
lean_inc(v_a_461_);
lean_inc(v_a_460_);
lean_dec(v_x_435_);
v___x_463_ = lean_box(0);
v_isShared_464_ = v_isSharedCheck_468_;
goto v_resetjp_462_;
}
v_resetjp_462_:
{
lean_object* v___x_466_; 
if (v_isShared_464_ == 0)
{
v___x_466_ = v___x_463_;
goto v_reusejp_465_;
}
else
{
lean_object* v_reuseFailAlloc_467_; 
v_reuseFailAlloc_467_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v_reuseFailAlloc_467_, 0, v_a_460_);
lean_ctor_set(v_reuseFailAlloc_467_, 1, v_a_461_);
v___x_466_ = v_reuseFailAlloc_467_;
goto v_reusejp_465_;
}
v_reusejp_465_:
{
v_p_450_ = v___x_466_;
v_q_451_ = v_x_436_;
v_cs_452_ = v_x_437_;
goto v___jp_449_;
}
}
}
}
case 4:
{
if (lean_obj_tag(v_x_436_) == 4)
{
lean_object* v_a_469_; lean_object* v_a_470_; lean_object* v_a_471_; lean_object* v_a_472_; 
v_a_469_ = lean_ctor_get(v_x_435_, 0);
lean_inc(v_a_469_);
v_a_470_ = lean_ctor_get(v_x_435_, 1);
lean_inc(v_a_470_);
lean_dec_ref_known(v_x_435_, 2);
v_a_471_ = lean_ctor_get(v_x_436_, 0);
lean_inc(v_a_471_);
v_a_472_ = lean_ctor_get(v_x_436_, 1);
lean_inc(v_a_472_);
lean_dec_ref_known(v_x_436_, 2);
v_a_439_ = v_a_469_;
v_b_440_ = v_a_470_;
v_a_x27_441_ = v_a_471_;
v_b_x27_442_ = v_a_472_;
v_cs_443_ = v_x_437_;
goto v___jp_438_;
}
else
{
lean_object* v_a_473_; lean_object* v_a_474_; lean_object* v___x_476_; uint8_t v_isShared_477_; uint8_t v_isSharedCheck_481_; 
v_a_473_ = lean_ctor_get(v_x_435_, 0);
v_a_474_ = lean_ctor_get(v_x_435_, 1);
v_isSharedCheck_481_ = !lean_is_exclusive(v_x_435_);
if (v_isSharedCheck_481_ == 0)
{
v___x_476_ = v_x_435_;
v_isShared_477_ = v_isSharedCheck_481_;
goto v_resetjp_475_;
}
else
{
lean_inc(v_a_474_);
lean_inc(v_a_473_);
lean_dec(v_x_435_);
v___x_476_ = lean_box(0);
v_isShared_477_ = v_isSharedCheck_481_;
goto v_resetjp_475_;
}
v_resetjp_475_:
{
lean_object* v___x_479_; 
if (v_isShared_477_ == 0)
{
v___x_479_ = v___x_476_;
goto v_reusejp_478_;
}
else
{
lean_object* v_reuseFailAlloc_480_; 
v_reuseFailAlloc_480_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v_reuseFailAlloc_480_, 0, v_a_473_);
lean_ctor_set(v_reuseFailAlloc_480_, 1, v_a_474_);
v___x_479_ = v_reuseFailAlloc_480_;
goto v_reusejp_478_;
}
v_reusejp_478_:
{
v_p_450_ = v___x_479_;
v_q_451_ = v_x_436_;
v_cs_452_ = v_x_437_;
goto v___jp_449_;
}
}
}
}
default: 
{
v_p_450_ = v_x_435_;
v_q_451_ = v_x_436_;
v_cs_452_ = v_x_437_;
goto v___jp_449_;
}
}
v___jp_438_:
{
uint8_t v___x_444_; 
lean_inc(v_a_x27_441_);
lean_inc(v_a_439_);
lean_inc_ref(v_K_434_);
lean_inc_ref(v_inst_433_);
v___x_444_ = l_Obj3_cmdBeq___redArg(v_inst_433_, v_K_434_, v_a_439_, v_a_x27_441_);
if (v___x_444_ == 0)
{
lean_object* v___x_445_; 
lean_inc_ref(v_K_434_);
lean_inc_ref(v_inst_433_);
v___x_445_ = l_Obj3_moveRecS___redArg(v_inst_433_, v_K_434_, v_a_439_, v_a_x27_441_, v_cs_443_);
if (lean_obj_tag(v___x_445_) == 0)
{
lean_dec(v_b_x27_442_);
lean_dec(v_b_440_);
lean_dec_ref(v_K_434_);
lean_dec_ref(v_inst_433_);
return v___x_445_;
}
else
{
lean_object* v_val_446_; 
v_val_446_ = lean_ctor_get(v___x_445_, 0);
lean_inc(v_val_446_);
lean_dec_ref_known(v___x_445_, 1);
v_x_435_ = v_b_440_;
v_x_436_ = v_b_x27_442_;
v_x_437_ = v_val_446_;
goto _start;
}
}
else
{
lean_dec(v_a_x27_441_);
lean_dec(v_a_439_);
v_x_435_ = v_b_440_;
v_x_436_ = v_b_x27_442_;
v_x_437_ = v_cs_443_;
goto _start;
}
}
v___jp_449_:
{
uint8_t v___x_453_; 
lean_inc(v_q_451_);
lean_inc(v_p_450_);
lean_inc_ref(v_K_434_);
lean_inc_ref(v_inst_433_);
v___x_453_ = l_Obj3_cmdBeq___redArg(v_inst_433_, v_K_434_, v_p_450_, v_q_451_);
if (v___x_453_ == 0)
{
lean_object* v___x_454_; 
v___x_454_ = l_Bridge3_moveRec___redArg(v_inst_433_, v_K_434_, v_p_450_, v_q_451_, v_cs_452_);
return v___x_454_;
}
else
{
lean_object* v___x_455_; 
lean_dec(v_q_451_);
lean_dec(v_p_450_);
lean_dec_ref(v_K_434_);
lean_dec_ref(v_inst_433_);
v___x_455_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_455_, 0, v_cs_452_);
return v___x_455_;
}
}
}
}
LEAN_EXPORT lean_object* l_Obj3_moveRecS(lean_object* v_Op_482_, lean_object* v_V_483_, lean_object* v_inst_484_, lean_object* v_K_485_, lean_object* v_x_486_, lean_object* v_x_487_, lean_object* v_x_488_){
_start:
{
lean_object* v___x_489_; 
v___x_489_ = l_Obj3_moveRecS___redArg(v_inst_484_, v_K_485_, v_x_486_, v_x_487_, v_x_488_);
return v___x_489_;
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_moveRecS_match__1_splitter___redArg(lean_object* v_x_490_, lean_object* v_x_491_, lean_object* v_x_492_, lean_object* v_h__1_493_, lean_object* v_h__2_494_, lean_object* v_h__3_495_){
_start:
{
switch(lean_obj_tag(v_x_490_))
{
case 3:
{
lean_dec(v_h__2_494_);
if (lean_obj_tag(v_x_491_) == 3)
{
lean_object* v_a_496_; lean_object* v_a_497_; lean_object* v_a_498_; lean_object* v_a_499_; lean_object* v___x_500_; 
lean_dec(v_h__3_495_);
v_a_496_ = lean_ctor_get(v_x_490_, 0);
lean_inc(v_a_496_);
v_a_497_ = lean_ctor_get(v_x_490_, 1);
lean_inc(v_a_497_);
lean_dec_ref_known(v_x_490_, 2);
v_a_498_ = lean_ctor_get(v_x_491_, 0);
lean_inc(v_a_498_);
v_a_499_ = lean_ctor_get(v_x_491_, 1);
lean_inc(v_a_499_);
lean_dec_ref_known(v_x_491_, 2);
v___x_500_ = lean_apply_5(v_h__1_493_, v_a_496_, v_a_497_, v_a_498_, v_a_499_, v_x_492_);
return v___x_500_;
}
else
{
lean_object* v_a_501_; lean_object* v_a_502_; lean_object* v___x_504_; uint8_t v_isShared_505_; uint8_t v_isSharedCheck_510_; 
lean_dec(v_h__1_493_);
v_a_501_ = lean_ctor_get(v_x_490_, 0);
v_a_502_ = lean_ctor_get(v_x_490_, 1);
v_isSharedCheck_510_ = !lean_is_exclusive(v_x_490_);
if (v_isSharedCheck_510_ == 0)
{
v___x_504_ = v_x_490_;
v_isShared_505_ = v_isSharedCheck_510_;
goto v_resetjp_503_;
}
else
{
lean_inc(v_a_502_);
lean_inc(v_a_501_);
lean_dec(v_x_490_);
v___x_504_ = lean_box(0);
v_isShared_505_ = v_isSharedCheck_510_;
goto v_resetjp_503_;
}
v_resetjp_503_:
{
lean_object* v___x_507_; 
if (v_isShared_505_ == 0)
{
v___x_507_ = v___x_504_;
goto v_reusejp_506_;
}
else
{
lean_object* v_reuseFailAlloc_509_; 
v_reuseFailAlloc_509_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v_reuseFailAlloc_509_, 0, v_a_501_);
lean_ctor_set(v_reuseFailAlloc_509_, 1, v_a_502_);
v___x_507_ = v_reuseFailAlloc_509_;
goto v_reusejp_506_;
}
v_reusejp_506_:
{
lean_object* v___x_508_; 
v___x_508_ = lean_apply_5(v_h__3_495_, v___x_507_, v_x_491_, v_x_492_, lean_box(0), lean_box(0));
return v___x_508_;
}
}
}
}
case 4:
{
lean_dec(v_h__1_493_);
if (lean_obj_tag(v_x_491_) == 4)
{
lean_object* v_a_511_; lean_object* v_a_512_; lean_object* v_a_513_; lean_object* v_a_514_; lean_object* v___x_515_; 
lean_dec(v_h__3_495_);
v_a_511_ = lean_ctor_get(v_x_490_, 0);
lean_inc(v_a_511_);
v_a_512_ = lean_ctor_get(v_x_490_, 1);
lean_inc(v_a_512_);
lean_dec_ref_known(v_x_490_, 2);
v_a_513_ = lean_ctor_get(v_x_491_, 0);
lean_inc(v_a_513_);
v_a_514_ = lean_ctor_get(v_x_491_, 1);
lean_inc(v_a_514_);
lean_dec_ref_known(v_x_491_, 2);
v___x_515_ = lean_apply_5(v_h__2_494_, v_a_511_, v_a_512_, v_a_513_, v_a_514_, v_x_492_);
return v___x_515_;
}
else
{
lean_object* v_a_516_; lean_object* v_a_517_; lean_object* v___x_519_; uint8_t v_isShared_520_; uint8_t v_isSharedCheck_525_; 
lean_dec(v_h__2_494_);
v_a_516_ = lean_ctor_get(v_x_490_, 0);
v_a_517_ = lean_ctor_get(v_x_490_, 1);
v_isSharedCheck_525_ = !lean_is_exclusive(v_x_490_);
if (v_isSharedCheck_525_ == 0)
{
v___x_519_ = v_x_490_;
v_isShared_520_ = v_isSharedCheck_525_;
goto v_resetjp_518_;
}
else
{
lean_inc(v_a_517_);
lean_inc(v_a_516_);
lean_dec(v_x_490_);
v___x_519_ = lean_box(0);
v_isShared_520_ = v_isSharedCheck_525_;
goto v_resetjp_518_;
}
v_resetjp_518_:
{
lean_object* v___x_522_; 
if (v_isShared_520_ == 0)
{
v___x_522_ = v___x_519_;
goto v_reusejp_521_;
}
else
{
lean_object* v_reuseFailAlloc_524_; 
v_reuseFailAlloc_524_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v_reuseFailAlloc_524_, 0, v_a_516_);
lean_ctor_set(v_reuseFailAlloc_524_, 1, v_a_517_);
v___x_522_ = v_reuseFailAlloc_524_;
goto v_reusejp_521_;
}
v_reusejp_521_:
{
lean_object* v___x_523_; 
v___x_523_ = lean_apply_5(v_h__3_495_, v___x_522_, v_x_491_, v_x_492_, lean_box(0), lean_box(0));
return v___x_523_;
}
}
}
}
default: 
{
lean_object* v___x_526_; 
lean_dec(v_h__2_494_);
lean_dec(v_h__1_493_);
v___x_526_ = lean_apply_5(v_h__3_495_, v_x_490_, v_x_491_, v_x_492_, lean_box(0), lean_box(0));
return v___x_526_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_moveRecS_match__1_splitter(lean_object* v_Op_527_, lean_object* v_V_528_, lean_object* v_K_529_, lean_object* v_motive_530_, lean_object* v_x_531_, lean_object* v_x_532_, lean_object* v_x_533_, lean_object* v_h__1_534_, lean_object* v_h__2_535_, lean_object* v_h__3_536_){
_start:
{
switch(lean_obj_tag(v_x_531_))
{
case 3:
{
lean_dec(v_h__2_535_);
if (lean_obj_tag(v_x_532_) == 3)
{
lean_object* v_a_537_; lean_object* v_a_538_; lean_object* v_a_539_; lean_object* v_a_540_; lean_object* v___x_541_; 
lean_dec(v_h__3_536_);
v_a_537_ = lean_ctor_get(v_x_531_, 0);
lean_inc(v_a_537_);
v_a_538_ = lean_ctor_get(v_x_531_, 1);
lean_inc(v_a_538_);
lean_dec_ref_known(v_x_531_, 2);
v_a_539_ = lean_ctor_get(v_x_532_, 0);
lean_inc(v_a_539_);
v_a_540_ = lean_ctor_get(v_x_532_, 1);
lean_inc(v_a_540_);
lean_dec_ref_known(v_x_532_, 2);
v___x_541_ = lean_apply_5(v_h__1_534_, v_a_537_, v_a_538_, v_a_539_, v_a_540_, v_x_533_);
return v___x_541_;
}
else
{
lean_object* v_a_542_; lean_object* v_a_543_; lean_object* v___x_545_; uint8_t v_isShared_546_; uint8_t v_isSharedCheck_551_; 
lean_dec(v_h__1_534_);
v_a_542_ = lean_ctor_get(v_x_531_, 0);
v_a_543_ = lean_ctor_get(v_x_531_, 1);
v_isSharedCheck_551_ = !lean_is_exclusive(v_x_531_);
if (v_isSharedCheck_551_ == 0)
{
v___x_545_ = v_x_531_;
v_isShared_546_ = v_isSharedCheck_551_;
goto v_resetjp_544_;
}
else
{
lean_inc(v_a_543_);
lean_inc(v_a_542_);
lean_dec(v_x_531_);
v___x_545_ = lean_box(0);
v_isShared_546_ = v_isSharedCheck_551_;
goto v_resetjp_544_;
}
v_resetjp_544_:
{
lean_object* v___x_548_; 
if (v_isShared_546_ == 0)
{
v___x_548_ = v___x_545_;
goto v_reusejp_547_;
}
else
{
lean_object* v_reuseFailAlloc_550_; 
v_reuseFailAlloc_550_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v_reuseFailAlloc_550_, 0, v_a_542_);
lean_ctor_set(v_reuseFailAlloc_550_, 1, v_a_543_);
v___x_548_ = v_reuseFailAlloc_550_;
goto v_reusejp_547_;
}
v_reusejp_547_:
{
lean_object* v___x_549_; 
v___x_549_ = lean_apply_5(v_h__3_536_, v___x_548_, v_x_532_, v_x_533_, lean_box(0), lean_box(0));
return v___x_549_;
}
}
}
}
case 4:
{
lean_dec(v_h__1_534_);
if (lean_obj_tag(v_x_532_) == 4)
{
lean_object* v_a_552_; lean_object* v_a_553_; lean_object* v_a_554_; lean_object* v_a_555_; lean_object* v___x_556_; 
lean_dec(v_h__3_536_);
v_a_552_ = lean_ctor_get(v_x_531_, 0);
lean_inc(v_a_552_);
v_a_553_ = lean_ctor_get(v_x_531_, 1);
lean_inc(v_a_553_);
lean_dec_ref_known(v_x_531_, 2);
v_a_554_ = lean_ctor_get(v_x_532_, 0);
lean_inc(v_a_554_);
v_a_555_ = lean_ctor_get(v_x_532_, 1);
lean_inc(v_a_555_);
lean_dec_ref_known(v_x_532_, 2);
v___x_556_ = lean_apply_5(v_h__2_535_, v_a_552_, v_a_553_, v_a_554_, v_a_555_, v_x_533_);
return v___x_556_;
}
else
{
lean_object* v_a_557_; lean_object* v_a_558_; lean_object* v___x_560_; uint8_t v_isShared_561_; uint8_t v_isSharedCheck_566_; 
lean_dec(v_h__2_535_);
v_a_557_ = lean_ctor_get(v_x_531_, 0);
v_a_558_ = lean_ctor_get(v_x_531_, 1);
v_isSharedCheck_566_ = !lean_is_exclusive(v_x_531_);
if (v_isSharedCheck_566_ == 0)
{
v___x_560_ = v_x_531_;
v_isShared_561_ = v_isSharedCheck_566_;
goto v_resetjp_559_;
}
else
{
lean_inc(v_a_558_);
lean_inc(v_a_557_);
lean_dec(v_x_531_);
v___x_560_ = lean_box(0);
v_isShared_561_ = v_isSharedCheck_566_;
goto v_resetjp_559_;
}
v_resetjp_559_:
{
lean_object* v___x_563_; 
if (v_isShared_561_ == 0)
{
v___x_563_ = v___x_560_;
goto v_reusejp_562_;
}
else
{
lean_object* v_reuseFailAlloc_565_; 
v_reuseFailAlloc_565_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v_reuseFailAlloc_565_, 0, v_a_557_);
lean_ctor_set(v_reuseFailAlloc_565_, 1, v_a_558_);
v___x_563_ = v_reuseFailAlloc_565_;
goto v_reusejp_562_;
}
v_reusejp_562_:
{
lean_object* v___x_564_; 
v___x_564_ = lean_apply_5(v_h__3_536_, v___x_563_, v_x_532_, v_x_533_, lean_box(0), lean_box(0));
return v___x_564_;
}
}
}
}
default: 
{
lean_object* v___x_567_; 
lean_dec(v_h__2_535_);
lean_dec(v_h__1_534_);
v___x_567_ = lean_apply_5(v_h__3_536_, v_x_531_, v_x_532_, v_x_533_, lean_box(0), lean_box(0));
return v___x_567_;
}
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_moveRecS_match__1_splitter___boxed(lean_object* v_Op_568_, lean_object* v_V_569_, lean_object* v_K_570_, lean_object* v_motive_571_, lean_object* v_x_572_, lean_object* v_x_573_, lean_object* v_x_574_, lean_object* v_h__1_575_, lean_object* v_h__2_576_, lean_object* v_h__3_577_){
_start:
{
lean_object* v_res_578_; 
v_res_578_ = l___private_Obj3_0__Obj3_moveRecS_match__1_splitter(v_Op_568_, v_V_569_, v_K_570_, v_motive_571_, v_x_572_, v_x_573_, v_x_574_, v_h__1_575_, v_h__2_576_, v_h__3_577_);
lean_dec_ref(v_K_570_);
return v_res_578_;
}
}
LEAN_EXPORT uint8_t l_Obj3_moveOKS___redArg(lean_object* v_inst_579_, lean_object* v_K_580_, lean_object* v_p_581_, lean_object* v_q_582_, lean_object* v_cs_583_){
_start:
{
uint8_t v___x_584_; 
lean_inc(v_q_582_);
lean_inc_ref(v_K_580_);
v___x_584_ = l_Bridge3_raceFreeB___redArg(v_K_580_, v_q_582_);
if (v___x_584_ == 0)
{
lean_dec(v_cs_583_);
lean_dec(v_q_582_);
lean_dec(v_p_581_);
lean_dec_ref(v_K_580_);
lean_dec_ref(v_inst_579_);
return v___x_584_;
}
else
{
lean_object* v___x_585_; 
v___x_585_ = l_Obj3_moveRecS___redArg(v_inst_579_, v_K_580_, v_p_581_, v_q_582_, v_cs_583_);
if (lean_obj_tag(v___x_585_) == 0)
{
uint8_t v___x_586_; 
v___x_586_ = 0;
return v___x_586_;
}
else
{
lean_dec_ref_known(v___x_585_, 1);
return v___x_584_;
}
}
}
}
LEAN_EXPORT lean_object* l_Obj3_moveOKS___redArg___boxed(lean_object* v_inst_587_, lean_object* v_K_588_, lean_object* v_p_589_, lean_object* v_q_590_, lean_object* v_cs_591_){
_start:
{
uint8_t v_res_592_; lean_object* v_r_593_; 
v_res_592_ = l_Obj3_moveOKS___redArg(v_inst_587_, v_K_588_, v_p_589_, v_q_590_, v_cs_591_);
v_r_593_ = lean_box(v_res_592_);
return v_r_593_;
}
}
LEAN_EXPORT uint8_t l_Obj3_moveOKS(lean_object* v_Op_594_, lean_object* v_V_595_, lean_object* v_inst_596_, lean_object* v_K_597_, lean_object* v_p_598_, lean_object* v_q_599_, lean_object* v_cs_600_){
_start:
{
uint8_t v___x_601_; 
v___x_601_ = l_Obj3_moveOKS___redArg(v_inst_596_, v_K_597_, v_p_598_, v_q_599_, v_cs_600_);
return v___x_601_;
}
}
LEAN_EXPORT lean_object* l_Obj3_moveOKS___boxed(lean_object* v_Op_602_, lean_object* v_V_603_, lean_object* v_inst_604_, lean_object* v_K_605_, lean_object* v_p_606_, lean_object* v_q_607_, lean_object* v_cs_608_){
_start:
{
uint8_t v_res_609_; lean_object* v_r_610_; 
v_res_609_ = l_Obj3_moveOKS(v_Op_602_, v_V_603_, v_inst_604_, v_K_605_, v_p_606_, v_q_607_, v_cs_608_);
v_r_610_ = lean_box(v_res_609_);
return v_r_610_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Object_move___redArg(lean_object* v_inst_611_, lean_object* v_K_612_, lean_object* v_o_613_, lean_object* v_q_614_, lean_object* v_cs_615_){
_start:
{
uint8_t v___x_616_; 
lean_inc(v_q_614_);
v___x_616_ = l_Obj3_moveOKS___redArg(v_inst_611_, v_K_612_, v_o_613_, v_q_614_, v_cs_615_);
if (v___x_616_ == 0)
{
lean_object* v___x_617_; 
lean_dec(v_q_614_);
v___x_617_ = lean_box(0);
return v___x_617_;
}
else
{
lean_object* v___x_618_; 
v___x_618_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v___x_618_, 0, v_q_614_);
return v___x_618_;
}
}
}
LEAN_EXPORT lean_object* l_Obj3_Object_move(lean_object* v_Op_619_, lean_object* v_V_620_, lean_object* v_inst_621_, lean_object* v_K_622_, lean_object* v_o_623_, lean_object* v_q_624_, lean_object* v_cs_625_){
_start:
{
lean_object* v___x_626_; 
v___x_626_ = l_Obj3_Object_move___redArg(v_inst_621_, v_K_622_, v_o_623_, v_q_624_, v_cs_625_);
return v___x_626_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_step___redArg(lean_object* v_inst_627_, lean_object* v_K_628_, lean_object* v_h_629_, lean_object* v_q_630_, lean_object* v_cs_631_){
_start:
{
lean_object* v_past_632_; lean_object* v_now_633_; lean_object* v___x_635_; uint8_t v_isShared_636_; uint8_t v_isSharedCheck_652_; 
v_past_632_ = lean_ctor_get(v_h_629_, 0);
v_now_633_ = lean_ctor_get(v_h_629_, 1);
v_isSharedCheck_652_ = !lean_is_exclusive(v_h_629_);
if (v_isSharedCheck_652_ == 0)
{
lean_object* v_unused_653_; 
v_unused_653_ = lean_ctor_get(v_h_629_, 2);
lean_dec(v_unused_653_);
v___x_635_ = v_h_629_;
v_isShared_636_ = v_isSharedCheck_652_;
goto v_resetjp_634_;
}
else
{
lean_inc(v_now_633_);
lean_inc(v_past_632_);
lean_dec(v_h_629_);
v___x_635_ = lean_box(0);
v_isShared_636_ = v_isSharedCheck_652_;
goto v_resetjp_634_;
}
v_resetjp_634_:
{
lean_object* v___x_637_; 
lean_inc(v_now_633_);
v___x_637_ = l_Obj3_Object_move___redArg(v_inst_627_, v_K_628_, v_now_633_, v_q_630_, v_cs_631_);
if (lean_obj_tag(v___x_637_) == 0)
{
lean_object* v___x_638_; 
lean_del_object(v___x_635_);
lean_dec(v_now_633_);
lean_dec(v_past_632_);
v___x_638_ = lean_box(0);
return v___x_638_;
}
else
{
lean_object* v_val_639_; lean_object* v___x_641_; uint8_t v_isShared_642_; uint8_t v_isSharedCheck_651_; 
v_val_639_ = lean_ctor_get(v___x_637_, 0);
v_isSharedCheck_651_ = !lean_is_exclusive(v___x_637_);
if (v_isSharedCheck_651_ == 0)
{
v___x_641_ = v___x_637_;
v_isShared_642_ = v_isSharedCheck_651_;
goto v_resetjp_640_;
}
else
{
lean_inc(v_val_639_);
lean_dec(v___x_637_);
v___x_641_ = lean_box(0);
v_isShared_642_ = v_isSharedCheck_651_;
goto v_resetjp_640_;
}
v_resetjp_640_:
{
lean_object* v___x_643_; lean_object* v___x_644_; lean_object* v___x_646_; 
v___x_643_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_643_, 0, v_now_633_);
lean_ctor_set(v___x_643_, 1, v_past_632_);
v___x_644_ = lean_box(0);
if (v_isShared_636_ == 0)
{
lean_ctor_set(v___x_635_, 2, v___x_644_);
lean_ctor_set(v___x_635_, 1, v_val_639_);
lean_ctor_set(v___x_635_, 0, v___x_643_);
v___x_646_ = v___x_635_;
goto v_reusejp_645_;
}
else
{
lean_object* v_reuseFailAlloc_650_; 
v_reuseFailAlloc_650_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v_reuseFailAlloc_650_, 0, v___x_643_);
lean_ctor_set(v_reuseFailAlloc_650_, 1, v_val_639_);
lean_ctor_set(v_reuseFailAlloc_650_, 2, v___x_644_);
v___x_646_ = v_reuseFailAlloc_650_;
goto v_reusejp_645_;
}
v_reusejp_645_:
{
lean_object* v___x_648_; 
if (v_isShared_642_ == 0)
{
lean_ctor_set(v___x_641_, 0, v___x_646_);
v___x_648_ = v___x_641_;
goto v_reusejp_647_;
}
else
{
lean_object* v_reuseFailAlloc_649_; 
v_reuseFailAlloc_649_ = lean_alloc_ctor(1, 1, 0);
lean_ctor_set(v_reuseFailAlloc_649_, 0, v___x_646_);
v___x_648_ = v_reuseFailAlloc_649_;
goto v_reusejp_647_;
}
v_reusejp_647_:
{
return v___x_648_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_step(lean_object* v_Op_654_, lean_object* v_V_655_, lean_object* v_inst_656_, lean_object* v_K_657_, lean_object* v_h_658_, lean_object* v_q_659_, lean_object* v_cs_660_){
_start:
{
lean_object* v___x_661_; 
v___x_661_ = l_Obj3_Hist_step___redArg(v_inst_656_, v_K_657_, v_h_658_, v_q_659_, v_cs_660_);
return v___x_661_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_undo___redArg(lean_object* v_h_662_){
_start:
{
lean_object* v_past_663_; 
v_past_663_ = lean_ctor_get(v_h_662_, 0);
lean_inc(v_past_663_);
if (lean_obj_tag(v_past_663_) == 0)
{
return v_h_662_;
}
else
{
lean_object* v_now_664_; lean_object* v_future_665_; lean_object* v___x_667_; uint8_t v_isShared_668_; uint8_t v_isSharedCheck_681_; 
v_now_664_ = lean_ctor_get(v_h_662_, 1);
v_future_665_ = lean_ctor_get(v_h_662_, 2);
v_isSharedCheck_681_ = !lean_is_exclusive(v_h_662_);
if (v_isSharedCheck_681_ == 0)
{
lean_object* v_unused_682_; 
v_unused_682_ = lean_ctor_get(v_h_662_, 0);
lean_dec(v_unused_682_);
v___x_667_ = v_h_662_;
v_isShared_668_ = v_isSharedCheck_681_;
goto v_resetjp_666_;
}
else
{
lean_inc(v_future_665_);
lean_inc(v_now_664_);
lean_dec(v_h_662_);
v___x_667_ = lean_box(0);
v_isShared_668_ = v_isSharedCheck_681_;
goto v_resetjp_666_;
}
v_resetjp_666_:
{
lean_object* v_head_669_; lean_object* v_tail_670_; lean_object* v___x_672_; uint8_t v_isShared_673_; uint8_t v_isSharedCheck_680_; 
v_head_669_ = lean_ctor_get(v_past_663_, 0);
v_tail_670_ = lean_ctor_get(v_past_663_, 1);
v_isSharedCheck_680_ = !lean_is_exclusive(v_past_663_);
if (v_isSharedCheck_680_ == 0)
{
v___x_672_ = v_past_663_;
v_isShared_673_ = v_isSharedCheck_680_;
goto v_resetjp_671_;
}
else
{
lean_inc(v_tail_670_);
lean_inc(v_head_669_);
lean_dec(v_past_663_);
v___x_672_ = lean_box(0);
v_isShared_673_ = v_isSharedCheck_680_;
goto v_resetjp_671_;
}
v_resetjp_671_:
{
lean_object* v___x_675_; 
if (v_isShared_673_ == 0)
{
lean_ctor_set(v___x_672_, 1, v_future_665_);
lean_ctor_set(v___x_672_, 0, v_now_664_);
v___x_675_ = v___x_672_;
goto v_reusejp_674_;
}
else
{
lean_object* v_reuseFailAlloc_679_; 
v_reuseFailAlloc_679_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_679_, 0, v_now_664_);
lean_ctor_set(v_reuseFailAlloc_679_, 1, v_future_665_);
v___x_675_ = v_reuseFailAlloc_679_;
goto v_reusejp_674_;
}
v_reusejp_674_:
{
lean_object* v___x_677_; 
if (v_isShared_668_ == 0)
{
lean_ctor_set(v___x_667_, 2, v___x_675_);
lean_ctor_set(v___x_667_, 1, v_head_669_);
lean_ctor_set(v___x_667_, 0, v_tail_670_);
v___x_677_ = v___x_667_;
goto v_reusejp_676_;
}
else
{
lean_object* v_reuseFailAlloc_678_; 
v_reuseFailAlloc_678_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v_reuseFailAlloc_678_, 0, v_tail_670_);
lean_ctor_set(v_reuseFailAlloc_678_, 1, v_head_669_);
lean_ctor_set(v_reuseFailAlloc_678_, 2, v___x_675_);
v___x_677_ = v_reuseFailAlloc_678_;
goto v_reusejp_676_;
}
v_reusejp_676_:
{
return v___x_677_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_undo(lean_object* v_Op_683_, lean_object* v_V_684_, lean_object* v_K_685_, lean_object* v_h_686_){
_start:
{
lean_object* v___x_687_; 
v___x_687_ = l_Obj3_Hist_undo___redArg(v_h_686_);
return v___x_687_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_undo___boxed(lean_object* v_Op_688_, lean_object* v_V_689_, lean_object* v_K_690_, lean_object* v_h_691_){
_start:
{
lean_object* v_res_692_; 
v_res_692_ = l_Obj3_Hist_undo(v_Op_688_, v_V_689_, v_K_690_, v_h_691_);
lean_dec_ref(v_K_690_);
return v_res_692_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_redo___redArg(lean_object* v_h_693_){
_start:
{
lean_object* v_future_694_; 
v_future_694_ = lean_ctor_get(v_h_693_, 2);
lean_inc(v_future_694_);
if (lean_obj_tag(v_future_694_) == 0)
{
return v_h_693_;
}
else
{
lean_object* v_past_695_; lean_object* v_now_696_; lean_object* v___x_698_; uint8_t v_isShared_699_; uint8_t v_isSharedCheck_712_; 
v_past_695_ = lean_ctor_get(v_h_693_, 0);
v_now_696_ = lean_ctor_get(v_h_693_, 1);
v_isSharedCheck_712_ = !lean_is_exclusive(v_h_693_);
if (v_isSharedCheck_712_ == 0)
{
lean_object* v_unused_713_; 
v_unused_713_ = lean_ctor_get(v_h_693_, 2);
lean_dec(v_unused_713_);
v___x_698_ = v_h_693_;
v_isShared_699_ = v_isSharedCheck_712_;
goto v_resetjp_697_;
}
else
{
lean_inc(v_now_696_);
lean_inc(v_past_695_);
lean_dec(v_h_693_);
v___x_698_ = lean_box(0);
v_isShared_699_ = v_isSharedCheck_712_;
goto v_resetjp_697_;
}
v_resetjp_697_:
{
lean_object* v_head_700_; lean_object* v_tail_701_; lean_object* v___x_703_; uint8_t v_isShared_704_; uint8_t v_isSharedCheck_711_; 
v_head_700_ = lean_ctor_get(v_future_694_, 0);
v_tail_701_ = lean_ctor_get(v_future_694_, 1);
v_isSharedCheck_711_ = !lean_is_exclusive(v_future_694_);
if (v_isSharedCheck_711_ == 0)
{
v___x_703_ = v_future_694_;
v_isShared_704_ = v_isSharedCheck_711_;
goto v_resetjp_702_;
}
else
{
lean_inc(v_tail_701_);
lean_inc(v_head_700_);
lean_dec(v_future_694_);
v___x_703_ = lean_box(0);
v_isShared_704_ = v_isSharedCheck_711_;
goto v_resetjp_702_;
}
v_resetjp_702_:
{
lean_object* v___x_706_; 
if (v_isShared_704_ == 0)
{
lean_ctor_set(v___x_703_, 1, v_past_695_);
lean_ctor_set(v___x_703_, 0, v_now_696_);
v___x_706_ = v___x_703_;
goto v_reusejp_705_;
}
else
{
lean_object* v_reuseFailAlloc_710_; 
v_reuseFailAlloc_710_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_710_, 0, v_now_696_);
lean_ctor_set(v_reuseFailAlloc_710_, 1, v_past_695_);
v___x_706_ = v_reuseFailAlloc_710_;
goto v_reusejp_705_;
}
v_reusejp_705_:
{
lean_object* v___x_708_; 
if (v_isShared_699_ == 0)
{
lean_ctor_set(v___x_698_, 2, v_tail_701_);
lean_ctor_set(v___x_698_, 1, v_head_700_);
lean_ctor_set(v___x_698_, 0, v___x_706_);
v___x_708_ = v___x_698_;
goto v_reusejp_707_;
}
else
{
lean_object* v_reuseFailAlloc_709_; 
v_reuseFailAlloc_709_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v_reuseFailAlloc_709_, 0, v___x_706_);
lean_ctor_set(v_reuseFailAlloc_709_, 1, v_head_700_);
lean_ctor_set(v_reuseFailAlloc_709_, 2, v_tail_701_);
v___x_708_ = v_reuseFailAlloc_709_;
goto v_reusejp_707_;
}
v_reusejp_707_:
{
return v___x_708_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_redo(lean_object* v_Op_714_, lean_object* v_V_715_, lean_object* v_K_716_, lean_object* v_h_717_){
_start:
{
lean_object* v___x_718_; 
v___x_718_ = l_Obj3_Hist_redo___redArg(v_h_717_);
return v___x_718_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Hist_redo___boxed(lean_object* v_Op_719_, lean_object* v_V_720_, lean_object* v_K_721_, lean_object* v_h_722_){
_start:
{
lean_object* v_res_723_; 
v_res_723_ = l_Obj3_Hist_redo(v_Op_719_, v_V_720_, v_K_721_, v_h_722_);
lean_dec_ref(v_K_721_);
return v_res_723_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl___redArg(lean_object* v_x_724_){
_start:
{
lean_object* v___x_725_; 
v___x_725_ = lean_obj_tag_nat(v_x_724_);
return v___x_725_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl___redArg___boxed(lean_object* v_x_726_){
_start:
{
lean_object* v_res_727_; 
v_res_727_ = l_Obj3_Verdict_ctorIdx___impl___redArg(v_x_726_);
lean_dec(v_x_726_);
return v_res_727_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl(lean_object* v_Op_728_, lean_object* v_V_729_, lean_object* v_K_730_, lean_object* v_x_731_){
_start:
{
lean_object* v___x_732_; 
v___x_732_ = lean_obj_tag_nat(v_x_731_);
return v___x_732_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorIdx___impl___boxed(lean_object* v_Op_733_, lean_object* v_V_734_, lean_object* v_K_735_, lean_object* v_x_736_){
_start:
{
lean_object* v_res_737_; 
v_res_737_ = l_Obj3_Verdict_ctorIdx___impl(v_Op_733_, v_V_734_, v_K_735_, v_x_736_);
lean_dec(v_x_736_);
lean_dec_ref(v_K_735_);
return v_res_737_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorElim___redArg(lean_object* v_t_738_, lean_object* v_k_739_){
_start:
{
if (lean_obj_tag(v_t_738_) == 0)
{
lean_object* v_o_740_; lean_object* v___x_741_; 
v_o_740_ = lean_ctor_get(v_t_738_, 0);
lean_inc(v_o_740_);
lean_dec_ref_known(v_t_738_, 1);
v___x_741_ = lean_apply_1(v_k_739_, v_o_740_);
return v___x_741_;
}
else
{
lean_dec(v_t_738_);
return v_k_739_;
}
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorElim(lean_object* v_Op_742_, lean_object* v_V_743_, lean_object* v_K_744_, lean_object* v_motive_745_, lean_object* v_ctorIdx_746_, lean_object* v_t_747_, lean_object* v_h_748_, lean_object* v_k_749_){
_start:
{
lean_object* v___x_750_; 
v___x_750_ = l_Obj3_Verdict_ctorElim___redArg(v_t_747_, v_k_749_);
return v___x_750_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_ctorElim___boxed(lean_object* v_Op_751_, lean_object* v_V_752_, lean_object* v_K_753_, lean_object* v_motive_754_, lean_object* v_ctorIdx_755_, lean_object* v_t_756_, lean_object* v_h_757_, lean_object* v_k_758_){
_start:
{
lean_object* v_res_759_; 
v_res_759_ = l_Obj3_Verdict_ctorElim(v_Op_751_, v_V_752_, v_K_753_, v_motive_754_, v_ctorIdx_755_, v_t_756_, v_h_757_, v_k_758_);
lean_dec(v_ctorIdx_755_);
lean_dec_ref(v_K_753_);
return v_res_759_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_built_elim___redArg(lean_object* v_t_760_, lean_object* v_built_761_){
_start:
{
lean_object* v___x_762_; 
v___x_762_ = l_Obj3_Verdict_ctorElim___redArg(v_t_760_, v_built_761_);
return v___x_762_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_built_elim(lean_object* v_Op_763_, lean_object* v_V_764_, lean_object* v_K_765_, lean_object* v_motive_766_, lean_object* v_t_767_, lean_object* v_h_768_, lean_object* v_built_769_){
_start:
{
lean_object* v___x_770_; 
v___x_770_ = l_Obj3_Verdict_ctorElim___redArg(v_t_767_, v_built_769_);
return v___x_770_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_built_elim___boxed(lean_object* v_Op_771_, lean_object* v_V_772_, lean_object* v_K_773_, lean_object* v_motive_774_, lean_object* v_t_775_, lean_object* v_h_776_, lean_object* v_built_777_){
_start:
{
lean_object* v_res_778_; 
v_res_778_ = l_Obj3_Verdict_built_elim(v_Op_771_, v_V_772_, v_K_773_, v_motive_774_, v_t_775_, v_h_776_, v_built_777_);
lean_dec_ref(v_K_773_);
return v_res_778_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_noProposal_elim___redArg(lean_object* v_t_779_, lean_object* v_noProposal_780_){
_start:
{
lean_object* v___x_781_; 
v___x_781_ = l_Obj3_Verdict_ctorElim___redArg(v_t_779_, v_noProposal_780_);
return v___x_781_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_noProposal_elim(lean_object* v_Op_782_, lean_object* v_V_783_, lean_object* v_K_784_, lean_object* v_motive_785_, lean_object* v_t_786_, lean_object* v_h_787_, lean_object* v_noProposal_788_){
_start:
{
lean_object* v___x_789_; 
v___x_789_ = l_Obj3_Verdict_ctorElim___redArg(v_t_786_, v_noProposal_788_);
return v___x_789_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_noProposal_elim___boxed(lean_object* v_Op_790_, lean_object* v_V_791_, lean_object* v_K_792_, lean_object* v_motive_793_, lean_object* v_t_794_, lean_object* v_h_795_, lean_object* v_noProposal_796_){
_start:
{
lean_object* v_res_797_; 
v_res_797_ = l_Obj3_Verdict_noProposal_elim(v_Op_790_, v_V_791_, v_K_792_, v_motive_793_, v_t_794_, v_h_795_, v_noProposal_796_);
lean_dec_ref(v_K_792_);
return v_res_797_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_outOfFuel_elim___redArg(lean_object* v_t_798_, lean_object* v_outOfFuel_799_){
_start:
{
lean_object* v___x_800_; 
v___x_800_ = l_Obj3_Verdict_ctorElim___redArg(v_t_798_, v_outOfFuel_799_);
return v___x_800_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_outOfFuel_elim(lean_object* v_Op_801_, lean_object* v_V_802_, lean_object* v_K_803_, lean_object* v_motive_804_, lean_object* v_t_805_, lean_object* v_h_806_, lean_object* v_outOfFuel_807_){
_start:
{
lean_object* v___x_808_; 
v___x_808_ = l_Obj3_Verdict_ctorElim___redArg(v_t_805_, v_outOfFuel_807_);
return v___x_808_;
}
}
LEAN_EXPORT lean_object* l_Obj3_Verdict_outOfFuel_elim___boxed(lean_object* v_Op_809_, lean_object* v_V_810_, lean_object* v_K_811_, lean_object* v_motive_812_, lean_object* v_t_813_, lean_object* v_h_814_, lean_object* v_outOfFuel_815_){
_start:
{
lean_object* v_res_816_; 
v_res_816_ = l_Obj3_Verdict_outOfFuel_elim(v_Op_809_, v_V_810_, v_K_811_, v_motive_812_, v_t_813_, v_h_814_, v_outOfFuel_815_);
lean_dec_ref(v_K_811_);
return v_res_816_;
}
}
LEAN_EXPORT lean_object* l_Obj3_search___redArg(lean_object* v_inst_817_, lean_object* v_K_818_, lean_object* v_prop_819_, lean_object* v_goal_820_, lean_object* v_x_821_, lean_object* v_x_822_){
_start:
{
lean_object* v_zero_823_; uint8_t v_isZero_824_; 
v_zero_823_ = lean_unsigned_to_nat(0u);
v_isZero_824_ = lean_nat_dec_eq(v_x_821_, v_zero_823_);
if (v_isZero_824_ == 1)
{
lean_object* v___x_825_; uint8_t v___x_826_; 
lean_dec(v_x_821_);
lean_dec_ref(v_prop_819_);
lean_dec_ref(v_K_818_);
lean_dec_ref(v_inst_817_);
lean_inc(v_x_822_);
v___x_825_ = lean_apply_1(v_goal_820_, v_x_822_);
v___x_826_ = lean_unbox(v___x_825_);
if (v___x_826_ == 0)
{
lean_object* v___x_827_; 
lean_dec(v_x_822_);
v___x_827_ = lean_box(2);
return v___x_827_;
}
else
{
lean_object* v___x_828_; 
v___x_828_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_828_, 0, v_x_822_);
return v___x_828_;
}
}
else
{
lean_object* v___x_829_; uint8_t v___x_830_; 
lean_inc_ref(v_goal_820_);
lean_inc(v_x_822_);
v___x_829_ = lean_apply_1(v_goal_820_, v_x_822_);
v___x_830_ = lean_unbox(v___x_829_);
if (v___x_830_ == 0)
{
lean_object* v_one_831_; lean_object* v_n_832_; lean_object* v___x_833_; 
v_one_831_ = lean_unsigned_to_nat(1u);
v_n_832_ = lean_nat_sub(v_x_821_, v_one_831_);
lean_dec(v_x_821_);
lean_inc_ref(v_prop_819_);
lean_inc(v_n_832_);
lean_inc(v_x_822_);
v___x_833_ = lean_apply_2(v_prop_819_, v_x_822_, v_n_832_);
if (lean_obj_tag(v___x_833_) == 0)
{
lean_object* v___x_834_; 
lean_dec(v_n_832_);
lean_dec(v_x_822_);
lean_dec_ref(v_goal_820_);
lean_dec_ref(v_prop_819_);
lean_dec_ref(v_K_818_);
lean_dec_ref(v_inst_817_);
v___x_834_ = lean_box(1);
return v___x_834_;
}
else
{
lean_object* v_val_835_; lean_object* v_fst_836_; lean_object* v_snd_837_; lean_object* v___x_838_; 
v_val_835_ = lean_ctor_get(v___x_833_, 0);
lean_inc(v_val_835_);
lean_dec_ref_known(v___x_833_, 1);
v_fst_836_ = lean_ctor_get(v_val_835_, 0);
lean_inc(v_fst_836_);
v_snd_837_ = lean_ctor_get(v_val_835_, 1);
lean_inc(v_snd_837_);
lean_dec(v_val_835_);
lean_inc(v_x_822_);
lean_inc_ref(v_K_818_);
lean_inc_ref(v_inst_817_);
v___x_838_ = l_Obj3_Object_move___redArg(v_inst_817_, v_K_818_, v_x_822_, v_fst_836_, v_snd_837_);
if (lean_obj_tag(v___x_838_) == 0)
{
v_x_821_ = v_n_832_;
goto _start;
}
else
{
lean_object* v_val_840_; 
lean_dec(v_x_822_);
v_val_840_ = lean_ctor_get(v___x_838_, 0);
lean_inc(v_val_840_);
lean_dec_ref_known(v___x_838_, 1);
v_x_821_ = v_n_832_;
v_x_822_ = v_val_840_;
goto _start;
}
}
}
else
{
lean_object* v___x_842_; 
lean_dec(v_x_821_);
lean_dec_ref(v_goal_820_);
lean_dec_ref(v_prop_819_);
lean_dec_ref(v_K_818_);
lean_dec_ref(v_inst_817_);
v___x_842_ = lean_alloc_ctor(0, 1, 0);
lean_ctor_set(v___x_842_, 0, v_x_822_);
return v___x_842_;
}
}
}
}
LEAN_EXPORT lean_object* l_Obj3_search(lean_object* v_Op_843_, lean_object* v_V_844_, lean_object* v_inst_845_, lean_object* v_K_846_, lean_object* v_prop_847_, lean_object* v_goal_848_, lean_object* v_x_849_, lean_object* v_x_850_){
_start:
{
lean_object* v___x_851_; 
v___x_851_ = l_Obj3_search___redArg(v_inst_845_, v_K_846_, v_prop_847_, v_goal_848_, v_x_849_, v_x_850_);
return v___x_851_;
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_search_match__1_splitter___redArg(lean_object* v_x_852_, lean_object* v_h__1_853_, lean_object* v_h__2_854_){
_start:
{
if (lean_obj_tag(v_x_852_) == 0)
{
lean_object* v___x_855_; lean_object* v___x_856_; 
lean_dec(v_h__2_854_);
v___x_855_ = lean_box(0);
v___x_856_ = lean_apply_1(v_h__1_853_, v___x_855_);
return v___x_856_;
}
else
{
lean_object* v_val_857_; lean_object* v_fst_858_; lean_object* v_snd_859_; lean_object* v___x_860_; 
lean_dec(v_h__1_853_);
v_val_857_ = lean_ctor_get(v_x_852_, 0);
lean_inc(v_val_857_);
lean_dec_ref_known(v_x_852_, 1);
v_fst_858_ = lean_ctor_get(v_val_857_, 0);
lean_inc(v_fst_858_);
v_snd_859_ = lean_ctor_get(v_val_857_, 1);
lean_inc(v_snd_859_);
lean_dec(v_val_857_);
v___x_860_ = lean_apply_2(v_h__2_854_, v_fst_858_, v_snd_859_);
return v___x_860_;
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_search_match__1_splitter(lean_object* v_Op_861_, lean_object* v_V_862_, lean_object* v_K_863_, lean_object* v_motive_864_, lean_object* v_x_865_, lean_object* v_h__1_866_, lean_object* v_h__2_867_){
_start:
{
if (lean_obj_tag(v_x_865_) == 0)
{
lean_object* v___x_868_; lean_object* v___x_869_; 
lean_dec(v_h__2_867_);
v___x_868_ = lean_box(0);
v___x_869_ = lean_apply_1(v_h__1_866_, v___x_868_);
return v___x_869_;
}
else
{
lean_object* v_val_870_; lean_object* v_fst_871_; lean_object* v_snd_872_; lean_object* v___x_873_; 
lean_dec(v_h__1_866_);
v_val_870_ = lean_ctor_get(v_x_865_, 0);
lean_inc(v_val_870_);
lean_dec_ref_known(v_x_865_, 1);
v_fst_871_ = lean_ctor_get(v_val_870_, 0);
lean_inc(v_fst_871_);
v_snd_872_ = lean_ctor_get(v_val_870_, 1);
lean_inc(v_snd_872_);
lean_dec(v_val_870_);
v___x_873_ = lean_apply_2(v_h__2_867_, v_fst_871_, v_snd_872_);
return v___x_873_;
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_search_match__1_splitter___boxed(lean_object* v_Op_874_, lean_object* v_V_875_, lean_object* v_K_876_, lean_object* v_motive_877_, lean_object* v_x_878_, lean_object* v_h__1_879_, lean_object* v_h__2_880_){
_start:
{
lean_object* v_res_881_; 
v_res_881_ = l___private_Obj3_0__Obj3_search_match__1_splitter(v_Op_874_, v_V_875_, v_K_876_, v_motive_877_, v_x_878_, v_h__1_879_, v_h__2_880_);
lean_dec_ref(v_K_876_);
return v_res_881_;
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_Hist_step_match__1_splitter___redArg(lean_object* v_x_882_, lean_object* v_h__1_883_, lean_object* v_h__2_884_){
_start:
{
if (lean_obj_tag(v_x_882_) == 0)
{
lean_object* v___x_885_; lean_object* v___x_886_; 
lean_dec(v_h__2_884_);
v___x_885_ = lean_box(0);
v___x_886_ = lean_apply_1(v_h__1_883_, v___x_885_);
return v___x_886_;
}
else
{
lean_object* v_val_887_; lean_object* v___x_888_; 
lean_dec(v_h__1_883_);
v_val_887_ = lean_ctor_get(v_x_882_, 0);
lean_inc(v_val_887_);
lean_dec_ref_known(v_x_882_, 1);
v___x_888_ = lean_apply_1(v_h__2_884_, v_val_887_);
return v___x_888_;
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_Hist_step_match__1_splitter(lean_object* v_Op_889_, lean_object* v_V_890_, lean_object* v_K_891_, lean_object* v_motive_892_, lean_object* v_x_893_, lean_object* v_h__1_894_, lean_object* v_h__2_895_){
_start:
{
if (lean_obj_tag(v_x_893_) == 0)
{
lean_object* v___x_896_; lean_object* v___x_897_; 
lean_dec(v_h__2_895_);
v___x_896_ = lean_box(0);
v___x_897_ = lean_apply_1(v_h__1_894_, v___x_896_);
return v___x_897_;
}
else
{
lean_object* v_val_898_; lean_object* v___x_899_; 
lean_dec(v_h__1_894_);
v_val_898_ = lean_ctor_get(v_x_893_, 0);
lean_inc(v_val_898_);
lean_dec_ref_known(v_x_893_, 1);
v___x_899_ = lean_apply_1(v_h__2_895_, v_val_898_);
return v___x_899_;
}
}
}
LEAN_EXPORT lean_object* l___private_Obj3_0__Obj3_Hist_step_match__1_splitter___boxed(lean_object* v_Op_900_, lean_object* v_V_901_, lean_object* v_K_902_, lean_object* v_motive_903_, lean_object* v_x_904_, lean_object* v_h__1_905_, lean_object* v_h__2_906_){
_start:
{
lean_object* v_res_907_; 
v_res_907_ = l___private_Obj3_0__Obj3_Hist_step_match__1_splitter(v_Op_900_, v_V_901_, v_K_902_, v_motive_903_, v_x_904_, v_h__1_905_, v_h__2_906_);
lean_dec_ref(v_K_902_);
return v_res_907_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Bridge3(uint8_t builtin);
lean_object* initialize_Outside3(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Obj3(uint8_t builtin) {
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
res = initialize_Bridge3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Outside3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
