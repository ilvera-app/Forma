// Runtime for the typed printer (JS semantics on UTF-16 text, fdlibm port, regex). Not every function uses every helper: dead_code allowed.
// fdlibm / V8 ports keep the C constants and NaN self-tests (x - x) on purpose: these lints are allowed.
#![allow(
    dead_code,
    clippy::approx_constant,
    clippy::eq_op,
    clippy::if_same_then_else,
    clippy::needless_range_loop,
    clippy::explicit_counter_loop,
    clippy::suspicious_else_formatting
)]
pub type S = Vec<u16>;
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct JsDate(pub f64);
impl JsDate {
    pub fn new(ms: f64) -> JsDate {
        if ms.is_finite() && ms.abs() <= 8.64e15 {
            JsDate(ms.trunc() + 0.0)
        } else {
            JsDate(f64::NAN)
        }
    }
    pub fn now() -> JsDate {
        JsDate(1700000000000.0)
    }
}
#[derive(Debug, Clone, PartialEq)]
pub struct JsErr {
    pub class: &'static str,
    pub msg: S,
}
pub fn to_i32(x: f64) -> i32 {
    if !x.is_finite() {
        0
    } else {
        let m = x.trunc().rem_euclid(4294967296.0);
        (m as u32) as i32
    }
}
pub fn to_u32(x: f64) -> u32 {
    if !x.is_finite() {
        0
    } else {
        let m = x.trunc().rem_euclid(4294967296.0);
        m as u32
    }
}
pub fn js_band(a: f64, b: f64) -> f64 {
    (to_i32(a) & to_i32(b)) as f64
}
pub fn js_bor(a: f64, b: f64) -> f64 {
    (to_i32(a) | to_i32(b)) as f64
}
pub fn js_bxor(a: f64, b: f64) -> f64 {
    (to_i32(a) ^ to_i32(b)) as f64
}
pub fn js_shl(a: f64, b: f64) -> f64 {
    to_i32(a).wrapping_shl(to_u32(b) & 31) as f64
}
pub fn js_shr(a: f64, b: f64) -> f64 {
    (to_i32(a) >> (to_u32(b) & 31)) as f64
}
pub fn js_ushr(a: f64, b: f64) -> f64 {
    (to_u32(a) >> (to_u32(b) & 31)) as f64
}
pub fn js_bnot(a: f64) -> f64 {
    (!to_i32(a)) as f64
}
pub fn js_imul(a: f64, b: f64) -> f64 {
    to_i32(a).wrapping_mul(to_i32(b)) as f64
}
pub fn truthy_num(x: f64) -> bool {
    !(x == 0.0 || x.is_nan())
}
pub fn js_min(a: f64, b: f64) -> f64 {
    if a.is_nan() || b.is_nan() {
        f64::NAN
    } else if a == 0.0 && b == 0.0 {
        if a.is_sign_negative() {
            a
        } else {
            b
        }
    } else if a < b {
        a
    } else {
        b
    }
}
pub fn js_max(a: f64, b: f64) -> f64 {
    if a.is_nan() || b.is_nan() {
        f64::NAN
    } else if a == 0.0 && b == 0.0 {
        if a.is_sign_negative() {
            b
        } else {
            a
        }
    } else if a > b {
        a
    } else {
        b
    }
}
pub fn js_round(x: f64) -> f64 {
    if !x.is_finite() || x == 0.0 {
        return x;
    }
    if x.abs() >= 4503599627370496.0 {
        return x;
    }
    let f = x.floor();
    let r = if x - f >= 0.5 { f + 1.0 } else { f };
    if r == 0.0 && x < 0.0 {
        -0.0
    } else {
        r
    }
}
pub fn js_sign(x: f64) -> f64 {
    if x.is_nan() || x == 0.0 {
        x
    } else if x > 0.0 {
        1.0
    } else {
        -1.0
    }
}
pub fn js_is_int(x: f64) -> bool {
    x.is_finite() && x.trunc() == x
}
pub fn js_is_safe_int(x: f64) -> bool {
    js_is_int(x) && x.abs() <= 9007199254740991.0
}
pub fn to_int_or_inf(x: f64) -> f64 {
    if x.is_nan() {
        0.0
    } else if x.is_infinite() {
        x
    } else {
        x.trunc() + 0.0
    }
}
pub fn rel_idx(x: f64, len: usize) -> usize {
    let i = to_int_or_inf(x);
    let l = len as f64;
    if i < 0.0 {
        let v = l + i;
        if v < 0.0 {
            0
        } else {
            v as usize
        }
    } else if i > l {
        len
    } else {
        i as usize
    }
}
pub fn clamp_idx(x: f64, len: usize) -> usize {
    let i = to_int_or_inf(x);
    let l = len as f64;
    if i < 0.0 {
        0
    } else if i > l {
        len
    } else {
        i as usize
    }
}
pub fn s_len(s: &[u16]) -> f64 {
    s.len() as f64
}
pub fn s_code_at(s: &[u16], i: f64) -> f64 {
    let i = to_int_or_inf(i);
    if i < 0.0 || i >= s.len() as f64 {
        f64::NAN
    } else {
        s[i as usize] as f64
    }
}
pub fn s_char_at(s: &[u16], i: f64) -> S {
    let i = to_int_or_inf(i);
    if i < 0.0 || i >= s.len() as f64 {
        vec![]
    } else {
        vec![s[i as usize]]
    }
}
pub fn s_index(s: &[u16], i: f64) -> Option<S> {
    if i >= 0.0 && i < s.len() as f64 && i.trunc() == i {
        Some(vec![s[i as usize]])
    } else {
        None
    }
}
pub fn v_index<T: Clone>(v: &[T], i: f64) -> Option<T> {
    if i >= 0.0 && i < v.len() as f64 && i.trunc() == i {
        Some(v[i as usize].clone())
    } else {
        None
    }
}
pub fn s_slice(s: &[u16], a: f64, b: Option<f64>) -> S {
    let n = s.len();
    let from = rel_idx(a, n);
    let to = match b {
        Some(b) => rel_idx(b, n),
        None => n,
    };
    if from >= to {
        vec![]
    } else {
        s[from..to].to_vec()
    }
}
pub fn v_slice<T: Clone>(s: &[T], a: f64, b: Option<f64>) -> Vec<T> {
    let n = s.len();
    let from = rel_idx(a, n);
    let to = match b {
        Some(b) => rel_idx(b, n),
        None => n,
    };
    if from >= to {
        vec![]
    } else {
        s[from..to].to_vec()
    }
}
pub fn s_substring(s: &[u16], a: f64, b: Option<f64>) -> S {
    let n = s.len();
    let x = clamp_idx(a, n);
    let y = match b {
        Some(b) => clamp_idx(b, n),
        None => n,
    };
    let (lo, hi) = if x > y { (y, x) } else { (x, y) };
    s[lo..hi].to_vec()
}
pub fn s_index_of(s: &[u16], t: &[u16]) -> f64 {
    if t.len() > s.len() {
        return -1.0;
    }
    for i in 0..=(s.len() - t.len()) {
        if s[i..i + t.len()] == *t {
            return i as f64;
        }
    }
    -1.0
}
pub fn s_index_of_from(s: &[u16], t: &[u16], from: f64) -> f64 {
    let st = clamp_idx(from, s.len());
    if t.len() > s.len() {
        return -1.0;
    }
    let mut i = st;
    while i + t.len() <= s.len() {
        if s[i..i + t.len()] == *t {
            return i as f64;
        }
        i += 1;
    }
    -1.0
}
pub fn s_starts_with(s: &[u16], t: &[u16]) -> bool {
    s.starts_with(t)
}
pub fn s_ends_with(s: &[u16], t: &[u16]) -> bool {
    s.ends_with(t)
}
pub fn s_cat(a: &[u16], b: &[u16]) -> S {
    let mut r = a.to_vec();
    r.extend_from_slice(b);
    r
}
pub fn s_from_code(x: f64) -> S {
    vec![(to_u32(x) & 0xFFFF) as u16]
}
pub fn s_lit(x: &str) -> S {
    x.encode_utf16().collect()
}
pub fn s_repeat(s: &[u16], n: f64) -> Result<S, JsErr> {
    if n.is_nan() {
        return Ok(vec![]);
    }
    if n < 0.0 || n.is_infinite() {
        return Err(JsErr {
            class: "RangeError",
            msg: s_lit("Invalid count value"),
        });
    }
    let k = n.trunc() as usize;
    Ok(s.repeat(k))
}
pub fn s_split(s: &[u16], sep: &[u16]) -> Vec<S> {
    if sep.is_empty() {
        return s.iter().map(|c| vec![*c]).collect();
    }
    let mut out = vec![];
    let mut start = 0;
    let mut i = 0;
    while i + sep.len() <= s.len() {
        if s[i..i + sep.len()] == *sep {
            out.push(s[start..i].to_vec());
            i += sep.len();
            start = i;
        } else {
            i += 1;
        }
    }
    out.push(s[start..].to_vec());
    out
}
pub fn s_join(v: &[S], sep: &[u16]) -> S {
    let mut r = vec![];
    for (i, x) in v.iter().enumerate() {
        if i > 0 {
            r.extend_from_slice(sep);
        }
        r.extend_from_slice(x);
    }
    r
}
pub fn is_ws(c: u16) -> bool {
    matches!(
        c,
        9 | 10 | 11 | 12 | 13 | 32 | 0xA0 | 0x1680 | 0x2000
            ..=0x200A | 0x2028 | 0x2029 | 0x202F | 0x205F | 0x3000 | 0xFEFF
    )
}
pub fn s_trim(s: &[u16]) -> S {
    let mut a = 0;
    let mut b = s.len();
    while a < b && is_ws(s[a]) {
        a += 1;
    }
    while b > a && is_ws(s[b - 1]) {
        b -= 1;
    }
    s[a..b].to_vec()
}
pub fn s_trim_end(s: &[u16]) -> S {
    let mut b = s.len();
    while b > 0 && is_ws(s[b - 1]) {
        b -= 1;
    }
    s[..b].to_vec()
}
pub fn s_trim_start(s: &[u16]) -> S {
    let mut a = 0;
    while a < s.len() && is_ws(s[a]) {
        a += 1;
    }
    s[a..].to_vec()
}
pub fn js_num_to_str(x: f64) -> S {
    if x.is_nan() {
        return s_lit("NaN");
    }
    if x == 0.0 {
        return s_lit("0");
    }
    if x.is_infinite() {
        return s_lit(if x > 0.0 { "Infinity" } else { "-Infinity" });
    }
    let neg = x < 0.0;
    let e = format!("{:e}", x.abs());
    let (m, ex) = e.split_once('e').unwrap();
    let digits: String = m.chars().filter(|c| *c != '.').collect();
    let k = digits.len() as i32;
    let n = ex.parse::<i32>().unwrap() + 1;
    let mut r = String::new();
    if neg {
        r.push('-');
    }
    if k <= n && n <= 21 {
        r.push_str(&digits);
        for _ in 0..(n - k) {
            r.push('0');
        }
    } else if 0 < n && n <= 21 {
        r.push_str(&digits[..n as usize]);
        r.push('.');
        r.push_str(&digits[n as usize..]);
    } else if -6 < n && n <= 0 {
        r.push_str("0.");
        for _ in 0..(-n) {
            r.push('0');
        }
        r.push_str(&digits);
    } else {
        let e1 = n - 1;
        r.push_str(&digits[..1]);
        if k > 1 {
            r.push('.');
            r.push_str(&digits[1..]);
        }
        r.push('e');
        r.push(if e1 < 0 { '-' } else { '+' });
        r.push_str(&e1.abs().to_string());
    }
    s_lit(&r)
}
pub fn js_parse_int(s: &[u16], radix: f64) -> f64 {
    let t = s_trim_start(s);
    let mut i = 0;
    let mut neg = false;
    if i < t.len() && (t[i] == 43 || t[i] == 45) {
        neg = t[i] == 45;
        i += 1;
    }
    let mut r = to_i32(radix);
    let mut strip = true;
    if r != 0 {
        if !(2..=36).contains(&r) {
            return f64::NAN;
        }
        if r != 16 {
            strip = false;
        }
    } else {
        r = 10;
    }
    if strip && i + 1 < t.len() && t[i] == 48 && (t[i + 1] == 120 || t[i + 1] == 88) {
        i += 2;
        r = 16;
    }
    let st = i;
    let mut v: Vec<u32> = vec![];
    while i < t.len() {
        let c = t[i] as u32;
        let d = if (48..=57).contains(&c) {
            c - 48
        } else if (97..=122).contains(&c) {
            c - 97 + 10
        } else if (65..=90).contains(&c) {
            c - 65 + 10
        } else {
            99
        };
        if d >= r as u32 {
            break;
        }
        v.push(d);
        i += 1;
    }
    if i == st {
        return f64::NAN;
    }
    let val = if r == 10 {
        let ds: String = v
            .iter()
            .map(|d| char::from_digit(*d, 10).unwrap())
            .collect();
        ds.parse::<f64>().unwrap_or(f64::NAN)
    } else {
        let mut a = 0.0f64;
        for d in &v {
            a = a * (r as f64) + (*d as f64);
        }
        a
    };
    if neg {
        -val
    } else {
        val
    }
}
pub fn js_is_nan(x: f64) -> bool {
    x.is_nan()
}
pub fn req<T>(x: Option<T>, prop: &str) -> Result<T, JsErr> {
    x.ok_or_else(|| JsErr {
        class: "TypeError",
        msg: s_lit(&format!(
            "Cannot read properties of undefined (reading '{}')",
            prop
        )),
    })
}
pub fn truthy_s(s: &[u16]) -> bool {
    !s.is_empty()
}

