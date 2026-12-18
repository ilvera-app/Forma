#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn radians(n: f64) -> f64 {
    n * (std::f64::consts::PI / 180.0_f64)
}
