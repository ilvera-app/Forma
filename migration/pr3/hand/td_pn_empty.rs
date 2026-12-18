#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn parse_num(s_: &[u16]) -> Option<f64> {
    if ((s_.to_vec() == s_lit("")) || false) || false {
        {
            return Some(0.0_f64);
        }
    }
    Some(pr3_parse_float(&pr3_replace_lit(
        s_,
        &s_lit(","),
        &s_lit("."),
    )))
}

pub fn pr3_replace_lit(s: &[u16], pat: &[u16], rep: &[u16]) -> S {
    let i = s_index_of(s, pat);
    if i < 0.0 {
        return s.to_vec();
    }
    let k = i as usize;
    let mut o = s[..k].to_vec();
    o.extend_from_slice(rep);
    o.extend_from_slice(&s[k + pat.len()..]);
    o
}

pub fn pr3_parse_float(s: &[u16]) -> f64 {
    let mut i = 0;
    while i < s.len() && is_ws(s[i]) {
        i += 1;
    }
    let mut neg = false;
    if i < s.len() && (s[i] == 43 || s[i] == 45) {
        neg = s[i] == 45;
        i += 1;
    }
    let inf: Vec<u16> = "Infinity".encode_utf16().collect();
    if s.len() >= i + 8 && s[i..i + 8] == inf[..] {
        return if neg {
            f64::NEG_INFINITY
        } else {
            f64::INFINITY
        };
    }
    let dig = |c: u16| (48..=57).contains(&c);
    let st = i;
    while i < s.len() && dig(s[i]) {
        i += 1;
    }
    let int_part = &s[st..i];
    let mut frac: &[u16] = &[];
    if i < s.len() && s[i] == 46 {
        let f0 = i + 1;
        let mut j = f0;
        while j < s.len() && dig(s[j]) {
            j += 1;
        }
        if !int_part.is_empty() || j > f0 {
            frac = &s[f0..j];
            i = j;
        }
    }
    if int_part.is_empty() && frac.is_empty() {
        return f64::NAN;
    }
    let mut exp: &[u16] = &[];
    let mut eneg = false;
    if i < s.len() && (s[i] == 101 || s[i] == 69) {
        let mut j = i + 1;
        let mut en = false;
        if j < s.len() && (s[j] == 43 || s[j] == 45) {
            en = s[j] == 45;
            j += 1;
        }
        let e0 = j;
        while j < s.len() && dig(s[j]) {
            j += 1;
        }
        if j > e0 {
            exp = &s[e0..j];
            eneg = en;
        }
    }
    let txt = |u: &[u16]| -> String { u.iter().map(|&c| c as u8 as char).collect() };
    let mut t = String::new();
    let ip = if int_part.is_empty() {
        "0".to_string()
    } else {
        txt(int_part)
    };
    let fp = if frac.is_empty() {
        "0".to_string()
    } else {
        txt(frac)
    };
    t.push_str(&ip);
    t.push('.');
    t.push_str(&fp);
    if !exp.is_empty() {
        t.push('e');
        if eneg {
            t.push('-');
        }
        t.push_str(&txt(exp));
    }
    let v: f64 = t.parse().unwrap_or(f64::NAN);
    if neg {
        -v
    } else {
        v
    }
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
fn dec_s(j: &J) -> S {
    match j {
        J::A(a) => a
            .iter()
            .map(|x| match x {
                J::N(n) => *n as u16,
                _ => panic!(),
            })
            .collect(),
        _ => panic!("str"),
    }
}
#[allow(dead_code)]
fn enc_f64(x: &f64) -> String {
    if x.is_nan() {
        "\"NaN\"".to_string()
    } else {
        format!("\"{:016x}\"", x.to_bits())
    }
}
#[allow(dead_code)]
fn enc_option_f64(x: &Option<f64>) -> String {
    match x {
        None => "null".to_string(),
        Some(v) => enc_f64(v),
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
        let a0 = dec_s(&_args[0]);
        let v = parse_num(&a0);
        println!("V {}", enc_option_f64(&v));
    }
}
