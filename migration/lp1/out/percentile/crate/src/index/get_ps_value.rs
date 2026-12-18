#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn get_ps_value(p: f64, list: &[u16]) -> Option<S> {
    if p == 0.0_f64 {
        return s_index(list, 0.0_f64);
    }
    let k_index: f64 = (s_len(list) * (p / 100.0_f64)).ceil() - 1.0_f64;
    s_index(list, k_index)
}
