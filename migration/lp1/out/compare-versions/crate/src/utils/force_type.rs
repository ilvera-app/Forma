#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn force_type(a: &[u16], b: &[u16]) -> Vec<S> {
    if (s_lit("string") != s_lit("string")) {
        vec![a.to_vec(), b.to_vec()]
    } else {
        vec![a.to_vec(), b.to_vec()]
    }
}
