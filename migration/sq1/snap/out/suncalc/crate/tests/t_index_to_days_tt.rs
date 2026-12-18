// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_to_days_tt() {
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0x0000000000000000u64));
    let want = f64::from_bits(0x3f483830e8c62f8bu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0x40717776c8b43958u64));
    let want = f64::from_bits(0x40717779d26ad3c4u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0x4066800000000000u64));
    let want = f64::from_bits(0x4066800611b2faa3u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0x408e880000000000u64));
    let want = f64::from_bits(0x408e880186be3430u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0x4085c00000000000u64));
    let want = f64::from_bits(0x4085c001862d8813u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0x41f0000000000000u64));
    let want = f64::from_bits(0x41f004e269832128u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0x4059000000000000u64));
    let want = f64::from_bits(0x4059000c2052d9f2u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::to_days_tt(f64::from_bits(0xc06c800000000000u64));
    let want = f64::from_bits(0xc06c7ff9f7997772u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
