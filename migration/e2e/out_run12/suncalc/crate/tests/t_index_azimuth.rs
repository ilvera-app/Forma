// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_azimuth() {
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0x407214140d5e0000u64),
        f64::from_bits(0x405d000000000000u64),
        f64::from_bits(0x407c600000000000u64),
    );
    let want = f64::from_bits(0x407677664b2383f4u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0xc049d9999999999au64),
        f64::from_bits(0x41f0000000000000u64),
        f64::from_bits(0xc01c000000000000u64),
    );
    let want = f64::from_bits(0x4048ed45f600e860u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0x408f400000000000u64),
        f64::from_bits(0x4024000000000000u64),
        f64::from_bits(0x4052d9999999999au64),
    );
    let want = f64::from_bits(0x4072236afd8a0318u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0x4060600000000000u64),
        f64::from_bits(0x4057466666666666u64),
        f64::from_bits(0x3fb999999999999au64),
    );
    let want = f64::from_bits(0x404b5e15fcdfcab0u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0x40029d9680c00000u64),
        f64::from_bits(0x3ff0000000000000u64),
        f64::from_bits(0x411d203b78535c9eu64),
    );
    let want = f64::from_bits(0x4073d34ff7d9a416u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0xc098700000000000u64),
        f64::from_bits(0xc1e0000000000000u64),
        f64::from_bits(0x4076400000000000u64),
    );
    let want = f64::from_bits(0x406c3ca5b812cac4u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0xc0f0da61b85d6616u64),
        f64::from_bits(0x4011df46a2529d39u64),
        f64::from_bits(0xbfd9c1359da25accu64),
    );
    let want = f64::from_bits(0x40659c1c57571f88u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::azimuth(
        f64::from_bits(0xc0d9d07bbdac14b7u64),
        f64::from_bits(0x3f9311d1c43d0367u64),
        f64::from_bits(0xbfd9c135a9c5b5eau64),
    );
    let want = f64::from_bits(0x406024a832504860u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
