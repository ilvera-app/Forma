#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn ensure_valid_lat(lat: f64) -> f64 {
    if lat > C_MAX_LAT {
        return C_MAX_LAT;
    }
    if lat < C_MIN_LAT {
        return C_MIN_LAT;
    }
    lat
}

const C_MAX_LAT: f64 = 90.0_f64;

const C_MIN_LAT: f64 = (-90.0_f64);
