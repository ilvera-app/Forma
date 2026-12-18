// PR3: rtlib re_replace on stdin lines "SRCUNITS|FLAGS|SUBJUNITS|REPUNITS" (units comma separated) -> result units
extern crate rtlib;
use rtlib::*;
use std::io::BufRead;
fn u(s: &str) -> Vec<u16> { if s.is_empty() { vec![] } else { s.split(',').map(|x| x.parse().unwrap()).collect() } }
fn main() {
    let stdin = std::io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap(); let p: Vec<&str> = line.split('|').collect();
        let re = re_lit(&u(p[0]), p[1]);
        let r = re_replace(&re, &u(p[2]), &u(p[3]));
        println!("{}", r.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(","));
    }
}
