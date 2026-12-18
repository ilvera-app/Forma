// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use fast_diff_rs::*;

#[test]
fn recorded_diff_common_prefix() {
    let got = fast_diff_rs::diff::diff_common_prefix(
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
    let got = fast_diff_rs::diff::diff_common_prefix(&[91u16, 92u16], &[114u16]);
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = fast_diff_rs::diff::diff_common_prefix(&[63u16], &[93u16, 115u16]);
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = fast_diff_rs::diff::diff_common_prefix(&[110u16], &[110u16]);
    let want = f64::from_bits(0x3ff0000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got =
        fast_diff_rs::diff::diff_common_prefix(&[45u16, 63u16, 57u16], &[45u16, 63u16, 57u16]);
    let want = f64::from_bits(0x4008000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = fast_diff_rs::diff::diff_common_prefix(&[160u16, 97u16], &[160u16, 97u16]);
    let want = f64::from_bits(0x4000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
