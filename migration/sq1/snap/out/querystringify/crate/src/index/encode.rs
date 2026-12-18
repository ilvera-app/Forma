#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn encode(input: &[u16]) -> Option<S> {
    let try0 = || -> Result<Option<S>, JsErr> { Ok(Some(uri_encode_component(input)?)) };
    if let Ok(v) = try0() {
        return v;
    }
    {
        None
    }
}
