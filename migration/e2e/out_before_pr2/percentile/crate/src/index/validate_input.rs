#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn validate_input(ps: &[f64]) -> Vec<S> {
    {
        let f = |mut errors: Vec<S>, p: f64| -> Vec<S> {
            if (p).is_nan() {
                {
                    errors.push(nan_error(p));
                }
            } else {
                if p < 0.0_f64 {
                    {
                        errors.push(less_than_zero_error(p));
                    }
                } else {
                    if p > 100.0_f64 {
                        {
                            errors.push(greater_than_hundred_error(p));
                        }
                    }
                }
            }
            errors.clone()
        };
        let mut acc: Vec<S> = vec![];
        for x in (ps).iter().cloned() {
            acc = f(acc, x);
        }
        acc
    }
}

pub fn nan_error(p: f64) -> S {
    s_cat(
        &s_cat(
            &s_cat(
                &s_cat(
                    &vec![
                        69u16, 120u16, 112u16, 101u16, 99u16, 116u16, 32u16, 112u16, 101u16,
                        114u16, 99u16, 101u16, 110u16, 116u16, 105u16, 108u16, 101u16, 32u16,
                        116u16, 111u16, 32u16, 98u16, 101u16, 32u16, 97u16, 32u16, 110u16, 117u16,
                        109u16, 98u16, 101u16, 114u16, 32u16, 98u16, 117u16, 116u16, 32u16, 103u16,
                        105u16, 118u16, 101u16, 110u16, 32u16, 34u16,
                    ],
                    &js_num_to_str(p),
                ),
                &vec![
                    34u16, 32u16, 97u16, 110u16, 100u16, 32u16, 105u16, 116u16, 115u16, 32u16,
                    116u16, 121u16, 112u16, 101u16, 32u16, 105u16, 115u16, 32u16, 34u16,
                ],
            ),
            &s_lit("number"),
        ),
        &[34u16, 46u16],
    )
}

pub fn less_than_zero_error(p: f64) -> S {
    s_cat(
        &s_cat(
            &s_cat(
                &s_cat(
                    &vec![
                        69u16, 120u16, 112u16, 101u16, 99u16, 116u16, 32u16, 112u16, 101u16,
                        114u16, 99u16, 101u16, 110u16, 116u16, 105u16, 108u16, 101u16, 32u16,
                        116u16, 111u16, 32u16, 98u16, 101u16, 32u16, 62u16, 61u16, 32u16, 48u16,
                        32u16, 98u16, 117u16, 116u16, 32u16, 103u16, 105u16, 118u16, 101u16,
                        110u16, 32u16, 34u16,
                    ],
                    &js_num_to_str(p),
                ),
                &vec![
                    34u16, 32u16, 97u16, 110u16, 100u16, 32u16, 105u16, 116u16, 115u16, 32u16,
                    116u16, 121u16, 112u16, 101u16, 32u16, 105u16, 115u16, 32u16, 34u16,
                ],
            ),
            &s_lit("number"),
        ),
        &[34u16, 46u16],
    )
}

pub fn greater_than_hundred_error(p: f64) -> S {
    s_cat(
        &s_cat(
            &s_cat(
                &s_cat(
                    &vec![
                        69u16, 120u16, 112u16, 101u16, 99u16, 116u16, 32u16, 112u16, 101u16,
                        114u16, 99u16, 101u16, 110u16, 116u16, 105u16, 108u16, 101u16, 32u16,
                        116u16, 111u16, 32u16, 98u16, 101u16, 32u16, 60u16, 61u16, 32u16, 49u16,
                        48u16, 48u16, 32u16, 98u16, 117u16, 116u16, 32u16, 103u16, 105u16, 118u16,
                        101u16, 110u16, 32u16, 34u16,
                    ],
                    &js_num_to_str(p),
                ),
                &vec![
                    34u16, 32u16, 97u16, 110u16, 100u16, 32u16, 105u16, 116u16, 115u16, 32u16,
                    116u16, 121u16, 112u16, 101u16, 32u16, 105u16, 115u16, 32u16, 34u16,
                ],
            ),
            &s_lit("number"),
        ),
        &[34u16, 46u16],
    )
}
