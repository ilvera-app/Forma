//! Module `lib_esm_validate`: 1 concept(s); 1 public, 0 private helper(s).
use crate::types::{Any};

/// From `validateStrict`. (any) -> flag
pub fn validate_strict(value: Any) -> bool {
    if matches!(value, Any::RecAB(_)) { false } else { false }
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
    fn validate_strict_examples() {
        assert!(same(&validate_strict(Any::NumList(vec![-20.0_f64, 2.0_f64, 5e-324_f64])), &false));
        assert!(same(&validate_strict(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("atesb")])), &false));
        assert!(same(&validate_strict(Any::NumList(vec![-10000000000000000.0_f64, 3.0_f64, 59.0_f64, 1.0_f64])), &false));
        assert!(same(&validate_strict(Any::RecAB(RecAB { a: 59.0_f64, b: t("e") })), &false));
        assert!(same(&validate_strict(Any::Str(t("-1-"))), &false));
        assert!(same(&validate_strict(Any::Null), &false));
        assert!(same(&validate_strict(Any::Bool(true)), &false));
        assert!(same(&validate_strict(Any::Absent), &false));
    }
}
