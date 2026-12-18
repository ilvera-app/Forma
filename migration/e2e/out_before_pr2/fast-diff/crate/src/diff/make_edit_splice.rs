#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

type Tup1 = (f64, S);

pub fn make_edit_splice(
    before: &[u16],
    old_middle: &[u16],
    new_middle: &[u16],
    after: &[u16],
) -> Result<Option<Vec<Option<Tup1>>>, JsErr> {
    if ends_with_pair_start(before) || starts_with_pair_end(after) {
        {
            return Ok(None);
        }
    }
    Ok(Some(remove_empty_tuples(&[
        (C_DIFF_EQUAL, before.to_vec()),
        (C_DIFF_DELETE, old_middle.to_vec()),
        (C_DIFF_INSERT, new_middle.to_vec()),
        (C_DIFF_EQUAL, after.to_vec()),
    ])?))
}

pub fn ends_with_pair_start(str: &[u16]) -> bool {
    is_surrogate_pair_start(s_code_at(str, s_len(str) - 1.0_f64))
}

pub fn is_surrogate_pair_start(char_code: f64) -> bool {
    (55296.0_f64..=56319.0_f64).contains(&char_code)
}

pub fn starts_with_pair_end(str: &[u16]) -> bool {
    is_surrogate_pair_end(s_code_at(str, 0.0_f64))
}

pub fn is_surrogate_pair_end(char_code: f64) -> bool {
    (56320.0_f64..=57343.0_f64).contains(&char_code)
}

pub fn remove_empty_tuples(tuples: &[Tup1]) -> Result<Vec<Option<Tup1>>, JsErr> {
    let mut i: f64;
    let mut ret: Vec<Option<Tup1>> = vec![];
    {
        i = 0.0_f64;
        while i < ((tuples).len() as f64) {
            {
                if s_len(&(req(v_index(tuples, i), "1")?).1.clone()) > 0.0_f64 {
                    {
                        ret.push(v_index(tuples, i));
                    }
                }
            }
            i += 1.0;
        }
    }
    Ok(ret.clone())
}

const C_DIFF_EQUAL: f64 = 0.0_f64;

const C_DIFF_DELETE: f64 = -1.0_f64;

const C_DIFF_INSERT: f64 = 1.0_f64;
