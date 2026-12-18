#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn to_alignment(value: Option<S>) -> f64 {
    let code: Option<f64> = match value.clone() {
        None => Some(0.0_f64),
        Some(value) => pr5_code_point_at(&value, 0.0_f64),
    };
    if (code == Some(67.0_f64)) || (code == Some(99.0_f64)) {
        99.0_f64
    } else {
        if (code == Some(76.0_f64)) || (code == Some(108.0_f64)) {
            108.0_f64
        } else {
            if (code == Some(82.0_f64)) || (code == Some(114.0_f64)) {
                114.0_f64
            } else {
                0.0_f64
            }
        }
    }
}

pub fn pr5_code_point_at(s: &[u16], pos: f64) -> Option<f64> {
    let p = if pos.is_finite() { 0.0 } else { pos.trunc() };
    if p < 0.0 || p >= s.len() as f64 {
        return None;
    }
    let i = p as usize;
    let first = s[i] as u32;
    if !(0xD800..=0xDBFF).contains(&first) || i + 1 == s.len() {
        return Some(first as f64);
    }
    let second = s[i + 1] as u32;
    if !(0xDC00..=0xDFFF).contains(&second) {
        return Some(first as f64);
    }
    Some(((first - 0xD800) * 0x400 + (second - 0xDC00) + 0x10000) as f64)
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
fn dec_option_s(j: &J) -> Option<S> {
    match j {
        J::Null => None,
        _ => Some(dec_s(j)),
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
        let a0 = dec_option_s(&_args[0]);
        let v = to_alignment(a0);
        println!("V {}", enc_f64(&v));
    }
}
