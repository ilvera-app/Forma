#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn a_hp_f(c1: f64, c2: f64, h1p: f64, h2p: f64) -> Result<f64, JsErr> {
    if (c1 * c2) == 0.0_f64 {
        return Ok(h1p + h2p);
    } else {
        if (h1p - h2p).abs() <= 180.0_f64 {
            return Ok((h1p + h2p) / 2.0_f64);
        } else {
            if (h1p - h2p).abs() > 180.0_f64 && (h1p + h2p) < 360.0_f64 {
                return Ok(((h1p + h2p) + 360.0_f64) / 2.0_f64);
            } else {
                if (h1p - h2p).abs() > 180.0_f64 && (h1p + h2p) >= 360.0_f64 {
                    return Ok(((h1p + h2p) - 360.0_f64) / 2.0_f64);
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
