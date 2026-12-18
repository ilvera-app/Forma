#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub start: f64,
    pub end: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub type_: S,
    pub ranges: Vec<Rec1>,
}

pub fn format(obj: &Rec2) -> Result<S, JsErr> {
    let _d0 = obj.clone();
    let type_: S = _d0.type_.clone();
    let ranges: Vec<Rec1> = _d0.ranges.clone();
    if (type_.clone()).is_empty()
        || re_test(
            &re_lit(
                &vec![
                    91u16, 94u16, 33u16, 35u16, 36u16, 37u16, 38u16, 39u16, 42u16, 43u16, 92u16,
                    45u16, 46u16, 94u16, 95u16, 96u16, 124u16, 126u16, 48u16, 45u16, 57u16, 65u16,
                    45u16, 90u16, 97u16, 45u16, 122u16, 93u16,
                ],
                "",
            ),
            &type_,
        )
    {
        {
            return Err(JsErr {
                class: "TypeError",
                msg: s_lit("Invalid range type"),
            });
        }
    }
    if !({
        let _ = ranges.clone();
        true
    }) || ((ranges.len() as f64) == 0.0_f64)
    {
        {
            return Err(JsErr {
                class: "TypeError",
                msg: s_lit("At least one range is required"),
            });
        }
    }
    let mut parts: Vec<S> = vec![];
    for range in ranges.iter().cloned() {
        {
            {
                if (((!({
                    let _ = range.clone();
                    true
                }) || !(js_is_safe_int(range.start)))
                    || !(js_is_safe_int(range.end)))
                    || (range.start < 0.0_f64))
                    || (range.end < range.start)
                {
                    {
                        return Err(JsErr {
                            class: "TypeError",
                            msg: s_lit("Invalid range"),
                        });
                    }
                }
                parts.push(s_cat(
                    &s_cat(
                        &s_cat(&s_cat(&s_lit(""), &js_num_to_str(range.start)), &s_lit("-")),
                        &js_num_to_str(range.end),
                    ),
                    &s_lit(""),
                ));
            }
        }
    }
    Ok(s_cat(
        &s_cat(
            &s_cat(&s_cat(&s_lit(""), &type_), &s_lit("=")),
            &s_join(&parts, &s_lit(",")),
        ),
        &s_lit(""),
    ))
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
            start: match o.iter().find(|(n, _)| n == "start") {
                Some((_, x)) => dec_f64(x),
                None => panic!("missing field"),
            },
            end: match o.iter().find(|(n, _)| n == "end") {
                Some((_, x)) => dec_f64(x),
                None => panic!("missing field"),
            },
        },
        _ => panic!("rec"),
    }
}
#[allow(dead_code)]
fn dec_vec_rec1(j: &J) -> Vec<Rec1> {
    match j {
        J::A(a) => a.iter().map(dec_rec1).collect(),
        _ => panic!("vec"),
    }
}
#[allow(dead_code)]
fn dec_rec2(j: &J) -> Rec2 {
    match j {
        J::O(o) => Rec2 {
            type_: match o.iter().find(|(n, _)| n == "type") {
                Some((_, x)) => dec_s(x),
                None => panic!("missing field"),
            },
            ranges: match o.iter().find(|(n, _)| n == "ranges") {
                Some((_, x)) => dec_vec_rec1(x),
                None => panic!("missing field"),
            },
        },
        _ => panic!("rec"),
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
        let a0 = dec_rec2(&_args[0]);
        match format(&a0) {
            Ok(v) => println!("V {}", enc_s(&v)),
            Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)),
        }
    }
}
