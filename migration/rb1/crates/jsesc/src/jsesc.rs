//! Module `jsesc`: 6 concept(s); 6 public, 0 private helper(s).
use crate::types::{Any};

/// From `isObject`. (any) -> flag
pub fn is_object(value: Any) -> bool {
    matches!(value, Any::RecAB(_))
}

/// From `isString`. (any) -> flag
pub fn is_string(value: Any) -> bool {
    matches!(value, Any::Str(_))
}

/// From `isNumber`. (any) -> flag
pub fn is_number(value: Any) -> bool {
    matches!(value, Any::Num(_))
}

/// From `isFunction`. (any) -> flag
pub fn is_function(_value: Any) -> bool {
    false || false
}

/// From `isMap`. (any) -> flag
pub fn is_map(_value: Any) -> bool {
    false
}

/// From `isSet`. (any) -> flag
pub fn is_set(_value: Any) -> bool {
    false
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
        assert!(same(&is_object(Any::RecAB(RecAB { a: 7.0_f64, b: t("cal") })), &true));
        assert!(same(&is_object(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("aob")])), &false));
        assert!(same(&is_object(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_object(Any::Str(t("-1-"))), &false));
        assert!(same(&is_object(Any::Null), &false));
        assert!(same(&is_object(Any::Bool(true)), &false));
        assert!(same(&is_object(Any::Absent), &false));
    }

    #[test]
    fn is_string_examples() {
        assert!(same(&is_string(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &false));
        assert!(same(&is_string(Any::Str(t("-1-"))), &true));
        assert!(same(&is_string(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("astringb")])), &false));
        assert!(same(&is_string(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_string(Any::RecAB(RecAB { a: 7.0_f64, b: t("j") })), &false));
        assert!(same(&is_string(Any::Null), &false));
        assert!(same(&is_string(Any::Bool(true)), &false));
        assert!(same(&is_string(Any::Absent), &false));
    }

    #[test]
    fn is_number_examples() {
        assert!(same(&is_number(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &false));
        assert!(same(&is_number(Any::Num(0.1_f64)), &true));
        assert!(same(&is_number(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("arb")])), &false));
        assert!(same(&is_number(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_number(Any::RecAB(RecAB { a: 7.0_f64, b: t("l") })), &false));
        assert!(same(&is_number(Any::Str(t("-1-"))), &false));
        assert!(same(&is_number(Any::Null), &false));
        assert!(same(&is_number(Any::Bool(true)), &false));
    }

    #[test]
    fn is_function_examples() {
        assert!(same(&is_function(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &false));
        assert!(same(&is_function(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("aub")])), &false));
        assert!(same(&is_function(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_function(Any::RecAB(RecAB { a: 7.0_f64, b: t("i") })), &false));
        assert!(same(&is_function(Any::Str(t("-1-"))), &false));
        assert!(same(&is_function(Any::Null), &false));
        assert!(same(&is_function(Any::Bool(true)), &false));
        assert!(same(&is_function(Any::Absent), &false));
    }

    #[test]
    fn is_map_examples() {
        assert!(same(&is_map(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &false));
        assert!(same(&is_map(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("aob")])), &false));
        assert!(same(&is_map(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_map(Any::RecAB(RecAB { a: 7.0_f64, b: t("cal") })), &false));
        assert!(same(&is_map(Any::Str(t("-1-"))), &false));
        assert!(same(&is_map(Any::Null), &false));
        assert!(same(&is_map(Any::Bool(true)), &false));
        assert!(same(&is_map(Any::Absent), &false));
    }

    #[test]
    fn is_set_examples() {
        assert!(same(&is_set(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &false));
        assert!(same(&is_set(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("aob")])), &false));
        assert!(same(&is_set(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &false));
        assert!(same(&is_set(Any::RecAB(RecAB { a: 7.0_f64, b: t("cal") })), &false));
        assert!(same(&is_set(Any::Str(t("-1-"))), &false));
        assert!(same(&is_set(Any::Null), &false));
        assert!(same(&is_set(Any::Bool(true)), &false));
        assert!(same(&is_set(Any::Absent), &false));
    }
}
