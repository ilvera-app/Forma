// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use color_diff_rs::*;

#[test]
fn recorded_degrees() {
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x403e000000000000u64));
    let want = f64::from_bits(0x409adb7e58bd85d8u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x4008000000000000u64));
    let want = f64::from_bits(0x40657c6513cad17au64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x4060f5698cd60000u64));
    let want = f64::from_bits(0x40be5d44d156b6f8u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x406761fd89780000u64));
    let want = f64::from_bits(0x40c4eeeff08d66bdu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x404f800000000000u64));
    let want = f64::from_bits(0x40ac3344a9fa32f0u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x8000000000000000u64));
    let want = f64::from_bits(0x8000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x403a000000000000u64));
    let want = f64::from_bits(0x409746c2d5710d9au64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::degrees(f64::from_bits(0x4056800000000000u64));
    let want = f64::from_bits(0x40b4249ec28e2462u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
