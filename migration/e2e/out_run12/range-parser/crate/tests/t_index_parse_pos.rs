// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use range_parser_rs::*;

#[test]
fn recorded_parse_pos() {
    let got = range_parser_rs::index::parse_pos(
        &[43u16, 45u16],
        f64::from_bits(0x8000000000000000u64),
        f64::from_bits(0x403a000000000000u64),
    );
    let want = f64::from_bits(0x7ff8000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = range_parser_rs::index::parse_pos(
        &[38u16],
        f64::from_bits(0xc06807bea4aa0000u64),
        f64::from_bits(0x406ee95ec9c00000u64),
    );
    let want = f64::from_bits(0x7ff8000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = range_parser_rs::index::parse_pos(
        &[
            62u16, 44u16, 99u16, 10u16, 95u16, 62u16, 9u16, 32u16, 44u16, 64u16, 90u16, 92u16,
        ],
        f64::from_bits(0x4040800000000000u64),
        f64::from_bits(0xc070100000000000u64),
    );
    let want = f64::from_bits(0x0000000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
