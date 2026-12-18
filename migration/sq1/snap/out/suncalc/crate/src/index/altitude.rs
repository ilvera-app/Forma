#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn altitude(h: f64, phi: f64, dec: f64) -> f64 {
    js_asin((js_sin(phi) * js_sin(dec)) + ((js_cos(phi) * js_cos(dec)) * js_cos(h)))
}
