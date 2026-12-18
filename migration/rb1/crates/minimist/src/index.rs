//! Module `index`: 1 concept(s); 1 public, 0 private helper(s).
use jsrt::{Text, t};

/// From `isConstructorOrProto`. (text, text) -> flag
pub fn is_constructor_or_proto(_text: Text, text2: Text) -> bool {
    !((!(text2.clone() == t("__proto__"))) && (!(text2.clone() == t("constructor"))))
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
    fn is_constructor_or_proto_examples() {
        assert!(same(&is_constructor_or_proto(t("asb"), t("_")), &false));
        assert!(same(&is_constructor_or_proto(tu(&[0xe9, 0x41, 0x20]), t("constructor")), &true));
        assert!(same(&is_constructor_or_proto(t("pp"), tu(&[0x2d, 0xe9, 0xe9, 0x30])), &false));
        assert!(same(&is_constructor_or_proto(t(" "), t(" ")), &false));
        assert!(same(&is_constructor_or_proto(t("o"), t("ca")), &false));
        assert!(same(&is_constructor_or_proto(t("function"), t("tt")), &false));
        assert!(same(&is_constructor_or_proto(tu(&[0x31, 0x2d, 0xe9]), t("A")), &false));
        assert!(same(&is_constructor_or_proto(t("constructorconstructor"), tu(&[0x31, 0xe9, 0x2d])), &false));
    }
}
