#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn is_type_valid(type_: &[u16], start: Option<f64>, end: Option<f64>) -> bool {
    let start: f64 = start.unwrap_or(0.0_f64);
    let end: f64 = end.unwrap_or_else(|| s_len(type_));
    let mut has_slash: bool = false;
    {
        let mut index: f64 = start;
        while index < end {
            {
                let code: f64 = s_code_at(type_, index);
                if code == 47.0_f64 {
                    {
                        if (has_slash || (index == start)) || (index >= (end - 1.0_f64)) {
                            return false;
                        }
                        has_slash = true;
                    }
                } else {
                    if !(is_token_code(code)) {
                        {
                            return false;
                        }
                    }
                }
            }
            index += 1.0;
        }
    }
    has_slash
}

pub fn is_token_code(code: f64) -> bool {
    js_band(
        v_index(&c_char_map(), code).unwrap_or(f64::NAN),
        C_TOKEN_FLAG,
    ) != 0.0_f64
}

fn c_char_map() -> Vec<f64> {
    vec![
        0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 2.0_f64,
        0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64,
        0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64,
        0.0_f64, 0.0_f64, 2.0_f64, 16.0_f64, 0.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64,
        16.0_f64, 0.0_f64, 0.0_f64, 16.0_f64, 16.0_f64, 8.0_f64, 16.0_f64, 16.0_f64, 0.0_f64,
        16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64,
        16.0_f64, 0.0_f64, 4.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 17.0_f64,
        17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64,
        17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64,
        17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 0.0_f64, 0.0_f64,
        0.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64,
        16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64,
        16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64,
        16.0_f64, 16.0_f64, 16.0_f64, 0.0_f64, 16.0_f64, 0.0_f64, 16.0_f64, 0.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
        1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64,
    ]
}

const C_TOKEN_FLAG: f64 = 16.0_f64;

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
fn enc_bool(x: &bool) -> String {
    x.to_string()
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
        let a1 = dec_option_f64(&_args[1]);
        let a2 = dec_option_f64(&_args[2]);
        let v = is_type_valid(&a0, a1, a2);
        println!("V {}", enc_bool(&v));
    }
}
