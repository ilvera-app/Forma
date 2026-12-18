// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use compare_versions_rs::*;

#[test]
fn recorded_is_wildcard() {
    assert_eq!(
        compare_versions_rs::utils::is_wildcard(&[93u16, 94u16]),
        false
    );
    assert_eq!(compare_versions_rs::utils::is_wildcard(&[60u16]), false);
    assert_eq!(compare_versions_rs::utils::is_wildcard(&[]), false);
    assert_eq!(compare_versions_rs::utils::is_wildcard(&[42u16]), true);
}
