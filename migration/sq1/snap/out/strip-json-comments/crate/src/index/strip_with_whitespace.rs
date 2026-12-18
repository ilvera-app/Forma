#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn strip_with_whitespace(string: &[u16], start: f64, end: f64) -> S {
    re_replace(
        &re_lit(
            &[
                91u16, 94u16, 92u16, 116u16, 92u16, 110u16, 92u16, 114u16, 32u16, 93u16,
            ],
            "g",
        ),
        &s_slice(string, start, Some(end)),
        &s_lit(" "),
    )
}
