#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn diff_common_overlap_(text1: &[u16], text2: &[u16]) -> f64 {
    let mut text1: S = text1.to_vec();
    let mut text2: S = text2.to_vec();
    let mut pattern: S;
    let mut found: f64;
    let text1_length: f64 = s_len(&text1);
    let text2_length: f64 = s_len(&text2);
    if (text1_length == 0.0_f64) || (text2_length == 0.0_f64) {
        {
            return 0.0_f64;
        }
    }
    if text1_length > text2_length {
        {
            text1 = s_substring(&text1, text1_length - text2_length, None);
        }
    } else {
        if text1_length < text2_length {
            {
                text2 = s_substring(&text2, 0.0_f64, Some(text1_length));
            }
        }
    }
    let text_length: f64 = js_min(text1_length, text2_length);
    if text1.clone() == text2.clone() {
        {
            return text_length;
        }
    }
    let mut best: f64 = 0.0_f64;
    let mut length: f64 = 1.0_f64;
    loop {
        {
            pattern = s_substring(&text1, text_length - length, None);
            found = s_index_of(&text2, &pattern);
            if found == (-1.0_f64) {
                {
                    return best;
                }
            }
            length += found;
            if (found == 0.0_f64)
                || (s_substring(&text1, text_length - length, None)
                    == s_substring(&text2, 0.0_f64, Some(length)))
            {
                {
                    best = length;
                    length += 1.0;
                }
            }
        }
    }
}