pub mod fdl {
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
        const S1: f64 = -1.666_666_666_666_663_2e-1;
        const S2: f64 = 8.333_333_333_322_49e-3;
        const S3: f64 = -1.984_126_982_985_795e-4;
        const S4: f64 = 2.755_731_370_707_006_8e-6;
        const S5: f64 = -2.505_076_025_340_686_3e-8;
        const S6: f64 = 1.589_690_995_211_55e-10;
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
        const C1: f64 = 4.166_666_666_666_66e-2;
        const C2: f64 = -1.388_888_888_887_411e-3;
        const C3: f64 = 2.480_158_728_947_673e-5;
        const C4: f64 = -2.755_731_435_139_066_3e-7;
        const C5: f64 = 2.087_572_321_298_175e-9;
        const C6: f64 = -1.135_964_755_778_819_5e-11;
        let ix = hi(x) & 0x7fffffff;
        if ix < 0x3e400000 && x as i32 == 0 {
            return 1.0;
        }
        let z = x * x;
        let r = z * (C1 + z * (C2 + z * (C3 + z * (C4 + z * (C5 + z * C6)))));
        if ix < 0x3FD33333 {
            1.0 - (0.5 * z - (z * r - x * y))
        } else {
            let qx = if ix > 0x3fe90000 {
                0.28125
            } else {
                with_hi((ix - 0x00200000) as u32, 0)
            };
            let hz = 0.5 * z - qx;
            let a = 1.0 - qx;
            a - (hz - (z * r - x * y))
        }
    }
    fn k_tan(x0: f64, y0: f64, iy: i32) -> f64 {
        const T: [f64; 13] = [
            3.333_333_333_333_341e-1,
            1.333_333_333_332_012_4e-1,
            5.396_825_397_622_605e-2,
            2.186_948_829_485_954_2e-2,
            8.863_239_823_599_3e-3,
            3.592_079_107_591_312_4e-3,
            1.456_209_454_325_290_3e-3,
            5.880_412_408_202_641e-4,
            2.464_631_348_184_699e-4,
            7.817_944_429_395_571e-5,
            7.140_724_913_826_082e-5,
            -1.855_863_748_552_754_6e-5,
            2.590_730_518_636_337e-5,
        ];
        const PIO4: f64 = 7.853_981_633_974_483e-1;
        const PIO4LO: f64 = 3.061_616_997_868_383e-17;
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
        const INVPIO2: f64 = 6.366_197_723_675_814e-1;
        const PIO2_1: f64 = 1.570_796_326_734_125_6;
        const PIO2_1T: f64 = 6.077_100_506_506_192e-11;
        const PIO2_2: f64 = 6.077_100_506_303_966e-11;
        const PIO2_2T: f64 = 2.022_266_248_795_950_6e-21;
        const PIO2_3: f64 = 2.022_266_248_711_166_5e-21;
        const PIO2_3T: f64 = 8.478_427_660_368_9e-32;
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
            None => {
                let (n, y0, y1) = rem_pio2_big(x);
                match n & 3 {
                    0 => k_sin(y0, y1, 1),
                    1 => k_cos(y0, y1),
                    2 => -k_sin(y0, y1, 1),
                    _ => -k_cos(y0, y1),
                }
            }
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
            None => {
                let (n, y0, y1) = rem_pio2_big(x);
                match n & 3 {
                    0 => k_cos(y0, y1),
                    1 => -k_sin(y0, y1, 1),
                    2 => -k_cos(y0, y1),
                    _ => k_sin(y0, y1, 1),
                }
            }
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
            None => {
                let (n, y0, y1) = rem_pio2_big(x);
                k_tan(y0, y1, 1 - ((n & 1) << 1))
            }
        }
    }
    const PIO2_HI: f64 = 1.570_796_326_794_896_6;
    const PIO2_LO: f64 = 6.123_233_995_736_766e-17;
    const PIO4_HI: f64 = 7.853_981_633_974_483e-1;
    const PS: [f64; 6] = [
        1.666_666_666_666_666_6e-1,
        -3.255_658_186_224_009e-1,
        2.012_125_321_348_629_3e-1,
        -4.005_553_450_067_941e-2,
        7.915_349_942_898_145e-4,
        3.479_331_075_960_212e-5,
    ];
    const QS: [f64; 4] = [
        -2.403_394_911_734_414,
        2.020_945_760_233_505_7,
        -6.882_839_716_054_533e-1,
        7.703_815_055_590_194e-2,
    ];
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
        const PI: f64 = 3.141_592_653_589_793;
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
    const TWO_OVER_PI: [i32; 66] = [
        0xA2F983, 0x6E4E44, 0x1529FC, 0x2757D1, 0xF534DD, 0xC0DB62, 0x95993C, 0x439041, 0xFE5163,
        0xABDEBB, 0xC561B7, 0x246E3A, 0x424DD2, 0xE00649, 0x2EEA09, 0xD1921C, 0xFE1DEB, 0x1CB129,
        0xA73EE8, 0x8235F5, 0x2EBB44, 0x84E99C, 0x7026B4, 0x5F7E41, 0x3991D6, 0x398353, 0x39F49C,
        0x845F8B, 0xBDF928, 0x3B1FF8, 0x97FFDE, 0x5980F, 0xEF2F11, 0x8B5A0A, 0x6D1F6D, 0x367ECF,
        0x27CB09, 0xB74F46, 0x3F669E, 0x5FEA2D, 0x7527BA, 0xC7EBE5, 0xF17B3D, 0x739F7, 0x8A5292,
        0xEA6BFB, 0x5FB11F, 0x8D5D08, 0x560330, 0x46FC7B, 0x6BABF0, 0xCFBC20, 0x9AF436, 0x1DA9E3,
        0x91615E, 0xE61B08, 0x659985, 0x5F14A0, 0x68408D, 0xFFD880, 0x4D7327, 0x310606, 0x1556CA,
        0x73A8C9, 0x60E27B, 0xC08C6B,
    ];
    const PIO2_TAB: [f64; 8] = [
        1.570_796_251_296_997,
        7.549_789_415_861_596e-8,
        5.390_302_529_957_765e-15,
        3.282_003_415_807_913e-22,
        1.270_655_753_080_676e-29,
        1.229_333_089_811_113_3e-36,
        2.733_700_538_164_645_6e-44,
        2.167_416_838_778_048_2e-51,
    ];
    fn scalbn(x: f64, n: i32) -> f64 {
        // exact for the ranges used here (no subnormal results)
        let mut y = x;
        let mut n = n;
        while n > 1000 {
            y *= 2f64.powi(1000);
            n -= 1000;
        }
        while n < -1000 {
            y *= 2f64.powi(-1000);
            n += 1000;
        }
        y * 2f64.powi(n)
    }
    fn kernel_rem_pio2(x: &[f64], e0: i32, nx: usize) -> (i32, f64, f64) {
        const TWO24: f64 = 1.677_721_6e7;
        const TWON24: f64 = 5.960_464_477_539_063e-8;
        let jk: i32 = 4;
        let jp = jk;
        let jx = nx as i32 - 1;
        let mut jv = (e0 - 3) / 24;
        if jv < 0 {
            jv = 0;
        }
        let mut q0 = e0 - 24 * (jv + 1);
        let mut f = [0f64; 20];
        let mut q = [0f64; 20];
        let mut fq = [0f64; 20];
        let mut iq = [0i32; 20];
        let mut j = jv - jx;
        let m = jx + jk;
        for i in 0..=m {
            f[i as usize] = if j < 0 {
                0.0
            } else {
                TWO_OVER_PI[j as usize] as f64
            };
            j += 1;
        }
        for i in 0..=jk {
            let mut fw = 0.0;
            for j in 0..=jx {
                fw += x[j as usize] * f[(jx + i - j) as usize];
            }
            q[i as usize] = fw;
        }
        let mut jz = jk;
        let (mut z, mut n, mut ih);
        loop {
            let mut i = 0usize;
            let mut j = jz;
            z = q[jz as usize];
            while j > 0 {
                let fw = ((TWON24 * z) as i32) as f64;
                iq[i] = (z - TWO24 * fw) as i32;
                z = q[(j - 1) as usize] + fw;
                i += 1;
                j -= 1;
            }
            z = scalbn(z, q0);
            z -= 8.0 * (z * 0.125).floor();
            n = z as i32;
            z -= n as f64;
            ih = 0;
            if q0 > 0 {
                let i = iq[(jz - 1) as usize] >> (24 - q0);
                n += i;
                iq[(jz - 1) as usize] -= i << (24 - q0);
                ih = iq[(jz - 1) as usize] >> (23 - q0);
            } else if q0 == 0 {
                ih = iq[(jz - 1) as usize] >> 23;
            } else if z >= 0.5 {
                ih = 2;
            }
            if ih > 0 {
                n += 1;
                let mut carry = 0;
                for i in 0..jz as usize {
                    let j = iq[i];
                    if carry == 0 {
                        if j != 0 {
                            carry = 1;
                            iq[i] = 0x1000000 - j;
                        }
                    } else {
                        iq[i] = 0xffffff - j;
                    }
                }
                if q0 > 0 {
                    match q0 {
                        1 => iq[(jz - 1) as usize] &= 0x7fffff,
                        2 => iq[(jz - 1) as usize] &= 0x3fffff,
                        _ => {}
                    }
                }
                if ih == 2 {
                    z = 1.0 - z;
                    if carry != 0 {
                        z -= scalbn(1.0, q0);
                    }
                }
            }
            if z == 0.0 {
                let mut j = 0;
                let mut i = jz - 1;
                while i >= jk {
                    j |= iq[i as usize];
                    i -= 1;
                }
                if j == 0 {
                    let mut k = 1;
                    while iq[(jk - k) as usize] == 0 {
                        k += 1;
                    }
                    for i in (jz + 1)..=(jz + k) {
                        f[(jx + i) as usize] = TWO_OVER_PI[(jv + i) as usize] as f64;
                        let mut fw = 0.0;
                        for j in 0..=jx {
                            fw += x[j as usize] * f[(jx + i - j) as usize];
                        }
                        q[i as usize] = fw;
                    }
                    jz += k;
                    continue;
                }
            }
            break;
        }
        if z == 0.0 {
            jz -= 1;
            q0 -= 24;
            while iq[jz as usize] == 0 {
                jz -= 1;
                q0 -= 24;
            }
        } else {
            z = scalbn(z, -q0);
            if z >= TWO24 {
                let fw = ((TWON24 * z) as i32) as f64;
                iq[jz as usize] = (z - TWO24 * fw) as i32;
                jz += 1;
                q0 += 24;
                iq[jz as usize] = fw as i32;
            } else {
                iq[jz as usize] = z as i32;
            }
        }
        let mut fw = scalbn(1.0, q0);
        let mut i = jz;
        while i >= 0 {
            q[i as usize] = fw * iq[i as usize] as f64;
            fw *= TWON24;
            i -= 1;
        }
        let mut i = jz;
        while i >= 0 {
            let mut fw = 0.0;
            let mut k = 0;
            while k <= jp && k <= jz - i {
                fw += PIO2_TAB[k as usize] * q[(i + k) as usize];
                k += 1;
            }
            fq[(jz - i) as usize] = fw;
            i -= 1;
        }
        let mut fw = 0.0;
        let mut i = jz;
        while i >= 0 {
            fw += fq[i as usize];
            i -= 1;
        }
        let y0 = if ih == 0 { fw } else { -fw };
        let mut fw2 = fq[0] - fw;
        for i in 1..=jz as usize {
            fw2 += fq[i];
        }
        let y1 = if ih == 0 { fw2 } else { -fw2 };
        (n & 7, y0, y1)
    }
    fn rem_pio2_big(x: f64) -> (i32, f64, f64) {
        let hx = hi(x);
        let ix = hx & 0x7fffffff;
        let e0 = (ix >> 20) - 1046;
        let mut z = with_hi((ix - (e0 << 20)) as u32, lo(x));
        let mut tx = [0f64; 3];
        for t in tx.iter_mut().take(2) {
            *t = (z as i32) as f64;
            z = (z - *t) * 16777216.0;
        }
        tx[2] = z;
        let mut nx = 3;
        while tx[nx - 1] == 0.0 {
            nx -= 1;
        }
        let (n, y0, y1) = kernel_rem_pio2(&tx, e0, nx);
        if hx < 0 {
            (-n, -y0, -y1)
        } else {
            (n, y0, y1)
        }
    }

    // ---- fdlibm e_pow.c (what V8 uses for Math.pow)
    fn clr_lo(x: f64) -> f64 {
        f64::from_bits(x.to_bits() & 0xffff_ffff_0000_0000)
    }
    pub fn pow(x: f64, y: f64) -> f64 {
        const BP: [f64; 2] = [1.0, 1.5];
        const DP_H: [f64; 2] = [0.0, 5.849_624_872_207_642e-1];
        const DP_L: [f64; 2] = [0.0, 1.350_039_202_129_749e-8];
        const TWO53: f64 = 9007199254740992.0;
        const HUGE: f64 = 1.0e300;
        const TINY: f64 = 1.0e-300;
        const L1: f64 = 5.999_999_999_999_946e-1;
        const L2: f64 = 4.285_714_285_785_502e-1;
        const L3: f64 = 3.333_333_298_183_774_3e-1;
        const L4: f64 = 2.727_281_238_085_34e-1;
        const L5: f64 = 2.306_607_457_755_617_5e-1;
        const L6: f64 = 2.069_750_178_003_384_2e-1;
        const P1: f64 = 1.666_666_666_666_660_2e-1;
        const P2: f64 = -2.777_777_777_701_559_3e-3;
        const P3: f64 = 6.613_756_321_437_934e-5;
        const P4: f64 = -1.653_390_220_546_525_2e-6;
        const P5: f64 = 4.138_136_797_057_238_5e-8;
        const LG2: f64 = 6.931_471_805_599_453e-1;
        const LG2_H: f64 = 6.931_471_824_645_996e-1;
        const LG2_L: f64 = -1.904_654_299_957_768e-9;
        const OVT: f64 = 8.008_566_259_537_294e-17;
        const CP: f64 = 9.617_966_939_259_756e-1;
        const CP_H: f64 = 9.617_967_009_544_373e-1;
        const CP_L: f64 = -7.028_461_650_952_758e-9;
        const IVLN2: f64 = 1.442_695_040_888_963_4;
        const IVLN2_H: f64 = 1.442_695_021_629_333_5;
        const IVLN2_L: f64 = 1.925_962_991_126_617_5e-8;
        let hx = hi(x);
        let lx = lo(x);
        let hy = hi(y);
        let ly = lo(y);
        let mut ix = hx & 0x7fffffff;
        let iy = hy & 0x7fffffff;
        if (iy as u32 | ly) == 0 {
            return 1.0;
        }
        if ix > 0x7ff00000
            || (ix == 0x7ff00000 && lx != 0)
            || iy > 0x7ff00000
            || (iy == 0x7ff00000 && ly != 0)
        {
            return x + y;
        }
        let mut yisint = 0;
        if hx < 0 {
            if iy >= 0x43400000 {
                yisint = 2;
            } else if iy >= 0x3ff00000 {
                let k = (iy >> 20) - 0x3ff;
                if k > 20 {
                    let j = ly >> (52 - k);
                    if (j << (52 - k)) == ly {
                        yisint = 2 - (j & 1) as i32;
                    }
                } else if ly == 0 {
                    let j = iy >> (20 - k);
                    if (j << (20 - k)) == iy {
                        yisint = 2 - (j & 1);
                    }
                }
            }
        }
        if ly == 0 {
            if iy == 0x7ff00000 {
                if ((ix - 0x3ff00000) as u32 | lx) == 0 {
                    return y - y;
                } else if ix >= 0x3ff00000 {
                    return if hy >= 0 { y } else { 0.0 };
                } else {
                    return if hy < 0 { -y } else { 0.0 };
                }
            }
            if iy == 0x3ff00000 {
                return if hy < 0 { 1.0 / x } else { x };
            }
            if hy == 0x40000000 {
                return x * x;
            }
            if hy == 0x3fe00000 && hx >= 0 {
                return x.sqrt();
            }
        }
        let mut ax = x.abs();
        if lx == 0 && (ix == 0x7ff00000 || ix == 0 || ix == 0x3ff00000) {
            let mut z = ax;
            if hy < 0 {
                z = 1.0 / z;
            }
            if hx < 0 {
                if ((ix - 0x3ff00000) | yisint) == 0 {
                    z = (z - z) / (z - z);
                } else if yisint == 1 {
                    z = -z;
                }
            }
            return z;
        }
        let mut n: i32 = (hx >> 31) + 1;
        if (n | yisint) == 0 {
            return (x - x) / (x - x);
        }
        let mut s = 1.0;
        if (n | (yisint - 1)) == 0 {
            s = -1.0;
        }
        let (t1, t2);
        if iy > 0x41e00000 {
            if iy > 0x43f00000 {
                if ix <= 0x3fefffff {
                    return if hy < 0 { HUGE * HUGE } else { TINY * TINY };
                }
                if ix >= 0x3ff00000 {
                    return if hy > 0 { HUGE * HUGE } else { TINY * TINY };
                }
            }
            if ix < 0x3fefffff {
                return if hy < 0 {
                    s * HUGE * HUGE
                } else {
                    s * TINY * TINY
                };
            }
            if ix > 0x3ff00000 {
                return if hy > 0 {
                    s * HUGE * HUGE
                } else {
                    s * TINY * TINY
                };
            }
            let t = ax - 1.0;
            let w = (t * t) * (0.5 - t * (0.333_333_333_333_333_3 - t * 0.25));
            let u = IVLN2_H * t;
            let v = t * IVLN2_L - w * IVLN2;
            let tt = clr_lo(u + v);
            t1 = tt;
            t2 = v - (tt - u);
        } else {
            n = 0;
            if ix < 0x00100000 {
                ax *= TWO53;
                n -= 53;
                ix = hi(ax);
            }
            n += (ix >> 20) - 0x3ff;
            let j = ix & 0x000fffff;
            ix = j | 0x3ff00000;
            let k: usize;
            if j <= 0x3988E {
                k = 0;
            } else if j < 0xBB67A {
                k = 1;
            } else {
                k = 0;
                n += 1;
                ix -= 0x00100000;
            }
            ax = with_hi(ix as u32, lo(ax));
            let u = ax - BP[k];
            let v = 1.0 / (ax + BP[k]);
            let ss = u * v;
            let s_h = clr_lo(ss);
            let t_h = with_hi(
                (((ix >> 1) | 0x20000000) + 0x00080000 + ((k as i32) << 18)) as u32,
                0,
            );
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
            t1 = tt1;
            t2 = z_l - (((tt1 - t) - DP_H[k]) - z_h);
        }
        let y1 = clr_lo(y);
        let mut p_l = (y - y1) * t1 + y * t2;
        let mut p_h = y1 * t1;
        let mut z = p_l + p_h;
        let j = hi(z);
        let i = lo(z);
        if j >= 0x40900000 {
            if ((j - 0x40900000) as u32 | i) != 0 {
                return s * HUGE * HUGE;
            } else if p_l + OVT > z - p_h {
                return s * HUGE * HUGE;
            }
        } else if (j & 0x7fffffff) >= 0x4090cc00 {
            if ((j as u32).wrapping_sub(0xc090cc00) | i) != 0 {
                return s * TINY * TINY;
            } else if p_l <= z - p_h {
                return s * TINY * TINY;
            }
        }
        let i = j & 0x7fffffff;
        let mut k = (i >> 20) - 0x3ff;
        n = 0;
        if i > 0x3fe00000 {
            n = j + (0x00100000 >> (k + 1));
            k = ((n & 0x7fffffff) >> 20) - 0x3ff;
            let t = with_hi((n & !(0x000fffff >> k)) as u32, 0);
            n = ((n & 0x000fffff) | 0x00100000) >> (20 - k);
            if j < 0 {
                n = -n;
            }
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
        p_l = 0.0;
        let _ = p_l;
        let mut j = hi(z);
        j += n << 20;
        if (j >> 20) <= 0 {
            z = scalbn(z, n);
        } else {
            z = with_hi(j as u32, lo(z));
        }
        s * z
    }
}
pub mod fda {
    fn hi(x: f64) -> i32 {
        (x.to_bits() >> 32) as u32 as i32
    }
    fn lo(x: f64) -> u32 {
        x.to_bits() as u32
    }
    pub fn fd_atan(x0: f64) -> f64 {
        const ATANHI: [f64; 4] = [
            4.636_476_090_008_061e-1,
            7.853_981_633_974_483e-1,
            9.827_937_232_473_29e-1,
            1.570_796_326_794_896_6,
        ];
        const ATANLO: [f64; 4] = [
            2.269_877_745_296_168_7e-17,
            3.061_616_997_868_383e-17,
            1.390_331_103_123_099_8e-17,
            6.123_233_995_736_766e-17,
        ];
        const AT: [f64; 11] = [
            3.333_333_333_333_293e-1,
            -1.999_999_999_987_648_3e-1,
            1.428_571_427_250_346_6e-1,
            -1.111_111_040_546_235_6e-1,
            9.090_887_133_436_507e-2,
            -7.691_876_205_044_83e-2,
            6.661_073_137_387_531e-2,
            -5.833_570_133_790_573_5e-2,
            4.976_877_994_615_932_4e-2,
            -3.653_157_274_421_691_6e-2,
            1.628_582_011_536_578_2e-2,
        ];
        let mut x = x0;
        let hx = hi(x);
        let ix = hx & 0x7fffffff;
        let id: i32;
        if ix >= 0x44100000 {
            if x.is_nan() {
                return x + x;
            }
            return if hx > 0 {
                ATANHI[3] + ATANLO[3]
            } else {
                -ATANHI[3] - ATANLO[3]
            };
        }
        if ix < 0x3fdc0000 {
            if ix < 0x3e200000 && 1e300 + x > 1.0 {
                return x;
            }
            id = -1;
        } else {
            x = x.abs();
            if ix < 0x3ff30000 {
                if ix < 0x3fe60000 {
                    id = 0;
                    x = (2.0 * x - 1.0) / (2.0 + x);
                } else {
                    id = 1;
                    x = (x - 1.0) / (x + 1.0);
                }
            } else if ix < 0x40038000 {
                id = 2;
                x = (x - 1.5) / (1.0 + 1.5 * x);
            } else {
                id = 3;
                x = -1.0 / x;
            }
        }
        let z = x * x;
        let w = z * z;
        let s1 = z * (AT[0] + w * (AT[2] + w * (AT[4] + w * (AT[6] + w * (AT[8] + w * AT[10])))));
        let s2 = w * (AT[1] + w * (AT[3] + w * (AT[5] + w * (AT[7] + w * AT[9]))));
        if id < 0 {
            return x - x * (s1 + s2);
        }
        let z = ATANHI[id as usize] - ((x * (s1 + s2) - ATANLO[id as usize]) - x);
        if hx < 0 {
            -z
        } else {
            z
        }
    }
    pub fn fd_atan2(y: f64, x: f64) -> f64 {
        const TINY: f64 = 1.0e-300;
        const PI_O_4: f64 = 7.853_981_633_974_483E-1;
        const PI_O_2: f64 = 1.570_796_326_794_896_6;
        const PI: f64 = 3.141_592_653_589_793;
        const PI_LO: f64 = 1.224_646_799_147_353_2E-16;
        if x.is_nan() || y.is_nan() {
            return x + y;
        }
        let (hx, lx, hy, ly) = (hi(x), lo(x), hi(y), lo(y));
        let (ix, iy) = (hx & 0x7fffffff, hy & 0x7fffffff);
        if (hx.wrapping_sub(0x3ff00000) as u32 | lx) == 0 {
            return fd_atan(y);
        }
        let m = (((hy >> 31) & 1) | ((hx >> 30) & 2)) as u32;
        if (iy as u32 | ly) == 0 {
            return match m {
                0 | 1 => y,
                2 => PI + TINY,
                _ => -PI - TINY,
            };
        }
        if (ix as u32 | lx) == 0 {
            return if hy < 0 {
                -PI_O_2 - TINY
            } else {
                PI_O_2 + TINY
            };
        }
        if ix == 0x7ff00000 {
            if iy == 0x7ff00000 {
                return match m {
                    0 => PI_O_4 + TINY,
                    1 => -PI_O_4 - TINY,
                    2 => 3.0 * PI_O_4 + TINY,
                    _ => -3.0 * PI_O_4 - TINY,
                };
            }
            return match m {
                0 => 0.0,
                1 => -0.0,
                2 => PI + TINY,
                _ => -PI - TINY,
            };
        }
        if iy == 0x7ff00000 {
            return if hy < 0 {
                -PI_O_2 - TINY
            } else {
                PI_O_2 + TINY
            };
        }
        let k = (iy - ix) >> 20;
        let mut m = m;
        let z = if k > 60 {
            m &= 1;
            PI_O_2 + 0.5 * PI_LO
        } else if hx < 0 && k < -60 {
            0.0
        } else {
            fd_atan((y / x).abs())
        };
        match m {
            0 => z,
            1 => -z,
            2 => PI - (z - PI_LO),
            _ => (z - PI_LO) - PI,
        }
    }
}
pub fn js_sin(x: f64) -> f64 {
    fdl::sin(x)
}
pub fn js_cos(x: f64) -> f64 {
    fdl::cos(x)
}
pub fn js_tan(x: f64) -> f64 {
    fdl::tan(x)
}
pub fn js_asin(x: f64) -> f64 {
    fdl::asin(x)
}
pub fn js_acos(x: f64) -> f64 {
    fdl::acos(x)
}
pub fn js_atan(x: f64) -> f64 {
    fda::fd_atan(x)
}
pub fn js_atan2(y: f64, x: f64) -> f64 {
    fda::fd_atan2(y, x)
}
pub fn js_pow(x: f64, y: f64) -> f64 {
    if y.is_nan() {
        f64::NAN
    } else if y == 0.0 {
        1.0
    } else if (x == 1.0 || x == -1.0) && y.is_infinite() {
        f64::NAN
    } else if y == 2.0 {
        x * x
    } else {
        x.powf(y)
    }
}

