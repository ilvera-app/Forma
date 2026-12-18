// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use ngeohash_rs::*;

#[test]
fn recorded_ensure_valid_lon() {
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x4020000000000000u64));
    let want = f64::from_bits(0x4020000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x4008000000000000u64));
    let want = f64::from_bits(0x4008000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x4060f5698cd60000u64));
    let want = f64::from_bits(0x4060f5698cd60000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x406761fd89780000u64));
    let want = f64::from_bits(0xc0659e0276880000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x4031000000000000u64));
    let want = f64::from_bits(0x4031000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x8000000000000000u64));
    let want = f64::from_bits(0x8000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x403a000000000000u64));
    let want = f64::from_bits(0x403a000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::ensure_valid_lon(f64::from_bits(0x4056800000000000u64));
    let want = f64::from_bits(0x4056800000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
