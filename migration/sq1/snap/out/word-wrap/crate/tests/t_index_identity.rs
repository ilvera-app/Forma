// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use word_wrap_rs::*;

#[test]
fn recorded_identity() {
    assert_eq!(
        word_wrap_rs::index::identity(&[
            44u16, 115u16, 40u16, 91u16, 115u16, 99u16, 97u16, 105u16, 32u16, 32u16
        ]),
        [44u16, 115u16, 40u16, 91u16, 115u16, 99u16, 97u16, 105u16, 32u16, 32u16].to_vec()
    );
    assert_eq!(word_wrap_rs::index::identity(&[103u16]), [103u16].to_vec());
    assert_eq!(
        word_wrap_rs::index::identity(&[32u16, 36u16, 105u16, 99u16]),
        [32u16, 36u16, 105u16, 99u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::identity(&[
            102u16, 117u16, 110u16, 99u16, 116u16, 105u16, 111u16, 110u16
        ]),
        [102u16, 117u16, 110u16, 99u16, 116u16, 105u16, 111u16, 110u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::identity(&[160u16, 97u16]),
        [160u16, 97u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::identity(&[
            43u16, 115u16, 10u16, 49u16, 110u16, 110u16, 98u16, 99u16, 116u16, 110u16, 32u16,
            46u16, 117u16
        ]),
        [
            43u16, 115u16, 10u16, 49u16, 110u16, 110u16, 98u16, 99u16, 116u16, 110u16, 32u16,
            46u16, 117u16
        ]
        .to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::identity(&[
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
    assert_eq!(word_wrap_rs::index::identity(&[]), [].to_vec());
}
