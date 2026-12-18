#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn decode(input: &[u16]) -> Option<S> {
    let try0 = || -> Result<Option<S>, JsErr> {
        Ok(Some(uri_decode_component(&re_replace(
            &re_lit(&[92u16, 43u16], "g"),
            input,
            &s_lit(" "),
        ))?))
    };
    if let Ok(v) = try0() {
        return v;
    }
    {
        None
    }
}
