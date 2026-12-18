//! Module `lib_esm_utils`: 1 concept(s); 1 public, 0 private helper(s).
use jsrt::{Text, t};

/// From `isWildcard`. (text) -> flag
pub fn is_wildcard(text: Text) -> bool {
    ((text.clone() == t("*")) || (text.clone() == t("X"))) || (text.clone() == t("x"))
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
    fn is_wildcard_examples() {
        assert!(same(&is_wildcard(t("axb")), &false));
        assert!(same(&is_wildcard(t("*")), &true));
        assert!(same(&is_wildcard(t("xx")), &false));
        assert!(same(&is_wildcard(tu(&[0x2d, 0xe9, 0xe9, 0x30])), &false));
        assert!(same(&is_wildcard(t(" ")), &false));
        assert!(same(&is_wildcard(t("X")), &true));
        assert!(same(&is_wildcard(t("ca")), &false));
        assert!(same(&is_wildcard(tu(&[0x31, 0x2d, 0xe9])), &false));
    }
}
