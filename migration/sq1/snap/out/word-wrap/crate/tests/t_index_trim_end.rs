// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use word_wrap_rs::*;

#[test]
fn recorded_trim_end() {
    assert_eq!(
        word_wrap_rs::index::trim_end(&[
            44u16, 115u16, 40u16, 91u16, 115u16, 99u16, 97u16, 105u16, 32u16, 32u16
        ]),
        [44u16, 115u16, 40u16, 91u16, 115u16, 99u16, 97u16, 105u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::trim_end(&[
            32u16, 36u16, 92u16, 110u16, 43u16, 125u16, 41u16, 116u16, 99u16, 105u16, 116u16
        ]),
        [32u16, 36u16, 92u16, 110u16, 43u16, 125u16, 41u16, 116u16, 99u16, 105u16, 116u16].to_vec()
    );
    assert_eq!(word_wrap_rs::index::trim_end(&[233u16]), [233u16].to_vec());
    assert_eq!(word_wrap_rs::index::trim_end(&[91u16]), [91u16].to_vec());
    assert_eq!(
        word_wrap_rs::index::trim_end(&[32u16, 125u16]),
        [32u16, 125u16].to_vec()
    );
    assert_eq!(word_wrap_rs::index::trim_end(&[9u16]), [].to_vec());
    assert_eq!(word_wrap_rs::index::trim_end(&[125u16]), [125u16].to_vec());
    assert_eq!(
        word_wrap_rs::index::trim_end(&[
            40u16, 91u16, 92u16, 115u16, 8203u16, 93u16, 43u16, 124u16, 36u16, 41u16, 124u16,
            91u16, 94u16, 92u16, 115u16, 8203u16, 93u16, 43u16, 63u16, 40u16, 91u16, 92u16, 115u16,
            8203u16, 93u16, 43u16, 124u16, 36u16, 41u16
        ]),
        [
            40u16, 91u16, 92u16, 115u16, 8203u16, 93u16, 43u16, 124u16, 36u16, 41u16, 124u16,
            91u16, 94u16, 92u16, 115u16, 8203u16, 93u16, 43u16, 63u16, 40u16, 91u16, 92u16, 115u16,
            8203u16, 93u16, 43u16, 124u16, 36u16, 41u16
        ]
        .to_vec()
    );
}
