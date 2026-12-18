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
    pub x: f64,
    pub y: f64,
    pub z: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub l: f64,
    pub a: f64,
    pub b: f64,
}

pub fn xyz_to_lab(c: &Rec1) -> Rec2 {
    let ref_y: f64 = 100.0_f64;
    let ref_z: f64 = 108.883_f64;
    let ref_x: f64 = 95.047_f64;
    let mut y: f64 = c.y / ref_y;
    let mut z: f64 = c.z / ref_z;
    let mut x: f64 = c.x / ref_x;
    if x > 0.008856_f64 {
        x = js_pow(x, 1.0_f64 / 3.0_f64);
    } else {
        x = (7.787_f64 * x) + (16.0_f64 / 116.0_f64);
    }
    if y > 0.008856_f64 {
        y = js_pow(y, 1.0_f64 / 3.0_f64);
    } else {
        y = (7.787_f64 * y) + (16.0_f64 / 116.0_f64);
    }
    if z > 0.008856_f64 {
        z = js_pow(z, 1.0_f64 / 3.0_f64);
    } else {
        z = (7.787_f64 * z) + (16.0_f64 / 116.0_f64);
    }
    let l: f64 = (116.0_f64 * y) - 16.0_f64;
    let a: f64 = 500.0_f64 * (x - y);
    let b: f64 = 200.0_f64 * (y - z);
    Rec2 { l, a, b }
}
