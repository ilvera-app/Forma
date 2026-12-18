#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn observer_angle(height: f64) -> f64 {
    ((-2.076_f64) * height.sqrt()) / 60.0_f64
}
