// Lean compiler output
// Module: DPlanFast
// Imports: public import Init public meta import Init public import DPlan3 public import DPlanIdx public import Std.Data.HashSet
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
uint8_t l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(lean_object*, lean_object*);
lean_object* lean_mk_array(lean_object*, lean_object*);
lean_object* l_DPlan3_PlanD_rdD___redArg(lean_object*, lean_object*);
lean_object* l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(lean_object*, lean_object*);
lean_object* l_DPlan3_PlanD_wrD___redArg(lean_object*);
uint8_t l_Obj3_validD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t l_DPlan3_splitSeqFastD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t l_DPlan3_wishBeq___redArg(lean_object*, lean_object*, lean_object*);
uint8_t l_DPlan3_splitIteFastD___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepFastB_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepFastB_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepFastB_spec__1(lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepFastB_spec__1___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t l_DPlan3_PlanD_indepFastB___redArg___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_PlanD_indepFastB___redArg___closed__0;
static lean_once_cell_t l_DPlan3_PlanD_indepFastB___redArg___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_DPlan3_PlanD_indepFastB___redArg___closed__1;
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepFastB___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepFastB___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepFastB(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepFastB___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okFastD___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okFastD___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okFastD(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okFastD___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepFastB_spec__0(lean_object* v___x_1_, lean_object* v___x_2_, lean_object* v_x_3_){
_start:
{
if (lean_obj_tag(v_x_3_) == 0)
{
uint8_t v___x_4_; 
v___x_4_ = 1;
return v___x_4_;
}
else
{
lean_object* v_head_5_; lean_object* v_tail_6_; uint8_t v___x_7_; 
v_head_5_ = lean_ctor_get(v_x_3_, 0);
v_tail_6_ = lean_ctor_get(v_x_3_, 1);
v___x_7_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(v___x_1_, v_head_5_);
if (v___x_7_ == 0)
{
uint8_t v___x_8_; 
v___x_8_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(v___x_2_, v_head_5_);
if (v___x_8_ == 0)
{
v_x_3_ = v_tail_6_;
goto _start;
}
else
{
return v___x_7_;
}
}
else
{
uint8_t v___x_10_; 
v___x_10_ = 0;
return v___x_10_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepFastB_spec__0___boxed(lean_object* v___x_11_, lean_object* v___x_12_, lean_object* v_x_13_){
_start:
{
uint8_t v_res_14_; lean_object* v_r_15_; 
v_res_14_ = l_List_all___at___00DPlan3_PlanD_indepFastB_spec__0(v___x_11_, v___x_12_, v_x_13_);
lean_dec(v_x_13_);
lean_dec_ref(v___x_12_);
lean_dec_ref(v___x_11_);
v_r_15_ = lean_box(v_res_14_);
return v_r_15_;
}
}
LEAN_EXPORT uint8_t l_List_all___at___00DPlan3_PlanD_indepFastB_spec__1(lean_object* v___x_16_, uint8_t v___x_17_, lean_object* v_x_18_){
_start:
{
if (lean_obj_tag(v_x_18_) == 0)
{
uint8_t v___x_19_; 
v___x_19_ = 1;
return v___x_19_;
}
else
{
lean_object* v_head_20_; lean_object* v_tail_21_; uint8_t v___x_22_; 
v_head_20_ = lean_ctor_get(v_x_18_, 0);
v_tail_21_ = lean_ctor_get(v_x_18_, 1);
v___x_22_ = l_Std_DHashMap_Internal_Raw_u2080_contains___at___00DPlan3_stableFast_spec__0___redArg(v___x_16_, v_head_20_);
if (v___x_22_ == 0)
{
if (v___x_17_ == 0)
{
return v___x_17_;
}
else
{
v_x_18_ = v_tail_21_;
goto _start;
}
}
else
{
uint8_t v___x_24_; 
v___x_24_ = 0;
return v___x_24_;
}
}
}
}
LEAN_EXPORT lean_object* l_List_all___at___00DPlan3_PlanD_indepFastB_spec__1___boxed(lean_object* v___x_25_, lean_object* v___x_26_, lean_object* v_x_27_){
_start:
{
uint8_t v___x_235__boxed_28_; uint8_t v_res_29_; lean_object* v_r_30_; 
v___x_235__boxed_28_ = lean_unbox(v___x_26_);
v_res_29_ = l_List_all___at___00DPlan3_PlanD_indepFastB_spec__1(v___x_25_, v___x_235__boxed_28_, v_x_27_);
lean_dec(v_x_27_);
lean_dec_ref(v___x_25_);
v_r_30_ = lean_box(v_res_29_);
return v_r_30_;
}
}
static lean_object* _init_l_DPlan3_PlanD_indepFastB___redArg___closed__0(void){
_start:
{
lean_object* v___x_31_; lean_object* v___x_32_; lean_object* v___x_33_; 
v___x_31_ = lean_box(0);
v___x_32_ = lean_unsigned_to_nat(16u);
v___x_33_ = lean_mk_array(v___x_32_, v___x_31_);
return v___x_33_;
}
}
static lean_object* _init_l_DPlan3_PlanD_indepFastB___redArg___closed__1(void){
_start:
{
lean_object* v___x_34_; lean_object* v___x_35_; lean_object* v___x_36_; 
v___x_34_ = lean_obj_once(&l_DPlan3_PlanD_indepFastB___redArg___closed__0, &l_DPlan3_PlanD_indepFastB___redArg___closed__0_once, _init_l_DPlan3_PlanD_indepFastB___redArg___closed__0);
v___x_35_ = lean_unsigned_to_nat(0u);
v___x_36_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_36_, 0, v___x_35_);
lean_ctor_set(v___x_36_, 1, v___x_34_);
return v___x_36_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepFastB___redArg(lean_object* v_K_37_, lean_object* v_p_38_, lean_object* v_q_39_){
_start:
{
lean_object* v___x_40_; lean_object* v___x_41_; lean_object* v___x_42_; lean_object* v___x_43_; lean_object* v___x_44_; lean_object* v___x_45_; lean_object* v___x_46_; uint8_t v___x_47_; 
lean_inc_ref(v_q_39_);
lean_inc_ref(v_K_37_);
v___x_40_ = l_DPlan3_PlanD_rdD___redArg(v_K_37_, v_q_39_);
v___x_41_ = lean_obj_once(&l_DPlan3_PlanD_indepFastB___redArg___closed__1, &l_DPlan3_PlanD_indepFastB___redArg___closed__1_once, _init_l_DPlan3_PlanD_indepFastB___redArg___closed__1);
v___x_42_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(v___x_40_, v___x_41_);
lean_dec(v___x_40_);
v___x_43_ = l_DPlan3_PlanD_wrD___redArg(v_q_39_);
v___x_44_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(v___x_43_, v___x_41_);
lean_inc_ref(v_p_38_);
v___x_45_ = l_DPlan3_PlanD_rdD___redArg(v_K_37_, v_p_38_);
v___x_46_ = l_DPlan3_PlanD_wrD___redArg(v_p_38_);
v___x_47_ = l_List_all___at___00DPlan3_PlanD_indepFastB_spec__0(v___x_42_, v___x_44_, v___x_46_);
lean_dec(v___x_46_);
lean_dec_ref(v___x_44_);
lean_dec_ref(v___x_42_);
if (v___x_47_ == 0)
{
lean_dec(v___x_45_);
lean_dec(v___x_43_);
return v___x_47_;
}
else
{
lean_object* v___x_48_; uint8_t v___x_49_; 
v___x_48_ = l_List_forIn_x27_loop___at___00Std_DHashMap_Internal_Raw_u2080_Const_insertManyIfNewUnit___at___00DPlan3_mkFrames_spec__0_spec__1___redArg(v___x_45_, v___x_41_);
lean_dec(v___x_45_);
v___x_49_ = l_List_all___at___00DPlan3_PlanD_indepFastB_spec__1(v___x_48_, v___x_47_, v___x_43_);
lean_dec(v___x_43_);
lean_dec_ref(v___x_48_);
return v___x_49_;
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepFastB___redArg___boxed(lean_object* v_K_50_, lean_object* v_p_51_, lean_object* v_q_52_){
_start:
{
uint8_t v_res_53_; lean_object* v_r_54_; 
v_res_53_ = l_DPlan3_PlanD_indepFastB___redArg(v_K_50_, v_p_51_, v_q_52_);
v_r_54_ = lean_box(v_res_53_);
return v_r_54_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_indepFastB(lean_object* v_Op_55_, lean_object* v_V_56_, lean_object* v_K_57_, lean_object* v_p_58_, lean_object* v_q_59_){
_start:
{
uint8_t v___x_60_; 
v___x_60_ = l_DPlan3_PlanD_indepFastB___redArg(v_K_57_, v_p_58_, v_q_59_);
return v___x_60_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_indepFastB___boxed(lean_object* v_Op_61_, lean_object* v_V_62_, lean_object* v_K_63_, lean_object* v_p_64_, lean_object* v_q_65_){
_start:
{
uint8_t v_res_66_; lean_object* v_r_67_; 
v_res_66_ = l_DPlan3_PlanD_indepFastB(v_Op_61_, v_V_62_, v_K_63_, v_p_64_, v_q_65_);
v_r_67_ = lean_box(v_res_66_);
return v_r_67_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okFastD___redArg(lean_object* v_inst_68_, lean_object* v_K_69_, lean_object* v_x_70_){
_start:
{
switch(lean_obj_tag(v_x_70_))
{
case 0:
{
uint8_t v___x_71_; 
lean_dec_ref_known(v_x_70_, 3);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
v___x_71_ = 1;
return v___x_71_;
}
case 1:
{
lean_object* v_a_72_; lean_object* v_a_73_; lean_object* v_a_74_; uint8_t v___x_75_; 
v_a_72_ = lean_ctor_get(v_x_70_, 0);
lean_inc(v_a_72_);
v_a_73_ = lean_ctor_get(v_x_70_, 1);
lean_inc(v_a_73_);
v_a_74_ = lean_ctor_get(v_x_70_, 2);
lean_inc(v_a_74_);
lean_dec_ref_known(v_x_70_, 3);
v___x_75_ = l_Obj3_validD___redArg(v_inst_68_, v_K_69_, v_a_72_, v_a_73_, v_a_74_);
return v___x_75_;
}
case 2:
{
lean_object* v_a_76_; lean_object* v_a_77_; lean_object* v_a_78_; lean_object* v_a_79_; lean_object* v_a_80_; lean_object* v_a_81_; uint8_t v___y_83_; lean_object* v___y_88_; lean_object* v_a_92_; 
v_a_76_ = lean_ctor_get(v_x_70_, 0);
lean_inc(v_a_76_);
v_a_77_ = lean_ctor_get(v_x_70_, 1);
lean_inc(v_a_77_);
v_a_78_ = lean_ctor_get(v_x_70_, 2);
lean_inc(v_a_78_);
v_a_79_ = lean_ctor_get(v_x_70_, 3);
lean_inc_ref(v_a_79_);
v_a_80_ = lean_ctor_get(v_x_70_, 4);
lean_inc_ref(v_a_80_);
v_a_81_ = lean_ctor_get(v_x_70_, 5);
lean_inc(v_a_81_);
lean_dec_ref_known(v_x_70_, 6);
v_a_92_ = lean_ctor_get(v_a_79_, 0);
lean_inc(v_a_92_);
v___y_88_ = v_a_92_;
goto v___jp_87_;
v___jp_82_:
{
if (v___y_83_ == 0)
{
lean_dec(v_a_81_);
lean_dec_ref(v_a_80_);
lean_dec_ref(v_a_79_);
lean_dec(v_a_78_);
lean_dec(v_a_77_);
lean_dec(v_a_76_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___y_83_;
}
else
{
uint8_t v___x_84_; 
lean_inc_ref(v_K_69_);
lean_inc_ref(v_inst_68_);
v___x_84_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_68_, v_K_69_, v_a_79_);
if (v___x_84_ == 0)
{
lean_dec(v_a_81_);
lean_dec_ref(v_a_80_);
lean_dec(v_a_78_);
lean_dec(v_a_77_);
lean_dec(v_a_76_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_84_;
}
else
{
uint8_t v___x_85_; 
lean_inc_ref(v_K_69_);
lean_inc_ref(v_inst_68_);
v___x_85_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_68_, v_K_69_, v_a_80_);
if (v___x_85_ == 0)
{
lean_dec(v_a_81_);
lean_dec(v_a_78_);
lean_dec(v_a_77_);
lean_dec(v_a_76_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_85_;
}
else
{
uint8_t v___x_86_; 
v___x_86_ = l_DPlan3_splitSeqFastD___redArg(v_inst_68_, v_K_69_, v_a_76_, v_a_77_, v_a_78_, v_a_81_);
return v___x_86_;
}
}
}
}
v___jp_87_:
{
uint8_t v___x_89_; 
lean_inc(v_a_77_);
lean_inc_ref(v_inst_68_);
v___x_89_ = l_DPlan3_wishBeq___redArg(v_inst_68_, v___y_88_, v_a_77_);
if (v___x_89_ == 0)
{
lean_dec(v_a_81_);
lean_dec_ref(v_a_80_);
lean_dec_ref(v_a_79_);
lean_dec(v_a_78_);
lean_dec(v_a_77_);
lean_dec(v_a_76_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_89_;
}
else
{
lean_object* v_a_90_; uint8_t v___x_91_; 
v_a_90_ = lean_ctor_get(v_a_80_, 0);
lean_inc(v_a_78_);
lean_inc(v_a_90_);
lean_inc_ref(v_inst_68_);
v___x_91_ = l_DPlan3_wishBeq___redArg(v_inst_68_, v_a_90_, v_a_78_);
v___y_83_ = v___x_91_;
goto v___jp_82_;
}
}
}
case 3:
{
lean_object* v_a_93_; lean_object* v_a_94_; lean_object* v_a_95_; lean_object* v_a_96_; lean_object* v_a_97_; lean_object* v_a_98_; uint8_t v___y_100_; lean_object* v___y_106_; lean_object* v_a_110_; 
v_a_93_ = lean_ctor_get(v_x_70_, 0);
lean_inc(v_a_93_);
v_a_94_ = lean_ctor_get(v_x_70_, 1);
lean_inc(v_a_94_);
v_a_95_ = lean_ctor_get(v_x_70_, 2);
lean_inc(v_a_95_);
v_a_96_ = lean_ctor_get(v_x_70_, 3);
lean_inc_ref(v_a_96_);
v_a_97_ = lean_ctor_get(v_x_70_, 4);
lean_inc_ref(v_a_97_);
v_a_98_ = lean_ctor_get(v_x_70_, 5);
lean_inc(v_a_98_);
lean_dec_ref_known(v_x_70_, 6);
v_a_110_ = lean_ctor_get(v_a_96_, 0);
lean_inc(v_a_110_);
v___y_106_ = v_a_110_;
goto v___jp_105_;
v___jp_99_:
{
if (v___y_100_ == 0)
{
lean_dec(v_a_98_);
lean_dec_ref(v_a_97_);
lean_dec_ref(v_a_96_);
lean_dec(v_a_95_);
lean_dec(v_a_94_);
lean_dec(v_a_93_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___y_100_;
}
else
{
uint8_t v___x_101_; 
lean_inc_ref(v_a_96_);
lean_inc_ref(v_K_69_);
lean_inc_ref(v_inst_68_);
v___x_101_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_68_, v_K_69_, v_a_96_);
if (v___x_101_ == 0)
{
lean_dec(v_a_98_);
lean_dec_ref(v_a_97_);
lean_dec_ref(v_a_96_);
lean_dec(v_a_95_);
lean_dec(v_a_94_);
lean_dec(v_a_93_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_101_;
}
else
{
uint8_t v___x_102_; 
lean_inc_ref(v_a_97_);
lean_inc_ref(v_K_69_);
lean_inc_ref(v_inst_68_);
v___x_102_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_68_, v_K_69_, v_a_97_);
if (v___x_102_ == 0)
{
lean_dec(v_a_98_);
lean_dec_ref(v_a_97_);
lean_dec_ref(v_a_96_);
lean_dec(v_a_95_);
lean_dec(v_a_94_);
lean_dec(v_a_93_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_102_;
}
else
{
uint8_t v___x_103_; 
lean_inc_ref(v_K_69_);
v___x_103_ = l_DPlan3_PlanD_indepFastB___redArg(v_K_69_, v_a_96_, v_a_97_);
if (v___x_103_ == 0)
{
lean_dec(v_a_98_);
lean_dec(v_a_95_);
lean_dec(v_a_94_);
lean_dec(v_a_93_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_103_;
}
else
{
uint8_t v___x_104_; 
v___x_104_ = l_DPlan3_splitSeqFastD___redArg(v_inst_68_, v_K_69_, v_a_93_, v_a_94_, v_a_95_, v_a_98_);
return v___x_104_;
}
}
}
}
}
v___jp_105_:
{
uint8_t v___x_107_; 
lean_inc(v_a_94_);
lean_inc_ref(v_inst_68_);
v___x_107_ = l_DPlan3_wishBeq___redArg(v_inst_68_, v___y_106_, v_a_94_);
if (v___x_107_ == 0)
{
lean_dec(v_a_98_);
lean_dec_ref(v_a_97_);
lean_dec_ref(v_a_96_);
lean_dec(v_a_95_);
lean_dec(v_a_94_);
lean_dec(v_a_93_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_107_;
}
else
{
lean_object* v_a_108_; uint8_t v___x_109_; 
v_a_108_ = lean_ctor_get(v_a_97_, 0);
lean_inc(v_a_95_);
lean_inc(v_a_108_);
lean_inc_ref(v_inst_68_);
v___x_109_ = l_DPlan3_wishBeq___redArg(v_inst_68_, v_a_108_, v_a_95_);
v___y_100_ = v___x_109_;
goto v___jp_99_;
}
}
}
default: 
{
lean_object* v_a_111_; lean_object* v_a_112_; lean_object* v_a_113_; lean_object* v_a_114_; lean_object* v_a_115_; lean_object* v_a_116_; lean_object* v_a_117_; uint8_t v___y_119_; lean_object* v___y_124_; lean_object* v_a_128_; 
v_a_111_ = lean_ctor_get(v_x_70_, 0);
lean_inc(v_a_111_);
v_a_112_ = lean_ctor_get(v_x_70_, 1);
lean_inc(v_a_112_);
v_a_113_ = lean_ctor_get(v_x_70_, 2);
lean_inc(v_a_113_);
v_a_114_ = lean_ctor_get(v_x_70_, 3);
lean_inc_ref(v_a_114_);
v_a_115_ = lean_ctor_get(v_x_70_, 4);
lean_inc_ref(v_a_115_);
v_a_116_ = lean_ctor_get(v_x_70_, 5);
lean_inc_ref(v_a_116_);
v_a_117_ = lean_ctor_get(v_x_70_, 6);
lean_inc(v_a_117_);
lean_dec_ref_known(v_x_70_, 7);
v_a_128_ = lean_ctor_get(v_a_115_, 0);
lean_inc(v_a_128_);
v___y_124_ = v_a_128_;
goto v___jp_123_;
v___jp_118_:
{
if (v___y_119_ == 0)
{
lean_dec(v_a_117_);
lean_dec_ref(v_a_116_);
lean_dec_ref(v_a_115_);
lean_dec_ref(v_a_114_);
lean_dec(v_a_113_);
lean_dec(v_a_112_);
lean_dec(v_a_111_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___y_119_;
}
else
{
uint8_t v___x_120_; 
lean_inc_ref(v_K_69_);
lean_inc_ref(v_inst_68_);
v___x_120_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_68_, v_K_69_, v_a_115_);
if (v___x_120_ == 0)
{
lean_dec(v_a_117_);
lean_dec_ref(v_a_116_);
lean_dec_ref(v_a_114_);
lean_dec(v_a_113_);
lean_dec(v_a_112_);
lean_dec(v_a_111_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_120_;
}
else
{
uint8_t v___x_121_; 
lean_inc_ref(v_K_69_);
lean_inc_ref(v_inst_68_);
v___x_121_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_68_, v_K_69_, v_a_116_);
if (v___x_121_ == 0)
{
lean_dec(v_a_117_);
lean_dec_ref(v_a_114_);
lean_dec(v_a_113_);
lean_dec(v_a_112_);
lean_dec(v_a_111_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_121_;
}
else
{
uint8_t v___x_122_; 
v___x_122_ = l_DPlan3_splitIteFastD___redArg(v_inst_68_, v_K_69_, v_a_111_, v_a_112_, v_a_113_, v_a_114_, v_a_117_);
return v___x_122_;
}
}
}
}
v___jp_123_:
{
uint8_t v___x_125_; 
lean_inc(v_a_112_);
lean_inc_ref(v_inst_68_);
v___x_125_ = l_DPlan3_wishBeq___redArg(v_inst_68_, v___y_124_, v_a_112_);
if (v___x_125_ == 0)
{
lean_dec(v_a_117_);
lean_dec_ref(v_a_116_);
lean_dec_ref(v_a_115_);
lean_dec_ref(v_a_114_);
lean_dec(v_a_113_);
lean_dec(v_a_112_);
lean_dec(v_a_111_);
lean_dec_ref(v_K_69_);
lean_dec_ref(v_inst_68_);
return v___x_125_;
}
else
{
lean_object* v_a_126_; uint8_t v___x_127_; 
v_a_126_ = lean_ctor_get(v_a_116_, 0);
lean_inc(v_a_113_);
lean_inc(v_a_126_);
lean_inc_ref(v_inst_68_);
v___x_127_ = l_DPlan3_wishBeq___redArg(v_inst_68_, v_a_126_, v_a_113_);
v___y_119_ = v___x_127_;
goto v___jp_118_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okFastD___redArg___boxed(lean_object* v_inst_129_, lean_object* v_K_130_, lean_object* v_x_131_){
_start:
{
uint8_t v_res_132_; lean_object* v_r_133_; 
v_res_132_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_129_, v_K_130_, v_x_131_);
v_r_133_ = lean_box(v_res_132_);
return v_r_133_;
}
}
LEAN_EXPORT uint8_t l_DPlan3_PlanD_okFastD(lean_object* v_Op_134_, lean_object* v_V_135_, lean_object* v_inst_136_, lean_object* v_K_137_, lean_object* v_x_138_){
_start:
{
uint8_t v___x_139_; 
v___x_139_ = l_DPlan3_PlanD_okFastD___redArg(v_inst_136_, v_K_137_, v_x_138_);
return v___x_139_;
}
}
LEAN_EXPORT lean_object* l_DPlan3_PlanD_okFastD___boxed(lean_object* v_Op_140_, lean_object* v_V_141_, lean_object* v_inst_142_, lean_object* v_K_143_, lean_object* v_x_144_){
_start:
{
uint8_t v_res_145_; lean_object* v_r_146_; 
v_res_145_ = l_DPlan3_PlanD_okFastD(v_Op_140_, v_V_141_, v_inst_142_, v_K_143_, v_x_144_);
v_r_146_ = lean_box(v_res_145_);
return v_r_146_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_DPlan3(uint8_t builtin);
lean_object* initialize_DPlanIdx(uint8_t builtin);
lean_object* initialize_Std_Data_HashSet(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_DPlanFast(uint8_t builtin) {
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
res = initialize_DPlanIdx(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Std_Data_HashSet(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
