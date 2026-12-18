// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use fast_diff_rs::*;

#[test]
fn recorded_starts_with_pair_end() {
    assert_eq!(fast_diff_rs::diff::starts_with_pair_end(&[97u16]), false);
    assert_eq!(fast_diff_rs::diff::starts_with_pair_end(&[91u16]), false);
    assert_eq!(fast_diff_rs::diff::starts_with_pair_end(&[]), false);
    assert_eq!(
        fast_diff_rs::diff::starts_with_pair_end(&[56832u16, 55357u16]),
        true
    );
}
