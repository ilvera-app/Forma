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
    pub ra: f64,
    pub dec: f64,
    pub lon: f64,
}

pub fn get_set_j(
    h0: f64,
    mut a: f64,
    mut b: f64,
    sa: f64,
    sb: f64,
    dt: f64,
    lw: f64,
    phi: f64,
    dec_t: f64,
) -> f64 {
    let s0: f64 = js_sin(h0);
    let rising: bool = sa < sb;
    if f_not_le((sa - s0) * (sb - s0), 0.0_f64) {
        return f64::NAN;
    }
    let cos_h0: f64 = (s0 - (js_sin(phi) * js_sin(dec_t))) / (js_cos(phi) * js_cos(dec_t));
    let h0_c2: f64 = if cos_h0 <= (-1.0_f64) {
        c_pi()
    } else {
        if cos_h0 >= 1.0_f64 {
            0.0_f64
        } else {
            js_acos(cos_h0)
        }
    };
    let mut d: f64 = dt + (if rising { -h0_c2 } else { h0_c2 } / (2.0_f64 * c_pi()));
    let mut dx: f64 = b - a;
    {
        loop {
            {
                let c: Rec1 = sun_coords(to_days_tt(d));
                let h: f64 = sidereal_time(d, lw) - c.ra;
                let k: f64 = js_cos(phi) * js_cos(c.dec);
                let f: f64 = ((js_sin(phi) * js_sin(c.dec)) + (k * js_cos(h))) - s0;
                if (f < 0.0_f64) == rising {
                    a = d;
                } else {
                    b = d;
                }
                let step: f64 = f / (((2.0_f64 * c_pi()) * k) * js_sin(h));
                if (((d + step) > a) && ((d + step) < b)) && (step.abs() <= (dx.abs() / 2.0_f64)) {
                    {
                        dx = step;
                        d += step;
                        if step.abs() < 0.00001_f64 {
                            return d;
                        }
                    }
                } else {
                    {
                        dx = (b - a) / 2.0_f64;
                        d = a + dx;
                        if (b - a) < 1.0e-8_f64 {
                            return d;
                        }
                    }
                }
            }
        }
    }
}

pub fn sun_coords(d: f64) -> Rec1 {
    let t: f64 = d / 36525.0_f64;
    let l0: f64 = c_rad() * (280.46646_f64 + (t * (36000.76983_f64 + (t * 0.0003032_f64))));
    let m: f64 = c_rad() * (357.52911_f64 + (t * (35999.05029_f64 - (t * 0.0001537_f64))));
    let sin_m: f64 = js_sin(m);
    let cos_m: f64 = js_cos(m);
    let c: f64 = c_rad()
        * ((((1.914602_f64 - (t * (0.004817_f64 + (t * 0.000014_f64)))) * sin_m)
            + ((((0.019993_f64 - (0.000101_f64 * t)) * 2.0_f64) * sin_m) * cos_m))
            + ((0.000289_f64 * sin_m) * (3.0_f64 - ((4.0_f64 * sin_m) * sin_m))));
    let om: f64 = c_rad() * (125.04_f64 - (1934.136_f64 * t));
    let l: f64 = (l0 + c) - (c_rad() * (0.00569_f64 + (0.00478_f64 * js_sin(om))));
    let e: f64 = (c_rad()
        * (23.439291_f64 - (t * (0.0130042_f64 + (t * (1.6e-7_f64 - (t * 5.04e-7_f64)))))))
        + ((c_rad() * 0.00256_f64) * js_cos(om));
    Rec1 {
        ra: js_atan2(js_cos(e) * js_sin(l), js_cos(l)),
        dec: js_asin(js_sin(e) * js_sin(l)),
        lon: l,
    }
}

pub fn to_days_tt(d: f64) -> f64 {
    d + (delta_t(d) / 86400.0_f64)
}

pub fn delta_t(d: f64) -> f64 {
    let y: f64 = 2000.0_f64 + (d / 365.2425_f64);
    let t: f64;
    if y < 1920.0_f64 {
        {
            t = y - 1900.0_f64;
            return (-2.79_f64)
                + (t * (1.494119_f64
                    + (t * ((-0.0598939_f64) + (t * (0.0061966_f64 - (t * 0.000197_f64)))))));
        }
    }
    if y < 1941.0_f64 {
        {
            t = y - 1920.0_f64;
            return 21.2_f64 + (t * (0.84493_f64 + (t * ((-0.0761_f64) + (t * 0.0020936_f64)))));
        }
    }
    if y < 1961.0_f64 {
        {
            t = y - 1950.0_f64;
            return 29.07_f64
                + (t * (0.407_f64 + (t * (((-1.0_f64) / 233.0_f64) + (t / 2547.0_f64)))));
        }
    }
    if y < 1986.0_f64 {
        {
            t = y - 1975.0_f64;
            return 45.45_f64
                + (t * (1.067_f64 + (t * (((-1.0_f64) / 260.0_f64) - (t / 718.0_f64)))));
        }
    }
    if y < 2005.0_f64 {
        {
            t = y - 2000.0_f64;
            return 63.86_f64
                + (t * (0.3345_f64
                    + (t * ((-0.060374_f64)
                        + (t * (0.0017275_f64
                            + (t * (0.000651814_f64 + (t * 0.00002373599_f64)))))))));
        }
    }
    if y < 2050.0_f64 {
        {
            t = y - 2000.0_f64;
            return 62.92_f64 + (t * (0.32217_f64 + (t * 0.005589_f64)));
        }
    }
    t = (y - 1820.0_f64) / 100.0_f64;
    ((-20.0_f64) + ((32.0_f64 * t) * t)) - (0.5628_f64 * (2150.0_f64 - y))
}

pub fn sidereal_time(d: f64, lw: f64) -> f64 {
    (c_rad() * (280.46061837_f64 + (360.98564736629_f64 * d))) - lw
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}

fn c_rad() -> f64 {
    c_pi() / 180.0_f64
}
