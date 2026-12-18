//! percentile (typed Rust). Written by the AI layer from the concept graph of `percentile@1.6.0` (lib/index.js); checked against the real JS by `percentile_typed_check`.
//! Domain: percentiles and list items are numbers (f64). The JavaScript original also accepts strings, objects and a key function; those are outside this typed version (see HANDOVER note in REPORT).

use std::cmp::Ordering;

/// Why a request was refused: one message per bad percentile, joined by a space (same text as the JS library).
#[derive(Debug, Clone, PartialEq)]
pub struct InvalidPercentiles(pub String);

fn describe(p: f64) -> String {
    format!("\"{}\" and its type is \"number\".", jsrt::num_str(p))
}

/// Message for a percentile below 0.
pub fn less_than_zero_error(p: f64) -> String {
    format!("Expect percentile to be >= 0 but given {}", describe(p))
}

/// Message for a percentile above 100.
pub fn greater_than_hundred_error(p: f64) -> String {
    format!("Expect percentile to be <= 100 but given {}", describe(p))
}

/// Message for a percentile that is not a number (NaN).
pub fn nan_error(p: f64) -> String {
    format!("Expect percentile to be a number but given {}", describe(p))
}

/// All problems of a list of percentiles (empty when every percentile is in 0..=100).
pub fn validate_input(ps: &[f64]) -> Vec<String> {
    ps.iter()
        .filter_map(|&p| {
            if p.is_nan() {
                Some(nan_error(p))
            } else if p < 0.0 {
                Some(less_than_zero_error(p))
            } else if p > 100.0 {
                Some(greater_than_hundred_error(p))
            } else {
                None
            }
        })
        .collect()
}

/// The value at percentile `p` of an already sorted list (nearest rank). `None` when the rank falls outside the list.
pub fn get_ps_value(p: f64, list: &[f64]) -> Option<f64> {
    if p == 0.0 {
        return list.first().copied();
    }
    let k = (list.len() as f64 * (p / 100.0)).ceil() - 1.0;
    if k >= 0.0 && k < list.len() as f64 {
        list.get(k as usize).copied()
    } else {
        None
    }
}

fn sorted(list: &[f64]) -> Vec<f64> {
    // NaN counts as the smallest value, like the original comparator
    let key = |x: f64| if x.is_nan() { f64::NEG_INFINITY } else { x };
    let mut v = list.to_vec();
    v.sort_by(|a, b| key(*a).partial_cmp(&key(*b)).unwrap_or(Ordering::Equal));
    v
}

/// One percentile of a list of numbers.
pub fn percentile(p: f64, list: &[f64]) -> Result<Option<f64>, InvalidPercentiles> {
    check(&[p])?;
    Ok(get_ps_value(p, &sorted(list)))
}

/// Several percentiles of a list of numbers.
pub fn percentiles(ps: &[f64], list: &[f64]) -> Result<Vec<Option<f64>>, InvalidPercentiles> {
    check(ps)?;
    let s = sorted(list);
    Ok(ps.iter().map(|&p| get_ps_value(p, &s)).collect())
}

fn check(ps: &[f64]) -> Result<(), InvalidPercentiles> {
    let errors = validate_input(ps);
    if errors.is_empty() {
        Ok(())
    } else {
        Err(InvalidPercentiles(errors.join(" ")))
    }
}
