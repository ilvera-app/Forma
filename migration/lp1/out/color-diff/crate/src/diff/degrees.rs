#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn degrees(n: f64) -> f64 {
    n * (180.0_f64 / std::f64::consts::PI)
}
