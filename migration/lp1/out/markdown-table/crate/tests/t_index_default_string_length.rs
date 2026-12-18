// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use markdown_table_rs::*;

#[test]
fn recorded_default_string_length() {
    let got = markdown_table_rs::index::default_string_length(&[233u16]);
    let want = f64::from_bits(0x3ff0000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = markdown_table_rs::index::default_string_length(&[116u16, 110u16, 110u16]);
    let want = f64::from_bits(0x4008000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = markdown_table_rs::index::default_string_length(&[
        115u16, 47u16, 114u16, 106u16, 103u16, 99u16, 106u16, 101u16,
    ]);
    let want = f64::from_bits(0x4020000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = markdown_table_rs::index::default_string_length(&[
        108u16, 101u16, 110u16, 103u16, 116u16, 104u16, 47u16,
    ]);
    let want = f64::from_bits(0x401c000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = markdown_table_rs::index::default_string_length(&[
        42u16, 91u16, 40u16, 42u16, 94u16, 38u16, 123u16, 33u16, 90u16, 34u16,
    ]);
    let want = f64::from_bits(0x4024000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = markdown_table_rs::index::default_string_length(&[
        108u16, 101u16, 110u16, 103u16, 116u16, 104u16,
    ]);
    let want = f64::from_bits(0x4018000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = markdown_table_rs::index::default_string_length(&[
        106u16, 32u16, 43u16, 124u16, 115u16, 97u16, 114u16, 114u16, 32u16, 114u16, 116u16,
    ]);
    let want = f64::from_bits(0x4026000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
    let got = markdown_table_rs::index::default_string_length(&[
        95u16, 97u16, 62u16, 37u16, 98u16, 98u16, 123u16, 123u16, 32u16, 42u16, 57u16, 58u16,
        123u16,
    ]);
    let want = f64::from_bits(0x402a000000000000u64);
    assert!(
        got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()),
        "{:?} vs {:?}",
        got,
        want
    );
}
