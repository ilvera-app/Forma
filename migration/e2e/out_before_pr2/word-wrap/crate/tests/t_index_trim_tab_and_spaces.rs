// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)
#![allow(clippy::approx_constant)]
use word_wrap_rs::*;

#[test]
fn recorded_trim_tab_and_spaces() {
    assert_eq!(
        word_wrap_rs::index::trim_tab_and_spaces(&[10u16, 32u16]),
        [10u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::trim_tab_and_spaces(&[9u16]),
        [].to_vec()
    );
    assert_eq!(word_wrap_rs::index::trim_tab_and_spaces(&[]), [].to_vec());
    assert_eq!(
        word_wrap_rs::index::trim_tab_and_spaces(&[
            44u16, 58u16, 60u16, 102u16, 9u16, 92u16, 98u16, 99u16, 48u16, 92u16
        ]),
        [44u16, 58u16, 60u16, 102u16, 9u16, 92u16, 98u16, 99u16, 48u16, 92u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::trim_tab_and_spaces(&[
            46u16, 123u16, 49u16, 44u16, 102u16, 117u16, 110u16, 99u16, 116u16, 105u16, 111u16,
            110u16
        ]),
        [
            46u16, 123u16, 49u16, 44u16, 102u16, 117u16, 110u16, 99u16, 116u16, 105u16, 111u16,
            110u16
        ]
        .to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::trim_tab_and_spaces(&[32u16, 9u16, 114u16, 93u16, 91u16]),
        [32u16, 9u16, 114u16, 93u16, 91u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::trim_tab_and_spaces(&[233u16]),
        [233u16].to_vec()
    );
    assert_eq!(
        word_wrap_rs::index::trim_tab_and_spaces(&[46u16, 123u16, 49u16, 44u16]),
        [46u16, 123u16, 49u16, 44u16].to_vec()
    );
}
