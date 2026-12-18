#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn r(name: &[u16], unit: &[u16]) -> S {
    s_cat(
        &s_cat(
            &s_cat(&s_cat(&s_lit("((?<"), name), &s_lit(">-?\\d*[\\.,]?\\d+)")),
            unit,
        ),
        &s_lit(")?"),
    )
}