pub mod regex {
    use std::collections::HashMap;

    #[derive(Clone, Debug)]
    enum Item {
        Ch(u16),
        Range(u16, u16),
        Digit(bool),
        Word(bool),
        Space(bool),
    }

    #[derive(Clone, Debug)]
    enum Inst {
        Char(u16),
        Any,
        Class(bool, Vec<Item>),
        Start,
        End,
        WordB(bool),
        Save(usize),
        Split(usize, usize),
        Jmp(usize),
        Back(usize),
        Look(bool, bool, Vec<Inst>),
        EmptyStart(usize),
        EmptyEnd(usize),
        SetReg(usize, usize),
        Inc(usize),
        RepCheck(usize, usize, Option<usize>, bool, usize),
        Match,
    }

    #[derive(Debug)]
    pub struct Prog {
        insts: Vec<Inst>,
        pub ncap: usize,
        nreg: usize,
        pub icase: bool,
        pub multiline: bool,
        pub dotall: bool,
        pub names: HashMap<String, usize>,
    }

    enum Node {
        Empty,
        Ch(u16),
        Any,
        Class(bool, Vec<Item>),
        Start,
        End,
        WordB(bool),
        Group(Box<Node>, Option<usize>),
        Alt(Vec<Node>),
        Seq(Vec<Node>),
        Rep(Box<Node>, usize, Option<usize>, bool),
        Back(usize),
        Look(bool, bool, Box<Node>),
    }

