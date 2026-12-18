#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

type Tup1 = (f64, S);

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
