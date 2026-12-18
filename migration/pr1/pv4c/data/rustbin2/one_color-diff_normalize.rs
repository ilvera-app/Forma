#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub r: Option<f64>,
    pub g: Option<f64>,
    pub b: Option<f64>,
    pub a: Option<f64>,
    pub r_c2: Option<f64>,
    pub g_c2: Option<f64>,
    pub b_c2: Option<f64>,
    pub a_c2: Option<f64>,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub r: Option<f64>,
    pub g: Option<f64>,
    pub b: Option<f64>,
    pub a: Option<f64>,
}

pub fn normalize(c: &Rec1) -> Rec2 {
    let r: Option<f64>;
    let g: Option<f64>;
    let b: Option<f64>;
    let a: Option<f64>;
    if c.r.is_some() {
        {
            r = c.r;
            g = c.g;
            b = c.b;
            a = c.a;
        }
    } else {
        {
            r = c.r_c2;
            g = c.g_c2;
            b = c.b_c2;
            a = c.a_c2;
        }
    }
    let mut normalized_c: Rec2 = Rec2 {
        r,
        g,
        b,
        ..Default::default()
    };
    match a {
        None => {}
        Some(a) => {
            normalized_c.a = Some(a);
        }
    }
    normalized_c.clone()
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
fn dec_rec1(j: &J) -> Rec1 {
    match j {
        J::O(o) => Rec1 {
            r: match o.iter().find(|(n, _)| n == "R") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            g: match o.iter().find(|(n, _)| n == "G") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            b: match o.iter().find(|(n, _)| n == "B") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            a: match o.iter().find(|(n, _)| n == "A") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            r_c2: match o.iter().find(|(n, _)| n == "r") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            g_c2: match o.iter().find(|(n, _)| n == "g") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            b_c2: match o.iter().find(|(n, _)| n == "b") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
            },
            a_c2: match o.iter().find(|(n, _)| n == "a") {
                Some((_, x)) => dec_option_f64(x),
                None => None,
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
fn enc_option_f64(x: &Option<f64>) -> String {
    match x {
        None => "null".to_string(),
        Some(v) => enc_f64(v),
    }
}
#[allow(dead_code)]
fn enc_rec2(x: &Rec2) -> String {
    let mut parts: Vec<String> = vec![];
    parts.push(format!(
        "{}:{}",
        "\"R\"",
        match &x.r {
            Some(v) => enc_f64(v),
            None => "null".to_string(),
        }
    ));
    parts.push(format!(
        "{}:{}",
        "\"G\"",
        match &x.g {
            Some(v) => enc_f64(v),
            None => "null".to_string(),
        }
    ));
    parts.push(format!(
        "{}:{}",
        "\"B\"",
        match &x.b {
            Some(v) => enc_f64(v),
            None => "null".to_string(),
        }
    ));
    if let Some(v) = &x.a {
        parts.push(format!("{}:{}", "\"A\"", enc_f64(v)));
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
        let a0 = dec_rec1(&_args[0]);
        let v = normalize(&a0);
        println!("V {}", enc_rec2(&v));
    }
}
