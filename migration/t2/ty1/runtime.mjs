import { readFileSync } from 'node:fs';
const JS = new URL('../src1/rust/jsrt/src/', import.meta.url);
const fdl = readFileSync(new URL('fdlibm.rs', JS), 'utf8').split(String.fromCharCode(10)).filter(l => !l.startsWith('//!')).join(String.fromCharCode(10));
const bl = readFileSync(new URL('builtins.rs', JS), 'utf8').split(String.fromCharCode(10));
const a0 = bl.findIndex(l => l.startsWith('fn hi(')), a1 = bl.findIndex(l => l.startsWith('fn fd_atan2_end') || l.startsWith('pub fn js_pow'));
const atanSrc = bl.slice(a0, a1).join(String.fromCharCode(10));
const rx = readFileSync(new URL('regex.rs', JS), 'utf8').split(String.fromCharCode(10)).filter(l => !l.startsWith('//!')).join(String.fromCharCode(10));
const e0 = bl.findIndex(l => l.startsWith('fn expand_repl(')); let e1 = e0; while (bl[e1].trimEnd() !== '}') e1++;
const expandSrc = bl.slice(e0, e1 + 1).join(String.fromCharCode(10));
const REGEXSRC = `pub mod regex {
${rx}
}
${expandSrc}
pub struct Re { pub prog: regex::Prog, pub global: bool }
pub fn re_lit(src: &[u16], flags: &str) -> Re { Re { prog: regex::Prog::compile(src, flags).unwrap(), global: flags.contains('g') } }
pub fn re_test(re: &Re, s: &[u16]) -> bool { re.prog.exec(s, 0, false).is_some() }
fn caps_strs(c: &regex::Caps, s: &[u16], n: usize) -> Vec<Option<S>> { (0..=n).map(|g| match (c[2 * g], c[2 * g + 1]) { (Some(a), Some(b)) => Some(s[a..b].to_vec()), _ => None }).collect() }
pub fn re_match(re: &Re, s: &[u16]) -> Option<Vec<Option<S>>> { re.prog.exec(s, 0, false).map(|c| caps_strs(&c, s, re.prog.ncap)) }
pub fn re_match_g(re: &Re, s: &[u16]) -> Option<Vec<S>> { let mut out = vec![]; let mut pos = 0usize; while pos <= s.len() { match re.prog.exec(s, pos, false) { Some(c) => { let (a, b) = (c[0].unwrap(), c[1].unwrap()); out.push(s[a..b].to_vec()); pos = if b == a { b + 1 } else { b }; } None => break } } if out.is_empty() { None } else { Some(out) } }
pub fn re_replace(re: &Re, s: &[u16], rep: &[u16]) -> S { let mut out: Vec<u16> = vec![]; let mut last = 0usize; let mut pos = 0usize; loop { if pos > s.len() { break; } let caps = match re.prog.exec(s, pos, false) { Some(c) => c, None => break }; let (a, b) = (caps[0].unwrap(), caps[1].unwrap()); out.extend_from_slice(&s[last..a]); out.extend(expand_repl(rep, s, &caps, re.prog.ncap)); last = b; if !re.global { break; } pos = if b == a { b + 1 } else { b }; } out.extend_from_slice(&s[last.min(s.len())..]); out }
pub fn re_split(s: &[u16], re: &Re) -> Vec<S> { if s.is_empty() { return if re.prog.exec(s, 0, true).is_some() { vec![] } else { vec![vec![]] }; } let mut out = vec![]; let mut p = 0usize; let mut q = 0usize; while q < s.len() { match re.prog.exec(s, q, true) { Some(c) => { let e = c[1].unwrap().min(s.len()); if e == p { q += 1; } else { out.push(s[p..q].to_vec()); p = e; q = p; } } None => { q += 1; } } } out.push(s[p..].to_vec()); out }
`;
const MATHSRC = `pub mod fdl {
${fdl}
}
pub mod fda {
${atanSrc}
}
pub fn js_sin(x: f64) -> f64 { fdl::sin(x) }
pub fn js_cos(x: f64) -> f64 { fdl::cos(x) }
pub fn js_tan(x: f64) -> f64 { fdl::tan(x) }
pub fn js_asin(x: f64) -> f64 { fdl::asin(x) }
pub fn js_acos(x: f64) -> f64 { fdl::acos(x) }
pub fn js_atan(x: f64) -> f64 { fda::fd_atan(x) }
pub fn js_atan2(y: f64, x: f64) -> f64 { fda::fd_atan2(y, x) }
pub fn js_pow(x: f64, y: f64) -> f64 { if y.is_nan() { f64::NAN } else if y == 0.0 { 1.0 } else if (x == 1.0 || x == -1.0) && y.is_infinite() { f64::NAN } else if y == 2.0 { x * x } else { x.powf(y) } }
`;
// Typed Rust runtime for ty1 (strings = JS UTF-16 text as Vec<u16>/&[u16]; exact JS meaning for each helper).
// The runtime is hand-written shared code (module rt, lint-exempt); only the generated functions are linted.
const RAW = `pub type S = Vec<u16>;
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct JsDate(pub f64);
impl JsDate { pub fn new(ms: f64) -> JsDate { if ms.is_finite() && ms.abs() <= 8.64e15 { JsDate(ms.trunc() + 0.0) } else { JsDate(f64::NAN) } } pub fn now() -> JsDate { JsDate(1700000000000.0) } }
#[derive(Debug, Clone, PartialEq)]
pub struct JsErr { pub class: &'static str, pub msg: S }
fn to_i32(x: f64) -> i32 { if !x.is_finite() { 0 } else { let m = x.trunc().rem_euclid(4294967296.0); (m as u32) as i32 } }
fn to_u32(x: f64) -> u32 { if !x.is_finite() { 0 } else { let m = x.trunc().rem_euclid(4294967296.0); m as u32 } }
fn js_band(a: f64, b: f64) -> f64 { (to_i32(a) & to_i32(b)) as f64 }
fn js_bor(a: f64, b: f64) -> f64 { (to_i32(a) | to_i32(b)) as f64 }
fn js_bxor(a: f64, b: f64) -> f64 { (to_i32(a) ^ to_i32(b)) as f64 }
fn js_shl(a: f64, b: f64) -> f64 { to_i32(a).wrapping_shl(to_u32(b) & 31) as f64 }
fn js_shr(a: f64, b: f64) -> f64 { (to_i32(a) >> (to_u32(b) & 31)) as f64 }
fn js_ushr(a: f64, b: f64) -> f64 { (to_u32(a) >> (to_u32(b) & 31)) as f64 }
fn js_bnot(a: f64) -> f64 { (!to_i32(a)) as f64 }
fn js_imul(a: f64, b: f64) -> f64 { to_i32(a).wrapping_mul(to_i32(b)) as f64 }
fn truthy_num(x: f64) -> bool { !(x == 0.0 || x.is_nan()) }
fn js_min(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a == 0.0 && b == 0.0 { if a.is_sign_negative() { a } else { b } } else if a < b { a } else { b } }
fn js_max(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a == 0.0 && b == 0.0 { if a.is_sign_negative() { b } else { a } } else if a > b { a } else { b } }
fn js_round(x: f64) -> f64 { if !x.is_finite() || x == 0.0 { return x; } if x.abs() >= 4503599627370496.0 { return x; } let f = x.floor(); let r = if x - f >= 0.5 { f + 1.0 } else { f }; if r == 0.0 && x < 0.0 { -0.0 } else { r } }
fn js_sign(x: f64) -> f64 { if x.is_nan() || x == 0.0 { x } else if x > 0.0 { 1.0 } else { -1.0 } }
fn js_is_int(x: f64) -> bool { x.is_finite() && x.trunc() == x }
fn js_is_safe_int(x: f64) -> bool { js_is_int(x) && x.abs() <= 9007199254740991.0 }
fn to_int_or_inf(x: f64) -> f64 { if x.is_nan() { 0.0 } else if x.is_infinite() { x } else { x.trunc() + 0.0 } }
fn rel_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { let v = l + i; if v < 0.0 { 0 } else { v as usize } } else if i > l { len } else { i as usize } }
fn clamp_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { 0 } else if i > l { len } else { i as usize } }
fn s_len(s: &[u16]) -> f64 { s.len() as f64 }
fn s_code_at(s: &[u16], i: f64) -> f64 { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { f64::NAN } else { s[i as usize] as f64 } }
fn s_char_at(s: &[u16], i: f64) -> S { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { vec![] } else { vec![s[i as usize]] } }
fn s_index(s: &[u16], i: f64) -> Option<S> { if i >= 0.0 && i < s.len() as f64 && i.trunc() == i { Some(vec![s[i as usize]]) } else { None } }
fn v_index<T: Clone>(v: &[T], i: f64) -> Option<T> { if i >= 0.0 && i < v.len() as f64 && i.trunc() == i { Some(v[i as usize].clone()) } else { None } }
fn s_slice(s: &[u16], a: f64, b: Option<f64>) -> S { let n = s.len(); let from = rel_idx(a, n); let to = match b { Some(b) => rel_idx(b, n), None => n }; if from >= to { vec![] } else { s[from..to].to_vec() } }
fn v_slice<T: Clone>(s: &[T], a: f64, b: Option<f64>) -> Vec<T> { let n = s.len(); let from = rel_idx(a, n); let to = match b { Some(b) => rel_idx(b, n), None => n }; if from >= to { vec![] } else { s[from..to].to_vec() } }
fn s_substring(s: &[u16], a: f64, b: Option<f64>) -> S { let n = s.len(); let x = clamp_idx(a, n); let y = match b { Some(b) => clamp_idx(b, n), None => n }; let (lo, hi) = if x > y { (y, x) } else { (x, y) }; s[lo..hi].to_vec() }
fn s_index_of(s: &[u16], t: &[u16]) -> f64 { if t.len() > s.len() { return -1.0; } for i in 0..=(s.len() - t.len()) { if s[i..i + t.len()] == *t { return i as f64; } } -1.0 }
fn s_index_of_from(s: &[u16], t: &[u16], from: f64) -> f64 { let st = clamp_idx(from, s.len()); if t.len() > s.len() { return -1.0; } let mut i = st; while i + t.len() <= s.len() { if s[i..i + t.len()] == *t { return i as f64; } i += 1; } -1.0 }
fn s_starts_with(s: &[u16], t: &[u16]) -> bool { s.starts_with(t) }
fn s_ends_with(s: &[u16], t: &[u16]) -> bool { s.ends_with(t) }
fn s_cat(a: &[u16], b: &[u16]) -> S { let mut r = a.to_vec(); r.extend_from_slice(b); r }
fn s_from_code(x: f64) -> S { vec![(to_u32(x) & 0xFFFF) as u16] }
fn s_lit(x: &str) -> S { x.encode_utf16().collect() }
fn s_repeat(s: &[u16], n: f64) -> Result<S, JsErr> { if n.is_nan() { return Ok(vec![]); } if n < 0.0 || n.is_infinite() { return Err(JsErr { class: "RangeError", msg: s_lit("Invalid count value") }); } let k = n.trunc() as usize; Ok(s.repeat(k)) }
fn s_split(s: &[u16], sep: &[u16]) -> Vec<S> { if sep.is_empty() { return s.iter().map(|c| vec![*c]).collect(); } let mut out = vec![]; let mut start = 0; let mut i = 0; while i + sep.len() <= s.len() { if s[i..i + sep.len()] == *sep { out.push(s[start..i].to_vec()); i += sep.len(); start = i; } else { i += 1; } } out.push(s[start..].to_vec()); out }
fn s_join(v: &[S], sep: &[u16]) -> S { let mut r = vec![]; for (i, x) in v.iter().enumerate() { if i > 0 { r.extend_from_slice(sep); } r.extend_from_slice(x); } r }
fn is_ws(c: u16) -> bool { matches!(c, 9 | 10 | 11 | 12 | 13 | 32 | 0xA0 | 0x1680 | 0x2000..=0x200A | 0x2028 | 0x2029 | 0x202F | 0x205F | 0x3000 | 0xFEFF) }
fn s_trim(s: &[u16]) -> S { let mut a = 0; let mut b = s.len(); while a < b && is_ws(s[a]) { a += 1; } while b > a && is_ws(s[b - 1]) { b -= 1; } s[a..b].to_vec() }
fn s_trim_end(s: &[u16]) -> S { let mut b = s.len(); while b > 0 && is_ws(s[b - 1]) { b -= 1; } s[..b].to_vec() }
fn s_trim_start(s: &[u16]) -> S { let mut a = 0; while a < s.len() && is_ws(s[a]) { a += 1; } s[a..].to_vec() }
fn js_num_to_str(x: f64) -> S {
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
fn js_parse_int(s: &[u16], radix: f64) -> f64 {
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
fn js_is_nan(x: f64) -> bool { x.is_nan() }
fn req<T>(x: Option<T>, prop: &str) -> Result<T, JsErr> { x.ok_or_else(|| JsErr { class: "TypeError", msg: s_lit(&format!("Cannot read properties of undefined (reading '{}')", prop)) }) }
fn truthy_s(s: &[u16]) -> bool { !s.is_empty() }
`;
const BODY = `${RAW.replace(/^fn /gm, 'pub fn ')}
${MATHSRC}
${REGEXSRC}`;
// the hand-written runtime is compiled ONCE as a library (rtlib); each printed function file links it
export const RUNTIME_LIB = `#![allow(clippy::all, dead_code, unused, non_snake_case)]
${BODY}
`;
export const RUNTIME = `#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;
`;
