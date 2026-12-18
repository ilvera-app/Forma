#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn wrap_pi(a: f64) -> f64 {
    a - ((2.0_f64 * c_pi()) * js_round((a / (2.0_f64 * c_pi()))))
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}
