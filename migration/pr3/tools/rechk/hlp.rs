// PR3 B6 check harness: the printed helpers pr3_parse_float / pr3_replace_lit (text taken from the generated file)
extern crate rtlib;
use rtlib::*;
use std::io::{BufRead, Write};
fn u(s: &str) -> Vec<u16> { if s.is_empty() { vec![] } else { s.split(',').map(|x| x.parse().unwrap()).collect() } }
pub fn pr3_parse_float(s: &[u16]) -> f64 {
    let mut i = 0;
    while i < s.len() && is_ws(s[i]) {
        i += 1;
    }
    let mut neg = false;
    if i < s.len() && (s[i] == 43 || s[i] == 45) {
        neg = s[i] == 45;
        i += 1;
    }
    let inf: Vec<u16> = "Infinity".encode_utf16().collect();
    if s.len() >= i + 8 && s[i..i + 8] == inf[..] {
        return if neg {
            f64::NEG_INFINITY
        } else {
            f64::INFINITY
        };
    }
    let dig = |c: u16| (48..=57).contains(&c);
    let st = i;
    while i < s.len() && dig(s[i]) {
        i += 1;
    }
    let int_part = &s[st..i];
    let mut frac: &[u16] = &[];
    if i < s.len() && s[i] == 46 {
        let f0 = i + 1;
        let mut j = f0;
        while j < s.len() && dig(s[j]) {
            j += 1;
        }
        if !int_part.is_empty() || j > f0 {
            frac = &s[f0..j];
            i = j;
        }
    }
    if int_part.is_empty() && frac.is_empty() {
        return f64::NAN;
    }
    let mut exp: &[u16] = &[];
    let mut eneg = false;
    if i < s.len() && (s[i] == 101 || s[i] == 69) {
        let mut j = i + 1;
        let mut en = false;
        if j < s.len() && (s[j] == 43 || s[j] == 45) {
            en = s[j] == 45;
            j += 1;
        }
        let e0 = j;
        while j < s.len() && dig(s[j]) {
            j += 1;
        }
        if j > e0 {
            exp = &s[e0..j];
            eneg = en;
        }
    }
    let txt = |u: &[u16]| -> String { u.iter().map(|&c| c as u8 as char).collect() };
    let mut t = String::new();
    let ip = if int_part.is_empty() {
        "0".to_string()
    } else {
        txt(int_part)
    };
    let fp = if frac.is_empty() {
        "0".to_string()
    } else {
        txt(frac)
    };
    t.push_str(&ip);
    t.push('.');
    t.push_str(&fp);
    if !exp.is_empty() {
        t.push('e');
        if eneg {
            t.push('-');
        }
        t.push_str(&txt(exp));
    }
    let v: f64 = t.parse().unwrap_or(f64::NAN);
    if neg {
        -v
    } else {
        v
    }
}
pub fn pr3_replace_lit(s: &[u16], pat: &[u16], rep: &[u16]) -> S {
    let i = s_index_of(s, pat);
    if i < 0.0 {
        return s.to_vec();
    }
    let k = i as usize;
    let mut o = s[..k].to_vec();
    o.extend_from_slice(rep);
    o.extend_from_slice(&s[k + pat.len()..]);
    o
}
fn main() {
    let stdin = std::io::stdin(); let so = std::io::stdout(); let mut o = std::io::BufWriter::new(so.lock());
    for line in stdin.lock().lines() {
        let line = line.unwrap(); let p: Vec<&str> = line.split('|').collect();
        if p[0] == "F" { let v = pr3_parse_float(&u(p[1])); writeln!(o, "{}", if v.is_nan() { "NaN".to_string() } else { format!("{:016x}", v.to_bits()) }).unwrap(); }
        else { let r = pr3_replace_lit(&u(p[1]), &u(p[2]), &u(p[3])); writeln!(o, "{}", r.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(",")).unwrap(); }
    }
}
