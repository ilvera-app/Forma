#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


type Tup1 = (f64, S);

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
fn dec_tup1(j: &J) -> Tup1 {
    match j {
        J::A(a) => (dec_f64(&a[0]), dec_s(&a[1])),
        _ => panic!("tup"),
    }
}
#[allow(dead_code)]
fn dec_vec_tup1(j: &J) -> Vec<Tup1> {
    match j {
        J::A(a) => a.iter().map(dec_tup1).collect(),
        _ => panic!("vec"),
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
        let a0 = dec_vec_tup1(&_args[0]);
        match remove_empty_tuples(&a0) {
            Ok(v) => println!("V {}", enc_vec_option_tup1(&v)),
            Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)),
        }
    }
}
