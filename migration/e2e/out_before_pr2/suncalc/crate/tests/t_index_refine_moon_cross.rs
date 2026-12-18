// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_refine_moon_cross() {
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0xbfe0000000000000u64),
        f64::from_bits(0x4076400000000000u64),
        f64::from_bits(0x4340000000000000u64),
    );
    let want = f64::from_bits(0xc217609976dbd5c2u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0x4073f00000000000u64),
        f64::from_bits(0x41e0000000000000u64),
        f64::from_bits(0x8000000000000000u64),
    );
    let want = f64::from_bits(0xc141ca107506f8fdu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0x407214140d5e0000u64),
        f64::from_bits(0x405d000000000000u64),
        f64::from_bits(0x407c600000000000u64),
    );
    let want = f64::from_bits(0x41a9e51dfab45538u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0x40c6c14000000000u64),
        f64::from_bits(0x407b800000000000u64),
        f64::from_bits(0x4056800000000000u64),
    );
    let want = f64::from_bits(0xc18717fc15a95e96u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0x40c3a38000000000u64),
        f64::from_bits(0x4024000000000000u64),
        f64::from_bits(0x0000000000000000u64),
    );
    let want = f64::from_bits(0xc0d0a21170ae070fu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0x4049000000000000u64),
        f64::from_bits(0x4014000000000000u64),
        f64::from_bits(0x4056800000000000u64),
    );
    let want = f64::from_bits(0x41a299a77a5f143bu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0xc031000000000000u64),
        f64::from_bits(0x4028b0a3d70a3d71u64),
        f64::from_bits(0x4035ccccccccccccu64),
    );
    let want = f64::from_bits(0xc1546ceea5f89d4du64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::refine_moon_cross(
        f64::from_bits(0xc0021d44a4600000u64),
        f64::from_bits(0x4055b9999999999au64),
        f64::from_bits(0x41e0000000000000u64),
    );
    let want = f64::from_bits(0x417101971a4eefc5u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
