#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn to_days(date: JsDate) -> f64 {
    (((date.0 / c_day_ms()) - 0.5_f64) + C_J1970) - C_J2000
}

fn c_day_ms() -> f64 {
    ((1000.0_f64 * 60.0_f64) * 60.0_f64) * 24.0_f64
}

const C_J1970: f64 = 2440588.0_f64;

const C_J2000: f64 = 2451545.0_f64;
