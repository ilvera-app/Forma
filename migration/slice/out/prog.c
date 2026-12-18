#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static double f0(double p0) { return (p0 - (1.0)); }
static double f1(double p0) { return (p0 + (1.0)); }
static double f2(double p0, double p1) { return (p0 - p1); }
static double f3(double p0, double p1) { return (p0 - p1); }
static double f4(double p0, double p1) { return (p0 - p1); }
static double f5(double p0, double p1) { return (p0 - p1); }
static int f6(double p0) { return ((fmod(p0, (400.0)) == (0.0)) ? 1 : ((fmod(p0, (4.0)) == (0.0)) ? (fmod(p0, (100.0)) != (0.0)) : 0)); }
static double f7(double p0) { return (p0 - (1.0)); }
static double f8(double p0) { return (p0 - (1.0)); }
static double f9(double p0) { return ((p0 == (0.0)) ? (7.0) : p0); }
static double f10(double p0, double p1) { return (p1 - p0); }
static double f11(double p0, double p1) { return (p0 - p1); }
static int f12(double p0) { return ((fmod(p0, (400.0)) == (0.0)) ? 1 : ((fmod(p0, (4.0)) == (0.0)) ? (fmod(p0, (100.0)) != (0.0)) : 0)); }
static int f13(double p0, double p1, double p2) { return ((((p1 >= (1.0)) ? (p1 <= (53.0)) : 0) ? (p2 >= (0.0)) : 0) ? (p2 <= (6.0)) : 0); }
static int f14(double p0, double p1, double p2) { return ((p0 == (24.0)) ? ((p1 == (0.0)) ? (p2 == (0.0)) : 0) : ((((((p2 >= (0.0)) ? (p2 < (60.0)) : 0) ? (p1 >= (0.0)) : 0) ? (p1 < (60.0)) : 0) ? (p0 >= (0.0)) : 0) ? (p0 < (25.0)) : 0)); }
static int f15(double p0, double p1) { return ((p1 >= (0.0)) ? (p1 <= (59.0)) : 0); }
static double f16(double p0) { return (p0 - (1.0)); }
static double f17(double p0) { return (p0 + (1.0)); }
static double f18(double p0) { return (p0 - (1.0)); }
static double f19(double p0) { return (p0 + (1.0)); }
static double f20(double p0) { return (p0 - (1.0)); }
static double f21(double p0) { return (p0 + (1.0)); }
static double f22(double p0) { return (p0 - (1.0)); }
static double f23(double p0) { return (p0 + (1.0)); }
static double f24(double p0) { return (p0 - (1.0)); }
static double f25(double p0) { return (p0 + (1.0)); }
static double f26(double p0) { return (p0 - (1.0)); }
static double f27(double p0) { return (p0 + (1.0)); }
static double f28(double p0) { return (p0 - (1.0)); }
static double f29(double p0) { return (p0 + (1.0)); }
static double f30(double p0) { return (p0 - (1.0)); }
static double f31(double p0) { return (p0 + (1.0)); }
static double f32(double p0) { return (p0 - (1.0)); }
static double f33(double p0) { return (p0 + (1.0)); }
static double f34(double p0) { return (p0 - (1.0)); }
static double f35(double p0) { return (p0 + (1.0)); }
static double f36(double p0) { return (p0 - (1.0)); }
static double f37(double p0) { return (p0 + (1.0)); }
static double f38(double p0) { return (p0 - (1.0)); }
static double f39(double p0) { return (p0 + (1.0)); }
static double f40(double p0) { return (p0 - (1.0)); }
static double f41(double p0) { return (p0 + (1.0)); }
static double f42(double p0) { return (p0 - (1.0)); }
static double f43(double p0) { return (p0 + (1.0)); }
static double f44(double p0) { return (p0 - (1.0)); }
static double f45(double p0) { return (p0 + (1.0)); }
static double f46(double p0) { return (p0 - (1.0)); }
static double f47(double p0) { return (p0 + (1.0)); }
static double f48(double p0) { return (p0 - (1.0)); }
static double f49(double p0) { return (p0 + (1.0)); }
static double f50(double p0) { return (p0 - (1.0)); }
static double f51(double p0) { return (p0 - (1.0)); }
static double f52(double p0) { return (p0 + (1.0)); }
static double f53(double p0) { return (p0 + (1.0)); }
static double f54(double p0) { return (p0 + (1.0)); }
static double f55(double p0) { return (p0 - (1.0)); }
static double f56(double p0) { return (p0 + (1.0)); }
static double f57(double p0) { return (p0 - (1.0)); }
static double f58(double p0) { return (p0 + (1.0)); }
static double f59(double p0) { return (p0 - (1.0)); }
static double f60(double p0) { return (p0 + (1.0)); }
static double f61(double p0) { return (p0 - (1.0)); }
static double f62(double p0) { return (p0 + (1.0)); }
static double f63(double p0) { return (p0 - (1.0)); }
static double f64(double p0) { return (p0 + (1.0)); }
static double f65(double p0) { return (p0 - (1.0)); }
static double f66(double p0) { return (p0 + (1.0)); }
static double f67(double p0) { return (p0 - (1.0)); }
static double f68(double p0) { return (p0 + (1.0)); }
static double f69(double p0) { return (p0 - (1.0)); }
static double f70(double p0) { return (p0 + (1.0)); }
static double f71(double p0) { return (p0 - (1.0)); }
static double f72(double p0) { return (p0 + (1.0)); }
static double f73(double p0) { return (p0 - (1.0)); }
static double f74(double p0) { return (p0 + (1.0)); }
static double f75(double p0) { return (p0 - (1.0)); }
static double f76(double p0) { return (p0 + (1.0)); }
static double f77(double p0) { return (p0 - (1.0)); }
static double f78(double p0) { return (p0 + (1.0)); }
static double f79(double p0) { return (p0 - (1.0)); }
static double f80(double p0) { return (p0 + (1.0)); }
static double f81(double p0) { return (p0 - (1.0)); }
static double f82(double p0) { return (p0 + (1.0)); }
static double f83(double p0) { return (p0 - (1.0)); }
static double f84(double p0) { return (p0 + (1.0)); }
static double f85(double p0) { return (p0 - (1.0)); }
static double f86(double p0) { return (p0 + (1.0)); }
static double f87(double p0) { return (p0 - (1.0)); }
static double f88(double p0) { return (p0 + (1.0)); }
static double f89(double p0) { return (p0 - (1.0)); }
static double f90(double p0) { return (p0 + (1.0)); }
static double f91(double p0) { return (p0 + (1.0)); }
static double f92(double p0) { return (p0 + (1.0)); }
static double f93(double p0) { return (p0 - (1.0)); }
static double f94(double p0) { return (p0 + (1.0)); }
static double f95(double p0) { return (p0 - (1.0)); }
static double f96(double p0) { return (p0 + (1.0)); }
static double f97(double p0) { return (p0 - (1.0)); }
static double f98(double p0) { return (p0 + (1.0)); }
static double f99(double p0) { return (p0 - (1.0)); }
static double f100(double p0) { return (p0 + (1.0)); }
static double f101(double p0) { return (p0 - (1.0)); }
static double f102(double p0) { return (p0 + (1.0)); }
static double f103(double p0) { return (p0 - (1.0)); }
static double f104(double p0) { return (p0 + (1.0)); }
static int f105(double p0) { return ((fmod(p0, (10.0)) == (0.0)) ? 1 : ((p0 > (10.0)) ? (p0 < (20.0)) : 0)); }
static double f106(double p0) { return (p0 - (1.0)); }
static double f107(double p0) { return (p0 + (1.0)); }
static double f108(double p0) { return (p0 - (1.0)); }
static double f109(double p0) { return (p0 + (1.0)); }
static double f110(double p0) { return (p0 - (1.0)); }
static double f111(double p0) { return (p0 + (1.0)); }
static double f112(double p0) { return (p0 - (1.0)); }
static double f113(double p0) { return (p0 + (1.0)); }
static double f114(double p0) { return (p0 - (1.0)); }
static double f115(double p0) { return (p0 + (1.0)); }
static double f116(double p0) { return (p0 - (1.0)); }
static double f117(double p0) { return (p0 + (1.0)); }
static double f118(double p0) { return (p0 - (1.0)); }
static double f119(double p0) { return (p0 + (1.0)); }
static double f120(double p0) { return (p0 - (1.0)); }
static double f121(double p0) { return (p0 + (1.0)); }
static double f122(double p0) { return (p0 - (1.0)); }
static double f123(double p0) { return (p0 + (1.0)); }
static double f124(double p0) { return (p0 - (1.0)); }
static double f125(double p0) { return (p0 + (1.0)); }
static double f126(double p0) { return (p0 - (1.0)); }
static double f127(double p0) { return (p0 + (1.0)); }
static double f128(double p0) { return (p0 - (1.0)); }
static double f129(double p0) { return (p0 + (1.0)); }
static double f130(double p0) { return (p0 - (1.0)); }
static double f131(double p0) { return (p0 + (1.0)); }
static double f132(double p0) { return (p0 - (1.0)); }
static double f133(double p0) { return (p0 + (1.0)); }
static double f134(double p0) { return (p0 - (1.0)); }
static double f135(double p0) { return (p0 + (1.0)); }
static double f136(double p0) { return (p0 - (1.0)); }
static double f137(double p0) { return (p0 + (1.0)); }
static double f138(double p0) { return (p0 - (1.0)); }
static double f139(double p0) { return (p0 + (1.0)); }
static double f140(double p0) { return (p0 - (1.0)); }
static double f141(double p0) { return (p0 + (1.0)); }
static double f142(double p0) { return (p0 - (1.0)); }
static double f143(double p0) { return (p0 + (1.0)); }
static double f144(double p0) { return (p0 - (1.0)); }
static double f145(double p0) { return (p0 + (1.0)); }
static double f146(double p0) { return (p0 - (1.0)); }
static double f147(double p0) { return (p0 + (1.0)); }
static double f148(double p0) { return (p0 - (1.0)); }
static double f149(double p0) { return (p0 + (1.0)); }
static double f150(double p0) { return (p0 - (1.0)); }
static double f151(double p0) { return (p0 + (1.0)); }
static double f152(double p0) { return (p0 - (1.0)); }
static double f153(double p0) { return (p0 + (1.0)); }
static double f154(double p0) { return (p0 - (1.0)); }
static double f155(double p0) { return (p0 + (1.0)); }
static double f156(double p0) { return (p0 - (1.0)); }
static double f157(double p0) { return (p0 + (1.0)); }
static double f158(double p0) { return (p0 + (1.0)); }
static double f159(double p0) { return (p0 - (1.0)); }
static double f160(double p0) { return (p0 + (1.0)); }
static double f161(double p0) { return (p0 - (1.0)); }
static double f162(double p0) { return (p0 + (1.0)); }
static double f163(double p0) { return (p0 - (1.0)); }
static double f164(double p0) { return (p0 + (1.0)); }
static double f165(double p0) { return (p0 - (1.0)); }
static double f166(double p0) { return (p0 + (1.0)); }
static double f167(double p0) { return (p0 - (1.0)); }
static double f168(double p0) { return (p0 + (1.0)); }
static double f169(double p0) { return (p0 - (1.0)); }
static double f170(double p0) { return (p0 + (1.0)); }
static double f171(double p0) { return (p0 - (1.0)); }
static double f172(double p0) { return (p0 + (1.0)); }
static double f173(double p0) { return (p0 - (1.0)); }
static double f174(double p0) { return (p0 + (1.0)); }
static double f176(double p0) { return (p0 / (1000.0)); }
static double f177(double p0) { return (p0 + (12.0)); }
static double f179(double p0, double p1) { return (p0 - p1); }
static double f181(double p0, double p1) { return (p0 - p1); }
static double f184(double p0, double p1) { return (p0 - p1); }

