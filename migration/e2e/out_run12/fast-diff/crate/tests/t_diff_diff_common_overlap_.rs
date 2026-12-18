// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use fast_diff_rs::*;

#[test]
fn recorded_diff_common_overlap_() {
    let got = fast_diff_rs::diff::diff_common_overlap_(
        &[45u16, 101u16, 101u16],
        &[117u16, 110u16, 98u16, 94u16, 90u16, 97u16, 94u16, 94u16],
    );
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = fast_diff_rs::diff::diff_common_overlap_(&[91u16, 92u16], &[114u16]);
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = fast_diff_rs::diff::diff_common_overlap_(&[63u16], &[93u16, 115u16]);
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = fast_diff_rs::diff::diff_common_overlap_(
        &[
            13u16, 62u16, 46u16, 10u16, 13u16, 10u16, 10u16, 10u16, 13u16, 10u16, 46u16, 13u16,
            47u16, 36u16, 55357u16, 56832u16, 97u16, 36u16, 115u16, 13u16, 47u16, 36u16, 55357u16,
            56832u16, 97u16, 10u16, 10u16,
        ],
        &[10u16, 10u16, 10u16, 10u16],
    );
    let want = f64::from_bits(0x4000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got =
        fast_diff_rs::diff::diff_common_overlap_(&[45u16, 63u16, 57u16], &[45u16, 63u16, 57u16]);
    let want = f64::from_bits(0x4008000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
