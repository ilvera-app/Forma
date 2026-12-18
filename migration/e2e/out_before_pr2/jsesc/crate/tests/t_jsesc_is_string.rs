// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use jsesc_rs::*;

#[test]
fn recorded_is_string() {
    assert_eq!(
        jsesc_rs::jsesc::is_string(&[45u16, 115u16, 116u16, 114u16, 105u16, 110u16, 103u16]),
        true
    );
    assert_eq!(jsesc_rs::jsesc::is_string(&[10u16]), true);
    assert_eq!(jsesc_rs::jsesc::is_string(&[]), true);
}
