#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn azimuth(h: f64, phi: f64, dec: f64) -> f64 {
    ((js_atan2(
        js_sin(h),
        (js_cos(h) * js_sin(phi)) - (js_tan(dec) * js_cos(phi)),
    ) / c_rad())
        + 540.0_f64)
        % 360.0_f64
}

fn c_rad() -> f64 {
    (c_pi() / 180.0_f64)
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}
