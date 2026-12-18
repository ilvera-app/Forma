#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn hexadecimal(code: f64, lowercase: bool) -> S {
    let hexadecimal: S = pr3_num_to_str_radix(code, 16);
    if lowercase {
        return hexadecimal.clone();
    }
    s_to_upper(&hexadecimal)
}

pub fn pr3_num_to_str_radix(value: f64, radix: u32) -> S {
    if value.is_nan() {
        return "NaN".encode_utf16().collect();
    }
    if value.is_infinite() {
        return if value < 0.0 { "-Infinity" } else { "Infinity" }
            .encode_utf16()
            .collect();
    }
    if value == 0.0 {
        return vec![48];
    }
    let chars: Vec<u16> = "0123456789abcdefghijklmnopqrstuvwxyz"
        .encode_utf16()
        .collect();
    let rd = radix as f64;
    let negative = value < 0.0;
    let mut value = value;
    if negative {
        value = -value;
    }
    let mut integer = value.floor();
    let mut fraction = value - integer;
    let next = f64::from_bits(value.to_bits() + 1);
    let mut delta = 0.5 * (next - value);
    let tiny = f64::from_bits(1);
    if tiny > delta {
        delta = tiny;
    }
    let mut frac_digits: Vec<u16> = vec![];
    if fraction >= delta {
        loop {
            fraction *= rd;
            delta *= rd;
            let digit = fraction as u32;
            frac_digits.push(chars[digit as usize]);
            fraction -= digit as f64;
            if (fraction > 0.5 || (fraction == 0.5 && (digit & 1) == 1)) && fraction + delta > 1.0 {
                loop {
                    match frac_digits.pop() {
                        None => {
                            integer += 1.0;
                            break;
                        }
                        Some(c) => {
                            let d = if c > 57 {
                                (c - 97 + 10) as u32
                            } else {
                                (c - 48) as u32
                            };
                            if d + 1 < radix {
                                frac_digits.push(chars[(d + 1) as usize]);
                                break;
                            }
                        }
                    }
                }
                break;
            }
            if fraction < delta {
                break;
            }
        }
    }
    let mut int_digits: Vec<u16> = vec![];
    while ((integer / rd).to_bits() >> 52 & 0x7ff) as i64 - 1075 >= 0 {
        integer /= rd;
        int_digits.push(48);
    }
    loop {
        let remainder = integer % rd;
        int_digits.push(chars[remainder as usize]);
        integer = (integer - remainder) / rd;
        if integer <= 0.0 {
            break;
        }
    }
    let mut out: Vec<u16> = vec![];
    if negative {
        out.push(45);
    }
    out.extend(int_digits.iter().rev());
    if !frac_digits.is_empty() {
        out.push(46);
        out.extend(frac_digits.iter());
    }
    out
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
fn dec_bool(j: &J) -> bool {
    match j {
        J::B(b) => *b,
        _ => panic!("bool"),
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
        let a0 = dec_f64(&_args[0]);
        let a1 = dec_bool(&_args[1]);
        let v = hexadecimal(a0, a1);
        println!("V {}", enc_s(&v));
    }
}
