#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn serialize(value: f64) -> S {
    js_num_to_str(value)
}
