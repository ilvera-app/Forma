//! fdlibm sin / cos / tan / asin / acos (V8 uses these exact algorithms, so the last bit agrees with node).
//! Arguments with |x| > about 1.6e6 (needs the big-argument reduction) fall back to the platform libm.
fn hi(x: f64) -> i32 {
    (x.to_bits() >> 32) as u32 as i32
}
fn lo(x: f64) -> u32 {
    x.to_bits() as u32
}
fn with_lo(x: f64, l: u32) -> f64 {
    f64::from_bits((x.to_bits() & 0xffff_ffff_0000_0000) | l as u64)
}
fn with_hi(h: u32, l: u32) -> f64 {
    f64::from_bits(((h as u64) << 32) | l as u64)
}

fn k_sin(x: f64, y: f64, iy: i32) -> f64 {
    const S1: f64 = -1.66666666666666324348e-01;
    const S2: f64 = 8.33333333332248946124e-03;
    const S3: f64 = -1.98412698298579493134e-04;
    const S4: f64 = 2.75573137070700676789e-06;
    const S5: f64 = -2.50507602534068634195e-08;
    const S6: f64 = 1.58969099521155010221e-10;
    let ix = hi(x) & 0x7fffffff;
    if ix < 0x3e400000 && x as i32 == 0 {
        return x;
    }
    let z = x * x;
    let v = z * x;
    let r = S2 + z * (S3 + z * (S4 + z * (S5 + z * S6)));
    if iy == 0 {
        x + v * (S1 + z * r)
    } else {
        x - ((z * (0.5 * y - v * r) - y) - v * S1)
    }
}
fn k_cos(x: f64, y: f64) -> f64 {
    const C1: f64 = 4.16666666666666019037e-02;
    const C2: f64 = -1.38888888888741095749e-03;
    const C3: f64 = 2.48015872894767294178e-05;
    const C4: f64 = -2.75573143513906633035e-07;
    const C5: f64 = 2.08757232129817482790e-09;
    const C6: f64 = -1.13596475577881948265e-11;
    let ix = hi(x) & 0x7fffffff;
    if ix < 0x3e400000 && x as i32 == 0 {
        return 1.0;
    }
    let z = x * x;
    let r = z * (C1 + z * (C2 + z * (C3 + z * (C4 + z * (C5 + z * C6)))));
    if ix < 0x3FD33333 {
        1.0 - (0.5 * z - (z * r - x * y))
    } else {
        let qx = if ix > 0x3fe90000 { 0.28125 } else { with_hi((ix - 0x00200000) as u32, 0) };
        let hz = 0.5 * z - qx;
        let a = 1.0 - qx;
        a - (hz - (z * r - x * y))
    }
}
fn k_tan(x0: f64, y0: f64, iy: i32) -> f64 {
    const T: [f64; 13] = [
        3.33333333333334091986e-01,
        1.33333333333201242699e-01,
        5.39682539762260521377e-02,
        2.18694882948595424599e-02,
        8.86323982359930005737e-03,
        3.59207910759131235356e-03,
        1.45620945432529025516e-03,
        5.88041240820264096874e-04,
        2.46463134818469906812e-04,
        7.81794442939557092300e-05,
        7.14072491382608190305e-05,
        -1.85586374855275456654e-05,
        2.59073051863633712884e-05,
    ];
    const PIO4: f64 = 7.85398163397448278999e-01;
    const PIO4LO: f64 = 3.06161699786838301793e-17;
    let (mut x, mut y) = (x0, y0);
    let hx = hi(x);
    let ix = hx & 0x7fffffff;
    if ix < 0x3e300000 && x as i32 == 0 {
        if ((ix as u32 | lo(x)) | (iy + 1) as u32) == 0 {
            return 1.0 / x.abs();
        } else if iy == 1 {
            return x;
        } else {
            let w = x + y;
            let z = with_lo(w, 0);
            let v = y - (z - x);
            let t = -1.0 / w;
            let a = with_lo(t, 0);
            let s = 1.0 + a * z;
            return a + t * (s + a * v);
        }
    }
    if ix >= 0x3FE59428 {
        if hx < 0 {
            x = -x;
            y = -y;
        }
        let z = PIO4 - x;
        let w = PIO4LO - y;
        x = z + w;
        y = 0.0;
    }
    let z = x * x;
    let w = z * z;
    let mut r = T[1] + w * (T[3] + w * (T[5] + w * (T[7] + w * (T[9] + w * T[11]))));
    let v = z * (T[2] + w * (T[4] + w * (T[6] + w * (T[8] + w * (T[10] + w * T[12])))));
    let s = z * x;
    r = y + z * (s * (r + v) + y);
    r += T[0] * s;
    let w = x + r;
    if ix >= 0x3FE59428 {
        let v = iy as f64;
        return (1 - ((hx >> 30) & 2)) as f64 * (v - 2.0 * (x - (w * w / (w + v) - r)));
    }
    if iy == 1 {
        w
    } else {
        let z = with_lo(w, 0);
        let v = r - (z - x);
        let t = -1.0 / w;
        let a = with_lo(t, 0);
        let s = 1.0 + a * z;
        a + t * (s + a * v)
    }
}
/// returns (n, y0, y1) or None when |x| is too big for the medium reduction
fn rem_pio2(x: f64) -> Option<(i32, f64, f64)> {
    const INVPIO2: f64 = 6.36619772367581382433e-01;
    const PIO2_1: f64 = 1.57079632673412561417e+00;
    const PIO2_1T: f64 = 6.07710050650619224932e-11;
    const PIO2_2: f64 = 6.07710050630396597660e-11;
    const PIO2_2T: f64 = 2.02226624879595063154e-21;
    const PIO2_3: f64 = 2.02226624871116645580e-21;
    const PIO2_3T: f64 = 8.47842766036889956997e-32;
    let hx = hi(x);
    let ix = hx & 0x7fffffff;
    if ix <= 0x3fe921fb {
        return Some((0, x, 0.0));
    }
    if ix < 0x4002d97c {
        if hx > 0 {
            let mut z = x - PIO2_1;
            let (y0, y1);
            if ix != 0x3ff921fb {
                y0 = z - PIO2_1T;
                y1 = (z - y0) - PIO2_1T;
            } else {
                z -= PIO2_2;
                y0 = z - PIO2_2T;
                y1 = (z - y0) - PIO2_2T;
            }
            return Some((1, y0, y1));
        } else {
            let mut z = x + PIO2_1;
            let (y0, y1);
            if ix != 0x3ff921fb {
                y0 = z + PIO2_1T;
                y1 = (z - y0) + PIO2_1T;
            } else {
                z += PIO2_2;
                y0 = z + PIO2_2T;
                y1 = (z - y0) + PIO2_2T;
            }
            return Some((-1, y0, y1));
        }
    }
    if ix <= 0x413921fb {
        let t = x.abs();
        let n = (t * INVPIO2 + 0.5) as i32;
        let fnn = n as f64;
        let mut r = t - fnn * PIO2_1;
        let mut w = fnn * PIO2_1T;
        let j = ix >> 20;
        let mut y0 = r - w;
        let i = j - ((hi(y0) >> 20) & 0x7ff);
        if i > 16 {
            let t2 = r;
            w = fnn * PIO2_2;
            r = t2 - w;
            w = fnn * PIO2_2T - ((t2 - r) - w);
            y0 = r - w;
            let i = j - ((hi(y0) >> 20) & 0x7ff);
            if i > 49 {
                let t3 = r;
                w = fnn * PIO2_3;
                r = t3 - w;
                w = fnn * PIO2_3T - ((t3 - r) - w);
                y0 = r - w;
            }
        }
        let y1 = (r - y0) - w;
        if hx < 0 {
            return Some((-n, -y0, -y1));
        }
        return Some((n, y0, y1));
    }
    None
}
pub fn sin(x: f64) -> f64 {
    let ix = hi(x) & 0x7fffffff;
    if ix <= 0x3fe921fb {
        return k_sin(x, 0.0, 0);
    }
    if ix >= 0x7ff00000 {
        return f64::NAN;
    }
    match rem_pio2(x) {
        Some((n, y0, y1)) => match n & 3 {
            0 => k_sin(y0, y1, 1),
            1 => k_cos(y0, y1),
            2 => -k_sin(y0, y1, 1),
            _ => -k_cos(y0, y1),
        },
        None => { let (n, y0, y1) = rem_pio2_big(x); match n & 3 { 0 => k_sin(y0, y1, 1), 1 => k_cos(y0, y1), 2 => -k_sin(y0, y1, 1), _ => -k_cos(y0, y1) } }
    }
}
pub fn cos(x: f64) -> f64 {
    let ix = hi(x) & 0x7fffffff;
    if ix <= 0x3fe921fb {
        return k_cos(x, 0.0);
    }
    if ix >= 0x7ff00000 {
        return f64::NAN;
    }
    match rem_pio2(x) {
        Some((n, y0, y1)) => match n & 3 {
            0 => k_cos(y0, y1),
            1 => -k_sin(y0, y1, 1),
            2 => -k_cos(y0, y1),
            _ => k_sin(y0, y1, 1),
        },
        None => { let (n, y0, y1) = rem_pio2_big(x); match n & 3 { 0 => k_cos(y0, y1), 1 => -k_sin(y0, y1, 1), 2 => -k_cos(y0, y1), _ => k_sin(y0, y1, 1) } }
    }
}
pub fn tan(x: f64) -> f64 {
    let ix = hi(x) & 0x7fffffff;
    if ix <= 0x3fe921fb {
        return k_tan(x, 0.0, 1);
    }
    if ix >= 0x7ff00000 {
        return f64::NAN;
    }
    match rem_pio2(x) {
        Some((n, y0, y1)) => k_tan(y0, y1, 1 - ((n & 1) << 1)),
        None => { let (n, y0, y1) = rem_pio2_big(x); k_tan(y0, y1, 1 - ((n & 1) << 1)) }
    }
}
const PIO2_HI: f64 = 1.57079632679489655800e+00;
const PIO2_LO: f64 = 6.12323399573676603587e-17;
const PIO4_HI: f64 = 7.85398163397448278999e-01;
const PS: [f64; 6] = [1.66666666666666657415e-01, -3.25565818622400915405e-01, 2.01212532134862925881e-01, -4.00555345006794114027e-02, 7.91534994289814532176e-04, 3.47933107596021167570e-05];
const QS: [f64; 4] = [-2.40339491173441421878e+00, 2.02094576023350569471e+00, -6.88283971605453293030e-01, 7.70381505559019352791e-02];
fn pq(t: f64) -> (f64, f64) {
    let p = t * (PS[0] + t * (PS[1] + t * (PS[2] + t * (PS[3] + t * (PS[4] + t * PS[5])))));
    let q = 1.0 + t * (QS[0] + t * (QS[1] + t * (QS[2] + t * QS[3])));
    (p, q)
}
pub fn asin(x: f64) -> f64 {
    let hx = hi(x);
    let ix = hx & 0x7fffffff;
    if ix >= 0x3ff00000 {
        if ((ix - 0x3ff00000) as u32 | lo(x)) == 0 {
            return x * PIO2_HI + x * PIO2_LO;
        }
        return f64::NAN;
    } else if ix < 0x3fe00000 {
        if ix < 0x3e400000 && 1e300 + x > 1.0 {
            return x;
        }
        let t = x * x;
        let (p, q) = pq(t);
        let w = p / q;
        return x + x * w;
    }
    let w = 1.0 - x.abs();
    let t = w * 0.5;
    let (p, q) = pq(t);
    let s = t.sqrt();
    let t = if ix >= 0x3FEF3333 {
        let w = p / q;
        PIO2_HI - (2.0 * (s + s * w) - PIO2_LO)
    } else {
        let w = with_lo(s, 0);
        let c = (t - w * w) / (s + w);
        let r = p / q;
        let p = 2.0 * s * r - (PIO2_LO - 2.0 * c);
        let q = PIO4_HI - 2.0 * w;
        PIO4_HI - (p - q)
    };
    if hx > 0 {
        t
    } else {
        -t
    }
}
pub fn acos(x: f64) -> f64 {
    const PI: f64 = 3.14159265358979311600e+00;
    let hx = hi(x);
    let ix = hx & 0x7fffffff;
    if ix >= 0x3ff00000 {
        if ((ix - 0x3ff00000) as u32 | lo(x)) == 0 {
            return if hx > 0 { 0.0 } else { PI + 2.0 * PIO2_LO };
        }
        return f64::NAN;
    }
    if ix < 0x3fe00000 {
        if ix <= 0x3c600000 {
            return PIO2_HI + PIO2_LO;
        }
        let z = x * x;
        let (p, q) = pq(z);
        let r = p / q;
        return PIO2_HI - (x - (PIO2_LO - x * r));
    } else if hx < 0 {
        let z = (1.0 + x) * 0.5;
        let (p, q) = pq(z);
        let s = z.sqrt();
        let r = p / q;
        let w = r * s - PIO2_LO;
        return PI - 2.0 * (s + w);
    }
    let z = (1.0 - x) * 0.5;
    let s = z.sqrt();
    let df = with_lo(s, 0);
    let c = (z - df * df) / (s + df);
    let (p, q) = pq(z);
    let r = p / q;
    let w = r * s + c;
    2.0 * (df + w)
}

