#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn validate_input(ps: &[f64]) -> Vec<S> {
    {
        let f = |mut errors: Vec<S>, p: f64| -> Vec<S> {
            if (p).is_finite() {
                {
                    errors.push(nan_error(p));
                }
            } else {
                if p < 0.0_f64 {
                    {
                        errors.push(less_than_zero_error(p));
                    }
                } else {
                    if p > 100.0_f64 {
                        {
                            errors.push(greater_than_hundred_error(p));
                        }
                    }
                }
            }
            errors.clone()
        };
        let mut acc: Vec<S> = vec![];
        for x in (ps).iter().cloned() {
            acc = f(acc, x);
        }
        acc
    }
}

pub fn nan_error(p: f64) -> S {
    s_cat(
        &s_cat(
            &s_cat(
                &s_cat(
                    &vec![
                        69u16, 120u16, 112u16, 101u16, 99u16, 116u16, 32u16, 112u16, 101u16,
                        114u16, 99u16, 101u16, 110u16, 116u16, 105u16, 108u16, 101u16, 32u16,
                        116u16, 111u16, 32u16, 98u16, 101u16, 32u16, 97u16, 32u16, 110u16, 117u16,
                        109u16, 98u16, 101u16, 114u16, 32u16, 98u16, 117u16, 116u16, 32u16, 103u16,
                        105u16, 118u16, 101u16, 110u16, 32u16, 34u16,
                    ],
                    &js_num_to_str(p),
                ),
                &vec![
                    34u16, 32u16, 97u16, 110u16, 100u16, 32u16, 105u16, 116u16, 115u16, 32u16,
                    116u16, 121u16, 112u16, 101u16, 32u16, 105u16, 115u16, 32u16, 34u16,
                ],
            ),
            &s_lit("number"),
        ),
        &[34u16, 46u16],
    )
}

pub fn less_than_zero_error(p: f64) -> S {
    s_cat(
        &s_cat(
            &s_cat(
                &s_cat(
                    &vec![
                        69u16, 120u16, 112u16, 101u16, 99u16, 116u16, 32u16, 112u16, 101u16,
                        114u16, 99u16, 101u16, 110u16, 116u16, 105u16, 108u16, 101u16, 32u16,
                        116u16, 111u16, 32u16, 98u16, 101u16, 32u16, 62u16, 61u16, 32u16, 48u16,
                        32u16, 98u16, 117u16, 116u16, 32u16, 103u16, 105u16, 118u16, 101u16,
                        110u16, 32u16, 34u16,
                    ],
                    &js_num_to_str(p),
                ),
                &vec![
                    34u16, 32u16, 97u16, 110u16, 100u16, 32u16, 105u16, 116u16, 115u16, 32u16,
                    116u16, 121u16, 112u16, 101u16, 32u16, 105u16, 115u16, 32u16, 34u16,
                ],
            ),
            &s_lit("number"),
        ),
        &[34u16, 46u16],
    )
}

pub fn greater_than_hundred_error(p: f64) -> S {
    s_cat(
        &s_cat(
            &s_cat(
                &s_cat(
                    &vec![
                        69u16, 120u16, 112u16, 101u16, 99u16, 116u16, 32u16, 112u16, 101u16,
                        114u16, 99u16, 101u16, 110u16, 116u16, 105u16, 108u16, 101u16, 32u16,
                        116u16, 111u16, 32u16, 98u16, 101u16, 32u16, 60u16, 61u16, 32u16, 49u16,
                        48u16, 48u16, 32u16, 98u16, 117u16, 116u16, 32u16, 103u16, 105u16, 118u16,
                        101u16, 110u16, 32u16, 34u16,
                    ],
                    &js_num_to_str(p),
                ),
                &vec![
                    34u16, 32u16, 97u16, 110u16, 100u16, 32u16, 105u16, 116u16, 115u16, 32u16,
                    116u16, 121u16, 112u16, 101u16, 32u16, 105u16, 115u16, 32u16, 34u16,
                ],
            ),
            &s_lit("number"),
        ),
        &[34u16, 46u16],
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
fn dec_vec_f64(j: &J) -> Vec<f64> {
    match j {
        J::A(a) => a.iter().map(dec_f64).collect(),
        _ => panic!("vec"),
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
#[allow(dead_code)]
fn enc_vec_s(x: &[S]) -> String {
    format!("[{}]", x.iter().map(enc_s).collect::<Vec<_>>().join(","))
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
        let a0 = dec_vec_f64(&_args[0]);
        let v = validate_input(&a0);
        println!("V {}", enc_vec_s(&v));
    }
}
