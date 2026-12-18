#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn ends_with_pair_start(str: &[u16]) -> bool {
    is_surrogate_pair_start(s_code_at(str, s_len(str) - 1.0_f64))
}

pub fn is_surrogate_pair_start(char_code: f64) -> bool {
    char_code >= 55296.0_f64 && char_code <= 56319.0_f64
}
