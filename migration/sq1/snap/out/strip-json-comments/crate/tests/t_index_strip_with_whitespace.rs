// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use strip_json_comments_rs::*;

#[test]
fn recorded_strip_with_whitespace() {
    assert_eq!(
        strip_json_comments_rs::index::strip_with_whitespace(
            &[91u16],
            f64::from_bits(0xfff0000000000000u64),
            f64::from_bits(0x4033000000000000u64)
        ),
        [32u16].to_vec()
    );
    assert_eq!(
        strip_json_comments_rs::index::strip_with_whitespace(
            &[
                115u16, 105u16, 110u16, 103u16, 108u16, 101u16, 67u16, 111u16, 109u16, 109u16,
                101u16, 110u16, 116u16, 124u16, 32u16, 46u16
            ],
            f64::from_bits(0x3ff0000000000000u64),
            f64::from_bits(0x402a000000000000u64)
        ),
        [32u16, 32u16, 32u16, 32u16, 32u16, 32u16, 32u16, 32u16, 32u16, 32u16, 32u16, 32u16]
            .to_vec()
    );
    assert_eq!(
        strip_json_comments_rs::index::strip_with_whitespace(
            &[92u16, 126u16, 97u16, 233u16],
            f64::from_bits(0x4000000000000000u64),
            f64::from_bits(0xbf5f4d3d63333333u64)
        ),
        [].to_vec()
    );
}