// ---- big-argument reduction (fdlibm __kernel_rem_pio2, prec 2), table generated from 2/pi with exact integer arithmetic
const TWO_OVER_PI: [i32; 66] = [0xA2F983, 0x6E4E44, 0x1529FC, 0x2757D1, 0xF534DD, 0xC0DB62, 0x95993C, 0x439041, 0xFE5163, 0xABDEBB, 0xC561B7, 0x246E3A, 0x424DD2, 0xE00649, 0x2EEA09, 0xD1921C, 0xFE1DEB, 0x1CB129, 0xA73EE8, 0x8235F5, 0x2EBB44, 0x84E99C, 0x7026B4, 0x5F7E41, 0x3991D6, 0x398353, 0x39F49C, 0x845F8B, 0xBDF928, 0x3B1FF8, 0x97FFDE, 0x5980F, 0xEF2F11, 0x8B5A0A, 0x6D1F6D, 0x367ECF, 0x27CB09, 0xB74F46, 0x3F669E, 0x5FEA2D, 0x7527BA, 0xC7EBE5, 0xF17B3D, 0x739F7, 0x8A5292, 0xEA6BFB, 0x5FB11F, 0x8D5D08, 0x560330, 0x46FC7B, 0x6BABF0, 0xCFBC20, 0x9AF436, 0x1DA9E3, 0x91615E, 0xE61B08, 0x659985, 0x5F14A0, 0x68408D, 0xFFD880, 0x4D7327, 0x310606, 0x1556CA, 0x73A8C9, 0x60E27B, 0xC08C6B];
const PIO2_TAB: [f64; 8] = [1.57079625129699707031e+00, 7.54978941586159635335e-08, 5.39030252995776476554e-15, 3.28200341580791294123e-22, 1.27065575308067607349e-29, 1.22933308981111328932e-36, 2.73370053816464559624e-44, 2.16741683877804819444e-51];
fn scalbn(x: f64, n: i32) -> f64 {
    // exact for the ranges used here (no subnormal results)
    let mut y = x; let mut n = n;
    while n > 1000 { y *= 2f64.powi(1000); n -= 1000; }
    while n < -1000 { y *= 2f64.powi(-1000); n += 1000; }
    y * 2f64.powi(n)
}
fn kernel_rem_pio2(x: &[f64], e0: i32, nx: usize) -> (i32, f64, f64) {
    const TWO24: f64 = 1.67772160000000000000e+07;
    const TWON24: f64 = 5.96046447753906250000e-08;
    let jk: i32 = 4; let jp = jk;
    let jx = nx as i32 - 1;
    let mut jv = (e0 - 3) / 24; if jv < 0 { jv = 0; }
    let mut q0 = e0 - 24 * (jv + 1);
    let mut f = [0f64; 20]; let mut q = [0f64; 20]; let mut fq = [0f64; 20]; let mut iq = [0i32; 20];
    let mut j = jv - jx; let m = jx + jk;
    for i in 0..=m { f[i as usize] = if j < 0 { 0.0 } else { TWO_OVER_PI[j as usize] as f64 }; j += 1; }
    for i in 0..=jk { let mut fw = 0.0; for j in 0..=jx { fw += x[j as usize] * f[(jx + i - j) as usize]; } q[i as usize] = fw; }
    let mut jz = jk;
    let (mut z, mut n, mut ih);
    loop {
        let mut i = 0usize; let mut j = jz; z = q[jz as usize];
        while j > 0 { let fw = ((TWON24 * z) as i32) as f64; iq[i] = (z - TWO24 * fw) as i32; z = q[(j - 1) as usize] + fw; i += 1; j -= 1; }
        z = scalbn(z, q0);
        z -= 8.0 * (z * 0.125).floor();
        n = z as i32; z -= n as f64; ih = 0;
        if q0 > 0 { let i = iq[(jz - 1) as usize] >> (24 - q0); n += i; iq[(jz - 1) as usize] -= i << (24 - q0); ih = iq[(jz - 1) as usize] >> (23 - q0); }
        else if q0 == 0 { ih = iq[(jz - 1) as usize] >> 23; }
        else if z >= 0.5 { ih = 2; }
        if ih > 0 {
            n += 1; let mut carry = 0;
            for i in 0..jz as usize { let j = iq[i]; if carry == 0 { if j != 0 { carry = 1; iq[i] = 0x1000000 - j; } } else { iq[i] = 0xffffff - j; } }
            if q0 > 0 { match q0 { 1 => iq[(jz - 1) as usize] &= 0x7fffff, 2 => iq[(jz - 1) as usize] &= 0x3fffff, _ => {} } }
            if ih == 2 { z = 1.0 - z; if carry != 0 { z -= scalbn(1.0, q0); } }
        }
        if z == 0.0 {
            let mut j = 0; let mut i = jz - 1; while i >= jk { j |= iq[i as usize]; i -= 1; }
            if j == 0 {
                let mut k = 1; while iq[(jk - k) as usize] == 0 { k += 1; }
                for i in (jz + 1)..=(jz + k) {
                    f[(jx + i) as usize] = TWO_OVER_PI[(jv + i) as usize] as f64;
                    let mut fw = 0.0; for j in 0..=jx { fw += x[j as usize] * f[(jx + i - j) as usize]; } q[i as usize] = fw;
                }
                jz += k; continue;
            }
        }
        break;
    }
    if z == 0.0 { jz -= 1; q0 -= 24; while iq[jz as usize] == 0 { jz -= 1; q0 -= 24; } }
    else {
        z = scalbn(z, -q0);
        if z >= TWO24 { let fw = ((TWON24 * z) as i32) as f64; iq[jz as usize] = (z - TWO24 * fw) as i32; jz += 1; q0 += 24; iq[jz as usize] = fw as i32; } else { iq[jz as usize] = z as i32; }
    }
    let mut fw = scalbn(1.0, q0);
    let mut i = jz; while i >= 0 { q[i as usize] = fw * iq[i as usize] as f64; fw *= TWON24; i -= 1; }
    let mut i = jz; while i >= 0 { let mut fw = 0.0; let mut k = 0; while k <= jp && k <= jz - i { fw += PIO2_TAB[k as usize] * q[(i + k) as usize]; k += 1; } fq[(jz - i) as usize] = fw; i -= 1; }
    let mut fw = 0.0; let mut i = jz; while i >= 0 { fw += fq[i as usize]; i -= 1; }
    let y0 = if ih == 0 { fw } else { -fw };
    let mut fw2 = fq[0] - fw; for i in 1..=jz as usize { fw2 += fq[i]; }
    let y1 = if ih == 0 { fw2 } else { -fw2 };
    (n & 7, y0, y1)
}
fn rem_pio2_big(x: f64) -> (i32, f64, f64) {
    let hx = hi(x); let ix = hx & 0x7fffffff;
    let e0 = (ix >> 20) - 1046;
    let mut z = with_hi((ix - (e0 << 20)) as u32, lo(x));
    let mut tx = [0f64; 3];
    for t in tx.iter_mut().take(2) { *t = (z as i32) as f64; z = (z - *t) * 16777216.0; }
    tx[2] = z;
    let mut nx = 3; while tx[nx - 1] == 0.0 { nx -= 1; }
    let (n, y0, y1) = kernel_rem_pio2(&tx, e0, nx);
    if hx < 0 { (-n, -y0, -y1) } else { (n, y0, y1) }
}

