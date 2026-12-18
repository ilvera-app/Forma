#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn escape_replacer(m: &[u16]) -> Result<S, JsErr> {
    {
        let _sw0: S = m.to_vec();
        if _sw0.clone() == s_lit("~1") {
            return Ok(s_lit("/"));
        } else if _sw0.clone() == s_lit("~0") {
            return Ok(s_lit("~"));
        }
    }
    Err(JsErr {
        class: "Error",
        msg: s_cat(&s_lit("Invalid tilde escape: "), m),
    })
}
