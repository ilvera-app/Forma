// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use minimist_rs::*;

#[test]
fn recorded_is_number() {
    assert_eq!(minimist_rs::index::is_number(&[]), false);
    assert_eq!(
        minimist_rs::index::is_number(&[
            64u16, 34u16, 45u16, 45u16, 110u16, 111u16, 45u16, 49u16, 98u16, 98u16
        ]),
        false
    );
    assert_eq!(
        minimist_rs::index::is_number(&[92u16, 90u16, 13u16, 10u16]),
        false
    );
}