// ---- fdlibm e_pow.c (what V8 uses for Math.pow)
fn clr_lo(x: f64) -> f64 { f64::from_bits(x.to_bits() & 0xffff_ffff_0000_0000) }
pub fn pow(x: f64, y: f64) -> f64 {
    const BP: [f64; 2] = [1.0, 1.5];
    const DP_H: [f64; 2] = [0.0, 5.84962487220764160156e-01];
    const DP_L: [f64; 2] = [0.0, 1.35003920212974897128e-08];
    const TWO53: f64 = 9007199254740992.0;
    const HUGE: f64 = 1.0e300;
    const TINY: f64 = 1.0e-300;
    const L1: f64 = 5.99999999999994648725e-01;
    const L2: f64 = 4.28571428578550184252e-01;
    const L3: f64 = 3.33333329818377432918e-01;
    const L4: f64 = 2.72728123808534006489e-01;
    const L5: f64 = 2.30660745775561754067e-01;
    const L6: f64 = 2.06975017800338417784e-01;
    const P1: f64 = 1.66666666666666019037e-01;
    const P2: f64 = -2.77777777770155933842e-03;
    const P3: f64 = 6.61375632143793436117e-05;
    const P4: f64 = -1.65339022054652515390e-06;
    const P5: f64 = 4.13813679705723846039e-08;
    const LG2: f64 = 6.93147180559945286227e-01;
    const LG2_H: f64 = 6.93147182464599609375e-01;
    const LG2_L: f64 = -1.90465429995776804525e-09;
    const OVT: f64 = 8.0085662595372944372e-17;
    const CP: f64 = 9.61796693925975554329e-01;
    const CP_H: f64 = 9.61796700954437255859e-01;
    const CP_L: f64 = -7.02846165095275826516e-09;
    const IVLN2: f64 = 1.44269504088896338700e+00;
    const IVLN2_H: f64 = 1.44269502162933349609e+00;
    const IVLN2_L: f64 = 1.92596299112661746887e-08;
    let hx = hi(x); let lx = lo(x); let hy = hi(y); let ly = lo(y);
    let mut ix = hx & 0x7fffffff; let iy = hy & 0x7fffffff;
    if (iy as u32 | ly) == 0 { return 1.0; }
    if ix > 0x7ff00000 || (ix == 0x7ff00000 && lx != 0) || iy > 0x7ff00000 || (iy == 0x7ff00000 && ly != 0) { return x + y; }
    let mut yisint = 0;
    if hx < 0 {
        if iy >= 0x43400000 { yisint = 2; }
        else if iy >= 0x3ff00000 {
            let k = (iy >> 20) - 0x3ff;
            if k > 20 { let j = ly >> (52 - k); if (j << (52 - k)) == ly { yisint = 2 - (j & 1) as i32; } }
            else if ly == 0 { let j = iy >> (20 - k); if (j << (20 - k)) == iy { yisint = 2 - (j & 1); } }
        }
    }
    if ly == 0 {
        if iy == 0x7ff00000 {
            if ((ix - 0x3ff00000) as u32 | lx) == 0 { return y - y; }
            else if ix >= 0x3ff00000 { return if hy >= 0 { y } else { 0.0 }; }
            else { return if hy < 0 { -y } else { 0.0 }; }
        }
        if iy == 0x3ff00000 { return if hy < 0 { 1.0 / x } else { x }; }
        if hy == 0x40000000 { return x * x; }
        if hy == 0x3fe00000 && hx >= 0 { return x.sqrt(); }
    }
    let mut ax = x.abs();
    if lx == 0 && (ix == 0x7ff00000 || ix == 0 || ix == 0x3ff00000) {
        let mut z = ax;
        if hy < 0 { z = 1.0 / z; }
        if hx < 0 {
            if ((ix - 0x3ff00000) | yisint) == 0 { z = (z - z) / (z - z); }
            else if yisint == 1 { z = -z; }
        }
        return z;
    }
    let mut n: i32 = (hx >> 31) + 1;
    if (n | yisint) == 0 { return (x - x) / (x - x); }
    let mut s = 1.0;
    if (n | (yisint - 1)) == 0 { s = -1.0; }
    let (t1, t2);
    if iy > 0x41e00000 {
        if iy > 0x43f00000 {
            if ix <= 0x3fefffff { return if hy < 0 { HUGE * HUGE } else { TINY * TINY }; }
            if ix >= 0x3ff00000 { return if hy > 0 { HUGE * HUGE } else { TINY * TINY }; }
        }
        if ix < 0x3fefffff { return if hy < 0 { s * HUGE * HUGE } else { s * TINY * TINY }; }
        if ix > 0x3ff00000 { return if hy > 0 { s * HUGE * HUGE } else { s * TINY * TINY }; }
        let t = ax - 1.0;
        let w = (t * t) * (0.5 - t * (0.3333333333333333333333 - t * 0.25));
        let u = IVLN2_H * t;
        let v = t * IVLN2_L - w * IVLN2;
        let tt = clr_lo(u + v);
        t1 = tt; t2 = v - (tt - u);
    } else {
        n = 0;
        if ix < 0x00100000 { ax *= TWO53; n -= 53; ix = hi(ax); }
        n += (ix >> 20) - 0x3ff;
        let j = ix & 0x000fffff;
        ix = j | 0x3ff00000;
        let k: usize;
        if j <= 0x3988E { k = 0; } else if j < 0xBB67A { k = 1; } else { k = 0; n += 1; ix -= 0x00100000; }
        ax = with_hi(ix as u32, lo(ax));
        let u = ax - BP[k];
        let v = 1.0 / (ax + BP[k]);
        let ss = u * v;
        let s_h = clr_lo(ss);
        let t_h = with_hi((((ix >> 1) | 0x20000000) + 0x00080000 + ((k as i32) << 18)) as u32, 0);
        let t_l = ax - (t_h - BP[k]);
        let s_l = v * ((u - s_h * t_h) - s_h * t_l);
        let mut s2 = ss * ss;
        let mut r = s2 * s2 * (L1 + s2 * (L2 + s2 * (L3 + s2 * (L4 + s2 * (L5 + s2 * L6)))));
        r += s_l * (s_h + ss);
        s2 = s_h * s_h;
        let t_h = clr_lo(3.0 + s2 + r);
        let t_l = r - ((t_h - 3.0) - s2);
        let u = s_h * t_h;
        let v = s_l * t_h + t_l * ss;
        let p_h = clr_lo(u + v);
        let p_l = v - (p_h - u);
        let z_h = CP_H * p_h;
        let z_l = CP_L * p_h + p_l * CP + DP_L[k];
        let t = n as f64;
        let tt1 = clr_lo(((z_h + z_l) + DP_H[k]) + t);
        t1 = tt1; t2 = z_l - (((tt1 - t) - DP_H[k]) - z_h);
    }
    let y1 = clr_lo(y);
    let mut p_l = (y - y1) * t1 + y * t2;
    let mut p_h = y1 * t1;
    let mut z = p_l + p_h;
    let j = hi(z); let i = lo(z);
    if j >= 0x40900000 {
        if ((j - 0x40900000) as u32 | i) != 0 { return s * HUGE * HUGE; }
        else if p_l + OVT > z - p_h { return s * HUGE * HUGE; }
    } else if (j & 0x7fffffff) >= 0x4090cc00 {
        if ((j as u32).wrapping_sub(0xc090cc00) | i) != 0 { return s * TINY * TINY; }
        else if p_l <= z - p_h { return s * TINY * TINY; }
    }
    let i = j & 0x7fffffff;
    let mut k = (i >> 20) - 0x3ff;
    n = 0;
    if i > 0x3fe00000 {
        n = j + (0x00100000 >> (k + 1));
        k = ((n & 0x7fffffff) >> 20) - 0x3ff;
        let t = with_hi((n & !(0x000fffff >> k)) as u32, 0);
        n = ((n & 0x000fffff) | 0x00100000) >> (20 - k);
        if j < 0 { n = -n; }
        p_h -= t;
    }
    let t = clr_lo(p_l + p_h);
    let u = t * LG2_H;
    let v = (p_l - (t - p_h)) * LG2 + t * LG2_L;
    z = u + v;
    let w = v - (z - u);
    let t = z * z;
    let t1 = z - t * (P1 + t * (P2 + t * (P3 + t * (P4 + t * P5))));
    let r = (z * t1) / (t1 - 2.0) - (w + z * w);
    z = 1.0 - (r - z);
    p_l = 0.0; let _ = p_l;
    let mut j = hi(z);
    j += n << 20;
    if (j >> 20) <= 0 { z = scalbn(z, n); } else { z = with_hi(j as u32, lo(z)); }
    s * z
}
