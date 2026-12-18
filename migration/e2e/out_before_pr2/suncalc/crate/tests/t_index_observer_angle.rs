// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_observer_angle() {
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x0000000000000000u64));
    let want = f64::from_bits(0x8000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x40717776c8b43958u64));
    let want = f64::from_bits(0xbfe282642ae8c11au64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x4066800000000000u64));
    let want = f64::from_bits(0xbfddb5944389453au64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x408e880000000000u64));
    let want = f64::from_bits(0xbff14dcabc965ef3u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x4085c00000000000u64));
    let want = f64::from_bits(0xbfed35bec4dd7adau64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x41f0000000000000u64));
    let want = f64::from_bits(0xc0a1b71758e21965u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x4059000000000000u64));
    let want = f64::from_bits(0xbfd624dd2f1a9fbfu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::observer_angle(f64::from_bits(0x4076400000000000u64));
    let want = f64::from_bits(0xbfe4e3fedfbf6b91u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
