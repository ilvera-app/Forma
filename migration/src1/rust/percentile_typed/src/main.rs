//! Checks the typed `percentile_typed` against the REAL JS: reads the cases recorded from the real library (out/cases_percentile.json)
//! and runs every case that lies inside the typed domain (numbers / arrays of numbers, no key function). Cases outside the domain are counted, not run.
use jsrt::harness::{parse_json, J};
use percentile_typed::*;

fn get<'a>(o: &'a [(Vec<u16>, J)], k: &str) -> Option<&'a J> {
    o.iter().find(|(n, _)| String::from_utf16_lossy(n) == k).map(|(_, v)| v)
}
fn num(j: &J) -> Option<f64> {
    match j {
        J::Num(n) => Some(*n),
        J::Obj(o) => match get(o, "n") {
            Some(J::Str(s)) => Some(match String::from_utf16_lossy(s).as_str() {
                "NaN" => f64::NAN,
                "Infinity" => f64::INFINITY,
                "-Infinity" => f64::NEG_INFINITY,
                _ => -0.0,
            }),
            _ => None,
        },
        _ => None,
    }
}
fn nums(j: &J) -> Option<Vec<f64>> {
    match j {
        J::Obj(o) => match get(o, "a") {
            Some(J::Arr(a)) if get(o, "x").is_none() => a.iter().map(num).collect(),
            _ => None,
        },
        _ => None,
    }
}
fn same_num(a: f64, b: f64) -> bool {
    (a.is_nan() && b.is_nan()) || (a == b && a.is_sign_negative() == b.is_sign_negative())
}
fn is_undef(j: &J) -> bool {
    matches!(j, J::Obj(o) if get(o, "u").is_some())
}
fn want_opt(j: &J) -> Option<Option<f64>> {
    if is_undef(j) {
        Some(None)
    } else {
        num(j).map(Some)
    }
}
fn same_opt(g: Option<f64>, w: Option<f64>) -> bool {
    match (g, w) {
        (None, None) => true,
        (Some(a), Some(b)) => same_num(a, b),
        _ => false,
    }
}
fn s(j: &J) -> Option<String> {
    match j {
        J::Str(u) => Some(String::from_utf16_lossy(u)),
        _ => None,
    }
}
fn thrown_message(want: &J) -> Option<Option<String>> {
    if let J::Obj(o) = want {
        if let Some(J::Obj(t)) = get(o, "throw") {
            return Some(match get(t, "e") {
                Some(J::Arr(e)) => s(&e[1]),
                _ => None,
            });
        }
    }
    None
}
/// Some(true) = equal, Some(false) = different, None = input outside the typed domain
fn judge(name: &str, ins: &[J], want: &J) -> Option<bool> {
    match name {
        "lessThanZeroError" | "greaterThanHundredError" | "nanError" => {
            let p = num(ins.first()?)?;
            let got = match name {
                "lessThanZeroError" => less_than_zero_error(p),
                "greaterThanHundredError" => greater_than_hundred_error(p),
                _ => nan_error(p),
            };
            Some(s(want).as_deref() == Some(got.as_str()))
        }
        "validateInput" => {
            let ps = nums(ins.first()?)?;
            let got = validate_input(&ps);
            let w: Option<Vec<String>> = match want {
                J::Obj(o) => match get(o, "a") {
                    Some(J::Arr(a)) => Some(a.iter().filter_map(s).collect()),
                    _ => None,
                },
                _ => None,
            };
            Some(w == Some(got))
        }
        "getPsValue" => {
            let p = num(ins.first()?)?;
            let list = nums(ins.get(1)?)?;
            Some(same_opt(get_ps_value(p, &list), want_opt(want)?))
        }
        _ => {
            if !ins.get(2).is_none_or(is_undef) {
                return None;
            }
            let list = nums(ins.get(1)?)?;
            let (ps, scalar) = match num(ins.first()?) {
                Some(p) => (vec![p], true),
                None => {
                    let v = nums(ins.first()?)?;
                    let one = v.len() == 1;
                    (v, one)
                }
            };
            let run_one = || if scalar { percentile(ps[0], &list).map(|r| vec![r]) } else { percentiles(&ps, &list) };
            if let Some(msg) = thrown_message(want) {
                return Some(matches!(run_one(), Err(InvalidPercentiles(m)) if msg.as_deref() == Some(m.as_str())));
            }
            let got = match run_one() {
                Ok(g) => g,
                Err(_) => return Some(false),
            };
            if scalar {
                Some(got.len() == 1 && same_opt(got[0], want_opt(want)?))
            } else {
                let w: Option<Vec<Option<f64>>> = match want {
                    J::Obj(o) => match get(o, "a") {
                        Some(J::Arr(a)) => a.iter().map(want_opt).collect(),
                        _ => None,
                    },
                    _ => None,
                };
                let w = w?;
                Some(got.len() == w.len() && got.iter().zip(&w).all(|(a, b)| same_opt(*a, *b)))
            }
        }
    }
}
fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let top = match parse_json(&std::fs::read_to_string(path).unwrap()) {
        J::Obj(o) => o,
        _ => panic!("cases"),
    };
    let mut tot = (0, 0, 0, 0);
    for name in ["lessThanZeroError", "greaterThanHundredError", "nanError", "validateInput", "getPsValue", "percentile"] {
        let key = format!("lib/index.js::{}", name);
        let cases = match get(&top, &key) {
            Some(J::Obj(e)) => match get(e, "cases") {
                Some(J::Arr(c)) => c.clone(),
                _ => continue,
            },
            _ => continue,
        };
        let (mut run, mut bad, mut out) = (0, 0, 0);
        for c in &cases {
            let co = match c {
                J::Obj(o) => o,
                _ => continue,
            };
            let ins = match get(co, "in") {
                Some(J::Arr(a)) => a.clone(),
                _ => continue,
            };
            let want = get(co, "out").cloned().unwrap_or(J::Null);
            match judge(name, &ins, &want) {
                None => out += 1,
                Some(true) => run += 1,
                Some(false) => {
                    run += 1;
                    bad += 1;
                }
            }
        }
        tot = (tot.0 + run, tot.1 + bad, tot.2 + out, tot.3 + cases.len());
        println!("RESULT\t{}\trun {}\tbad {}\toutside-domain {}", name, run, bad, out);
    }
    println!("TOTAL\trun {} bad {} outside-domain {} of {}", tot.0, tot.1, tot.2, tot.3);
}
