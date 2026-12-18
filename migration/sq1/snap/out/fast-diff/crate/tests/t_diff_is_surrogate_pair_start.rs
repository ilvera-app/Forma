// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use fast_diff_rs::*;

#[test]
fn recorded_is_surrogate_pair_start() {
    assert_eq!(
        fast_diff_rs::diff::is_surrogate_pair_start(f64::from_bits(0x4008000000000000u64)),
        false
    );
    assert_eq!(
        fast_diff_rs::diff::is_surrogate_pair_start(f64::from_bits(0x4060f5698cd60000u64)),
        false
    );
    assert_eq!(
        fast_diff_rs::diff::is_surrogate_pair_start(f64::from_bits(0x406761fd89780000u64)),
        false
    );
    assert_eq!(
        fast_diff_rs::diff::is_surrogate_pair_start(f64::from_bits(0x40eb002000000000u64)),
        true
    );
}
