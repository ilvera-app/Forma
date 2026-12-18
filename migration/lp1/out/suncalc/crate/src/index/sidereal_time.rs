#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn sidereal_time(d: f64, lw: f64) -> f64 {
    (c_rad() * (280.46061837_f64 + (360.98564736629_f64 * d))) - lw
}

fn c_rad() -> f64 {
    (c_pi() / 180.0_f64)
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}
