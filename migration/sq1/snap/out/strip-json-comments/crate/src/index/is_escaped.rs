#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn is_escaped(json_string: &[u16], quote_position: f64) -> bool {
    let mut index: f64 = quote_position - 1.0_f64;
    let mut backslash_count: f64 = 0.0_f64;
    while s_index(json_string, index) == Some(vec![92u16]) {
        {
            index -= 1.0_f64;
            backslash_count += 1.0_f64;
        }
    }
    truthy_num(backslash_count % 2.0_f64)
}
