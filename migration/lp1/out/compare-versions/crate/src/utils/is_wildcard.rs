#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn is_wildcard(s_: &[u16]) -> bool {
    (((s_.to_vec() == s_lit("*")) || (s_.to_vec() == s_lit("x"))) || (s_.to_vec() == s_lit("X")))
}
