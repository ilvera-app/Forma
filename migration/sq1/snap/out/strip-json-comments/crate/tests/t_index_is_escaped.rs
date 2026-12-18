// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use strip_json_comments_rs::*;

#[test]
fn recorded_is_escaped() {
    assert_eq!(
        strip_json_comments_rs::index::is_escaped(
            &[
                92u16, 115u16, 105u16, 110u16, 103u16, 108u16, 101u16, 67u16, 111u16, 109u16,
                109u16, 101u16, 110u16, 116u16
            ],
            f64::from_bits(0x4000000000000000u64)
        ),
        false
    );
    assert_eq!(
        strip_json_comments_rs::index::is_escaped(&[], f64::from_bits(0x406761fd89780000u64)),
        false
    );
    assert_eq!(
        strip_json_comments_rs::index::is_escaped(&[32u16], f64::from_bits(0x3ff0000000000000u64)),
        false
    );
    assert_eq!(
        strip_json_comments_rs::index::is_escaped(
            &[92u16, 59u16, 39u16],
            f64::from_bits(0x3ff0000000000000u64)
        ),
        true
    );
}
