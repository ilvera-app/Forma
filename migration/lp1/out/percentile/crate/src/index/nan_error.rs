#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn nan_error(p: &[u16]) -> S {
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
                    p,
                ),
                &vec![
                    34u16, 32u16, 97u16, 110u16, 100u16, 32u16, 105u16, 116u16, 115u16, 32u16,
                    116u16, 121u16, 112u16, 101u16, 32u16, 105u16, 115u16, 32u16, 34u16,
                ],
            ),
            &s_lit("string"),
        ),
        &vec![34u16, 46u16],
    )
}
