// Lean compiler output
// Module: World3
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
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_upd___redArg(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_upd___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_upd(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_upd___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl___redArg(lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ctorElim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ctorElim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_skip_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_skip_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_skip_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_assign_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_assign_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_assign_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_store_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_store_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_store_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_seq_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_seq_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_seq_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_par_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_par_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_par_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ite_elim___redArg(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ite_elim(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_Cmd_ite_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_wr___redArg(lean_object*);
LEAN_EXPORT lean_object* l_World3_wr(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_wr___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_rd(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_den(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_size___redArg(lean_object*);
LEAN_EXPORT lean_object* l_World3_size___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* l_World3_size(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_size___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_World3_upd___redArg(lean_object* v_s_1_, lean_object* v_c_2_, lean_object* v_v_3_, lean_object* v_k_4_){
_start:
{
uint8_t v___x_5_; 
v___x_5_ = lean_nat_dec_eq(v_k_4_, v_c_2_);
if (v___x_5_ == 0)
{
lean_object* v___x_6_; 
v___x_6_ = lean_apply_1(v_s_1_, v_k_4_);
return v___x_6_;
}
else
{
lean_dec(v_k_4_);
lean_dec(v_s_1_);
lean_inc(v_v_3_);
return v_v_3_;
}
}
}
LEAN_EXPORT lean_object* l_World3_upd___redArg___boxed(lean_object* v_s_7_, lean_object* v_c_8_, lean_object* v_v_9_, lean_object* v_k_10_){
_start:
{
lean_object* v_res_11_; 
v_res_11_ = l_World3_upd___redArg(v_s_7_, v_c_8_, v_v_9_, v_k_10_);
lean_dec(v_v_9_);
lean_dec(v_c_8_);
return v_res_11_;
}
}
LEAN_EXPORT lean_object* l_World3_upd(lean_object* v_L_12_, lean_object* v_s_13_, lean_object* v_c_14_, lean_object* v_v_15_, lean_object* v_k_16_){
_start:
{
lean_object* v___x_17_; 
v___x_17_ = l_World3_upd___redArg(v_s_13_, v_c_14_, v_v_15_, v_k_16_);
return v___x_17_;
}
}
LEAN_EXPORT lean_object* l_World3_upd___boxed(lean_object* v_L_18_, lean_object* v_s_19_, lean_object* v_c_20_, lean_object* v_v_21_, lean_object* v_k_22_){
_start:
{
lean_object* v_res_23_; 
v_res_23_ = l_World3_upd(v_L_18_, v_s_19_, v_c_20_, v_v_21_, v_k_22_);
lean_dec(v_v_21_);
lean_dec(v_c_20_);
lean_dec_ref(v_L_18_);
return v_res_23_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl___redArg(lean_object* v_x_24_){
_start:
{
lean_object* v___x_25_; 
v___x_25_ = lean_obj_tag_nat(v_x_24_);
return v___x_25_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl___redArg___boxed(lean_object* v_x_26_){
_start:
{
lean_object* v_res_27_; 
v_res_27_ = l_World3_Cmd_ctorIdx___impl___redArg(v_x_26_);
lean_dec(v_x_26_);
return v_res_27_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl(lean_object* v_L_28_, lean_object* v_x_29_){
_start:
{
lean_object* v___x_30_; 
v___x_30_ = lean_obj_tag_nat(v_x_29_);
return v___x_30_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ctorIdx___impl___boxed(lean_object* v_L_31_, lean_object* v_x_32_){
_start:
{
lean_object* v_res_33_; 
v_res_33_ = l_World3_Cmd_ctorIdx___impl(v_L_31_, v_x_32_);
lean_dec(v_x_32_);
lean_dec_ref(v_L_31_);
return v_res_33_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ctorElim___redArg(lean_object* v_t_34_, lean_object* v_k_35_){
_start:
{
switch(lean_obj_tag(v_t_34_))
{
case 0:
{
return v_k_35_;
}
case 5:
{
lean_object* v_a_36_; lean_object* v_a_37_; lean_object* v_a_38_; lean_object* v___x_39_; 
v_a_36_ = lean_ctor_get(v_t_34_, 0);
lean_inc(v_a_36_);
v_a_37_ = lean_ctor_get(v_t_34_, 1);
lean_inc(v_a_37_);
v_a_38_ = lean_ctor_get(v_t_34_, 2);
lean_inc(v_a_38_);
lean_dec_ref_known(v_t_34_, 3);
v___x_39_ = lean_apply_3(v_k_35_, v_a_36_, v_a_37_, v_a_38_);
return v___x_39_;
}
default: 
{
lean_object* v_a_40_; lean_object* v_a_41_; lean_object* v___x_42_; 
v_a_40_ = lean_ctor_get(v_t_34_, 0);
lean_inc(v_a_40_);
v_a_41_ = lean_ctor_get(v_t_34_, 1);
lean_inc(v_a_41_);
lean_dec(v_t_34_);
v___x_42_ = lean_apply_2(v_k_35_, v_a_40_, v_a_41_);
return v___x_42_;
}
}
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ctorElim(lean_object* v_L_43_, lean_object* v_motive_44_, lean_object* v_ctorIdx_45_, lean_object* v_t_46_, lean_object* v_h_47_, lean_object* v_k_48_){
_start:
{
lean_object* v___x_49_; 
v___x_49_ = l_World3_Cmd_ctorElim___redArg(v_t_46_, v_k_48_);
return v___x_49_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ctorElim___boxed(lean_object* v_L_50_, lean_object* v_motive_51_, lean_object* v_ctorIdx_52_, lean_object* v_t_53_, lean_object* v_h_54_, lean_object* v_k_55_){
_start:
{
lean_object* v_res_56_; 
v_res_56_ = l_World3_Cmd_ctorElim(v_L_50_, v_motive_51_, v_ctorIdx_52_, v_t_53_, v_h_54_, v_k_55_);
lean_dec(v_ctorIdx_52_);
lean_dec_ref(v_L_50_);
return v_res_56_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_skip_elim___redArg(lean_object* v_t_57_, lean_object* v_skip_58_){
_start:
{
lean_object* v___x_59_; 
v___x_59_ = l_World3_Cmd_ctorElim___redArg(v_t_57_, v_skip_58_);
return v___x_59_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_skip_elim(lean_object* v_L_60_, lean_object* v_motive_61_, lean_object* v_t_62_, lean_object* v_h_63_, lean_object* v_skip_64_){
_start:
{
lean_object* v___x_65_; 
v___x_65_ = l_World3_Cmd_ctorElim___redArg(v_t_62_, v_skip_64_);
return v___x_65_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_skip_elim___boxed(lean_object* v_L_66_, lean_object* v_motive_67_, lean_object* v_t_68_, lean_object* v_h_69_, lean_object* v_skip_70_){
_start:
{
lean_object* v_res_71_; 
v_res_71_ = l_World3_Cmd_skip_elim(v_L_66_, v_motive_67_, v_t_68_, v_h_69_, v_skip_70_);
lean_dec_ref(v_L_66_);
return v_res_71_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_assign_elim___redArg(lean_object* v_t_72_, lean_object* v_assign_73_){
_start:
{
lean_object* v___x_74_; 
v___x_74_ = l_World3_Cmd_ctorElim___redArg(v_t_72_, v_assign_73_);
return v___x_74_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_assign_elim(lean_object* v_L_75_, lean_object* v_motive_76_, lean_object* v_t_77_, lean_object* v_h_78_, lean_object* v_assign_79_){
_start:
{
lean_object* v___x_80_; 
v___x_80_ = l_World3_Cmd_ctorElim___redArg(v_t_77_, v_assign_79_);
return v___x_80_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_assign_elim___boxed(lean_object* v_L_81_, lean_object* v_motive_82_, lean_object* v_t_83_, lean_object* v_h_84_, lean_object* v_assign_85_){
_start:
{
lean_object* v_res_86_; 
v_res_86_ = l_World3_Cmd_assign_elim(v_L_81_, v_motive_82_, v_t_83_, v_h_84_, v_assign_85_);
lean_dec_ref(v_L_81_);
return v_res_86_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_store_elim___redArg(lean_object* v_t_87_, lean_object* v_store_88_){
_start:
{
lean_object* v___x_89_; 
v___x_89_ = l_World3_Cmd_ctorElim___redArg(v_t_87_, v_store_88_);
return v___x_89_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_store_elim(lean_object* v_L_90_, lean_object* v_motive_91_, lean_object* v_t_92_, lean_object* v_h_93_, lean_object* v_store_94_){
_start:
{
lean_object* v___x_95_; 
v___x_95_ = l_World3_Cmd_ctorElim___redArg(v_t_92_, v_store_94_);
return v___x_95_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_store_elim___boxed(lean_object* v_L_96_, lean_object* v_motive_97_, lean_object* v_t_98_, lean_object* v_h_99_, lean_object* v_store_100_){
_start:
{
lean_object* v_res_101_; 
v_res_101_ = l_World3_Cmd_store_elim(v_L_96_, v_motive_97_, v_t_98_, v_h_99_, v_store_100_);
lean_dec_ref(v_L_96_);
return v_res_101_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_seq_elim___redArg(lean_object* v_t_102_, lean_object* v_seq_103_){
_start:
{
lean_object* v___x_104_; 
v___x_104_ = l_World3_Cmd_ctorElim___redArg(v_t_102_, v_seq_103_);
return v___x_104_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_seq_elim(lean_object* v_L_105_, lean_object* v_motive_106_, lean_object* v_t_107_, lean_object* v_h_108_, lean_object* v_seq_109_){
_start:
{
lean_object* v___x_110_; 
v___x_110_ = l_World3_Cmd_ctorElim___redArg(v_t_107_, v_seq_109_);
return v___x_110_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_seq_elim___boxed(lean_object* v_L_111_, lean_object* v_motive_112_, lean_object* v_t_113_, lean_object* v_h_114_, lean_object* v_seq_115_){
_start:
{
lean_object* v_res_116_; 
v_res_116_ = l_World3_Cmd_seq_elim(v_L_111_, v_motive_112_, v_t_113_, v_h_114_, v_seq_115_);
lean_dec_ref(v_L_111_);
return v_res_116_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_par_elim___redArg(lean_object* v_t_117_, lean_object* v_par_118_){
_start:
{
lean_object* v___x_119_; 
v___x_119_ = l_World3_Cmd_ctorElim___redArg(v_t_117_, v_par_118_);
return v___x_119_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_par_elim(lean_object* v_L_120_, lean_object* v_motive_121_, lean_object* v_t_122_, lean_object* v_h_123_, lean_object* v_par_124_){
_start:
{
lean_object* v___x_125_; 
v___x_125_ = l_World3_Cmd_ctorElim___redArg(v_t_122_, v_par_124_);
return v___x_125_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_par_elim___boxed(lean_object* v_L_126_, lean_object* v_motive_127_, lean_object* v_t_128_, lean_object* v_h_129_, lean_object* v_par_130_){
_start:
{
lean_object* v_res_131_; 
v_res_131_ = l_World3_Cmd_par_elim(v_L_126_, v_motive_127_, v_t_128_, v_h_129_, v_par_130_);
lean_dec_ref(v_L_126_);
return v_res_131_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ite_elim___redArg(lean_object* v_t_132_, lean_object* v_ite_133_){
_start:
{
lean_object* v___x_134_; 
v___x_134_ = l_World3_Cmd_ctorElim___redArg(v_t_132_, v_ite_133_);
return v___x_134_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ite_elim(lean_object* v_L_135_, lean_object* v_motive_136_, lean_object* v_t_137_, lean_object* v_h_138_, lean_object* v_ite_139_){
_start:
{
lean_object* v___x_140_; 
v___x_140_ = l_World3_Cmd_ctorElim___redArg(v_t_137_, v_ite_139_);
return v___x_140_;
}
}
LEAN_EXPORT lean_object* l_World3_Cmd_ite_elim___boxed(lean_object* v_L_141_, lean_object* v_motive_142_, lean_object* v_t_143_, lean_object* v_h_144_, lean_object* v_ite_145_){
_start:
{
lean_object* v_res_146_; 
v_res_146_ = l_World3_Cmd_ite_elim(v_L_141_, v_motive_142_, v_t_143_, v_h_144_, v_ite_145_);
lean_dec_ref(v_L_141_);
return v_res_146_;
}
}
LEAN_EXPORT lean_object* l_World3_wr___redArg(lean_object* v_x_147_){
_start:
{
lean_object* v_p_149_; lean_object* v_q_150_; 
switch(lean_obj_tag(v_x_147_))
{
case 0:
{
lean_object* v___x_154_; 
v___x_154_ = lean_box(0);
return v___x_154_;
}
case 1:
{
lean_object* v_a_155_; lean_object* v___x_157_; uint8_t v_isShared_158_; uint8_t v_isSharedCheck_163_; 
v_a_155_ = lean_ctor_get(v_x_147_, 0);
v_isSharedCheck_163_ = !lean_is_exclusive(v_x_147_);
if (v_isSharedCheck_163_ == 0)
{
lean_object* v_unused_164_; 
v_unused_164_ = lean_ctor_get(v_x_147_, 1);
lean_dec(v_unused_164_);
v___x_157_ = v_x_147_;
v_isShared_158_ = v_isSharedCheck_163_;
goto v_resetjp_156_;
}
else
{
lean_inc(v_a_155_);
lean_dec(v_x_147_);
v___x_157_ = lean_box(0);
v_isShared_158_ = v_isSharedCheck_163_;
goto v_resetjp_156_;
}
v_resetjp_156_:
{
lean_object* v___x_159_; lean_object* v___x_161_; 
v___x_159_ = lean_box(0);
if (v_isShared_158_ == 0)
{
lean_ctor_set(v___x_157_, 1, v___x_159_);
v___x_161_ = v___x_157_;
goto v_reusejp_160_;
}
else
{
lean_object* v_reuseFailAlloc_162_; 
v_reuseFailAlloc_162_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_162_, 0, v_a_155_);
lean_ctor_set(v_reuseFailAlloc_162_, 1, v___x_159_);
v___x_161_ = v_reuseFailAlloc_162_;
goto v_reusejp_160_;
}
v_reusejp_160_:
{
return v___x_161_;
}
}
}
case 2:
{
lean_object* v_a_165_; lean_object* v___x_167_; uint8_t v_isShared_168_; uint8_t v_isSharedCheck_173_; 
v_a_165_ = lean_ctor_get(v_x_147_, 0);
v_isSharedCheck_173_ = !lean_is_exclusive(v_x_147_);
if (v_isSharedCheck_173_ == 0)
{
lean_object* v_unused_174_; 
v_unused_174_ = lean_ctor_get(v_x_147_, 1);
lean_dec(v_unused_174_);
v___x_167_ = v_x_147_;
v_isShared_168_ = v_isSharedCheck_173_;
goto v_resetjp_166_;
}
else
{
lean_inc(v_a_165_);
lean_dec(v_x_147_);
v___x_167_ = lean_box(0);
v_isShared_168_ = v_isSharedCheck_173_;
goto v_resetjp_166_;
}
v_resetjp_166_:
{
lean_object* v___x_169_; lean_object* v___x_171_; 
v___x_169_ = lean_box(0);
if (v_isShared_168_ == 0)
{
lean_ctor_set_tag(v___x_167_, 1);
lean_ctor_set(v___x_167_, 1, v___x_169_);
v___x_171_ = v___x_167_;
goto v_reusejp_170_;
}
else
{
lean_object* v_reuseFailAlloc_172_; 
v_reuseFailAlloc_172_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_172_, 0, v_a_165_);
lean_ctor_set(v_reuseFailAlloc_172_, 1, v___x_169_);
v___x_171_ = v_reuseFailAlloc_172_;
goto v_reusejp_170_;
}
v_reusejp_170_:
{
return v___x_171_;
}
}
}
case 5:
{
lean_object* v_a_175_; lean_object* v_a_176_; lean_object* v___x_177_; lean_object* v___x_178_; lean_object* v___x_179_; 
v_a_175_ = lean_ctor_get(v_x_147_, 1);
lean_inc(v_a_175_);
v_a_176_ = lean_ctor_get(v_x_147_, 2);
lean_inc(v_a_176_);
lean_dec_ref_known(v_x_147_, 3);
v___x_177_ = l_World3_wr___redArg(v_a_175_);
v___x_178_ = l_World3_wr___redArg(v_a_176_);
v___x_179_ = l_List_appendTR___redArg(v___x_177_, v___x_178_);
return v___x_179_;
}
default: 
{
lean_object* v_a_180_; lean_object* v_a_181_; 
v_a_180_ = lean_ctor_get(v_x_147_, 0);
lean_inc(v_a_180_);
v_a_181_ = lean_ctor_get(v_x_147_, 1);
lean_inc(v_a_181_);
lean_dec(v_x_147_);
v_p_149_ = v_a_180_;
v_q_150_ = v_a_181_;
goto v___jp_148_;
}
}
v___jp_148_:
{
lean_object* v___x_151_; lean_object* v___x_152_; lean_object* v___x_153_; 
v___x_151_ = l_World3_wr___redArg(v_p_149_);
v___x_152_ = l_World3_wr___redArg(v_q_150_);
v___x_153_ = l_List_appendTR___redArg(v___x_151_, v___x_152_);
return v___x_153_;
}
}
}
LEAN_EXPORT lean_object* l_World3_wr(lean_object* v_L_182_, lean_object* v_x_183_){
_start:
{
lean_object* v___x_184_; 
v___x_184_ = l_World3_wr___redArg(v_x_183_);
return v___x_184_;
}
}
LEAN_EXPORT lean_object* l_World3_wr___boxed(lean_object* v_L_185_, lean_object* v_x_186_){
_start:
{
lean_object* v_res_187_; 
v_res_187_ = l_World3_wr(v_L_185_, v_x_186_);
lean_dec_ref(v_L_185_);
return v_res_187_;
}
}
LEAN_EXPORT lean_object* l_World3_rd(lean_object* v_L_188_, lean_object* v_x_189_){
_start:
{
lean_object* v_p_191_; lean_object* v_q_192_; 
switch(lean_obj_tag(v_x_189_))
{
case 1:
{
lean_object* v_a_196_; lean_object* v_rdE_197_; lean_object* v___x_198_; 
v_a_196_ = lean_ctor_get(v_x_189_, 1);
lean_inc(v_a_196_);
lean_dec_ref_known(v_x_189_, 2);
v_rdE_197_ = lean_ctor_get(v_L_188_, 1);
lean_inc_ref(v_rdE_197_);
lean_dec_ref(v_L_188_);
v___x_198_ = lean_apply_1(v_rdE_197_, v_a_196_);
return v___x_198_;
}
case 3:
{
lean_object* v_a_199_; lean_object* v_a_200_; 
v_a_199_ = lean_ctor_get(v_x_189_, 0);
lean_inc(v_a_199_);
v_a_200_ = lean_ctor_get(v_x_189_, 1);
lean_inc(v_a_200_);
lean_dec_ref_known(v_x_189_, 2);
v_p_191_ = v_a_199_;
v_q_192_ = v_a_200_;
goto v___jp_190_;
}
case 4:
{
lean_object* v_a_201_; lean_object* v_a_202_; 
v_a_201_ = lean_ctor_get(v_x_189_, 0);
lean_inc(v_a_201_);
v_a_202_ = lean_ctor_get(v_x_189_, 1);
lean_inc(v_a_202_);
lean_dec_ref_known(v_x_189_, 2);
v_p_191_ = v_a_201_;
v_q_192_ = v_a_202_;
goto v___jp_190_;
}
case 5:
{
lean_object* v_a_203_; lean_object* v_a_204_; lean_object* v_a_205_; lean_object* v_rdE_206_; lean_object* v___x_207_; lean_object* v___x_208_; lean_object* v___x_209_; lean_object* v___x_210_; lean_object* v___x_211_; 
v_a_203_ = lean_ctor_get(v_x_189_, 0);
lean_inc(v_a_203_);
v_a_204_ = lean_ctor_get(v_x_189_, 1);
lean_inc(v_a_204_);
v_a_205_ = lean_ctor_get(v_x_189_, 2);
lean_inc(v_a_205_);
lean_dec_ref_known(v_x_189_, 3);
v_rdE_206_ = lean_ctor_get(v_L_188_, 1);
lean_inc_ref(v_rdE_206_);
v___x_207_ = lean_apply_1(v_rdE_206_, v_a_203_);
lean_inc_ref(v_L_188_);
v___x_208_ = l_World3_rd(v_L_188_, v_a_204_);
v___x_209_ = l_World3_rd(v_L_188_, v_a_205_);
v___x_210_ = l_List_appendTR___redArg(v___x_208_, v___x_209_);
v___x_211_ = l_List_appendTR___redArg(v___x_207_, v___x_210_);
return v___x_211_;
}
default: 
{
lean_object* v___x_212_; 
lean_dec(v_x_189_);
lean_dec_ref(v_L_188_);
v___x_212_ = lean_box(0);
return v___x_212_;
}
}
v___jp_190_:
{
lean_object* v___x_193_; lean_object* v___x_194_; lean_object* v___x_195_; 
lean_inc_ref(v_L_188_);
v___x_193_ = l_World3_rd(v_L_188_, v_p_191_);
v___x_194_ = l_World3_rd(v_L_188_, v_q_192_);
v___x_195_ = l_List_appendTR___redArg(v___x_193_, v___x_194_);
return v___x_195_;
}
}
}
LEAN_EXPORT lean_object* l_World3_den(lean_object* v_L_213_, lean_object* v_x_214_, lean_object* v_x_215_, lean_object* v_a_216_){
_start:
{
lean_object* v_p_218_; lean_object* v_q_219_; lean_object* v_s_220_; lean_object* v___y_221_; 
switch(lean_obj_tag(v_x_214_))
{
case 0:
{
lean_object* v___x_224_; 
lean_dec_ref(v_L_213_);
v___x_224_ = lean_apply_1(v_x_215_, v_a_216_);
return v___x_224_;
}
case 1:
{
lean_object* v_a_225_; lean_object* v_a_226_; lean_object* v_ev_227_; lean_object* v___x_228_; lean_object* v___x_229_; 
v_a_225_ = lean_ctor_get(v_x_214_, 0);
lean_inc(v_a_225_);
v_a_226_ = lean_ctor_get(v_x_214_, 1);
lean_inc(v_a_226_);
lean_dec_ref_known(v_x_214_, 2);
v_ev_227_ = lean_ctor_get(v_L_213_, 0);
lean_inc(v_ev_227_);
lean_dec_ref(v_L_213_);
lean_inc(v_x_215_);
v___x_228_ = lean_apply_2(v_ev_227_, v_a_226_, v_x_215_);
v___x_229_ = l_World3_upd___redArg(v_x_215_, v_a_225_, v___x_228_, v_a_216_);
lean_dec(v___x_228_);
lean_dec(v_a_225_);
return v___x_229_;
}
case 2:
{
lean_object* v_a_230_; lean_object* v_a_231_; lean_object* v___x_232_; 
lean_dec_ref(v_L_213_);
v_a_230_ = lean_ctor_get(v_x_214_, 0);
lean_inc(v_a_230_);
v_a_231_ = lean_ctor_get(v_x_214_, 1);
lean_inc(v_a_231_);
lean_dec_ref_known(v_x_214_, 2);
v___x_232_ = l_World3_upd___redArg(v_x_215_, v_a_230_, v_a_231_, v_a_216_);
lean_dec(v_a_231_);
lean_dec(v_a_230_);
return v___x_232_;
}
case 5:
{
lean_object* v_a_233_; lean_object* v_a_234_; lean_object* v_a_235_; lean_object* v_ev_236_; lean_object* v_isZero_237_; lean_object* v___x_238_; lean_object* v___x_239_; uint8_t v___x_240_; 
v_a_233_ = lean_ctor_get(v_x_214_, 0);
lean_inc(v_a_233_);
v_a_234_ = lean_ctor_get(v_x_214_, 1);
lean_inc(v_a_234_);
v_a_235_ = lean_ctor_get(v_x_214_, 2);
lean_inc(v_a_235_);
lean_dec_ref_known(v_x_214_, 3);
v_ev_236_ = lean_ctor_get(v_L_213_, 0);
v_isZero_237_ = lean_ctor_get(v_L_213_, 2);
lean_inc(v_ev_236_);
lean_inc(v_x_215_);
v___x_238_ = lean_apply_2(v_ev_236_, v_a_233_, v_x_215_);
lean_inc_ref(v_isZero_237_);
v___x_239_ = lean_apply_1(v_isZero_237_, v___x_238_);
v___x_240_ = lean_unbox(v___x_239_);
if (v___x_240_ == 0)
{
lean_dec(v_a_235_);
v_x_214_ = v_a_234_;
goto _start;
}
else
{
lean_dec(v_a_234_);
v_x_214_ = v_a_235_;
goto _start;
}
}
default: 
{
lean_object* v_a_243_; lean_object* v_a_244_; 
v_a_243_ = lean_ctor_get(v_x_214_, 0);
lean_inc(v_a_243_);
v_a_244_ = lean_ctor_get(v_x_214_, 1);
lean_inc(v_a_244_);
lean_dec(v_x_214_);
v_p_218_ = v_a_243_;
v_q_219_ = v_a_244_;
v_s_220_ = v_x_215_;
v___y_221_ = v_a_216_;
goto v___jp_217_;
}
}
v___jp_217_:
{
lean_object* v___x_222_; 
lean_inc_ref(v_L_213_);
v___x_222_ = lean_alloc_closure((void*)(l_World3_den), 4, 3);
lean_closure_set(v___x_222_, 0, v_L_213_);
lean_closure_set(v___x_222_, 1, v_p_218_);
lean_closure_set(v___x_222_, 2, v_s_220_);
v_x_214_ = v_q_219_;
v_x_215_ = v___x_222_;
v_a_216_ = v___y_221_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* l_World3_size___redArg(lean_object* v_x_245_){
_start:
{
lean_object* v_p_247_; lean_object* v_q_248_; 
switch(lean_obj_tag(v_x_245_))
{
case 0:
{
lean_object* v___x_254_; 
v___x_254_ = lean_unsigned_to_nat(0u);
return v___x_254_;
}
case 1:
{
lean_object* v___x_255_; 
v___x_255_ = lean_unsigned_to_nat(2u);
return v___x_255_;
}
case 2:
{
lean_object* v___x_256_; 
v___x_256_ = lean_unsigned_to_nat(1u);
return v___x_256_;
}
case 5:
{
lean_object* v_a_257_; lean_object* v_a_258_; lean_object* v___x_259_; lean_object* v___x_260_; lean_object* v___x_261_; lean_object* v___x_262_; lean_object* v___x_263_; 
v_a_257_ = lean_ctor_get(v_x_245_, 1);
v_a_258_ = lean_ctor_get(v_x_245_, 2);
v___x_259_ = l_World3_size___redArg(v_a_257_);
v___x_260_ = l_World3_size___redArg(v_a_258_);
v___x_261_ = lean_nat_add(v___x_259_, v___x_260_);
lean_dec(v___x_260_);
lean_dec(v___x_259_);
v___x_262_ = lean_unsigned_to_nat(1u);
v___x_263_ = lean_nat_add(v___x_261_, v___x_262_);
lean_dec(v___x_261_);
return v___x_263_;
}
default: 
{
lean_object* v_a_264_; lean_object* v_a_265_; 
v_a_264_ = lean_ctor_get(v_x_245_, 0);
v_a_265_ = lean_ctor_get(v_x_245_, 1);
v_p_247_ = v_a_264_;
v_q_248_ = v_a_265_;
goto v___jp_246_;
}
}
v___jp_246_:
{
lean_object* v___x_249_; lean_object* v___x_250_; lean_object* v___x_251_; lean_object* v___x_252_; lean_object* v___x_253_; 
v___x_249_ = l_World3_size___redArg(v_p_247_);
v___x_250_ = l_World3_size___redArg(v_q_248_);
v___x_251_ = lean_nat_add(v___x_249_, v___x_250_);
lean_dec(v___x_250_);
lean_dec(v___x_249_);
v___x_252_ = lean_unsigned_to_nat(1u);
v___x_253_ = lean_nat_add(v___x_251_, v___x_252_);
lean_dec(v___x_251_);
return v___x_253_;
}
}
}
LEAN_EXPORT lean_object* l_World3_size___redArg___boxed(lean_object* v_x_266_){
_start:
{
lean_object* v_res_267_; 
v_res_267_ = l_World3_size___redArg(v_x_266_);
lean_dec(v_x_266_);
return v_res_267_;
}
}
LEAN_EXPORT lean_object* l_World3_size(lean_object* v_L_268_, lean_object* v_x_269_){
_start:
{
lean_object* v___x_270_; 
v___x_270_ = l_World3_size___redArg(v_x_269_);
return v___x_270_;
}
}
LEAN_EXPORT lean_object* l_World3_size___boxed(lean_object* v_L_271_, lean_object* v_x_272_){
_start:
{
lean_object* v_res_273_; 
v_res_273_ = l_World3_size(v_L_271_, v_x_272_);
lean_dec(v_x_272_);
lean_dec_ref(v_L_271_);
return v_res_273_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_World3(uint8_t builtin) {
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
