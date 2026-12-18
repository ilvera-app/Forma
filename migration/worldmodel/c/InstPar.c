// Lean compiler output
// Module: InstPar
// Imports: public import Init public meta import Init public import Obj3 public import M8 public import Inst8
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
lean_object* l_M8_tadd(lean_object*, lean_object*);
lean_object* l_M8_tlit(lean_object*);
LEAN_EXPORT lean_object* l_InstPar_st(lean_object*, uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* l_InstPar_st___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_ctor_object l_InstPar_c0___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPar_c0___closed__0 = (const lean_object*)&l_InstPar_c0___closed__0_value;
LEAN_EXPORT const lean_object* l_InstPar_c0 = (const lean_object*)&l_InstPar_c0___closed__0_value;
static const lean_ctor_object l_InstPar_c1___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(1) << 1) | 1))}};
static const lean_object* l_InstPar_c1___closed__0 = (const lean_object*)&l_InstPar_c1___closed__0_value;
LEAN_EXPORT const lean_object* l_InstPar_c1 = (const lean_object*)&l_InstPar_c1___closed__0_value;
static const lean_ctor_object l_InstPar_c2___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(2) << 1) | 1))}};
static const lean_object* l_InstPar_c2___closed__0 = (const lean_object*)&l_InstPar_c2___closed__0_value;
LEAN_EXPORT const lean_object* l_InstPar_c2 = (const lean_object*)&l_InstPar_c2___closed__0_value;
static const lean_ctor_object l_InstPar_c3___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(3) << 1) | 1))}};
static const lean_object* l_InstPar_c3___closed__0 = (const lean_object*)&l_InstPar_c3___closed__0_value;
LEAN_EXPORT const lean_object* l_InstPar_c3 = (const lean_object*)&l_InstPar_c3___closed__0_value;
static lean_once_cell_t l_InstPar_seqSum___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_seqSum___closed__0;
static lean_once_cell_t l_InstPar_seqSum___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_seqSum___closed__1;
static lean_once_cell_t l_InstPar_seqSum___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_seqSum___closed__2;
LEAN_EXPORT lean_object* l_InstPar_seqSum;
static lean_once_cell_t l_InstPar_w___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_w___closed__0;
static const lean_ctor_object l_InstPar_w___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(10) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPar_w___closed__1 = (const lean_object*)&l_InstPar_w___closed__1_value;
static const lean_ctor_object l_InstPar_w___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(5) << 1) | 1)),((lean_object*)&l_InstPar_w___closed__1_value)}};
static const lean_object* l_InstPar_w___closed__2 = (const lean_object*)&l_InstPar_w___closed__2_value;
static const lean_ctor_object l_InstPar_w___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)(((size_t)(4) << 1) | 1)),((lean_object*)&l_InstPar_w___closed__2_value)}};
static const lean_object* l_InstPar_w___closed__3 = (const lean_object*)&l_InstPar_w___closed__3_value;
static const lean_ctor_object l_InstPar_w___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPar_w___closed__3_value)}};
static const lean_object* l_InstPar_w___closed__4 = (const lean_object*)&l_InstPar_w___closed__4_value;
static const lean_ctor_object l_InstPar_w___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPar_w___closed__4_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPar_w___closed__5 = (const lean_object*)&l_InstPar_w___closed__5_value;
static lean_once_cell_t l_InstPar_w___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_w___closed__6;
LEAN_EXPORT lean_object* l_InstPar_w;
static lean_once_cell_t l_InstPar_oneByOne___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_oneByOne___closed__0;
static const lean_ctor_object l_InstPar_oneByOne___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(10) << 1) | 1))}};
static const lean_object* l_InstPar_oneByOne___closed__1 = (const lean_object*)&l_InstPar_oneByOne___closed__1_value;
static lean_once_cell_t l_InstPar_oneByOne___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_oneByOne___closed__2;
static lean_once_cell_t l_InstPar_oneByOne___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_oneByOne___closed__3;
static lean_once_cell_t l_InstPar_oneByOne___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_oneByOne___closed__4;
static lean_once_cell_t l_InstPar_oneByOne___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_oneByOne___closed__5;
static lean_once_cell_t l_InstPar_oneByOne___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_oneByOne___closed__6;
static lean_once_cell_t l_InstPar_oneByOne___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_oneByOne___closed__7;
LEAN_EXPORT lean_object* l_InstPar_oneByOne;
static lean_once_cell_t l_InstPar_halves___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halves___closed__0;
static lean_once_cell_t l_InstPar_halves___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halves___closed__1;
static lean_once_cell_t l_InstPar_halves___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halves___closed__2;
static lean_once_cell_t l_InstPar_halves___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halves___closed__3;
static const lean_ctor_object l_InstPar_halves___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(4) << 1) | 1))}};
static const lean_object* l_InstPar_halves___closed__4 = (const lean_object*)&l_InstPar_halves___closed__4_value;
static const lean_ctor_object l_InstPar_halves___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(5) << 1) | 1))}};
static const lean_object* l_InstPar_halves___closed__5 = (const lean_object*)&l_InstPar_halves___closed__5_value;
static lean_once_cell_t l_InstPar_halves___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halves___closed__6;
static lean_once_cell_t l_InstPar_halves___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halves___closed__7;
static lean_once_cell_t l_InstPar_halves___closed__8_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halves___closed__8;
LEAN_EXPORT lean_object* l_InstPar_halves;
static lean_once_cell_t l_InstPar_shared___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__0;
static lean_once_cell_t l_InstPar_shared___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__1;
static lean_once_cell_t l_InstPar_shared___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__2;
static lean_once_cell_t l_InstPar_shared___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__3;
static lean_once_cell_t l_InstPar_shared___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__4;
static lean_once_cell_t l_InstPar_shared___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__5;
static lean_once_cell_t l_InstPar_shared___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__6;
static lean_once_cell_t l_InstPar_shared___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_shared___closed__7;
LEAN_EXPORT lean_object* l_InstPar_shared;
static const lean_ctor_object l_InstPar_cert___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPar_c3___closed__0_value),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* l_InstPar_cert___closed__0 = (const lean_object*)&l_InstPar_cert___closed__0_value;
static const lean_ctor_object l_InstPar_cert___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 1}, .m_objs = {((lean_object*)&l_InstPar_c2___closed__0_value),((lean_object*)&l_InstPar_cert___closed__0_value)}};
static const lean_object* l_InstPar_cert___closed__1 = (const lean_object*)&l_InstPar_cert___closed__1_value;
static lean_once_cell_t l_InstPar_cert___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_cert___closed__2;
static lean_once_cell_t l_InstPar_cert___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_cert___closed__3;
static lean_once_cell_t l_InstPar_cert___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_cert___closed__4;
static lean_once_cell_t l_InstPar_cert___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_cert___closed__5;
static lean_once_cell_t l_InstPar_cert___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_cert___closed__6;
LEAN_EXPORT lean_object* l_InstPar_cert;
static lean_once_cell_t l_InstPar_halvesReadEachOther___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halvesReadEachOther___closed__0;
static lean_once_cell_t l_InstPar_halvesReadEachOther___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halvesReadEachOther___closed__1;
static lean_once_cell_t l_InstPar_halvesReadEachOther___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halvesReadEachOther___closed__2;
static lean_once_cell_t l_InstPar_halvesReadEachOther___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* l_InstPar_halvesReadEachOther___closed__3;
LEAN_EXPORT lean_object* l_InstPar_halvesReadEachOther;
LEAN_EXPORT lean_object* l_InstPar_st(lean_object* v_r_1_, uint8_t v_fwd_2_, lean_object* v_00_u03c3_3_, lean_object* v_path_4_){
_start:
{
lean_object* v___x_5_; 
v___x_5_ = lean_alloc_ctor(0, 3, 1);
lean_ctor_set(v___x_5_, 0, v_r_1_);
lean_ctor_set(v___x_5_, 1, v_00_u03c3_3_);
lean_ctor_set(v___x_5_, 2, v_path_4_);
lean_ctor_set_uint8(v___x_5_, sizeof(void*)*3, v_fwd_2_);
return v___x_5_;
}
}
LEAN_EXPORT lean_object* l_InstPar_st___boxed(lean_object* v_r_6_, lean_object* v_fwd_7_, lean_object* v_00_u03c3_8_, lean_object* v_path_9_){
_start:
{
uint8_t v_fwd_boxed_10_; lean_object* v_res_11_; 
v_fwd_boxed_10_ = lean_unbox(v_fwd_7_);
v_res_11_ = l_InstPar_st(v_r_6_, v_fwd_boxed_10_, v_00_u03c3_8_, v_path_9_);
return v_res_11_;
}
}
static lean_object* _init_l_InstPar_seqSum___closed__0(void){
_start:
{
lean_object* v___x_24_; lean_object* v___x_25_; lean_object* v___x_26_; 
v___x_24_ = ((lean_object*)(l_InstPar_c1));
v___x_25_ = ((lean_object*)(l_InstPar_c0));
v___x_26_ = l_M8_tadd(v___x_25_, v___x_24_);
return v___x_26_;
}
}
static lean_object* _init_l_InstPar_seqSum___closed__1(void){
_start:
{
lean_object* v___x_27_; lean_object* v___x_28_; lean_object* v___x_29_; 
v___x_27_ = ((lean_object*)(l_InstPar_c2));
v___x_28_ = lean_obj_once(&l_InstPar_seqSum___closed__0, &l_InstPar_seqSum___closed__0_once, _init_l_InstPar_seqSum___closed__0);
v___x_29_ = l_M8_tadd(v___x_28_, v___x_27_);
return v___x_29_;
}
}
static lean_object* _init_l_InstPar_seqSum___closed__2(void){
_start:
{
lean_object* v___x_30_; lean_object* v___x_31_; lean_object* v___x_32_; 
v___x_30_ = ((lean_object*)(l_InstPar_c3));
v___x_31_ = lean_obj_once(&l_InstPar_seqSum___closed__1, &l_InstPar_seqSum___closed__1_once, _init_l_InstPar_seqSum___closed__1);
v___x_32_ = l_M8_tadd(v___x_31_, v___x_30_);
return v___x_32_;
}
}
static lean_object* _init_l_InstPar_seqSum(void){
_start:
{
lean_object* v___x_33_; 
v___x_33_ = lean_obj_once(&l_InstPar_seqSum___closed__2, &l_InstPar_seqSum___closed__2_once, _init_l_InstPar_seqSum___closed__2);
return v___x_33_;
}
}
static lean_object* _init_l_InstPar_w___closed__0(void){
_start:
{
lean_object* v___x_34_; lean_object* v___x_35_; lean_object* v___x_36_; 
v___x_34_ = l_InstPar_seqSum;
v___x_35_ = lean_unsigned_to_nat(10u);
v___x_36_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_36_, 0, v___x_35_);
lean_ctor_set(v___x_36_, 1, v___x_34_);
return v___x_36_;
}
}
static lean_object* _init_l_InstPar_w___closed__6(void){
_start:
{
lean_object* v___x_51_; lean_object* v___x_52_; lean_object* v___x_53_; 
v___x_51_ = ((lean_object*)(l_InstPar_w___closed__5));
v___x_52_ = lean_obj_once(&l_InstPar_w___closed__0, &l_InstPar_w___closed__0_once, _init_l_InstPar_w___closed__0);
v___x_53_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_53_, 0, v___x_52_);
lean_ctor_set(v___x_53_, 1, v___x_51_);
return v___x_53_;
}
}
static lean_object* _init_l_InstPar_w(void){
_start:
{
lean_object* v___x_54_; 
v___x_54_ = lean_obj_once(&l_InstPar_w___closed__6, &l_InstPar_w___closed__6_once, _init_l_InstPar_w___closed__6);
return v___x_54_;
}
}
static lean_object* _init_l_InstPar_oneByOne___closed__0(void){
_start:
{
lean_object* v___x_55_; lean_object* v___x_56_; lean_object* v___x_57_; 
v___x_55_ = lean_obj_once(&l_InstPar_seqSum___closed__0, &l_InstPar_seqSum___closed__0_once, _init_l_InstPar_seqSum___closed__0);
v___x_56_ = lean_unsigned_to_nat(10u);
v___x_57_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_57_, 0, v___x_56_);
lean_ctor_set(v___x_57_, 1, v___x_55_);
return v___x_57_;
}
}
static lean_object* _init_l_InstPar_oneByOne___closed__2(void){
_start:
{
lean_object* v___x_60_; lean_object* v___x_61_; lean_object* v___x_62_; 
v___x_60_ = ((lean_object*)(l_InstPar_c2));
v___x_61_ = ((lean_object*)(l_InstPar_oneByOne___closed__1));
v___x_62_ = l_M8_tadd(v___x_61_, v___x_60_);
return v___x_62_;
}
}
static lean_object* _init_l_InstPar_oneByOne___closed__3(void){
_start:
{
lean_object* v___x_63_; lean_object* v___x_64_; lean_object* v___x_65_; 
v___x_63_ = lean_obj_once(&l_InstPar_oneByOne___closed__2, &l_InstPar_oneByOne___closed__2_once, _init_l_InstPar_oneByOne___closed__2);
v___x_64_ = lean_unsigned_to_nat(10u);
v___x_65_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_65_, 0, v___x_64_);
lean_ctor_set(v___x_65_, 1, v___x_63_);
return v___x_65_;
}
}
static lean_object* _init_l_InstPar_oneByOne___closed__4(void){
_start:
{
lean_object* v___x_66_; lean_object* v___x_67_; lean_object* v___x_68_; 
v___x_66_ = ((lean_object*)(l_InstPar_c3));
v___x_67_ = ((lean_object*)(l_InstPar_oneByOne___closed__1));
v___x_68_ = l_M8_tadd(v___x_67_, v___x_66_);
return v___x_68_;
}
}
static lean_object* _init_l_InstPar_oneByOne___closed__5(void){
_start:
{
lean_object* v___x_69_; lean_object* v___x_70_; lean_object* v___x_71_; 
v___x_69_ = lean_obj_once(&l_InstPar_oneByOne___closed__4, &l_InstPar_oneByOne___closed__4_once, _init_l_InstPar_oneByOne___closed__4);
v___x_70_ = lean_unsigned_to_nat(10u);
v___x_71_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_71_, 0, v___x_70_);
lean_ctor_set(v___x_71_, 1, v___x_69_);
return v___x_71_;
}
}
static lean_object* _init_l_InstPar_oneByOne___closed__6(void){
_start:
{
lean_object* v___x_72_; lean_object* v___x_73_; lean_object* v___x_74_; 
v___x_72_ = lean_obj_once(&l_InstPar_oneByOne___closed__5, &l_InstPar_oneByOne___closed__5_once, _init_l_InstPar_oneByOne___closed__5);
v___x_73_ = lean_obj_once(&l_InstPar_oneByOne___closed__3, &l_InstPar_oneByOne___closed__3_once, _init_l_InstPar_oneByOne___closed__3);
v___x_74_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_74_, 0, v___x_73_);
lean_ctor_set(v___x_74_, 1, v___x_72_);
return v___x_74_;
}
}
static lean_object* _init_l_InstPar_oneByOne___closed__7(void){
_start:
{
lean_object* v___x_75_; lean_object* v___x_76_; lean_object* v___x_77_; 
v___x_75_ = lean_obj_once(&l_InstPar_oneByOne___closed__6, &l_InstPar_oneByOne___closed__6_once, _init_l_InstPar_oneByOne___closed__6);
v___x_76_ = lean_obj_once(&l_InstPar_oneByOne___closed__0, &l_InstPar_oneByOne___closed__0_once, _init_l_InstPar_oneByOne___closed__0);
v___x_77_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_77_, 0, v___x_76_);
lean_ctor_set(v___x_77_, 1, v___x_75_);
return v___x_77_;
}
}
static lean_object* _init_l_InstPar_oneByOne(void){
_start:
{
lean_object* v___x_78_; 
v___x_78_ = lean_obj_once(&l_InstPar_oneByOne___closed__7, &l_InstPar_oneByOne___closed__7_once, _init_l_InstPar_oneByOne___closed__7);
return v___x_78_;
}
}
static lean_object* _init_l_InstPar_halves___closed__0(void){
_start:
{
lean_object* v___x_79_; lean_object* v___x_80_; lean_object* v___x_81_; 
v___x_79_ = lean_obj_once(&l_InstPar_seqSum___closed__0, &l_InstPar_seqSum___closed__0_once, _init_l_InstPar_seqSum___closed__0);
v___x_80_ = lean_unsigned_to_nat(4u);
v___x_81_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_81_, 0, v___x_80_);
lean_ctor_set(v___x_81_, 1, v___x_79_);
return v___x_81_;
}
}
static lean_object* _init_l_InstPar_halves___closed__1(void){
_start:
{
lean_object* v___x_82_; lean_object* v___x_83_; lean_object* v___x_84_; 
v___x_82_ = ((lean_object*)(l_InstPar_c3));
v___x_83_ = ((lean_object*)(l_InstPar_c2));
v___x_84_ = l_M8_tadd(v___x_83_, v___x_82_);
return v___x_84_;
}
}
static lean_object* _init_l_InstPar_halves___closed__2(void){
_start:
{
lean_object* v___x_85_; lean_object* v___x_86_; lean_object* v___x_87_; 
v___x_85_ = lean_obj_once(&l_InstPar_halves___closed__1, &l_InstPar_halves___closed__1_once, _init_l_InstPar_halves___closed__1);
v___x_86_ = lean_unsigned_to_nat(5u);
v___x_87_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_87_, 0, v___x_86_);
lean_ctor_set(v___x_87_, 1, v___x_85_);
return v___x_87_;
}
}
static lean_object* _init_l_InstPar_halves___closed__3(void){
_start:
{
lean_object* v___x_88_; lean_object* v___x_89_; lean_object* v___x_90_; 
v___x_88_ = lean_obj_once(&l_InstPar_halves___closed__2, &l_InstPar_halves___closed__2_once, _init_l_InstPar_halves___closed__2);
v___x_89_ = lean_obj_once(&l_InstPar_halves___closed__0, &l_InstPar_halves___closed__0_once, _init_l_InstPar_halves___closed__0);
v___x_90_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_90_, 0, v___x_89_);
lean_ctor_set(v___x_90_, 1, v___x_88_);
return v___x_90_;
}
}
static lean_object* _init_l_InstPar_halves___closed__6(void){
_start:
{
lean_object* v___x_95_; lean_object* v___x_96_; lean_object* v___x_97_; 
v___x_95_ = ((lean_object*)(l_InstPar_halves___closed__5));
v___x_96_ = ((lean_object*)(l_InstPar_halves___closed__4));
v___x_97_ = l_M8_tadd(v___x_96_, v___x_95_);
return v___x_97_;
}
}
static lean_object* _init_l_InstPar_halves___closed__7(void){
_start:
{
lean_object* v___x_98_; lean_object* v___x_99_; lean_object* v___x_100_; 
v___x_98_ = lean_obj_once(&l_InstPar_halves___closed__6, &l_InstPar_halves___closed__6_once, _init_l_InstPar_halves___closed__6);
v___x_99_ = lean_unsigned_to_nat(10u);
v___x_100_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_100_, 0, v___x_99_);
lean_ctor_set(v___x_100_, 1, v___x_98_);
return v___x_100_;
}
}
static lean_object* _init_l_InstPar_halves___closed__8(void){
_start:
{
lean_object* v___x_101_; lean_object* v___x_102_; lean_object* v___x_103_; 
v___x_101_ = lean_obj_once(&l_InstPar_halves___closed__7, &l_InstPar_halves___closed__7_once, _init_l_InstPar_halves___closed__7);
v___x_102_ = lean_obj_once(&l_InstPar_halves___closed__3, &l_InstPar_halves___closed__3_once, _init_l_InstPar_halves___closed__3);
v___x_103_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_103_, 0, v___x_102_);
lean_ctor_set(v___x_103_, 1, v___x_101_);
return v___x_103_;
}
}
static lean_object* _init_l_InstPar_halves(void){
_start:
{
lean_object* v___x_104_; 
v___x_104_ = lean_obj_once(&l_InstPar_halves___closed__8, &l_InstPar_halves___closed__8_once, _init_l_InstPar_halves___closed__8);
return v___x_104_;
}
}
static lean_object* _init_l_InstPar_shared___closed__0(void){
_start:
{
lean_object* v___x_105_; lean_object* v___x_106_; 
v___x_105_ = lean_unsigned_to_nat(0u);
v___x_106_ = l_M8_tlit(v___x_105_);
return v___x_106_;
}
}
static lean_object* _init_l_InstPar_shared___closed__1(void){
_start:
{
lean_object* v___x_107_; lean_object* v___x_108_; lean_object* v___x_109_; 
v___x_107_ = lean_obj_once(&l_InstPar_shared___closed__0, &l_InstPar_shared___closed__0_once, _init_l_InstPar_shared___closed__0);
v___x_108_ = lean_unsigned_to_nat(10u);
v___x_109_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_109_, 0, v___x_108_);
lean_ctor_set(v___x_109_, 1, v___x_107_);
return v___x_109_;
}
}
static lean_object* _init_l_InstPar_shared___closed__2(void){
_start:
{
lean_object* v___x_110_; lean_object* v___x_111_; lean_object* v___x_112_; 
v___x_110_ = lean_obj_once(&l_InstPar_seqSum___closed__0, &l_InstPar_seqSum___closed__0_once, _init_l_InstPar_seqSum___closed__0);
v___x_111_ = ((lean_object*)(l_InstPar_oneByOne___closed__1));
v___x_112_ = l_M8_tadd(v___x_111_, v___x_110_);
return v___x_112_;
}
}
static lean_object* _init_l_InstPar_shared___closed__3(void){
_start:
{
lean_object* v___x_113_; lean_object* v___x_114_; lean_object* v___x_115_; 
v___x_113_ = lean_obj_once(&l_InstPar_shared___closed__2, &l_InstPar_shared___closed__2_once, _init_l_InstPar_shared___closed__2);
v___x_114_ = lean_unsigned_to_nat(10u);
v___x_115_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_115_, 0, v___x_114_);
lean_ctor_set(v___x_115_, 1, v___x_113_);
return v___x_115_;
}
}
static lean_object* _init_l_InstPar_shared___closed__4(void){
_start:
{
lean_object* v___x_116_; lean_object* v___x_117_; lean_object* v___x_118_; 
v___x_116_ = lean_obj_once(&l_InstPar_halves___closed__1, &l_InstPar_halves___closed__1_once, _init_l_InstPar_halves___closed__1);
v___x_117_ = ((lean_object*)(l_InstPar_oneByOne___closed__1));
v___x_118_ = l_M8_tadd(v___x_117_, v___x_116_);
return v___x_118_;
}
}
static lean_object* _init_l_InstPar_shared___closed__5(void){
_start:
{
lean_object* v___x_119_; lean_object* v___x_120_; lean_object* v___x_121_; 
v___x_119_ = lean_obj_once(&l_InstPar_shared___closed__4, &l_InstPar_shared___closed__4_once, _init_l_InstPar_shared___closed__4);
v___x_120_ = lean_unsigned_to_nat(10u);
v___x_121_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_121_, 0, v___x_120_);
lean_ctor_set(v___x_121_, 1, v___x_119_);
return v___x_121_;
}
}
static lean_object* _init_l_InstPar_shared___closed__6(void){
_start:
{
lean_object* v___x_122_; lean_object* v___x_123_; lean_object* v___x_124_; 
v___x_122_ = lean_obj_once(&l_InstPar_shared___closed__5, &l_InstPar_shared___closed__5_once, _init_l_InstPar_shared___closed__5);
v___x_123_ = lean_obj_once(&l_InstPar_shared___closed__3, &l_InstPar_shared___closed__3_once, _init_l_InstPar_shared___closed__3);
v___x_124_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_124_, 0, v___x_123_);
lean_ctor_set(v___x_124_, 1, v___x_122_);
return v___x_124_;
}
}
static lean_object* _init_l_InstPar_shared___closed__7(void){
_start:
{
lean_object* v___x_125_; lean_object* v___x_126_; lean_object* v___x_127_; 
v___x_125_ = lean_obj_once(&l_InstPar_shared___closed__6, &l_InstPar_shared___closed__6_once, _init_l_InstPar_shared___closed__6);
v___x_126_ = lean_obj_once(&l_InstPar_shared___closed__1, &l_InstPar_shared___closed__1_once, _init_l_InstPar_shared___closed__1);
v___x_127_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_127_, 0, v___x_126_);
lean_ctor_set(v___x_127_, 1, v___x_125_);
return v___x_127_;
}
}
static lean_object* _init_l_InstPar_shared(void){
_start:
{
lean_object* v___x_128_; 
v___x_128_ = lean_obj_once(&l_InstPar_shared___closed__7, &l_InstPar_shared___closed__7_once, _init_l_InstPar_shared___closed__7);
return v___x_128_;
}
}
static lean_object* _init_l_InstPar_cert___closed__2(void){
_start:
{
lean_object* v___x_135_; lean_object* v___x_136_; lean_object* v___x_137_; 
v___x_135_ = ((lean_object*)(l_InstPar_cert___closed__1));
v___x_136_ = lean_obj_once(&l_InstPar_seqSum___closed__0, &l_InstPar_seqSum___closed__0_once, _init_l_InstPar_seqSum___closed__0);
v___x_137_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_137_, 0, v___x_136_);
lean_ctor_set(v___x_137_, 1, v___x_135_);
return v___x_137_;
}
}
static lean_object* _init_l_InstPar_cert___closed__3(void){
_start:
{
lean_object* v___x_138_; lean_object* v___x_139_; uint8_t v___x_140_; lean_object* v___x_141_; lean_object* v___x_142_; 
v___x_138_ = lean_box(0);
v___x_139_ = lean_obj_once(&l_InstPar_cert___closed__2, &l_InstPar_cert___closed__2_once, _init_l_InstPar_cert___closed__2);
v___x_140_ = 0;
v___x_141_ = lean_unsigned_to_nat(1u);
v___x_142_ = lean_alloc_ctor(0, 3, 1);
lean_ctor_set(v___x_142_, 0, v___x_141_);
lean_ctor_set(v___x_142_, 1, v___x_139_);
lean_ctor_set(v___x_142_, 2, v___x_138_);
lean_ctor_set_uint8(v___x_142_, sizeof(void*)*3, v___x_140_);
return v___x_142_;
}
}
static lean_object* _init_l_InstPar_cert___closed__4(void){
_start:
{
lean_object* v___x_143_; lean_object* v___x_144_; lean_object* v___x_145_; 
v___x_143_ = lean_box(0);
v___x_144_ = lean_obj_once(&l_InstPar_cert___closed__3, &l_InstPar_cert___closed__3_once, _init_l_InstPar_cert___closed__3);
v___x_145_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_145_, 0, v___x_144_);
lean_ctor_set(v___x_145_, 1, v___x_143_);
return v___x_145_;
}
}
static lean_object* _init_l_InstPar_cert___closed__5(void){
_start:
{
lean_object* v___x_146_; lean_object* v___x_147_; lean_object* v___x_148_; 
v___x_146_ = lean_obj_once(&l_InstPar_cert___closed__4, &l_InstPar_cert___closed__4_once, _init_l_InstPar_cert___closed__4);
v___x_147_ = lean_unsigned_to_nat(10u);
v___x_148_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_148_, 0, v___x_147_);
lean_ctor_set(v___x_148_, 1, v___x_146_);
return v___x_148_;
}
}
static lean_object* _init_l_InstPar_cert___closed__6(void){
_start:
{
lean_object* v___x_149_; lean_object* v___x_150_; lean_object* v___x_151_; 
v___x_149_ = lean_box(0);
v___x_150_ = lean_obj_once(&l_InstPar_cert___closed__5, &l_InstPar_cert___closed__5_once, _init_l_InstPar_cert___closed__5);
v___x_151_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_151_, 0, v___x_150_);
lean_ctor_set(v___x_151_, 1, v___x_149_);
return v___x_151_;
}
}
static lean_object* _init_l_InstPar_cert(void){
_start:
{
lean_object* v___x_152_; 
v___x_152_ = lean_obj_once(&l_InstPar_cert___closed__6, &l_InstPar_cert___closed__6_once, _init_l_InstPar_cert___closed__6);
return v___x_152_;
}
}
static lean_object* _init_l_InstPar_halvesReadEachOther___closed__0(void){
_start:
{
lean_object* v___x_153_; lean_object* v___x_154_; lean_object* v___x_155_; 
v___x_153_ = ((lean_object*)(l_InstPar_c2));
v___x_154_ = ((lean_object*)(l_InstPar_halves___closed__4));
v___x_155_ = l_M8_tadd(v___x_154_, v___x_153_);
return v___x_155_;
}
}
static lean_object* _init_l_InstPar_halvesReadEachOther___closed__1(void){
_start:
{
lean_object* v___x_156_; lean_object* v___x_157_; lean_object* v___x_158_; 
v___x_156_ = lean_obj_once(&l_InstPar_halvesReadEachOther___closed__0, &l_InstPar_halvesReadEachOther___closed__0_once, _init_l_InstPar_halvesReadEachOther___closed__0);
v___x_157_ = lean_unsigned_to_nat(5u);
v___x_158_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v___x_158_, 0, v___x_157_);
lean_ctor_set(v___x_158_, 1, v___x_156_);
return v___x_158_;
}
}
static lean_object* _init_l_InstPar_halvesReadEachOther___closed__2(void){
_start:
{
lean_object* v___x_159_; lean_object* v___x_160_; lean_object* v___x_161_; 
v___x_159_ = lean_obj_once(&l_InstPar_halvesReadEachOther___closed__1, &l_InstPar_halvesReadEachOther___closed__1_once, _init_l_InstPar_halvesReadEachOther___closed__1);
v___x_160_ = lean_obj_once(&l_InstPar_halves___closed__0, &l_InstPar_halves___closed__0_once, _init_l_InstPar_halves___closed__0);
v___x_161_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_161_, 0, v___x_160_);
lean_ctor_set(v___x_161_, 1, v___x_159_);
return v___x_161_;
}
}
static lean_object* _init_l_InstPar_halvesReadEachOther___closed__3(void){
_start:
{
lean_object* v___x_162_; lean_object* v___x_163_; lean_object* v___x_164_; 
v___x_162_ = lean_obj_once(&l_InstPar_halves___closed__7, &l_InstPar_halves___closed__7_once, _init_l_InstPar_halves___closed__7);
v___x_163_ = lean_obj_once(&l_InstPar_halvesReadEachOther___closed__2, &l_InstPar_halvesReadEachOther___closed__2_once, _init_l_InstPar_halvesReadEachOther___closed__2);
v___x_164_ = lean_alloc_ctor(3, 2, 0);
lean_ctor_set(v___x_164_, 0, v___x_163_);
lean_ctor_set(v___x_164_, 1, v___x_162_);
return v___x_164_;
}
}
static lean_object* _init_l_InstPar_halvesReadEachOther(void){
_start:
{
lean_object* v___x_165_; 
v___x_165_ = lean_obj_once(&l_InstPar_halvesReadEachOther___closed__3, &l_InstPar_halvesReadEachOther___closed__3_once, _init_l_InstPar_halvesReadEachOther___closed__3);
return v___x_165_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Obj3(uint8_t builtin);
lean_object* initialize_M8(uint8_t builtin);
lean_object* initialize_Inst8(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_InstPar(uint8_t builtin) {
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
res = initialize_Obj3(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_M8(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Inst8(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
l_InstPar_seqSum = _init_l_InstPar_seqSum();
lean_mark_persistent(l_InstPar_seqSum);
l_InstPar_w = _init_l_InstPar_w();
lean_mark_persistent(l_InstPar_w);
l_InstPar_oneByOne = _init_l_InstPar_oneByOne();
lean_mark_persistent(l_InstPar_oneByOne);
l_InstPar_halves = _init_l_InstPar_halves();
lean_mark_persistent(l_InstPar_halves);
l_InstPar_shared = _init_l_InstPar_shared();
lean_mark_persistent(l_InstPar_shared);
l_InstPar_cert = _init_l_InstPar_cert();
lean_mark_persistent(l_InstPar_cert);
l_InstPar_halvesReadEachOther = _init_l_InstPar_halvesReadEachOther();
lean_mark_persistent(l_InstPar_halvesReadEachOther);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