static double dec(const char *h, int isbool) {
  if (isbool) return h[0] == '1' ? 1.0 : 0.0;
  uint64_t u = strtoull(h, NULL, 16); double d; memcpy(&d, &u, 8); return d;
}
static void out(double v, int isbool) {
  if (isbool) { puts(v != 0.0 ? "t" : "f"); return; }
  if (isnan(v)) { puts("NaN"); return; }
  uint64_t u; memcpy(&u, &v, 8); printf("%016llx\n", (unsigned long long)u);
}
int main(void) {
  char line[1024];
  while (fgets(line, sizeof line, stdin)) {
    char *tok[16]; int n = 0; for (char *s = strtok(line, " \n"); s && n < 16; s = strtok(NULL, " \n")) tok[n++] = s;
    int k = atoi(tok[0]);
    switch (k) {
      case 0: out(f0(dec(tok[1], 0)), 0); break;
      case 1: out(f1(dec(tok[1], 0)), 0); break;
      case 2: out(f2(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 3: out(f3(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 4: out(f4(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 5: out(f5(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 6: out(f6(dec(tok[1], 0)), 1); break;
      case 7: out(f7(dec(tok[1], 0)), 0); break;
      case 8: out(f8(dec(tok[1], 0)), 0); break;
      case 9: out(f9(dec(tok[1], 0)), 0); break;
      case 10: out(f10(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 11: out(f11(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 12: out(f12(dec(tok[1], 0)), 1); break;
      case 13: out(f13(dec(tok[1], 0), dec(tok[2], 0), dec(tok[3], 0)), 1); break;
      case 14: out(f14(dec(tok[1], 0), dec(tok[2], 0), dec(tok[3], 0)), 1); break;
      case 15: out(f15(dec(tok[1], 0), dec(tok[2], 0)), 1); break;
      case 16: out(f16(dec(tok[1], 0)), 0); break;
      case 17: out(f17(dec(tok[1], 0)), 0); break;
      case 18: out(f18(dec(tok[1], 0)), 0); break;
      case 19: out(f19(dec(tok[1], 0)), 0); break;
      case 20: out(f20(dec(tok[1], 0)), 0); break;
      case 21: out(f21(dec(tok[1], 0)), 0); break;
      case 22: out(f22(dec(tok[1], 0)), 0); break;
      case 23: out(f23(dec(tok[1], 0)), 0); break;
      case 24: out(f24(dec(tok[1], 0)), 0); break;
      case 25: out(f25(dec(tok[1], 0)), 0); break;
      case 26: out(f26(dec(tok[1], 0)), 0); break;
      case 27: out(f27(dec(tok[1], 0)), 0); break;
      case 28: out(f28(dec(tok[1], 0)), 0); break;
      case 29: out(f29(dec(tok[1], 0)), 0); break;
      case 30: out(f30(dec(tok[1], 0)), 0); break;
      case 31: out(f31(dec(tok[1], 0)), 0); break;
      case 32: out(f32(dec(tok[1], 0)), 0); break;
      case 33: out(f33(dec(tok[1], 0)), 0); break;
      case 34: out(f34(dec(tok[1], 0)), 0); break;
      case 35: out(f35(dec(tok[1], 0)), 0); break;
      case 36: out(f36(dec(tok[1], 0)), 0); break;
      case 37: out(f37(dec(tok[1], 0)), 0); break;
      case 38: out(f38(dec(tok[1], 0)), 0); break;
      case 39: out(f39(dec(tok[1], 0)), 0); break;
      case 40: out(f40(dec(tok[1], 0)), 0); break;
      case 41: out(f41(dec(tok[1], 0)), 0); break;
      case 42: out(f42(dec(tok[1], 0)), 0); break;
      case 43: out(f43(dec(tok[1], 0)), 0); break;
      case 44: out(f44(dec(tok[1], 0)), 0); break;
      case 45: out(f45(dec(tok[1], 0)), 0); break;
      case 46: out(f46(dec(tok[1], 0)), 0); break;
      case 47: out(f47(dec(tok[1], 0)), 0); break;
      case 48: out(f48(dec(tok[1], 0)), 0); break;
      case 49: out(f49(dec(tok[1], 0)), 0); break;
      case 50: out(f50(dec(tok[1], 0)), 0); break;
      case 51: out(f51(dec(tok[1], 0)), 0); break;
      case 52: out(f52(dec(tok[1], 0)), 0); break;
      case 53: out(f53(dec(tok[1], 0)), 0); break;
      case 54: out(f54(dec(tok[1], 0)), 0); break;
      case 55: out(f55(dec(tok[1], 0)), 0); break;
      case 56: out(f56(dec(tok[1], 0)), 0); break;
      case 57: out(f57(dec(tok[1], 0)), 0); break;
      case 58: out(f58(dec(tok[1], 0)), 0); break;
      case 59: out(f59(dec(tok[1], 0)), 0); break;
      case 60: out(f60(dec(tok[1], 0)), 0); break;
      case 61: out(f61(dec(tok[1], 0)), 0); break;
      case 62: out(f62(dec(tok[1], 0)), 0); break;
      case 63: out(f63(dec(tok[1], 0)), 0); break;
      case 64: out(f64(dec(tok[1], 0)), 0); break;
      case 65: out(f65(dec(tok[1], 0)), 0); break;
      case 66: out(f66(dec(tok[1], 0)), 0); break;
      case 67: out(f67(dec(tok[1], 0)), 0); break;
      case 68: out(f68(dec(tok[1], 0)), 0); break;
      case 69: out(f69(dec(tok[1], 0)), 0); break;
      case 70: out(f70(dec(tok[1], 0)), 0); break;
      case 71: out(f71(dec(tok[1], 0)), 0); break;
      case 72: out(f72(dec(tok[1], 0)), 0); break;
      case 73: out(f73(dec(tok[1], 0)), 0); break;
      case 74: out(f74(dec(tok[1], 0)), 0); break;
      case 75: out(f75(dec(tok[1], 0)), 0); break;
      case 76: out(f76(dec(tok[1], 0)), 0); break;
      case 77: out(f77(dec(tok[1], 0)), 0); break;
      case 78: out(f78(dec(tok[1], 0)), 0); break;
      case 79: out(f79(dec(tok[1], 0)), 0); break;
      case 80: out(f80(dec(tok[1], 0)), 0); break;
      case 81: out(f81(dec(tok[1], 0)), 0); break;
      case 82: out(f82(dec(tok[1], 0)), 0); break;
      case 83: out(f83(dec(tok[1], 0)), 0); break;
      case 84: out(f84(dec(tok[1], 0)), 0); break;
      case 85: out(f85(dec(tok[1], 0)), 0); break;
      case 86: out(f86(dec(tok[1], 0)), 0); break;
      case 87: out(f87(dec(tok[1], 0)), 0); break;
      case 88: out(f88(dec(tok[1], 0)), 0); break;
      case 89: out(f89(dec(tok[1], 0)), 0); break;
      case 90: out(f90(dec(tok[1], 0)), 0); break;
      case 91: out(f91(dec(tok[1], 0)), 0); break;
      case 92: out(f92(dec(tok[1], 0)), 0); break;
      case 93: out(f93(dec(tok[1], 0)), 0); break;
      case 94: out(f94(dec(tok[1], 0)), 0); break;
      case 95: out(f95(dec(tok[1], 0)), 0); break;
      case 96: out(f96(dec(tok[1], 0)), 0); break;
      case 97: out(f97(dec(tok[1], 0)), 0); break;
      case 98: out(f98(dec(tok[1], 0)), 0); break;
      case 99: out(f99(dec(tok[1], 0)), 0); break;
      case 100: out(f100(dec(tok[1], 0)), 0); break;
      case 101: out(f101(dec(tok[1], 0)), 0); break;
      case 102: out(f102(dec(tok[1], 0)), 0); break;
      case 103: out(f103(dec(tok[1], 0)), 0); break;
      case 104: out(f104(dec(tok[1], 0)), 0); break;
      case 105: out(f105(dec(tok[1], 0)), 1); break;
      case 106: out(f106(dec(tok[1], 0)), 0); break;
      case 107: out(f107(dec(tok[1], 0)), 0); break;
      case 108: out(f108(dec(tok[1], 0)), 0); break;
      case 109: out(f109(dec(tok[1], 0)), 0); break;
      case 110: out(f110(dec(tok[1], 0)), 0); break;
      case 111: out(f111(dec(tok[1], 0)), 0); break;
      case 112: out(f112(dec(tok[1], 0)), 0); break;
      case 113: out(f113(dec(tok[1], 0)), 0); break;
      case 114: out(f114(dec(tok[1], 0)), 0); break;
      case 115: out(f115(dec(tok[1], 0)), 0); break;
      case 116: out(f116(dec(tok[1], 0)), 0); break;
      case 117: out(f117(dec(tok[1], 0)), 0); break;
      case 118: out(f118(dec(tok[1], 0)), 0); break;
      case 119: out(f119(dec(tok[1], 0)), 0); break;
      case 120: out(f120(dec(tok[1], 0)), 0); break;
      case 121: out(f121(dec(tok[1], 0)), 0); break;
      case 122: out(f122(dec(tok[1], 0)), 0); break;
      case 123: out(f123(dec(tok[1], 0)), 0); break;
      case 124: out(f124(dec(tok[1], 0)), 0); break;
      case 125: out(f125(dec(tok[1], 0)), 0); break;
      case 126: out(f126(dec(tok[1], 0)), 0); break;
      case 127: out(f127(dec(tok[1], 0)), 0); break;
      case 128: out(f128(dec(tok[1], 0)), 0); break;
      case 129: out(f129(dec(tok[1], 0)), 0); break;
      case 130: out(f130(dec(tok[1], 0)), 0); break;
      case 131: out(f131(dec(tok[1], 0)), 0); break;
      case 132: out(f132(dec(tok[1], 0)), 0); break;
      case 133: out(f133(dec(tok[1], 0)), 0); break;
      case 134: out(f134(dec(tok[1], 0)), 0); break;
      case 135: out(f135(dec(tok[1], 0)), 0); break;
      case 136: out(f136(dec(tok[1], 0)), 0); break;
      case 137: out(f137(dec(tok[1], 0)), 0); break;
      case 138: out(f138(dec(tok[1], 0)), 0); break;
      case 139: out(f139(dec(tok[1], 0)), 0); break;
      case 140: out(f140(dec(tok[1], 0)), 0); break;
      case 141: out(f141(dec(tok[1], 0)), 0); break;
      case 142: out(f142(dec(tok[1], 0)), 0); break;
      case 143: out(f143(dec(tok[1], 0)), 0); break;
      case 144: out(f144(dec(tok[1], 0)), 0); break;
      case 145: out(f145(dec(tok[1], 0)), 0); break;
      case 146: out(f146(dec(tok[1], 0)), 0); break;
      case 147: out(f147(dec(tok[1], 0)), 0); break;
      case 148: out(f148(dec(tok[1], 0)), 0); break;
      case 149: out(f149(dec(tok[1], 0)), 0); break;
      case 150: out(f150(dec(tok[1], 0)), 0); break;
      case 151: out(f151(dec(tok[1], 0)), 0); break;
      case 152: out(f152(dec(tok[1], 0)), 0); break;
      case 153: out(f153(dec(tok[1], 0)), 0); break;
      case 154: out(f154(dec(tok[1], 0)), 0); break;
      case 155: out(f155(dec(tok[1], 0)), 0); break;
      case 156: out(f156(dec(tok[1], 0)), 0); break;
      case 157: out(f157(dec(tok[1], 0)), 0); break;
      case 158: out(f158(dec(tok[1], 0)), 0); break;
      case 159: out(f159(dec(tok[1], 0)), 0); break;
      case 160: out(f160(dec(tok[1], 0)), 0); break;
      case 161: out(f161(dec(tok[1], 0)), 0); break;
      case 162: out(f162(dec(tok[1], 0)), 0); break;
      case 163: out(f163(dec(tok[1], 0)), 0); break;
      case 164: out(f164(dec(tok[1], 0)), 0); break;
      case 165: out(f165(dec(tok[1], 0)), 0); break;
      case 166: out(f166(dec(tok[1], 0)), 0); break;
      case 167: out(f167(dec(tok[1], 0)), 0); break;
      case 168: out(f168(dec(tok[1], 0)), 0); break;
      case 169: out(f169(dec(tok[1], 0)), 0); break;
      case 170: out(f170(dec(tok[1], 0)), 0); break;
      case 171: out(f171(dec(tok[1], 0)), 0); break;
      case 172: out(f172(dec(tok[1], 0)), 0); break;
      case 173: out(f173(dec(tok[1], 0)), 0); break;
      case 174: out(f174(dec(tok[1], 0)), 0); break;
      case 176: out(f176(dec(tok[1], 0)), 0); break;
      case 177: out(f177(dec(tok[1], 0)), 0); break;
      case 179: out(f179(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 181: out(f181(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
      case 184: out(f184(dec(tok[1], 0), dec(tok[2], 0)), 0); break;
    }
  }
  return 0;
}
