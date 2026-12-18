pub fn pr5_to_fixed(x: f64, fd: f64) -> Result<S, JsErr> {
    let f = if fd.is_nan() { 0.0 } else { fd.trunc() };
    if !(0.0..=100.0).contains(&f) {
        return Err(JsErr {
            class: "RangeError",
            msg: s_lit("toFixed() digits argument must be between 0 and 100"),
        });
    }
    if !x.is_finite() {
        return Ok(js_num_to_str(x));
    }
    let f = f as usize;
    let neg = x < 0.0;
    let a = x.abs();
    if a >= 1e21 {
        let mut r = js_num_to_str(a);
        if neg {
            r.insert(0, 45);
        }
        return Ok(r);
    }
    let bits = a.to_bits();
    let be = ((bits >> 52) & 0x7ff) as i64;
    let frac = bits & ((1u64 << 52) - 1);
    let (m, e) = if be == 0 {
        (frac, -1074i64)
    } else {
        (frac | (1u64 << 52), be - 1075)
    };
    // n = the integer nearest to m * 2^e * 10^f, the larger one on a tie (exact, little-endian u32 limbs)
    let mut big: Vec<u32> = vec![m as u32, (m >> 32) as u32];
    for _ in 0..f {
        let mut carry: u64 = 0;
        for d in big.iter_mut() {
            let v = (*d as u64) * 10 + carry;
            *d = v as u32;
            carry = v >> 32;
        }
        if carry > 0 {
            big.push(carry as u32);
        }
    }
    if e >= 0 {
        let sh = e as usize;
        let mut out = vec![0u32; sh / 32];
        let mut carry: u32 = 0;
        for &d in big.iter() {
            if sh.is_multiple_of(32) {
                out.push(d);
            } else {
                out.push((d << (sh % 32)) | carry);
                carry = d >> (32 - sh % 32);
            }
        }
        if carry > 0 {
            out.push(carry);
        }
        big = out;
    } else {
        let k = (-e) as usize;
        let hb = k - 1;
        let half = hb / 32 < big.len() && (big[hb / 32] >> (hb % 32)) & 1 == 1;
        let mut out = Vec::new();
        for i in (k / 32)..big.len() {
            let lo = big[i] as u64;
            let hi = if i + 1 < big.len() {
                big[i + 1] as u64
            } else {
                0
            };
            out.push((((hi << 32) | lo) >> (k % 32)) as u32);
        }
        big = out;
        if half {
            let mut carry = 1u64;
            for d in big.iter_mut() {
                let v = *d as u64 + carry;
                *d = v as u32;
                carry = v >> 32;
                if carry == 0 {
                    break;
                }
            }
            if carry > 0 {
                big.push(carry as u32);
            }
        }
    }
    // decimal digits of n
    let mut digits: Vec<u16> = Vec::new();
    while big.iter().any(|&d| d != 0) {
        let mut rem: u64 = 0;
        for d in big.iter_mut().rev() {
            let v = (rem << 32) | (*d as u64);
            *d = (v / 10) as u32;
            rem = v % 10;
        }
        digits.push(48 + rem as u16);
    }
    if digits.is_empty() {
        digits.push(48);
    }
    digits.reverse();
    let mut m = digits;
    if f != 0 {
        if m.len() <= f {
            let mut z = vec![48u16; f + 1 - m.len()];
            z.extend_from_slice(&m);
            m = z;
        }
        let k = m.len();
        let mut r = m[..k - f].to_vec();
        r.push(46);
        r.extend_from_slice(&m[k - f..]);
        m = r;
    }
    if neg {
        m.insert(0, 45);
    }
    Ok(m)
}