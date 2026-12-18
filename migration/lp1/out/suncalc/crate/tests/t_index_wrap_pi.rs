// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_wrap_pi() {
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x4032000000000000u64));
    let want = f64::from_bits(0xbfeb2f8fe6643a40u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x4008000000000000u64));
    let want = f64::from_bits(0x4008000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x4060f5698cd60000u64));
    let want = f64::from_bits(0xc0047ccf4637c000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x406761fd89780000u64));
    let want = f64::from_bits(0xbff6ef0ac3f52300u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x4080c80000000000u64));
    let want = f64::from_bits(0x40076f1a0aba0e00u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x8000000000000000u64));
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x403a000000000000u64));
    let want = f64::from_bits(0x3febc095777a5d00u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::wrap_pi(f64::from_bits(0x4056800000000000u64));
    let want = f64::from_bits(0x40004882c88b1160u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
