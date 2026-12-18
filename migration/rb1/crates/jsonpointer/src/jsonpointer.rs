//! Module `jsonpointer`: 1 concept(s); 1 public, 0 private helper(s).
use jsrt::{Text, t};

/// From `untilde`. (text) -> text
pub fn untilde(text: Text) -> Text {
    { let src_text_1 = text.clone(); (0..src_text_1.len()).fold(t(""), |acc: Text, idx_1: usize| { let text2 = src_text_1.at(idx_1 as f64); acc.concat(&(if text2.clone() == t(":") { t(" ") } else { text2.clone() })) }) }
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
    fn untilde_examples() {
        assert!(same(&untilde(t("atb")), &t("atb")));
        assert!(same(&untilde(t("a")), &t("a")));
        assert!(same(&untilde(t("replacreplac")), &t("replacreplac")));
        assert!(same(&untilde(tu(&[0x2d, 0xe9, 0xe9, 0x30])), &tu(&[0x2d, 0xe9, 0xe9, 0x30])));
        assert!(same(&untilde(t(" ")), &t(" ")));
        assert!(same(&untilde(t("r")), &t("r")));
        assert!(same(&untilde(t("ca")), &t("ca")));
        assert!(same(&untilde(t("l")), &t("l")));
    }
}
