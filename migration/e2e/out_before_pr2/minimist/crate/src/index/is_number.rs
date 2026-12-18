#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn is_number(x: &[u16]) -> bool {
    if s_lit("string") == s_lit("number") {
        {
            return true;
        }
    }
    if re_test(&re_lit(&s_lit("^0x[0-9a-f]+$"), "i"), x) {
        {
            return true;
        }
    }
    re_test(
        &re_lit(
            &vec![
                94u16, 91u16, 45u16, 43u16, 93u16, 63u16, 40u16, 63u16, 58u16, 92u16, 100u16,
                43u16, 40u16, 63u16, 58u16, 92u16, 46u16, 92u16, 100u16, 42u16, 41u16, 63u16,
                124u16, 92u16, 46u16, 92u16, 100u16, 43u16, 41u16, 40u16, 101u16, 91u16, 45u16,
                43u16, 93u16, 63u16, 92u16, 100u16, 43u16, 41u16, 63u16, 36u16,
            ],
            "",
        ),
        x,
    )
}
