// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use markdown_table_rs::*;

#[test]
fn recorded_serialize() {
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0x0000000000000000u64)),
        [48u16].to_vec()
    );
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0x405ac00000000000u64)),
        [49u16, 48u16, 55u16].to_vec()
    );
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0x4066800000000000u64)),
        [49u16, 56u16, 48u16].to_vec()
    );
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0x408e880000000000u64)),
        [57u16, 55u16, 55u16].to_vec()
    );
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0x4085c00000000000u64)),
        [54u16, 57u16, 54u16].to_vec()
    );
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0x41f0000000000000u64)),
        [52u16, 50u16, 57u16, 52u16, 57u16, 54u16, 55u16, 50u16, 57u16, 54u16].to_vec()
    );
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0x4059000000000000u64)),
        [49u16, 48u16, 48u16].to_vec()
    );
    assert_eq!(
        markdown_table_rs::index::serialize(f64::from_bits(0xc06c800000000000u64)),
        [45u16, 50u16, 50u16, 56u16].to_vec()
    );
}
