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
    pub ra: f64,
    pub dec: f64,
    pub lon: f64,
}

pub fn sun_coords(d: f64) -> Rec1 {
    let t: f64 = d / 36525.0_f64;
    let l0: f64 = c_rad() * (280.46646_f64 + (t * (36000.76983_f64 + (t * 0.0003032_f64))));
    let m: f64 = c_rad() * (357.52911_f64 + (t * (35999.05029_f64 - (t * 0.0001537_f64))));
    let sin_m: f64 = js_sin(m);
    let cos_m: f64 = js_cos(m);
    let c: f64 = c_rad()
        * ((((1.914602_f64 - (t * (0.004817_f64 + (t * 0.000014_f64)))) * sin_m)
            + ((((0.019993_f64 - (0.000101_f64 * t)) * 2.0_f64) * sin_m) * cos_m))
            + ((0.000289_f64 * sin_m) * (3.0_f64 - ((4.0_f64 * sin_m) * sin_m))));
    let om: f64 = c_rad() * (125.04_f64 - (1934.136_f64 * t));
    let l: f64 = (l0 + c) - (c_rad() * (0.00569_f64 + (0.00478_f64 * js_sin(om))));
    let e: f64 = (c_rad()
        * (23.439291_f64 - (t * (0.0130042_f64 + (t * (1.6e-7_f64 - (t * 5.04e-7_f64)))))))
        + ((c_rad() * 0.00256_f64) * js_cos(om));
    Rec1 {
        ra: js_atan2(js_cos(e) * js_sin(l), js_cos(l)),
        dec: js_asin(js_sin(e) * js_sin(l)),
        lon: l,
    }
}

fn c_rad() -> f64 {
    c_pi() / 180.0_f64
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}
