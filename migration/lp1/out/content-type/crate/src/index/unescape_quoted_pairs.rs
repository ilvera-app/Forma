#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn unescape_quoted_pairs(str: &[u16], mut start: f64, end: f64) -> S {
    let mut result: S = s_lit("");
    {
        let mut index: f64 = start;
        'l0: while index < end {
            {
                if s_code_at(str, index) == C_BSLASH {
                    {
                        result = s_cat(&result, &s_slice(str, start, Some(index)));
                        start = {
                            index += 1.0;
                            index
                        };
                    }
                }
            }
            index += 1.0;
        }
    }
    s_cat(&result, &s_slice(str, start, Some(end)))
}

const C_BSLASH: f64 = 92.0_f64;
