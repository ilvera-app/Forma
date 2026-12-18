#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


type Tup1 = (f64, S);

pub fn make_edit_splice(
    before: &[u16],
    old_middle: &[u16],
    new_middle: &[u16],
    after: &[u16],
) -> Result<Option<Vec<Option<Tup1>>>, JsErr> {
    if ends_with_pair_start(before) || starts_with_pair_end(after) {
        {
            return Ok(None);
        }
    }
    Ok(Some(remove_empty_tuples(&[
        (C_DIFF_EQUAL, before.to_vec()),
        (C_DIFF_DELETE, old_middle.to_vec()),
        (C_DIFF_INSERT, new_middle.to_vec()),
        (C_DIFF_EQUAL, after.to_vec()),
    ])?))
}

pub fn ends_with_pair_start(str: &[u16]) -> bool {
    is_surrogate_pair_start(s_code_at(str, s_len(str) - 1.0_f64))
}

pub fn is_surrogate_pair_start(char_code: f64) -> bool {
    (55296.0_f64..=56319.0_f64).contains(&char_code)
}

pub fn starts_with_pair_end(str: &[u16]) -> bool {
    is_surrogate_pair_end(s_code_at(str, 0.0_f64))
}

pub fn is_surrogate_pair_end(char_code: f64) -> bool {
    (56320.0_f64..=57343.0_f64).contains(&char_code)
}

pub fn remove_empty_tuples(tuples: &[Tup1]) -> Result<Vec<Option<Tup1>>, JsErr> {
    let mut i: f64;
    let mut ret: Vec<Option<Tup1>> = vec![];
    {
        i = 0.0_f64;
        while i < ((tuples).len() as f64) {
            {
                if s_len(&(req(v_index(tuples, i), "1")?).1.clone()) > 0.0_f64 {
                    {
                        ret.push(v_index(tuples, i));
                    }
                }
            }
            i += 1.0;
        }
    }
    Ok(ret.clone())
}

const C_DIFF_EQUAL: f64 = 0.0_f64;

const C_DIFF_DELETE: f64 = -1.0_f64;

const C_DIFF_INSERT: f64 = 1.0_f64;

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
#[allow(dead_code)]
fn enc_tup1(x: &Tup1) -> String {
    format!("[{}]", [enc_f64(&x.0), enc_s(&x.1)].join(","))
}
#[allow(dead_code)]
fn enc_option_tup1(x: &Option<Tup1>) -> String {
    match x {
        None => "null".to_string(),
        Some(v) => enc_tup1(v),
    }
}
#[allow(dead_code)]
fn enc_vec_option_tup1(x: &[Option<Tup1>]) -> String {
    format!(
        "[{}]",
        x.iter().map(enc_option_tup1).collect::<Vec<_>>().join(",")
    )
}
#[allow(dead_code)]
fn enc_option_vec_option_tup1(x: &Option<Vec<Option<Tup1>>>) -> String {
    match x {
        None => "null".to_string(),
        Some(v) => enc_vec_option_tup1(v),
    }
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
        let a2 = dec_s(&_args[2]);
        let a3 = dec_s(&_args[3]);
        match make_edit_splice(&a0, &a1, &a2, &a3) {
            Ok(v) => println!("V {}", enc_option_vec_option_tup1(&v)),
            Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)),
        }
    }
}
