//! Module `diff`: 2 concept(s); 2 public, 0 private helper(s).
use jsrt::{Text, t};

/// From `is_surrogate_pair_end`. (number) -> flag
pub fn is_surrogate_pair_end(x: f64) -> bool {
    x == 57.0_f64
}

/// From `starts_with_pair_end`. (text) -> flag
pub fn starts_with_pair_end(text: Text) -> bool {
    { let src_text_1 = text.clone(); (0..src_text_1.len()).any(|idx_1: usize| { let text2 = src_text_1.at(idx_1 as f64); text2.clone() == t("_") }) }
}

#[cfg(test)]
mod tests {
    #![allow(unused_imports)]
    use super::*;
    use crate::types::*;
    use jsrt::*;

    fn same<T: Enc>(a: &T, b: &T) -> bool {
        let (mut x, mut y) = (String::new(), String::new());
        a.enc(&mut x);
        b.enc(&mut y);
        x == y
    }

    #[test]
    fn is_surrogate_pair_end_examples() {
        assert!(same(&is_surrogate_pair_end(0.1_f64), &false));
        assert!(same(&is_surrogate_pair_end(57009.74399223924_f64), &true));
        assert!(same(&is_surrogate_pair_end(-20.0_f64), &false));
        assert!(same(&is_surrogate_pair_end(-0.5_f64), &false));
        assert!(same(&is_surrogate_pair_end(f64::INFINITY), &false));
        assert!(same(&is_surrogate_pair_end(10.0_f64), &false));
        assert!(same(&is_surrogate_pair_end(-10000000000000000.0_f64), &false));
        assert!(same(&is_surrogate_pair_end(7.5_f64), &false));
    }

    #[test]
    fn starts_with_pair_end_examples() {
        assert!(same(&starts_with_pair_end(t("aob")), &false));
        assert!(same(&starts_with_pair_end(t("C")), &false));
        assert!(same(&starts_with_pair_end(t("hh")), &false));
        assert!(same(&starts_with_pair_end(tu(&[0x2d, 0xe9, 0xe9, 0x30])), &false));
        assert!(same(&starts_with_pair_end(t(" ")), &false));
        assert!(same(&starts_with_pair_end(t("h")), &false));
        assert!(same(&starts_with_pair_end(t("ca")), &false));
        assert!(same(&starts_with_pair_end(t("c")), &false));
    }
}
