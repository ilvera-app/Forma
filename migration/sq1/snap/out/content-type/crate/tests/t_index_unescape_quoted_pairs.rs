// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use content_type_rs::*;

#[test]
fn recorded_unescape_quoted_pairs() {
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[
                73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 112u16, 97u16, 114u16,
                97u16, 109u16, 101u16, 116u16, 101u16, 114u16, 32u16, 110u16, 97u16, 109u16,
                101u16, 58u16, 32u16
            ],
            f64::from_bits(0x8000000000000000u64),
            f64::from_bits(0x403a000000000000u64)
        ),
        [
            73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 112u16, 97u16, 114u16,
            97u16, 109u16, 101u16, 116u16, 101u16, 114u16, 32u16, 110u16, 97u16, 109u16, 101u16,
            58u16, 32u16
        ]
        .to_vec()
    );
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[34u16],
            f64::from_bits(0xc06807bea4aa0000u64),
            f64::from_bits(0x406ee95ec9c00000u64)
        ),
        [34u16].to_vec()
    );
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[
                73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 112u16, 97u16, 114u16,
                97u16, 109u16, 101u16, 116u16, 101u16, 114u16, 32u16, 110u16, 97u16, 109u16,
                101u16, 58u16, 32u16
            ],
            f64::from_bits(0x0000000000000000u64),
            f64::from_bits(0xc060d5b556fe0000u64)
        ),
        [].to_vec()
    );
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[
                73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 116u16, 121u16,
                112u16, 101u16, 58u16, 32u16, 59u16, 32u16, 33u16, 35u16, 36u16, 37u16, 38u16,
                39u16, 42u16, 43u16, 45u16, 46u16, 94u16, 95u16, 96u16, 124u16, 126u16
            ],
            f64::from_bits(0x403a000000000000u64),
            f64::from_bits(0x4040800000000000u64)
        ),
        [94u16, 95u16, 96u16, 124u16, 126u16].to_vec()
    );
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[
                73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 116u16, 121u16,
                112u16, 101u16, 58u16, 32u16
            ],
            f64::from_bits(0x4021000000000000u64),
            f64::from_bits(0x4041000000000000u64)
        ),
        [116u16, 121u16, 112u16, 101u16, 58u16, 32u16].to_vec()
    );
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[
                73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 112u16, 97u16, 114u16,
                97u16, 109u16, 101u16, 116u16, 101u16, 114u16, 32u16, 118u16, 97u16, 108u16,
                117u16, 101u16, 58u16, 32u16
            ],
            f64::from_bits(0x4012000000000000u64),
            f64::from_bits(0x4024000000000000u64)
        ),
        [108u16, 105u16, 100u16, 32u16, 112u16, 97u16].to_vec()
    );
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[
                73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 116u16, 121u16,
                112u16, 101u16, 58u16, 32u16
            ],
            f64::from_bits(0xc047800000000000u64),
            f64::from_bits(0x401c000000000000u64)
        ),
        [73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16].to_vec()
    );
    assert_eq!(
        content_type_rs::index::unescape_quoted_pairs(
            &[
                47u16, 73u16, 110u16, 118u16, 97u16, 108u16, 105u16, 100u16, 32u16, 116u16, 121u16,
                112u16, 101u16, 58u16, 32u16, 38u16, 121u16, 32u16, 32u16, 61u16
            ],
            f64::from_bits(0x4000000000000000u64),
            f64::from_bits(0xc02a000000000000u64)
        ),
        [110u16, 118u16, 97u16, 108u16, 105u16].to_vec()
    );
}
