// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use color_diff_rs::*;

#[test]
fn recorded_radians() {
    let got = color_diff_rs::diff::radians(f64::from_bits(0x403e000000000000u64));
    let want = f64::from_bits(0x3fe0c152382d7365u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::radians(f64::from_bits(0x4008000000000000u64));
    let want = f64::from_bits(0x3faacee9f37bebd6u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::radians(f64::from_bits(0x4060f5698cd60000u64));
    let want = f64::from_bits(0x4002f16772786bdcu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::radians(f64::from_bits(0x406761fd89780000u64));
    let want = f64::from_bits(0x400a1e6a59a994f5u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::radians(f64::from_bits(0x404f800000000000u64));
    let want = f64::from_bits(0x3ff197c987c952c4u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::radians(f64::from_bits(0x8000000000000000u64));
    let want = f64::from_bits(0x8000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::radians(f64::from_bits(0x403a000000000000u64));
    let want = f64::from_bits(0x3fdd0ad2c7c63f7du64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::radians(f64::from_bits(0x4056800000000000u64));
    let want = f64::from_bits(0x3ff921fb54442d18u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
