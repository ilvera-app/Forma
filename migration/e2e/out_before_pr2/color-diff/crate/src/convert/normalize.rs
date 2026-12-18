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
    pub r: Option<f64>,
    pub g: Option<f64>,
    pub b: Option<f64>,
    pub a: Option<f64>,
    pub r_c2: Option<f64>,
    pub g_c2: Option<f64>,
    pub b_c2: Option<f64>,
    pub a_c2: Option<f64>,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub r: Option<f64>,
    pub g: Option<f64>,
    pub b: Option<f64>,
    pub a: Option<f64>,
}

pub fn normalize(c: &Rec1) -> Rec2 {
    let r: Option<f64>;
    let g: Option<f64>;
    let b: Option<f64>;
    let a: Option<f64>;
    if c.r.is_some() {
        {
            r = c.r;
            g = c.g;
            b = c.b;
            a = c.a;
        }
    } else {
        {
            r = c.r_c2;
            g = c.g_c2;
            b = c.b_c2;
            a = c.a_c2;
        }
    }
    let mut normalized_c: Rec2 = Rec2 {
        r,
        g,
        b,
        ..Default::default()
    };
    match a {
        None => {}
        Some(a) => {
            normalized_c.a = Some(a);
        }
    }
    normalized_c.clone()
}
