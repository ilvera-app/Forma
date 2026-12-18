//! Module `jsesc`: 1 concept(s); 1 public, 0 private helper(s).
use crate::types::{Any};

/// From `isFunction`. (any) -> flag
pub fn is_function(_value: Any) -> bool {
    false || false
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
}
