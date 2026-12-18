#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub x: f64,
    pub y: f64,
    pub z: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub l: f64,
    pub a: f64,
    pub b: f64,
}

pub fn xyz_to_lab(c: &Rec1) -> Rec2 {
    let ref_y: f64 = 100.0_f64;
    let ref_z: f64 = 108.883_f64;
    let ref_x: f64 = 95.047_f64;
    let mut y: f64 = c.y / ref_y;
    let mut z: f64 = c.z / ref_z;
    let mut x: f64 = c.x / ref_x;
    if x > 0.008856_f64 {
        x = js_pow(x, 1.0_f64 / 3.0_f64);
    } else {
        x = (7.787_f64 * x) + (16.0_f64 / 116.0_f64);
    }
    if y > 0.008856_f64 {
        y = js_pow(y, 1.0_f64 / 3.0_f64);
    } else {
        y = (7.787_f64 * y) + (16.0_f64 / 116.0_f64);
    }
    if z > 0.008856_f64 {
        z = js_pow(z, 1.0_f64 / 3.0_f64);
    } else {
        z = (7.787_f64 * z) + (16.0_f64 / 116.0_f64);
    }
    let l: f64 = (116.0_f64 * y) - 16.0_f64;
    let a: f64 = 500.0_f64 * (x - y);
    let b: f64 = 200.0_f64 * (y - z);
    Rec2 { l, a, b }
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
fn dec_rec1(j: &J) -> Rec1 {
    match j {
        J::O(o) => Rec1 {
            x: match o.iter().find(|(n, _)| n == "X") {
                Some((_, x)) => dec_f64(x),
                None => panic!("missing field"),
            },
            y: match o.iter().find(|(n, _)| n == "Y") {
                Some((_, x)) => dec_f64(x),
                None => panic!("missing field"),
            },
            z: match o.iter().find(|(n, _)| n == "Z") {
                Some((_, x)) => dec_f64(x),
                None => panic!("missing field"),
            },
        },
        _ => panic!("rec"),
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
fn enc_rec2(x: &Rec2) -> String {
    let mut parts: Vec<String> = vec![];
    parts.push(format!("{}:{}", "\"L\"", enc_f64(&x.l)));
    parts.push(format!("{}:{}", "\"a\"", enc_f64(&x.a)));
    parts.push(format!("{}:{}", "\"b\"", enc_f64(&x.b)));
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
        let a0 = dec_rec1(&_args[0]);
        let v = xyz_to_lab(&a0);
        println!("V {}", enc_rec2(&v));
    }
}
