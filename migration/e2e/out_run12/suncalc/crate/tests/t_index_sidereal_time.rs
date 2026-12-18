// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_sidereal_time() {
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0x4032000000000000u64),
        f64::from_bits(0x4008000000000000u64),
    );
    let want = f64::from_bits(0x405cd353197c9693u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0x4060f5698cd60000u64),
        f64::from_bits(0x406761fd89780000u64),
    );
    let want = f64::from_bits(0x408504cec570125du64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0x4080c80000000000u64),
        f64::from_bits(0x8000000000000000u64),
    );
    let want = f64::from_bits(0x40aa786820292c22u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0x403a000000000000u64),
        f64::from_bits(0x4056800000000000u64),
    );
    let want = f64::from_bits(0x4053ad1f9187158eu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0x4080480000000000u64),
        f64::from_bits(0x4014000000000000u64),
    );
    let want = f64::from_bits(0x40a9a4cb58a88432u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0x8000000000000000u64),
        f64::from_bits(0x4079700000000000u64),
    );
    let want = f64::from_bits(0xc07921ae3d26c1c8u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0xc066800000000000u64),
        f64::from_bits(0x7ff0000000000000u64),
    );
    let want = f64::from_bits(0xfff0000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::sidereal_time(
        f64::from_bits(0xc076000000000000u64),
        f64::from_bits(0x40620b29b9960000u64),
    );
    let want = f64::from_bits(0xc0a26a61884ca6d1u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
