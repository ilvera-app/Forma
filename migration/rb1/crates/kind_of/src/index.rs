//! Module `index`: 1 concept(s); 1 public, 0 private helper(s).
use crate::types::{Any};

/// From `isArray`. (any) -> flag
pub fn is_array(value: Any) -> bool {
    matches!(value, Any::NumList(_) | Any::StrList(_))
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
    fn is_array_examples() {
        assert!(same(&is_array(Any::NumList(vec![-20.0_f64, -0.5_f64, f64::INFINITY])), &true));
        assert!(same(&is_array(Any::RecAB(RecAB { a: 7.0_f64, b: t("isArra") })), &false));
        assert!(same(&is_array(Any::StrList(vec![tu(&[0xe9, 0x30, 0x2d, 0x30]), t(""), t("asb")])), &true));
        assert!(same(&is_array(Any::NumList(vec![10000000000000000.0_f64, 3.0_f64, 10.0_f64, -0.0_f64])), &true));
        assert!(same(&is_array(Any::Str(t("-1-"))), &false));
        assert!(same(&is_array(Any::Null), &false));
        assert!(same(&is_array(Any::Bool(true)), &false));
        assert!(same(&is_array(Any::Absent), &false));
    }
}
