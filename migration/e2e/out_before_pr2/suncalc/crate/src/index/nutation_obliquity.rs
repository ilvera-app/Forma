#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub dpsi: f64,
    pub eps: f64,
}

pub fn nutation_obliquity(t: f64) -> Rec1 {
    let om: f64 = c_rad() * (125.04452_f64 - (1934.136261_f64 * t));
    let ls: f64 = c_rad() * (280.4665_f64 + (36000.7698_f64 * t));
    let lm: f64 = c_rad() * (218.3165_f64 + (481267.8813_f64 * t));
    let dpsi: f64 = (((((-17.2_f64) * js_sin(om)) - (1.32_f64 * js_sin(2.0_f64 * ls)))
        - (0.23_f64 * js_sin(2.0_f64 * lm)))
        + (0.21_f64 * js_sin(2.0_f64 * om)))
        / 3600.0_f64;
    let deps: f64 = ((((9.2_f64 * js_cos(om)) + (0.57_f64 * js_cos(2.0_f64 * ls)))
        + (0.1_f64 * js_cos(2.0_f64 * lm)))
        - (0.09_f64 * js_cos(2.0_f64 * om)))
        / 3600.0_f64;
    let eps0: f64 = 23.439291_f64 - (t * (0.0130042_f64 + (t * (1.6e-7_f64 - (t * 5.04e-7_f64)))));
    Rec1 {
        dpsi,
        eps: (c_rad() * (eps0 + deps)),
    }
}

fn c_rad() -> f64 {
    c_pi() / 180.0_f64
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}
