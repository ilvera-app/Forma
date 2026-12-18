#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn hp_f(x: f64, y: f64) -> f64 {
    if (x == 0.0_f64) && (y == 0.0_f64) {
        return 0.0_f64;
    } else {
        {
            let tmphp: f64 = degrees(js_atan2(x, y));
            if tmphp >= 0.0_f64 {
                return tmphp;
            } else {
                return tmphp + 360.0_f64;
            }
        }
    }
}

pub fn degrees(n: f64) -> f64 {
    n * (180.0_f64 / std::f64::consts::PI)
}