    struct Parser<'a> {
        s: &'a [u16],
        i: usize,
        ncap: usize,
        total: usize,
        names: HashMap<String, usize>,
    }

    fn count_groups(s: &[u16]) -> usize {
        let mut n = 0;
        let mut i = 0;
        let mut in_class = false;
        while i < s.len() {
            let c = s[i];
            if c == '\\' as u16 {
                i += 2;
                continue;
            }
            if in_class {
                if c == ']' as u16 {
                    in_class = false;
                }
            } else if c == '[' as u16 {
                in_class = true;
            } else if c == '(' as u16 {
                if s.get(i + 1) != Some(&('?' as u16)) {
                    n += 1;
                } else if s.get(i + 2) == Some(&('<' as u16))
                    && !matches!(s.get(i + 3), Some(&x) if x == '=' as u16 || x == '!' as u16)
                {
                    n += 1;
                }
            }
            i += 1;
        }
        n
    }
    fn is_digit(c: u16) -> bool {
        (0x30..=0x39).contains(&c)
    }
    fn is_word(c: u16) -> bool {
        is_digit(c) || (0x41..=0x5a).contains(&c) || (0x61..=0x7a).contains(&c) || c == 0x5f
    }
    fn is_space(c: u16) -> bool {
        matches!(
            c,
            9 | 10
                | 11
                | 12
                | 13
                | 32
                | 0xa0
                | 0x1680
                | 0x2028
                | 0x2029
                | 0x202f
                | 0x205f
                | 0x3000
                | 0xfeff
        ) || (0x2000..=0x200a).contains(&c)
    }
    fn is_lt(c: u16) -> bool {
        matches!(c, 10 | 13 | 0x2028 | 0x2029)
    }

    impl<'a> Parser<'a> {
        fn peek(&self) -> Option<u16> {
            self.s.get(self.i).copied()
        }
        fn eat(&mut self, c: char) -> bool {
            if self.peek() == Some(c as u16) {
                self.i += 1;
                true
            } else {
                false
            }
        }
        fn alt(&mut self) -> Result<Node, String> {
            let mut alts = vec![self.seq()?];
            while self.eat('|') {
                alts.push(self.seq()?);
            }
            Ok(if alts.len() == 1 {
                alts.pop().unwrap()
            } else {
                Node::Alt(alts)
            })
        }
        fn seq(&mut self) -> Result<Node, String> {
            let mut items = Vec::new();
            while let Some(c) = self.peek() {
                if c == '|' as u16 || c == ')' as u16 {
                    break;
                }
                let atom = self.atom()?;
                items.push(self.quant(atom)?);
            }
            Ok(if items.is_empty() {
                Node::Empty
            } else if items.len() == 1 {
                items.pop().unwrap()
            } else {
                Node::Seq(items)
            })
        }
        fn num(&mut self) -> Option<usize> {
            let st = self.i;
            let mut n = 0usize;
            while let Some(c) = self.peek() {
                if is_digit(c) {
                    n = n.saturating_mul(10).saturating_add((c - 0x30) as usize);
                    self.i += 1;
                } else {
                    break;
                }
            }
            if self.i == st {
                None
            } else {
                Some(n)
            }
        }
        fn quant(&mut self, atom: Node) -> Result<Node, String> {
            let (min, max) = match self.peek() {
                Some(c) if c == '*' as u16 => {
                    self.i += 1;
                    (0, None)
                }
                Some(c) if c == '+' as u16 => {
                    self.i += 1;
                    (1, None)
                }
                Some(c) if c == '?' as u16 => {
                    self.i += 1;
                    (0, Some(1))
                }
                Some(c) if c == '{' as u16 => {
                    let save = self.i;
                    self.i += 1;
                    if let Some(a) = self.num() {
                        let r = if self.eat(',') {
                            if self.peek() == Some('}' as u16) {
                                Some((a, None))
                            } else {
                                self.num().map(|b| (a, Some(b)))
                            }
                        } else {
                            Some((a, Some(a)))
                        };
                        if let (Some((mn, mx)), true) = (r, self.eat('}')) {
                            (mn, mx)
                        } else {
                            self.i = save;
                            return Ok(atom);
                        }
                    } else {
                        self.i = save;
                        return Ok(atom);
                    }
                }
                _ => return Ok(atom),
            };
            let greedy = !self.eat('?');
            if let Node::Start | Node::End | Node::WordB(_) = atom {
                return Err("nothing to repeat".into());
            }
            Ok(Node::Rep(Box::new(atom), min, max, greedy))
        }
        fn atom(&mut self) -> Result<Node, String> {
            let c = self.peek().ok_or("unexpected end")?;
            self.i += 1;
            match char::from_u32(c as u32).unwrap_or('\u{fffd}') {
                '^' => Ok(Node::Start),
                '$' => Ok(Node::End),
                '.' => Ok(Node::Any),
                '(' => {
                    if self.eat('?') {
                        if self.eat(':') {
                            let n = self.alt()?;
                            if !self.eat(')') {
                                return Err("missing )".into());
                            }
                            return Ok(Node::Group(Box::new(n), None));
                        }
                        if self.eat('=') || self.eat('!') {
                            let neg = self.s[self.i - 1] == '!' as u16;
                            let n = self.alt()?;
                            if !self.eat(')') {
                                return Err("missing )".into());
                            }
                            return Ok(Node::Look(true, neg, Box::new(n)));
                        }
                        if self.eat('<') {
                            if self.peek() == Some('=' as u16) || self.peek() == Some('!' as u16) {
                                return Err("lookbehind unsupported".into());
                            }
                            let st = self.i;
                            while self.peek().is_some() && self.peek() != Some('>' as u16) {
                                self.i += 1;
                            }
                            let name = String::from_utf16_lossy(&self.s[st..self.i]);
                            let valid = !name.is_empty()
                                && name.chars().enumerate().all(|(k, c)| {
                                    c == '$'
                                        || c == '_'
                                        || c.is_alphabetic()
                                        || (k > 0 && c.is_numeric())
                                });
                            if !valid || self.peek() != Some('>' as u16) {
                                return Err("Invalid capture group name".into());
                            }
                            self.i += 1;
                            self.ncap += 1;
                            let idx = self.ncap;
                            self.names.insert(name, idx);
                            let n = self.alt()?;
                            if !self.eat(')') {
                                return Err("missing )".into());
                            }
                            return Ok(Node::Group(Box::new(n), Some(idx)));
                        }
                        return Err("bad group".into());
                    }
                    self.ncap += 1;
                    let idx = self.ncap;
                    let n = self.alt()?;
                    if !self.eat(')') {
                        return Err("missing )".into());
                    }
                    Ok(Node::Group(Box::new(n), Some(idx)))
                }
                '[' => self.class(),
                '\\' => self.escape(false).map(|e| match e {
                    Esc::Ch(c) => Node::Ch(c),
                    Esc::Item(it) => Node::Class(false, vec![it]),
                    Esc::WordB(b) => Node::WordB(b),
                    Esc::Back(n) => Node::Back(n),
                }),
                '*' | '+' | '?' => Err("nothing to repeat".into()),
                _ => Ok(Node::Ch(c)),
            }
        }
        fn hex(&mut self, n: usize) -> Option<u16> {
            if self.i + n > self.s.len() {
                return None;
            }
            let mut v = 0u32;
            for k in 0..n {
                let d = (self.s[self.i + k] as u8 as char).to_digit(16)?;
                if self.s[self.i + k] > 127 {
                    return None;
                }
                v = v * 16 + d;
            }
            self.i += n;
            Some(v as u16)
        }
        fn escape(&mut self, in_class: bool) -> Result<Esc, String> {
            let c = self.peek().ok_or("\\ at end of pattern")?;
            self.i += 1;
            let ch = char::from_u32(c as u32).unwrap_or('\u{fffd}');
            Ok(match ch {
                'd' => Esc::Item(Item::Digit(true)),
                'D' => Esc::Item(Item::Digit(false)),
                'w' => Esc::Item(Item::Word(true)),
                'W' => Esc::Item(Item::Word(false)),
                's' => Esc::Item(Item::Space(true)),
                'S' => Esc::Item(Item::Space(false)),
                'b' => {
                    if in_class {
                        Esc::Ch(8)
                    } else {
                        Esc::WordB(true)
                    }
                }
                'B' => Esc::WordB(false),
                'n' => Esc::Ch(10),
                'r' => Esc::Ch(13),
                't' => Esc::Ch(9),
                'f' => Esc::Ch(12),
                'v' => Esc::Ch(11),
                '0' if !self.peek().map(is_digit).unwrap_or(false) => Esc::Ch(0),
                'x' => {
                    let st = self.i;
                    match self.hex(2) {
                        Some(v) => Esc::Ch(v),
                        None => {
                            self.i = st;
                            Esc::Ch('x' as u16)
                        }
                    }
                }
                'u' => {
                    let st = self.i;
                    match self.hex(4) {
                        Some(v) => Esc::Ch(v),
                        None => {
                            self.i = st;
                            Esc::Ch('u' as u16)
                        }
                    }
                }
                'c' => {
                    if let Some(l) = self.peek() {
                        if (l as u8 as char).is_ascii_alphabetic() && l < 128 {
                            self.i += 1;
                            return Ok(Esc::Ch(l % 32));
                        }
                    }
                    Esc::Ch('\\' as u16)
                }
                '1'..='9' if !in_class => {
                    self.i -= 1;
                    let save = self.i;
                    let n = self.num().unwrap_or(0);
                    if n <= self.total {
                        Esc::Back(n)
                    } else {
                        // legacy octal escape ( with fewer than 5 groups)
                        self.i = save;
                        let mut v = 0u16;
                        let mut k = 0;
                        while k < 3
                            && self.peek().is_some_and(|c| (0x30..=0x37).contains(&c))
                            && v * 8 + (self.peek().unwrap() - 0x30) <= 255
                        {
                            v = v * 8 + (self.peek().unwrap() - 0x30);
                            self.i += 1;
                            k += 1;
                        }
                        if k == 0 {
                            self.i += 1;
                            Esc::Ch(c)
                        } else {
                            Esc::Ch(v)
                        }
                    }
                }
                '1'..='7' if in_class => {
                    self.i -= 1;
                    let mut v = 0u16;
                    let mut k = 0;
                    while k < 3
                        && self.peek().is_some_and(|c| (0x30..=0x37).contains(&c))
                        && v * 8 + (self.peek().unwrap() - 0x30) <= 255
                    {
                        v = v * 8 + (self.peek().unwrap() - 0x30);
                        self.i += 1;
                        k += 1;
                    }
                    Esc::Ch(v)
                }
                _ => Esc::Ch(c),
            })
        }
        fn class(&mut self) -> Result<Node, String> {
            let neg = self.eat('^');
            let mut items = Vec::new();
            loop {
                let c = self.peek().ok_or("unterminated character class")?;
                self.i += 1;
                if c == ']' as u16 {
                    break;
                }
                let lo = if c == '\\' as u16 {
                    match self.escape(true)? {
                        Esc::Ch(c) => c,
                        Esc::Item(it) => {
                            items.push(it);
                            continue;
                        }
                        _ => return Err("bad class escape".into()),
                    }
                } else {
                    c
                };
                if self.peek() == Some('-' as u16)
                    && self.s.get(self.i + 1).is_some_and(|&n| n != ']' as u16)
                {
                    self.i += 1;
                    let c2 = self.peek().unwrap();
                    self.i += 1;
                    let hi = if c2 == '\\' as u16 {
                        match self.escape(true)? {
                            Esc::Ch(c) => c,
                            Esc::Item(it) => {
                                items.push(Item::Ch(lo));
                                items.push(Item::Ch('-' as u16));
                                items.push(it);
                                continue;
                            }
                            _ => return Err("bad class escape".into()),
                        }
                    } else {
                        c2
                    };
                    if hi < lo {
                        return Err("Range out of order in character class".into());
                    }
                    items.push(Item::Range(lo, hi));
                } else {
                    items.push(Item::Ch(lo));
                }
            }
            Ok(Node::Class(neg, items))
        }
    }

    enum Esc {
        Ch(u16),
        Item(Item),
        WordB(bool),
        Back(usize),
    }

    struct Gen {
        out: Vec<Inst>,
        nreg: usize,
    }

    fn nullable(n: &Node) -> bool {
        match n {
            Node::Empty
            | Node::Start
            | Node::End
            | Node::WordB(_)
            | Node::Look(..)
            | Node::Back(_) => true,
            Node::Ch(_) | Node::Any | Node::Class(..) => false,
            Node::Group(n, _) => nullable(n),
            Node::Alt(v) => v.iter().any(nullable),
            Node::Seq(v) => v.iter().all(nullable),
            Node::Rep(n, min, _, _) => *min == 0 || nullable(n),
        }
    }

    impl Gen {
        fn emit(&mut self, i: Inst) -> usize {
            self.out.push(i);
            self.out.len() - 1
        }
        fn gen(&mut self, n: &Node) {
            match n {
                Node::Empty => {}
                Node::Ch(c) => {
                    self.emit(Inst::Char(*c));
                }
                Node::Any => {
                    self.emit(Inst::Any);
                }
                Node::Class(neg, it) => {
                    self.emit(Inst::Class(*neg, it.clone()));
                }
                Node::Start => {
                    self.emit(Inst::Start);
                }
                Node::End => {
                    self.emit(Inst::End);
                }
                Node::WordB(b) => {
                    self.emit(Inst::WordB(*b));
                }
                Node::Back(k) => {
                    self.emit(Inst::Back(*k));
                }
                Node::Group(n, cap) => {
                    if let Some(k) = cap {
                        self.emit(Inst::Save(2 * k));
                        self.gen(n);
                        self.emit(Inst::Save(2 * k + 1));
                    } else {
                        self.gen(n);
                    }
                }
                Node::Alt(alts) => {
                    let mut jmps = Vec::new();
                    for (k, a) in alts.iter().enumerate() {
                        if k + 1 < alts.len() {
                            let sp = self.emit(Inst::Split(0, 0));
                            self.gen(a);
                            jmps.push(self.emit(Inst::Jmp(0)));
                            let next = self.out.len();
                            self.out[sp] = Inst::Split(sp + 1, next);
                        } else {
                            self.gen(a);
                        }
                    }
                    let end = self.out.len();
                    for j in jmps {
                        self.out[j] = Inst::Jmp(end);
                    }
                }
                Node::Seq(v) => {
                    for x in v {
                        self.gen(x);
                    }
                }
                Node::Look(ahead, neg, n) => {
                    let mut g = Gen {
                        out: Vec::new(),
                        nreg: self.nreg,
                    };
                    g.gen(n);
                    g.emit(Inst::Match);
                    self.nreg = g.nreg;
                    self.emit(Inst::Look(*ahead, *neg, g.out));
                }
                Node::Rep(n, min, max, greedy) if *min > 10 || max.is_some_and(|m| m > 10) => {
                    let reg = self.nreg;
                    self.nreg += 1;
                    self.emit(Inst::SetReg(reg, 0));
                    let chk = self.emit(Inst::RepCheck(reg, *min, *max, *greedy, 0));
                    let ereg = self.nreg;
                    if nullable(n) {
                        self.nreg += 1;
                        self.emit(Inst::EmptyStart(ereg));
                    }
                    self.gen(n);
                    if nullable(n) {
                        self.emit(Inst::EmptyEnd(ereg));
                    }
                    self.emit(Inst::Inc(reg));
                    self.emit(Inst::Jmp(chk));
                    let end = self.out.len();
                    self.out[chk] = Inst::RepCheck(reg, *min, *max, *greedy, end);
                }
                Node::Rep(n, min, max, greedy) => {
                    for _ in 0..*min {
                        self.gen(n);
                    }
                    match max {
                        None => {
                            let chk = nullable(n);
                            let reg = self.nreg;
                            if chk {
                                self.nreg += 1;
                            }
                            let sp = self.emit(Inst::Split(0, 0));
                            if chk {
                                self.emit(Inst::EmptyStart(reg));
                            }
                            self.gen(n);
                            if chk {
                                self.emit(Inst::EmptyEnd(reg));
                            }
                            self.emit(Inst::Jmp(sp));
                            let end = self.out.len();
                            self.out[sp] = if *greedy {
                                Inst::Split(sp + 1, end)
                            } else {
                                Inst::Split(end, sp + 1)
                            };
                        }
                        Some(mx) => {
                            let mut splits = Vec::new();
                            for _ in *min..*mx {
                                splits.push(self.emit(Inst::Split(0, 0)));
                                self.gen(n);
                            }
                            let end = self.out.len();
                            for sp in splits {
                                self.out[sp] = if *greedy {
                                    Inst::Split(sp + 1, end)
                                } else {
                                    Inst::Split(end, sp + 1)
                                };
                            }
                        }
                    }
                }
            }
        }
    }

    pub type Caps = Vec<Option<usize>>;

    impl Prog {
        pub fn compile(src: &[u16], flags: &str) -> Result<Prog, String> {
            for f in flags.chars() {
                if !"gimsyu".contains(f) || flags.matches(f).count() > 1 {
                    return Err(format!(
                        "Invalid flags supplied to RegExp constructor '{}'",
                        flags
                    ));
                }
            }
            if flags.contains('u') {
                return Err("unicode flag unsupported".into());
            }
            let mut p = Parser {
                s: src,
                i: 0,
                ncap: 0,
                total: count_groups(src),
                names: HashMap::new(),
            };
            let n = p.alt()?;
            if p.i < src.len() {
                return Err("Unmatched ')'".into());
            }
            let mut g = Gen {
                out: Vec::new(),
                nreg: 0,
            };
            g.gen(&n);
            g.emit(Inst::Match);
            Ok(Prog {
                insts: g.out,
                ncap: p.ncap,
                nreg: g.nreg,
                icase: flags.contains('i'),
                multiline: flags.contains('m'),
                dotall: flags.contains('s'),
                names: p.names,
            })
        }
        fn canon(&self, c: u16) -> u16 {
            if !self.icase {
                return c;
            }
            match char::from_u32(c as u32) {
                Some(ch) => {
                    let mut u = ch.to_uppercase();
                    match (u.next(), u.next()) {
                        (Some(x), None)
                            if (x as u32) < 0x10000 && !(c >= 128 && (x as u32) < 128) =>
                        {
                            x as u16
                        }
                        _ => c,
                    }
                }
                None => c,
            }
        }
        fn item_match(&self, it: &Item, c: u16) -> bool {
            match it {
                Item::Ch(x) => *x == c || (self.icase && self.canon(*x) == self.canon(c)),
                Item::Range(a, b) => {
                    (*a..=*b).contains(&c)
                        || (self.icase && {
                            let up = self.canon(c);
                            let lo = char::from_u32(c as u32)
                                .map(|ch| {
                                    let mut l = ch.to_lowercase();
                                    match (l.next(), l.next()) {
                                        (Some(x), None) if (x as u32) < 0x10000 => x as u16,
                                        _ => c,
                                    }
                                })
                                .unwrap_or(c);
                            (*a..=*b).contains(&up) || (*a..=*b).contains(&lo)
                        })
                }
                Item::Digit(p) => is_digit(c) == *p,
                Item::Word(p) => is_word(c) == *p,
                Item::Space(p) => is_space(c) == *p,
            }
        }
        fn run(
            &self,
            insts: &[Inst],
            s: &[u16],
            start: usize,
            caps: &mut Caps,
            regs: &mut [usize],
        ) -> Option<usize> {
            enum Bt {
                Branch(usize, usize),
                Cap(usize, Option<usize>),
                Reg(usize, usize),
            }
            let mut stack: Vec<Bt> = vec![Bt::Branch(0, start)];
            let mut steps = 0u64;
            'outer: while let Some(top) = stack.pop() {
                let (mut pc, mut pos) = match top {
                    Bt::Cap(i, v) => {
                        caps[i] = v;
                        continue;
                    }
                    Bt::Reg(i, v) => {
                        regs[i] = v;
                        continue;
                    }
                    Bt::Branch(pc, pos) => (pc, pos),
                };
                loop {
                    steps += 1;
                    if steps > 20_000_000 {
                        return None;
                    }
                    match &insts[pc] {
                        Inst::Match => return Some(pos),
                        Inst::Char(c) => {
                            if pos < s.len()
                                && (s[pos] == *c
                                    || (self.icase && self.canon(s[pos]) == self.canon(*c)))
                            {
                                pos += 1;
                                pc += 1;
                            } else {
                                continue 'outer;
                            }
                        }
                        Inst::Any => {
                            if pos < s.len() && (self.dotall || !is_lt(s[pos])) {
                                pos += 1;
                                pc += 1;
                            } else {
                                continue 'outer;
                            }
                        }
                        Inst::Class(neg, items) => {
                            if pos < s.len()
                                && (items.iter().any(|it| self.item_match(it, s[pos])) != *neg)
                            {
                                pos += 1;
                                pc += 1;
                            } else {
                                continue 'outer;
                            }
                        }
                        Inst::Start => {
                            if pos == 0 || (self.multiline && is_lt(s[pos - 1])) {
                                pc += 1;
                            } else {
                                continue 'outer;
                            }
                        }
                        Inst::End => {
                            if pos == s.len() || (self.multiline && is_lt(s[pos])) {
                                pc += 1;
                            } else {
                                continue 'outer;
                            }
                        }
                        Inst::WordB(want) => {
                            let a = pos > 0 && is_word(s[pos - 1]);
                            let b = pos < s.len() && is_word(s[pos]);
                            if (a != b) == *want {
                                pc += 1;
                            } else {
                                continue 'outer;
                            }
                        }
                        Inst::Save(i) => {
                            stack.push(Bt::Cap(*i, caps[*i]));
                            caps[*i] = Some(pos);
                            pc += 1;
                        }
                        Inst::Split(a, b) => {
                            stack.push(Bt::Branch(*b, pos));
                            pc = *a;
                        }
                        Inst::Jmp(a) => pc = *a,
                        Inst::Back(k) => {
                            let (a, b) = (
                                caps.get(2 * k).copied().flatten(),
                                caps.get(2 * k + 1).copied().flatten(),
                            );
                            match (a, b) {
                                (Some(a), Some(b)) if b >= a => {
                                    let len = b - a;
                                    if pos + len <= s.len()
                                        && (0..len).all(|j| {
                                            s[a + j] == s[pos + j]
                                                || (self.icase
                                                    && self.canon(s[a + j])
                                                        == self.canon(s[pos + j]))
                                        })
                                    {
                                        pos += len;
                                        pc += 1;
                                    } else {
                                        continue 'outer;
                                    }
                                }
                                _ => pc += 1,
                            }
                        }
                        Inst::Look(_ahead, neg, sub) => {
                            let mut c2 = caps.clone();
                            let mut r2 = regs.to_vec();
                            let m = self.run(sub, s, pos, &mut c2, &mut r2);
                            if m.is_some() != *neg {
                                if m.is_some() {
                                    for (i, v) in c2.iter().enumerate() {
                                        if caps[i] != *v {
                                            stack.push(Bt::Cap(i, caps[i]));
                                            caps[i] = *v;
                                        }
                                    }
                                }
                                pc += 1;
                            } else {
                                continue 'outer;
                            }
                        }
                        Inst::SetReg(r, v) => {
                            stack.push(Bt::Reg(*r, regs[*r]));
                            regs[*r] = *v;
                            pc += 1;
                        }
                        Inst::Inc(r) => {
                            stack.push(Bt::Reg(*r, regs[*r]));
                            regs[*r] += 1;
                            pc += 1;
                        }
                        Inst::RepCheck(r, min, max, greedy, exit) => {
                            let cnt = regs[*r];
                            if cnt < *min {
                                pc += 1;
                            } else if max.is_some_and(|m| cnt >= m) {
                                pc = *exit;
                            } else if *greedy {
                                stack.push(Bt::Branch(*exit, pos));
                                pc += 1;
                            } else {
                                stack.push(Bt::Branch(pc + 1, pos));
                                pc = *exit;
                            }
                        }
                        Inst::EmptyStart(r) => {
                            stack.push(Bt::Reg(*r, regs[*r]));
                            regs[*r] = pos;
                            pc += 1;
                        }
                        Inst::EmptyEnd(r) => {
                            if regs[*r] == pos {
                                continue 'outer;
                            }
                            pc += 1;
                        }
                    }
                }
            }
            None
        }
        /// find the first match starting at index >= from (or exactly at from when sticky). Returns capture positions (2 per group, group 0 first).
        pub fn exec(&self, s: &[u16], from: usize, sticky: bool) -> Option<Caps> {
            let mut st = from;
            while st <= s.len() {
                let mut caps: Caps = vec![None; 2 * (self.ncap + 1)];
                let mut regs = vec![0usize; self.nreg];
                if let Some(end) = self.run(&self.insts, s, st, &mut caps, &mut regs) {
                    caps[0] = Some(st);
                    caps[1] = Some(end);
                    return Some(caps);
                }
                if sticky {
                    return None;
                }
                st += 1;
            }
            None
        }
    }
}
fn expand_repl(tpl: &[u16], s: &[u16], caps: &regex::Caps, ncap: usize) -> Vec<u16> {
    let mut out = Vec::new();
    let mut i = 0;
    let m0 = caps[0].unwrap();
    let m1 = caps[1].unwrap();
    while i < tpl.len() {
        let c = tpl[i];
        if c == '$' as u16 && i + 1 < tpl.len() {
            let d = tpl[i + 1];
            if d == '$' as u16 {
                out.push(c);
                i += 2;
                continue;
            }
            if d == '&' as u16 {
                out.extend_from_slice(&s[m0..m1]);
                i += 2;
                continue;
            }
            if d == '`' as u16 {
                out.extend_from_slice(&s[..m0]);
                i += 2;
                continue;
            }
            if d == '\'' as u16 {
                out.extend_from_slice(&s[m1..]);
                i += 2;
                continue;
            }
            if (0x30..=0x39).contains(&d) {
                let d1 = (d - 0x30) as usize;
                let mut n = d1;
                let mut used = 2;
                if i + 2 < tpl.len() && (0x30..=0x39).contains(&tpl[i + 2]) {
                    let n2 = d1 * 10 + (tpl[i + 2] - 0x30) as usize;
                    if n2 >= 1 && n2 <= ncap {
                        n = n2;
                        used = 3;
                    }
                }
                if n >= 1 && n <= ncap {
                    if let (Some(a), Some(b)) = (caps[2 * n], caps[2 * n + 1]) {
                        out.extend_from_slice(&s[a..b]);
                    }
                    i += used;
                    continue;
                }
            }
        }
        out.push(c);
        i += 1;
    }
    out
}
pub struct Re {
    pub prog: regex::Prog,
    pub global: bool,
}
pub fn re_lit(src: &[u16], flags: &str) -> Re {
    Re {
        prog: regex::Prog::compile(src, flags).unwrap(),
        global: flags.contains('g'),
    }
}
pub fn re_test(re: &Re, s: &[u16]) -> bool {
    re.prog.exec(s, 0, false).is_some()
}
fn caps_strs(c: &regex::Caps, s: &[u16], n: usize) -> Vec<Option<S>> {
    (0..=n)
        .map(|g| match (c[2 * g], c[2 * g + 1]) {
            (Some(a), Some(b)) => Some(s[a..b].to_vec()),
            _ => None,
        })
        .collect()
}
pub fn re_match(re: &Re, s: &[u16]) -> Option<Vec<Option<S>>> {
    re.prog
        .exec(s, 0, false)
        .map(|c| caps_strs(&c, s, re.prog.ncap))
}
pub fn re_match_g(re: &Re, s: &[u16]) -> Option<Vec<S>> {
    let mut out = vec![];
    let mut pos = 0usize;
    while pos <= s.len() {
        match re.prog.exec(s, pos, false) {
            Some(c) => {
                let (a, b) = (c[0].unwrap(), c[1].unwrap());
                out.push(s[a..b].to_vec());
                pos = if b == a { b + 1 } else { b };
            }
            None => break,
        }
    }
    if out.is_empty() {
        None
    } else {
        Some(out)
    }
}
pub fn re_replace(re: &Re, s: &[u16], rep: &[u16]) -> S {
    let mut out: Vec<u16> = vec![];
    let mut last = 0usize;
    let mut pos = 0usize;
    loop {
        if pos > s.len() {
            break;
        }
        let caps = match re.prog.exec(s, pos, false) {
            Some(c) => c,
            None => break,
        };
        let (a, b) = (caps[0].unwrap(), caps[1].unwrap());
        out.extend_from_slice(&s[last..a]);
        out.extend(expand_repl(rep, s, &caps, re.prog.ncap));
        last = b;
        if !re.global {
            break;
        }
        pos = if b == a { b + 1 } else { b };
    }
    out.extend_from_slice(&s[last.min(s.len())..]);
    out
}
pub fn re_split(s: &[u16], re: &Re) -> Vec<S> {
    if s.is_empty() {
        return if re.prog.exec(s, 0, true).is_some() {
            vec![]
        } else {
            vec![vec![]]
        };
    }
    let mut out = vec![];
    let mut p = 0usize;
    let mut q = 0usize;
    while q < s.len() {
        match re.prog.exec(s, q, true) {
            Some(c) => {
                let e = c[1].unwrap().min(s.len());
                if e == p {
                    q += 1;
                } else {
                    out.push(s[p..q].to_vec());
                    p = e;
                    q = p;
                }
            }
            None => {
                q += 1;
            }
        }
    }
    out.push(s[p..].to_vec());
    out
}

