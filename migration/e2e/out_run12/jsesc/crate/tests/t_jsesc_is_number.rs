// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use jsesc_rs::*;

#[test]
fn recorded_is_number() {
    assert_eq!(
        jsesc_rs::jsesc::is_number(f64::from_bits(0x4030000000000000u64)),
        true
    );
    assert_eq!(
        jsesc_rs::jsesc::is_number(f64::from_bits(0x4008000000000000u64)),
        true
    );
    assert_eq!(
        jsesc_rs::jsesc::is_number(f64::from_bits(0x4060f5698cd60000u64)),
        true
    );
}
