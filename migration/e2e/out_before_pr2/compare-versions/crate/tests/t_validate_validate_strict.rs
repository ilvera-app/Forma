// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use compare_versions_rs::*;

#[test]
fn recorded_validate_strict() {
    assert_eq!(
        compare_versions_rs::validate::validate_strict(&[
            118u16, 115u16, 116u16, 114u16, 105u16, 110u16, 103u16
        ]),
        false
    );
    assert_eq!(
        compare_versions_rs::validate::validate_strict(&[94u16]),
        false
    );
    assert_eq!(compare_versions_rs::validate::validate_strict(&[]), false);
    assert_eq!(
        compare_versions_rs::validate::validate_strict(&[
            49u16, 57u16, 46u16, 48u16, 46u16, 48u16, 43u16, 97u16, 119u16, 46u16, 72u16, 109u16,
            97u16
        ]),
        true
    );
}
