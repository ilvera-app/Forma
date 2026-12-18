#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn check_header(link_header: &[u16]) -> Result<bool, JsErr> {
    if !(!(link_header.to_vec()).is_empty()) {
        return Ok(false);
    }
    if s_len(link_header) > C_PARSE_LINK_HEADER_MAXLEN {
        {
            if C_PARSE_LINK_HEADER_THROW_ON_MAXLEN_EXCEEDED {
                {
                    return Err(JsErr {
                        class: "Error",
                        msg: s_cat(
                            &s_cat(
                                &s_lit("Input string too long, it should be under "),
                                &js_num_to_str(C_PARSE_LINK_HEADER_MAXLEN),
                            ),
                            &s_lit(" characters."),
                        ),
                    });
                }
            } else {
                {
                    return Ok(false);
                }
            }
        }
    }
    Ok(true)
}

const C_PARSE_LINK_HEADER_MAXLEN: f64 = 2000.0_f64;

const C_PARSE_LINK_HEADER_THROW_ON_MAXLEN_EXCEEDED: bool = false;
