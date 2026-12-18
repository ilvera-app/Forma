#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn get_bit(bits: f64, position: f64) -> f64 {
    js_band((bits / js_pow(2.0_f64, position)), 1.0_f64)
}
