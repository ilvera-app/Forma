// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_altitude() {
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0x407214140d5e0000u64),
        f64::from_bits(0x405d000000000000u64),
        f64::from_bits(0x407c600000000000u64),
    );
    let want = f64::from_bits(0x3fd1c68fc51e2818u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0xc098700000000000u64),
        f64::from_bits(0xc1e0000000000000u64),
        f64::from_bits(0x4076400000000000u64),
    );
    let want = f64::from_bits(0xbff31459b42d8788u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0xc0f0da61b85d6616u64),
        f64::from_bits(0x4011df46a2529d39u64),
        f64::from_bits(0xbfd9c1359da25accu64),
    );
    let want = f64::from_bits(0x3fe4a5040c833804u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0xc0d9d07bbdac14b7u64),
        f64::from_bits(0x3f9311d1c43d0367u64),
        f64::from_bits(0xbfd9c135a9c5b5eau64),
    );
    let want = f64::from_bits(0x3febe9aff5b87390u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0xc0f0da605259b232u64),
        f64::from_bits(0xc02ee46f9793ccc3u64),
        f64::from_bits(0xbfd9bad23dbc922eu64),
    );
    let want = f64::from_bits(0x3ff56d2ac347651bu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0xc0f0681e8f70f243u64),
        f64::from_bits(0xbf91df46a2529d39u64),
        f64::from_bits(0xbfd9c1359c2f9fefu64),
    );
    let want = f64::from_bits(0xbff23b27f59c2be8u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0xc0f0da6395e62dfdu64),
        f64::from_bits(0x3fd1df46a2529d39u64),
        f64::from_bits(0xbfd9c1359d0fa019u64),
    );
    let want = f64::from_bits(0xbff72860f29e2bedu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::altitude(
        f64::from_bits(0xc0f0da3168fcc583u64),
        f64::from_bits(0xc0036876b445b6bcu64),
        f64::from_bits(0xbfd9c135a6fd98edu64),
    );
    let want = f64::from_bits(0xbfdcf945529da5e1u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
