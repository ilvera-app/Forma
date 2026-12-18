#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn ensure_valid_lon(lon: f64) -> f64 {
    if lon > C_MAX_LON {
        return C_MIN_LON + (lon % C_MAX_LON);
    }
    if lon < C_MIN_LON {
        return C_MAX_LON + (lon % C_MAX_LON);
    }
    lon
}

const C_MAX_LON: f64 = 180.0_f64;

const C_MIN_LON: f64 = (-180.0_f64);
