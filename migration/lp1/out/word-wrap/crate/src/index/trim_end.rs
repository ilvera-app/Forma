#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn trim_end(str: &[u16]) -> S {
    let mut last_char_pos: f64 = s_len(str) - 1.0_f64;
    let mut last_char: Option<S> = s_index(str, last_char_pos);
    'l0: while (last_char.clone() == Some(s_lit(" "))) || (last_char.clone() == Some(vec![9u16])) {
        {
            last_char = s_index(str, {
                last_char_pos -= 1.0;
                last_char_pos
            });
        }
    }
    s_substring(str, 0.0_f64, Some(last_char_pos + 1.0_f64))
}
