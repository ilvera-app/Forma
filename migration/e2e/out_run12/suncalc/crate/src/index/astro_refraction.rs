#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn astro_refraction(mut h: f64) -> f64 {
    if h < 0.0_f64 {
        h = 0.0_f64;
    }
    0.0002967_f64 / js_tan(h + (0.00312536_f64 / (h + 0.08901179_f64)))
}
