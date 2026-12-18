#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn dhp_f(c1: f64, c2: f64, h1p: f64, h2p: f64) -> Result<f64, JsErr> {
    if (c1 * c2) == 0.0_f64 {
        return Ok(0.0_f64);
    } else {
        if (h2p - h1p).abs() <= 180.0_f64 {
            return Ok(h2p - h1p);
        } else {
            if (h2p - h1p) > 180.0_f64 {
                return Ok((h2p - h1p) - 360.0_f64);
            } else {
                if (h2p - h1p) < (-180.0_f64) {
                    return Ok((h2p - h1p) + 360.0_f64);
                } else {
                    return Err(JsErr {
                        class: "Error",
                        msg: s_lit(""),
                    });
                }
            }
        }
    }
}
