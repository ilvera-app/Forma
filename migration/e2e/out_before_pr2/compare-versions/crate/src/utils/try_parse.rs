#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

#[derive(Debug, Clone, PartialEq)]
pub enum UNumStr {
    Num(f64),
    Str(S),
}

pub fn try_parse(v: &[u16]) -> UNumStr {
    let n: f64 = js_parse_int(v, 10.0_f64);
    if (n).is_nan() {
        UNumStr::Str(v.to_vec())
    } else {
        UNumStr::Num(n)
    }
}
