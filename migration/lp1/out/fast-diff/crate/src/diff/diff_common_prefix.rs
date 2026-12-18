#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn diff_common_prefix(text1: &[u16], text2: &[u16]) -> f64 {
    if (!(!(text1.to_vec()).is_empty()) || !(!(text2.to_vec()).is_empty()))
        || (s_char_at(text1, 0.0_f64) != s_char_at(text2, 0.0_f64))
    {
        {
            return 0.0_f64;
        }
    }
    let mut pointermin: f64 = 0.0_f64;
    let mut pointermax: f64 = js_min(s_len(text1), s_len(text2));
    let mut pointermid: f64 = pointermax;
    let mut pointerstart: f64 = 0.0_f64;
    'l0: while pointermin < pointermid {
        {
            if s_substring(text1, pointerstart, Some(pointermid))
                == s_substring(text2, pointerstart, Some(pointermid))
            {
                {
                    pointermin = pointermid;
                    pointerstart = pointermin;
                }
            } else {
                {
                    pointermax = pointermid;
                }
            }
            pointermid = (((pointermax - pointermin) / 2.0_f64) + pointermin).floor();
        }
    }
    if is_surrogate_pair_start(s_code_at(text1, pointermid - 1.0_f64)) {
        {
            pointermid -= 1.0;
        }
    }
    pointermid
}

pub fn is_surrogate_pair_start(char_code: f64) -> bool {
    char_code >= 55296.0_f64 && char_code <= 56319.0_f64
}
