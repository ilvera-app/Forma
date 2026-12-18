// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use jsesc_rs::*;

#[test]
fn recorded_four_hex_escape() {
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[45u16, 115u16, 116u16, 114u16, 105u16, 110u16, 103u16]),
        [92u16, 117u16, 114u16, 105u16, 110u16, 103u16].to_vec()
    );
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[10u16]),
        [92u16, 117u16, 48u16, 48u16, 48u16, 10u16].to_vec()
    );
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[]),
        [92u16, 117u16, 48u16, 48u16, 48u16, 48u16].to_vec()
    );
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[
            44u16, 58u16, 60u16, 102u16, 9u16, 92u16, 98u16, 99u16, 48u16, 92u16
        ]),
        [92u16, 117u16, 98u16, 99u16, 48u16, 92u16].to_vec()
    );
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[
            117u16, 68u16, 56u16, 48u16, 48u16, 91u16, 111u16, 98u16, 106u16, 101u16, 99u16,
            116u16, 32u16, 83u16, 116u16, 114u16, 105u16, 110u16, 103u16, 93u16
        ]),
        [92u16, 117u16, 105u16, 110u16, 103u16, 93u16].to_vec()
    );
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[
            95u16, 95u16, 105u16, 110u16, 108u16, 105u16, 110u16, 101u16, 49u16, 95u16, 95u16,
            99u16, 111u16, 109u16, 112u16, 97u16, 99u16, 116u16
        ]),
        [92u16, 117u16, 112u16, 97u16, 99u16, 116u16].to_vec()
    );
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[116u16, 115u16, 116u16, 99u16, 111u16]),
        [92u16, 117u16, 115u16, 116u16, 99u16, 111u16].to_vec()
    );
    assert_eq!(
        jsesc_rs::jsesc::four_hex_escape(&[233u16]),
        [92u16, 117u16, 48u16, 48u16, 48u16, 233u16].to_vec()
    );
}
