// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use color_diff_rs::*;

#[test]
fn recorded_hp_f() {
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0x403e000000000000u64),
        f64::from_bits(0x4008000000000000u64),
    );
    let want = f64::from_bits(0x40551285a45c6b55u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0x4060f5698cd60000u64),
        f64::from_bits(0x406761fd89780000u64),
    );
    let want = f64::from_bits(0x4041f9d9b33e9619u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0x404f800000000000u64),
        f64::from_bits(0x8000000000000000u64),
    );
    let want = f64::from_bits(0x4056800000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0x403a000000000000u64),
        f64::from_bits(0x4056800000000000u64),
    );
    let want = f64::from_bits(0x40301d08fa31e37cu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0x4050000000000000u64),
        f64::from_bits(0x4014000000000000u64),
    );
    let want = f64::from_bits(0x4055621a10e15364u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0x8000000000000000u64),
        f64::from_bits(0x4079700000000000u64),
    );
    let want = f64::from_bits(0x8000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0xc076000000000000u64),
        f64::from_bits(0x40620b29b9960000u64),
    );
    let want = f64::from_bits(0x407244c32ade1de4u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = color_diff_rs::diff::hp_f(
        f64::from_bits(0x4000000000000000u64),
        f64::from_bits(0xc071014880700000u64),
    );
    let want = f64::from_bits(0x40667285d9f047e9u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
