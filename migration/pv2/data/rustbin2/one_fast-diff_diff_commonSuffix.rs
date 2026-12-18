#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn diff_common_suffix(text1: &[u16], text2: &[u16]) -> f64 {
    if ((text1.to_vec()).is_empty() || (text2.to_vec()).is_empty())
        || (s_slice(text1, -1.0_f64, None) != s_slice(text2, -1.0_f64, None))
    {
        {
            return 0.0_f64;
        }
    }
    let mut pointermin: f64 = 0.0_f64;
    let mut pointermax: f64 = js_min(s_len(text1), s_len(text2));
    let mut pointermid: f64 = pointermax;
    let mut pointerend: f64 = 0.0_f64;
    while pointermin < pointermid {
        {
            if s_substring(
                text1,
                s_len(text1) - pointermid,
                Some(s_len(text1) - pointerend),
            ) == s_substring(
                text2,
                s_len(text2) - pointermid,
                Some(s_len(text2) - pointerend),
            ) {
                {
                    pointermin = pointermid;
                    pointerend = pointermin;
                }
            } else {
                {
                    pointermax = pointermid;
                }
            }
            pointermid = (((pointermax - pointermin) / 2.0_f64) + pointermin).floor();
        }
    }
    if is_surrogate_pair_end(s_code_at(text1, s_len(text1) - pointermid)) {
        {
            pointermid -= 1.0;
        }
    }
    pointermid
}

pub fn is_surrogate_pair_end(char_code: f64) -> bool {
    (56320.0_f64..=57343.0_f64).contains(&char_code)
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
        let a1 = dec_s(&_args[1]);
        let v = diff_common_suffix(&a0, &a1);
        println!("V {}", enc_f64(&v));
    }
}
