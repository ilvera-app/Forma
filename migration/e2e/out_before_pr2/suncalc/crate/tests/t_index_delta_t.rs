// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_delta_t() {
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x4032000000000000u64));
    let want = f64::from_bits(0x404ff02bdc4826bfu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x4008000000000000u64));
    let want = f64::from_bits(0x404fee6e60557e8du64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x4060f5698cd60000u64));
    let want = f64::from_bits(0x404ffcee4086c3b9u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x406761fd89780000u64));
    let want = f64::from_bits(0x405001022f8df12bu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x4080c80000000000u64));
    let want = f64::from_bits(0x40500eb8310b46a6u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x8000000000000000u64));
    let want = f64::from_bits(0x404fee147ae147aeu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x403a000000000000u64));
    let want = f64::from_bits(0x404ff116bbd681d3u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::delta_t(f64::from_bits(0x4056800000000000u64));
    let want = f64::from_bits(0x404ff82a2d3d671fu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
