#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
#[allow(clippy::all, dead_code, unused)]
mod rt {
pub type S = Vec<u16>;
#[derive(Debug, Clone, PartialEq)]
pub struct JsErr { pub class: &'static str, pub msg: S }
pub fn to_i32(x: f64) -> i32 { if !x.is_finite() { 0 } else { let m = x.trunc().rem_euclid(4294967296.0); (m as u32) as i32 } }
pub fn to_u32(x: f64) -> u32 { if !x.is_finite() { 0 } else { let m = x.trunc().rem_euclid(4294967296.0); m as u32 } }
pub fn js_band(a: f64, b: f64) -> f64 { (to_i32(a) & to_i32(b)) as f64 }
pub fn js_bor(a: f64, b: f64) -> f64 { (to_i32(a) | to_i32(b)) as f64 }
pub fn js_bxor(a: f64, b: f64) -> f64 { (to_i32(a) ^ to_i32(b)) as f64 }
pub fn js_shl(a: f64, b: f64) -> f64 { to_i32(a).wrapping_shl(to_u32(b) & 31) as f64 }
pub fn js_shr(a: f64, b: f64) -> f64 { (to_i32(a) >> (to_u32(b) & 31)) as f64 }
pub fn js_ushr(a: f64, b: f64) -> f64 { (to_u32(a) >> (to_u32(b) & 31)) as f64 }
pub fn js_bnot(a: f64) -> f64 { (!to_i32(a)) as f64 }
pub fn js_imul(a: f64, b: f64) -> f64 { to_i32(a).wrapping_mul(to_i32(b)) as f64 }
pub fn truthy_num(x: f64) -> bool { !(x == 0.0 || x.is_nan()) }
pub fn js_min(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a == 0.0 && b == 0.0 { if a.is_sign_negative() { a } else { b } } else if a < b { a } else { b } }
pub fn js_max(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a == 0.0 && b == 0.0 { if a.is_sign_negative() { b } else { a } } else if a > b { a } else { b } }
pub fn js_round(x: f64) -> f64 { if !x.is_finite() || x == 0.0 { return x; } if x.abs() >= 4503599627370496.0 { return x; } let f = x.floor(); let r = if x - f >= 0.5 { f + 1.0 } else { f }; if r == 0.0 && x < 0.0 { -0.0 } else { r } }
pub fn js_sign(x: f64) -> f64 { if x.is_nan() || x == 0.0 { x } else if x > 0.0 { 1.0 } else { -1.0 } }
pub fn js_is_int(x: f64) -> bool { x.is_finite() && x.trunc() == x }
pub fn js_is_safe_int(x: f64) -> bool { js_is_int(x) && x.abs() <= 9007199254740991.0 }
pub fn to_int_or_inf(x: f64) -> f64 { if x.is_nan() { 0.0 } else if x.is_infinite() { x } else { x.trunc() + 0.0 } }
pub fn rel_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { let v = l + i; if v < 0.0 { 0 } else { v as usize } } else if i > l { len } else { i as usize } }
pub fn clamp_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { 0 } else if i > l { len } else { i as usize } }
pub fn s_len(s: &[u16]) -> f64 { s.len() as f64 }
pub fn s_code_at(s: &[u16], i: f64) -> f64 { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { f64::NAN } else { s[i as usize] as f64 } }
pub fn s_char_at(s: &[u16], i: f64) -> S { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { vec![] } else { vec![s[i as usize]] } }
pub fn s_index(s: &[u16], i: f64) -> Option<S> { if i >= 0.0 && i < s.len() as f64 && i.trunc() == i { Some(vec![s[i as usize]]) } else { None } }
pub fn v_index<T: Clone>(v: &[T], i: f64) -> Option<T> { if i >= 0.0 && i < v.len() as f64 && i.trunc() == i { Some(v[i as usize].clone()) } else { None } }
pub fn s_slice(s: &[u16], a: f64, b: Option<f64>) -> S { let n = s.len(); let from = rel_idx(a, n); let to = match b { Some(b) => rel_idx(b, n), None => n }; if from >= to { vec![] } else { s[from..to].to_vec() } }
pub fn v_slice<T: Clone>(s: &[T], a: f64, b: Option<f64>) -> Vec<T> { let n = s.len(); let from = rel_idx(a, n); let to = match b { Some(b) => rel_idx(b, n), None => n }; if from >= to { vec![] } else { s[from..to].to_vec() } }
pub fn s_substring(s: &[u16], a: f64, b: Option<f64>) -> S { let n = s.len(); let x = clamp_idx(a, n); let y = match b { Some(b) => clamp_idx(b, n), None => n }; let (lo, hi) = if x > y { (y, x) } else { (x, y) }; s[lo..hi].to_vec() }
pub fn s_index_of(s: &[u16], t: &[u16]) -> f64 { if t.len() > s.len() { return -1.0; } for i in 0..=(s.len() - t.len()) { if s[i..i + t.len()] == *t { return i as f64; } } -1.0 }
pub fn s_index_of_from(s: &[u16], t: &[u16], from: f64) -> f64 { let st = clamp_idx(from, s.len()); if t.len() > s.len() { return -1.0; } let mut i = st; while i + t.len() <= s.len() { if s[i..i + t.len()] == *t { return i as f64; } i += 1; } -1.0 }
pub fn s_starts_with(s: &[u16], t: &[u16]) -> bool { s.starts_with(t) }
pub fn s_ends_with(s: &[u16], t: &[u16]) -> bool { s.ends_with(t) }
pub fn s_cat(a: &[u16], b: &[u16]) -> S { let mut r = a.to_vec(); r.extend_from_slice(b); r }
pub fn s_from_code(x: f64) -> S { vec![(to_u32(x) & 0xFFFF) as u16] }
pub fn s_lit(x: &str) -> S { x.encode_utf16().collect() }
pub fn s_repeat(s: &[u16], n: f64) -> Result<S, JsErr> { if n.is_nan() { return Ok(vec![]); } if n < 0.0 || n.is_infinite() { return Err(JsErr { class: "RangeError", msg: s_lit("Invalid count value") }); } let k = n.trunc() as usize; Ok(s.repeat(k)) }
pub fn s_split(s: &[u16], sep: &[u16]) -> Vec<S> { if sep.is_empty() { return s.iter().map(|c| vec![*c]).collect(); } let mut out = vec![]; let mut start = 0; let mut i = 0; while i + sep.len() <= s.len() { if s[i..i + sep.len()] == *sep { out.push(s[start..i].to_vec()); i += sep.len(); start = i; } else { i += 1; } } out.push(s[start..].to_vec()); out }
pub fn s_join(v: &[S], sep: &[u16]) -> S { let mut r = vec![]; for (i, x) in v.iter().enumerate() { if i > 0 { r.extend_from_slice(sep); } r.extend_from_slice(x); } r }
pub fn is_ws(c: u16) -> bool { matches!(c, 9 | 10 | 11 | 12 | 13 | 32 | 0xA0 | 0x1680 | 0x2000..=0x200A | 0x2028 | 0x2029 | 0x202F | 0x205F | 0x3000 | 0xFEFF) }
pub fn s_trim(s: &[u16]) -> S { let mut a = 0; let mut b = s.len(); while a < b && is_ws(s[a]) { a += 1; } while b > a && is_ws(s[b - 1]) { b -= 1; } s[a..b].to_vec() }
pub fn s_trim_end(s: &[u16]) -> S { let mut b = s.len(); while b > 0 && is_ws(s[b - 1]) { b -= 1; } s[..b].to_vec() }
pub fn s_trim_start(s: &[u16]) -> S { let mut a = 0; while a < s.len() && is_ws(s[a]) { a += 1; } s[a..].to_vec() }
pub fn js_num_to_str(x: f64) -> S {
    if x.is_nan() { return s_lit("NaN"); } if x == 0.0 { return s_lit("0"); }
    if x.is_infinite() { return s_lit(if x > 0.0 { "Infinity" } else { "-Infinity" }); }
    let neg = x < 0.0; let e = format!("{:e}", x.abs()); let (m, ex) = e.split_once('e').unwrap();
    let digits: String = m.chars().filter(|c| *c != '.').collect(); let k = digits.len() as i32; let n = ex.parse::<i32>().unwrap() + 1;
    let mut r = String::new(); if neg { r.push('-'); }
    if k <= n && n <= 21 { r.push_str(&digits); for _ in 0..(n - k) { r.push('0'); } }
    else if 0 < n && n <= 21 { r.push_str(&digits[..n as usize]); r.push('.'); r.push_str(&digits[n as usize..]); }
    else if -6 < n && n <= 0 { r.push_str("0."); for _ in 0..(-n) { r.push('0'); } r.push_str(&digits); }
    else { let e1 = n - 1; r.push_str(&digits[..1]); if k > 1 { r.push('.'); r.push_str(&digits[1..]); } r.push('e'); r.push(if e1 < 0 { '-' } else { '+' }); r.push_str(&e1.abs().to_string()); }
    s_lit(&r)
}
pub fn js_parse_int(s: &[u16], radix: f64) -> f64 {
    let t = s_trim_start(s); let mut i = 0; let mut neg = false;
    if i < t.len() && (t[i] == 43 || t[i] == 45) { neg = t[i] == 45; i += 1; }
    let mut r = to_i32(radix); let mut strip = true;
    if r != 0 { if !(2..=36).contains(&r) { return f64::NAN; } if r != 16 { strip = false; } } else { r = 10; }
    if strip && i + 1 < t.len() && t[i] == 48 && (t[i + 1] == 120 || t[i + 1] == 88) { i += 2; r = 16; }
    let st = i; let mut v: Vec<u32> = vec![];
    while i < t.len() { let c = t[i] as u32; let d = if (48..=57).contains(&c) { c - 48 } else if (97..=122).contains(&c) { c - 97 + 10 } else if (65..=90).contains(&c) { c - 65 + 10 } else { 99 }; if d >= r as u32 { break; } v.push(d); i += 1; }
    if i == st { return f64::NAN; }
    let val = if r == 10 { let ds: String = v.iter().map(|d| char::from_digit(*d, 10).unwrap()).collect(); ds.parse::<f64>().unwrap_or(f64::NAN) } else { let mut a = 0.0f64; for d in &v { a = a * (r as f64) + (*d as f64); } a };
    if neg { -val } else { val }
}
pub fn js_is_nan(x: f64) -> bool { x.is_nan() }
pub fn req<T>(x: Option<T>, prop: &str) -> Result<T, JsErr> { x.ok_or_else(|| JsErr { class: "TypeError", msg: s_lit(&format!("Cannot read properties of undefined (reading '{}')", prop)) }) }
pub fn truthy_s(s: &[u16]) -> bool { !s.is_empty() }

}
use rt::*;

