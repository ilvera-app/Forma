#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn assert_valid_operator(op: &[u16]) -> Result<(), JsErr> {
    {}
    if c_allowed_operators()
        .iter()
        .position(|x| *x == op.to_vec())
        .map_or(-1.0, |i| i as f64)
        == (-1.0_f64)
    {
        {
            return Err(JsErr {
                class: "Error",
                msg: s_cat(
                    &s_cat(
                        &s_lit("Invalid operator, expected one of "),
                        &s_join(&c_allowed_operators(), &s_lit("|")),
                    ),
                    &s_lit(""),
                ),
            });
        }
    }
    Ok(())
}

fn c_allowed_operators() -> Vec<S> {
    vec![
        s_lit(">"),
        s_lit(">="),
        s_lit("="),
        s_lit("<="),
        s_lit("<"),
        s_lit("!="),
    ]
}
