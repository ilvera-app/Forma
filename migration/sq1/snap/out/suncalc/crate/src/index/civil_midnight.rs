#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn civil_midnight(date: JsDate, utc_offset: f64) -> f64 {
    let off_ms: f64 = utc_offset * 60000.0_f64;
    (((date.0 + off_ms) / c_day_ms()).floor() * c_day_ms()) - off_ms
}

fn c_day_ms() -> f64 {
    ((1000.0_f64 * 60.0_f64) * 60.0_f64) * 24.0_f64
}