pub fn parameter_value(str: &[u16]) -> Result<S, JsErr> {
    let len: f64 = s_len(str);
    if len == 0.0_f64 {
    return Ok(vec![34u16, 34u16]);
    }
    let mut index: f64 = 0.0_f64;
    'l0: while index < len && is_token_code(s_code_at(str, index)) {
    index += 1.0;
    }
    if index == len {
    return Ok(str.to_vec());
    }
    let mut result: S = vec![34u16];
    let mut start: f64 = 0.0_f64;
    'l1: while index < len {
    {
    let code: f64 = s_code_at(str, index);
    if (code != C_HTAB) && ((code < C_SP || (code == 127.0_f64)) || code > 255.0_f64) {
    {
    return Err(JsErr { class: "TypeError", msg: s_cat(&s_cat(&s_lit("Invalid parameter value: "), str), &s_lit("")) });
    }
    }
    if (code == 34.0_f64) || (code == 92.0_f64) {
    {
    result = s_cat(&result, &s_cat(&s_cat(&s_lit(""), &s_slice(str, start, Some(index))), &s_lit("\\")));
    start = index;
    }
    }
    index += 1.0;
    }
    }
    Ok(s_cat(&s_cat(&s_cat(&s_cat(&s_lit(""), &result), &s_lit("")), &s_slice(str, start, None)), &s_lit("\"")))
}

