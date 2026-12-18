//! Module `index`: 2 concept(s); 2 public, 0 private helper(s).
use jsrt::{t};
use crate::types::{Any};

/// From `isObject`. (any) -> flag
pub fn is_object(value: Any) -> bool {
    (matches!(value, Any::RecAB(_)) || false) || false
}

/// From `isValidValue`. (any) -> flag
pub fn is_valid_value(value: Any) -> bool {
    matches!(value, Any::Num(_)) || ((!(match &value { Any::NumList(_qe1) => false, Any::StrList(_qe2) => false, Any::RecAB(_qe3) => false, &Any::Absent => false, &Any::Bool(_qe5) => false, &Any::Null => false, &Any::Num(_qe7) => false, Any::Str(qe8) => qe8.clone() == t(""), })) && matches!(value, Any::Str(_)))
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
    fn is_object_examples() {
        assert!(same(&is_object(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &false));
        assert!(same(&is_object(Any::RecAB(RecAB { a: 7.0_f64, b: t("j") })), &true));
        assert!(same(&is_object(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("asb")])), &false));
        assert!(same(&is_object(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_object(Any::Str(t("-1-"))), &false));
        assert!(same(&is_object(Any::Null), &false));
        assert!(same(&is_object(Any::Bool(true)), &false));
        assert!(same(&is_object(Any::Absent), &false));
    }

    #[test]
    fn is_valid_value_examples() {
        assert!(same(&is_valid_value(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &false));
        assert!(same(&is_valid_value(Any::Str(t("-1-"))), &true));
        assert!(same(&is_valid_value(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("atb")])), &false));
        assert!(same(&is_valid_value(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_valid_value(Any::RecAB(RecAB { a: 7.0_f64, b: t("number") })), &false));
        assert!(same(&is_valid_value(Any::Null), &false));
        assert!(same(&is_valid_value(Any::Bool(true)), &false));
        assert!(same(&is_valid_value(Any::Absent), &false));
    }
}
