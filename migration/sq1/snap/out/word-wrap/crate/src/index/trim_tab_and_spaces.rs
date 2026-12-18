#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

pub fn trim_tab_and_spaces(str: &[u16]) -> S {
    let lines: Vec<S> = s_split(str, &[10u16]);
    let trimmed_lines: Vec<S> = {
        let f = |line: S| -> S { trim_end(&line) };
        let mut out = Vec::new();
        for x in lines.iter().cloned() {
            out.push(f(x));
        }
        out
    };
    s_join(&trimmed_lines, &[10u16])
}

pub fn trim_end(str: &[u16]) -> S {
    let mut last_char_pos: f64 = s_len(str) - 1.0_f64;
    let mut last_char: Option<S> = s_index(str, last_char_pos);
    while (last_char.clone() == Some(s_lit(" "))) || (last_char.clone() == Some(vec![9u16])) {
        {
            last_char = s_index(str, {
                last_char_pos -= 1.0;
                last_char_pos
            });
        }
    }
    s_substring(str, 0.0_f64, Some(last_char_pos + 1.0_f64))
}
