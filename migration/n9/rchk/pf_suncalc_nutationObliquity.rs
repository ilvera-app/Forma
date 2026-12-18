#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub dpsi: f64,
    pub eps: f64,
}

pub fn nutation_obliquity(t: f64) -> Rec1 {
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
    Rec1 {
        dpsi,
        eps: (c_rad() * (eps0 + deps)),
    }
}

fn c_rad() -> f64 {
    c_pi() / 180.0_f64
}

fn c_pi() -> f64 {
    std::f64::consts::PI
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
fn enc_f64(x: &f64) -> String {
    if x.is_nan() {
        "\"NaN\"".to_string()
    } else {
        format!("\"{:016x}\"", x.to_bits())
    }
}
#[allow(dead_code)]
fn enc_rec1(x: &Rec1) -> String {
    let mut parts: Vec<String> = vec![];
    parts.push(format!("{}:{}", "\"dpsi\"", enc_f64(&x.dpsi)));
    parts.push(format!("{}:{}", "\"eps\"", enc_f64(&x.eps)));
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
        let a0 = dec_f64(&_args[0]);
        let v = nutation_obliquity(a0);
        println!("V {}", enc_rec1(&v));
    }
}
