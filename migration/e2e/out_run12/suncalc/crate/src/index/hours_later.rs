#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn hours_later(date: JsDate, h: f64) -> JsDate {
    JsDate::new(date.0 + ((h * c_day_ms()) / 24.0_f64))
}

fn c_day_ms() -> f64 {
    ((1000.0_f64 * 60.0_f64) * 60.0_f64) * 24.0_f64
}
