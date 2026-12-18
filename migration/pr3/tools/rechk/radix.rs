extern crate rtlib;
use rtlib::*;
use std::io::{BufRead, Write};
pub fn pr3_num_to_str_radix(value: f64, radix: u32) -> S {
    if value.is_nan() {
        return "NaN".encode_utf16().collect();
    }
    if value.is_infinite() {
        return if value < 0.0 { "-Infinity" } else { "Infinity" }
            .encode_utf16()
            .collect();
    }
    if value == 0.0 {
        return vec![48];
    }
    let chars: Vec<u16> = "0123456789abcdefghijklmnopqrstuvwxyz"
        .encode_utf16()
        .collect();
    let rd = radix as f64;
    let negative = value < 0.0;
    let mut value = value;
    if negative {
        value = -value;
    }
    let mut integer = value.floor();
    let mut fraction = value - integer;
    let next = f64::from_bits(value.to_bits() + 1);
    let mut delta = 0.5 * (next - value);
    let tiny = f64::from_bits(1);
    if tiny > delta {
        delta = tiny;
    }
    let mut frac_digits: Vec<u16> = vec![];
    if fraction >= delta {
        loop {
            fraction *= rd;
            delta *= rd;
            let digit = fraction as u32;
            frac_digits.push(chars[digit as usize]);
            fraction -= digit as f64;
            if (fraction > 0.5 || (fraction == 0.5 && (digit & 1) == 1)) && fraction + delta > 1.0 {
                loop {
                    match frac_digits.pop() {
                        None => {
                            integer += 1.0;
                            break;
                        }
                        Some(c) => {
                            let d = if c > 57 {
                                (c - 97 + 10) as u32
                            } else {
                                (c - 48) as u32
                            };
                            if d + 1 < radix {
                                frac_digits.push(chars[(d + 1) as usize]);
                                break;
                            }
                        }
                    }
                }
                break;
            }
            if fraction < delta {
                break;
            }
        }
    }
    let mut int_digits: Vec<u16> = vec![];
    while ((integer / rd).to_bits() >> 52 & 0x7ff) as i64 - 1075 > 0 {
        integer /= rd;
        int_digits.push(48);
    }
    loop {
        let remainder = integer % rd;
        int_digits.push(chars[remainder as usize]);
        integer = (integer - remainder) / rd;
        if integer <= 0.0 {
            break;
        }
    }
    let mut out: Vec<u16> = vec![];
    if negative {
        out.push(45);
    }
    out.extend(int_digits.iter().rev());
    if !frac_digits.is_empty() {
        out.push(46);
        out.extend(frac_digits.iter());
    }
    out
}
fn main() { let stdin = std::io::stdin(); let so = std::io::stdout(); let mut o = std::io::BufWriter::new(so.lock());
  for line in stdin.lock().lines() { let line = line.unwrap(); let p: Vec<&str> = line.split(' ').collect(); let x = f64::from_bits(u64::from_str_radix(p[0], 16).unwrap()); let r: u32 = p[1].parse().unwrap();
    let v = pr3_num_to_str_radix(x, r); writeln!(o, "{}", String::from_utf16(&v).unwrap()).unwrap(); } }
