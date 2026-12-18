#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn is_surrogate_pair_start(char_code: f64) -> bool {
    char_code >= 55296.0_f64 && char_code <= 56319.0_f64
}
