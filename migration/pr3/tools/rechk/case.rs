extern crate rtlib;
use rtlib::*;
use std::io::{BufRead, Write};
fn u(s: &str) -> Vec<u16> { if s.is_empty() { vec![] } else { s.split(',').map(|x| x.parse().unwrap()).collect() } }
fn main() { let stdin = std::io::stdin(); let so = std::io::stdout(); let mut o = std::io::BufWriter::new(so.lock());
  for line in stdin.lock().lines() { let line = line.unwrap(); let (k, s) = line.split_at(1); let s = u(&s[1..]);
    let r = if k == "U" { s_to_upper(&s) } else { s_to_lower(&s) }; writeln!(o, "{}", r.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(",")).unwrap(); } }
