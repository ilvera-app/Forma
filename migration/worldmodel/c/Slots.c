// Lean compiler output
// Module: Slots
// Imports: public import Init public meta import Init public import Intent2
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
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
lean_object* l_Intent2_cMax___boxed(lean_object*);
lean_object* l_Intent2_cPick___boxed(lean_object*);
LEAN_EXPORT uint8_t l_Slots_cEq(lean_object*);
LEAN_EXPORT lean_object* l_Slots_cEq___boxed(lean_object*);
LEAN_EXPORT uint8_t l_Slots_cGe(lean_object*);
LEAN_EXPORT lean_object* l_Slots_cGe___boxed(lean_object*);
static lean_once_cell_t l_Slots_D2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_D2___closed__0;
static lean_once_cell_t l_Slots_D2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_D2___closed__1;
static lean_once_cell_t l_Slots_D2___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_D2___closed__2;
static lean_once_cell_t l_Slots_D2___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_D2___closed__3;
LEAN_EXPORT lean_object* l_Slots_D2(uint8_t);
LEAN_EXPORT lean_object* l_Slots_D2___boxed(lean_object*);
LEAN_EXPORT uint8_t l_Slots_ts2(uint8_t, lean_object*);
LEAN_EXPORT lean_object* l_Slots_ts2___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_Slots_s4(lean_object*);
LEAN_EXPORT lean_object* l_Slots_s4___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Slots_eA(lean_object*);
LEAN_EXPORT lean_object* l_Slots_eA___boxed(lean_object*);
LEAN_EXPORT lean_object* l_Slots_eB(lean_object*);
LEAN_EXPORT lean_object* l_Slots_eB___boxed(lean_object*);
static lean_once_cell_t l_Slots_qa___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_qa___closed__0;
LEAN_EXPORT lean_object* l_Slots_qa;
static lean_once_cell_t l_Slots_qb___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_qb___closed__0;
LEAN_EXPORT lean_object* l_Slots_qb;
static lean_once_cell_t l_Slots_cs2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_cs2___closed__0;
static lean_once_cell_t l_Slots_cs2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_Slots_cs2___closed__1;
LEAN_EXPORT lean_object* l_Slots_cs2(uint8_t);
LEAN_EXPORT lean_object* l_Slots_cs2___boxed(lean_object*);
LEAN_EXPORT uint8_t l_Slots_cEq(lean_object* v_p_1_){
_start:
{
lean_object* v_fst_2_; lean_object* v_snd_3_; lean_object* v___x_4_; lean_object* v___x_5_; lean_object* v___x_6_; lean_object* v___x_7_; uint8_t v___x_8_; 
v_fst_2_ = lean_ctor_get(v_p_1_, 0);
lean_inc(v_fst_2_);
v_snd_3_ = lean_ctor_get(v_p_1_, 1);
lean_inc(v_snd_3_);
lean_dec_ref(v_p_1_);
v___x_4_ = lean_unsigned_to_nat(3u);
v___x_5_ = lean_apply_1(v_snd_3_, v___x_4_);
v___x_6_ = lean_unsigned_to_nat(4u);
v___x_7_ = lean_apply_1(v_fst_2_, v___x_6_);
v___x_8_ = lean_nat_dec_eq(v___x_5_, v___x_7_);
lean_dec(v___x_7_);
lean_dec(v___x_5_);
return v___x_8_;
}
}
LEAN_EXPORT lean_object* l_Slots_cEq___boxed(lean_object* v_p_9_){
_start:
{
uint8_t v_res_10_; lean_object* v_r_11_; 
v_res_10_ = l_Slots_cEq(v_p_9_);
v_r_11_ = lean_box(v_res_10_);
return v_r_11_;
}
}
LEAN_EXPORT uint8_t l_Slots_cGe(lean_object* v_p_12_){
_start:
{
lean_object* v_fst_13_; lean_object* v_snd_14_; lean_object* v___x_15_; lean_object* v___x_16_; lean_object* v___x_17_; lean_object* v___x_18_; uint8_t v___x_19_; 
v_fst_13_ = lean_ctor_get(v_p_12_, 0);
lean_inc(v_fst_13_);
v_snd_14_ = lean_ctor_get(v_p_12_, 1);
lean_inc(v_snd_14_);
lean_dec_ref(v_p_12_);
v___x_15_ = lean_unsigned_to_nat(4u);
v___x_16_ = lean_apply_1(v_fst_13_, v___x_15_);
v___x_17_ = lean_unsigned_to_nat(3u);
v___x_18_ = lean_apply_1(v_snd_14_, v___x_17_);
v___x_19_ = lean_nat_dec_le(v___x_16_, v___x_18_);
lean_dec(v___x_18_);
lean_dec(v___x_16_);
return v___x_19_;
}
}
LEAN_EXPORT lean_object* l_Slots_cGe___boxed(lean_object* v_p_20_){
_start:
{
uint8_t v_res_21_; lean_object* v_r_22_; 
v_res_21_ = l_Slots_cGe(v_p_20_);
v_r_22_ = lean_box(v_res_21_);
return v_r_22_;
}
}
static lean_object* _init_l_Slots_D2___closed__0(void){
_start:
{
lean_object* v___x_23_; lean_object* v___x_24_; lean_object* v___x_25_; 
v___x_23_ = lean_box(0);
v___x_24_ = lean_alloc_closure((void*)(l_Intent2_cMax___boxed), 1, 0);
v___x_25_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_25_, 0, v___x_24_);
lean_ctor_set(v___x_25_, 1, v___x_23_);
return v___x_25_;
}
}
static lean_object* _init_l_Slots_D2___closed__1(void){
_start:
{
lean_object* v___x_26_; lean_object* v___x_27_; lean_object* v___x_28_; 
v___x_26_ = lean_obj_once(&l_Slots_D2___closed__0, &l_Slots_D2___closed__0_once, _init_l_Slots_D2___closed__0);
v___x_27_ = lean_alloc_closure((void*)(l_Intent2_cPick___boxed), 1, 0);
v___x_28_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_28_, 0, v___x_27_);
lean_ctor_set(v___x_28_, 1, v___x_26_);
return v___x_28_;
}
}
static lean_object* _init_l_Slots_D2___closed__2(void){
_start:
{
lean_object* v___x_29_; lean_object* v___x_30_; lean_object* v___x_31_; 
v___x_29_ = lean_box(0);
v___x_30_ = lean_alloc_closure((void*)(l_Slots_cGe___boxed), 1, 0);
v___x_31_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_31_, 0, v___x_30_);
lean_ctor_set(v___x_31_, 1, v___x_29_);
return v___x_31_;
}
}
static lean_object* _init_l_Slots_D2___closed__3(void){
_start:
{
lean_object* v___x_32_; lean_object* v___x_33_; lean_object* v___x_34_; 
v___x_32_ = lean_obj_once(&l_Slots_D2___closed__2, &l_Slots_D2___closed__2_once, _init_l_Slots_D2___closed__2);
v___x_33_ = lean_alloc_closure((void*)(l_Slots_cEq___boxed), 1, 0);
v___x_34_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_34_, 0, v___x_33_);
lean_ctor_set(v___x_34_, 1, v___x_32_);
return v___x_34_;
}
}
LEAN_EXPORT lean_object* l_Slots_D2(uint8_t v_b_35_){
_start:
{
if (v_b_35_ == 0)
{
lean_object* v___x_36_; 
v___x_36_ = lean_obj_once(&l_Slots_D2___closed__1, &l_Slots_D2___closed__1_once, _init_l_Slots_D2___closed__1);
return v___x_36_;
}
else
{
lean_object* v___x_37_; 
v___x_37_ = lean_obj_once(&l_Slots_D2___closed__3, &l_Slots_D2___closed__3_once, _init_l_Slots_D2___closed__3);
return v___x_37_;
}
}
}
LEAN_EXPORT lean_object* l_Slots_D2___boxed(lean_object* v_b_38_){
_start:
{
uint8_t v_b_boxed_39_; lean_object* v_res_40_; 
v_b_boxed_39_ = lean_unbox(v_b_38_);
v_res_40_ = l_Slots_D2(v_b_boxed_39_);
return v_res_40_;
}
}
LEAN_EXPORT uint8_t l_Slots_ts2(uint8_t v_b_41_, lean_object* v_a_42_){
_start:
{
if (v_b_41_ == 0)
{
lean_object* v_fst_43_; lean_object* v_snd_44_; lean_object* v___x_45_; lean_object* v___x_46_; lean_object* v___x_47_; lean_object* v___x_48_; lean_object* v___x_49_; lean_object* v___x_50_; uint8_t v___x_51_; 
v_fst_43_ = lean_ctor_get(v_a_42_, 0);
lean_inc_n(v_fst_43_, 2);
v_snd_44_ = lean_ctor_get(v_a_42_, 1);
lean_inc(v_snd_44_);
lean_dec_ref(v_a_42_);
v___x_45_ = lean_unsigned_to_nat(2u);
v___x_46_ = lean_apply_1(v_snd_44_, v___x_45_);
v___x_47_ = lean_unsigned_to_nat(0u);
v___x_48_ = lean_apply_1(v_fst_43_, v___x_47_);
v___x_49_ = lean_unsigned_to_nat(1u);
v___x_50_ = lean_apply_1(v_fst_43_, v___x_49_);
v___x_51_ = lean_nat_dec_le(v___x_48_, v___x_50_);
if (v___x_51_ == 0)
{
uint8_t v___x_52_; 
lean_dec(v___x_50_);
v___x_52_ = lean_nat_dec_eq(v___x_46_, v___x_48_);
lean_dec(v___x_48_);
lean_dec(v___x_46_);
return v___x_52_;
}
else
{
uint8_t v___x_53_; 
lean_dec(v___x_48_);
v___x_53_ = lean_nat_dec_eq(v___x_46_, v___x_50_);
lean_dec(v___x_50_);
lean_dec(v___x_46_);
return v___x_53_;
}
}
else
{
lean_object* v_fst_54_; lean_object* v_snd_55_; lean_object* v___x_56_; lean_object* v___x_57_; lean_object* v___x_58_; lean_object* v___x_59_; uint8_t v___x_60_; 
v_fst_54_ = lean_ctor_get(v_a_42_, 0);
lean_inc(v_fst_54_);
v_snd_55_ = lean_ctor_get(v_a_42_, 1);
lean_inc(v_snd_55_);
lean_dec_ref(v_a_42_);
v___x_56_ = lean_unsigned_to_nat(3u);
v___x_57_ = lean_apply_1(v_snd_55_, v___x_56_);
v___x_58_ = lean_unsigned_to_nat(4u);
v___x_59_ = lean_apply_1(v_fst_54_, v___x_58_);
v___x_60_ = lean_nat_dec_eq(v___x_57_, v___x_59_);
lean_dec(v___x_59_);
lean_dec(v___x_57_);
return v___x_60_;
}
}
}
LEAN_EXPORT lean_object* l_Slots_ts2___boxed(lean_object* v_b_61_, lean_object* v_a_62_){
_start:
{
uint8_t v_b_boxed_63_; uint8_t v_res_64_; lean_object* v_r_65_; 
v_b_boxed_63_ = lean_unbox(v_b_61_);
v_res_64_ = l_Slots_ts2(v_b_boxed_63_, v_a_62_);
v_r_65_ = lean_box(v_res_64_);
return v_r_65_;
}
}
LEAN_EXPORT lean_object* l_Slots_s4(lean_object* v_k_66_){
_start:
{
lean_object* v___x_67_; uint8_t v___x_68_; 
v___x_67_ = lean_unsigned_to_nat(4u);
v___x_68_ = lean_nat_dec_eq(v_k_66_, v___x_67_);
if (v___x_68_ == 0)
{
lean_object* v___x_69_; uint8_t v___x_70_; 
v___x_69_ = lean_unsigned_to_nat(0u);
v___x_70_ = lean_nat_dec_eq(v_k_66_, v___x_69_);
if (v___x_70_ == 0)
{
lean_object* v___x_71_; uint8_t v___x_72_; 
v___x_71_ = lean_unsigned_to_nat(1u);
v___x_72_ = lean_nat_dec_eq(v_k_66_, v___x_71_);
if (v___x_72_ == 0)
{
return v___x_69_;
}
else
{
lean_object* v___x_73_; 
v___x_73_ = lean_unsigned_to_nat(5u);
return v___x_73_;
}
}
else
{
lean_object* v___x_74_; 
v___x_74_ = lean_unsigned_to_nat(3u);
return v___x_74_;
}
}
else
{
lean_object* v___x_75_; 
v___x_75_ = lean_unsigned_to_nat(7u);
return v___x_75_;
}
}
}
LEAN_EXPORT lean_object* l_Slots_s4___boxed(lean_object* v_k_76_){
_start:
{
lean_object* v_res_77_; 
v_res_77_ = l_Slots_s4(v_k_76_);
lean_dec(v_k_76_);
return v_res_77_;
}
}
LEAN_EXPORT lean_object* l_Slots_eA(lean_object* v_k_78_){
_start:
{
lean_object* v___x_79_; uint8_t v___x_80_; 
v___x_79_ = lean_unsigned_to_nat(3u);
v___x_80_ = lean_nat_dec_eq(v_k_78_, v___x_79_);
if (v___x_80_ == 0)
{
lean_object* v___x_81_; uint8_t v___x_82_; 
v___x_81_ = lean_unsigned_to_nat(2u);
v___x_82_ = lean_nat_dec_eq(v_k_78_, v___x_81_);
if (v___x_82_ == 0)
{
lean_object* v___x_83_; uint8_t v___x_84_; 
v___x_83_ = lean_unsigned_to_nat(4u);
v___x_84_ = lean_nat_dec_eq(v_k_78_, v___x_83_);
if (v___x_84_ == 0)
{
lean_object* v___x_85_; uint8_t v___x_86_; 
v___x_85_ = lean_unsigned_to_nat(0u);
v___x_86_ = lean_nat_dec_eq(v_k_78_, v___x_85_);
if (v___x_86_ == 0)
{
lean_object* v___x_87_; uint8_t v___x_88_; 
v___x_87_ = lean_unsigned_to_nat(1u);
v___x_88_ = lean_nat_dec_eq(v_k_78_, v___x_87_);
if (v___x_88_ == 0)
{
return v___x_85_;
}
else
{
lean_object* v___x_89_; 
v___x_89_ = lean_unsigned_to_nat(5u);
return v___x_89_;
}
}
else
{
return v___x_79_;
}
}
else
{
lean_object* v___x_90_; 
v___x_90_ = lean_unsigned_to_nat(7u);
return v___x_90_;
}
}
else
{
return v___x_79_;
}
}
else
{
lean_object* v___x_91_; 
v___x_91_ = lean_unsigned_to_nat(7u);
return v___x_91_;
}
}
}
LEAN_EXPORT lean_object* l_Slots_eA___boxed(lean_object* v_k_92_){
_start:
{
lean_object* v_res_93_; 
v_res_93_ = l_Slots_eA(v_k_92_);
lean_dec(v_k_92_);
return v_res_93_;
}
}
LEAN_EXPORT lean_object* l_Slots_eB(lean_object* v_k_94_){
_start:
{
lean_object* v___x_95_; uint8_t v___x_96_; 
v___x_95_ = lean_unsigned_to_nat(3u);
v___x_96_ = lean_nat_dec_eq(v_k_94_, v___x_95_);
if (v___x_96_ == 0)
{
lean_object* v___x_97_; uint8_t v___x_98_; 
v___x_97_ = lean_unsigned_to_nat(2u);
v___x_98_ = lean_nat_dec_eq(v_k_94_, v___x_97_);
if (v___x_98_ == 0)
{
lean_object* v___x_99_; uint8_t v___x_100_; 
v___x_99_ = lean_unsigned_to_nat(4u);
v___x_100_ = lean_nat_dec_eq(v_k_94_, v___x_99_);
if (v___x_100_ == 0)
{
lean_object* v___x_101_; uint8_t v___x_102_; 
v___x_101_ = lean_unsigned_to_nat(0u);
v___x_102_ = lean_nat_dec_eq(v_k_94_, v___x_101_);
if (v___x_102_ == 0)
{
lean_object* v___x_103_; uint8_t v___x_104_; 
v___x_103_ = lean_unsigned_to_nat(1u);
v___x_104_ = lean_nat_dec_eq(v_k_94_, v___x_103_);
if (v___x_104_ == 0)
{
return v___x_101_;
}
else
{
lean_object* v___x_105_; 
v___x_105_ = lean_unsigned_to_nat(5u);
return v___x_105_;
}
}
else
{
return v___x_95_;
}
}
else
{
lean_object* v___x_106_; 
v___x_106_ = lean_unsigned_to_nat(7u);
return v___x_106_;
}
}
else
{
lean_object* v___x_107_; 
v___x_107_ = lean_unsigned_to_nat(5u);
return v___x_107_;
}
}
else
{
lean_object* v___x_108_; 
v___x_108_ = lean_unsigned_to_nat(9u);
return v___x_108_;
}
}
}
LEAN_EXPORT lean_object* l_Slots_eB___boxed(lean_object* v_k_109_){
_start:
{
lean_object* v_res_110_; 
v_res_110_ = l_Slots_eB(v_k_109_);
lean_dec(v_k_109_);
return v_res_110_;
}
}
static lean_object* _init_l_Slots_qa___closed__0(void){
_start:
{
lean_object* v___x_111_; lean_object* v___x_112_; lean_object* v___x_113_; 
v___x_111_ = lean_alloc_closure((void*)(l_Slots_eA___boxed), 1, 0);
v___x_112_ = lean_alloc_closure((void*)(l_Slots_s4___boxed), 1, 0);
v___x_113_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_113_, 0, v___x_112_);
lean_ctor_set(v___x_113_, 1, v___x_111_);
return v___x_113_;
}
}
static lean_object* _init_l_Slots_qa(void){
_start:
{
lean_object* v___x_114_; 
v___x_114_ = lean_obj_once(&l_Slots_qa___closed__0, &l_Slots_qa___closed__0_once, _init_l_Slots_qa___closed__0);
return v___x_114_;
}
}
static lean_object* _init_l_Slots_qb___closed__0(void){
_start:
{
lean_object* v___x_115_; lean_object* v___x_116_; lean_object* v___x_117_; 
v___x_115_ = lean_alloc_closure((void*)(l_Slots_eB___boxed), 1, 0);
v___x_116_ = lean_alloc_closure((void*)(l_Slots_s4___boxed), 1, 0);
v___x_117_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_117_, 0, v___x_116_);
lean_ctor_set(v___x_117_, 1, v___x_115_);
return v___x_117_;
}
}
static lean_object* _init_l_Slots_qb(void){
_start:
{
lean_object* v___x_118_; 
v___x_118_ = lean_obj_once(&l_Slots_qb___closed__0, &l_Slots_qb___closed__0_once, _init_l_Slots_qb___closed__0);
return v___x_118_;
}
}
static lean_object* _init_l_Slots_cs2___closed__0(void){
_start:
{
lean_object* v___x_119_; lean_object* v___x_120_; lean_object* v___x_121_; 
v___x_119_ = lean_box(0);
v___x_120_ = lean_obj_once(&l_Slots_qa___closed__0, &l_Slots_qa___closed__0_once, _init_l_Slots_qa___closed__0);
v___x_121_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_121_, 0, v___x_120_);
lean_ctor_set(v___x_121_, 1, v___x_119_);
return v___x_121_;
}
}
static lean_object* _init_l_Slots_cs2___closed__1(void){
_start:
{
lean_object* v___x_122_; lean_object* v___x_123_; lean_object* v___x_124_; 
v___x_122_ = lean_box(0);
v___x_123_ = lean_obj_once(&l_Slots_qb___closed__0, &l_Slots_qb___closed__0_once, _init_l_Slots_qb___closed__0);
v___x_124_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_124_, 0, v___x_123_);
lean_ctor_set(v___x_124_, 1, v___x_122_);
return v___x_124_;
}
}
LEAN_EXPORT lean_object* l_Slots_cs2(uint8_t v_b_125_){
_start:
{
if (v_b_125_ == 0)
{
lean_object* v___x_126_; 
v___x_126_ = lean_obj_once(&l_Slots_cs2___closed__0, &l_Slots_cs2___closed__0_once, _init_l_Slots_cs2___closed__0);
return v___x_126_;
}
else
{
lean_object* v___x_127_; 
v___x_127_ = lean_obj_once(&l_Slots_cs2___closed__1, &l_Slots_cs2___closed__1_once, _init_l_Slots_cs2___closed__1);
return v___x_127_;
}
}
}
LEAN_EXPORT lean_object* l_Slots_cs2___boxed(lean_object* v_b_128_){
_start:
{
uint8_t v_b_boxed_129_; lean_object* v_res_130_; 
v_b_boxed_129_ = lean_unbox(v_b_128_);
v_res_130_ = l_Slots_cs2(v_b_boxed_129_);
return v_res_130_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Intent2(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_Slots(uint8_t builtin) {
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
res = initialize_Intent2(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_Slots_qa = _init_l_Slots_qa();
lean_mark_persistent(l_Slots_qa);
l_Slots_qb = _init_l_Slots_qb();
lean_mark_persistent(l_Slots_qb);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
