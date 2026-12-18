extern crate rtlib;
use rtlib::*;
use std::io::{BufRead, Write};
fn main() {
    let so = std::io::stdout(); let mut o = std::io::BufWriter::new(so.lock());
    for l in std::io::stdin().lock().lines() {
        let l = l.unwrap(); let t = l.trim();
        let s: Vec<u16> = if t.is_empty() { vec![] } else { t.split(',').map(|x| x.parse::<u16>().unwrap()).collect() };
        let r = js_parse_int(&s, 10.0);
        writeln!(o, "{:016x}", if r.is_nan() { 0x7ff8000000000000u64 } else { r.to_bits() }).unwrap();
    }
}