fn s_map_case(s: &[u16], upper: bool) -> S {
    fn flush(chunk: &mut String, out: &mut S, upper: bool) {
        if !chunk.is_empty() {
            let mapped = if upper {
                chunk.to_uppercase()
            } else {
                chunk.to_lowercase()
            };
            out.extend(mapped.encode_utf16());
            chunk.clear();
        }
    }
    let mut out: S = Vec::with_capacity(s.len());
    let mut chunk = String::new();
    for r in char::decode_utf16(s.iter().copied()) {
        match r {
            Ok(c) => chunk.push(c),
            Err(e) => {
                flush(&mut chunk, &mut out, upper);
                out.push(e.unpaired_surrogate());
            }
        }
    }
    flush(&mut chunk, &mut out, upper);
    out
}
pub fn s_to_lower(s: &[u16]) -> S {
    s_map_case(s, false)
}
pub fn s_to_upper(s: &[u16]) -> S {
    s_map_case(s, true)
}

pub fn s_join_opt(v: &[Option<S>], sep: &[u16]) -> S {
    let mut out: S = Vec::new();
    for (i, x) in v.iter().enumerate() {
        if i > 0 {
            out.extend_from_slice(sep);
        }
        if let Some(s) = x {
            out.extend_from_slice(s);
        }
    }
    out
}

