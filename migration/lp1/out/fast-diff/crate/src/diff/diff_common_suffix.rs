#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn diff_common_suffix(text1: &[u16], text2: &[u16]) -> f64 {
    if (!(!(text1.to_vec()).is_empty()) || !(!(text2.to_vec()).is_empty()))
        || (s_slice(text1, -1.0_f64, None) != s_slice(text2, -1.0_f64, None))
    {
        {
            return 0.0_f64;
        }
    }
    let mut pointermin: f64 = 0.0_f64;
    let mut pointermax: f64 = js_min(s_len(text1), s_len(text2));
    let mut pointermid: f64 = pointermax;
    let mut pointerend: f64 = 0.0_f64;
    'l0: while pointermin < pointermid {
        {
            if s_substring(
                text1,
                s_len(text1) - pointermid,
                Some(s_len(text1) - pointerend),
            ) == s_substring(
                text2,
                s_len(text2) - pointermid,
                Some(s_len(text2) - pointerend),
            ) {
                {
                    pointermin = pointermid;
                    pointerend = pointermin;
                }
            } else {
                {
                    pointermax = pointermid;
                }
            }
            pointermid = (((pointermax - pointermin) / 2.0_f64) + pointermin).floor();
        }
    }
    if is_surrogate_pair_end(s_code_at(text1, s_len(text1) - pointermid)) {
        {
            pointermid -= 1.0;
        }
    }
    pointermid
}

pub fn is_surrogate_pair_end(char_code: f64) -> bool {
    char_code >= 56320.0_f64 && char_code <= 57343.0_f64
}
