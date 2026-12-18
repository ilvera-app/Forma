#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn expand_ansi_cescape(m: &[u16], escape: &[u16]) -> S {
    let ctrl: S;
    let cp: f64;
    let kind: S = s_char_at(escape, 0.0_f64);
    if kind.clone() == s_lit("c") {
        {
            ctrl = s_char_at(escape, 1.0_f64);
            return if ctrl.clone() == s_lit("?") {
                vec![127u16]
            } else {
                s_from_code(js_band(s_code_at(&ctrl, 0.0_f64), 31.0_f64))
            };
        }
    }
    if ((kind.clone() == s_lit("x")) || (kind.clone() == s_lit("u")))
        || (kind.clone() == s_lit("U"))
    {
        {
            cp = js_parse_int(&s_slice(escape, 1.0_f64, None), 16.0_f64);
            if cp > 1114111.0_f64 {
                {
                    return m.to_vec();
                }
            }
            return if cp >= 65535.0_f64 {
                s_cat(
                    &s_from_code(55232.0_f64 + js_shr(cp, 10.0_f64)),
                    &s_from_code(56320.0_f64 + js_band(cp, 1023.0_f64)),
                )
            } else {
                s_from_code(cp)
            };
        }
    }
    if (kind.clone() >= s_lit("0")) && (kind.clone() <= s_lit("7")) {
        {
            return s_from_code(js_band(js_parse_int(escape, 8.0_f64), 255.0_f64));
        }
    }
    let letter: f64 = s_index_of(&c_ansi_c_letters(), escape);
    if letter < 0.0_f64 {
        escape.to_vec()
    } else {
        s_char_at(&c_ansi_c_chars(), letter)
    }
}

fn c_ansi_c_letters() -> S {
    s_lit("abeEfnrtv")
}

fn c_ansi_c_chars() -> S {
    vec![7u16, 8u16, 27u16, 27u16, 12u16, 10u16, 13u16, 9u16, 11u16]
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
        let v = expand_ansi_cescape(&a0, &a1);
        println!("V {}", enc_s(&v));
    }
}
