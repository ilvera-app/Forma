#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


pub fn encode(latitude: f64, longitude: f64, mut number_of_chars: Option<f64>) -> Result<S, JsErr> {
    let mut code: Option<S>;
    {
        if number_of_chars.is_none() {
            {
                number_of_chars = Some(9.0_f64);
            }
        }
    }
    let mut chars: Vec<Option<S>> = vec![];
    let mut bits: f64 = 0.0_f64;
    let mut bits_total: f64 = 0.0_f64;
    let mut hash_value: f64 = 0.0_f64;
    let mut max_lat: f64 = C_MAX_LAT;
    let mut min_lat: f64 = C_MIN_LAT;
    let mut max_lon: f64 = C_MAX_LON;
    let mut min_lon: f64 = C_MIN_LON;
    let mut mid: f64;
    while (chars.len() as f64) < number_of_chars.unwrap_or(f64::NAN) {
        {
            if (bits_total % 2.0_f64) == 0.0_f64 {
                {
                    mid = (max_lon + min_lon) / 2.0_f64;
                    if longitude > mid {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 1.0_f64;
                            min_lon = mid;
                        }
                    } else {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 0.0_f64;
                            max_lon = mid;
                        }
                    }
                }
            } else {
                {
                    mid = (max_lat + min_lat) / 2.0_f64;
                    if latitude > mid {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 1.0_f64;
                            min_lat = mid;
                        }
                    } else {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 0.0_f64;
                            max_lat = mid;
                        }
                    }
                }
            }
            bits += 1.0;
            bits_total += 1.0;
            if bits == 5.0_f64 {
                {
                    code = s_index(&c_base32_codes(), hash_value);
                    chars.push(code.clone());
                    bits = 0.0_f64;
                    hash_value = 0.0_f64;
                }
            }
        }
    }
    Ok(s_join_opt(&chars, &s_lit("")))
}

const C_MAX_LAT: f64 = 90.0_f64;

const C_MIN_LAT: f64 = -90.0_f64;

const C_MAX_LON: f64 = 180.0_f64;

const C_MIN_LON: f64 = -180.0_f64;

fn c_base32_codes() -> S {
    s_lit("0123456789bcdefghjkmnpqrstuvwxyz")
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
fn dec_option_f64(j: &J) -> Option<f64> {
    match j {
        J::Null => None,
        _ => Some(dec_f64(j)),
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
        let a0 = dec_f64(&_args[0]);
        let a1 = dec_f64(&_args[1]);
        let a2 = dec_option_f64(&_args[2]);
        match encode(a0, a1, a2) {
            Ok(v) => println!("V {}", enc_s(&v)),
            Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)),
        }
    }
}
