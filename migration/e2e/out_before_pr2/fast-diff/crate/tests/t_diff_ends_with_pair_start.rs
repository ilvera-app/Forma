// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use fast_diff_rs::*;

#[test]
fn recorded_ends_with_pair_start() {
    assert_eq!(fast_diff_rs::diff::ends_with_pair_start(&[233u16]), false);
    assert_eq!(
        fast_diff_rs::diff::ends_with_pair_start(&[45u16, 101u16, 101u16]),
        false
    );
    assert_eq!(
        fast_diff_rs::diff::ends_with_pair_start(&[
            117u16, 110u16, 98u16, 94u16, 90u16, 97u16, 94u16, 94u16
        ]),
        false
    );
    assert_eq!(fast_diff_rs::diff::ends_with_pair_start(&[56319u16]), true);
}
