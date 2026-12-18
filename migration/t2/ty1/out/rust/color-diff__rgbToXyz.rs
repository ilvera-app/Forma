#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub r: f64,
    pub g: f64,
    pub b: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub x: f64,
    pub y: f64,
    pub z: f64,
}

pub fn rgb_to_xyz(c: &Rec1) -> Rec2 {
    let mut r: f64 = c.r / 255.0_f64;
    let mut g: f64 = c.g / 255.0_f64;
    let mut b: f64 = c.b / 255.0_f64;
    if r > 0.04045_f64 {
    r = js_pow((r + 0.055_f64) / 1.055_f64, 2.4_f64);
    } else {
    r = (r / 12.92_f64);
    }
    if g > 0.04045_f64 {
    g = js_pow((g + 0.055_f64) / 1.055_f64, 2.4_f64);
    } else {
    g = (g / 12.92_f64);
    }
    if b > 0.04045_f64 {
    b = js_pow((b + 0.055_f64) / 1.055_f64, 2.4_f64);
    } else {
    b = (b / 12.92_f64);
    }
    r = (r * 100.0_f64);
    g = (g * 100.0_f64);
    b = (b * 100.0_f64);
    let x: f64 = ((r * 0.4124_f64) + (g * 0.3576_f64)) + (b * 0.1805_f64);
    let y: f64 = ((r * 0.2126_f64) + (g * 0.7152_f64)) + (b * 0.0722_f64);
    let z: f64 = ((r * 0.0193_f64) + (g * 0.1192_f64)) + (b * 0.9505_f64);
    Rec2 { x: x, y: y, z: z }
}

#[allow(dead_code)] #[derive(Debug, Clone)] enum J { Null, B(bool), N(f64), S(String), A(Vec<J>), O(Vec<(String, J)>) }
struct P<'a> { b: &'a [u8], i: usize }
impl<'a> P<'a> {
  fn ws(&mut self) { while self.i < self.b.len() && (self.b[self.i] == b' ') { self.i += 1; } }
  fn val(&mut self) -> J { self.ws(); match self.b[self.i] {
    b'n' => { self.i += 4; J::Null } b't' => { self.i += 4; J::B(true) } b'f' => { self.i += 5; J::B(false) }
    b'"' => { self.i += 1; let st = self.i; while self.b[self.i] != b'"' { self.i += 1; } let s = std::str::from_utf8(&self.b[st..self.i]).unwrap().to_string(); self.i += 1; J::S(s) }
    b'[' => { self.i += 1; let mut v = vec![]; loop { self.ws(); if self.b[self.i] == b']' { self.i += 1; break; } v.push(self.val()); self.ws(); if self.b[self.i] == b',' { self.i += 1; } } J::A(v) }
    b'{' => { self.i += 1; let mut v = vec![]; loop { self.ws(); if self.b[self.i] == b'}' { self.i += 1; break; } let k = match self.val() { J::S(s) => s, _ => panic!() }; self.ws(); self.i += 1; let x = self.val(); v.push((k, x)); self.ws(); if self.b[self.i] == b',' { self.i += 1; } } J::O(v) }
    _ => { let st = self.i; while self.i < self.b.len() && (self.b[self.i] == b'-' || self.b[self.i].is_ascii_digit()) { self.i += 1; } J::N(std::str::from_utf8(&self.b[st..self.i]).unwrap().parse().unwrap()) } } }
}
#[allow(dead_code)] fn dec_f64(j: &J) -> f64 { match j { J::S(s) => if s == "NaN" { f64::NAN } else { f64::from_bits(u64::from_str_radix(s, 16).unwrap()) }, _ => panic!("num") } }
#[allow(dead_code)] fn dec_Rec1(j: &J) -> Rec1 { match j { J::O(o) => Rec1 { r: match o.iter().find(|(n, _)| n == "R") { Some((_, x)) => dec_f64(x), None => panic!("missing field") }, g: match o.iter().find(|(n, _)| n == "G") { Some((_, x)) => dec_f64(x), None => panic!("missing field") }, b: match o.iter().find(|(n, _)| n == "B") { Some((_, x)) => dec_f64(x), None => panic!("missing field") } }, _ => panic!("rec") } }
#[allow(dead_code)] fn enc_f64(x: &f64) -> String { if x.is_nan() { "\"NaN\"".to_string() } else { format!("\"{:016x}\"", x.to_bits()) } }
#[allow(dead_code)] fn enc_Rec2(x: &Rec2) -> String { let mut parts: Vec<String> = vec![]; parts.push(format!("{}:{}", "\"X\"", enc_f64(&x.x))); parts.push(format!("{}:{}", "\"Y\"", enc_f64(&x.y))); parts.push(format!("{}:{}", "\"Z\"", enc_f64(&x.z))); format!("{{{}}}", parts.join(",")) }
#[allow(dead_code)] fn enc_S(x: &S) -> String { format!("[{}]", x.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(",")) }
fn main() { use std::io::BufRead; let stdin = std::io::stdin(); for line in stdin.lock().lines() { let line = line.unwrap(); let mut p = P { b: line.as_bytes(), i: 0 }; let _args = match p.val() { J::A(a) => a, _ => panic!() }; let a0 = dec_Rec1(&_args[0]); let v = rgb_to_xyz(&a0); println!("V {}", enc_Rec2(&v)); } }
