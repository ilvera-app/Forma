#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn four_hex_escape(hex: &[u16]) -> S {
    s_cat(
        &vec![92u16, 117u16],
        &s_slice(&s_cat(&s_lit("0000"), hex), -4.0_f64, None),
    )
}
