// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_solar_transit() {
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0x40717776c8b43958u64),
        f64::from_bits(0x4066800000000000u64),
    );
    let want = f64::from_bits(0x40717a3b1d6f6737u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0x4085c00000000000u64),
        f64::from_bits(0x41f0000000000000u64),
    );
    let want = f64::from_bits(0x4085bc8ac539e6e7u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0xc1e0000000000000u64),
        f64::from_bits(0x4076400000000000u64),
    );
    let want = f64::from_bits(0xc1e000000010d684u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0x4018000000000000u64),
        f64::from_bits(0x4014000000000000u64),
    );
    let want = f64::from_bits(0x4017331892a5d590u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0x4076400000000000u64),
        f64::from_bits(0x4340000000000000u64),
    );
    let want = f64::from_bits(0x40764a2f9836e4e4u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0xc073800000000000u64),
        f64::from_bits(0x40bb5c0000000000u64),
    );
    let want = f64::from_bits(0xc073844f9d6c0cb7u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0x407214140d5e0000u64),
        f64::from_bits(0x405d000000000000u64),
    );
    let want = f64::from_bits(0x4072173ab02f33abu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::solar_transit(
        f64::from_bits(0x407c600000000000u64),
        f64::from_bits(0x4014000000000000u64),
    );
    let want = f64::from_bits(0x407c5cc84507255bu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
