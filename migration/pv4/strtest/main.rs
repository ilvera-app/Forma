// PV4 harness: the REAL rtlib string helpers (t4/ty1/rt/rtlib.rs, unchanged) driven from stdin. Encoding: s:<decimal code units,comma> n:<f64 bits hex> u (None) l<count>:<s;s;..>
#[path = "../../t4/ty1/rt/rtlib.rs"]
mod rtlib;
use rtlib::*;
use std::io::{BufRead, Write};
fn ds(x: &str) -> S { let x = &x[2..]; if x.is_empty() { vec![] } else { x.split(',').map(|u| u.parse::<u16>().unwrap()).collect() } }
fn dn(x: &str) -> f64 { f64::from_bits(u64::from_str_radix(&x[2..], 16).unwrap()) }
fn dl(x: &str) -> Vec<S> { let i = x.find(':').unwrap(); let n: usize = x[1..i].parse().unwrap(); let b = &x[i + 1..]; if n == 0 { return vec![]; } b.split(';').map(|p| if p.is_empty() { vec![] } else { p.split(',').map(|u| u.parse::<u16>().unwrap()).collect() }).collect() }
fn es(s: &[u16]) -> String { format!("s:{}", s.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(",")) }
fn en(x: f64) -> String { if x.is_nan() { "n:7ff8000000000000".into() } else { format!("n:{:016x}", x.to_bits()) } }
fn opt(x: &str) -> Option<f64> { if x == "u" { None } else { Some(dn(x)) } }
fn main() {
    let stdin = std::io::stdin(); let mut out = std::io::BufWriter::new(std::io::stdout());
    let mut cur: Option<Re> = None;
    for line in stdin.lock().lines() {
        let line = line.unwrap(); let p: Vec<&str> = line.split('\t').collect();
        let r = match p[0] {
            "cat" => es(&s_cat(&ds(p[1]), &ds(p[2]))),
            "len" => en(s_len(&ds(p[1]))),
            "code_at" => en(s_code_at(&ds(p[1]), dn(p[2]))),
            "char_at" => es(&s_char_at(&ds(p[1]), dn(p[2]))),
            "index" => match s_index(&ds(p[1]), dn(p[2])) { Some(v) => es(&v), None => "u".into() },
            "slice" => es(&s_slice(&ds(p[1]), dn(p[2]), opt(p[3]))),
            "substring" => es(&s_substring(&ds(p[1]), dn(p[2]), opt(p[3]))),
            "index_of" => en(s_index_of(&ds(p[1]), &ds(p[2]))),
            "starts_with" => format!("b:{}", s_starts_with(&ds(p[1]), &ds(p[2])) as u8),
            "split" => { let v = s_split(&ds(p[1]), &ds(p[2])); format!("l{}:{}", v.len(), v.iter().map(|x| es(x)[2..].to_string()).collect::<Vec<_>>().join(";")) }
            "join" => es(&s_join(&dl(p[1]), &ds(p[2]))),
            "is_ws" => format!("b:{}", is_ws(p[1].parse::<u16>().unwrap()) as u8),
            "lower" => es(&s_to_lower(&ds(p[1]))),
            "upper" => es(&s_to_upper(&ds(p[1]))),
            "trim" => es(&s_trim(&ds(p[1]))),
            "num_to_str" => es(&js_num_to_str(dn(p[1]))),
            "pat" => { let fl = String::from_utf16(&ds(p[2])).unwrap(); cur = Some(re_lit(&ds(p[1]), &fl)); "ok".into() }
            "rt" => format!("b:{}", re_test(cur.as_ref().unwrap(), &ds(p[1])) as u8),
            "retest" => { let fl = String::from_utf16(&ds(p[2])).unwrap(); format!("b:{}", re_test(&re_lit(&ds(p[1]), &fl), &ds(p[3])) as u8) }
            "round" => en(js_round(dn(p[1]))),
            "min" => en(js_min(dn(p[1]), dn(p[2]))),
            "band" => en(js_band(dn(p[1]), dn(p[2]))),
            "sin" => en(js_sin(dn(p[1]))), "cos" => en(js_cos(dn(p[1]))), "tan" => en(js_tan(dn(p[1]))), "asin" => en(js_asin(dn(p[1]))), "acos" => en(js_acos(dn(p[1]))),
            "atan2" => en(js_atan2(dn(p[1]), dn(p[2]))), "pow" => en(js_pow(dn(p[1]), dn(p[2]))), "atan" => en(js_atan(dn(p[1]))),
            _ => "?".into(),
        };
        writeln!(out, "{}", r).unwrap();
    }
}
