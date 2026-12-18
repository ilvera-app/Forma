#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn from_julian(j: f64) -> JsDate {
    JsDate::new(((j + 0.5_f64) - C_J1970) * c_day_ms())
}

const C_J1970: f64 = 2440588.0_f64;

fn c_day_ms() -> f64 {
    ((1000.0_f64 * 60.0_f64) * 60.0_f64) * 24.0_f64
}
