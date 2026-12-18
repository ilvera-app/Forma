
#![allow(unused, unused_mut, unused_variables, unreachable_code, unused_labels, non_snake_case, dead_code, unused_parens)]
type S = Vec<u16>;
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
fn to_int_or_inf(x: f64) -> f64 { if x.is_nan() { 0.0 } else if x.is_infinite() { x } else { x.trunc() + 0.0 } }
fn rel_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { let v = l + i; if v < 0.0 { 0 } else { v as usize } } else if i > l { len } else { i as usize } }
fn clamp_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { 0 } else if i > l { len } else { i as usize } }
fn s_len(s: &S) -> f64 { s.len() as f64 }
fn s_code_at(s: &S, i: f64) -> f64 { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { f64::NAN } else { s[i as usize] as f64 } }
fn s_char_at(s: &S, i: f64) -> S { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { vec![] } else { vec![s[i as usize]] } }
fn s_slice(s: &S, a: f64, b: Option<f64>) -> S { let n = s.len(); let from = rel_idx(a, n); let to = match b { Some(b) => rel_idx(b, n), None => n }; if from >= to { vec![] } else { s[from..to].to_vec() } }
fn s_substring(s: &S, a: f64, b: Option<f64>) -> S { let n = s.len(); let x = clamp_idx(a, n); let y = match b { Some(b) => clamp_idx(b, n), None => n }; let (lo, hi) = if x > y { (y, x) } else { (x, y) }; s[lo..hi].to_vec() }
fn s_index_of(s: &S, t: &S) -> f64 { if t.len() > s.len() { return -1.0; } for i in 0..=(s.len() - t.len()) { if s[i..i + t.len()] == t[..] { return i as f64; } } -1.0 }
fn s_cat(a: S, b: S) -> S { let mut r = a; r.extend(b); r }
fn s_lt(a: &S, b: &S) -> bool { a < b }
fn s_from_code(x: f64) -> S { vec![(to_u32(x) & 0xFFFF) as u16] }
fn s_lit(x: &str) -> S { x.encode_utf16().collect() }

fn fn_diff_commonSuffix(p0: S, p1: S) -> Result<f64, String> {
    let mut v_text1: S = p0;
    let mut v_text2: S = p1;
    if (((!(!(v_text1.clone()).is_empty())) || (!(!(v_text2.clone()).is_empty()))) || (s_slice(&v_text1.clone(), f64::from_bits(0xbff0000000000000u64), None) != s_slice(&v_text2.clone(), f64::from_bits(0xbff0000000000000u64), None))) {
    {
    return Ok(f64::from_bits(0x0u64));
    }
    }
    let mut v_pointermin: f64 = f64::from_bits(0x0u64);
    let mut v_pointermax: f64 = js_min(s_len(&v_text1.clone()), s_len(&v_text2.clone()));
    let mut v_pointermid: f64 = v_pointermax;
    let mut v_pointerend: f64 = f64::from_bits(0x0u64);
    'l0: loop {
    if !((v_pointermin < v_pointermid)) { break; }
    'c0: {
    {
    if (s_substring(&v_text1.clone(), (s_len(&v_text1.clone()) - v_pointermid), Some((s_len(&v_text1.clone()) - v_pointerend))) == s_substring(&v_text2.clone(), (s_len(&v_text2.clone()) - v_pointermid), Some((s_len(&v_text2.clone()) - v_pointerend)))) {
    {
    v_pointermin = v_pointermid;
    v_pointerend = v_pointermin;
    }
    } else {
    {
    v_pointermax = v_pointermid;
    }
    }
    v_pointermid = f64::floor((((v_pointermax - v_pointermin) / f64::from_bits(0x4000000000000000u64)) + v_pointermin));
    }
    }
    }
    if fn_is_surrogate_pair_end(s_code_at(&v_text1.clone(), (s_len(&v_text1.clone()) - v_pointermid)))? {
    {
    v_pointermid = v_pointermid - 1.0;
    }
    }
    return Ok(v_pointermid);
}

fn fn_is_surrogate_pair_end(p0: f64) -> Result<bool, String> {
    let mut v_charCode: f64 = p0;
    return Ok(((v_charCode >= f64::from_bits(0x40eb800000000000u64)) && (v_charCode <= f64::from_bits(0x40ebffe000000000u64))));
}

use std::io::{self, BufRead};
fn hex_f64(s: &str) -> f64 { if s == "NaN" { f64::NAN } else { f64::from_bits(u64::from_str_radix(s, 16).unwrap()) } }
fn dec_str(s: &str) -> S { let b = &s[2..]; if b.is_empty() { vec![] } else { b.split(',').map(|x| x.parse::<u16>().unwrap()).collect() } }
fn enc_f64(x: f64) -> String { if x.is_nan() { "NaN".to_string() } else { format!("{:016x}", x.to_bits()) } }
fn enc_str(s: &S) -> String { format!("s:{}", s.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(",")) }
fn main() { let stdin = io::stdin(); for line in stdin.lock().lines() { let line = line.unwrap(); let toks: Vec<&str> = line.split(' ').collect(); let p0 = dec_str(toks[0]); let p1 = dec_str(toks[1]); match fn_diff_commonSuffix(p0, p1) { Ok(v) => println!("V {}", enc_f64(v)), Err(e) => println!("E {}", e) } } }
