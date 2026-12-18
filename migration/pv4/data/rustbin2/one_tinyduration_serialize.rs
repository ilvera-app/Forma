#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub years: Option<f64>,
    pub months: Option<f64>,
    pub weeks: Option<f64>,
    pub days: Option<f64>,
    pub hours: Option<f64>,
    pub minutes: Option<f64>,
    pub seconds: Option<f64>,
    pub negative: Option<bool>,
}

pub fn serialize(duration: &Rec1) -> Result<S, JsErr> {
    if (((((!(duration.years.is_some_and(truthy_num))
        && !(duration.months.is_some_and(truthy_num)))
        && !(duration.weeks.is_some_and(truthy_num)))
        && !(duration.days.is_some_and(truthy_num)))
        && !(duration.hours.is_some_and(truthy_num)))
        && !(duration.minutes.is_some_and(truthy_num)))
        && !(duration.seconds.is_some_and(truthy_num))
    {
        {
            return Ok(s_lit("PT0S"));
        }
    }
    Ok({
        let mut out: Vec<S> = Vec::new();
        if duration.negative == Some(true) {
            out.push(s_lit("-"));
        }
        {
            let x: S = s_lit("P");
            if !x.is_empty() {
                out.push(x);
            }
        }
        if let Some(x) = s_(duration.years, &s_lit("Y"))? {
            if !x.is_empty() {
                out.push(x);
            }
        }
        if let Some(x) = s_(duration.months, &s_lit("M"))? {
            if !x.is_empty() {
                out.push(x);
            }
        }
        if let Some(x) = s_(duration.weeks, &s_lit("W"))? {
            if !x.is_empty() {
                out.push(x);
            }
        }
        if let Some(x) = s_(duration.days, &s_lit("D"))? {
            if !x.is_empty() {
                out.push(x);
            }
        }
        if duration.hours.is_some_and(truthy_num)
            || duration.minutes.is_some_and(truthy_num)
            || duration.seconds.is_some_and(truthy_num)
        {
            out.push(s_lit("T"));
        }
        if let Some(x) = s_(duration.hours, &s_lit("H"))? {
            if !x.is_empty() {
                out.push(x);
            }
        }
        if let Some(x) = s_(duration.minutes, &s_lit("M"))? {
            if !x.is_empty() {
                out.push(x);
            }
        }
        if let Some(x) = s_(duration.seconds, &s_lit("S"))? {
            if !x.is_empty() {
                out.push(x);
            }
        }
        s_join(&out, &s_lit(""))
    })
}

pub fn s_(number: Option<f64>, component: &[u16]) -> Result<Option<S>, JsErr> {
    let number: f64 = number.unwrap_or(0.0_f64);
    if !(truthy_num(number)) {
        {
            return Ok(None);
        }
    }
    let mut number_as_string: S = js_num_to_str(number);
    let exponent_index: f64 = s_index_of(&number_as_string, &s_lit("e"));
    if exponent_index > (-1.0_f64) {
        {
            let magnitude: f64 = js_parse_int(
                &s_slice(&number_as_string, exponent_index + 2.0_f64, None),
                10.0_f64,
            );
            number_as_string = pr5_to_fixed(number, (magnitude + exponent_index) - 2.0_f64)?;
        }
    }
    Ok(Some(s_cat(&number_as_string, component)))
}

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

#[allow(dead_code)] #[derive(Debug, Clone)] enum J {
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
fn dec_bool(j: &J) -> bool {
    match j {
        J::B(b) => *b,
        _ => panic!("bool"),
    }
}
#[allow(dead_code)]
fn dec_option_bool(j: &J) -> Option<bool> {
    match j {
        J::Null => None,
        _ => Some(dec_bool(j)),
    }
}
#[allow(dead_code)]
fn dec_rec1(j: &J) -> Rec1 {
    match j {
        J::O(o) => Rec1 {
            years: match o.iter().find(|(n, _)| n == "years") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            months: match o.iter().find(|(n, _)| n == "months") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            weeks: match o.iter().find(|(n, _)| n == "weeks") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            days: match o.iter().find(|(n, _)| n == "days") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            hours: match o.iter().find(|(n, _)| n == "hours") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            minutes: match o.iter().find(|(n, _)| n == "minutes") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            seconds: match o.iter().find(|(n, _)| n == "seconds") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            negative: match o.iter().find(|(n, _)| n == "negative") {
                Some((_, x)) => dec_option_bool(x),
                None => None,
            },
        },
        _ => panic!("rec"),
    }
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
        let a0 = dec_rec1(&_args[0]);
        match serialize(&a0) {
            Ok(v) => println!("V {}", enc_s(&v)),
            Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)),
        }
    }
}
