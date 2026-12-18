// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use suncalc_rs::*;

#[test]
fn recorded_astro_refraction() {
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x4032000000000000u64));
    let want = f64::from_bits(0xbf311a5472be943fu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x4008000000000000u64));
    let want = f64::from_bits(0xbf612ce745cbdf64u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x4060f5698cd60000u64));
    let want = f64::from_bits(0x3f3da2970b6af01bu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x406761fd89780000u64));
    let want = f64::from_bits(0xbf058472fb4cb6c3u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x4080c80000000000u64));
    let want = f64::from_bits(0xbf568c5b85c667d7u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x8000000000000000u64));
    let want = f64::from_bits(0x3f814c7f6b522388u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x403a000000000000u64));
    let want = f64::from_bits(0x3f307de8ef6c1bb9u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = suncalc_rs::index::astro_refraction(f64::from_bits(0x4056800000000000u64));
    let want = f64::from_bits(0xbf237e34e165fdc7u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
