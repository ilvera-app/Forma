#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn diff_common_overlap_(text1: &[u16], text2: &[u16]) -> f64 {
    let mut text1: S = text1.to_vec();
    let mut text2: S = text2.to_vec();
    let mut pattern: S;
    let mut found: f64;
    let text1_length: f64 = s_len(&text1);
    let text2_length: f64 = s_len(&text2);
    if (text1_length == 0.0_f64) || (text2_length == 0.0_f64) {
        {
            return 0.0_f64;
        }
    }
    if text1_length > text2_length {
        {
            text1 = s_substring(&text1, text1_length - text2_length, None);
        }
    } else {
        if text1_length < text2_length {
            {
                text2 = s_substring(&text2, 0.0_f64, Some(text1_length));
            }
        }
    }
    let text_length: f64 = js_min(text1_length, text2_length);
    if text1.clone() == text2.clone() {
        {
            return text_length;
        }
    }
    let mut best: f64 = 0.0_f64;
    let mut length: f64 = 1.0_f64;
    loop {
        {
            pattern = s_substring(&text1, text_length - length, None);
            found = s_index_of(&text2, &pattern);
            if found == (-1.0_f64) {
                {
                    return best;
                }
            }
            length += found;
            if (found == 0.0_f64)
                || (s_substring(&text1, text_length - length, None)
                    == s_substring(&text2, 0.0_f64, Some(length)))
            {
                {
                    best = length;
                    length += 1.0;
                }
            }
        }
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
        let v = diff_common_overlap_(&a0, &a1);
        println!("V {}", enc_f64(&v));
    }
}
