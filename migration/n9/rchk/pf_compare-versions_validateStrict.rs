#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn validate_strict(version: &[u16]) -> bool {
    re_test(
        &re_lit(
            &vec![
                94u16, 40u16, 48u16, 124u16, 91u16, 49u16, 45u16, 57u16, 93u16, 92u16, 100u16,
                42u16, 41u16, 92u16, 46u16, 40u16, 48u16, 124u16, 91u16, 49u16, 45u16, 57u16,
                93u16, 92u16, 100u16, 42u16, 41u16, 92u16, 46u16, 40u16, 48u16, 124u16, 91u16,
                49u16, 45u16, 57u16, 93u16, 92u16, 100u16, 42u16, 41u16, 40u16, 63u16, 58u16,
                45u16, 40u16, 40u16, 63u16, 58u16, 48u16, 124u16, 91u16, 49u16, 45u16, 57u16,
                93u16, 92u16, 100u16, 42u16, 124u16, 92u16, 100u16, 42u16, 91u16, 97u16, 45u16,
                122u16, 65u16, 45u16, 90u16, 45u16, 93u16, 91u16, 48u16, 45u16, 57u16, 97u16,
                45u16, 122u16, 65u16, 45u16, 90u16, 45u16, 93u16, 42u16, 41u16, 40u16, 63u16,
                58u16, 92u16, 46u16, 40u16, 63u16, 58u16, 48u16, 124u16, 91u16, 49u16, 45u16,
                57u16, 93u16, 92u16, 100u16, 42u16, 124u16, 92u16, 100u16, 42u16, 91u16, 97u16,
                45u16, 122u16, 65u16, 45u16, 90u16, 45u16, 93u16, 91u16, 48u16, 45u16, 57u16,
                97u16, 45u16, 122u16, 65u16, 45u16, 90u16, 45u16, 93u16, 42u16, 41u16, 41u16,
                42u16, 41u16, 41u16, 63u16, 40u16, 63u16, 58u16, 92u16, 43u16, 40u16, 91u16, 48u16,
                45u16, 57u16, 97u16, 45u16, 122u16, 65u16, 45u16, 90u16, 45u16, 93u16, 43u16,
                40u16, 63u16, 58u16, 92u16, 46u16, 91u16, 48u16, 45u16, 57u16, 97u16, 45u16,
                122u16, 65u16, 45u16, 90u16, 45u16, 93u16, 43u16, 41u16, 42u16, 41u16, 41u16,
                63u16, 36u16,
            ],
            "",
        ),
        version,
    )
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
        let v = validate_strict(&a0);
        println!("V {}", enc_bool(&v));
    }
}
