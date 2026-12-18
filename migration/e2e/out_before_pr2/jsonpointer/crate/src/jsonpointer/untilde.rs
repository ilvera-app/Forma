#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn untilde(str: &[u16]) -> Result<S, JsErr> {
    if !(re_test(&c_has_excape(), str)) {
        return Ok(str.to_vec());
    }
    re_replace_fn(
        &c_escape_matcher(),
        str,
        &mut |_a0: S| -> Result<S, JsErr> { escape_replacer(&_a0) },
    )
}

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

fn c_has_excape() -> Re {
    re_lit(&s_lit("~"), "")
}

fn c_escape_matcher() -> Re {
    re_lit(&s_lit("~[01]"), "g")
}
