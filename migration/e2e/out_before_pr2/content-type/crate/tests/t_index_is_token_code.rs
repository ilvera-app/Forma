// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use content_type_rs::*;

#[test]
fn recorded_is_token_code() {
    assert_eq!(
        content_type_rs::index::is_token_code(f64::from_bits(0x0000000000000000u64)),
        false
    );
    assert_eq!(
        content_type_rs::index::is_token_code(f64::from_bits(0x4066800000000000u64)),
        false
    );
    assert_eq!(
        content_type_rs::index::is_token_code(f64::from_bits(0x408e880000000000u64)),
        false
    );
    assert_eq!(
        content_type_rs::index::is_token_code(f64::from_bits(0x4059000000000000u64)),
        true
    );
}
