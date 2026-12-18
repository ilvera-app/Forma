import math, sys, struct
def jsdiv(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        if a == 0 or a != a: return float("nan")
        return math.copysign(float("inf"), a) * math.copysign(1.0, b)
def jsmod(a, b):
    if b == 0 or a != a or b != b or math.isinf(a): return float("nan")
    if math.isinf(b): return a
    return math.fmod(a, b)
def f0(p0):
    return (p0 - 1.0)
def f1(p0):
    return (p0 + 1.0)
def f2(p0, p1):
    return (p0 - p1)
def f3(p0, p1):
    return (p0 - p1)
def f4(p0, p1):
    return (p0 - p1)
def f5(p0, p1):
    return (p0 - p1)
def f6(p0):
    return (True if (jsmod(p0, 400.0) == 0.0) else ((jsmod(p0, 100.0) != 0.0) if (jsmod(p0, 4.0) == 0.0) else False))
def f7(p0):
    return (p0 - 1.0)
def f8(p0):
    return (p0 - 1.0)
def f9(p0):
    return (7.0 if (p0 == 0.0) else p0)
def f10(p0, p1):
    return (p1 - p0)
def f11(p0, p1):
    return (p0 - p1)
def f12(p0):
    return (True if (jsmod(p0, 400.0) == 0.0) else ((jsmod(p0, 100.0) != 0.0) if (jsmod(p0, 4.0) == 0.0) else False))
def f13(p0, p1, p2):
    return ((p2 <= 6.0) if ((p2 >= 0.0) if ((p1 <= 53.0) if (p1 >= 1.0) else False) else False) else False)
def f14(p0, p1, p2):
    return (((p2 == 0.0) if (p1 == 0.0) else False) if (p0 == 24.0) else ((p0 < 25.0) if ((p0 >= 0.0) if ((p1 < 60.0) if ((p1 >= 0.0) if ((p2 < 60.0) if (p2 >= 0.0) else False) else False) else False) else False) else False))
def f15(p0, p1):
    return ((p1 <= 59.0) if (p1 >= 0.0) else False)
def f16(p0):
    return (p0 - 1.0)
def f17(p0):
    return (p0 + 1.0)
def f18(p0):
    return (p0 - 1.0)
def f19(p0):
    return (p0 + 1.0)
def f20(p0):
    return (p0 - 1.0)
def f21(p0):
    return (p0 + 1.0)
def f22(p0):
    return (p0 - 1.0)
def f23(p0):
    return (p0 + 1.0)
def f24(p0):
    return (p0 - 1.0)
def f25(p0):
    return (p0 + 1.0)
def f26(p0):
    return (p0 - 1.0)
def f27(p0):
    return (p0 + 1.0)
def f28(p0):
    return (p0 - 1.0)
def f29(p0):
    return (p0 + 1.0)
def f30(p0):
    return (p0 - 1.0)
def f31(p0):
    return (p0 + 1.0)
def f32(p0):
    return (p0 - 1.0)
def f33(p0):
    return (p0 + 1.0)
def f34(p0):
    return (p0 - 1.0)
def f35(p0):
    return (p0 + 1.0)
def f36(p0):
    return (p0 - 1.0)
def f37(p0):
    return (p0 + 1.0)
def f38(p0):
    return (p0 - 1.0)
def f39(p0):
    return (p0 + 1.0)
def f40(p0):
    return (p0 - 1.0)
def f41(p0):
    return (p0 + 1.0)
def f42(p0):
    return (p0 - 1.0)
def f43(p0):
    return (p0 + 1.0)
def f44(p0):
    return (p0 - 1.0)
def f45(p0):
    return (p0 + 1.0)
def f46(p0):
    return (p0 - 1.0)
def f47(p0):
    return (p0 + 1.0)
def f48(p0):
    return (p0 - 1.0)
def f49(p0):
    return (p0 + 1.0)
def f50(p0):
    return (p0 - 1.0)
def f51(p0):
    return (p0 - 1.0)
def f52(p0):
    return (p0 + 1.0)
def f53(p0):
    return (p0 + 1.0)
def f54(p0):
    return (p0 + 1.0)
def f55(p0):
    return (p0 - 1.0)
def f56(p0):
    return (p0 + 1.0)
def f57(p0):
    return (p0 - 1.0)
def f58(p0):
    return (p0 + 1.0)
def f59(p0):
    return (p0 - 1.0)
def f60(p0):
    return (p0 + 1.0)
def f61(p0):
    return (p0 - 1.0)
def f62(p0):
    return (p0 + 1.0)
def f63(p0):
    return (p0 - 1.0)
def f64(p0):
    return (p0 + 1.0)
def f65(p0):
    return (p0 - 1.0)
def f66(p0):
    return (p0 + 1.0)
def f67(p0):
    return (p0 - 1.0)
def f68(p0):
    return (p0 + 1.0)
def f69(p0):
    return (p0 - 1.0)
def f70(p0):
    return (p0 + 1.0)
def f71(p0):
    return (p0 - 1.0)
def f72(p0):
    return (p0 + 1.0)
def f73(p0):
    return (p0 - 1.0)
def f74(p0):
    return (p0 + 1.0)
def f75(p0):
    return (p0 - 1.0)
def f76(p0):
    return (p0 + 1.0)
def f77(p0):
    return (p0 - 1.0)
def f78(p0):
    return (p0 + 1.0)
def f79(p0):
    return (p0 - 1.0)
def f80(p0):
    return (p0 + 1.0)
def f81(p0):
    return (p0 - 1.0)
def f82(p0):
    return (p0 + 1.0)
def f83(p0):
    return (p0 - 1.0)
def f84(p0):
    return (p0 + 1.0)
def f85(p0):
    return (p0 - 1.0)
def f86(p0):
    return (p0 + 1.0)
def f87(p0):
    return (p0 - 1.0)
def f88(p0):
    return (p0 + 1.0)
def f89(p0):
    return (p0 - 1.0)
def f90(p0):
    return (p0 + 1.0)
def f91(p0):
    return (p0 + 1.0)
def f92(p0):
    return (p0 + 1.0)
def f93(p0):
    return (p0 - 1.0)
def f94(p0):
    return (p0 + 1.0)
def f95(p0):
    return (p0 - 1.0)
def f96(p0):
    return (p0 + 1.0)
def f97(p0):
    return (p0 - 1.0)
def f98(p0):
    return (p0 + 1.0)
def f99(p0):
    return (p0 - 1.0)
def f100(p0):
    return (p0 + 1.0)
def f101(p0):
    return (p0 - 1.0)
def f102(p0):
    return (p0 + 1.0)
def f103(p0):
    return (p0 - 1.0)
def f104(p0):
    return (p0 + 1.0)
def f105(p0):
    return (True if (jsmod(p0, 10.0) == 0.0) else ((p0 < 20.0) if (p0 > 10.0) else False))
def f106(p0):
    return (p0 - 1.0)
def f107(p0):
    return (p0 + 1.0)
def f108(p0):
    return (p0 - 1.0)
def f109(p0):
    return (p0 + 1.0)
def f110(p0):
    return (p0 - 1.0)
def f111(p0):
    return (p0 + 1.0)
def f112(p0):
    return (p0 - 1.0)
def f113(p0):
    return (p0 + 1.0)
def f114(p0):
    return (p0 - 1.0)
def f115(p0):
    return (p0 + 1.0)
def f116(p0):
    return (p0 - 1.0)
def f117(p0):
    return (p0 + 1.0)
def f118(p0):
    return (p0 - 1.0)
def f119(p0):
    return (p0 + 1.0)
def f120(p0):
    return (p0 - 1.0)
def f121(p0):
    return (p0 + 1.0)
def f122(p0):
    return (p0 - 1.0)
def f123(p0):
    return (p0 + 1.0)
def f124(p0):
    return (p0 - 1.0)
def f125(p0):
    return (p0 + 1.0)
def f126(p0):
    return (p0 - 1.0)
def f127(p0):
    return (p0 + 1.0)
def f128(p0):
    return (p0 - 1.0)
def f129(p0):
    return (p0 + 1.0)
def f130(p0):
    return (p0 - 1.0)
def f131(p0):
    return (p0 + 1.0)
def f132(p0):
    return (p0 - 1.0)
def f133(p0):
    return (p0 + 1.0)
def f134(p0):
    return (p0 - 1.0)
def f135(p0):
    return (p0 + 1.0)
def f136(p0):
    return (p0 - 1.0)
def f137(p0):
    return (p0 + 1.0)
def f138(p0):
    return (p0 - 1.0)
def f139(p0):
    return (p0 + 1.0)
def f140(p0):
    return (p0 - 1.0)
def f141(p0):
    return (p0 + 1.0)
def f142(p0):
    return (p0 - 1.0)
def f143(p0):
    return (p0 + 1.0)
def f144(p0):
    return (p0 - 1.0)
def f145(p0):
    return (p0 + 1.0)
def f146(p0):
    return (p0 - 1.0)
def f147(p0):
    return (p0 + 1.0)
def f148(p0):
    return (p0 - 1.0)
def f149(p0):
    return (p0 + 1.0)
def f150(p0):
    return (p0 - 1.0)
def f151(p0):
    return (p0 + 1.0)
def f152(p0):
    return (p0 - 1.0)
def f153(p0):
    return (p0 + 1.0)
def f154(p0):
    return (p0 - 1.0)
def f155(p0):
    return (p0 + 1.0)
def f156(p0):
    return (p0 - 1.0)
def f157(p0):
    return (p0 + 1.0)
def f158(p0):
    return (p0 + 1.0)
def f159(p0):
    return (p0 - 1.0)
def f160(p0):
    return (p0 + 1.0)
def f161(p0):
    return (p0 - 1.0)
def f162(p0):
    return (p0 + 1.0)
def f163(p0):
    return (p0 - 1.0)
def f164(p0):
    return (p0 + 1.0)
def f165(p0):
    return (p0 - 1.0)
def f166(p0):
    return (p0 + 1.0)
def f167(p0):
    return (p0 - 1.0)
def f168(p0):
    return (p0 + 1.0)
def f169(p0):
    return (p0 - 1.0)
def f170(p0):
    return (p0 + 1.0)
def f171(p0):
    return (p0 - 1.0)
def f172(p0):
    return (p0 + 1.0)
def f173(p0):
    return (p0 - 1.0)
def f174(p0):
    return (p0 + 1.0)
def f176(p0):
    return jsdiv(p0, 1000.0)
def f177(p0):
    return (p0 + 12.0)
def f179(p0, p1):
    return (p0 - p1)
def f181(p0, p1):
    return (p0 - p1)
def f184(p0, p1):
    return (p0 - p1)

def fmt(v, isbool):
    if isbool: return "t" if v else "f"
    if v != v: return "NaN"
    return struct.pack(">d", v).hex()
def dec(h, isbool):
    return bool(int(h)) if isbool else struct.unpack(">d", bytes.fromhex(h))[0]
F = {0: f0, 1: f1, 2: f2, 3: f3, 4: f4, 5: f5, 6: f6, 7: f7, 8: f8, 9: f9, 10: f10, 11: f11, 12: f12, 13: f13, 14: f14, 15: f15, 16: f16, 17: f17, 18: f18, 19: f19, 20: f20, 21: f21, 22: f22, 23: f23, 24: f24, 25: f25, 26: f26, 27: f27, 28: f28, 29: f29, 30: f30, 31: f31, 32: f32, 33: f33, 34: f34, 35: f35, 36: f36, 37: f37, 38: f38, 39: f39, 40: f40, 41: f41, 42: f42, 43: f43, 44: f44, 45: f45, 46: f46, 47: f47, 48: f48, 49: f49, 50: f50, 51: f51, 52: f52, 53: f53, 54: f54, 55: f55, 56: f56, 57: f57, 58: f58, 59: f59, 60: f60, 61: f61, 62: f62, 63: f63, 64: f64, 65: f65, 66: f66, 67: f67, 68: f68, 69: f69, 70: f70, 71: f71, 72: f72, 73: f73, 74: f74, 75: f75, 76: f76, 77: f77, 78: f78, 79: f79, 80: f80, 81: f81, 82: f82, 83: f83, 84: f84, 85: f85, 86: f86, 87: f87, 88: f88, 89: f89, 90: f90, 91: f91, 92: f92, 93: f93, 94: f94, 95: f95, 96: f96, 97: f97, 98: f98, 99: f99, 100: f100, 101: f101, 102: f102, 103: f103, 104: f104, 105: f105, 106: f106, 107: f107, 108: f108, 109: f109, 110: f110, 111: f111, 112: f112, 113: f113, 114: f114, 115: f115, 116: f116, 117: f117, 118: f118, 119: f119, 120: f120, 121: f121, 122: f122, 123: f123, 124: f124, 125: f125, 126: f126, 127: f127, 128: f128, 129: f129, 130: f130, 131: f131, 132: f132, 133: f133, 134: f134, 135: f135, 136: f136, 137: f137, 138: f138, 139: f139, 140: f140, 141: f141, 142: f142, 143: f143, 144: f144, 145: f145, 146: f146, 147: f147, 148: f148, 149: f149, 150: f150, 151: f151, 152: f152, 153: f153, 154: f154, 155: f155, 156: f156, 157: f157, 158: f158, 159: f159, 160: f160, 161: f161, 162: f162, 163: f163, 164: f164, 165: f165, 166: f166, 167: f167, 168: f168, 169: f169, 170: f170, 171: f171, 172: f172, 173: f173, 174: f174, 176: f176, 177: f177, 179: f179, 181: f181, 184: f184}
BOOLRET = {0: False, 1: False, 2: False, 3: False, 4: False, 5: False, 6: True, 7: False, 8: False, 9: False, 10: False, 11: False, 12: True, 13: True, 14: True, 15: True, 16: False, 17: False, 18: False, 19: False, 20: False, 21: False, 22: False, 23: False, 24: False, 25: False, 26: False, 27: False, 28: False, 29: False, 30: False, 31: False, 32: False, 33: False, 34: False, 35: False, 36: False, 37: False, 38: False, 39: False, 40: False, 41: False, 42: False, 43: False, 44: False, 45: False, 46: False, 47: False, 48: False, 49: False, 50: False, 51: False, 52: False, 53: False, 54: False, 55: False, 56: False, 57: False, 58: False, 59: False, 60: False, 61: False, 62: False, 63: False, 64: False, 65: False, 66: False, 67: False, 68: False, 69: False, 70: False, 71: False, 72: False, 73: False, 74: False, 75: False, 76: False, 77: False, 78: False, 79: False, 80: False, 81: False, 82: False, 83: False, 84: False, 85: False, 86: False, 87: False, 88: False, 89: False, 90: False, 91: False, 92: False, 93: False, 94: False, 95: False, 96: False, 97: False, 98: False, 99: False, 100: False, 101: False, 102: False, 103: False, 104: False, 105: True, 106: False, 107: False, 108: False, 109: False, 110: False, 111: False, 112: False, 113: False, 114: False, 115: False, 116: False, 117: False, 118: False, 119: False, 120: False, 121: False, 122: False, 123: False, 124: False, 125: False, 126: False, 127: False, 128: False, 129: False, 130: False, 131: False, 132: False, 133: False, 134: False, 135: False, 136: False, 137: False, 138: False, 139: False, 140: False, 141: False, 142: False, 143: False, 144: False, 145: False, 146: False, 147: False, 148: False, 149: False, 150: False, 151: False, 152: False, 153: False, 154: False, 155: False, 156: False, 157: False, 158: False, 159: False, 160: False, 161: False, 162: False, 163: False, 164: False, 165: False, 166: False, 167: False, 168: False, 169: False, 170: False, 171: False, 172: False, 173: False, 174: False, 176: False, 177: False, 179: False, 181: False, 184: False}
PT = {0: [False], 1: [False], 2: [False, False], 3: [False, False], 4: [False, False], 5: [False, False], 6: [False], 7: [False], 8: [False], 9: [False], 10: [False, False], 11: [False, False], 12: [False], 13: [False, False, False], 14: [False, False, False], 15: [False, False], 16: [False], 17: [False], 18: [False], 19: [False], 20: [False], 21: [False], 22: [False], 23: [False], 24: [False], 25: [False], 26: [False], 27: [False], 28: [False], 29: [False], 30: [False], 31: [False], 32: [False], 33: [False], 34: [False], 35: [False], 36: [False], 37: [False], 38: [False], 39: [False], 40: [False], 41: [False], 42: [False], 43: [False], 44: [False], 45: [False], 46: [False], 47: [False], 48: [False], 49: [False], 50: [False], 51: [False], 52: [False], 53: [False], 54: [False], 55: [False], 56: [False], 57: [False], 58: [False], 59: [False], 60: [False], 61: [False], 62: [False], 63: [False], 64: [False], 65: [False], 66: [False], 67: [False], 68: [False], 69: [False], 70: [False], 71: [False], 72: [False], 73: [False], 74: [False], 75: [False], 76: [False], 77: [False], 78: [False], 79: [False], 80: [False], 81: [False], 82: [False], 83: [False], 84: [False], 85: [False], 86: [False], 87: [False], 88: [False], 89: [False], 90: [False], 91: [False], 92: [False], 93: [False], 94: [False], 95: [False], 96: [False], 97: [False], 98: [False], 99: [False], 100: [False], 101: [False], 102: [False], 103: [False], 104: [False], 105: [False], 106: [False], 107: [False], 108: [False], 109: [False], 110: [False], 111: [False], 112: [False], 113: [False], 114: [False], 115: [False], 116: [False], 117: [False], 118: [False], 119: [False], 120: [False], 121: [False], 122: [False], 123: [False], 124: [False], 125: [False], 126: [False], 127: [False], 128: [False], 129: [False], 130: [False], 131: [False], 132: [False], 133: [False], 134: [False], 135: [False], 136: [False], 137: [False], 138: [False], 139: [False], 140: [False], 141: [False], 142: [False], 143: [False], 144: [False], 145: [False], 146: [False], 147: [False], 148: [False], 149: [False], 150: [False], 151: [False], 152: [False], 153: [False], 154: [False], 155: [False], 156: [False], 157: [False], 158: [False], 159: [False], 160: [False], 161: [False], 162: [False], 163: [False], 164: [False], 165: [False], 166: [False], 167: [False], 168: [False], 169: [False], 170: [False], 171: [False], 172: [False], 173: [False], 174: [False], 176: [False], 177: [False], 179: [False, False], 181: [False, False], 184: [False, False]}
for line in sys.stdin:
    p = line.split()
    k = int(p[0]); a = [dec(h, b) for h, b in zip(p[1:], PT[k])]
    print(fmt(F[k](*a), BOOLRET[k]))
