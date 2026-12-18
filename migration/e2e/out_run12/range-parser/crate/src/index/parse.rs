#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub start: f64,
    pub end: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub code: f64,
    pub type_: S,
    pub ranges: Vec<Rec1>,
}

pub fn parse(size: f64, str: &[u16]) -> Result<Rec2, JsErr> {
    if !(js_is_safe_int(size)) || (size < 0.0_f64) {
        {
            return Err(JsErr {
                class: "TypeError",
                msg: s_cat(
                    &s_cat(&s_lit("Invalid size: "), &js_num_to_str(size)),
                    &s_lit(""),
                ),
            });
        }
    }
    let mut ranges: Vec<Rec1> = vec![];
    let eq_index: f64 = s_index_of(str, &s_lit("="));
    if eq_index == (-1.0_f64) {
        return Ok(Rec2 {
            code: 1.0_f64,
            type_: s_lit(""),
            ranges: ranges.clone(),
        });
    }
    let type_: S = s_to_lower(&s_slice(str, 0.0_f64, Some(eq_index)));
    let len: f64 = s_len(str);
    let mut index: f64 = eq_index + 1.0_f64;
    let mut code: f64 = 0.0_f64;
    let mut has_range: bool = false;
    let mut dash_index: f64 = -1.0_f64;
    loop {
        'c0: {
            {
                let comma_index: f64 = s_index_of_from(str, &s_lit(","), index);
                let end_index: f64 = if comma_index != (-1.0_f64) {
                    comma_index
                } else {
                    len
                };
                let mut start_str_index: f64 = index;
                let mut end_str_index: f64 = end_index;
                while (s_code_at(str, start_str_index) == 32.0_f64)
                    || (s_code_at(str, start_str_index) == 9.0_f64)
                {
                    start_str_index += 1.0;
                }
                while (s_code_at(str, end_str_index - 1.0_f64) == 32.0_f64)
                    || (s_code_at(str, end_str_index - 1.0_f64) == 9.0_f64)
                {
                    end_str_index -= 1.0;
                }
                index = end_index + 1.0_f64;
                if start_str_index >= end_str_index {
                    {
                        break 'c0;
                    }
                }
                has_range = true;
                if dash_index < start_str_index {
                    {
                        dash_index = s_index_of_from(str, &s_lit("-"), start_str_index);
                        if dash_index == (-1.0_f64) {
                            dash_index = len;
                        }
                    }
                }
                if dash_index >= end_str_index {
                    {
                        code = js_bor(code, 1.0_f64);
                        break 'c0;
                    }
                }
                let start: f64;
                let mut end: f64;
                if start_str_index == dash_index {
                    {
                        if end_str_index == (dash_index + 1.0_f64) {
                            {
                                code = js_bor(code, 1.0_f64);
                                break 'c0;
                            }
                        }
                        let suffix_length: f64 =
                            parse_pos(str, dash_index + 1.0_f64, end_str_index);
                        if (size == 0.0_f64) && (suffix_length > 0.0_f64) {
                            break 'c0;
                        }
                        start = js_max(size - suffix_length, 0.0_f64);
                        end = size - 1.0_f64;
                    }
                } else {
                    {
                        start = parse_pos(str, start_str_index, dash_index);
                        if end_str_index == (dash_index + 1.0_f64) {
                            {
                                end = size - 1.0_f64;
                            }
                        } else {
                            {
                                end = parse_pos(str, dash_index + 1.0_f64, end_str_index);
                                if start > end {
                                    {
                                        code = js_bor(code, 1.0_f64);
                                        break 'c0;
                                    }
                                }
                                if end > (size - 1.0_f64) {
                                    end = size - 1.0_f64;
                                }
                            }
                        }
                    }
                }
                if (start).is_nan() || (end).is_nan() {
                    {
                        code = js_bor(code, 1.0_f64);
                        break 'c0;
                    }
                }
                if start > end {
                    {
                        code = js_bor(code, 2.0_f64);
                        break 'c0;
                    }
                }
                ranges.push(Rec1 { start, end });
            }
        }
        if f_not_lt(index, len) {
            break;
        }
    }
    if !(has_range) {
        return Ok(Rec2 {
            code: 1.0_f64,
            type_: type_.clone(),
            ranges: ranges.clone(),
        });
    }
    Ok(Rec2 {
        code,
        type_: type_.clone(),
        ranges: ranges.clone(),
    })
}

pub fn parse_pos(str: &[u16], start: f64, end: f64) -> f64 {
    let mut value: f64 = 0.0_f64;
    {
        let mut i: f64 = start;
        while i < end {
            {
                let code: f64 = s_code_at(str, i);
                if !(48.0_f64..=57.0_f64).contains(&code) {
                    return f64::NAN;
                }
                value = (value * 10.0_f64) + (code - 48.0_f64);
            }
            i += 1.0;
        }
    }
    value
}