pub fn is_token_code(code: f64) -> bool {
    js_band(v_index(&c_char_map(), code).unwrap_or(f64::NAN), C_TOKEN_FLAG) != 0.0_f64
}

fn c_char_map() -> Vec<f64> { vec![0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 2.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 2.0_f64, 16.0_f64, 0.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 0.0_f64, 0.0_f64, 16.0_f64, 16.0_f64, 8.0_f64, 16.0_f64, 16.0_f64, 0.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 0.0_f64, 4.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 17.0_f64, 0.0_f64, 0.0_f64, 0.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 16.0_f64, 0.0_f64, 16.0_f64, 0.0_f64, 16.0_f64, 0.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64, 1.0_f64] }

const C_TOKEN_FLAG: f64 = 16.0_f64;

const C_HTAB: f64 = 9.0_f64;

const C_SP: f64 = 32.0_f64;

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
#[allow(dead_code)] fn dec_S(j: &J) -> S { match j { J::A(a) => a.iter().map(|x| match x { J::N(n) => *n as u16, _ => panic!() }).collect(), _ => panic!("str") } }
#[allow(dead_code)] fn enc_S(x: &S) -> String { format!("[{}]", x.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(",")) }
fn main() { use std::io::BufRead; let stdin = std::io::stdin(); for line in stdin.lock().lines() { let line = line.unwrap(); let mut p = P { b: line.as_bytes(), i: 0 }; let _args = match p.val() { J::A(a) => a, _ => panic!() }; let a0 = dec_S(&_args[0]); match parameter_value(&a0) { Ok(v) => println!("V {}", enc_S(&v)), Err(e) => println!("E {} {}", e.class, enc_S(&e.msg)) } } }
