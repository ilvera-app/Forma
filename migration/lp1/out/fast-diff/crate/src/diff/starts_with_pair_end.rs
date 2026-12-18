#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn starts_with_pair_end(str: &[u16]) -> bool {
    is_surrogate_pair_end(s_code_at(str, 0.0_f64))
}

pub fn is_surrogate_pair_end(char_code: f64) -> bool {
    char_code >= 56320.0_f64 && char_code <= 57343.0_f64
}