// ---- T4 additions ----
pub fn re_replace_fn<F: FnMut(S) -> Result<S, JsErr>>(
    re: &Re,
    s: &[u16],
    f: &mut F,
) -> Result<S, JsErr> {
    let mut out: Vec<u16> = vec![];
    let mut last = 0usize;
    let mut pos = 0usize;
    while pos <= s.len() {
        let caps = match re.prog.exec(s, pos, false) {
            Some(c) => c,
            None => break,
        };
        let (a, b) = (caps[0].unwrap(), caps[1].unwrap());
        out.extend_from_slice(&s[last..a]);
        out.extend(f(s[a..b].to_vec())?);
        last = b;
        if !re.global {
            break;
        }
        pos = if b == a { b + 1 } else { b };
    }
    out.extend_from_slice(&s[last.min(s.len())..]);
    Ok(out)
}
pub fn re_replace_with<F: FnMut(S) -> S>(re: &Re, s: &[u16], f: &mut F) -> S {
    let mut out: Vec<u16> = vec![];
    let mut last = 0usize;
    let mut pos = 0usize;
    while pos <= s.len() {
        let caps = match re.prog.exec(s, pos, false) {
            Some(c) => c,
            None => break,
        };
        let (a, b) = (caps[0].unwrap(), caps[1].unwrap());
        out.extend_from_slice(&s[last..a]);
        out.extend(f(s[a..b].to_vec()));
        last = b;
        if !re.global {
            break;
        }
        pos = if b == a { b + 1 } else { b };
    }
    out.extend_from_slice(&s[last.min(s.len())..]);
    out
}
fn uri_err() -> JsErr {
    JsErr {
        class: "URIError",
        msg: s_lit("URI malformed"),
    }
}
fn uri_hex(s: &[u16], k: usize) -> Result<u32, JsErr> {
    if k + 2 >= s.len() {
        return Err(uri_err());
    }
    let h = |c: u16| char::from_u32(c as u32).and_then(|ch| ch.to_digit(16));
    match (h(s[k + 1]), h(s[k + 2])) {
        (Some(a), Some(b)) => Ok(a * 16 + b),
        _ => Err(uri_err()),
    }
}
pub fn uri_decode_component(s: &[u16]) -> Result<S, JsErr> {
    let n = s.len();
    let mut out: S = Vec::new();
    let mut k = 0;
    while k < n {
        let c = s[k];
        if c != 0x25 {
            out.push(c);
            k += 1;
            continue;
        }
        let b = uri_hex(s, k)?;
        k += 3;
        if b < 0x80 {
            out.push(b as u16);
            continue;
        }
        let (nb, minv) = if b & 0xE0 == 0xC0 {
            (2, 0x80)
        } else if b & 0xF0 == 0xE0 {
            (3, 0x800)
        } else if b & 0xF8 == 0xF0 {
            (4, 0x10000)
        } else {
            return Err(uri_err());
        };
        let mut cp = b & (0xFF >> (nb + 1));
        for _ in 1..nb {
            if k >= n || s[k] != 0x25 {
                return Err(uri_err());
            }
            let b2 = uri_hex(s, k)?;
            if b2 & 0xC0 != 0x80 {
                return Err(uri_err());
            }
            cp = (cp << 6) | (b2 & 0x3F);
            k += 3;
        }
        if cp < minv || cp > 0x10FFFF || (0xD800..=0xDFFF).contains(&cp) {
            return Err(uri_err());
        }
        if cp >= 0x10000 {
            let v = cp - 0x10000;
            out.push((0xD800 + (v >> 10)) as u16);
            out.push((0xDC00 + (v & 0x3FF)) as u16);
        } else {
            out.push(cp as u16);
        }
    }
    Ok(out)
}
pub fn uri_encode_component(s: &[u16]) -> Result<S, JsErr> {
    let mut out: S = Vec::new();
    let mut i = 0;
    while i < s.len() {
        let c = s[i] as u32;
        let cp;
        if (0xDC00..=0xDFFF).contains(&c) {
            return Err(uri_err());
        }
        if (0xD800..=0xDBFF).contains(&c) {
            if i + 1 >= s.len() {
                return Err(uri_err());
            }
            let d = s[i + 1] as u32;
            if !(0xDC00..=0xDFFF).contains(&d) {
                return Err(uri_err());
            }
            cp = 0x10000 + ((c - 0xD800) << 10) + (d - 0xDC00);
            i += 1;
        } else {
            cp = c;
        }
        i += 1;
        let keep = cp < 128 && {
            let b = cp as u8;
            b.is_ascii_alphanumeric() || b"-_.!~*'()".contains(&b)
        };
        if keep {
            out.push(cp as u16);
        } else {
            let mut buf = [0u8; 4];
            let ch = char::from_u32(cp).unwrap_or('\u{fffd}');
            for b in ch.encode_utf8(&mut buf).bytes() {
                out.extend(format!("%{:02X}", b).encode_utf16());
            }
        }
    }
    Ok(out)
}
pub fn dict_get<T: Clone>(d: &[(S, T)], k: &[u16]) -> Option<T> {
    d.iter()
        .find(|(n, _)| n.as_slice() == k)
        .map(|(_, v)| v.clone())
}
pub fn dict_has<T>(d: &[(S, T)], k: &[u16]) -> bool {
    const PROTO: [&str; 12] = [
        "constructor",
        "__defineGetter__",
        "__defineSetter__",
        "hasOwnProperty",
        "__lookupGetter__",
        "__lookupSetter__",
        "isPrototypeOf",
        "propertyIsEnumerable",
        "toString",
        "valueOf",
        "__proto__",
        "toLocaleString",
    ];
    d.iter().any(|(n, _)| n.as_slice() == k)
        || PROTO
            .iter()
            .any(|p| p.encode_utf16().collect::<Vec<u16>>() == k)
}
pub fn f_not_lt(a: f64, b: f64) -> bool {
    a.partial_cmp(&b) != Some(std::cmp::Ordering::Less)
}
pub fn f_not_gt(a: f64, b: f64) -> bool {
    a.partial_cmp(&b) != Some(std::cmp::Ordering::Greater)
}
pub fn f_not_le(a: f64, b: f64) -> bool {
    !matches!(
        a.partial_cmp(&b),
        Some(std::cmp::Ordering::Less | std::cmp::Ordering::Equal)
    )
}
pub fn f_not_ge(a: f64, b: f64) -> bool {
    !matches!(
        a.partial_cmp(&b),
        Some(std::cmp::Ordering::Greater | std::cmp::Ordering::Equal)
    )
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub rise: Option<JsDate>,
    pub set: Option<JsDate>,
    pub transit: Option<JsDate>,
    pub lower_transit: Option<JsDate>,
    pub always_up: Option<bool>,
    pub always_down: Option<bool>,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub ra: f64,
    pub dec: f64,
    pub lon: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec3 {
    pub azimuth: f64,
    pub altitude: f64,
    pub distance: f64,
    pub parallactic_angle: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec4 {
    pub ra: f64,
    pub dec: f64,
    pub dist: f64,
    pub lon: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec5 {
    pub dpsi: f64,
    pub eps: f64,
}

pub fn get_moon_times(date: JsDate, lat: f64, lng: f64, utc_offset: Option<f64>) -> Rec1 {
    let t: JsDate = match utc_offset {
        None => from_julian((solar_day_transit(date, c_rad() * (-lng), None) + C_J2000) - 0.5_f64),
        Some(utc_offset) => JsDate::new(civil_midnight(date, utc_offset)),
    };
    let mut h0: f64 = moon_height(t, lat, lng);
    let mut rise: Option<f64> = None;
    let mut set: Option<f64> = None;
    let mut h_max: f64 = h0;
    {
        let mut i: f64 = 1.0_f64;
        'l4: while i <= 24.0_f64 {
            {
                let h1: f64 = moon_height(hours_later(t, i), lat, lng);
                let h2: f64 = moon_height(hours_later(t, i + 1.0_f64), lat, lng);
                h_max = js_max(js_max(h_max, h1), h2);
                let a: f64 = ((h0 + h2) / 2.0_f64) - h1;
                let b: f64 = (h2 - h0) / 2.0_f64;
                let xe: f64 = (-b) / (2.0_f64 * a);
                let d: f64 = (b * b) - ((4.0_f64 * a) * h1);
                let mut roots: f64 = 0.0_f64;
                let mut x1: f64 = 0.0_f64;
                let mut x2: f64 = 0.0_f64;
                let ye: f64 = (((a * xe) + b) * xe) + h1;
                if d >= 0.0_f64 {
                    {
                        let dx: f64 = d.sqrt() / (a.abs() * 2.0_f64);
                        x1 = xe - dx;
                        x2 = xe + dx;
                        if x1.abs() <= 1.0_f64 {
                            roots += 1.0;
                        }
                        if x2.abs() <= 1.0_f64 {
                            roots += 1.0;
                        }
                        if x1 < (-1.0_f64) {
                            x1 = x2;
                        }
                    }
                }
                if roots == 1.0_f64 {
                    {
                        if h0 < 0.0_f64 {
                            rise = Some(i + x1);
                        } else {
                            set = Some(i + x1);
                        }
                    }
                } else {
                    if roots == 2.0_f64 {
                        {
                            rise = Some(i + if ye < 0.0_f64 { x2 } else { x1 });
                            set = Some(i + if ye < 0.0_f64 { x1 } else { x2 });
                        }
                    }
                }
                if rise.is_some() && set.is_some() {
                    break 'l4;
                }
                h0 = h2;
            }
            i += 2.0_f64;
        }
    }
    let mut result: Rec1 = Rec1 {
        ..Default::default()
    };
    match rise {
        None => {}
        Some(rise) => {
            result.rise = Some(JsDate::new(refine_moon_cross(
                hours_later(t, rise).0,
                lat,
                lng,
            )));
        }
    }
    match set {
        None => {}
        Some(set) => {
            result.set = Some(JsDate::new(refine_moon_cross(
                hours_later(t, set).0,
                lat,
                lng,
            )));
        }
    }
    let lw: f64 = c_rad() * (-lng);
    let transit: Option<f64> = moon_transit(t.0, lw, 0.0_f64);
    let lower_transit: Option<f64> = moon_transit(t.0, lw, c_pi());
    match transit {
        None => {}
        Some(transit) => {
            result.transit = Some(JsDate::new(transit));
        }
    }
    match lower_transit {
        None => {}
        Some(lower_transit) => {
            result.lower_transit = Some(JsDate::new(lower_transit));
        }
    }
    if rise.is_none() && set.is_none() {
        {
            result.always_up = Some(h_max > 0.0_f64);
            result.always_down = Some(h_max <= 0.0_f64);
        }
    }
    result.clone()
}

pub fn from_julian(j: f64) -> JsDate {
    JsDate::new(((j + 0.5_f64) - C_J1970) * c_day_ms())
}

pub fn solar_day_transit(date: JsDate, lw: f64, utc_offset: Option<f64>) -> f64 {
    let anchor: f64 = match utc_offset {
        None => date.0,
        Some(utc_offset) => civil_midnight(date, utc_offset) + (c_day_ms() / 2.0_f64),
    };
    let lon: f64 = C_J0 + (lw / (2.0_f64 * c_pi()));
    solar_transit(js_round(to_days_spec2(anchor) - lon) + lon, lw)
}

pub fn civil_midnight(date: JsDate, utc_offset: f64) -> f64 {
    let off_ms: f64 = utc_offset * 60000.0_f64;
    (((date.0 + off_ms) / c_day_ms()).floor() * c_day_ms()) - off_ms
}

pub fn solar_transit(mut dt: f64, lw: f64) -> f64 {
    {
        let mut i: f64 = 0.0_f64;
        while i < 3.0_f64 {
            {
                let h: f64 = wrap_pi(sidereal_time(dt, lw) - (sun_coords(to_days_tt(dt))).ra);
                dt -= h / (2.0_f64 * c_pi());
            }
            i += 1.0;
        }
    }
    dt
}

pub fn wrap_pi(a: f64) -> f64 {
    a - ((2.0_f64 * c_pi()) * js_round(a / (2.0_f64 * c_pi())))
}

pub fn sidereal_time(d: f64, lw: f64) -> f64 {
    (c_rad() * (280.46061837_f64 + (360.98564736629_f64 * d))) - lw
}

pub fn sun_coords(d: f64) -> Rec2 {
    let t: f64 = d / 36525.0_f64;
    let l0: f64 = c_rad() * (280.46646_f64 + (t * (36000.76983_f64 + (t * 0.0003032_f64))));
    let m: f64 = c_rad() * (357.52911_f64 + (t * (35999.05029_f64 - (t * 0.0001537_f64))));
    let sin_m: f64 = js_sin(m);
    let cos_m: f64 = js_cos(m);
    let c: f64 = c_rad()
        * ((((1.914602_f64 - (t * (0.004817_f64 + (t * 0.000014_f64)))) * sin_m)
            + ((((0.019993_f64 - (0.000101_f64 * t)) * 2.0_f64) * sin_m) * cos_m))
            + ((0.000289_f64 * sin_m) * (3.0_f64 - ((4.0_f64 * sin_m) * sin_m))));
    let om: f64 = c_rad() * (125.04_f64 - (1934.136_f64 * t));
    let l: f64 = (l0 + c) - (c_rad() * (0.00569_f64 + (0.00478_f64 * js_sin(om))));
    let e: f64 = (c_rad()
        * (23.439291_f64 - (t * (0.0130042_f64 + (t * (1.6e-7_f64 - (t * 5.04e-7_f64)))))))
        + ((c_rad() * 0.00256_f64) * js_cos(om));
    Rec2 {
        ra: js_atan2(js_cos(e) * js_sin(l), js_cos(l)),
        dec: js_asin(js_sin(e) * js_sin(l)),
        lon: l,
    }
}

pub fn to_days_tt(d: f64) -> f64 {
    d + (delta_t(d) / 86400.0_f64)
}

pub fn delta_t(d: f64) -> f64 {
    let y: f64 = 2000.0_f64 + (d / 365.2425_f64);
    let t: f64;
    if y < 1920.0_f64 {
        {
            t = y - 1900.0_f64;
            return (-2.79_f64)
                + (t * (1.494119_f64
                    + (t * ((-0.0598939_f64) + (t * (0.0061966_f64 - (t * 0.000197_f64)))))));
        }
    }
    if y < 1941.0_f64 {
        {
            t = y - 1920.0_f64;
            return 21.2_f64 + (t * (0.84493_f64 + (t * ((-0.0761_f64) + (t * 0.0020936_f64)))));
        }
    }
    if y < 1961.0_f64 {
        {
            t = y - 1950.0_f64;
            return 29.07_f64
                + (t * (0.407_f64 + (t * (((-1.0_f64) / 233.0_f64) + (t / 2547.0_f64)))));
        }
    }
    if y < 1986.0_f64 {
        {
            t = y - 1975.0_f64;
            return 45.45_f64
                + (t * (1.067_f64 + (t * (((-1.0_f64) / 260.0_f64) - (t / 718.0_f64)))));
        }
    }
    if y < 2005.0_f64 {
        {
            t = y - 2000.0_f64;
            return 63.86_f64
                + (t * (0.3345_f64
                    + (t * ((-0.060374_f64)
                        + (t * (0.0017275_f64
                            + (t * (0.000651814_f64 + (t * 0.00002373599_f64)))))))));
        }
    }
    if y < 2050.0_f64 {
        {
            t = y - 2000.0_f64;
            return 62.92_f64 + (t * (0.32217_f64 + (t * 0.005589_f64)));
        }
    }
    t = (y - 1820.0_f64) / 100.0_f64;
    ((-20.0_f64) + ((32.0_f64 * t) * t)) - (0.5628_f64 * (2150.0_f64 - y))
}

pub fn to_days(date: JsDate) -> f64 {
    (((date.0 / c_day_ms()) - 0.5_f64) + C_J1970) - C_J2000
}

pub fn to_days_spec2(date: f64) -> f64 {
    (((date / c_day_ms()) - 0.5_f64) + C_J1970) - C_J2000
}

pub fn moon_height(date: JsDate, lat: f64, lng: f64) -> f64 {
    let p: Rec3 = get_moon_position(date, lat, lng);
    (p.altitude + ((0.2725_f64 * js_asin(C_EARTHRADIUS / p.distance)) / c_rad())) + 0.09_f64
}

pub fn get_moon_position(date: JsDate, lat: f64, lng: f64) -> Rec3 {
    let lw: f64 = c_rad() * (-lng);
    let phi: f64 = c_rad() * lat;
    let d: f64 = to_days(date);
    let c: Rec4 = moon_coords(to_days_tt(d));
    let h: f64 = sidereal_time(d, lw) - c.ra;
    let h_geo: f64 = altitude(h, phi, c.dec);
    let h_c2: f64 = h_geo - js_asin((C_EARTHRADIUS / c.dist) * js_cos(h_geo));
    let pa: f64 = js_atan2(
        js_sin(h),
        (js_tan(phi) * js_cos(c.dec)) - (js_sin(c.dec) * js_cos(h)),
    );
    Rec3 {
        azimuth: azimuth(h, phi, c.dec),
        altitude: ((h_c2 + astro_refraction(h_c2)) / c_rad()),
        distance: c.dist,
        parallactic_angle: (pa / c_rad()),
    }
}

pub fn moon_coords(d: f64) -> Rec4 {
    let t: f64 = d / 36525.0_f64;
    let lp: f64 = 218.3164477_f64
        + (t * (481267.88123421_f64
            + (t * ((-0.0015786_f64) + (t * ((1.0_f64 / 538841.0_f64) - (t / 65194000.0_f64)))))));
    let d_c2: f64 = 297.8501921_f64
        + (t * (445267.1114034_f64
            + (t * ((-0.0018819_f64) + (t * ((1.0_f64 / 545868.0_f64) - (t / 113065000.0_f64)))))));
    let m: f64 = 357.5291092_f64
        + (t * (35999.0502909_f64 + (t * ((-0.0001536_f64) + (t / 24490000.0_f64)))));
    let mp: f64 = 134.9633964_f64
        + (t * (477198.8675055_f64
            + (t * (0.0087414_f64 + (t * ((1.0_f64 / 69699.0_f64) - (t / 14712000.0_f64)))))));
    let f: f64 = 93.272095_f64
        + (t * (483202.0175233_f64
            + (t * ((-0.0036539_f64)
                + (t * (((-1.0_f64) / 3526000.0_f64) + (t / 863310000.0_f64)))))));
    let a1: f64 = 119.75_f64 + (131.849_f64 * t);
    let a2: f64 = 53.09_f64 + (479264.29_f64 * t);
    let a3: f64 = 313.45_f64 + (481266.484_f64 * t);
    let e: f64 = 1.0_f64 - (t * (0.002516_f64 + (t * 0.0000074_f64)));
    let dr: f64 = c_rad() * d_c2;
    let mr: f64 = c_rad() * m;
    let mpr: f64 = c_rad() * mp;
    let fr: f64 = c_rad() * f;
    let mut sl: f64 = 0.0_f64;
    let mut sr: f64 = 0.0_f64;
    let mut sb: f64 = 0.0_f64;
    {
        let mut i: f64 = 0.0_f64;
        while i < (c_moon_lon().len() as f64) {
            {
                let m_c2: Option<f64> = v_index(&c_moon_lon(), i + 1.0_f64);
                let arg: f64 = (((v_index(&c_moon_lon(), i).unwrap_or(f64::NAN) * dr)
                    + (m_c2.unwrap_or(f64::NAN) * mr))
                    + (v_index(&c_moon_lon(), i + 2.0_f64).unwrap_or(f64::NAN) * mpr))
                    + (v_index(&c_moon_lon(), i + 3.0_f64).unwrap_or(f64::NAN) * fr);
                let f_c2: f64 = if (m_c2 == Some(1.0_f64)) || (m_c2 == Some(-1.0_f64)) {
                    e
                } else {
                    if (m_c2 == Some(2.0_f64)) || (m_c2 == Some(-2.0_f64)) {
                        e * e
                    } else {
                        1.0_f64
                    }
                };
                sl +=
                    (v_index(&c_moon_lon(), i + 4.0_f64).unwrap_or(f64::NAN) * f_c2) * js_sin(arg);
                sr +=
                    (v_index(&c_moon_lon(), i + 5.0_f64).unwrap_or(f64::NAN) * f_c2) * js_cos(arg);
            }
            i += 6.0_f64;
        }
    }
    {
        let mut i: f64 = 0.0_f64;
        while i < (c_moon_lat().len() as f64) {
            {
                let m_c3: Option<f64> = v_index(&c_moon_lat(), i + 1.0_f64);
                let arg: f64 = (((v_index(&c_moon_lat(), i).unwrap_or(f64::NAN) * dr)
                    + (m_c3.unwrap_or(f64::NAN) * mr))
                    + (v_index(&c_moon_lat(), i + 2.0_f64).unwrap_or(f64::NAN) * mpr))
                    + (v_index(&c_moon_lat(), i + 3.0_f64).unwrap_or(f64::NAN) * fr);
                let f_c3: f64 = if (m_c3 == Some(1.0_f64)) || (m_c3 == Some(-1.0_f64)) {
                    e
                } else {
                    if (m_c3 == Some(2.0_f64)) || (m_c3 == Some(-2.0_f64)) {
                        e * e
                    } else {
                        1.0_f64
                    }
                };
                sb +=
                    (v_index(&c_moon_lat(), i + 4.0_f64).unwrap_or(f64::NAN) * f_c3) * js_sin(arg);
            }
            i += 5.0_f64;
        }
    }
    let a1r: f64 = c_rad() * a1;
    let lpr: f64 = c_rad() * lp;
    sl += ((3958.0_f64 * js_sin(a1r)) + (1962.0_f64 * js_sin(lpr - fr)))
        + (318.0_f64 * js_sin(c_rad() * a2));
    sb += ((((((-2235.0_f64) * js_sin(lpr)) + (382.0_f64 * js_sin(c_rad() * a3)))
        + (175.0_f64 * js_sin(a1r - fr)))
        + (175.0_f64 * js_sin(a1r + fr)))
        + (127.0_f64 * js_sin(lpr - mpr)))
        - (115.0_f64 * js_sin(lpr + mpr));
    let _d3 = nutation_obliquity(t);
    let dpsi: f64 = _d3.dpsi;
    let eps: f64 = _d3.eps;
    let l: f64 = c_rad() * ((lp + (sl / 1000000.0_f64)) + dpsi);
    let b: f64 = c_rad() * (sb / 1000000.0_f64);
    Rec4 {
        ra: js_atan2(
            (js_sin(l) * js_cos(eps)) - (js_tan(b) * js_sin(eps)),
            js_cos(l),
        ),
        dec: js_asin((js_sin(b) * js_cos(eps)) + ((js_cos(b) * js_sin(eps)) * js_sin(l))),
        dist: (385000.56_f64 + (sr / 1000.0_f64)),
        lon: l,
    }
}

pub fn nutation_obliquity(t: f64) -> Rec5 {
    let om: f64 = c_rad() * (125.04452_f64 - (1934.136261_f64 * t));
    let ls: f64 = c_rad() * (280.4665_f64 + (36000.7698_f64 * t));
    let lm: f64 = c_rad() * (218.3165_f64 + (481267.8813_f64 * t));
    let dpsi: f64 = (((((-17.2_f64) * js_sin(om)) - (1.32_f64 * js_sin(2.0_f64 * ls)))
        - (0.23_f64 * js_sin(2.0_f64 * lm)))
        + (0.21_f64 * js_sin(2.0_f64 * om)))
        / 3600.0_f64;
    let deps: f64 = ((((9.2_f64 * js_cos(om)) + (0.57_f64 * js_cos(2.0_f64 * ls)))
        + (0.1_f64 * js_cos(2.0_f64 * lm)))
        - (0.09_f64 * js_cos(2.0_f64 * om)))
        / 3600.0_f64;
    let eps0: f64 = 23.439291_f64 - (t * (0.0130042_f64 + (t * (1.6e-7_f64 - (t * 5.04e-7_f64)))));
    Rec5 {
        dpsi,
        eps: (c_rad() * (eps0 + deps)),
    }
}

pub fn altitude(h: f64, phi: f64, dec: f64) -> f64 {
    js_asin((js_sin(phi) * js_sin(dec)) + ((js_cos(phi) * js_cos(dec)) * js_cos(h)))
}

pub fn azimuth(h: f64, phi: f64, dec: f64) -> f64 {
    ((js_atan2(
        js_sin(h),
        (js_cos(h) * js_sin(phi)) - (js_tan(dec) * js_cos(phi)),
    ) / c_rad())
        + 540.0_f64)
        % 360.0_f64
}

pub fn astro_refraction(mut h: f64) -> f64 {
    if h < 0.0_f64 {
        h = 0.0_f64;
    }
    0.0002967_f64 / js_tan(h + (0.00312536_f64 / (h + 0.08901179_f64)))
}

pub fn hours_later(date: JsDate, h: f64) -> JsDate {
    JsDate::new(date.0 + ((h * c_day_ms()) / 24.0_f64))
}

pub fn refine_moon_cross(mut t_ms: f64, lat: f64, lng: f64) -> f64 {
    {
        let mut i: f64 = 0.0_f64;
        while i < 2.0_f64 {
            {
                let h: f64 = moon_height(JsDate::new(t_ms), lat, lng);
                let dh: f64 = (moon_height(JsDate::new(t_ms + 30000.0_f64), lat, lng)
                    - moon_height(JsDate::new(t_ms - 30000.0_f64), lat, lng))
                    / 60000.0_f64;
                t_ms -= h / dh;
            }
            i += 1.0;
        }
    }
    t_ms
}

pub fn moon_transit(t0: f64, lw: f64, h0: f64) -> Option<f64> {
    let rate: f64 = ((2.0_f64 * c_pi()) * 0.96614_f64) / c_day_ms();
    let a: f64 = h0 - moon_hour_angle_spec2(t0, lw);
    let mut t: f64 = t0 + ((a - ((2.0_f64 * c_pi()) * (a / (2.0_f64 * c_pi())).floor())) / rate);
    {
        let mut i: f64 = 0.0_f64;
        while i < 2.0_f64 {
            t = t - (wrap_pi(moon_hour_angle_spec2(t, lw) - h0) / rate);
            i += 1.0;
        }
    }
    if t < (t0 + c_day_ms()) {
        Some(t)
    } else {
        None
    }
}

pub fn moon_hour_angle(t: JsDate, lw: f64) -> f64 {
    let d: f64 = to_days(t);
    sidereal_time(d, lw) - (moon_coords(to_days_tt(d))).ra
}

pub fn moon_hour_angle_spec2(t: f64, lw: f64) -> f64 {
    let d: f64 = to_days_spec2(t);
    sidereal_time(d, lw) - (moon_coords(to_days_tt(d))).ra
}

const C_J1970: f64 = 2440588.0_f64;

fn c_day_ms() -> f64 {
    ((1000.0_f64 * 60.0_f64) * 60.0_f64) * 24.0_f64
}

const C_J0: f64 = 0.0009_f64;

fn c_pi() -> f64 {
    std::f64::consts::PI
}

fn c_rad() -> f64 {
    c_pi() / 180.0_f64
}

const C_J2000: f64 = 2451545.0_f64;

fn c_moon_lon() -> Vec<f64> {
    vec![
        0.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        6288774.0_f64,
        -20905355.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        1274027.0_f64,
        -3699111.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        658314.0_f64,
        -2955968.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        213618.0_f64,
        -569925.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        -185116.0_f64,
        48888.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -114332.0_f64,
        -3149.0_f64,
        2.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        58793.0_f64,
        246158.0_f64,
        2.0_f64,
        -1.0_f64,
        -1.0_f64,
        0.0_f64,
        57066.0_f64,
        -152138.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        53322.0_f64,
        -170733.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        0.0_f64,
        45758.0_f64,
        -204586.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        0.0_f64,
        -40923.0_f64,
        -129620.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        -34720.0_f64,
        108743.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        -30383.0_f64,
        104755.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -2.0_f64,
        15327.0_f64,
        10321.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        2.0_f64,
        -12528.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        10980.0_f64,
        79661.0_f64,
        4.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        10675.0_f64,
        -34782.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        10034.0_f64,
        -23210.0_f64,
        4.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        8548.0_f64,
        -21636.0_f64,
        2.0_f64,
        1.0_f64,
        -1.0_f64,
        0.0_f64,
        -7888.0_f64,
        24208.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        -6766.0_f64,
        30824.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        -5163.0_f64,
        -8379.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        4987.0_f64,
        -16675.0_f64,
        2.0_f64,
        -1.0_f64,
        1.0_f64,
        0.0_f64,
        4036.0_f64,
        -12831.0_f64,
        2.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        3994.0_f64,
        -10445.0_f64,
        4.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        3861.0_f64,
        -11650.0_f64,
        2.0_f64,
        0.0_f64,
        -3.0_f64,
        0.0_f64,
        3665.0_f64,
        14403.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        0.0_f64,
        -2689.0_f64,
        -7003.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        2.0_f64,
        -2602.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        -2.0_f64,
        0.0_f64,
        2390.0_f64,
        10056.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        -2348.0_f64,
        6322.0_f64,
        2.0_f64,
        -2.0_f64,
        0.0_f64,
        0.0_f64,
        2236.0_f64,
        -9884.0_f64,
        0.0_f64,
        1.0_f64,
        2.0_f64,
        0.0_f64,
        -2120.0_f64,
        5751.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -2069.0_f64,
        0.0_f64,
        2.0_f64,
        -2.0_f64,
        -1.0_f64,
        0.0_f64,
        2048.0_f64,
        -4950.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        -1773.0_f64,
        4130.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -1595.0_f64,
        0.0_f64,
        4.0_f64,
        -1.0_f64,
        -1.0_f64,
        0.0_f64,
        1215.0_f64,
        -3958.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        2.0_f64,
        -1110.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        -892.0_f64,
        3258.0_f64,
        2.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        -810.0_f64,
        2616.0_f64,
        4.0_f64,
        -1.0_f64,
        -2.0_f64,
        0.0_f64,
        759.0_f64,
        -1897.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -713.0_f64,
        -2117.0_f64,
        2.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -700.0_f64,
        2354.0_f64,
        2.0_f64,
        1.0_f64,
        -2.0_f64,
        0.0_f64,
        691.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -2.0_f64,
        596.0_f64,
        0.0_f64,
        4.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        549.0_f64,
        -1423.0_f64,
        0.0_f64,
        0.0_f64,
        4.0_f64,
        0.0_f64,
        537.0_f64,
        -1117.0_f64,
        4.0_f64,
        -1.0_f64,
        0.0_f64,
        0.0_f64,
        520.0_f64,
        -1571.0_f64,
        1.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        -487.0_f64,
        -1739.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        -2.0_f64,
        -399.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -2.0_f64,
        -381.0_f64,
        -4421.0_f64,
        1.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        351.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        -340.0_f64,
        0.0_f64,
        4.0_f64,
        0.0_f64,
        -3.0_f64,
        0.0_f64,
        330.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        2.0_f64,
        0.0_f64,
        327.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        -323.0_f64,
        1165.0_f64,
        1.0_f64,
        1.0_f64,
        -1.0_f64,
        0.0_f64,
        299.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        294.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        -2.0_f64,
        0.0_f64,
        8752.0_f64,
    ]
}

fn c_moon_lat() -> Vec<f64> {
    vec![
        0.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        5128122.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        280602.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        277693.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -1.0_f64,
        173237.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        1.0_f64,
        55413.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        -1.0_f64,
        46271.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        32573.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        1.0_f64,
        17198.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        9266.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        8822.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -1.0_f64,
        8216.0_f64,
        2.0_f64,
        0.0_f64,
        -2.0_f64,
        -1.0_f64,
        4324.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        4200.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        -3359.0_f64,
        2.0_f64,
        -1.0_f64,
        -1.0_f64,
        1.0_f64,
        2463.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        1.0_f64,
        2211.0_f64,
        2.0_f64,
        -1.0_f64,
        -1.0_f64,
        -1.0_f64,
        2065.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        -1.0_f64,
        -1870.0_f64,
        4.0_f64,
        0.0_f64,
        -1.0_f64,
        -1.0_f64,
        1828.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        -1794.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        -1749.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        1.0_f64,
        -1565.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -1491.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        1.0_f64,
        -1475.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        -1.0_f64,
        -1410.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        -1344.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        -1.0_f64,
        -1335.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        1.0_f64,
        1107.0_f64,
        4.0_f64,
        0.0_f64,
        0.0_f64,
        -1.0_f64,
        1021.0_f64,
        4.0_f64,
        0.0_f64,
        -1.0_f64,
        1.0_f64,
        833.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -3.0_f64,
        777.0_f64,
        4.0_f64,
        0.0_f64,
        -2.0_f64,
        1.0_f64,
        671.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -3.0_f64,
        607.0_f64,
        2.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        596.0_f64,
        2.0_f64,
        -1.0_f64,
        1.0_f64,
        -1.0_f64,
        491.0_f64,
        2.0_f64,
        0.0_f64,
        -2.0_f64,
        1.0_f64,
        -451.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        -1.0_f64,
        439.0_f64,
        2.0_f64,
        0.0_f64,
        2.0_f64,
        1.0_f64,
        422.0_f64,
        2.0_f64,
        0.0_f64,
        -3.0_f64,
        -1.0_f64,
        421.0_f64,
        2.0_f64,
        1.0_f64,
        -1.0_f64,
        1.0_f64,
        -366.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        -351.0_f64,
        4.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        331.0_f64,
        2.0_f64,
        -1.0_f64,
        1.0_f64,
        1.0_f64,
        315.0_f64,
        2.0_f64,
        -2.0_f64,
        0.0_f64,
        -1.0_f64,
        302.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        3.0_f64,
        -283.0_f64,
        2.0_f64,
        1.0_f64,
        1.0_f64,
        -1.0_f64,
        -229.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        223.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        223.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        -1.0_f64,
        -220.0_f64,
        2.0_f64,
        1.0_f64,
        -1.0_f64,
        -1.0_f64,
        -220.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        -185.0_f64,
        2.0_f64,
        -1.0_f64,
        -2.0_f64,
        -1.0_f64,
        181.0_f64,
        0.0_f64,
        1.0_f64,
        2.0_f64,
        1.0_f64,
        -177.0_f64,
        4.0_f64,
        0.0_f64,
        -2.0_f64,
        -1.0_f64,
        176.0_f64,
        4.0_f64,
        -1.0_f64,
        -1.0_f64,
        -1.0_f64,
        166.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        -164.0_f64,
        4.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        132.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        -1.0_f64,
        -119.0_f64,
        4.0_f64,
        -1.0_f64,
        0.0_f64,
        -1.0_f64,
        115.0_f64,
        2.0_f64,
        -2.0_f64,
        0.0_f64,
        1.0_f64,
        107.0_f64,
    ]
}

const C_EARTHRADIUS: f64 = 6378.14_f64;

#[allow(dead_code)]
#[derive(Debug, Clone)]
enum J {
    Null,
    B(bool),
    N(f64),
    S(String),
    A(Vec<J>),
    O(Vec<(String, J)>),
}
struct P<'a> {
    b: &'a [u8],
    i: usize,
}
impl<'a> P<'a> {
    fn ws(&mut self) {
        while self.i < self.b.len() && (self.b[self.i] == b' ') {
            self.i += 1;
        }
    }
    fn val(&mut self) -> J {
        self.ws();
        match self.b[self.i] {
            b'n' => {
                self.i += 4;
                J::Null
            }
            b't' => {
                self.i += 4;
                J::B(true)
            }
            b'f' => {
                self.i += 5;
                J::B(false)
            }
            b'"' => {
                self.i += 1;
                let st = self.i;
                while self.b[self.i] != b'"' {
                    self.i += 1;
                }
                let s = std::str::from_utf8(&self.b[st..self.i])
                    .unwrap()
                    .to_string();
                self.i += 1;
                J::S(s)
            }
            b'[' => {
                self.i += 1;
                let mut v = vec![];
                loop {
                    self.ws();
                    if self.b[self.i] == b']' {
                        self.i += 1;
                        break;
                    }
                    v.push(self.val());
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::A(v)
            }
            b'{' => {
                self.i += 1;
                let mut v = vec![];
                loop {
                    self.ws();
                    if self.b[self.i] == b'}' {
                        self.i += 1;
                        break;
                    }
                    let k = match self.val() {
                        J::S(s) => s,
                        _ => panic!(),
                    };
                    self.ws();
                    self.i += 1;
                    let x = self.val();
                    v.push((k, x));
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::O(v)
            }
            _ => {
                let st = self.i;
                while self.i < self.b.len()
                    && (self.b[self.i] == b'-' || self.b[self.i].is_ascii_digit())
                {
                    self.i += 1;
                }
                J::N(
                    std::str::from_utf8(&self.b[st..self.i])
                        .unwrap()
                        .parse()
                        .unwrap(),
                )
            }
        }
    }
}
#[allow(dead_code)]
fn dec_jsdate(j: &J) -> JsDate {
    match j {
        J::S(s) => JsDate(if s == "NaN" {
            f64::NAN
        } else {
            f64::from_bits(u64::from_str_radix(s, 16).unwrap())
        }),
        _ => panic!("date"),
    }
}
#[allow(dead_code)]
fn dec_f64(j: &J) -> f64 {
    match j {
        J::S(s) => {
            if s == "NaN" {
                f64::NAN
            } else {
                f64::from_bits(u64::from_str_radix(s, 16).unwrap())
            }
        }
        _ => panic!("num"),
    }
}
#[allow(dead_code)]
fn dec_option_f64(j: &J) -> Option<f64> {
    match j {
        J::Null => None,
        _ => Some(dec_f64(j)),
    }
}
#[allow(dead_code)]
fn enc_jsdate(x: &JsDate) -> String {
    if x.0.is_nan() {
        "\"NaN\"".to_string()
    } else {
        format!("\"{:016x}\"", x.0.to_bits())
    }
}
#[allow(dead_code)]
fn enc_option_jsdate(x: &Option<JsDate>) -> String {
    match x {
        None => "null".to_string(),
        Some(v) => enc_jsdate(v),
    }
}
#[allow(dead_code)]
fn enc_bool(x: &bool) -> String {
    x.to_string()
}
#[allow(dead_code)]
fn enc_option_bool(x: &Option<bool>) -> String {
    match x {
        None => "null".to_string(),
        Some(v) => enc_bool(v),
    }
}
#[allow(dead_code)]
fn enc_rec1(x: &Rec1) -> String {
    let mut parts: Vec<String> = vec![];
    if let Some(v) = &x.rise {
        parts.push(format!("{}:{}", "\"rise\"", enc_jsdate(v)));
    }
    if let Some(v) = &x.set {
        parts.push(format!("{}:{}", "\"set\"", enc_jsdate(v)));
    }
    if let Some(v) = &x.transit {
        parts.push(format!("{}:{}", "\"transit\"", enc_jsdate(v)));
    }
    if let Some(v) = &x.lower_transit {
        parts.push(format!("{}:{}", "\"lowerTransit\"", enc_jsdate(v)));
    }
    if let Some(v) = &x.always_up {
        parts.push(format!("{}:{}", "\"alwaysUp\"", enc_bool(v)));
    }
    if let Some(v) = &x.always_down {
        parts.push(format!("{}:{}", "\"alwaysDown\"", enc_bool(v)));
    }
    format!("{{{}}}", parts.join(","))
}
#[allow(dead_code)]
fn enc_s(x: &S) -> String {
    format!(
        "[{}]",
        x.iter()
            .map(|u| u.to_string())
            .collect::<Vec<_>>()
            .join(",")
    )
}
fn main() {
    use std::io::BufRead;
    let stdin = std::io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let mut p = P {
            b: line.as_bytes(),
            i: 0,
        };
        let _args = match p.val() {
            J::A(a) => a,
            _ => panic!(),
        };
        let a0 = dec_jsdate(&_args[0]);
        let a1 = dec_f64(&_args[1]);
        let a2 = dec_f64(&_args[2]);
        let a3 = dec_option_f64(&_args[3]);
        let v = get_moon_times(a0, a1, a2, a3);
        println!("V {}", enc_rec1(&v));
    }
}
