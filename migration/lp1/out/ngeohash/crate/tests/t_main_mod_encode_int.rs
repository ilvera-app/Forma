// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use ngeohash_rs::*;

#[test]
fn recorded_encode_int() {
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x4020000000000000u64),
        f64::from_bits(0x4008000000000000u64),
        f64::from_bits(0x4060f5698cd60000u64),
    );
    let want = f64::from_bits(0x486809a38109a381u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x406761fd89780000u64),
        f64::from_bits(0x4031000000000000u64),
        f64::from_bits(0x8000000000000000u64),
    );
    let want = f64::from_bits(0x432abeaaefbeaaeeu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x403a000000000000u64),
        f64::from_bits(0x4056800000000000u64),
        f64::from_bits(0x4033000000000000u64),
    );
    let want = f64::from_bits(0x4119d75c00000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x4014000000000000u64),
        f64::from_bits(0x8000000000000000u64),
        f64::from_bits(0x4079700000000000u64),
    );
    let want = f64::from_bits(0x594aafeafeafeafeu64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x4070000000000000u64),
        f64::from_bits(0xc076000000000000u64),
        f64::from_bits(0x40620b29b9960000u64),
    );
    let want = f64::from_bits(0x48e5555555555555u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x4000000000000000u64),
        f64::from_bits(0xc071014880700000u64),
        f64::from_bits(0xc062600000000000u64),
    );
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x4010000000000000u64),
        f64::from_bits(0xc048800000000000u64),
        f64::from_bits(0x4014000000000000u64),
    );
    let want = f64::from_bits(0x4028000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = ngeohash_rs::main_mod::encode_int(
        f64::from_bits(0x0000000000000000u64),
        f64::from_bits(0x4056400000000000u64),
        f64::from_bits(0x4071f8e9ce2e0000u64),
    );
    let want = f64::from_bits(0x51e3ffeebaffeebau64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
