#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn parse_pos(str: &[u16], start: f64, end: f64) -> f64 {
    let mut value: f64 = 0.0_f64;
    {
        let mut i: f64 = start;
        'l0: while i < end {
            {
                let code: f64 = s_code_at(str, i);
                if code < 48.0_f64 || code > 57.0_f64 {
                    return f64::NAN;
                }
                value = ((value * 10.0_f64) + (code - 48.0_f64));
            }
            i += 1.0;
        }
    }
    value
}
