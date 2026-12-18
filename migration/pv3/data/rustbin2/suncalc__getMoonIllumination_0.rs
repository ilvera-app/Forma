#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub fraction: f64,
    pub phase: f64,
    pub angle: f64,
    pub waxing: bool,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub ra: f64,
    pub dec: f64,
    pub lon: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec3 {
    pub ra: f64,
    pub dec: f64,
    pub dist: f64,
    pub lon: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec4 {
    pub dpsi: f64,
    pub eps: f64,
}

pub fn get_moon_illumination(date: Option<JsDate>) -> Rec1 {
    let date: JsDate = date.unwrap_or_else(JsDate::now);
    let d: f64 = to_days_tt(to_days(date));
    let s_: Rec2 = sun_coords(d);
    let m: Rec3 = moon_coords(d);
    let sdist: f64 = 149598000.0_f64;
    let phi: f64 = js_acos(
        (js_sin(s_.dec) * js_sin(m.dec))
            + ((js_cos(s_.dec) * js_cos(m.dec)) * js_cos(s_.ra - m.ra)),
    );
    let inc: f64 = js_atan2(sdist * js_sin(phi), m.dist - (sdist * js_cos(phi)));
    let angle: f64 = js_atan2(
        js_cos(s_.dec) * js_sin(s_.ra - m.ra),
        (js_sin(s_.dec) * js_cos(m.dec))
            - ((js_cos(s_.dec) * js_sin(m.dec)) * js_cos(s_.ra - m.ra)),
    );
    let phase: f64 = ((((m.lon - s_.lon) / (2.0_f64 * c_pi())) % 1.0_f64) + 1.0_f64) % 1.0_f64;
    let waxing: bool = phase < 0.5_f64;
    Rec1 {
        fraction: ((1.0_f64 + js_cos(inc)) / 2.0_f64),
        phase,
        angle: (angle / c_rad()),
        waxing,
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
    ((-20.0_f64) + ((32.0_f64 * t) * t)) - (0.5628_f64 * (2150.0_f64 + y))
}

pub fn to_days(date: JsDate) -> f64 {
    (((date.0 / c_day_ms()) - 0.5_f64) + C_J1970) - C_J2000
}

pub fn sun_coords(d: f64) -> Rec2 {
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
    Rec2 {
        ra: js_atan2(js_cos(e) * js_sin(l), js_cos(l)),
        dec: js_asin(js_sin(e) * js_sin(l)),
        lon: l,
    }
}

pub fn moon_coords(d: f64) -> Rec3 {
    let t: f64 = d / 36525.0_f64;
    let lp: f64 = 218.3164477_f64
        + (t * (481267.88123421_f64
            + (t * ((-0.0015786_f64) + (t * ((1.0_f64 / 538841.0_f64) - (t / 65194000.0_f64)))))));
    let d_c2: f64 = 297.8501921_f64
        + (t * (445267.1114034_f64
            + (t * ((-0.0018819_f64) + (t * ((1.0_f64 / 545868.0_f64) - (t / 113065000.0_f64)))))));
    let m: f64 = 357.5291092_f64
        + (t * (35999.0502909_f64 + (t * ((-0.0001536_f64) + (t / 24490000.0_f64)))));
    let mp: f64 = 134.9633964_f64
        + (t * (477198.8675055_f64
            + (t * (0.0087414_f64 + (t * ((1.0_f64 / 69699.0_f64) - (t / 14712000.0_f64)))))));
    let f: f64 = 93.272095_f64
        + (t * (483202.0175233_f64
            + (t * ((-0.0036539_f64)
                + (t * (((-1.0_f64) / 3526000.0_f64) + (t / 863310000.0_f64)))))));
    let a1: f64 = 119.75_f64 + (131.849_f64 * t);
    let a2: f64 = 53.09_f64 + (479264.29_f64 * t);
    let a3: f64 = 313.45_f64 + (481266.484_f64 * t);
    let e: f64 = 1.0_f64 - (t * (0.002516_f64 + (t * 0.0000074_f64)));
    let dr: f64 = c_rad() * d_c2;
    let mr: f64 = c_rad() * m;
    let mpr: f64 = c_rad() * mp;
    let fr: f64 = c_rad() * f;
    let mut sl: f64 = 0.0_f64;
    let mut sr: f64 = 0.0_f64;
    let mut sb: f64 = 0.0_f64;
    {
        let mut i: f64 = 0.0_f64;
        while i < (c_moon_lon().len() as f64) {
            {
                let m_c2: Option<f64> = v_index(&c_moon_lon(), i + 1.0_f64);
                let arg: f64 = (((v_index(&c_moon_lon(), i).unwrap_or(f64::NAN) * dr)
                    + (m_c2.unwrap_or(f64::NAN) * mr))
                    + (v_index(&c_moon_lon(), i + 2.0_f64).unwrap_or(f64::NAN) * mpr))
                    + (v_index(&c_moon_lon(), i + 3.0_f64).unwrap_or(f64::NAN) * fr);
                let f_c2: f64 = if (m_c2 == Some(1.0_f64)) || (m_c2 == Some(-1.0_f64)) {
                    e
                } else {
                    if (m_c2 == Some(2.0_f64)) || (m_c2 == Some(-2.0_f64)) {
                        e * e
                    } else {
                        1.0_f64
                    }
                };
                sl +=
                    (v_index(&c_moon_lon(), i + 4.0_f64).unwrap_or(f64::NAN) * f_c2) * js_sin(arg);
                sr +=
                    (v_index(&c_moon_lon(), i + 5.0_f64).unwrap_or(f64::NAN) * f_c2) * js_cos(arg);
            }
            i += 6.0_f64;
        }
    }
    {
        let mut i: f64 = 0.0_f64;
        while i < (c_moon_lat().len() as f64) {
            {
                let m_c3: Option<f64> = v_index(&c_moon_lat(), i + 1.0_f64);
                let arg: f64 = (((v_index(&c_moon_lat(), i).unwrap_or(f64::NAN) * dr)
                    + (m_c3.unwrap_or(f64::NAN) * mr))
                    + (v_index(&c_moon_lat(), i + 2.0_f64).unwrap_or(f64::NAN) * mpr))
                    + (v_index(&c_moon_lat(), i + 3.0_f64).unwrap_or(f64::NAN) * fr);
                let f_c3: f64 = if (m_c3 == Some(1.0_f64)) || (m_c3 == Some(-1.0_f64)) {
                    e
                } else {
                    if (m_c3 == Some(2.0_f64)) || (m_c3 == Some(-2.0_f64)) {
                        e * e
                    } else {
                        1.0_f64
                    }
                };
                sb +=
                    (v_index(&c_moon_lat(), i + 4.0_f64).unwrap_or(f64::NAN) * f_c3) * js_sin(arg);
            }
            i += 5.0_f64;
        }
    }
    let a1r: f64 = c_rad() * a1;
    let lpr: f64 = c_rad() * lp;
    sl += ((3958.0_f64 * js_sin(a1r)) + (1962.0_f64 * js_sin(lpr - fr)))
        + (318.0_f64 * js_sin(c_rad() * a2));
    sb += ((((((-2235.0_f64) * js_sin(lpr)) + (382.0_f64 * js_sin(c_rad() * a3)))
        + (175.0_f64 * js_sin(a1r - fr)))
        + (175.0_f64 * js_sin(a1r + fr)))
        + (127.0_f64 * js_sin(lpr - mpr)))
        - (115.0_f64 * js_sin(lpr + mpr));
    let _d2 = nutation_obliquity(t);
    let dpsi: f64 = _d2.dpsi;
    let eps: f64 = _d2.eps;
    let l: f64 = c_rad() * ((lp + (sl / 1000000.0_f64)) + dpsi);
    let b: f64 = c_rad() * (sb / 1000000.0_f64);
    Rec3 {
        ra: js_atan2(
            (js_sin(l) * js_cos(eps)) - (js_tan(b) * js_sin(eps)),
            js_cos(l),
        ),
        dec: js_asin((js_sin(b) * js_cos(eps)) + ((js_cos(b) * js_sin(eps)) * js_sin(l))),
        dist: (385000.56_f64 + (sr / 1000.0_f64)),
        lon: l,
    }
}

pub fn nutation_obliquity(t: f64) -> Rec4 {
    let om: f64 = c_rad() * (125.04452_f64 - (1934.136261_f64 * t));
    let ls: f64 = c_rad() * (280.4665_f64 + (36000.7698_f64 * t));
    let lm: f64 = c_rad() * (218.3165_f64 + (481267.8813_f64 * t));
    let dpsi: f64 = (((((-17.2_f64) * js_sin(om)) - (1.32_f64 * js_sin(2.0_f64 * ls)))
        - (0.23_f64 * js_sin(2.0_f64 * lm)))
        + (0.21_f64 * js_sin(2.0_f64 * om)))
        / 3600.0_f64;
    let deps: f64 = ((((9.2_f64 * js_cos(om)) + (0.57_f64 * js_cos(2.0_f64 * ls)))
        + (0.1_f64 * js_cos(2.0_f64 * lm)))
        - (0.09_f64 * js_cos(2.0_f64 * om)))
        / 3600.0_f64;
    let eps0: f64 = 23.439291_f64 - (t * (0.0130042_f64 + (t * (1.6e-7_f64 - (t * 5.04e-7_f64)))));
    Rec4 {
        dpsi,
        eps: (c_rad() * (eps0 + deps)),
    }
}

fn c_day_ms() -> f64 {
    ((1000.0_f64 * 60.0_f64) * 60.0_f64) * 24.0_f64
}

const C_J1970: f64 = 2440588.0_f64;

const C_J2000: f64 = 2451545.0_f64;

fn c_rad() -> f64 {
    c_pi() / 180.0_f64
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}

fn c_moon_lon() -> Vec<f64> {
    vec![
        0.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        6288774.0_f64,
        -20905355.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        1274027.0_f64,
        -3699111.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        658314.0_f64,
        -2955968.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        213618.0_f64,
        -569925.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        -185116.0_f64,
        48888.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -114332.0_f64,
        -3149.0_f64,
        2.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        58793.0_f64,
        246158.0_f64,
        2.0_f64,
        -1.0_f64,
        -1.0_f64,
        0.0_f64,
        57066.0_f64,
        -152138.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        53322.0_f64,
        -170733.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        0.0_f64,
        45758.0_f64,
        -204586.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        0.0_f64,
        -40923.0_f64,
        -129620.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        -34720.0_f64,
        108743.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        -30383.0_f64,
        104755.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -2.0_f64,
        15327.0_f64,
        10321.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        2.0_f64,
        -12528.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        10980.0_f64,
        79661.0_f64,
        4.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        10675.0_f64,
        -34782.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        10034.0_f64,
        -23210.0_f64,
        4.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        8548.0_f64,
        -21636.0_f64,
        2.0_f64,
        1.0_f64,
        -1.0_f64,
        0.0_f64,
        -7888.0_f64,
        24208.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        -6766.0_f64,
        30824.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        -5163.0_f64,
        -8379.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        4987.0_f64,
        -16675.0_f64,
        2.0_f64,
        -1.0_f64,
        1.0_f64,
        0.0_f64,
        4036.0_f64,
        -12831.0_f64,
        2.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        3994.0_f64,
        -10445.0_f64,
        4.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        3861.0_f64,
        -11650.0_f64,
        2.0_f64,
        0.0_f64,
        -3.0_f64,
        0.0_f64,
        3665.0_f64,
        14403.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        0.0_f64,
        -2689.0_f64,
        -7003.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        2.0_f64,
        -2602.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        -2.0_f64,
        0.0_f64,
        2390.0_f64,
        10056.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        -2348.0_f64,
        6322.0_f64,
        2.0_f64,
        -2.0_f64,
        0.0_f64,
        0.0_f64,
        2236.0_f64,
        -9884.0_f64,
        0.0_f64,
        1.0_f64,
        2.0_f64,
        0.0_f64,
        -2120.0_f64,
        5751.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -2069.0_f64,
        0.0_f64,
        2.0_f64,
        -2.0_f64,
        -1.0_f64,
        0.0_f64,
        2048.0_f64,
        -4950.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        -1773.0_f64,
        4130.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -1595.0_f64,
        0.0_f64,
        4.0_f64,
        -1.0_f64,
        -1.0_f64,
        0.0_f64,
        1215.0_f64,
        -3958.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        2.0_f64,
        -1110.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        -1.0_f64,
        0.0_f64,
        -892.0_f64,
        3258.0_f64,
        2.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        -810.0_f64,
        2616.0_f64,
        4.0_f64,
        -1.0_f64,
        -2.0_f64,
        0.0_f64,
        759.0_f64,
        -1897.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -713.0_f64,
        -2117.0_f64,
        2.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -700.0_f64,
        2354.0_f64,
        2.0_f64,
        1.0_f64,
        -2.0_f64,
        0.0_f64,
        691.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -2.0_f64,
        596.0_f64,
        0.0_f64,
        4.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        549.0_f64,
        -1423.0_f64,
        0.0_f64,
        0.0_f64,
        4.0_f64,
        0.0_f64,
        537.0_f64,
        -1117.0_f64,
        4.0_f64,
        -1.0_f64,
        0.0_f64,
        0.0_f64,
        520.0_f64,
        -1571.0_f64,
        1.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        -487.0_f64,
        -1739.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        -2.0_f64,
        -399.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -2.0_f64,
        -381.0_f64,
        -4421.0_f64,
        1.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        351.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        -2.0_f64,
        0.0_f64,
        -340.0_f64,
        0.0_f64,
        4.0_f64,
        0.0_f64,
        -3.0_f64,
        0.0_f64,
        330.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        2.0_f64,
        0.0_f64,
        327.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        -323.0_f64,
        1165.0_f64,
        1.0_f64,
        1.0_f64,
        -1.0_f64,
        0.0_f64,
        299.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        3.0_f64,
        0.0_f64,
        294.0_f64,
        0.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        -2.0_f64,
        0.0_f64,
        8752.0_f64,
    ]
}

fn c_moon_lat() -> Vec<f64> {
    vec![
        0.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        5128122.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        280602.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        277693.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -1.0_f64,
        173237.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        1.0_f64,
        55413.0_f64,
        2.0_f64,
        0.0_f64,
        -1.0_f64,
        -1.0_f64,
        46271.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        32573.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        1.0_f64,
        17198.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        9266.0_f64,
        0.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        8822.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        -1.0_f64,
        8216.0_f64,
        2.0_f64,
        0.0_f64,
        -2.0_f64,
        -1.0_f64,
        4324.0_f64,
        2.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        4200.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        -3359.0_f64,
        2.0_f64,
        -1.0_f64,
        -1.0_f64,
        1.0_f64,
        2463.0_f64,
        2.0_f64,
        -1.0_f64,
        0.0_f64,
        1.0_f64,
        2211.0_f64,
        2.0_f64,
        -1.0_f64,
        -1.0_f64,
        -1.0_f64,
        2065.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        -1.0_f64,
        -1870.0_f64,
        4.0_f64,
        0.0_f64,
        -1.0_f64,
        -1.0_f64,
        1828.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        -1794.0_f64,
        0.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        -1749.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        1.0_f64,
        -1565.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -1491.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        1.0_f64,
        -1475.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        -1.0_f64,
        -1410.0_f64,
        0.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        -1344.0_f64,
        1.0_f64,
        0.0_f64,
        0.0_f64,
        -1.0_f64,
        -1335.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        1.0_f64,
        1107.0_f64,
        4.0_f64,
        0.0_f64,
        0.0_f64,
        -1.0_f64,
        1021.0_f64,
        4.0_f64,
        0.0_f64,
        -1.0_f64,
        1.0_f64,
        833.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        -3.0_f64,
        777.0_f64,
        4.0_f64,
        0.0_f64,
        -2.0_f64,
        1.0_f64,
        671.0_f64,
        2.0_f64,
        0.0_f64,
        0.0_f64,
        -3.0_f64,
        607.0_f64,
        2.0_f64,
        0.0_f64,
        2.0_f64,
        -1.0_f64,
        596.0_f64,
        2.0_f64,
        -1.0_f64,
        1.0_f64,
        -1.0_f64,
        491.0_f64,
        2.0_f64,
        0.0_f64,
        -2.0_f64,
        1.0_f64,
        -451.0_f64,
        0.0_f64,
        0.0_f64,
        3.0_f64,
        -1.0_f64,
        439.0_f64,
        2.0_f64,
        0.0_f64,
        2.0_f64,
        1.0_f64,
        422.0_f64,
        2.0_f64,
        0.0_f64,
        -3.0_f64,
        -1.0_f64,
        421.0_f64,
        2.0_f64,
        1.0_f64,
        -1.0_f64,
        1.0_f64,
        -366.0_f64,
        2.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        -351.0_f64,
        4.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        331.0_f64,
        2.0_f64,
        -1.0_f64,
        1.0_f64,
        1.0_f64,
        315.0_f64,
        2.0_f64,
        -2.0_f64,
        0.0_f64,
        -1.0_f64,
        302.0_f64,
        0.0_f64,
        0.0_f64,
        1.0_f64,
        3.0_f64,
        -283.0_f64,
        2.0_f64,
        1.0_f64,
        1.0_f64,
        -1.0_f64,
        -229.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        223.0_f64,
        1.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        223.0_f64,
        0.0_f64,
        1.0_f64,
        -2.0_f64,
        -1.0_f64,
        -220.0_f64,
        2.0_f64,
        1.0_f64,
        -1.0_f64,
        -1.0_f64,
        -220.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        1.0_f64,
        -185.0_f64,
        2.0_f64,
        -1.0_f64,
        -2.0_f64,
        -1.0_f64,
        181.0_f64,
        0.0_f64,
        1.0_f64,
        2.0_f64,
        1.0_f64,
        -177.0_f64,
        4.0_f64,
        0.0_f64,
        -2.0_f64,
        -1.0_f64,
        176.0_f64,
        4.0_f64,
        -1.0_f64,
        -1.0_f64,
        -1.0_f64,
        166.0_f64,
        1.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        -164.0_f64,
        4.0_f64,
        0.0_f64,
        1.0_f64,
        -1.0_f64,
        132.0_f64,
        1.0_f64,
        0.0_f64,
        -1.0_f64,
        -1.0_f64,
        -119.0_f64,
        4.0_f64,
        -1.0_f64,
        0.0_f64,
        -1.0_f64,
        115.0_f64,
        2.0_f64,
        -2.0_f64,
        0.0_f64,
        1.0_f64,
        107.0_f64,
    ]
}

#[allow(dead_code)] #[derive(Debug, Clone)] enum J {
    Null,
    B(bool),
    N(f64),
    S(String),
    A(Vec<J>),
    O(Vec<(String, J)>),
}
struct P<'a> {
    b: &'a [u8],
    i: usize,
}
impl<'a> P<'a> {
    fn ws(&mut self) {
        while self.i < self.b.len() && (self.b[self.i] == b' ') {
            self.i += 1;
        }
    }
    fn val(&mut self) -> J {
        self.ws();
        match self.b[self.i] {
            b'n' => {
                self.i += 4;
                J::Null
            }
            b't' => {
                self.i += 4;
                J::B(true)
            }
            b'f' => {
                self.i += 5;
                J::B(false)
            }
            b'"' => {
                self.i += 1;
                let st = self.i;
                while self.b[self.i] != b'"' {
                    self.i += 1;
                }
                let s = std::str::from_utf8(&self.b[st..self.i])
                    .unwrap()
                    .to_string();
                self.i += 1;
                J::S(s)
            }
            b'[' => {
                self.i += 1;
                let mut v = vec![];
                loop {
                    self.ws();
                    if self.b[self.i] == b']' {
                        self.i += 1;
                        break;
                    }
                    v.push(self.val());
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::A(v)
            }
            b'{' => {
                self.i += 1;
                let mut v = vec![];
                loop {
                    self.ws();
                    if self.b[self.i] == b'}' {
                        self.i += 1;
                        break;
                    }
                    let k = match self.val() {
                        J::S(s) => s,
                        _ => panic!(),
                    };
                    self.ws();
                    self.i += 1;
                    let x = self.val();
                    v.push((k, x));
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::O(v)
            }
            _ => {
                let st = self.i;
                while self.i < self.b.len()
                    && (self.b[self.i] == b'-' || self.b[self.i].is_ascii_digit())
                {
                    self.i += 1;
                }
                J::N(
                    std::str::from_utf8(&self.b[st..self.i])
                        .unwrap()
                        .parse()
                        .unwrap(),
                )
            }
        }
    }
}
#[allow(dead_code)]
fn dec_jsdate(j: &J) -> JsDate {
    match j {
        J::S(s) => JsDate(if s == "NaN" {
            f64::NAN
        } else {
            f64::from_bits(u64::from_str_radix(s, 16).unwrap())
        }),
        _ => panic!("date"),
    }
}
#[allow(dead_code)]
fn dec_option_jsdate_(j: &J) -> Option<JsDate> {
    match j {
        J::Null => None,
        _ => Some(dec_jsdate(j)),
    }
}
#[allow(dead_code)]
fn enc_f64(x: &f64) -> String {
    if x.is_nan() {
        "\"NaN\"".to_string()
    } else {
        format!("\"{:016x}\"", x.to_bits())
    }
}
#[allow(dead_code)]
fn enc_bool(x: &bool) -> String {
    x.to_string()
}
#[allow(dead_code)]
fn enc_rec1(x: &Rec1) -> String {
    let mut parts: Vec<String> = vec![];
    parts.push(format!("{}:{}", "\"fraction\"", enc_f64(&x.fraction)));
    parts.push(format!("{}:{}", "\"phase\"", enc_f64(&x.phase)));
    parts.push(format!("{}:{}", "\"angle\"", enc_f64(&x.angle)));
    parts.push(format!("{}:{}", "\"waxing\"", enc_bool(&x.waxing)));
    format!("{{{}}}", parts.join(","))
}
#[allow(dead_code)]
fn enc_s(x: &S) -> String {
    format!(
        "[{}]",
        x.iter()
            .map(|u| u.to_string())
            .collect::<Vec<_>>()
            .join(",")
    )
}
fn main() {
    use std::io::BufRead;
    let stdin = std::io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let mut p = P {
            b: line.as_bytes(),
            i: 0,
        };
        let _args = match p.val() {
            J::A(a) => a,
            _ => panic!(),
        };
        let a0 = dec_option_jsdate_(&_args[0]);
        let v = get_moon_illumination(a0);
        println!("V {}", enc_rec1(&v));
    }
}
