//! Module `index`: 1 concept(s); 1 public, 0 private helper(s).
use jsrt::{Text};

/// From `defaultStringLength`. (text) -> number
pub fn default_string_length(text: Text) -> f64 {
    text.len() as f64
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
    fn default_string_length_examples() {
        assert!(same(&default_string_length(t("anb")), &3.0_f64));
        assert!(same(&default_string_length(t("e")), &1.0_f64));
        assert!(same(&default_string_length(t("lengthlength")), &12.0_f64));
        assert!(same(&default_string_length(tu(&[0x2d, 0xe9, 0xe9, 0x30])), &4.0_f64));
        assert!(same(&default_string_length(t("length")), &6.0_f64));
        assert!(same(&default_string_length(t("ca")), &2.0_f64));
        assert!(same(&default_string_length(t(" Aa 1")), &5.0_f64));
        assert!(same(&default_string_length(t("")), &0.0_f64));
    }
}
