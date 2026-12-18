// PR3 B4 check harness: rtlib re_replace_fn with the closure shape t4 prints, callback = the t4 escape_replacer text; also re_test
extern crate rtlib;
use rtlib::*;
use std::io::{BufRead, Write};
fn u(s: &str) -> Vec<u16> { if s.is_empty() { vec![] } else { s.split(',').map(|x| x.parse().unwrap()).collect() } }
pub fn escape_replacer(m: &[u16]) -> Result<S, JsErr> {
    {
        let _sw0: S = m.to_vec();
        if _sw0.clone() == s_lit("~1") {
            return Ok(s_lit("/"));
        } else if _sw0.clone() == s_lit("~0") {
            return Ok(s_lit("~"));
        }
    }
    Err(JsErr {
        class: "Error",
        msg: s_cat(&s_lit("Invalid tilde escape: "), m),
    })
}
fn main() {
    let stdin = std::io::stdin(); let so = std::io::stdout(); let mut o = std::io::BufWriter::new(so.lock());
    for line in stdin.lock().lines() {
        let line = line.unwrap(); let p: Vec<&str> = line.split('|').collect();
        let re = re_lit(&u(p[0]), p[1]); let s = u(p[2]);
        if p[3] == "T" { writeln!(o, "{}", re_test(&re, &s)).unwrap(); continue; }
        match re_replace_fn(&re, &s, &mut |_a0: S| -> Result<S, JsErr> { escape_replacer(&_a0) }) {
            Ok(v) => writeln!(o, "{}", v.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(",")).unwrap(),
            Err(e) => writeln!(o, "E{}|{}", e.class, e.msg.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(",")).unwrap() }
    }
}
