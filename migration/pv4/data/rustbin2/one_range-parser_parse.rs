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
    pub code: f64,
    pub type_: S,
    pub ranges: Vec<Rec1>,
}

pub fn parse(size: f64, str: &[u16]) -> Result<Rec2, JsErr> {
    if !(js_is_safe_int(size)) || (size < 0.0_f64) {
        {
            return Err(JsErr {
                class: "TypeError",
                msg: s_cat(
                    &s_cat(&s_lit("Invalid size: "), &js_num_to_str(size)),
                    &s_lit(""),
                ),
            });
        }
    }
    let mut ranges: Vec<Rec1> = vec![];
    let eq_index: f64 = s_index_of(str, &s_lit("="));
    if eq_index == (-1.0_f64) {
        return Ok(Rec2 {
            code: 1.0_f64,
            type_: s_lit(""),
            ranges: ranges.clone(),
        });
    }
    let type_: S = s_to_lower(&s_slice(str, 0.0_f64, Some(eq_index)));
    let len: f64 = s_len(str);
    let mut index: f64 = eq_index + 1.0_f64;
    let mut code: f64 = 0.0_f64;
    let mut has_range: bool = false;
    let mut dash_index: f64 = -1.0_f64;
    loop {
        'c0: {
            {
                let comma_index: f64 = s_index_of_from(str, &s_lit(","), index);
                let end_index: f64 = if comma_index != (-1.0_f64) {
                    comma_index
                } else {
                    len
                };
                let mut start_str_index: f64 = index;
                let mut end_str_index: f64 = end_index;
                while (s_code_at(str, start_str_index) == 32.0_f64)
                    || (s_code_at(str, start_str_index) == 9.0_f64)
                {
                    start_str_index += 1.0;
                }
                while (s_code_at(str, end_str_index - 1.0_f64) == 32.0_f64)
                    || (s_code_at(str, end_str_index - 1.0_f64) == 9.0_f64)
                {
                    end_str_index -= 1.0;
                }
                index = end_index + 1.0_f64;
                if start_str_index >= end_str_index {
                    {
                        break 'c0;
                    }
                }
                has_range = true;
                if dash_index < start_str_index {
                    {
                        dash_index = s_index_of_from(str, &s_lit("-"), start_str_index);
                        if dash_index == (-1.0_f64) {
                            dash_index = len;
                        }
                    }
                }
                if dash_index >= end_str_index {
                    {
                        code = js_bor(code, 1.0_f64);
                        break 'c0;
                    }
                }
                let start: f64;
                let mut end: f64;
                if start_str_index == dash_index {
                    {
                        if end_str_index == (dash_index + 1.0_f64) {
                            {
                                code = js_bor(code, 1.0_f64);
                                break 'c0;
                            }
                        }
                        let suffix_length: f64 =
                            parse_pos(str, dash_index + 1.0_f64, end_str_index);
                        if (size == 0.0_f64) && (suffix_length > 0.0_f64) {
                            break 'c0;
                        }
                        start = js_max(size - suffix_length, 0.0_f64);
                        end = size - 1.0_f64;
                    }
                } else {
                    {
                        start = parse_pos(str, start_str_index, dash_index);
                        if end_str_index == (dash_index + 1.0_f64) {
                            {
                                end = size - 1.0_f64;
                            }
                        } else {
                            {
                                end = parse_pos(str, dash_index + 1.0_f64, end_str_index);
                                if start > end {
                                    {
                                        code = js_bor(code, 1.0_f64);
                                        break 'c0;
                                    }
                                }
                                if end > (size - 1.0_f64) {
                                    end = size - 1.0_f64;
                                }
                            }
                        }
                    }
                }
                if (start).is_nan() || (end).is_nan() {
                    {
                        code = js_bor(code, 1.0_f64);
                        break 'c0;
                    }
                }
                if start > end {
                    {
                        code = js_bor(code, 2.0_f64);
                        break 'c0;
                    }
                }
                ranges.push(Rec1 { start, end });
            }
        }
        if f_not_lt(index, len) {
            break;
        }
    }
    if !(has_range) {
        return Ok(Rec2 {
            code: 1.0_f64,
            type_: type_.clone(),
            ranges: ranges.clone(),
        });
    }
    Ok(Rec2 {
        code,
        type_: type_.clone(),
        ranges: ranges.clone(),
    })
}

pub fn parse_pos(str: &[u16], start: f64, end: f64) -> f64 {
    let mut value: f64 = 0.0_f64;
    {
        let mut i: f64 = start;
        while i < end {
            {
                let code: f64 = s_code_at(str, i);
                if !(48.0_f64..=57.0_f64).contains(&code) {
                    return f64::NAN;
                }
                value = (value * 10.0_f64) + (code - 48.0_f64);
            }
            i += 1.0;
        }
    }
    value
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
fn enc_rec1(x: &Rec1) -> String {
    let mut parts: Vec<String> = vec![];
    parts.push(format!("{}:{}", "\"start\"", enc_f64(&x.start)));
    parts.push(format!("{}:{}", "\"end\"", enc_f64(&x.end)));
    format!("{{{}}}", parts.join(","))
}
#[allow(dead_code)]
fn enc_vec_rec1(x: &[Rec1]) -> String {
    format!("[{}]", x.iter().map(enc_rec1).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)]
fn enc_rec2(x: &Rec2) -> String {
    let mut parts: Vec<String> = vec![];
    parts.push(format!("{}:{}", "\"code\"", enc_f64(&x.code)));
    parts.push(format!("{}:{}", "\"type\"", enc_s(&x.type_)));
    parts.push(format!("{}:{}", "\"ranges\"", enc_vec_rec1(&x.ranges)));
    format!("{{{}}}", parts.join(","))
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
        let a0 = dec_f64(&_args[0]);
        let a1 = dec_s(&_args[1]);
        match parse(a0, &a1) {
            Ok(v) => println!("V {}", enc_rec2(&v)),
            Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)),
        }
    }
}
